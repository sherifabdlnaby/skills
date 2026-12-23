"""Shapes, shadows and text in CSS pixels, on a Pillow image of any density."""

import math
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageFont

# The other engine needs a library that some machines lack, and spaces letters differently.
EVERYWHERE = ImageFont.Layout.BASIC
FONTS = Path(__file__).resolve().parent / "fonts"
FINE = 4
OTHER_SCRIPTS = (
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/segoeui.ttf",
)
Color = tuple[int, int, int, float]
Point = tuple[float, float]


class Box(NamedTuple):
    x: float
    y: float
    w: float
    h: float

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def bottom(self) -> float:
        return self.y + self.h

    @property
    def center(self) -> Point:
        return self.x + self.w / 2, self.y + self.h / 2

    def grown(self, by: float) -> "Box":
        return Box(self.x - by, self.y - by, self.w + 2 * by, self.h + 2 * by)

    def meets(self, o: "Box") -> bool:
        return (
            self.x < o.right
            and o.x < self.right
            and self.y < o.bottom
            and o.y < self.bottom
        )

    def holds(self, p: Point) -> bool:
        return self.x < p[0] < self.right and self.y < p[1] < self.bottom

    def around(self, o: "Box") -> "Box":
        x, y = min(self.x, o.x), min(self.y, o.y)
        return Box(x, y, max(self.right, o.right) - x, max(self.bottom, o.bottom) - y)


def color(text: str, alpha: float = 1) -> Color:
    rgb = ImageColor.getrgb(text)
    return (*rgb[:3], alpha * (rgb[3] / 255 if len(rgb) > 3 else 1))


def _oklab(c: Color) -> tuple[float, float, float]:
    r, g, b = (
        v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        for v in (x / 255 for x in c[:3])
    )
    long = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    medium = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    short = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * long + 0.793617785 * medium - 0.0040720468 * short,
        1.9779984951 * long - 2.428592205 * medium + 0.4505937099 * short,
        0.0259040371 * long + 0.7827717662 * medium - 0.808675766 * short,
    )


def mix(a: Color, share: float, b: Color) -> Color:
    """What `color-mix(in oklab, a share, b)` gives."""
    L, A, B = (p * share + q * (1 - share) for p, q in zip(_oklab(a), _oklab(b)))
    long = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    medium = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    short = (L - 0.0894841775 * A - 1.291485548 * B) ** 3
    linear = (
        4.0767416621 * long - 3.3077115913 * medium + 0.2309699292 * short,
        -1.2684380046 * long + 2.6097574011 * medium - 0.3413193965 * short,
        -0.0041960863 * long - 0.7034186147 * medium + 1.707614701 * short,
    )
    red, green, blue = (
        round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
        for v in (min(1, max(0, v)) for v in linear)
    )
    return red, green, blue, a[3] * share + b[3] * (1 - share)


def light(c: Color) -> bool:
    return (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]) / 255 > 0.6


class Shadow(NamedTuple):
    down: float
    blur: float
    spread: float
    alpha: float
    shade: Color = (0, 0, 0, 1)


@lru_cache(maxsize=64)
def _face(family: str, weight: int, size: int) -> ImageFont.FreeTypeFont:
    if family == "mono":
        return ImageFont.truetype(
            FONTS / "plex-mono.woff2", size, layout_engine=EVERYWHERE
        )
    face = ImageFont.truetype(FONTS / "inter.woff2", size, layout_engine=EVERYWHERE)
    face.set_variation_by_axes([weight])
    return face


@lru_cache(maxsize=2048)
def _shows(face: ImageFont.FreeTypeFont, char: str) -> bool:
    blank, mask = face.getmask("\uffff"), face.getmask(char)
    return (mask.size, bytes(mask)) != (blank.size, bytes(blank))


@lru_cache(maxsize=16)
def _other(size: int) -> list[ImageFont.FreeTypeFont]:
    return [
        ImageFont.truetype(p, size, layout_engine=EVERYWHERE)
        for p in OTHER_SCRIPTS
        if Path(p).is_file()
    ]


def undrawable(text: str) -> str:
    """The characters that no font here has, such as emoji. A picture leaves them out."""
    faces = [_face("sans", 580, 40), *_other(40)]
    return "".join(
        c
        for c in text
        if c != ARROW and not c.isspace() and not any(_shows(f, c) for f in faces)
    )


ARROW = "\u2192"


@dataclass(frozen=True)
class Type:
    size: float
    weight: int = 560
    family: str = "sans"
    spacing: float = 0

    def runs(self, text: str, fine: int) -> list[tuple[str, object, float]]:
        key = (self.family, 580 if self.family == "mono" else self.weight, fine)
        found: list[list] = []
        for char in text:
            if char == ARROW:
                face = None
            elif char.isspace():
                face = _face(*key)
            else:
                faces = [_face(*key), *_other(fine)]
                face = next((f for f in faces if _shows(f, char)), None)
                if face is None:
                    continue
            if found and found[-1][1] is face and face is not None:
                found[-1][0] += char
            else:
                found.append([char, face])
        return [(t, f, f.getlength(t) if f else fine * len(t) * 0.95) for t, f in found]

    def width(self, text: str) -> float:
        fine = round(self.size * 8)
        return sum(
            w for _, _, w in self.runs(text, fine)
        ) / 8 + self.spacing * self.size * len(text)

    def fitted(self, text: str, room: float) -> str:
        if self.width(text) <= room:
            return text
        while text and self.width(text + "\u2026") > room:
            text = text[:-1]
        return text.rstrip() + "\u2026"

    def lines(self, text: str, room: float) -> list[str]:
        found, line = [], ""
        for word in text.split(" "):
            longer = f"{line} {word}" if line else word
            if line and self.width(longer) > room:
                found.append(line)
                line = word
            else:
                line = longer
        return [*found, line]


def corner_mask(width: int, height: int, radius: float) -> Image.Image:
    mask = Image.new("L", (width, height), 255)
    r = math.ceil(min(radius, width / 2, height / 2))
    if r <= 0:
        return mask
    tile = Image.new("L", (r * FINE, r * FINE), 0)
    edge = 2 * min(radius, width / 2, height / 2) * FINE
    ImageDraw.Draw(tile).ellipse((0, 0, edge - 1, edge - 1), fill=255)
    tile = tile.reduce(FINE)
    flip, flop = Image.Transpose.FLIP_LEFT_RIGHT, Image.Transpose.FLIP_TOP_BOTTOM
    for at, corner in (
        ((0, 0), tile),
        ((width - r, 0), tile.transpose(flip)),
        ((0, height - r), tile.transpose(flop)),
        ((width - r, height - r), tile.transpose(flip).transpose(flop)),
    ):
        mask.paste(corner, at)
    return mask


def faded(mask: Image.Image, alpha: float) -> Image.Image:
    return mask if alpha >= 1 else mask.point([round(v * alpha) for v in range(256)])


def moved(mask: Image.Image, down: int) -> Image.Image:
    out = Image.new("L", mask.size, 0)
    out.paste(mask, (0, down))
    return out


class Canvas:
    """Pixels of one picture. `at` is the point in CSS pixels that its top left corner shows."""

    def __init__(self, image: Image.Image, density: float, at: Point = (0, 0)) -> None:
        self.image = image
        self.density = density
        self.at = at

    def px(self, x: float, y: float) -> tuple[int, int]:
        return (
            round((x - self.at[0]) * self.density),
            round((y - self.at[1]) * self.density),
        )

    def frame(self, box: Box) -> tuple[int, int, int, int]:
        left, top = self.px(box.x, box.y)
        return (
            left,
            top,
            max(1, round(box.w * self.density)),
            max(1, round(box.h * self.density)),
        )

    def lay(self, mask: Image.Image, at: tuple[int, int], paint: Color) -> None:
        self.put(Image.new("RGB", mask.size, paint[:3]), faded(mask, paint[3]), at)

    def put(self, tile: Image.Image, mask: Image.Image, at: tuple[int, int]) -> None:
        if self.image.mode == "RGB":
            self.image.paste(tile, at, mask)
            return
        left, top = max(0, -at[0]), max(0, -at[1])
        right = min(tile.width, self.image.width - at[0])
        bottom = min(tile.height, self.image.height - at[1])
        if right <= left or bottom <= top:
            return
        tile = tile.convert("RGB")
        tile.putalpha(mask)
        self.image.alpha_composite(
            tile, (at[0] + left, at[1] + top), (left, top, right, bottom)
        )

    def rect(self, box: Box, paint: Color, radius: float = 0) -> None:
        left, top, w, h = self.frame(box)
        self.lay(corner_mask(w, h, radius * self.density), (left, top), paint)

    def shine(self, box: Box, radius: float) -> None:
        """A thin light along the top edge, inside of the box."""
        left, top, w, h = self.frame(box)
        mask = corner_mask(w, h, radius * self.density)
        below = moved(mask, max(1, round(self.density)))
        self.lay(ImageChops.subtract(mask, below), (left, top), (255, 255, 255, 1))

    def shadows(self, box: Box, radius: float, layers: Iterable[Shadow]) -> None:
        """What `box-shadow` draws: only outside of the box."""
        left, top, w, h = self.frame(box)
        d = self.density
        layers = list(layers)
        pad = math.ceil(
            max(s.down + s.blur * 1.5 + max(0, s.spread) for s in layers) * d
        )
        size = (w + 2 * pad, h + 2 * pad)
        inner = corner_mask(w, h, radius * d)
        dark = Image.new("L", size, 0)
        for s in layers:
            by = max(1, round(s.spread * d)) if s.spread > 0 else round(s.spread * d)
            if w + 2 * by < 1 or h + 2 * by < 1:
                continue
            shape = corner_mask(w + 2 * by, h + 2 * by, max(0, radius * d + by))
            one = Image.new("L", size, 0)
            one.paste(shape, (pad - by, pad - by + round(s.down * d)))
            if s.blur:
                one = one.filter(ImageFilter.GaussianBlur(s.blur * d / 2))
            if s.shade[:3] != (0, 0, 0):
                self.lay(
                    faded(self.outside(one, inner, pad), s.alpha),
                    (left - pad, top - pad),
                    s.shade,
                )
                continue
            dark = ImageChops.screen(dark, faded(one, s.alpha))
        self.lay(self.outside(dark, inner, pad), (left - pad, top - pad), (0, 0, 0, 1))

    @staticmethod
    def outside(mask: Image.Image, inner: Image.Image, pad: int) -> Image.Image:
        hole = Image.new("L", mask.size, 255)
        hole.paste(ImageChops.invert(inner), (pad, pad))
        return ImageChops.multiply(mask, hole)

    def picture(
        self, image: Image.Image, box: Box, crop: Box, radii: tuple = (0, 0)
    ) -> None:
        """Show the `crop` of an image, in its own pixels, in `box`. `radii` round the top and the bottom."""
        left, top, w, h = self.frame(box)
        crop = Box(*crop)
        same = abs(crop.w - w) < 1.01 and abs(crop.h - h) < 1.01
        if same:
            x, y = round(crop.x), round(crop.y)
            tile = image.crop((x, y, x + w, y + h))
        else:
            edge = (
                max(0, crop.x),
                max(0, crop.y),
                min(image.width, crop.right),
                min(image.height, crop.bottom),
            )
            tile = image.resize((w, h), Image.Resampling.LANCZOS, box=edge)
        tall = max(radii) * self.density
        mask = corner_mask(w, h, tall)
        if radii[0] != radii[1]:
            mask.paste(255, (0, 0, w, h // 2))
        self.put(tile, mask, (left, top))

    def shape(
        self, box: Box, paint_on: Callable[[ImageDraw.ImageDraw, Callable], None]
    ) -> tuple[Image.Image, tuple[int, int]]:
        left, top = self.px(box.x, box.y)
        w = math.ceil(box.w * self.density) + 1
        h = math.ceil(box.h * self.density) + 1
        fine = Image.new("L", (w * FINE, h * FINE), 0)
        k = self.density * FINE
        ox, oy = (
            self.at[0] + left / self.density,
            self.at[1] + top / self.density,
        )
        paint_on(
            ImageDraw.Draw(fine),
            lambda p: ((p[0] - ox) * k, (p[1] - oy) * k),
        )
        return fine.reduce(FINE), (left, top)

    def dropped(
        self, mask: Image.Image, at: tuple[int, int], k: float, pale: bool
    ) -> None:
        """The two tight shadows below a drawn line."""
        d = self.density
        near, far = (
            ((0.8 * k, 0.4 * k, 0.75), (2.4 * k, 1.6 * k, 0.5))
            if pale
            else ((k, 0.5 * k, 0.22), (3 * k, 1.8 * k, 0.2))
        )

        def shade(shape: Image.Image, down: float, blur: float, alpha: float):
            soft = moved(shape, round(down * d)).filter(
                ImageFilter.GaussianBlur(blur * d / 2)
            )
            return faded(soft, alpha)

        first = shade(mask, *near)
        second = shade(ImageChops.screen(mask, first), *far)
        self.lay(ImageChops.screen(first, second), at, (0, 0, 0, 1))

    def strokes(
        self,
        paths: list[list[Point]],
        paint: Color,
        width: float,
        k: float,
        fills: Iterable[tuple[list[Point], Color]] = (),
        shadow: bool = True,
        fade: tuple[Point, Point] | None = None,
    ) -> None:
        """Lines with round ends and joins, and filled shapes, with one shadow below all of them."""
        fills = list(fills)
        points = [p for path in [*paths, *(f for f, _ in fills)] for p in path]
        if not points:
            return
        box = bounds(points).grown(width / 2 + 8 * k + 2)

        def lines(pen: ImageDraw.ImageDraw, to: Callable) -> None:
            wide = width * self.density * FINE
            for path in paths:
                trace(pen, [to(p) for p in path], wide)

        mask, at = self.shape(box, lines)
        made = [
            (self.shape(box, lambda pen, to, f=f: pen.polygon([to(p) for p in f], fill=255))[0], c)
            for f, c in fills
        ]  # fmt: skip
        whole = mask
        for one, _ in made:
            whole = ImageChops.lighter(whole, one)
        if fade:
            ramp = self.ramp(whole.size, at, *fade)
            whole = ImageChops.multiply(whole, ramp)
            if shadow:
                self.dropped(whole, at, k, light(paint))
            self.lay(whole, at, paint)
            return
        if shadow:
            self.dropped(whole, at, k, light(paint))
        self.lay(mask, at, paint)
        for one, c in made:
            self.lay(one, at, c)

    def ramp(
        self, size: tuple[int, int], at: tuple[int, int], a: Point, b: Point
    ) -> Image.Image:
        """Clear at `a`, nearly solid halfway, solid at `b`."""
        steps = Image.new("L", (1024, 1))
        for i in range(1024):
            t = (i - 256) / 512
            steps.putpixel(
                (i, 0),
                round(255 * max(0, min(1, t * 1.84 if t < 0.5 else 0.84 + 0.16 * t))),
            )
        dx, dy = b[0] - a[0], b[1] - a[1]
        far = (dx * dx + dy * dy) * self.density
        ox = self.at[0] + at[0] / self.density - a[0]
        oy = self.at[1] + at[1] / self.density - a[1]
        begin = (ox * dx + oy * dy) / (dx * dx + dy * dy)
        return steps.transform(
            size,
            Image.Transform.AFFINE,
            (512 * dx / far, 512 * dy / far, 256 + 512 * begin, 0, 0, 0.5),
            Image.Resampling.BILINEAR,
        )

    def text(
        self, x: float, y: float, text: str, kind: Type, paint: Color, tall: float
    ) -> None:
        """One line whose line box starts at `y` and is `tall` high."""
        d = self.density
        fine = round(kind.size * d * FINE)
        runs = kind.runs(text, fine)
        spacing = kind.spacing * fine
        total = sum(w for _, _, w in runs) + spacing * len(text)
        up, below = _face(
            kind.family, 580 if kind.family == "mono" else kind.weight, fine
        ).getmetrics()
        pad = 2 * FINE
        width = math.ceil(total / FINE) + 5
        height = math.ceil((up + below) / FINE) + 4
        mask = Image.new("L", (width * FINE, height * FINE), 0)
        pen = ImageDraw.Draw(mask)
        left, top = self.px(x, y + (tall - (up + below) / FINE / d) / 2)
        cursor = pad
        for run, face, wide in runs:
            if face is None:
                middle, reach = pad + up - fine * 0.27, fine * 0.74
                start = cursor + (wide - reach) / 2
                end, wing, pen_width = start + reach, fine * 0.23, fine * 0.085
                trace(pen, [(start, middle), (end, middle)], pen_width)
                trace(
                    pen,
                    [(end - wing, middle - wing), (end, middle), (end - wing, middle + wing)],
                    pen_width,
                )  # fmt: skip
            elif spacing:
                at = cursor
                for i, char in enumerate(run):
                    pen.text(
                        (at + face.getlength(run[:i]), pad + up),
                        char, font=face, fill=255, anchor="ls",
                    )  # fmt: skip
                    at += spacing
            else:
                pen.text((cursor, pad + up), run, font=face, fill=255, anchor="ls")
            cursor += wide + spacing * len(run)
        self.lay(mask.reduce(FINE), (left - 2, top - 2), paint)


def trace(pen: ImageDraw.ImageDraw, points: list[Point], width: float) -> None:
    pen.line(points, fill=255, width=max(1, round(width)), joint="curve")
    r = width / 2
    for x, y in (points[0], points[-1]):
        pen.ellipse((x - r, y - r, x + r, y + r), fill=255)


def bounds(points: Iterable[Point]) -> Box:
    xs, ys = zip(*points)
    return Box(min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))


def circle(x: float, y: float, r: float) -> list[Point]:
    return [
        (x + r * math.cos(i * math.pi / 24), y + r * math.sin(i * math.pi / 24))
        for i in range(49)
    ]


def quad(a: Point, c: Point, b: Point, count: int = 28) -> list[Point]:
    return [
        tuple(
            (1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r
            for p, q, r in zip(a, c, b)
        )
        for t in (i / count for i in range(count + 1))
    ]


def cubic(a: Point, c: Point, e: Point, b: Point, count: int = 32) -> list[Point]:
    return [
        tuple(
            (1 - t) ** 3 * p + 3 * t * (1 - t) ** 2 * q + 3 * t * t * (1 - t) * r + t**3 * s
            for p, q, r, s in zip(a, c, e, b)
        )
        for t in (i / count for i in range(count + 1))
    ]  # fmt: skip


COUNTS = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "C": 6, "Z": 0}


def flattened(path: str) -> list[list[Point]]:
    """The lines of an SVG path. It knows M, L, H, V, Q, C and Z, also in lower case."""
    lines: list[list[Point]] = []
    for letter, rest in re.findall(r"([A-Za-z])([^A-Za-z]*)", path):
        kind = letter.upper()
        if kind not in COUNTS:
            raise ValueError(letter)
        values = [float(v) for v in re.findall(r"-?\d*\.?\d+(?:e-?\d+)?", rest)]
        if kind == "Z":
            lines[-1].append(lines[-1][0])
            continue
        for i in range(0, len(values), COUNTS[kind]):
            part = values[i : i + COUNTS[kind]]
            x, y = lines[-1][-1] if lines else (0, 0)
            if kind == "H":
                part = [part[0] + (x if letter.islower() else 0), y]
            elif kind == "V":
                part = [x, part[0] + (y if letter.islower() else 0)]
            elif letter.islower():
                part = [v + (x, y)[j % 2] for j, v in enumerate(part)]
            pairs = list(zip(part[::2], part[1::2]))
            if kind == "M" and not i:
                lines.append(pairs)
            elif kind == "Q":
                lines[-1] += quad((x, y), *pairs)[1:]
            elif kind == "C":
                lines[-1] += cubic((x, y), *pairs)[1:]
            else:
                lines[-1] += pairs
    return lines


@dataclass
class Part:
    box: Box | None
    paint: Callable[[Canvas], None] = field(repr=False)
