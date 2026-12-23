#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10.1", "imageio-ffmpeg"]
# ///
"""Pictures and clips of a UI that show one thing at a glance."""

import argparse
import html
import io
import os
import re
import sys
import time
from pathlib import Path
from string import Template

from PIL import Image, ImageChops, ImageStat

import changes
import look
import video
from chrome import Browser, Fail
from output import kb, staging, warn
from page import DENSITY, STEPS, Page, data_url, grow, is_url, open_page, start
from stage import BACKDROPS, MARK_SIZES, STYLES, WIDTH, Stage, looks, must_look

HERE = Path(__file__).resolve().parent
KINDS = {
    "point": "arrow",
    "brace": "brace",
    "bracket": "brackets",
    "underline": "underline",
}
PAGE_SIZE = (1040, 640)
PHONE_SIZE = (390, 844)
PAD, BARE = 34, 18
LAYOUTS = ("stack", "side", "zoom", "grid")
FEW, MANY = 2, 4
STILL_TARGET_KB = 700
PALETTE_LOSS = 6
REGIONS_LISTED = 6


def save_image(image: Image.Image, out: Path, spots: list[list[float]]) -> None:
    clear = image.mode == "RGBA" and image.getextrema()[3][0] < 255
    image = image.convert("RGBA" if clear else "RGB")
    tmp = staging(out)
    note = look.remember(spots)
    if out.suffix == ".webp":
        image.save(tmp, lossless=True, method=3, exif=note)
    elif clear:
        image.save(tmp, compress_level=7, exif=note)
    else:
        flat = image.quantize(
            256, method=Image.Quantize.MAXCOVERAGE, dither=Image.Dither.NONE
        )
        apart = ImageChops.difference(image, flat.convert("RGB"))
        loss = max(worst for _, worst in ImageStat.Stat(apart).extrema)
        (flat if loss <= PALETTE_LOSS else image).save(tmp, compress_level=7, exif=note)
    os.replace(tmp, out)


def report(
    out: Path,
    image: Image.Image,
    what: str,
    notes: list[dict],
    since: float,
    to: Path | None,
    *pages: Page,
) -> None:
    print(
        f"{out}  {image.width}x{image.height}  {what}  {kb(out):.0f} KB  {time.perf_counter() - since:.1f} s"
    )
    lost = [n["text"] for n in notes if n.get("problem")]
    hiding = [n["text"] for n in notes if n.get("covers", 0) > 7]
    touching = [n["text"] for n in notes if n.get("overlaps")]
    crossing = [n["text"] for n in notes if n.get("crosses", 0) > 5]
    if lost:
        warn(
            f"no room for {quoted(lost)}: it is not in the picture. Shorten the text, use --marks S, or make a second picture."
        )
    if hiding:
        warn(
            f"{quoted(hiding)} covers part of the page. Shorten the text, use --marks S, or keep it when that part does not matter."
        )
    if touching:
        warn(
            f"{quoted(touching)} overlap. Use fewer marks or shorter texts, or make a second picture."
        )
    if crossing:
        warn(
            f"the arrow of {quoted(crossing)} crosses text or a control. Keep it, or use a shorter text to move it."
        )
    if kb(out) > STILL_TARGET_KB:
        warn(
            f"{out.name} is over {STILL_TARGET_KB} KB. Write a .webp, or use a smaller --size."
        )
    if notes and not (lost or hiding or touching or crossing):
        print(
            f"check: ok. {len(notes)} mark{'s' if len(notes) > 1 else ''}, no overlap, no text hidden."
        )
    tell([text for page in pages for text in page.notes])
    print(f"look: {look.look([out], to=to)}")


def tell(notes: list[str]) -> None:
    for text in dict.fromkeys(notes):
        print(f"note: {text}")


def quoted(texts: list[str]) -> str:
    return ", ".join(f"'{t}'" for t in texts)


def picture_out(args: argparse.Namespace) -> None:
    if args.out.suffix not in (".png", ".webp"):
        raise Fail(f"{args.out.name}: write a .png or a .webp. JPEG smears text.")


def read_marks(page: Page, args: argparse.Namespace) -> list[dict]:
    marks = []
    for kind in KINDS:
        for spec in getattr(args, kind):
            region, text = page.spot(spec, labelled=True, every=kind == "brace")
            if not text:
                raise Fail(
                    f"--{kind} '{spec}' has no text. Write it as SELECTOR:TEXT, in four words or less."
                )
            marks.append(
                {
                    "kind": KINDS[kind],
                    "region": region,
                    "text": text,
                }
            )
    return marks


def fit(region: list[float], page: Page, width: float, height: float) -> list[float]:
    across, down = page.size
    width, height = min(width, across), min(height, down)
    x = min(max(region[0] + region[2] / 2 - width / 2, 0), across - width)
    y = min(max(region[1] + region[3] / 2 - height / 2, 0), down - height)
    return [x, y, width, height]


def around(region: list[float], page: Page, margin: float, least: tuple) -> list[float]:
    return fit(
        region,
        page,
        max(region[2] + 2 * margin, least[0]),
        max(region[3] + 2 * margin, least[1]),
    )


def clean(crop: list[float], keep: list[float], *pages: Page) -> list[float]:
    x, y, w, h = crop
    across = pages[0].size[0]
    low = max(0, min(x, keep[0] + keep[2] + 6 - w))
    high = min(across - w, max(x, keep[0] - 6))

    strips = [
        page.image.crop(tuple(round(v * page.scale) for v in (low, y, high + w, y + h)))
        .convert("L")
        .resize((max(1, round((high + w - low) / 3)), max(1, round(h / 2))))
        for page in pages
    ]

    def cut(left: float) -> int:
        inked = 0
        for strip in strips:
            for edge in (left, left + w - 3):
                if 0 < edge < across - 4:
                    at = min(strip.width - 1, round((edge - low) / 3))
                    tones = sorted(strip.crop((at, 0, at + 1, strip.height)).tobytes())
                    middle = tones[len(tones) // 2]
                    inked += sum(abs(tone - middle) > 12 for tone in tones)
        return inked

    spots = [low + i * 3 for i in range(int((high - low) // 3) + 1)] or [x]
    return [min(spots, key=lambda left: (cut(left), abs(left - x))), y, w, h]


def read_zoom(page: Page, spec: str, phone: bool) -> dict:
    focus, text = page.spot(spec, labelled=True)
    tiny = focus[2] <= 150 and focus[3] <= 60 and not phone
    if phone:
        region = around(focus, page, 8, (page.size[0] * 0.92, 90))
    elif tiny:
        side = min(max(focus[2] + 64, 124), 190)
        region = fit(focus, page, side, side)
        if page.image:
            region = clean(region, focus, page)
    else:
        region = around(focus, page, 10, (170, 70))
        if region[2] > page.size[0] * 0.6:
            raise Fail(
                f"--zoom '{spec}' is {region[2] / page.size[0]:.0%} of the page wide, so a close-up shows nothing more. Name a smaller element."
            )
    return {"region": region, "focus": focus, "text": text, "round": tiny}


def density_for(css_width: float, shown: float, scale: float) -> float:
    return min(max(scale * css_width / shown, 2), 3)


def shot(args: argparse.Namespace) -> None:
    since = time.perf_counter()
    must_look(args)
    picture_out(args)
    if args.phone and (args.title or args.subtitle):
        raise Fail("--title stands above a page, not above a phone. Use --point.")
    with Browser() as browser:
        page = open_page(args.source, start(browser, args.source, args), args)

        def places() -> tuple:
            return (
                read_marks(page, args),
                read_zoom(page, args.zoom, args.phone) if args.zoom else None,
                [page.region(spec)[0] for spec in args.redact],
            )

        marks, zoom, hidden = places()
        inside = [m["region"] for m in marks] + ([zoom["region"]] if zoom else [])
        if grow(page, inside):
            marks, zoom, hidden = places()
        if page.tab:
            page.take()
            zoom = read_zoom(page, args.zoom, args.phone) if args.zoom else None
        shown = (
            (290 if zoom else 330)
            if args.phone
            else WIDTH - 2 * (BARE if args.bare else PAD)
        )
        density = density_for(page.size[0], shown, page.scale)
        drawing = own_drawing(page, args.draw)
        page.redact(hidden)
        if zoom:
            page.detail(zoom["region"], 440 / zoom["region"][2] * density)
        stage = Stage(browser, density)
        stage.read(page)
        image, made = stage.draw(
            {
                "layout": "phone" if args.phone else "page",
                "page": page.spec(),
                "marks": marks,
                "zoom": zoom,
                "title": args.title,
                "subtitle": args.subtitle,
                "draw": drawing,
                **looks(args),
            }
        )
    save_image(image, args.out, made["spots"])
    layout = "phone" if args.phone else "title" if args.title else "page"
    if zoom:
        layout += " + loupe" if zoom["round"] else " + inset"
    elif len(marks) >= MANY and not args.phone:
        layout += " + legend"
    report(
        args.out,
        image,
        f"{args.style or 'bare'}, {layout}",
        made["notes"],
        since,
        args.look,
        page,
    )


def own_drawing(page: Page, path: Path | None) -> dict | None:
    if path is None:
        return None
    markup = path.read_text(encoding="utf-8")
    named = {
        html.unescape(spec)
        for _, spec in re.findall(r"""data-at=(["'])(.*?)\1""", markup)
    }
    return {"html": markup, "at": {spec: page.region(spec)[0] for spec in named}}


def change(args: argparse.Namespace) -> None:
    since = time.perf_counter()
    must_look(args)
    picture_out(args)
    with Browser() as browser:
        before, after = both(browser, args)
        marks = read_marks(after, args)
        at = [after.spot(args.at)[0]] if args.at else []
        if grow(after, [m["region"] for m in marks] + at):
            if before.tab:
                before.tab.resize(*after.tab.size, DENSITY)
                before.tab.settle()
            marks = read_marks(after, args)
            at = [after.spot(args.at)[0]] if args.at else []
        if not at and after.tab and (dialog := after.ask("dialog()")):
            if all(changes.meets(m["region"], dialog) for m in marks):
                at = [dialog]
        for page in (before, after):
            if page.tab:
                page.take()
        same_size(before, after)
        found = changes.areas(before, after)
        if at:
            found = [a for a in found if changes.meets(a, at[0])]
        if not found:
            print(
                f"Before and after are identical{' in ' + args.at if at else ''}: every pixel matches ({after.image.width}x{after.image.height}). No picture is written. For a change with no visible effect, this line is the proof. If you expected a difference, check that the two sides come from different builds."
            )
            return
        groups, shifts = changes.grouped(before, after, found)
        groups = groups or shifts
        for spec in args.redact:
            after.region(spec)
        hidden = [r for side in (before, after) for r in secrets(side, args.redact)]
        if args.after_dark and not at:
            at = [[0, 0, *after.size]]
        told = changes.kin_at(after, [m["region"] for m in marks])
        layout = args.layout or best_layout(args, after, marks, groups, at)
        spec = SIDES[layout](before, after, marks, groups, at, found)
        shown = 290 if layout == "phone" else WIDTH - 2 * PAD
        whole = layout in ("phone", "grid", "zoom")
        wide = after.size[0] if whole else spec["crop"][2]
        density = density_for(
            wide, shown if whole or spec["stacked"] else 405, after.scale
        )
        for page in (before, after):
            page.redact(hidden)
            for crop in (
                spec.pop("sharp", []) if page is after else spec.get("sharp", [])
            ):
                page.detail(crop, 405 / crop[2] * density)
        stage = Stage(browser, density)
        for page in (before, after):
            stage.read(page)
        image, made = stage.draw(
            {
                **spec,
                "before": before.spec(),
                "after": after.spec(),
                "names": args.names or (["Light", "Dark"] if args.after_dark else None),
                **looks(args),
            }
        )
    save_image(image, args.out, made["spots"])
    report(
        args.out,
        image,
        f"{args.style}, {layout}",
        made["notes"],
        since,
        args.look,
        before,
        after,
    )
    if not args.after_dark:
        unnamed(marks, groups, told, layout)


def both(browser: Browser, args: argparse.Namespace) -> tuple[Page, Page]:
    if args.scale is None and (is_url(args.before) or is_url(args.after)):
        args.scale = DENSITY
    tabs = [
        start(browser, args.before, args),
        start(browser, args.after, args, dark=getattr(args, "after_dark", False)),
    ]
    before = open_page(args.before, tabs[0], args, older=True)
    after = open_page(args.after, tabs[1], args)
    after.strict = False
    return before, after


def secrets(page: Page, specs: list[str]) -> list[list[float]]:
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
            f"Before is {before.image.width}x{before.image.height} and after is {after.image.width}x{after.image.height}. Take both at the same --size, and pass --scale with the pixel ratio of a .png."
        )


def best_layout(args, after: Page, marks: list, groups: list, at: list) -> str:
    if args.phone:
        return "phone"
    if len(marks) >= MANY:
        return "grid"
    if args.after_dark:
        return "stack"
    region = at[0] if at else subject(marks, groups)
    apart = region[2] > after.size[0] / 3 or region[3] > after.size[1] / 3
    if not marks and not at and len(groups) >= (FEW if apart else MANY):
        return "grid"
    if region[2] <= 320 and region[3] <= 170:
        return "zoom"
    return "stack" if region[2] / region[3] >= 2 else "side"


def subject(marks: list[dict], groups: list) -> list[float]:
    return changes.union([m["region"] for m in marks] or [g.region for g in groups])


def phone_side(before, after, marks, groups, at, found) -> dict:
    return {"layout": "pair", "phone": True, "marks": marks, "stacked": False}


def pair_side(stacked: bool):
    def side(before, after, marks, groups, at, found) -> dict:
        region = at[0] if at else subject(marks, groups)
        least = (480, 120) if stacked else (320, 240)
        crop = clean(around(region, after, 14, least), region, before, after)
        return {
            "layout": "pair",
            "crop": crop,
            "marks": marks,
            "stacked": stacked,
            "sharp": [crop],
        }

    return side


def zoom_side(before, after, marks, groups, at, found) -> dict:
    region = at[0] if at else subject(marks, groups)
    ratio = 165 / 405
    wide = max(region[2] + 40, (region[3] + 30) / ratio, 240)
    crop = clean(fit(region, after, wide, wide * ratio), region, before, after)
    across, down = after.size
    tall = min(down, max(across * 0.42, crop[1] + crop[3] + 24))
    return {
        "layout": "zoompair",
        "crop": crop,
        "context": [0, 0, across, tall],
        "stacked": True,
        "sharp": [crop],
    }


def grid_side(before, after, marks, groups, at, found) -> dict:
    items = [(m["region"], m["text"]) for m in marks] or [
        (g.region, g.text) for g in groups
    ]
    cells = []
    for region, text in items:
        touched = [a for a in found if changes.meets(a, region)]
        homes = [g.home for g in groups if g.home and changes.meets(g.region, region)]
        whole = changes.union([region, *touched, *homes])
        if whole[2] > 420 or whole[3] > 160:
            whole = region
        grow_by = max(1, (whole[2] + 26) / 160, (whole[3] + 16) / 48)
        cells.append(
            {
                "region": region,
                "text": text,
                "crop": clean(
                    fit(whole, after, 160 * grow_by, 48 * grow_by), whole, before, after
                ),
            }
        )
    return {
        "layout": "grid",
        "changes": cells,
        "stacked": True,
        "sharp": [cell["crop"] for cell in cells],
    }


SIDES = {
    "phone": phone_side,
    "stack": pair_side(True),
    "side": pair_side(False),
    "zoom": zoom_side,
    "grid": grid_side,
}


def unnamed(marks: list[dict], groups: list, told: set[str], layout: str) -> None:
    if marks or layout == "grid":
        rest = [
            g
            for g in groups
            if marks
            and g.kin not in told
            and not any(changes.meets(a, m["region"]) for a in g.areas for m in marks)
        ]
        if rest:
            warn(
                f"{len(rest)} more change{'s' if len(rest) > 1 else ''} with no mark: "
                + "; ".join(described(g) for g in rest[:REGIONS_LISTED])
                + ". Add a --point for each that matters."
            )
    if not marks and layout == "grid":
        print(
            "texts are automatic. Better ones: "
            + " ".join(
                f"--point '{g.selector or where(g.region)}:TEXT'" for g in groups
            )
        )


def where(region: list[float]) -> str:
    return ",".join(f"{v:.0f}" for v in region)


def described(group) -> str:
    return f"{group.selector or 'area'} at {where(group.region)} ({group.text})"


def compare(args: argparse.Namespace) -> None:
    since = time.perf_counter()
    if args.out.suffix != ".html":
        raise Fail(f"{args.out.name}: write a .html file.")
    with Browser() as browser:
        before, after = both(browser, args)
        at = after.spot(args.at)[0] if args.at else None
        for page in (before, after):
            if page.tab:
                page.take()
    same_size(before, after)
    sides = [before.image, after.image]
    if at:
        box = [
            round(v * after.scale) for v in (at[0], at[1], at[0] + at[2], at[1] + at[3])
        ]
        sides = [side.crop(box) for side in sides]
    mask = ImageChops.difference(*sides).convert("L").point(lambda v: 255 if v else 0)
    share = 1 - mask.histogram()[0] / (mask.width * mask.height)
    if not share:
        print(
            f"Before and after are identical: every pixel matches ({mask.width}x{mask.height}). No page is written. For a change with no visible effect, this line is the proof."
        )
        return
    found = changes.areas(before, after)
    if at:
        found = [area for area in found if changes.meets(area, at)]

    def lossless(image: Image.Image) -> str:
        out = io.BytesIO()
        image.save(out, "WEBP", lossless=True, method=4)
        return data_url(out.getvalue()).split(",", 1)[1]

    summary = f"{share:.1%} of the pixels changed. {mask.width}x{mask.height} pixels, lossless."
    page = Template((HERE / "compare.html").read_text()).substitute(
        title=html.escape(args.title),
        summary=html.escape(f"{args.caption} {summary}" if args.caption else summary),
        before=lossless(sides[0]),
        after=lossless(sides[1]),
        before_label=html.escape(args.before_label),
        after_label=html.escape(args.after_label),
        width=round(mask.width / after.scale),
    )
    tmp = staging(args.out)
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, args.out)
    print(
        f"{args.out}  {mask.width}x{mask.height}  {share:.1%} changed  {kb(args.out):.0f} KB  {time.perf_counter() - since:.1f} s"
    )
    tell(before.notes + after.notes)
    print(
        "changed areas (X,Y,W,H): "
        + "  ".join(where(a) for a in found[:REGIONS_LISTED])
        + (
            f"  and {len(found) - REGIONS_LISTED} more"
            if len(found) > REGIONS_LISTED
            else ""
        )
    )


def raw(args: argparse.Namespace) -> None:
    since = time.perf_counter()
    if args.out.suffix != ".png":
        raise Fail(f"{args.out.name}: write a .png. The shot stays untouched.")
    with Browser() as browser:
        page = open_page(args.source, start(browser, args.source, args), args)
        page.take()
        regions = [(spec, page.region(spec)[0]) for spec in args.region]
    tmp = staging(args.out)
    page.image.save(tmp)
    os.replace(tmp, args.out)
    print(
        f"{args.out}  {args.size[0]}x{args.size[1]} CSS pixels at --scale {DENSITY}  {kb(args.out):.0f} KB  {time.perf_counter() - since:.1f} s"
    )
    for spec, region in regions:
        print(f"{spec}: {where(region)}")


def look_at(args: argparse.Namespace) -> None:
    if args.ruler:
        for path in args.files:
            print(look.ruler(path))
        return
    print(look.look(args.files, to=args.look))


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


def source(text: str) -> str:
    if is_url(text):
        return text
    if not Path(text).is_file():
        raise argparse.ArgumentTypeError(
            f"{text} is not a URL or a file. Start a URL with http://, https:// or file://"
        )
    return (
        Path(text).resolve().as_uri()
        if Path(text).suffix in (".html", ".htm")
        else text
    )


def url(text: str) -> str:
    found = source(text)
    if not is_url(found):
        raise argparse.ArgumentTypeError(
            f"{text} is an image. Give a URL or an .html file"
        )
    return found


def size(text: str) -> tuple[int, int]:
    found = re.fullmatch(r"(\d+)x(\d+)", text)
    if not found or not int(found[1]) or not int(found[2]):
        raise argparse.ArgumentTypeError(f"{text} is not a size. Write it as 1040x640")
    return int(found[1]), int(found[2])


def two_names(text: str) -> list[str]:
    names = [name.strip() for name in text.split(",")]
    if len(names) != 2 or not all(names):
        raise argparse.ArgumentTypeError(f"{text} is not two names. Write it as A,B")
    return names


def color(text: str) -> str:
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", text):
        raise argparse.ArgumentTypeError(
            f"{text} is not a color. Write one like #2563eb"
        )
    return text


def parse() -> argparse.Namespace:
    page = argparse.ArgumentParser(add_help=False)
    page.add_argument(
        "--do",
        action="append",
        default=[],
        metavar="STEP",
        help=f"act on the page first, in the order given: {STEPS}",
    )
    page.add_argument(
        "--size",
        type=size,
        metavar="WxH",
        help=f"window in CSS pixels (default {PAGE_SIZE[0]}x{PAGE_SIZE[1]}; with --phone {PHONE_SIZE[0]}x{PHONE_SIZE[1]})",
    )
    page.add_argument(
        "--full", action="store_true", help="the window as tall as the whole page"
    )
    page.add_argument(
        "--phone", action="store_true", help="a phone screen, in a phone frame"
    )
    page.add_argument("--dark", action="store_true", help="the page in its dark mode")
    page.add_argument(
        "--wait-for", metavar="SELECTOR", help="wait until this element is on the page"
    )
    page.add_argument(
        "--scale",
        type=positive,
        help="pixel ratio of an image from another tool. Default: read from its size",
    )
    page.add_argument(
        "--address", help="text of the address bar, for an image or to replace the URL"
    )

    look = argparse.ArgumentParser(add_help=False)
    look.add_argument(
        "--style",
        choices=STYLES,
        help="; ".join(f"{k}: {v}" for k, v in STYLES.items()),
    )
    look.add_argument(
        "--marks",
        choices=MARK_SIZES,
        default="M",
        help="size of labels and arrows (default M)",
    )
    look.add_argument(
        "--accent",
        type=color,
        metavar="#RRGGBB",
        help="color of the marks, when black and white get lost on the page",
    )
    look.add_argument(
        "--backdrop",
        choices=BACKDROPS,
        help="another backdrop than the one of the style",
    )

    marks = argparse.ArgumentParser(add_help=False)
    marks.add_argument(
        "--point",
        action="append",
        default=[],
        metavar="REGION:TEXT",
        help="an arrow with a label, or brackets where an arrow has no room",
    )
    marks.add_argument(
        "--brace",
        action="append",
        default=[],
        metavar="REGION:TEXT",
        help="a brace beside a group: every element the selector matches",
    )
    marks.add_argument(
        "--bracket",
        action="append",
        default=[],
        metavar="REGION:TEXT",
        help="corners around an area, such as some bars of a chart",
    )
    marks.add_argument(
        "--underline",
        action="append",
        default=[],
        metavar="REGION:TEXT",
        help="a line under a word or a number",
    )
    marks.add_argument(
        "--redact",
        action="append",
        default=[],
        metavar="REGION",
        help="cover private data",
    )

    out = argparse.ArgumentParser(add_help=False)
    out.add_argument("-o", "--out", type=output, required=True)
    check = argparse.ArgumentParser(add_help=False)
    check.add_argument(
        "--look",
        type=output,
        metavar="FILE",
        help="where the small check picture goes, to read it in the same turn",
    )
    sides = argparse.ArgumentParser(add_help=False)
    sides.add_argument("before", type=source, metavar="BEFORE")
    sides.add_argument("after", type=source, metavar="AFTER")
    sides.add_argument(
        "--at", metavar="REGION", help="look only at this part of the page"
    )

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, metavar="COMMAND")

    p = commands.add_parser(
        "shot",
        parents=[page, look, marks, out, check],
        help="one page, with marks, a close-up or a title",
    )
    p.add_argument("source", type=source, metavar="URL|IMAGE")
    p.add_argument(
        "--bare", action="store_true", help="no backdrop: round corners and a shadow"
    )
    p.add_argument(
        "--zoom",
        metavar="REGION[:TEXT]",
        help="a close-up of this part, on the whole page",
    )
    p.add_argument("--title", help="a headline above the page")
    p.add_argument(
        "--draw",
        type=existing,
        metavar="FILE",
        help="your own HTML or SVG over the page, in its CSS pixels",
    )
    p.add_argument("--subtitle", help="one line under the title")
    p.set_defaults(run=shot)

    p = commands.add_parser(
        "change",
        parents=[page, look, marks, sides, out, check],
        help="before and after in one picture, laid out for the change it finds",
    )
    p.add_argument(
        "--layout", choices=LAYOUTS, help="replace the layout that the command picks"
    )
    p.add_argument(
        "--names",
        type=two_names,
        metavar="A,B",
        help="what the two sides are called, in place of Before and After",
    )
    p.add_argument(
        "--after-dark",
        action="store_true",
        help="the second side in its dark mode: one page, twice, as Light and Dark",
    )
    p.set_defaults(run=change)

    p = commands.add_parser(
        "compare",
        parents=[page, sides, out],
        help="before and after as a web page with a slider and a pixel difference view",
    )
    p.add_argument("--title", default="Before and after")
    p.add_argument("--caption", help="one sentence that states the change")
    p.add_argument("--before-label", default="Before")
    p.add_argument("--after-label", default="After")
    p.set_defaults(run=compare)

    p = commands.add_parser(
        "film",
        parents=[page, look, out, check],
        help="act on a page and record it as an .mp4",
    )
    p.add_argument("source", type=url, metavar="URL")
    p.add_argument(
        "--result", metavar="REGION:TEXT", help="point at what the last step changed"
    )
    p.set_defaults(run=video.film)

    p = commands.add_parser(
        "clip",
        parents=[out, check],
        help="cut the pauses from a recording of another tool, and caption it",
    )
    p.add_argument("recording", type=existing)
    p.add_argument(
        "--caption",
        action="append",
        default=[],
        metavar="[START-END:]TEXT",
        help="caption below the clip; times are seconds in the recording",
    )
    p.add_argument(
        "--crisp", action="store_true", help="the sharpest .gif, and a larger file"
    )
    p.add_argument(
        "--keep-pauses", action="store_true", help="do not cut still moments"
    )
    p.set_defaults(run=video.clip)

    p = commands.add_parser(
        "raw",
        parents=[page, out],
        help="the shot alone as a .png, to use as the before side later",
    )
    p.add_argument("source", type=url, metavar="URL")
    p.add_argument(
        "--region",
        action="append",
        default=[],
        metavar="SELECTOR",
        help="print this element's region",
    )
    p.set_defaults(run=raw)

    p = commands.add_parser(
        "look",
        help="one small picture to check pictures and clips with, for few tokens",
    )
    p.add_argument("files", type=existing, nargs="+", metavar="FILE")
    p.add_argument(
        *("-o", "--look"),
        type=output,
        metavar="FILE",
        help="where the picture goes, to read it in the same turn",
    )
    p.add_argument(
        "--ruler",
        action="store_true",
        help="the picture under a grid of its pixels, to read regions from",
    )
    p.set_defaults(run=look_at)

    args = parser.parse_args()
    if hasattr(args, "size"):
        args.size = args.size or (PHONE_SIZE if args.phone else PAGE_SIZE)
    return args


def main() -> None:
    args = parse()
    try:
        args.run(args)
    except Fail as problem:
        sys.exit(f"error: {problem}")


if __name__ == "__main__":
    main()
