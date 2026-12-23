import base64
import difflib
import io
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, UnidentifiedImageError

from chrome import Browser, Fail, Missing, Tab

DENSITY = 2
TALLEST = 2000
REDACTED = (28, 32, 36)
FIND = (Path(__file__).resolve().parent / "find.js").read_text()
LATE, LATEST = 1, 10
OFFERED = 14
NO_BANNER = "the cookie banner is not in the picture."
MOST_SECONDS = 25
ABOUT = """(async () => {
  const link = document.querySelector('link[rel~="icon"]'), theme = document.querySelector('meta[name="theme-color"]')
  let icon = null
  if (link) try { const blob = await (await fetch(link.href)).blob(); icon = await new Promise(done => { const r = new FileReader(); r.onload = () => done(r.result); r.readAsDataURL(blob) }) } catch {}
  return { href: location.href, title: document.title, icon, theme: theme && theme.content }
})()"""


@dataclass
class Page:
    source: str
    image: Image.Image | None
    scale: float
    tab: Tab | None = None
    about: dict = field(default_factory=dict)
    details: list[dict] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    strict: bool = True
    found: dict = field(default_factory=dict)

    @property
    def size(self) -> tuple[float, float]:
        if self.image is None:
            return self.tab.size
        return self.image.width / self.scale, self.image.height / self.scale

    def take(self) -> None:
        self.image = opened(self.tab.picture())

    def region(
        self,
        spec: str,
        labelled: bool = False,
        every: bool = False,
        typing: bool = False,
        patience: float = LATE,
    ) -> tuple:
        numbers = re.match(r"(-?[\d.]+(?:,-?[\d.]+){3})(?::(.*))?$", spec, re.S)
        if numbers:
            self.found = {}
            unit = 1 if self.tab else self.scale
            return [float(v) / unit for v in numbers[1].split(",")], numbers[2] or ""
        if self.tab is None:
            raise Fail(
                f"'{spec}' needs a page to look in, and {self.source} is an image. Write the region as X,Y,W,H in pixels of the image. `look --ruler` shows them."
            )
        given = ", ".join(json.dumps(v) for v in (spec, labelled, every, typing))
        until = time.monotonic() + patience
        while (found := self.ask(f"region({given})")) is None:
            if time.monotonic() > until:
                raise Missing(spec, self.missing(spec))
            time.sleep(0.05)
            self.tab.settle()
        self.found = found
        if labelled and not every and self.strict and found["count"] > 1:
            self.note(
                f"{found['count']} elements match '{spec}', and the first one counts. If that is the wrong one, name it by its text."
            )
        return found["box"], found["text"]

    def asks(self, script: str):
        return self.tab.evaluate(f"{FIND}; {script}")

    def ask(self, call: str):
        return self.asks(f"capture.{call}")

    def note(self, text: str) -> None:
        if text not in self.notes:
            self.notes.append(text)

    def clear(self) -> None:
        if self.tab and self.ask("clear()"):
            self.note(NO_BANNER)

    def spot(self, spec: str, **how) -> tuple:
        """A region that the picture is about. When it is on the cookie banner, the banner stays."""
        found = self.region(spec, **how)
        if self.found.get("banner") == "gone":
            self.ask("restore()")
            self.notes = [n for n in self.notes if n != NO_BANNER]
        return found

    def missing(self, spec: str) -> str:
        offers = self.ask("offers()")
        wanted = re.sub(r"^.*(text=|has-text\()[\"']?", "", spec).lower().split(":")[0]

        def near(offer: str) -> float:
            alike = difflib.SequenceMatcher(None, wanted, offer.lower()).ratio()
            same = set(re.findall(r"\w{2,}", wanted)) & set(
                re.findall(r"\w{2,}", offer.lower())
            )
            return alike + 0.3 * len(same)

        close = sorted(offers["all"], key=near, reverse=True)
        close = [o for o in close if near(o) > 0.5][:OFFERED]
        shown = close + [o for o in offers["controls"] if o not in close]
        shown = shown[:OFFERED]
        there = f" It shows: {', '.join(repr(o) for o in shown)}." if shown else ""
        if self.ask("frames()"):
            there += (
                " It also has a frame from another site, which only X,Y,W,H reaches."
            )
        at = self.tab.evaluate("location.pathname + location.search")
        return f"Nothing visible on {at} matches '{spec}'.{there} Name an element by its text, text=Save or tr:has-text(\"Ada\"), or by a CSS selector, or write X,Y,W,H."

    def detail(self, region: list[float], density: float) -> None:
        x, y, w, h = region
        if self.tab:
            left, top = self.tab.evaluate("[scrollX, scrollY]")
            shot = self.tab.picture(
                (x + left, y + top, w, h), max(1, density / self.scale)
            )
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


def address(url: str, title: str = "") -> str:
    parts = urlsplit(url)
    if parts.scheme == "file":
        return Path(parts.path).name
    path = parts.path.rstrip("/") + (f"?{parts.query}" if parts.query else "")
    if parts.hostname in ("localhost", "127.0.0.1") and title:
        return re.split(r"\s+[-|\u00b7:\u2013\u2014]\s+", title)[-1][:24] + path
    return parts.netloc + path


def guessed_scale(image: Image.Image) -> int:
    phone = image.height > 1.6 * image.width
    return 2 if image.width >= (700 if phone else 1600) else 1


def start(browser: Browser, source: str, args, dark: bool = False) -> Tab | None:
    if not is_url(source):
        return None
    tab = browser.tab(*args.size, DENSITY, args.dark or dark)
    tab.open(source)
    return tab


def open_page(source: str, tab: Tab | None, args, older: bool = False) -> Page:
    if tab is None:
        try:
            image = Image.open(source).convert("RGB")
        except (UnidentifiedImageError, IsADirectoryError):
            raise Fail(f"{source} is not an image. Give a .png or a .webp.") from None
        scale = args.scale or guessed_scale(image)
        return Page(source, image, scale, about={"address": args.address or ""})
    page = Page(source, None, DENSITY, tab)
    tab.settle()
    try:
        for step in args.do:
            do(page, step)
        if args.wait_for:
            hold(page, args.wait_for)
    except Missing as gone:
        if not older:
            raise
        page.note(
            f"the before side has no '{gone.spec}', so it shows the page without that step."
        )
    page.clear()
    if args.full:
        width, height = tab.size
        whole = tab.evaluate("document.documentElement.scrollHeight")
        tab.resize(width, min(max(height, whole), TALLEST), DENSITY)
        tab.settle()
        if whole > TALLEST:
            page.note(
                f"the page is {whole} px tall, and the picture shows the first {TALLEST}."
            )
    about = tab.evaluate(ABOUT)
    page.about = {
        "title": about["title"],
        "icon": about["icon"],
        "theme": about["theme"],
        "address": args.address or address(about["href"], about["title"]),
    }
    return page


def grow(page: Page, regions: list[list[float]]) -> bool:
    end = max((y + h for _, y, _, h in regions), default=0)
    width, height = page.tab.size if page.tab else (0, 0)
    if not page.tab or end <= height:
        return False
    if end + 40 > TALLEST:
        raise Fail(
            f"A region ends {end:.0f} px down the page, too far for one picture. Add --do 'scroll SELECTOR' to bring it into the window."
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
    where: str = ""
    picks: bool = False


def brought_in(page: Page, region: list[float]) -> bool:
    _, y, _, h = region
    tall = page.tab.size[1]
    if 0 <= y and y + h <= tall:
        return False
    page.tab.evaluate(f"scrollBy(0, {y + h / 2 - tall / 2})")
    return True


def cuts(rest: str) -> list[int]:
    """Where the selector can end: at an = outside of brackets and quotes. Chrome takes `input[name` as a whole selector."""
    found = []
    for match in re.finditer("=", rest):
        head = rest[: match.start()]
        whole = all(head.count(a) == head.count(b) for a, b in ("[]", "()"))
        if whole and head.count('"') % 2 == 0 and not re.search(r"(^|>> *)text$", head):
            found.append(match.start())
    if not found:
        raise Fail(f"'type {rest}' has no text. Write it as type SELECTOR=TEXT.")
    return found


def parse_step(page: Page, line: str) -> Step:
    verb, _, rest = line.strip().partition(" ")
    if verb in ("click", "hover", "scroll") and rest:
        region, caption = page.region(rest, labelled=True)
        if verb != "scroll" and brought_in(page, region):
            region, caption = page.region(rest, labelled=True)
        return Step(verb, region, caption=caption)
    if verb == "type" and "=" in rest:
        for patience in (0, LATE):
            for cut in cuts(rest):
                try:
                    region, _ = page.region(rest[:cut], typing=True, patience=patience)
                    if brought_in(page, region):
                        region, _ = page.region(rest[:cut], typing=True)
                except Missing:
                    continue
                text, _, caption = rest[cut + 1 :].partition(":")
                return Step(
                    verb, region, text, caption, rest[:cut], page.found["options"]
                )
        page.region(rest[: cuts(rest)[0]], typing=True, patience=0)
    if verb == "press" and rest:
        key, _, caption = rest.partition(":")
        return Step(verb, text=key, caption=caption)
    if verb == "wait" and rest:
        return Step(verb, text=rest)
    raise Fail(f"'{line}' is not a step. Write one of: {STEPS}.")


def middle(step: Step) -> tuple[float, float]:
    x, y, w, h = step.region
    return x + w / 2, y + h / 2


def ready(page: Page, step: Step) -> bool:
    """Whether the step still has something to do. A step on a cookie banner that is gone has not."""
    banner = step.region and page.found.get("banner")
    if banner == "gone":
        return False
    if not banner:
        page.clear()
    return True


def choose(page: Page, step: Step) -> None:
    others = page.ask(f"choose({json.dumps(step.where)}, {json.dumps(step.text)})")
    if others:
        raise Fail(
            f"'{step.where}' has no option '{step.text}'. It has: {', '.join(others)}."
        )


def do(page: Page, line: str) -> Step:
    step = parse_step(page, line)
    tab = page.tab
    if not ready(page, step):
        return step
    if step.picks:
        choose(page, step)
    elif step.verb in ("click", "type"):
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
        wait = float(what) if float(what) > MOST_SECONDS else float(what) * 1000
        page.tab.evaluate(f"new Promise(r => setTimeout(r, {wait}))")
    else:
        page.region(what, patience=LATEST)
        page.tab.settle()
