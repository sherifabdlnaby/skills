#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10.1", "imageio-ffmpeg"]
# ///
import argparse
import base64
import colorsys
import html
import io
import math
import os
import re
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
SMALLEST_CROP = (560, 280)
BUSY_UNDER_LABEL = 12
CHECK_FRAMES = (3, 2)
WIDE_TILE = 2.5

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


def parse_marks(args: argparse.Namespace) -> list[Mark]:
    marks = []
    for kind in ("spotlight", "redact", "box", "step", "arrow"):
        for spec in getattr(args, kind):
            region, _, label = spec.partition(":")
            if kind in ("arrow", "step") and not label:
                raise Fail(
                    f"--{kind} {spec} has no label. Write --{kind} {region}:TEXT."
                )
            if kind == "arrow":
                x, y = (
                    v * args.scale
                    for v in numbers(region, 2, "a point. Write X,Y in CSS pixels")
                )
                marks.append(Mark(kind, (x, y, x, y), label))
            else:
                x, y, w, h = (
                    v * args.scale
                    for v in numbers(region, 4, "a region. Write X,Y,W,H in CSS pixels")
                )
                marks.append(Mark(kind, (x, y, x + w, y + h), label))
    return marks


def crop_box(
    crop: str | None, marks: list[Mark], size: tuple[int, int], scale: float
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
    else:
        x, y, w, h = (
            v * scale
            for v in numbers(
                crop, 4, "a region. Write X,Y,W,H in CSS pixels, or 'marks'"
            )
        )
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
    img: Image.Image, marks: list[Mark], box: tuple[int, int, int, int], max_width: int
):
    tile = img.crop(box)
    k = min(1.0, max_width / tile.width)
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
        return img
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
    tall, gap = 26 * z, 6 * z

    def wide(text: str, number: int | None) -> float:
        return (
            measure.textlength(text, font=label_font)
            + 16 * z
            + (22 * z if number else 0)
        )

    def pill(candidates, text: str, number: int | None = None):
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
            pill(beside(outlines[id(m)], m.label), m.label)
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
    return Image.alpha_composite(img.convert("RGBA"), small).convert("RGB")


def kb(path: Path) -> float:
    return path.stat().st_size / 1024


def warn(text: str) -> None:
    print(f"warning: {text}", file=sys.stderr)


def save_image(img: Image.Image, out: Path, gradient: bool = False) -> None:
    tmp = out.with_name(out.stem + ".tmp" + out.suffix)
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
            f"{out.name} is {kb(out):.0f} KB. Target: {STILL_TARGET_KB} KB. Crop to the subject (--crop marks), or lower --width."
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
        raise Fail(f"{path} is not an image. Give a PNG shot.") from None


def still(args: argparse.Namespace) -> None:
    started = time.perf_counter()
    marks = parse_marks(args)
    img = redacted(open_shot(args.image), marks)
    style = args.frame or ("none" if args.crop else "shadow")
    box = crop_box(args.crop, marks, img.size, args.scale)
    tile, placed = frame(
        img,
        marks,
        box,
        args.width if style == "none" else round(args.width / (1 + 2 * FRAME_SHARE)),
    )
    beside = args.step_text == "beside"
    shot = draw(tile, placed, DISPLAY_WIDTH, beside)
    items = legend(args.caption, placed, beside)
    if style == "none":
        result = with_bar(shot, items)
    else:
        tones = backdrop(args.backdrop, tile)
        result = mount(
            shot,
            args.scale * tile.width / (box[2] - box[0]),
            style == "mac",
            tones,
            items,
        )
        used = (
            "clear" if tones is None else ",".join("#%02x%02x%02x" % t for t in tones)
        )
    save_image(result, args.out, gradient=style != "none")
    report(
        args.out,
        f"{result.width}x{result.height}"
        + (f"  backdrop {used}" if style != "none" else ""),
        started,
    )


def pair(args: argparse.Namespace) -> None:
    started = time.perf_counter()
    before, after = open_shot(args.before), open_shot(args.after)
    if before.size != after.size:
        raise Fail(
            f"Before is {before.size[0]}x{before.size[1]} and after is {after.size[0]}x{after.size[1]}. Take both shots at the same viewport size and scale."
        )
    marks = parse_marks(args)
    before, after = redacted(before, marks), redacted(after, marks)
    box = crop_box(args.crop, marks, after.size, args.scale)
    layout = args.layout or (
        "vertical"
        if (box[2] - box[0]) / (box[3] - box[1]) >= WIDE_TILE
        else "horizontal"
    )
    stacked = layout == "vertical"
    u = (
        max(1.0, min(box[2] - box[0], args.width) / DISPLAY_WIDTH)
        if stacked
        else max(1.0, args.width / DISPLAY_WIDTH)
    )
    gap, head = round(12 * u), round(34 * u)
    tile_width = args.width if stacked else (args.width - gap) // 2
    display = DISPLAY_WIDTH if stacked else DISPLAY_WIDTH / 2
    left, _ = frame(before, [], box, tile_width)
    right, placed = frame(after, marks, box, tile_width)
    beside = args.step_text == "beside"
    right = draw(right, placed, display, beside)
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
    result = with_bar(sheet, legend(args.caption, placed, beside))
    save_image(result, args.out)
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
    before, after = open_shot(args.before), open_shot(args.after)
    if before.size != after.size:
        raise Fail(
            f"Before is {before.size[0]}x{before.size[1]} and after is {after.size[0]}x{after.size[1]}. Take both shots at the same viewport size and scale."
        )
    box = crop_box(args.crop, [], after.size, args.scale)
    before, after = before.crop(box), after.crop(box)
    share, regions = changes(before, after)
    if not regions:
        raise Fail(
            f"Before and after are identical: all {before.width * before.height:,} pixels match ({before.width}x{before.height}). The script writes no page. For a change with no visible effect, this line is the proof. If you expected a difference, check that the two shots come from different builds."
        )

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
    tmp = args.out.with_name(args.out.stem + ".tmp" + args.out.suffix)
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, args.out)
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
        tmp_out = args.out.with_name(args.out.stem + ".tmp" + args.out.suffix)
        shutil.move(made, tmp_out)
        os.replace(tmp_out, args.out)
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
                str(args.out),
                "-vf",
                f"fps={columns * rows}/{seconds},scale=640:-2,tile={columns}x{rows}",
                "-frames:v",
                "1",
                str(sheet),
            ]
        )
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


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Make a picture or a clip that shows a change: annotated, cropped, and small enough to upload."
    )
    commands = parser.add_subparsers(required=True)

    marks = argparse.ArgumentParser(add_help=False)
    marks.add_argument("-o", "--out", type=output, required=True, help=".png or .webp")
    marks.add_argument(
        "--scale",
        type=positive,
        default=1,
        help="device pixel ratio of the shot: regions are in CSS pixels (default 1)",
    )
    marks.add_argument(
        "--box",
        action="append",
        default=[],
        metavar="X,Y,W,H[:LABEL]",
        help="outline one element",
    )
    marks.add_argument(
        "--arrow",
        action="append",
        default=[],
        metavar="X,Y:LABEL",
        help="point at a detail that a box would hide",
    )
    marks.add_argument(
        "--step",
        action="append",
        default=[],
        metavar="X,Y,W,H:LABEL",
        help="numbered outline, in the order given",
    )
    marks.add_argument(
        "--spotlight",
        action="append",
        default=[],
        metavar="X,Y,W,H[:LABEL]",
        help="dim all but this region",
    )
    marks.add_argument(
        "--redact",
        action="append",
        default=[],
        metavar="X,Y,W,H",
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
        metavar="X,Y,W,H|marks",
        help="cut to a region, or to the marks plus a margin",
    )
    marks.add_argument(
        "--width",
        type=lambda text: round(positive(text)),
        default=1600,
        help="largest output width in pixels (default 1600)",
    )

    p = commands.add_parser("still", parents=[marks], help="annotate one screenshot")
    p.add_argument("image", type=existing)
    p.add_argument(
        "--frame",
        choices=("shadow", "mac", "none"),
        help="backdrop, padding and a shadow around the shot; mac adds a title bar. Default: shadow for a whole window, none with --crop",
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
    )
    p.add_argument("before", type=existing)
    p.add_argument("after", type=existing)
    p.add_argument(
        "--layout",
        choices=("horizontal", "vertical"),
        help="default: vertical for a wide region, horizontal for the rest",
    )
    p.set_defaults(run=pair)

    p = commands.add_parser(
        "compare",
        help="before and after in one self-contained .html page: slider, side by side, fade, and a pixel difference view",
    )
    p.add_argument("before", type=existing)
    p.add_argument("after", type=existing)
    p.add_argument("-o", "--out", type=output, required=True, help=".html")
    p.add_argument(
        "--scale",
        type=positive,
        default=1,
        help="device pixel ratio of the shots (default 1)",
    )
    p.add_argument(
        "--crop",
        metavar="X,Y,W,H",
        help="cut both shots to one region, in CSS pixels",
    )
    p.add_argument("--title", default="Before and after", help="heading of the page")
    p.add_argument("--caption", help="one sentence that states the change")
    p.add_argument(
        "--before-label", default="Before", help="for example: Before, main 1a2b3c4"
    )
    p.add_argument("--after-label", default="After", help="for example: After, 5d6e7f8")
    p.set_defaults(run=compare)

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
