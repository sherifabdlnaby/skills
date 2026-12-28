#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10.1"]
# ///
"""Pictures and clips that show one thing at a glance, from screenshots that you take in your own browser."""

import argparse
import html
import io
import re
import shlex
import sys
import time
import xml.etree.ElementTree as ET
from base64 import b64encode
from pathlib import Path
from string import Template

from PIL import Image, ImageChops

import changes
import clips
import look
import recording
import video
from frames import (
    FRAMES,
    HANDHELD,
    HARDWARE,
    frame_of,
    is_narrow,
    must_agree,
    must_be_bare,
    must_fit,
    needs_strip,
    screen_width,
)
from draw import Box, circle, flattened, undrawable
from output import Fail, kb, warn, writing
from page import Page, open_page
from stage import (
    BACKDROPS,
    BARE,
    KINDS,
    MARK_SIZES,
    PAD,
    STYLES,
    WIDTH,
    Mark,
    Plan,
    Stage,
    look_of,
    must_look,
    read_mark,
    shared_ground,
)

HERE = Path(__file__).resolve().parent
LAYOUTS = ("stack", "side", "zoom", "grid")
FEW, MANY = 2, 4
STILL_TARGET_KB = 700
REGIONS_LISTED = 6


def save_image(image: Image.Image, out: Path, spots: list[list[float]]) -> None:
    clear = image.mode == "RGBA" and image.getextrema()[3][0] < 255
    image = image.convert("RGBA" if clear else "RGB")
    how = (
        {"lossless": True, "method": 3}
        if out.suffix == ".webp"
        else {"compress_level": 7}
    )
    with writing(out) as tmp:
        image.save(tmp, exif=look.remember(spots), **how)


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
        warn(f"{out.name} is over {STILL_TARGET_KB} KB. Write a .webp.")
    if notes and not (lost or hiding or touching or crossing):
        print(
            f"check: ok. {len(notes)} mark{'s' if len(notes) > 1 else ''}, no overlap, no text hidden."
        )
    tell([text for page in pages for text in page.notes])
    if to:
        print(f"look: {look.look([out], to)}")


def leave_out(texts: list[str | None]) -> None:
    lost = "".join(undrawable(text) for text in texts if text)
    if lost:
        warn(f"the picture leaves out {lost}: no font here has it. Use words.")


def tell(notes: list[str]) -> None:
    for text in dict.fromkeys(notes):
        print(f"note: {text}")


def quoted(texts: list[str]) -> str:
    return ", ".join(f"'{t}'" for t in texts)


def picture_out(args: argparse.Namespace) -> None:
    if args.out.suffix not in (".png", ".webp"):
        raise Fail(f"{args.out.name}: write a .png or a .webp. JPEG smears text.")


def read_marks(page: Page, args: argparse.Namespace) -> list[Mark]:
    marks = [
        read_mark(page, name, spec) for name in KINDS for spec in getattr(args, name)
    ]
    leave_out([m.text for m in marks])
    return marks


def fit(region: Box, page: Page, width: float, height: float) -> Box:
    across, down = page.size
    width, height = min(width, across), min(height, down)
    x = min(max(region.x + region.w / 2 - width / 2, 0), across - width)
    y = min(max(region.y + region.h / 2 - height / 2, 0), down - height)
    return Box(x, y, width, height)


def around(region: Box, page: Page, margin: float, least: tuple) -> Box:
    wide = max(region.w + 2 * margin, least[0])
    return fit(region, page, wide, max(region.h + 2 * margin, least[1]))


def clean(crop: Box, keep: Box, *pages: Page) -> Box:
    """Move a crop sideways until its edges cut through as little as they can."""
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
    return Box(min(spots, key=lambda left: (cut(left), abs(left - x))), y, w, h)


def read_zoom(page: Page, spec: str, phone: bool) -> dict:
    focus, text = page.region(spec, labelled=True)
    tiny = focus.w <= 150 and focus.h <= 60 and not phone
    across = page.size[0]
    if phone:
        region = around(focus, page, 8, (across * 0.92, 90))
    elif tiny:
        side = min(max(focus.w + 64, 124), 190)
        region = clean(fit(focus, page, side, side), focus, page)
    else:
        region = around(focus, page, 10, (170, 70))
        if region.w > across * 0.6:
            raise Fail(
                f"--zoom '{spec}' is {region.w / across:.0%} of the page wide, so a close-up shows nothing more. Name a smaller element."
            )
    return {"region": region, "focus": focus, "text": text, "round": tiny}


def density_for(css_width: float, shown: float, scale: float) -> float:
    return min(max(scale * css_width / shown, 2), 3)


def shot(args: argparse.Namespace) -> None:
    since = time.perf_counter()
    must_look(args)
    must_agree(args)
    must_be_bare(args)
    picture_out(args)
    leave_out([args.title, args.subtitle])
    page = open_page(args.source, args.scale, args.address, args.sheet)
    frame = frame_of(args, page)
    phone = frame in HANDHELD or (not frame and is_narrow(page))
    if phone and (args.title or args.subtitle):
        raise Fail("--title stands above a page, not above a phone. Use --point.")
    marks = read_marks(page, args)
    aims = [m.region for m in marks]
    if args.zoom:
        aims.append(page.region(args.zoom, labelled=True)[0])
    hidden = [page.region(spec)[0] for spec in args.redact]
    drawing = own_drawing(page, args.draw) if args.draw else None
    page.cut(aims, args.full)
    must_fit(frame, page)
    zoom = read_zoom(page, args.zoom, phone) if args.zoom else None
    page.redact(hidden)
    wide = WIDTH - 2 * (BARE if args.bare else PAD)
    shown = (290 if zoom else 330) if phone else wide
    if frame in HARDWARE:
        shown = screen_width(frame, shown)
    plan = Plan(
        page,
        "phone" if phone else "page",
        marks=marks,
        zoom=zoom,
        title=args.title,
        subtitle=args.subtitle,
        drawing=drawing,
        frame=frame,
        strip=needs_strip(frame, page),
        browser=not args.no_browser,
        bare=args.bare,
        scale=MARK_SIZES[args.marks],
    )
    stage = Stage(density_for(page.size[0], shown, page.scale))
    look_ = look_of(args.style or "ink", page, args.accent, args.backdrop)
    image, made = stage.draw(plan, look_, shared_ground(args, page))
    save_image(image, args.out, made.spots)
    layout = "phone" if phone else "title" if args.title else "page"
    if frame in HARDWARE:
        layout = frame
    if zoom:
        layout += " + loupe" if zoom["round"] else " + inset"
    elif len(marks) >= MANY and not phone:
        layout += " + legend"
    what = f"{args.style or 'bare'}, {layout}"
    report(args.out, image, what, made.notes, since, args.look, page)


SHAPES = ("path", "line", "rect", "circle", "ellipse", "polyline", "polygon", "text")


def own_drawing(page: Page, path: Path) -> list[dict]:
    """The shapes of an SVG file. `data-at` lays a rect or an ellipse over a region of the page."""
    try:
        root = ET.fromstring(path.read_text(encoding="utf-8"))
    except ET.ParseError as problem:
        raise Fail(f"{path} is not an SVG file: {problem}.") from None
    shapes = []

    def walk(e: ET.Element, given: dict) -> None:
        kind = e.tag.rpartition("}")[2]
        styled = dict(
            pair.split(":", 1)
            for pair in e.get("style", "").replace(" ", "").split(";")
            if ":" in pair
        )
        given = {**given, **e.attrib, **styled}
        if kind in ("svg", "g"):
            for child in e:
                walk(child, given)
            return
        if kind not in SHAPES:
            raise Fail(
                f"{path} has a <{kind}>. --draw knows {', '.join(SHAPES)} and g."
            )
        shapes.append(shape(kind, e, given))

    def shape(kind: str, e: ET.Element, given: dict) -> dict:
        def value(name: str, other: float = 0) -> float:
            return float(re.sub(r"[a-z%]+$", "", given.get(name, str(other))))

        box = Box(value("x"), value("y"), value("width"), value("height"))
        if "data-at" in e.attrib:
            box = page.region(e.attrib["data-at"])[0].grown(value("data-pad"))
        made = {
            "stroke": None if given.get("stroke") == "none" else given.get("stroke"),
            "fill": None if given.get("fill", "none") == "none" else given["fill"],
            "width": value("stroke-width", 1),
            "shadow": "filter" in given,
            "paths": [],
        }
        if kind == "text":
            text = "".join(e.itertext())
            weight = re.sub(r"\D", "", given.get("font-weight", "")) or 600
            made |= {
                "text": text,
                "at": box[:2],
                "size": value("font-size", 16),
                "weight": int(weight),
            }
            made["fill"] = given.get("fill", "var(--accent)")
        elif kind == "path":
            try:
                made["paths"] = flattened(given.get("d", ""))
            except (ValueError, IndexError):
                raise Fail(
                    f"{path} has a path with a command that --draw does not know. Use M, L, H, V, Q, C and Z."
                ) from None
        elif kind == "line":
            made["paths"] = [[(value("x1"), value("y1")), (value("x2"), value("y2"))]]
        elif kind in ("polyline", "polygon"):
            found = [float(v) for v in re.findall(r"-?[\d.]+", given.get("points", ""))]
            points = list(zip(found[::2], found[1::2]))
            made["paths"] = [points + (points[:1] if kind == "polygon" else [])]
        elif kind == "rect":
            q = min(value("rx"), box.w / 2, box.h / 2)
            x, y, r, b = box.x, box.y, box.right, box.bottom
            made["paths"] = flattened(
                f"M{x + q} {y}H{r - q}Q{r} {y} {r} {y + q}V{b - q}Q{r} {b} {r - q} {b}H{x + q}Q{x} {b} {x} {b - q}V{y + q}Q{x} {y} {x + q} {y}Z"
            )
        else:
            rx = value("rx", value("r"))
            ry = value("ry", value("r"))
            cx, cy = value("cx"), value("cy")
            if "data-at" in e.attrib:
                (cx, cy), rx, ry = box.center, box.w / 2, box.h / 2
            made["paths"] = [[(cx + x * rx, cy + y * ry) for x, y in circle(0, 0, 1)]]
        return made

    walk(root, {})
    return shapes


def change(args: argparse.Namespace) -> None:
    since = time.perf_counter()
    must_look(args)
    must_agree(args)
    picture_out(args)
    before, after = both(args)
    frame = frame_of(args, after)
    marks = read_marks(after, args)
    at = after.region(args.at)[0] if args.at else None
    hidden = [r for side in (before, after) for r in secrets(side, args.redact)]
    for spec in args.redact:
        after.region(spec)
    aims = [m.region for m in marks] + ([at] if at else [])
    tall = max(before.tall, after.tall)
    for page in (before, after):
        page.tall = tall
        page.cut(aims, args.full)
    level(before, after)
    same_size(before, after)
    if not at and after.finder and (dialog := after.finder.dialog()):
        small = dialog.box.w * dialog.box.h < after.size[0] * after.size[1] * 0.8
        if small and all(m.region.meets(dialog.box) for m in marks):
            at = dialog.box
    found = changes.areas(before, after)
    if at:
        found = [a for a in found if a.meets(at)]
    if not found:
        print(
            f"Before and after are identical{' in ' + args.at if args.at else ''}: every pixel matches ({after.image.width}x{after.image.height}). No picture is written. For a change with no visible effect, this line is the proof. If you expected a difference, check that the two sides come from different builds."
        )
        return
    groups, shifts = changes.grouped(before, after, found)
    groups = groups or shifts
    themes = before.dark != after.dark
    if themes and not at:
        at = Box(0, 0, *after.size)
    told = changes.kin_at(after, [m.region for m in marks])
    layout = args.layout or best_layout(
        frame in HANDHELD, themes, after, marks, groups, at
    )
    if themes and not args.names and not marks:
        args.names = ["Dark", "Light"] if before.dark else ["Light", "Dark"]
    more = SIDES[layout](before, after, marks, groups, at, found)
    for page in (before, after):
        page.redact(hidden)
    if layout == "phone":
        must_fit(frame, after)
        more["strip"] = needs_strip(frame, before, after)
    elif frame in HANDHELD:
        frame = None
    plan = Plan(
        after,
        before=before,
        frame=frame,
        names=tuple(args.names or ("Before", "After")),
        scale=MARK_SIZES[args.marks],
        **more,
    )
    shown = 290 if layout == "phone" else WIDTH - 2 * PAD
    whole = layout in ("phone", "grid", "zoom")
    wide = after.size[0] if whole else plan.crop.w
    density = density_for(wide, shown if whole or plan.stacked else 405, after.scale)
    look_ = look_of(args.style, after, args.accent, args.backdrop)
    image, made = Stage(density).draw(plan, look_, shared_ground(args, after))
    save_image(image, args.out, made.spots)
    what = f"{args.style}, {layout}"
    report(args.out, image, what, made.notes, since, args.look, before, after)
    if not themes:
        unnamed(marks, groups, told, layout)


def both(args: argparse.Namespace) -> tuple[Page, Page]:
    before = open_page(args.before, args.scale, args.address, args.sheet)
    after = open_page(args.after, args.scale, args.address, args.sheet)
    after.strict = False
    return before, after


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


def best_layout(
    phone: bool, themes: bool, after: Page, marks: list, groups: list, at: Box | None
) -> str:
    if phone:
        return "phone"
    if len(marks) >= MANY:
        return "grid"
    if themes:
        return "stack"
    region = at or subject(marks, groups)
    apart = region.w > after.size[0] / 3 or region.h > after.size[1] / 3
    if not marks and not at and len(groups) >= (FEW if apart else MANY):
        return "grid"
    if region.w <= 320 and region.h <= 170:
        return "zoom"
    return "stack" if region.w / region.h >= 2 else "side"


def subject(marks: list[Mark], groups: list) -> Box:
    return changes.union([m.region for m in marks] or [g.region for g in groups])


def phone_side(before, after, marks, groups, at, found) -> dict:
    return {"layout": "pair", "marks": marks}


def pair_side(stacked: bool):
    def side(before, after, marks, groups, at, found) -> dict:
        region = at or subject(marks, groups)
        least = (480, 120) if stacked else (320, 240)
        crop = clean(around(region, after, 14, least), region, before, after)
        return {"layout": "pair", "crop": crop, "marks": marks, "stacked": stacked}

    return side


def zoom_side(before, after, marks, groups, at, found) -> dict:
    region = at or subject(marks, groups)
    ratio = 165 / 405
    wide = max(region.w + 40, (region.h + 30) / ratio, 240)
    crop = clean(fit(region, after, wide, wide * ratio), region, before, after)
    across, down = after.size
    tall = min(down, max(across * 0.42, crop.bottom + 24))
    context = Box(0, 0, across, tall)
    return {"layout": "zoompair", "crop": crop, "context": context, "stacked": True}


def grid_side(before, after, marks, groups, at, found) -> dict:
    items = [(m.region, m.text) for m in marks] or [(g.region, g.text) for g in groups]
    cells = []
    for region, text in items:
        touched = [a for a in found if a.meets(region)]
        homes = [g.home for g in groups if g.home and g.region.meets(region)]
        whole = changes.union([region, *touched, *homes])
        if whole.w > 420 or whole.h > 160:
            whole = region
        by = max(1, (whole.w + 26) / 160, (whole.h + 16) / 48)
        crop = clean(fit(whole, after, 160 * by, 48 * by), whole, before, after)
        cells.append({"region": region, "text": text, "crop": crop})
    return {"layout": "grid", "changes": cells, "stacked": True}


SIDES = {
    "phone": phone_side,
    "stack": pair_side(True),
    "side": pair_side(False),
    "zoom": zoom_side,
    "grid": grid_side,
}


def unnamed(marks: list[Mark], groups: list, told: set[str], layout: str) -> None:
    if marks or layout == "grid":
        rest = [
            g
            for g in groups
            if marks
            and g.kin not in told
            and not any(a.meets(m.region) for a in g.areas for m in marks)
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


def where(region: Box) -> str:
    return ",".join(f"{v:.0f}" for v in region)


def described(group) -> str:
    return f"{group.selector or 'area'} at {where(group.region)} ({group.text})"


def compare(args: argparse.Namespace) -> None:
    since = time.perf_counter()
    if args.out.suffix != ".html":
        raise Fail(f"{args.out.name}: write a .html file.")
    before, after = both(args)
    at = after.region(args.at)[0] if args.at else None
    level(before, after)
    same_size(before, after)
    sides = [before.image, after.image]
    if at:
        box = [round(v * after.scale) for v in (at.x, at.y, at.right, at.bottom)]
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
        found = [area for area in found if area.meets(at)]

    def lossless(image: Image.Image) -> str:
        out = io.BytesIO()
        image.save(out, "WEBP", lossless=True, method=4)
        return b64encode(out.getvalue()).decode()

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
    with writing(args.out) as tmp:
        tmp.write_text(page, encoding="utf-8")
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


def look_at(args: argparse.Namespace) -> None:
    print(look.look(args.files, args.look))
    print(
        f"Positions that you read on it are its own pixels: pass --sheet {args.look}."
    )


def batch(args: argparse.Namespace) -> None:
    commands, made, failed, ground = parser(), [], 0, None
    for number, line in enumerate(sys.stdin, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        try:
            words = shlex.split(line)
            if words[0] == "batch":
                raise Fail("a batch can't hold a batch.")
            one = commands.parse_args(words)
            if args.style and "style" in one and not getattr(one, "bare", False):
                one.style = one.style or args.style
            if "sheet" in one:
                one.sheet = one.sheet or args.sheet
            if "ground" in one:
                one.ground = ground
            one.run(one)
            if args.shared_backdrop:
                ground = getattr(one, "ground", ground)
            if "out" in one and one.out.suffix in look.SHOWN:
                made.append(one.out)
        except ValueError:
            failed += 1
            print(
                f"error: line {number} has a quote that nothing closes. Put a text with ' in double quotes."
            )
        except (Fail, SystemExit) as problem:
            failed += 1
            why = f": {problem}" if isinstance(problem, Fail) else ""
            print(f"error: line {number} made no file{why}")
    if args.look and made:
        print(f"look: {look.look(made, args.look)}")
    if failed:
        raise Fail(
            f"{failed} of the lines failed. The others are done: run only the failed ones again."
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


def picture(text: str) -> str:
    if re.match(r"(https?|file)://", text) or Path(text).suffix in (".html", ".htm"):
        raise argparse.ArgumentTypeError(
            f"{text} is a page. Take its screenshot in your browser, and give the .png"
        )
    return str(existing(text))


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


class Commands(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.exit(2, f"error: {message}. `{self.prog} --help` lists every flag.\n")


def parser() -> argparse.ArgumentParser:
    page = argparse.ArgumentParser(add_help=False)
    page.add_argument(
        "--scale",
        type=positive,
        help="pixel ratio of an image without a saved page. Default: read from its size",
    )
    page.add_argument(
        "--address", help="text of the address bar, in place of the one of the page"
    )
    seen = argparse.ArgumentParser(add_help=False)
    seen.add_argument(
        "--sheet",
        type=existing,
        metavar="FILE",
        help="a picture that `look` made: every X,Y,W,H is in the pixels of it, not of the image",
    )
    window = argparse.ArgumentParser(add_help=False)
    window.add_argument(
        "--full", action="store_true", help="the whole page, not one window of it"
    )

    def inside(names) -> argparse.ArgumentParser:
        given = argparse.ArgumentParser(add_help=False)
        given.add_argument(
            "--frame",
            choices=names,
            help="what stands around the screenshot. "
            + "; ".join(f"{name}: {FRAMES[name]}" for name in names),
        )
        given.add_argument(
            "--phone",
            action="store_const",
            const="phone",
            dest="frame",
            help="short for --frame phone",
        )
        given.add_argument(
            "--no-browser",
            action="store_true",
            help="no browser bar, also not on the screen of a laptop or a monitor",
        )
        return given

    look = argparse.ArgumentParser(add_help=False)
    look.set_defaults(ground=None)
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
        help="the ground behind the screenshot and its frame. "
        + "; ".join(f"{k}: {v}" for k, v in BACKDROPS.items())
        + ". Default: the one that suits the style",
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
        help="also write a small check picture here",
    )
    coded = argparse.ArgumentParser(add_help=False)
    group = coded.add_argument_group("encoding, when the defaults do not fit")
    group.add_argument("--fps", type=int, help="60 for an .mp4, 20 for a .gif")
    group.add_argument("--width", type=int, help="in pixels: 960 for a .gif")
    group.add_argument("--crf", type=int, help=".mp4: 23, and lower is larger")
    group.add_argument("--colors", type=int, help=".gif: 256")
    group.add_argument("--dither", choices=clips.DITHERS, help=".gif: sierra2_4a")
    sides = argparse.ArgumentParser(add_help=False)
    sides.add_argument("before", type=picture, metavar="BEFORE")
    sides.add_argument("after", type=picture, metavar="AFTER")
    sides.add_argument(
        "--at", metavar="REGION", help="look only at this part of the page"
    )

    whole = Commands(prog="capture", description=__doc__)
    commands = whole.add_subparsers(required=True, metavar="COMMAND")

    p = commands.add_parser(
        "shot",
        parents=[page, seen, window, inside(FRAMES), look, marks, out, check],
        help="one page, with marks, a close-up or a title",
    )
    p.add_argument("source", type=picture, metavar="IMAGE")
    p.add_argument(
        "--bare",
        action="store_true",
        help="no backdrop and no frame: round corners and a shadow",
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
        help="your own SVG shapes over the page, in its CSS pixels",
    )
    p.add_argument("--subtitle", help="one line under the title")
    p.set_defaults(run=shot)

    p = commands.add_parser(
        "change",
        parents=[
            page,
            seen,
            window,
            inside((*HANDHELD, "none")),
            look,
            marks,
            sides,
            out,
            check,
        ],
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
    p.set_defaults(run=change)

    p = commands.add_parser(
        "compare",
        parents=[page, seen, sides, out],
        help="before and after as a web page with a slider and a pixel difference view",
    )
    p.add_argument("--title", default="Before and after")
    p.add_argument("--caption", help="one sentence that states the change")
    p.add_argument("--before-label", default="Before")
    p.add_argument("--after-label", default="After")
    p.set_defaults(run=compare)

    p = commands.add_parser(
        "film",
        parents=[page, seen, inside(FRAMES), look, out, check, coded],
        help="a clip of a flow, from one screenshot before the first step and one after each step",
    )
    p.set_defaults(bare=False)
    p.add_argument("stills", type=picture, nargs="+", metavar="IMAGE")
    p.add_argument(
        "--do",
        action="append",
        default=[],
        metavar="STEP",
        help=f"what leads from one screenshot to the next: {video.STEPS}",
    )
    p.add_argument(
        "--result", metavar="REGION:TEXT", help="point at what the last step changed"
    )
    p.set_defaults(run=video.film)

    p = commands.add_parser(
        "clip",
        parents=[page, seen, inside(FRAMES), look, marks, out, check, coded],
        help="a recording from any tool: framed, marked, captioned, and without its pauses",
    )
    p.add_argument("recording", type=existing)
    p.add_argument(
        "--caption",
        action="append",
        default=[],
        metavar="[START-END:]TEXT",
        help="a step below the clip. START and END are seconds in the recording, for marks too: --point '2-4:text=Save:Saves at once'",
    )
    p.add_argument(
        "--zoom",
        action="append",
        default=[],
        metavar="START-END:REGION",
        help="move the camera to this part, and back",
    )
    p.add_argument(
        "--part",
        metavar="START-END",
        help="only these seconds of the recording. All other seconds stay as they are",
    )
    p.add_argument("--bare", action="store_true", help="no backdrop and no frame")
    p.add_argument(
        "--keep-pauses", action="store_true", help="do not cut still moments"
    )
    p.set_defaults(run=recording.clip)

    p = commands.add_parser(
        "look",
        help="one small picture of many pictures and clips, to check them or to read regions from, for few tokens",
    )
    p.add_argument("files", type=existing, nargs="+", metavar="FILE")
    p.add_argument(
        *("-o", "--look"),
        type=output,
        required=True,
        metavar="FILE",
        help="where the picture goes, to read it in the same turn",
    )
    p.set_defaults(run=look_at)

    p = commands.add_parser(
        "batch",
        parents=[seen, check],
        help="many commands from standard input, one on each line, and one check picture of them all",
    )
    p.add_argument(
        "--style",
        choices=STYLES,
        help="for each line that names no style and no --bare",
    )
    p.add_argument(
        "--shared-backdrop",
        action="store_true",
        help="the backdrop of the first picture for all of them",
    )
    p.set_defaults(run=batch)

    return whole


def main() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    args = parser().parse_args()
    try:
        args.run(args)
    except Fail as problem:
        sys.exit(f"error: {problem}")


if __name__ == "__main__":
    main()
