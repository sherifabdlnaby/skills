#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10.1", "imageio-ffmpeg"]
# ///
import argparse
import base64
import colorsys
import fcntl
import html
import io
import json
import math
import os
import re
import select
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
from string import Template

import imageio_ffmpeg
from PIL import (
    Image,
    ImageChops,
    ImageColor,
    ImageDraw,
    ImageFilter,
    ImageFont,
    ImageStat,
    UnidentifiedImageError,
)

ACCENT = (229, 72, 77)
INK = (17, 19, 24)
WHITE = (255, 255, 255)
MUTED = (155, 161, 166)
DIM = (10, 13, 20, 158)
REDACTED = (28, 32, 36)
NEUTRAL = (125, 133, 144)
SOFT_INK = (28, 32, 36)
RING = (128, 134, 144, 110)
SHADOW = ((1, 2, 90), (7, 9, 100))
LIGHTS = ((255, 95, 87), (254, 188, 46), (40, 200, 64))
FRAME_SHARE = 0.07
BACKDROPS = {
    "ocean": "#5b8def,#7a5af5",
    "sunset": "#ff9a62,#f0508c",
    "mint": "#3ecf8e,#1fb6d5",
    "slate": "#5d6b82,#343e52",
    "paper": "#f3f4f6,#dfe3e8",
    "night": "#262b3a,#11141c",
}

DISPLAY_WIDTH = 900
SUPERSAMPLE = 2
MARGIN = 48
CONTAINER_MARGIN = 24
SMALLEST_CROP = (560, 280)
BUSY_UNDER_LABEL = 12
CHECK_FRAMES = (3, 2)
WIDE_TILE = 2.5
SHEET_WIDTH = 1600

KINDS = ("spotlight", "redact", "box", "step", "arrow")
REGION = "a region. Write X,Y,W,H in CSS pixels. A CSS selector works only when the shot is a URL"
POINT = (
    "a point. Write X,Y in CSS pixels. A CSS selector works only when the shot is a URL"
)

CHROMES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "google-chrome",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
)
PAGE_SIZE = (1280, 800)
PAGE_SCALE = 2
LEAST_SCALE = 2
PAGE_WAIT = 30
STILL_PAGE = "new Promise(r => document.readyState === 'complete' ? r() : addEventListener('load', r)).then(() => document.fonts.ready).then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))"
ELEMENT_SHOWS = "new Promise(done => (function look() { document.querySelector(%s) ? done() : setTimeout(look, 50) })())"
LOCATE = """(specs => specs.map(([spec, labelled]) => {
  for (let cut = spec.length; cut > 0; cut = labelled ? spec.lastIndexOf(":", cut - 1) : -1) {
    let found
    try { found = document.querySelector(spec.slice(0, cut)) } catch { continue }
    const r = found && found.getBoundingClientRect()
    if (r && (r.width || r.height)) return [r.x, r.y, r.width, r.height, spec.slice(cut + 1)]
  }
  return null
}))(%s)"""

STILL_TARGET_KB = 500
PALETTE_LOSS = 6
CLIP_TARGET_KB = 1500
CLIP_TARGET_SECONDS = 12
PAUSE_KEPT = 0.4
CHANGE_CELL = 16
CHANGE_LISTED = 5
LAST_FRAME_HOLD = 1.5

GIF = {
    False: (
        960,
        "fps=12",
        "palettegen=stats_mode=diff",
        "paletteuse=dither=none:diff_mode=rectangle",
    ),
    True: (
        1280,
        "fps=15",
        "palettegen=stats_mode=full",
        "paletteuse=dither=sierra2_4a:diff_mode=rectangle",
    ),
}


class Fail(Exception):
    pass


class Url(str):
    pass


@dataclass(frozen=True)
class Mark:
    kind: str
    rect: tuple[float, float, float, float]
    label: str = ""

    def moved(self, dx: float, dy: float, k: float) -> "Mark":
        x0, y0, x1, y1 = self.rect
        return replace(
            self, rect=((x0 - dx) * k, (y0 - dy) * k, (x1 - dx) * k, (y1 - dy) * k)
        )


@lru_cache
def font(px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.load_default(px)


def numbers(text: str, count: int, what: str) -> list[float]:
    try:
        values = [float(v) for v in text.split(",")]
    except ValueError:
        values = []
    if len(values) != count:
        raise Fail(f"'{text}' is not {what}.")
    return values


def numeric(region: str) -> bool:
    return re.fullmatch(r"[\d.,\s-]+", region) is not None


def selectors(args: argparse.Namespace) -> list[tuple[str, bool]]:
    asked = [
        (spec, kind != "redact")
        for kind in KINDS
        for spec in getattr(args, kind, [])
        if not numeric(spec.partition(":")[0])
    ]
    if args.crop and args.crop != "marks" and not numeric(args.crop):
        asked.append((args.crop, False))
    return asked


def parse_marks(args: argparse.Namespace, located: dict) -> list[Mark]:
    marks = []
    for kind in KINDS:
        for spec in getattr(args, kind):
            region, _, label = spec.partition(":")
            if spec in located:
                x, y, w, h, label = located[spec]
                if kind == "arrow":
                    x, y, w, h = x + w / 2, y + h / 2, 0, 0
            elif kind == "arrow":
                x, y, w, h = *numbers(region, 2, POINT), 0, 0
            else:
                x, y, w, h = numbers(region, 4, REGION)
            if kind in ("arrow", "step") and not label:
                raise Fail(f"--{kind} {spec} has no label. Write --{kind} {spec}:TEXT.")
            k = args.scale
            marks.append(Mark(kind, (x * k, y * k, (x + w) * k, (y + h) * k), label))
    return marks


def crop_box(
    crop: str | None,
    marks: list[Mark],
    size: tuple[int, int],
    scale: float,
    located: dict,
) -> tuple[int, int, int, int]:
    if crop is None:
        return (0, 0, *size)
    if crop == "marks":
        if not marks:
            raise Fail(
                "--crop marks needs a mark. Add --box, --arrow, --step or --spotlight, or write --crop X,Y,W,H."
            )
        pad = MARGIN * scale
        x0 = min(m.rect[0] for m in marks) - pad
        y0 = min(m.rect[1] for m in marks) - pad
        x1 = max(m.rect[2] for m in marks) + pad
        y1 = max(m.rect[3] for m in marks) + pad
        grow_x = max(0, SMALLEST_CROP[0] * scale - (x1 - x0)) / 2
        grow_y = max(0, SMALLEST_CROP[1] * scale - (y1 - y0)) / 2
        x0, y0, x1, y1 = x0 - grow_x, y0 - grow_y, x1 + grow_x, y1 + grow_y
    elif crop in located:
        x, y, w, h = (v * scale for v in located[crop][:4])
        pad = CONTAINER_MARGIN * scale
        x0, y0, x1, y1 = x - pad, y - pad, x + w + pad, y + h + pad
    else:
        x, y, w, h = (v * scale for v in numbers(crop, 4, REGION))
        x0, y0, x1, y1 = x, y, x + w, y + h
    box = (
        max(0, round(x0)),
        max(0, round(y0)),
        min(size[0], round(x1)),
        min(size[1], round(y1)),
    )
    if box[0] >= box[2] or box[1] >= box[3]:
        raise Fail(
            f"--crop {crop} is outside the shot, which is {size[0] / scale:g} x {size[1] / scale:g} CSS pixels at --scale {scale:g}. Check the region and --scale."
        )
    return box


def frame(
    img: Image.Image,
    marks: list[Mark],
    box: tuple[int, int, int, int],
    max_width: int | None,
):
    tile = img.crop(box)
    k = 1.0 if max_width is None else min(1.0, max_width / tile.width)
    if k < 1:
        tile = tile.resize(
            (round(tile.width * k), round(tile.height * k)), Image.Resampling.LANCZOS
        )
    placed = [m.moved(box[0], box[1], k) for m in marks]
    for mark in placed:
        if not overlaps(mark.rect, (0, 0, tile.width, tile.height)) and not (
            0 <= mark.rect[0] <= tile.width and 0 <= mark.rect[1] <= tile.height
        ):
            raise Fail(
                f"The --{mark.kind} mark{f' {mark.label!r}' if mark.label else ''} is outside the picture. Check its region, --scale, and --crop."
            )
    return tile, placed


def backdrop(choice: str, plain: Image.Image):
    if choice == "clear":
        return None
    if choice == "auto":
        small = plain.resize((64, 64))
        palette = small.quantize(32, method=Image.Quantize.MEDIANCUT)
        rgb = palette.getpalette()

        def vivid(entry: tuple[int, int]) -> float:
            color = rgb[entry[1] * 3 : entry[1] * 3 + 3]
            return (max(color) - min(color)) * entry[0] ** 0.5

        index = max(palette.getcolors(), key=vivid)[1]
        hue, _, saturation = colorsys.rgb_to_hls(
            *(v / 255 for v in rgb[index * 3 : index * 3 + 3])
        )
        lightness, cap = (
            (0.72, 0.70)
            if ImageStat.Stat(small.convert("L")).mean[0] < 110
            else (0.46, 0.60)
        )
        return tuple(
            tuple(
                round(v * 255)
                for v in colorsys.hls_to_rgb(
                    (hue + turn) % 1, lightness, min(cap, saturation)
                )
            )
            for turn in (0, 0.12)
        )
    try:
        colors = [
            ImageColor.getrgb(c) for c in BACKDROPS.get(choice, choice).split(",")
        ]
    except ValueError:
        raise Fail(
            f"'{choice}' is not a backdrop. Write auto, clear, one of {', '.join(BACKDROPS)}, a color (#0ea5e9), or two colors for a gradient (#0ea5e9,#6366f1)."
        ) from None
    return colors[0], colors[-1]


def badge(
    d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, number: int, z: float
) -> None:
    d.ellipse((cx - r - z, cy - r - z, cx + r + z, cy + r + z), fill=WHITE)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ACCENT)
    d.text(
        (cx, cy),
        str(number),
        font=font(round(r * 1.25)),
        fill=WHITE,
        anchor="mm",
        stroke_width=round(z / 3),
        stroke_fill=WHITE,
    )


def legend(
    caption: str | None, marks: list[Mark], beside: bool
) -> list[tuple[int | None, str]]:
    items: list[tuple[int | None, str]] = [(None, caption)] if caption else []
    steps = [] if beside else [m for m in marks if m.kind == "step"]
    return items + [(i, m.label) for i, m in enumerate(steps, 1)]


def legend_strip(
    items: list[tuple[int | None, str]], width: int, u: float, ink: tuple[int, int, int]
) -> Image.Image | None:
    if not items:
        return None
    z = u * SUPERSAMPLE
    text_font = font(round(15 * z))
    measure = ImageDraw.Draw(Image.new("L", (1, 1)))
    lines: list[list[tuple[int | None, str, float]]] = []
    for number, text in items:
        wide = measure.textlength(text, font=text_font) + (30 * z if number else 0)
        if wide > width * SUPERSAMPLE:
            raise Fail(
                f"The text '{text}' is wider than the picture. Shorten it, or crop wider."
            )
        if (
            not lines
            or number is None
            or lines[-1][0][0] is None
            or sum(w + 28 * z for *_, w in lines[-1]) + wide > width * SUPERSAMPLE
        ):
            lines.append([])
        lines[-1].append((number, text, wide))
    row = round(40 * u)
    layer = Image.new(
        "RGBA", (width * SUPERSAMPLE, row * SUPERSAMPLE * len(lines)), (0, 0, 0, 0)
    )
    d = ImageDraw.Draw(layer)
    for index, line in enumerate(lines):
        x, cy = 0.0, (index + 0.5) * row * SUPERSAMPLE
        for number, text, wide in line:
            if number:
                badge(d, x + 11 * z, cy, 10 * z, number, z)
            d.text(
                (x + (30 * z if number else 0), cy),
                text,
                font=text_font,
                fill=ink,
                anchor="lm",
            )
            x += wide + 28 * z
    return (
        layer.convert("RGBa")
        .resize((width, row * len(lines)), Image.Resampling.LANCZOS)
        .convert("RGBA")
    )


def with_bar(img: Image.Image, items: list[tuple[int | None, str]]) -> Image.Image:
    u = max(1.0, img.width / DISPLAY_WIDTH)
    strip = legend_strip(items, img.width - round(32 * u), u, WHITE)
    if strip is None:
        return img
    canvas = Image.new("RGB", (img.width, img.height + strip.height), INK)
    canvas.paste(img, (0, 0))
    canvas.paste(strip, (round(16 * u), img.height), strip)
    return canvas


def mount(
    shot: Image.Image,
    css: float,
    lights: bool,
    tones,
    items: list[tuple[int | None, str]],
) -> Image.Image:
    bar = round(28 * css) if lights else 0
    body = Image.new(
        "RGB",
        (shot.width, shot.height + bar),
        shot.resize((1, 1), box=(0, 0, shot.width, 1)).getpixel((0, 0)),
    )
    body.paste(shot, (0, bar))
    if lights:
        z = css * SUPERSAMPLE
        strip = Image.new(
            "RGB", (round(68 * z), bar * SUPERSAMPLE), body.getpixel((0, 0))
        )
        d = ImageDraw.Draw(strip)
        for i, color in enumerate(LIGHTS):
            cx = (20 + 20 * i) * z
            d.ellipse((cx - 6 * z, 8 * z, cx + 6 * z, 20 * z), fill=color)
        body.paste(
            strip.resize((strip.width // SUPERSAMPLE, bar), Image.Resampling.LANCZOS),
            (0, 0),
        )

    pad = round(body.width * FRAME_SHARE)
    u = max(1.0, (body.width + 2 * pad) / DISPLAY_WIDTH)
    ink = (
        NEUTRAL
        if tones is None
        else WHITE
        if sum(w * v for w, v in zip((0.299, 0.587, 0.114), tones[1])) < 150
        else SOFT_INK
    )
    caption = legend_strip(items, body.width, u, ink)
    size = (
        body.width + 2 * pad,
        body.height + 2 * pad + (caption.height if caption else 0),
    )
    if tones is None:
        sheet = Image.new("RGBA", size, (0, 0, 0, 0))
    else:
        down = Image.linear_gradient("L")
        slope = ImageChops.add(down, down.rotate(90), scale=2).resize(
            size, Image.Resampling.BILINEAR
        )
        sheet = Image.composite(
            Image.new("RGB", size, tones[1]), Image.new("RGB", size, tones[0]), slope
        ).convert("RGBA")

    q = 2
    shade = Image.new("L", (size[0] // q, size[1] // q), 0)
    for drop, blur, strength in SHADOW:
        cast = Image.new("L", shade.size, 0)
        ImageDraw.Draw(cast).rounded_rectangle(
            (
                pad / q,
                (pad + drop * css) / q,
                (pad + body.width) / q,
                (pad + body.height + drop * css) / q,
            ),
            radius=10 * css / q,
            fill=strength,
        )
        shade = ImageChops.add(
            shade, cast.filter(ImageFilter.GaussianBlur(blur * css / q))
        )
    black = Image.new("L", size, 0)
    sheet = Image.alpha_composite(
        sheet,
        Image.merge(
            "RGBA", (black, black, black, shade.resize(size, Image.Resampling.BILINEAR))
        ),
    )

    def rounded(width: int, height: int, radius: float, fill: int) -> Image.Image:
        mask = Image.new("L", (width * SUPERSAMPLE, height * SUPERSAMPLE), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            (0, 0, mask.width - 1, mask.height - 1),
            radius=radius * SUPERSAMPLE,
            fill=fill,
        )
        return mask.resize((width, height), Image.Resampling.LANCZOS)

    sheet.paste(
        RING[:3],
        (pad - 1, pad - 1),
        rounded(body.width + 2, body.height + 2, 10 * css + 1, RING[3]),
    )
    sheet.paste(body, (pad, pad), rounded(body.width, body.height, 10 * css, 255))
    if caption:
        sheet.alpha_composite(caption, (pad, pad + body.height + pad // 2))
    return sheet if tones is None else sheet.convert("RGB")


def overlaps(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def draw(
    img: Image.Image, marks: list[Mark], display_width: float, steps_beside: bool
) -> Image.Image:
    if not marks:
        return img, []
    u = max(1.0, img.width / display_width)
    z = u * SUPERSAMPLE
    label_font = font(round(14 * z))
    measure = ImageDraw.Draw(Image.new("L", (1, 1)))
    layer = Image.new(
        "RGBA", (img.width * SUPERSAMPLE, img.height * SUPERSAMPLE), (0, 0, 0, 0)
    )
    d = ImageDraw.Draw(layer)
    bounds = layer.size
    busy_source = img.convert("L")

    marks = [m.moved(0, 0, SUPERSAMPLE) for m in marks]
    pad = 6 * z
    outlines = {
        id(m): (m.rect[0] - pad, m.rect[1] - pad, m.rect[2] + pad, m.rect[3] + pad)
        for m in marks
    }
    taken = list(outlines.values())
    spilled = []
    tall, gap = 26 * z, 6 * z

    def wide(text: str, number: int | None) -> float:
        return (
            measure.textlength(text, font=label_font)
            + 16 * z
            + (22 * z if number else 0)
        )

    def pill(candidates, text: str, number: int | None = None, movable=False):
        w = wide(text, number)
        best = None
        for x, y in candidates:
            r = (x, y, x + w, y + tall)
            if r[0] < 0 or r[1] < 0 or r[2] > bounds[0] or r[3] > bounds[1]:
                continue
            under = busy_source.crop(tuple(round(v / SUPERSAMPLE) for v in r))
            cost = ImageStat.Stat(under).stddev[0] + 1000 * any(
                overlaps(r, t) for t in taken
            )
            if best is None or cost < best[0]:
                best = (cost, r)
        if movable and (best is None or best[0] > BUSY_UNDER_LABEL):
            spilled.append(text)
            print(f"label '{text}' is under the picture: no free side had room")
            return None
        if best is None:
            raise Fail(
                f"No room for the label '{text}'. Crop wider, or use a shorter label."
            )
        if best[0] > BUSY_UNDER_LABEL:
            warn(
                f"The label '{text}' covers part of the picture: no free side had room. Crop wider, shorten the label, or say it in --caption."
            )
        r = best[1]
        taken.append(r)
        d.rounded_rectangle(r, radius=tall / 2 if number else 6 * z, fill=ACCENT)
        if number:
            badge(d, r[0] + tall / 2, (r[1] + r[3]) / 2, 9 * z, number, z)
        d.text(
            (r[0] + (30 * z if number else 8 * z), (r[1] + r[3]) / 2),
            text,
            font=label_font,
            fill=WHITE,
            anchor="lm",
            stroke_width=round(z / 3),
            stroke_fill=WHITE,
        )
        return r

    def beside(o, text: str, number: int | None = None):
        w = wide(text, number)
        return [
            (o[0], o[1] - gap - tall),
            (o[2] - w, o[1] - gap - tall),
            (o[0], o[3] + gap),
            (o[2] - w, o[3] + gap),
            (o[2] + gap, o[1]),
            (o[0] - gap - w, o[1]),
        ]

    spotlights = [m for m in marks if m.kind == "spotlight"]
    if spotlights:
        d.rectangle((0, 0, *bounds), fill=DIM)
        for m in spotlights:
            d.rounded_rectangle(outlines[id(m)], radius=10 * z, fill=(0, 0, 0, 0))
            d.rounded_rectangle(
                outlines[id(m)], radius=10 * z, outline=WHITE, width=round(2 * z)
            )
    for m in marks:
        if m.kind in ("box", "step"):
            d.rounded_rectangle(
                outlines[id(m)], radius=8 * z, outline=ACCENT, width=round(3 * z)
            )
    for m in marks:
        if m.kind in ("box", "spotlight") and m.label:
            pill(beside(outlines[id(m)], m.label), m.label, movable=True)
        if m.kind == "arrow":
            tx, ty = m.rect[:2]
            w, reach = wide(m.label, None), 40 * z
            around = [
                (1, 1),
                (1, -1),
                (-1, 1),
                (-1, -1),
                (1, 0),
                (-1, 0),
                (0, 1),
                (0, -1),
            ]
            r = pill(
                [
                    (
                        tx + dx * (reach + w / 2) - w / 2,
                        ty + dy * (reach + tall / 2) - tall / 2,
                    )
                    for dx, dy in around
                ],
                m.label,
            )
            sx, sy = min(max(tx, r[0]), r[2]), min(max(ty, r[1]), r[3])
            angle = math.atan2(ty - sy, tx - sx)
            ex, ey = tx - 5 * z * math.cos(angle), ty - 5 * z * math.sin(angle)
            head = 12 * z
            d.line(
                (
                    sx,
                    sy,
                    ex - head * 0.8 * math.cos(angle),
                    ey - head * 0.8 * math.sin(angle),
                ),
                fill=ACCENT,
                width=round(3 * z),
            )
            d.polygon(
                [(ex, ey)]
                + [
                    (ex - head * math.cos(angle + s), ey - head * math.sin(angle + s))
                    for s in (0.45, -0.45)
                ],
                fill=ACCENT,
            )
    for number, m in enumerate((m for m in marks if m.kind == "step"), 1):
        o, r = outlines[id(m)], 11 * z
        if steps_beside:
            pill(beside(o, m.label, number), m.label, number)
        else:
            badge(d, max(o[0], r + z), max(o[1], r + z), r, number, z)

    small = (
        layer.convert("RGBa").resize(img.size, Image.Resampling.LANCZOS).convert("RGBA")
    )
    return Image.alpha_composite(img.convert("RGBA"), small).convert("RGB"), spilled


def kb(path: Path) -> float:
    return path.stat().st_size / 1024


def warn(text: str) -> None:
    print(f"warning: {text}", file=sys.stderr)


def staging(out: Path) -> Path:
    return out.with_name(f"{out.stem}.{os.getpid()}.tmp{out.suffix}")


def save_image(img: Image.Image, out: Path, gradient: bool = False) -> None:
    tmp = staging(out)
    if out.suffix == ".webp":
        img.save(tmp, lossless=True, method=4)
    elif out.suffix == ".png" and (gradient or img.mode == "RGBA"):
        img.save(tmp, optimize=True)
    elif out.suffix == ".png":
        flat = img.quantize(
            256, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE
        )
        loss = max(
            worst
            for _, worst in ImageStat.Stat(
                ImageChops.difference(img, flat.convert("RGB"))
            ).extrema
        )
        (flat if loss <= PALETTE_LOSS else img).save(tmp, optimize=True)
    else:
        raise Fail(f"{out.name}: write a .png or a .webp. JPEG smears text.")
    os.replace(tmp, out)
    if kb(out) > STILL_TARGET_KB:
        warn(
            f"{out.name} is {kb(out):.0f} KB. Target: {STILL_TARGET_KB} KB. Crop to the subject (--crop marks), or write a .webp."
        )


def warn_if_blurry(out: Path, source_scale: float, scale: float) -> None:
    if source_scale < LEAST_SCALE:
        warn(
            f"{out.name} comes from a shot at {source_scale:g}x, and text looks blurry under {LEAST_SCALE}x. Take the shot at a device pixel ratio of {LEAST_SCALE}, and pass --scale {LEAST_SCALE}."
        )
    elif scale < LEAST_SCALE:
        warn(
            f"{out.name} shows the page at {scale:.1f}x, and text looks blurry under {LEAST_SCALE}x. Remove --width, and crop to the subject to make the file smaller."
        )


def report(out: Path, detail: str, started: float) -> None:
    print(
        f"{out}  {detail}  {kb(out):.0f} KB  {(time.perf_counter() - started) * 1000:.0f} ms"
    )


def redacted(img: Image.Image, marks: list[Mark]) -> Image.Image:
    covered = img.copy()
    for mark in marks:
        if mark.kind == "redact":
            x0, y0, x1, y1 = mark.rect
            ImageDraw.Draw(covered).rectangle(
                (math.floor(x0), math.floor(y0), math.ceil(x1), math.ceil(y1)),
                fill=REDACTED,
            )
    return covered


def open_shot(path: Path) -> Image.Image:
    try:
        return Image.open(path).convert("RGB")
    except UnidentifiedImageError:
        raise Fail(f"{path} is not an image. Give a .png or a .webp.") from None


def browse(
    url: str, args: argparse.Namespace, asked: list[tuple[str, bool]]
) -> tuple[Image.Image, dict]:
    chrome = next(
        (
            found
            for name in (os.environ.get("CHROME"), *CHROMES)
            if name and (found := shutil.which(name))
        ),
        None,
    )
    if chrome is None:
        raise Fail(
            "No Chrome, Chromium, Edge or Brave on this machine. Take the shot with your browser tool and give the .png, or set CHROME to a browser's path."
        )
    commands_in, commands = os.pipe()
    replies, replies_out = os.pipe()
    theirs = [fcntl.fcntl(fd, fcntl.F_DUPFD, 10) for fd in (commands_in, replies_out)]
    deadline = time.monotonic() + PAGE_WAIT
    unread = b""
    sent = 0

    def call(method: str, session: str | None = None, **params):
        nonlocal sent, unread
        sent += 1
        message = {"id": sent, "method": method, "params": params}
        if session:
            message["sessionId"] = session
        os.write(commands, json.dumps(message).encode() + b"\0")
        while True:
            while b"\0" in unread:
                raw, unread = unread.split(b"\0", 1)
                reply = json.loads(raw)
                if reply.get("id") == sent:
                    if "error" in reply:
                        raise Fail(
                            f"Chrome refused {method}: {reply['error']['message']}. Check the URL and the page flags."
                        )
                    return reply["result"]
            if not select.select(
                [replies], [], [], max(0, deadline - time.monotonic())
            )[0]:
                raise Fail(
                    f"{url} was not ready in {PAGE_WAIT} s. Check that the app runs, and that --wait-for names an element that appears."
                )
            chunk = os.read(replies, 1 << 20)
            if not chunk:
                said = log.read_text(errors="replace").strip().splitlines()
                raise Fail(
                    f"{Path(chrome).name} stopped before it took the shot{': ' + said[-1] if said else ''}. Take the shot with your browser tool and give the .png."
                )
            unread += chunk

    def evaluate(expression: str):
        result = call(
            "Runtime.evaluate",
            page,
            expression=expression,
            awaitPromise=True,
            returnByValue=True,
        )
        if "exceptionDetails" in result:
            problem = result["exceptionDetails"]["exception"]["description"]
            raise Fail(
                f"The page raised an error: {problem.splitlines()[0].rstrip('.')}. Check the selector of --wait-for."
            )
        return result["result"].get("value")

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        log = Path(profile) / "chrome.log"
        with log.open("wb") as errors:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    f"import os, sys; os.dup2({theirs[0]}, 3); os.dup2({theirs[1]}, 4); os.execv(sys.argv[1], sys.argv[1:])",
                    chrome,
                    "--headless=new",
                    "--remote-debugging-pipe",
                    f"--user-data-dir={profile}",
                    "--no-first-run",
                    "--hide-scrollbars",
                    "about:blank",
                ],
                pass_fds=theirs,
                stderr=errors,
            )
        for fd in (commands_in, replies_out, *theirs):
            os.close(fd)
        try:
            target = call("Target.createTarget", url="about:blank")["targetId"]
            page = call("Target.attachToTarget", targetId=target, flatten=True)[
                "sessionId"
            ]
            call(
                "Emulation.setDeviceMetricsOverride",
                page,
                width=args.size[0],
                height=args.size[1],
                deviceScaleFactor=args.scale,
                mobile=False,
            )
            call(
                "Emulation.setEmulatedMedia",
                page,
                features=[
                    {"name": "prefers-reduced-motion", "value": "reduce"},
                    {
                        "name": "prefers-color-scheme",
                        "value": "dark" if args.dark else "light",
                    },
                ],
            )
            refused = call("Page.navigate", page, url=url).get("errorText")
            if refused:
                raise Fail(f"Can't open {url}: {refused}. Check that the app runs.")
            if args.wait_for:
                evaluate(ELEMENT_SHOWS % json.dumps(args.wait_for))
            evaluate(STILL_PAGE)
            places = evaluate(LOCATE % json.dumps(asked))
            for (spec, _), place in zip(asked, places):
                if place is None:
                    raise Fail(
                        f"Nothing visible on {url} matches '{spec}'. Check the selector, or write the region as X,Y,W,H."
                    )
            data = call("Page.captureScreenshot", page, format="png")["data"]
            call("Browser.close")
            try:
                process.wait(5)
            except subprocess.TimeoutExpired:
                pass
        finally:
            if process.poll() is None:
                process.kill()
            process.wait()
            os.close(commands)
            os.close(replies)
    shot = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")
    return shot, {spec: place for (spec, _), place in zip(asked, places)}


def take(args: argparse.Namespace, *sources) -> tuple[list[Image.Image], dict]:
    if args.scale is None:
        args.scale = PAGE_SCALE if any(isinstance(s, Url) for s in sources) else 1
    shots, located = [], {}
    for origin in sources:
        if isinstance(origin, Url):
            asked = selectors(args) if origin is sources[-1] else []
            shot, located = browse(origin, args, asked)
            shots.append(shot)
        else:
            shots.append(open_shot(origin))
    return shots, located


def still(args: argparse.Namespace) -> None:
    started = time.perf_counter()
    (img,), located = take(args, args.image)
    marks = parse_marks(args, located)
    img = redacted(img, marks)
    style = args.frame or ("none" if args.crop else "mac")
    box = crop_box(args.crop, marks, img.size, args.scale, located)
    tile, placed = frame(
        img,
        marks,
        box,
        round(args.width / (1 + 2 * FRAME_SHARE))
        if args.width and style != "none"
        else args.width,
    )
    scale = args.scale * tile.width / (box[2] - box[0])
    beside = args.step_text == "beside"
    shot, spilled = draw(tile, placed, DISPLAY_WIDTH, beside)
    items = legend(args.caption, placed, beside) + [(None, text) for text in spilled]
    if style == "none":
        result = with_bar(shot, items)
    else:
        tones = backdrop(args.backdrop, tile)
        result = mount(
            shot,
            scale,
            style == "mac",
            tones,
            items,
        )
        used = (
            "clear" if tones is None else ",".join("#%02x%02x%02x" % t for t in tones)
        )
    save_image(result, args.out, gradient=style != "none")
    warn_if_blurry(args.out, args.scale, scale)
    report(
        args.out,
        f"{result.width}x{result.height}"
        + (f"  backdrop {used}" if style != "none" else ""),
        started,
    )


def pair(args: argparse.Namespace) -> None:
    started = time.perf_counter()
    (before, after), located = take(args, args.before, args.after)
    if before.size != after.size:
        raise Fail(
            f"Before is {before.size[0]}x{before.size[1]} and after is {after.size[0]}x{after.size[1]}. Take both shots at the same viewport size and scale."
        )
    marks = parse_marks(args, located)
    before, after = redacted(before, marks), redacted(after, marks)
    box = crop_box(args.crop, marks, after.size, args.scale, located)
    layout = args.layout or (
        "vertical"
        if (box[2] - box[0]) / (box[3] - box[1]) >= WIDE_TILE
        else "horizontal"
    )
    stacked = layout == "vertical"
    natural = (box[2] - box[0]) * (1 if stacked else 2)
    width = min(args.width or natural, natural)
    u = max(1.0, width / DISPLAY_WIDTH)
    gap, head = round(12 * u), round(34 * u)
    tile_width = args.width and (args.width if stacked else (args.width - gap) // 2)
    display = DISPLAY_WIDTH if stacked else DISPLAY_WIDTH / 2
    left, _ = frame(before, [], box, tile_width)
    right, placed = frame(after, marks, box, tile_width)
    beside = args.step_text == "beside"
    right, spilled = draw(right, placed, display, beside)
    offset = (0, left.height + head + gap) if stacked else (left.width + gap, 0)
    sheet = Image.new(
        "RGB", (offset[0] + right.width, offset[1] + head + right.height), INK
    )
    d = ImageDraw.Draw(sheet)
    for title, tile, (x, y) in (("Before", left, (0, 0)), ("After", right, offset)):
        d.text(
            (x + round(12 * u), y + head / 2),
            title,
            font=font(round(16 * u)),
            fill=WHITE,
            anchor="lm",
        )
        sheet.paste(tile, (x, y + head))
    result = with_bar(
        sheet, legend(args.caption, placed, beside) + [(None, text) for text in spilled]
    )
    save_image(result, args.out)
    warn_if_blurry(args.out, args.scale, args.scale * right.width / (box[2] - box[0]))
    report(args.out, f"{result.width}x{result.height} {layout}", started)


COMPARE_PAGE = Template("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title</title>
<style>
:root { color-scheme: light dark; --fg: #1f2328; --muted: #59636e; --line: #d1d9e0; --bg: #ffffff; --panel: #f6f8fa; --accent: #e5484d; }
@media (prefers-color-scheme: dark) { :root { --fg: #f0f6fc; --muted: #9198a1; --line: #3d444d; --bg: #0d1117; --panel: #151b23; } }
* { box-sizing: border-box; }
body { margin: 0; padding: 16px; background: var(--bg); color: var(--fg); font: 14px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
h1 { font-size: 16px; margin: 0 0 2px; }
p { margin: 0; color: var(--muted); }
.state { position: absolute; opacity: 0; pointer-events: none; }
.bar { display: flex; flex-wrap: wrap; gap: 6px 16px; align-items: center; margin: 12px 0; }
.group { display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }
.group label { padding: 5px 12px; cursor: pointer; color: var(--muted); user-select: none; }
.group label + label { border-left: 1px solid var(--line); }
#m-slide:checked ~ .bar label[for=m-slide], #m-side:checked ~ .bar label[for=m-side], #m-fade:checked ~ .bar label[for=m-fade], #m-diff:checked ~ .bar label[for=m-diff],
#z-fit:checked ~ .bar label[for=z-fit], #z-full:checked ~ .bar label[for=z-full] { background: var(--panel); color: var(--fg); font-weight: 600; }
#m-slide:focus-visible ~ .bar label[for=m-slide], #m-side:focus-visible ~ .bar label[for=m-side], #m-fade:focus-visible ~ .bar label[for=m-fade], #m-diff:focus-visible ~ .bar label[for=m-diff],
#z-fit:focus-visible ~ .bar label[for=z-fit], #z-full:focus-visible ~ .bar label[for=z-full] { outline: 2px solid var(--accent); outline-offset: -2px; }
.note { display: none; }
#m-diff:checked ~ .bar .note { display: inline; }
.stage { overflow: auto; border: 1px solid var(--line); border-radius: 8px; background: var(--panel); }
.frame { position: relative; width: 100%; --split: 50%; --mix: 0.5; isolation: isolate; }
#z-full:checked ~ .stage .frame { width: ${width}px; }
.frame img { display: block; width: 100%; height: auto; }
.after { position: absolute; inset: 0; }
#m-slide:checked ~ .stage .after { clip-path: inset(0 0 0 var(--split)); }
#m-fade:checked ~ .stage .after { opacity: var(--mix); }
#m-diff:checked ~ .stage .after { mix-blend-mode: difference; }
#m-side:checked ~ .stage .frame { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
#m-side:checked ~ .stage .after { position: static; }
.range { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: ew-resize; }
.handle { position: absolute; top: 0; bottom: 0; left: var(--split); width: 2px; margin-left: -1px; background: var(--accent); pointer-events: none; }
.handle::after { content: ""; position: absolute; top: 50%; left: 50%; width: 28px; height: 28px; margin: -14px; border-radius: 50%; background: var(--accent); border: 2px solid #fff; box-shadow: 0 1px 4px rgba(0, 0, 0, .35); }
.range:focus-visible ~ .handle::after { outline: 3px solid var(--fg); outline-offset: 2px; }
#m-side:checked ~ .stage .range, #m-diff:checked ~ .stage .range, #m-side:checked ~ .stage .handle, #m-diff:checked ~ .stage .handle, #m-fade:checked ~ .stage .handle::before { display: none; }
#m-fade:checked ~ .stage .handle { background: none; }
.tag { position: absolute; top: 8px; padding: 2px 8px; border-radius: 6px; background: rgba(17, 19, 24, .78); color: #fff; font-size: 12px; pointer-events: none; }
.tag.b { left: 8px; }
.tag.a { right: 8px; }
#m-diff:checked ~ .stage .tag { display: none; }
</style>
</head>
<body>
<h1>$title</h1>
<p>$summary</p>
<input class="state" type="radio" name="m" id="m-slide" checked>
<input class="state" type="radio" name="m" id="m-side">
<input class="state" type="radio" name="m" id="m-fade">
<input class="state" type="radio" name="m" id="m-diff">
<input class="state" type="radio" name="z" id="z-fit" checked>
<input class="state" type="radio" name="z" id="z-full">
<div class="bar">
  <span class="group"><label for="m-slide">Slider</label><label for="m-side">Side by side</label><label for="m-fade">Fade</label><label for="m-diff">Difference</label></span>
  <span class="group"><label for="z-fit">Fit</label><label for="z-full">Actual size</label></span>
  <span class="note">Black is identical. Any color is a changed pixel.</span>
</div>
<div class="stage">
  <div class="frame">
    <img src="data:image/webp;base64,$before" alt="$before_label">
    <img class="after" src="data:image/webp;base64,$after" alt="$after_label">
    <input class="range" type="range" min="0" max="100" step="0.1" value="50" aria-label="Move between before and after"
      oninput="this.parentElement.style.setProperty('--split', this.value + '%'); this.parentElement.style.setProperty('--mix', this.value / 100)">
    <div class="handle"></div>
    <span class="tag b">$before_label</span>
    <span class="tag a">$after_label</span>
  </div>
</div>
</body>
</html>
""")


def changes(
    before: Image.Image, after: Image.Image
) -> tuple[float, list[tuple[int, int, int, int]]]:
    bands = ImageChops.difference(before, after).split()
    mask = ImageChops.lighter(ImageChops.lighter(bands[0], bands[1]), bands[2]).point(
        lambda v: 255 if v else 0
    )
    share = 1 - mask.histogram()[0] / (mask.width * mask.height)
    cells = mask.reduce(CHANGE_CELL)
    lit = cells.load()
    seen: set[tuple[int, int]] = set()
    regions = []
    for y in range(cells.height):
        for x in range(cells.width):
            if not lit[x, y] or (x, y) in seen:
                continue
            seen.add((x, y))
            stack, x0, y0, x1, y1 = [(x, y)], x, y, x, y
            while stack:
                cx, cy = stack.pop()
                x0, y0, x1, y1 = min(x0, cx), min(y0, cy), max(x1, cx), max(y1, cy)
                for nx in range(max(0, cx - 2), min(cells.width, cx + 3)):
                    for ny in range(max(0, cy - 2), min(cells.height, cy + 3)):
                        if lit[nx, ny] and (nx, ny) not in seen:
                            seen.add((nx, ny))
                            stack.append((nx, ny))
            regions.append(
                (
                    x0 * CHANGE_CELL,
                    y0 * CHANGE_CELL,
                    min(mask.width, (x1 + 1) * CHANGE_CELL),
                    min(mask.height, (y1 + 1) * CHANGE_CELL),
                )
            )
    return share, sorted(
        regions, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]), reverse=True
    )


def compare(args: argparse.Namespace) -> None:
    started = time.perf_counter()
    if args.out.suffix != ".html":
        raise Fail(f"{args.out.name}: write a .html file.")
    (before, after), located = take(args, args.before, args.after)
    if before.size != after.size:
        raise Fail(
            f"Before is {before.size[0]}x{before.size[1]} and after is {after.size[0]}x{after.size[1]}. Take both shots at the same viewport size and scale."
        )
    box = crop_box(args.crop, [], after.size, args.scale, located)
    before, after = before.crop(box), after.crop(box)
    share, regions = changes(before, after)
    if not regions:
        print(
            f"Before and after are identical: all {before.width * before.height:,} pixels match ({before.width}x{before.height}). No page is written. For a change with no visible effect, this line is the proof. If you expected a difference, check that the two shots come from different builds."
        )
        return

    def encoded(img: Image.Image) -> str:
        data = io.BytesIO()
        img.save(data, "WEBP", lossless=True, method=4)
        return base64.b64encode(data.getvalue()).decode()

    places = [
        ",".join(
            f"{v / args.scale:g}" for v in (box[0] + x0, box[1] + y0, x1 - x0, y1 - y0)
        )
        for x0, y0, x1, y1 in regions
    ]
    summary = f"{share:.1%} of the pixels changed, in {len(regions)} region{'s' if len(regions) > 1 else ''}. {after.width}x{after.height} pixels, lossless."
    page = COMPARE_PAGE.substitute(
        title=html.escape(args.title),
        summary=html.escape(f"{args.caption} {summary}" if args.caption else summary),
        before=encoded(before),
        after=encoded(after),
        before_label=html.escape(args.before_label),
        after_label=html.escape(args.after_label),
        width=round(after.width / args.scale),
    )
    tmp = staging(args.out)
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, args.out)
    warn_if_blurry(args.out, args.scale, args.scale)
    report(args.out, f"{after.width}x{after.height}  {share:.1%} changed", started)
    print(
        "changed regions (X,Y,W,H): "
        + "  ".join(places[:CHANGE_LISTED])
        + (
            f"  and {len(places) - CHANGE_LISTED} more"
            if len(places) > CHANGE_LISTED
            else ""
        )
    )


def capture(args: argparse.Namespace) -> None:
    started = time.perf_counter()
    if args.out.suffix != ".png":
        raise Fail(f"{args.out.name}: write a .png. The shot stays untouched.")
    args.scale = args.scale or PAGE_SCALE
    shot, located = browse(args.url, args, [(spec, False) for spec in args.selector])
    tmp = staging(args.out)
    shot.save(tmp)
    os.replace(tmp, args.out)
    warn_if_blurry(args.out, args.scale, args.scale)
    report(
        args.out,
        f"{args.size[0]}x{args.size[1]} CSS pixels at --scale {args.scale:g}",
        started,
    )
    for spec, place in located.items():
        print(f"{spec}: " + ",".join(f"{v:g}" for v in place[:4]))


def sheet(args: argparse.Namespace) -> None:
    started = time.perf_counter()
    if args.out.suffix != ".png":
        raise Fail(f"{args.out.name}: write a .png.")
    count = len(args.images)
    columns = args.columns or (count if count <= 3 else 2 if count == 4 else 3)
    gap, head = 16, 30
    cell = (SHEET_WIDTH - gap) // columns - gap
    tiles = []
    for path in args.images:
        try:
            tile = Image.open(path).convert("RGBA")
        except UnidentifiedImageError:
            raise Fail(f"{path} is not an image. Give a .png or a .webp.") from None
        if tile.width > cell:
            tile = tile.resize(
                (cell, round(tile.height * cell / tile.width)), Image.Resampling.LANCZOS
            )
        tiles.append(tile)
    rows = [tiles[i : i + columns] for i in range(0, count, columns)]
    heights = [head + max(t.height for t in row) + gap for row in rows]
    board = Image.new(
        "RGB", (gap + columns * (cell + gap), gap + sum(heights)), SOFT_INK
    )
    for index, (path, tile) in enumerate(zip(args.images, tiles)):
        x = gap + (index % columns) * (cell + gap)
        y = gap + sum(heights[: index // columns])
        name = Image.new("RGB", (cell, head), SOFT_INK)
        ImageDraw.Draw(name).text(
            (0, head / 2),
            f"{index + 1}. {path.name}",
            font=font(15),
            fill=WHITE,
            anchor="lm",
        )
        board.paste(name, (x, y))
        board.paste(tile, (x, y + head), tile)
    tmp = staging(args.out)
    board.save(tmp, optimize=True)
    os.replace(tmp, args.out)
    report(args.out, f"{board.width}x{board.height}  {count} pictures", started)


def run(cmd: list[str]) -> str:
    done = subprocess.run(cmd, capture_output=True, text=True)
    if done.returncode:
        problem = done.stderr.strip().splitlines() or ["it printed no error"]
        raise Fail(
            f"{Path(cmd[0]).name} failed: {problem[-1]}. Check that the recording plays."
        )
    return done.stdout


def probe(path: Path) -> tuple[int, int, float]:
    try:
        frames = imageio_ffmpeg.read_frames(str(path))
        meta = next(frames)
    except OSError:
        raise Fail(
            f"{path} is not a video. Give a recording as .mp4, .webm or .mov."
        ) from None
    frames.close()
    return (*meta["source_size"], meta["duration"])


def even(value: float) -> int:
    return round(value / 2) * 2


def clip(args: argparse.Namespace) -> None:
    started = time.perf_counter()
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    gif = args.out.suffix == ".gif"
    if args.out.suffix not in (".mp4", ".gif"):
        raise Fail(
            f"{args.out.name}: write a .mp4 (for a PR description) or a .gif (where a video does not play)."
        )
    if args.crisp and not gif:
        raise Fail("--crisp is for a .gif. An .mp4 is sharp as it is.")
    gif_width, gif_rate, palette, dither = GIF[args.crisp]
    source_width, source_height, source_seconds = probe(args.recording)
    width = even(min(source_width, gif_width if gif else 1280))
    height = even(source_height * width / source_width)

    captions = []
    for spec in args.caption:
        timed = re.fullmatch(r"([\d.]+)-([\d.]+):(.+)", spec)
        captions.append(
            (float(timed[1]), float(timed[2]), timed[3])
            if timed
            else (0.0, source_seconds, spec)
        )

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        u = max(1.0, width / DISPLAY_WIDTH)
        bar = even(40 * u) if captions else 0
        inputs = ["-i", str(args.recording)]
        cut = not args.keep_pauses
        graph = f"[0:v]fps=30,scale={width}:{height}:flags=lanczos,pad={width}:{height + bar}:0:0:color=0x111318[v0]"
        for i, (start, end, text) in enumerate(captions):
            strip = Image.new("RGB", (width, bar), INK)
            d = ImageDraw.Draw(strip)
            if d.textlength(text, font=font(round(15 * u))) > width - round(120 * u):
                raise Fail(f"The caption '{text}' is wider than the clip. Shorten it.")
            d.text(
                (round(16 * u), bar / 2),
                text,
                font=font(round(15 * u)),
                fill=WHITE,
                anchor="lm",
                stroke_width=round(u / 3),
                stroke_fill=WHITE,
            )
            if len(captions) > 1:
                d.text(
                    (width - round(16 * u), bar / 2),
                    f"{i + 1} / {len(captions)}",
                    font=font(round(13 * u)),
                    fill=MUTED,
                    anchor="rm",
                )
            strip.save(work / f"caption{i}.png")
            inputs += ["-i", str(work / f"caption{i}.png")]
            graph += f";[v{i}][{i + 1}:v]overlay=0:{height}:enable='between(t,{start},{end})'[v{i + 1}]"
        graph += f";[v{len(captions)}]"
        if cut:
            graph += f"mpdecimate,setpts='if(isnan(PREV_OUTPTS),0,PREV_OUTPTS+min(PTS-PREV_INPTS,{PAUSE_KEPT}/TB))',fps=30,"
        graph += f"tpad=stop_mode=clone:stop_duration={LAST_FRAME_HOLD}"

        made = work / ("clip" + args.out.suffix)
        base = [ffmpeg, "-v", "error", "-y", *inputs, "-filter_complex"]
        if not gif:
            run(
                [
                    *base,
                    graph,
                    "-an",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "26",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(made),
                ]
            )
        else:
            run(
                [
                    *base,
                    f"{graph},{gif_rate},split[a][b];[a]{palette}[p];[b][p]{dither}",
                    str(made),
                ]
            )

        seconds = probe(made)[2]
        columns, rows = CHECK_FRAMES
        handle, name = tempfile.mkstemp(prefix=f"{args.out.name}.", suffix=".check.png")
        os.close(handle)
        sheet = Path(name)
        run(
            [
                ffmpeg,
                "-v",
                "error",
                "-y",
                "-i",
                str(made),
                "-vf",
                f"fps={columns * rows}/{seconds},scale=640:-2,tile={columns}x{rows}",
                "-frames:v",
                "1",
                str(sheet),
            ]
        )
        tmp_out = staging(args.out)
        shutil.move(made, tmp_out)
        os.replace(tmp_out, args.out)
    report(
        args.out,
        f"{width}x{height + bar}  {seconds:.1f} s (recording: {source_seconds:.1f} s)",
        started,
    )
    print(f"check sheet, {columns * rows} frames in order: {sheet}")
    over = [
        f"{value:.0f} {unit} (target: {target} {unit})"
        for value, target, unit in (
            (seconds, CLIP_TARGET_SECONDS, "s"),
            (kb(args.out), CLIP_TARGET_KB, "KB"),
        )
        if value > target
    ]
    if over:
        smaller = "A .mp4 of the same clip is several times smaller. " if gif else ""
        warn(
            f"{args.out.name} is {' and '.join(over)}. {smaller}A reviewer watches a short clip to the end: record fewer steps, or make one clip for each step. Keep it only if the change needs it."
        )


def positive(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        value = 0
    if value <= 0:
        raise argparse.ArgumentTypeError(f"{text} is not a number above 0")
    return value


def output(text: str) -> Path:
    if not Path(text).parent.is_dir():
        raise argparse.ArgumentTypeError(
            f"the folder of {text} does not exist. Create it first"
        )
    return Path(text)


def existing(text: str) -> Path:
    if not Path(text).is_file():
        raise argparse.ArgumentTypeError(f"{text} is not a file. Check the path")
    return Path(text)


def address(text: str) -> Url:
    if not re.match(r"(https?|file)://", text):
        raise argparse.ArgumentTypeError(
            f"{text} is not a URL. Start it with http://, https:// or file://"
        )
    return Url(text)


def source(text: str) -> Url | Path:
    return Url(text) if re.match(r"(https?|file)://", text) else existing(text)


def page_size(text: str) -> tuple[int, int]:
    found = re.fullmatch(r"(\d+)x(\d+)", text)
    if not found or not int(found[1]) or not int(found[2]):
        raise argparse.ArgumentTypeError(f"{text} is not a size. Write it as 1280x800")
    return int(found[1]), int(found[2])


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Make a picture or a clip that shows a change: annotated, cropped, and small enough to upload."
    )
    commands = parser.add_subparsers(required=True)

    page = argparse.ArgumentParser(add_help=False)
    page.add_argument(
        "--scale",
        type=positive,
        help=f"device pixel ratio: regions are in CSS pixels. Default: 1 for a shot file, {PAGE_SCALE} for a URL",
    )
    page.add_argument(
        "--size",
        type=page_size,
        default=PAGE_SIZE,
        metavar="WxH",
        help=f"viewport of a URL shot in CSS pixels (default {PAGE_SIZE[0]}x{PAGE_SIZE[1]})",
    )
    page.add_argument(
        "--wait-for",
        metavar="SELECTOR",
        help="take a URL shot only after this element is on the page",
    )
    page.add_argument(
        "--dark", action="store_true", help="a URL shot in the page's dark mode"
    )

    marks = argparse.ArgumentParser(add_help=False, parents=[page])
    marks.add_argument("-o", "--out", type=output, required=True, help=".png or .webp")
    marks.add_argument(
        "--box",
        action="append",
        default=[],
        metavar="REGION[:LABEL]",
        help="outline one element",
    )
    marks.add_argument(
        "--arrow",
        action="append",
        default=[],
        metavar="POINT:LABEL",
        help="point at a detail that a box would hide",
    )
    marks.add_argument(
        "--step",
        action="append",
        default=[],
        metavar="REGION:LABEL",
        help="numbered outline, in the order given",
    )
    marks.add_argument(
        "--spotlight",
        action="append",
        default=[],
        metavar="REGION[:LABEL]",
        help="dim all but this region",
    )
    marks.add_argument(
        "--redact",
        action="append",
        default=[],
        metavar="REGION",
        help="cover private data",
    )
    marks.add_argument(
        "--step-text",
        choices=("below", "beside"),
        default="below",
        help="where a step's text goes: in a legend below the image, or beside its number (default below)",
    )
    marks.add_argument("--caption", help="one line below the image")
    marks.add_argument(
        "--accent",
        metavar="COLOR",
        help="color of the marks (default red). Change it when the subject itself is red",
    )
    marks.add_argument(
        "--crop",
        metavar="REGION|marks",
        help="cut to a region, or to the marks plus a margin",
    )
    marks.add_argument(
        "--width",
        type=lambda text: round(positive(text)),
        help="largest output width in pixels (default: the full size of the shot)",
    )

    p = commands.add_parser(
        "still",
        parents=[marks],
        help="annotate one screenshot",
        epilog="REGION is X,Y,W,H in CSS pixels. When the shot is a URL, it is also a CSS selector.",
    )
    p.add_argument("image", type=source, metavar="SHOT|URL")
    p.add_argument(
        "--frame",
        choices=("shadow", "mac", "none"),
        help="backdrop, padding and a shadow around the shot; mac adds a title bar. Default: mac for a whole window, none with --crop",
    )
    p.add_argument(
        "--backdrop",
        default="auto",
        metavar="auto|clear|NAME|COLOR[,COLOR]",
        help=f"what is behind a framed shot. auto: a color with contrast to the shot, from its main color. clear: transparent, the padding and the shadow stay. NAME: {', '.join(BACKDROPS)}. COLOR: #0ea5e9, or two colors for a gradient",
    )
    p.set_defaults(run=still)

    p = commands.add_parser(
        "pair",
        parents=[marks],
        help="before and after in one image; marks go on the after side",
        epilog="REGION is X,Y,W,H in CSS pixels. When AFTER is a URL, it is also a CSS selector.",
    )
    p.add_argument("before", type=source, metavar="BEFORE")
    p.add_argument("after", type=source, metavar="AFTER")
    p.add_argument(
        "--layout",
        choices=("horizontal", "vertical"),
        help="default: vertical for a wide region, horizontal for the rest",
    )
    p.set_defaults(run=pair)

    p = commands.add_parser(
        "compare",
        parents=[page],
        help="before and after in one self-contained .html page: slider, side by side, fade, and a pixel difference view",
    )
    p.add_argument("before", type=source, metavar="BEFORE")
    p.add_argument("after", type=source, metavar="AFTER")
    p.add_argument("-o", "--out", type=output, required=True, help=".html")
    p.add_argument(
        "--crop",
        metavar="REGION",
        help="cut both shots to one region: X,Y,W,H in CSS pixels, or a CSS selector when AFTER is a URL",
    )
    p.add_argument("--title", default="Before and after", help="heading of the page")
    p.add_argument("--caption", help="one sentence that states the change")
    p.add_argument(
        "--before-label", default="Before", help="for example: Before, main 1a2b3c4"
    )
    p.add_argument("--after-label", default="After", help="for example: After, 5d6e7f8")
    p.set_defaults(run=compare)

    p = commands.add_parser(
        "capture",
        parents=[page],
        help="take a shot of a URL with Chrome, and print the region of each selector",
    )
    p.add_argument("url", type=address, metavar="URL")
    p.add_argument("-o", "--out", type=output, required=True, help=".png")
    p.add_argument(
        "--selector",
        action="append",
        default=[],
        help="print this element's region as X,Y,W,H",
    )
    p.set_defaults(run=capture)

    p = commands.add_parser(
        "sheet",
        help="put several pictures in one, each with its file name, to check them in one look",
    )
    p.add_argument("images", type=existing, nargs="+", metavar="PICTURE")
    p.add_argument("-o", "--out", type=output, required=True, help=".png")
    p.add_argument(
        "--columns",
        type=lambda text: round(positive(text)),
        help="default: one row up to three pictures, then rows of two or three",
    )
    p.set_defaults(run=sheet)

    p = commands.add_parser(
        "clip",
        help="cut the pauses from a recording, add captions, write a small .mp4 or .gif",
    )
    p.add_argument("recording", type=existing)
    p.add_argument(
        "-o",
        "--out",
        type=output,
        required=True,
        help=".mp4 for a PR description, .gif where a video does not play",
    )
    p.add_argument(
        "--caption",
        action="append",
        default=[],
        metavar="[START-END:]TEXT",
        help="caption below the clip; times are seconds in the recording",
    )
    p.add_argument(
        "--crisp",
        action="store_true",
        help="sharpest .gif: full width, more frames, full color with dither. A larger file",
    )
    p.add_argument(
        "--keep-pauses",
        action="store_true",
        help=f"do not cut still moments to {PAUSE_KEPT} s",
    )
    p.set_defaults(run=clip)

    args = parser.parse_args()
    try:
        if getattr(args, "accent", None):
            global ACCENT
            try:
                ACCENT = ImageColor.getrgb(args.accent)
            except ValueError:
                raise Fail(
                    f"'{args.accent}' is not a color. Write one like #2563eb."
                ) from None
        args.run(args)
    except Fail as problem:
        sys.exit(f"error: {problem}")


if __name__ == "__main__":
    main()
