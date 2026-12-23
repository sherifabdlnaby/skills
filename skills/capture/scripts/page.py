import base64
import io
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, UnidentifiedImageError

from chrome import Browser, Fail, Tab

DENSITY = 2
TALLEST = 1600
REDACTED = (28, 32, 36)
LOCATE = """((spec, labelled, every) => {
  const textOf = e => { const range = document.createRange(); range.selectNodeContents(e); return range.getBoundingClientRect() }
  for (let cut = spec.length; cut > 0; cut = labelled ? spec.lastIndexOf(":", cut - 1) : -1) {
    let found
    try { found = [...document.querySelectorAll(spec.slice(0, cut))] } catch { continue }
    const boxes = found.map(e => /^T[DH]$/.test(e.tagName) && e.innerText.trim() ? textOf(e) : e.getBoundingClientRect()).filter(r => r.width || r.height).slice(0, every ? undefined : 1)
    if (!boxes.length) continue
    const x = Math.min(...boxes.map(r => r.left)), y = Math.min(...boxes.map(r => r.top))
    return [x, y, Math.max(...boxes.map(r => r.right)) - x, Math.max(...boxes.map(r => r.bottom)) - y, spec.slice(cut + 1)]
  }
  return null
})(%s, %s, %s)"""
ABOUT = """(async () => {
  const link = document.querySelector('link[rel~="icon"]'), theme = document.querySelector('meta[name="theme-color"]')
  let icon = null
  if (link) try { const blob = await (await fetch(link.href)).blob(); icon = await new Promise(done => { const r = new FileReader(); r.onload = () => done(r.result); r.readAsDataURL(blob) }) } catch {}
  return { title: document.title, icon, theme: theme && theme.content }
})()"""


@dataclass
class Page:
    source: str
    image: Image.Image | None
    scale: float
    tab: Tab | None = None
    about: dict = field(default_factory=dict)
    details: list[dict] = field(default_factory=list)

    @property
    def size(self) -> tuple[float, float]:
        if self.image is None:
            return self.tab.size
        return self.image.width / self.scale, self.image.height / self.scale

    def take(self) -> None:
        self.image = opened(self.tab.picture())

    def region(self, spec: str, labelled: bool = False, every: bool = False) -> tuple:
        numbers = re.match(r"(-?[\d.]+(?:,-?[\d.]+){3})(?::(.*))?$", spec, re.S)
        if numbers:
            unit = 1 if self.tab else self.scale
            return [float(v) / unit for v in numbers[1].split(",")], numbers[2] or ""
        if self.tab is None:
            raise Fail(
                f"'{spec}' needs a page to look in, and {self.source} is an image. Write the region as X,Y,W,H in pixels of the image. `look --ruler` shows them."
            )
        ask = LOCATE % (json.dumps(spec), json.dumps(labelled), json.dumps(every))
        found = self.tab.evaluate(ask)
        if found is None:
            raise Fail(
                f"Nothing visible on {self.source} matches '{spec}'. Check the selector, or write the region as X,Y,W,H."
            )
        return found[:4], found[4]

    def detail(self, region: list[float], density: float) -> None:
        x, y, w, h = region
        if self.tab:
            shot = self.tab.picture((x, y, w, h), max(1, density / self.scale))
        else:
            s = self.scale
            shot = encoded(
                self.image.crop(
                    tuple(round(v * s) for v in (x, y, x + w, y + h)),
                )
            )
        self.details.append({"region": region, "src": data_url(shot)})

    def redact(self, regions: list[list[float]]) -> None:
        if not regions:
            return
        draw = ImageDraw.Draw(self.image)
        for x, y, w, h in regions:
            box = [v * self.scale for v in (x, y, x + w, y + h)]
            draw.rectangle(box, fill=REDACTED)
        self.tab = None

    def spec(self) -> dict:
        width, height = self.size
        return {
            "src": data_url(encoded(self.image)),
            "w": width,
            "h": height,
            "details": self.details,
            **self.about,
        }


def opened(data: bytes) -> Image.Image:
    return Image.open(io.BytesIO(data)).convert("RGB")


def encoded(image: Image.Image) -> bytes:
    out = io.BytesIO()
    image.save(out, "PNG", compress_level=1)
    return out.getvalue()


def data_url(png: bytes) -> str:
    return "data:image/png;base64," + base64.b64encode(png).decode()


def is_url(source: str) -> bool:
    return bool(re.match(r"(https?|file)://", source))


def address(url: str) -> str:
    parts = urlsplit(url)
    if parts.scheme == "file":
        return Path(parts.path).name
    path = parts.path.rstrip("/") + (f"?{parts.query}" if parts.query else "")
    return parts.netloc + path


def guessed_scale(image: Image.Image) -> int:
    phone = image.height > 1.6 * image.width
    return 2 if image.width >= (700 if phone else 1600) else 1


def open_page(browser: Browser, source: str, args, act: bool = True) -> Page:
    if not is_url(source):
        try:
            image = Image.open(source).convert("RGB")
        except (UnidentifiedImageError, IsADirectoryError):
            raise Fail(f"{source} is not an image. Give a .png or a .webp.") from None
        scale = args.scale or guessed_scale(image)
        return Page(source, image, scale, about={"address": args.address or ""})
    width, height = args.size
    tab = browser.tab(width, height, DENSITY, args.dark)
    tab.open(source, args.wait_for)
    page = Page(source, None, DENSITY, tab)
    if act:
        for step in args.do:
            do(page, step)
        tab.settle()
    about = tab.evaluate(ABOUT)
    page.about = {
        "title": about["title"],
        "icon": about["icon"],
        "theme": about["theme"],
        "address": args.address or address(source),
    }
    return page


def grow(page: Page, regions: list[list[float]], fixed: bool) -> bool:
    end = max((y + h for _, y, _, h in regions), default=0)
    width, height = page.tab.size if page.tab else (0, 0)
    if not page.tab or end <= height:
        return False
    if fixed or end + 40 > TALLEST:
        raise Fail(
            f"A region ends at {end:.0f} px, below the window ({height} px). Use --size {width}x{round(end) + 40}, or --do 'scroll SELECTOR'."
        )
    page.tab.resize(width, round(end) + 40, DENSITY)
    page.tab.settle()
    return True


STEPS = "click SELECTOR, type SELECTOR=TEXT, press KEY, hover SELECTOR, scroll SELECTOR, wait SELECTOR or wait SECONDS"


@dataclass
class Step:
    verb: str
    region: list[float] | None = None
    text: str = ""
    caption: str = ""


def brought_in(page: Page, region: list[float]) -> bool:
    _, y, _, h = region
    tall = page.tab.size[1]
    if 0 <= y and y + h <= tall:
        return False
    page.tab.evaluate(f"scrollBy(0, {y + h / 2 - tall / 2})")
    return True


def parse_step(page: Page, line: str) -> Step:
    verb, _, rest = line.strip().partition(" ")
    if verb in ("click", "hover", "scroll") and rest:
        region, caption = page.region(rest, labelled=True)
        if verb != "scroll" and brought_in(page, region):
            region, caption = page.region(rest, labelled=True)
        return Step(verb, region, caption=caption)
    if verb == "type" and "=" in rest:
        cuts = [m.start() for m in re.finditer("=", rest)]
        for cut in cuts:
            try:
                region, _ = page.region(rest[:cut])
                if brought_in(page, region):
                    region, _ = page.region(rest[:cut])
            except Fail:
                continue
            text, _, caption = rest[cut + 1 :].partition(":")
            return Step(verb, region, text, caption)
        page.region(rest[: cuts[0]])
    if verb == "press" and rest:
        key, _, caption = rest.partition(":")
        return Step(verb, text=key, caption=caption)
    if verb == "wait" and rest:
        return Step(verb, text=rest)
    raise Fail(f"'{line}' is not a step. Write one of: {STEPS}.")


def middle(step: Step) -> tuple[float, float]:
    x, y, w, h = step.region
    return x + w / 2, y + h / 2


def do(page: Page, line: str) -> Step:
    step = parse_step(page, line)
    tab = page.tab
    if step.verb in ("click", "type"):
        tab.click(*middle(step))
    if step.verb == "type":
        tab.text(step.text)
    if step.verb == "hover":
        tab.move(*middle(step))
    if step.verb == "press":
        tab.press(step.text)
    if step.verb == "scroll":
        x, y, _, h = step.region
        tab.evaluate(f"scrollBy(0, {y + h / 2 - tab.size[1] / 2})")
    if step.verb == "wait":
        hold(page, step.text)
    tab.settle()
    return step


def hold(page: Page, what: str) -> None:
    if re.fullmatch(r"[\d.]+", what):
        page.tab.evaluate(f"new Promise(r => setTimeout(r, {float(what) * 1000}))")
    else:
        page.tab.wait(what)
