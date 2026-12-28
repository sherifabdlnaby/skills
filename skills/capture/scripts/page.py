"""A screenshot, and what the page around it said when it was taken."""

import json
import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, UnidentifiedImageError

import listed
from draw import Box
from find import Finder, Element
from look import Seen, recall
from output import Fail

TALLEST = 2000
REDACTED = (28, 32, 36)
NEUTRAL = "#64748b"
AGAIN = "Save the page and take the screenshot again, one right after the other, in the same window."


@dataclass
class Page:
    source: str
    image: Image.Image
    scale: float
    finder: Finder | None = None
    tall: float = 0
    address: str = ""
    title: str = ""
    icon: str | None = None
    theme: str | None = None
    banner: bool = False
    notes: list[str] = field(default_factory=list)
    strict: bool = True
    row: Box | None = None
    sheet: Path | None = None
    top: float = 0

    @property
    def size(self) -> tuple[float, float]:
        return self.image.width / self.scale, self.image.height / self.scale

    @property
    def elements(self) -> list[Element]:
        return self.finder.root.all if self.finder else []

    def region(
        self,
        spec: str,
        labelled: bool = False,
        every: bool = False,
        typing: bool = False,
    ) -> tuple[Box, str]:
        self.row = None
        numbers = re.match(r"(-?[\d.]+(?:,-?[\d.]+){3})(?::(.*))?$", spec, re.S)
        if numbers:
            box = Box(*map(float, numbers[1].split(",")))
            if self.sheet:
                seen = Seen.on(self.sheet, self.source, self.image.width)
                box = seen.in_file(numbers[1], box)
            box = Box(box.x, box.y - self.top, box.w, box.h)
            return Box(*(v / self.scale for v in box)), numbers[2] or ""
        if not self.finder:
            raise Fail(
                f"'{spec}' is a name, and no {Path(self.source).with_suffix('.json').name} beside {self.source} says where it stands. "
                "Write the region as X,Y,W,H in pixels of the image, or save the page or the list of elements there."
            )
        found = self.finder.region(spec, labelled, every, typing)
        if not found:
            raise Fail(self.missing(spec))
        box = found.box
        wide, tall = self.size
        if found.clipped:
            raise Fail(
                f"'{spec}' is on the page, but a panel that scrolls hides it. Scroll it into view first. {AGAIN}"
            )
        if box.bottom <= 0 or box.y >= tall or box.right <= 0 or box.x >= wide:
            raise Fail(
                f"'{spec}' is on the page, but not in the screenshot. Take the whole page, or scroll it into view. {AGAIN}"
            )
        if labelled and not every and self.strict and found.count > 1:
            self.note(
                f"{found.count} elements match '{spec}', and the first one counts. If that is the wrong one, name it by its text."
            )
        self.row = found.row
        return box, found.text

    def note(self, text: str) -> None:
        if text not in self.notes:
            self.notes.append(text)

    def missing(self, spec: str) -> str:
        offers = ", ".join(map(repr, self.finder.offers(spec)))
        there = f" It shows: {offers}." if offers else ""
        if any(e.foreign and e.seen for e in self.elements):
            there += (
                " It also has a frame from another site, which only X,Y,W,H reaches."
            )
        if self.banner:
            there += " A cookie banner was left out."
        return f"Nothing visible on {self.address or self.source} matches '{spec}'.{there} Name an element by its text, text=Save or tr:has-text(\"Ada\"), or by a CSS selector, or write X,Y,W,H."

    def cut(self, regions: list[Box], whole: bool = False) -> None:
        """Keep one window of a screenshot of the whole page, and more when a region ends below it."""
        if not self.tall:
            return
        end = max((r.bottom + 40 for r in regions), default=0)
        height = self.size[1] if whole else min(max(self.tall, end), self.size[1])
        if end > TALLEST and not whole:
            raise Fail(
                f"A region ends {end - 40:.0f} px down the page, too far for one picture. Scroll it into view first. {AGAIN}"
            )
        if height > TALLEST:
            self.note(
                f"the page is {height:.0f} px tall, and the picture shows the first {TALLEST}."
            )
        height = round(min(height, TALLEST) * self.scale)
        self.image = self.image.crop((0, 0, self.image.width, height))

    def redact(self, regions: list[Box]) -> None:
        covered(self.image, regions, self.scale)

    @cached_property
    def gray(self) -> Image.Image:
        return self.image.convert("L")

    @cached_property
    def _tones(self) -> tuple[bool, str, list[int]]:
        small = self.image.resize((160, 100), Image.Resampling.BOX)
        bins = [[0.0, 0.0, 0.0, 0.0] for _ in range(24)]
        bright = 0.0
        data = small.tobytes()
        for r, g, b in zip(data[::3], data[1::3], data[2::3]):
            high, low = max(r, g, b), min(r, g, b)
            apart = high - low
            bright += 0.3 * r + 0.59 * g + 0.11 * b
            if apart < 60 or high < 70:
                continue
            if high == r:
                hue = ((g - b) / apart + 6) % 6
            elif high == g:
                hue = (b - r) / apart + 2
            else:
                hue = (r - g) / apart + 4
            one, share = bins[int(hue * 4) % 24], apart / 255
            for i, v in enumerate((1, r, g, b)):
                one[i] += v * share
        hues = [i * 15 + 7 for i, one in enumerate(bins) if one[0] > 3]
        top = max(bins)
        brand = (
            "#" + "".join(f"{round(v / top[0]):02x}" for v in top[1:])
            if top[0] > 4
            else NEUTRAL
        )
        return bright / 16000 < 110, brand, hues

    @property
    def dark(self) -> bool:
        return self._tones[0]

    @property
    def hues(self) -> list[int]:
        return self._tones[2]

    @property
    def brand(self) -> str:
        theme = self.theme or ""
        if re.fullmatch(r"#[0-9a-fA-F]{6}", theme):
            parts = [int(theme[i : i + 2], 16) for i in (1, 3, 5)]
            if max(parts) - min(parts) >= 40:
                return theme
        return self._tones[1]


def covered(image: Image.Image, regions: list[Box], scale: float) -> None:
    draw = ImageDraw.Draw(image)
    for r in regions:
        draw.rectangle(
            [v * scale for v in (r.x, r.y, r.right, r.bottom)], fill=REDACTED
        )


def address_of(url: str, title: str = "") -> str:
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


def saved(path: Path) -> dict | list | None:
    """The page that page.js wrote, or the elements that another tool listed. Tools wrap it in quotes, in a code fence, or in a message."""
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        if text.lstrip().startswith('"'):
            text = json.loads(text)
        start = text.find('{"capture"')
        if start < 0:
            start = min((at for c in "[{" if (at := text.find(c)) >= 0), default=0)
        return json.JSONDecoder().raw_decode(text[start:])[0]
    except json.JSONDecodeError:
        return None


def open_page(
    source: str,
    scale: float | None = None,
    address: str | None = None,
    sheet: Path | None = None,
) -> Page:
    page = opened(source, scale, address)
    page.sheet = sheet
    return page


def opened(source: str, scale: float | None, address: str | None) -> Page:
    try:
        file = Image.open(source)
        finished = recall(file) is not None
        image = file.convert("RGB")
    except (UnidentifiedImageError, IsADirectoryError):
        raise Fail(f"{source} is not an image. Give a .png or a .webp.") from None
    page = read(source, image, scale, address)
    if finished:
        page.note(
            f"{source} is a finished picture with its own frame and padding. Mark the screenshot that it was made from."
        )
    return page


def read(
    source: str, image: Image.Image, scale: float | None, address: str | None
) -> Page:
    """The page of an image, with the names that the .json beside `source` holds."""
    beside = Path(source).with_suffix(".json")
    data = saved(beside)
    own = isinstance(data, dict) and "capture" in data
    if not own and (found := listed.elements(data)):
        root, scale = listed.screen(found, image, scale)
        return Page(source, image, scale, Finder(root), address=address or "")
    if not own:
        page = Page(source, image, scale or guessed_scale(image), address=address or "")
        if beside.is_file():
            page.note(f"{beside} names nothing, so only X,Y,W,H works.")
        return page
    wide, tall = data["view"]
    ratio = image.width / wide
    height = image.height / ratio
    left, top = data["scroll"]
    if abs(height - tall) < 4:
        shift, tall, skipped = (0, 0), 0, 0
    elif height > tall and abs(height - data["whole"][1]) < max(24, 0.1 * height):
        shift = (left, 0)
        skipped = round(top * ratio)
        image = image.crop((0, skipped, image.width, image.height))
    else:
        raise Fail(
            f"{source} is {image.width}x{image.height}, and the page beside it had a window of {wide}x{tall}. {AGAIN}"
        )
    page = Page(
        source,
        image,
        ratio,
        Finder(Element.read(data["root"], shift)),
        tall=tall,
        address=address or address_of(data["href"], data["title"]),
        title=data["title"],
        icon=data["icon"],
        theme=data["theme"],
        banner=data["banner"],
        top=skipped,
    )
    if page.banner:
        page.note("the cookie banner is not in the picture.")
    return page


def level(before: Page, after: Page) -> None:
    """Pages of different heights: give the shorter one its own background below its end."""
    if before.image.width != after.image.width or not (before.tall or after.tall):
        return
    height = max(before.image.height, after.image.height)
    for page in (before, after):
        if page.image.height < height:
            taller = Image.new(
                "RGB",
                (page.image.width, height),
                page.image.getpixel((0, page.image.height - 1)),
            )
            taller.paste(page.image, (0, 0))
            page.image = taller


def secrets(page: Page, specs: list[str]) -> list[Box]:
    found = []
    for spec in specs:
        try:
            found.append(page.region(spec)[0])
        except Fail:
            continue
    return found


def same_size(before: Page, after: Page) -> None:
    if before.image.size != after.image.size:
        raise Fail(
            f"Before is {before.image.width}x{before.image.height} and after is {after.image.width}x{after.image.height}. Take both in the same window, and pass --scale with the pixel ratio of a .png."
        )


def where(region: Box) -> str:
    return ",".join(f"{v:.0f}" for v in region)
