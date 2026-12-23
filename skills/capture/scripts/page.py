"""A screenshot, and what the page around it said when it was taken."""

import json
import re
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, UnidentifiedImageError

from draw import Box
from find import Finder, Element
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
            box = Box(*(float(v) / self.scale for v in numbers[1].split(",")))
            return box, numbers[2] or ""
        if not self.finder:
            raise Fail(
                f"'{spec}' needs the saved page, and there is no {Path(self.source).with_suffix('.json').name} beside {self.source}. "
                "Save it with page.js, or write the region as X,Y,W,H in pixels of the image. `look --ruler` shows them."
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
        draw = ImageDraw.Draw(self.image)
        for r in regions:
            box = [v * self.scale for v in (r.x, r.y, r.right, r.bottom)]
            draw.rectangle(box, fill=REDACTED)

    @cached_property
    def gray(self) -> Image.Image:
        return self.image.convert("L")

    @cached_property
    def _tones(self) -> tuple[bool, str, list[int]]:
        """Whether the page is dark, its strongest color, and every hue it has."""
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


def saved(path: Path) -> dict | None:
    """The page that page.js wrote. Tools wrap it in quotes, in a code fence, or in a message."""
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    if text.lstrip().startswith('"'):
        text = json.loads(text)
    start = text.find('{"capture"')
    if start < 0:
        start = text.find("{")
    try:
        data = json.JSONDecoder().raw_decode(text[max(0, start) :])[0]
    except json.JSONDecodeError:
        data = None
    if not isinstance(data, dict) or "capture" not in data:
        raise Fail(f"{path} is not a page that page.js saved. {AGAIN}")
    return data


def open_page(
    source: str, scale: float | None = None, address: str | None = None
) -> Page:
    try:
        image = Image.open(source).convert("RGB")
    except (UnidentifiedImageError, IsADirectoryError):
        raise Fail(f"{source} is not an image. Give a .png or a .webp.") from None
    data = saved(Path(source).with_suffix(".json"))
    if not data:
        return Page(source, image, scale or guessed_scale(image), address=address or "")
    wide, tall = data["view"]
    ratio = image.width / wide
    height = image.height / ratio
    left, top = data["scroll"]
    if abs(height - tall) < 4:
        shift, tall = (0, 0), 0
    elif height > tall and abs(height - data["whole"][1]) < max(24, 0.1 * height):
        shift = (left, 0)
        image = image.crop((0, round(top * ratio), image.width, image.height))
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
    )
    if page.banner:
        page.note("the cookie banner is not in the picture.")
    return page
