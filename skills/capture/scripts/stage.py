"""The finished look: styles, backdrops, frames, marks and layouts."""

import argparse
import base64
import io
import math
from collections.abc import Callable
from dataclasses import dataclass, field, replace

from PIL import (
    Image,
    ImageChops,
    ImageDraw,
    ImageEnhance,
    ImageFilter,
    UnidentifiedImageError,
)

from frames import BEZEL, HARDWARE, paint_camera
from draw import (
    Box,
    Canvas,
    Color,
    Part,
    Point,
    Shadow,
    Type,
    bounds,
    circle,
    color,
    flattened,
    mix,
    quad,
    trace,
)
from output import Fail
from page import Page
from place import Busy, Spot, beside, bow, clamp, pin_at, place

WIDTH, PAD, BARE, BAR = 900, 34, 18, 46
DENSE = 0.24
STYLES = {
    "ink": "most changes, and always when something is wrong",
    "paper": "four or more labels on one page, and docs",
    "blueprint": "how something works: an API, a setup, an internal tool",
    "frost": "a launch, a changelog, a post",
}
BACKDROPS = {
    "tint": "one calm color from the page, for a review",
    "dots": "dotted paper, for docs and guides",
    "grid": "blueprint lines, for how something works",
    "night": "dark gray, to make a light page stand out. A dark page gets lost on it",
    "blur": "the page itself, blurred, for a launch or a post",
}
MARK_SIZES = {"S": 0.8, "M": 1, "L": 1.3}
WHITE, INK, PALE = color("#ffffff"), color("#17191e"), color("#f3f4f6")
HARD = (
    Shadow(0, 0, 0.5, 0.35),
    Shadow(1, 1, 0, 0.24),
    Shadow(3, 3, -1, 0.24),
    Shadow(9, 9, -5, 0.3),
)
SOFT = (Shadow(0, 0, 0.5, 0.35), Shadow(1, 1, 0, 0.24), Shadow(6, 7, -3, 0.34))
CHIP = (Shadow(0, 0, 0.5, 0.35), Shadow(1, 1, 0, 0.2), Shadow(4, 4, -2, 0.25))
CARD = (Shadow(0, 0, 0.5, 0.3), Shadow(1, 1, 0, 0.12), Shadow(7, 7, -5, 0.28))
PLATE = (
    Shadow(0, 0, 0.5, 0.4),
    Shadow(2, 2, 0, 0.2),
    Shadow(12, 12, -6, 0.34),
    Shadow(28, 24, -16, 0.4),
)
WINDOW = (
    Shadow(1, 1, 0, 0.14),
    Shadow(4, 4, -2, 0.18),
    Shadow(13, 13, -8, 0.26),
    Shadow(30, 26, -20, 0.36),
)
EDGE = Shadow(0, 0, 0.5, 0.34)
GRAY_EDGE = Shadow(0, 0, 1, 0.42, color("#7d828c"))


@dataclass(frozen=True)
class Look:
    arrow: str
    font: str
    backdrop: str
    accent: Color
    back: Color
    ink: Color
    number: tuple[Color, Color]
    pin: tuple[Color, Color]
    corner: float = 0.5
    weight: int = 580
    pad: tuple[float, float] = (0.42, 0.78)
    shadows: tuple[Shadow, ...] = HARD
    pin_corner: float = 99
    fixed: bool = False
    shine: bool = False

    def radius(self, size: float) -> float:
        return self.corner if self.corner == 3 else self.corner * size


def two(arrow, font, backdrop, bright: tuple, dark: tuple, **more) -> dict:
    def one(accent, back, ink, number, pin) -> Look:
        pairs = [tuple(map(color, pair)) for pair in (number, pin)]
        return Look(
            arrow,
            font,
            backdrop,
            color(accent),
            color(back),
            color(ink),
            *pairs,
            **more,
        )

    return {False: one(*bright), True: one(*dark)}


LOOKS = {
    "ink": two(
        "line", "sans", "tint",
        ("#17191e", "#17191e", "#fff", ("#fff", "#17191e"), ("#17191e", "#fff")),
        ("#ffffff", "#fff", "#17191e", ("#17191e", "#fff"), ("#fff", "#17191e")),
    ),
    "paper": two(
        "dot", "sans", "dots",
        ("#2459d6", "#fff", "#1b1e24", ("#2459d6", "#fff"), ("#fff", "#2459d6")),
        ("#8fb2ff", "#fff", "#1b1e24", ("#2459d6", "#fff"), ("#fff", "#2459d6")),
        corner=0.65, weight=600,
    ),
    "blueprint": two(
        "plot", "mono", "grid",
        ("#1f49c9", "#1f49c9", "#fff", ("#fff", "#1f49c9"), ("#1f49c9", "#fff")),
        ("#a9c0ff", "#d9e4ff", "#14224a", ("#14224a", "#d9e4ff"), ("#d9e4ff", "#14224a")),
        corner=3, weight=500, pin_corner=3,
    ),
    "frost": two(
        "beam", "sans", "blur",
        ("#14161b", "#ffffffeb", "#14161b", ("#14161b", "#fff"), ("#fff", "#14161b")),
        ("#ffffff", "#ffffffe6", "#14161b", ("#14161b", "#fff"), ("#fff", "#14161b")),
        corner=99, weight=620, pad=(0.48, 1), shadows=SOFT, shine=True,
    ),
}  # fmt: skip


def look_of(
    style: str, page: Page, accent: str | None = None, backdrop: str | None = None
) -> Look:
    found = LOOKS[style][page.dark]
    found = replace(found, backdrop=backdrop or found.backdrop)
    if not accent:
        return found
    own = color(accent)
    return replace(found, accent=own, back=own, ink=WHITE, fixed=True)


def shared_ground(args: argparse.Namespace, page: Page) -> Page:
    if not args.ground and not getattr(args, "bare", False):
        args.ground = page
    fits = args.ground and args.ground.dark == page.dark
    return args.ground if fits else page


def must_look(args: argparse.Namespace) -> None:
    if args.style or getattr(args, "bare", False):
        return
    uses = "\n".join(f"  --style {name:10} {use}" for name, use in STYLES.items())
    bare = "\n  --bare             one plain screen that is only there to be read, or many screens in a row"
    raise Fail(
        f"Pick the look that fits. There is no default:\n{uses}{bare if hasattr(args, 'bare') else ''}"
    )


KINDS = {
    "point": "arrow",
    "brace": "brace",
    "bracket": "brackets",
    "underline": "underline",
}


def read_mark(page: Page, name: str, spec: str) -> "Mark":
    region, text = page.region(spec, labelled=True, every=name == "brace")
    if not text:
        raise Fail(
            f"--{name} '{spec}' has no text. Write it as REGION:TEXT, in four words or less."
        )
    return Mark(KINDS[name], region, text)


@dataclass
class View:
    page: Page
    x: float
    y: float
    w: float
    h: float
    s: float
    crop: Box
    top: float = 0
    handheld: bool = False
    frame: Box | None = None
    radius: float = 0
    camera: Box | None = None

    @property
    def inside(self) -> Box:
        return Box(self.x, self.y + self.top, self.w, self.h - self.top)

    @property
    def bottom(self) -> float:
        return self.frame.bottom if self.frame else self.y + self.h

    def at(self, region, pad: float = 0) -> Box:
        x, y, w, h = region
        return Box(
            self.x + (x - self.crop.x) * self.s - pad,
            self.y + self.top + (y - self.crop.y) * self.s - pad,
            w * self.s + 2 * pad,
            h * self.s + 2 * pad,
        )


@dataclass
class Mark:
    kind: str
    region: Box
    text: str
    view: View | None = None
    plate: Box | None = None
    k: float = 1
    size: float = 0
    number: int = 0
    w: float = 0
    h: float = 0
    target: Box = Box(0, 0, 0, 0)
    least: float = 34


@dataclass
class Made:
    parts: list[Part]
    notes: list[dict] = field(default_factory=list)
    cards: list[Box] = field(default_factory=list)
    spots: list[list[float]] = field(default_factory=list)


@dataclass
class Plan:
    page: Page
    layout: str = "page"
    before: Page | None = None
    marks: list[Mark] = field(default_factory=list)
    zoom: dict | None = None
    title: str = ""
    subtitle: str = ""
    drawing: list | None = None
    crop: Box | None = None
    context: Box | None = None
    changes: list[dict] = field(default_factory=list)
    names: tuple[str, str] = ("Before", "After")
    stacked: bool = False
    frame: str | None = None
    strip: bool = False
    browser: bool = True
    bare: bool = False
    scale: float = 1


class Stage:
    def __init__(self, density: float) -> None:
        self.density = density

    def snap(self, v: float) -> float:
        return round(v * self.density) / self.density

    def view(
        self,
        page: Page,
        x: float,
        y: float,
        w: float,
        crop=None,
        bar: bool = False,
        radius: float = 11,
        edge: Shadow | None = EDGE,
        flat: bool = False,
        strip: float = 0,
    ) -> tuple[View, Part]:
        crop = Box(*crop) if crop else Box(0, 0, *page.size)
        x, y, w = self.snap(x), self.snap(y), self.snap(w)
        s = w / crop.w
        h, top = self.snap(crop.h * s), BAR if bar else self.snap(strip)
        view = View(page, x, y, w, h + top, s, crop, top, radius=radius)
        whole = Box(x, y, w, h + top)

        def paint(on: Canvas) -> None:
            if not flat:
                on.shadows(whole, radius, (*WINDOW, *([edge] if edge else [])))
            if bar:
                on.rect(whole, color("#26292e" if page.dark else "#f6f6f7"), radius)
                paint_bar(on, page, x, y, w)
            elif top:
                on.rect(whole, top_color(page), radius)
            shown = Box(*(v * page.scale for v in crop))
            on.picture(page.image, view.inside, shown, (0 if top else radius, radius))

        return view, Part(whole, paint)

    def hardware(
        self,
        name: str,
        page: Page,
        x: float,
        y: float,
        w: float,
        strip: bool = False,
        browser: bool = True,
    ) -> tuple[View, Part]:
        kind = HARDWARE[name]
        wide = w * kind.body
        left, rim, corner = x + (w - wide) / 2, wide * kind.rim, wide * kind.corner
        view, screen = self.view(
            page,
            left + rim,
            y + rim,
            wide - 2 * rim,
            bar=browser and bool(page.address) and not kind.handheld,
            radius=corner - rim,
            flat=True,
            strip=wide * kind.status_bar if strip else 0,
        )
        body = Box(left, y, wide, view.h + 2 * rim)
        across, tall = (share * w for share in kind.foot)
        foot = Box(x + (w - across) / 2, body.bottom, across, tall)
        view.handheld = kind.handheld
        view.frame = body.around(foot) if tall else body
        if kind.camera:
            cw, ch, down = (share * view.w for share in kind.camera)
            view.camera = Box(view.x + (view.w - cw) / 2, view.y + down, cw, ch)

        def paint(on: Canvas) -> None:
            on.shadows(body, corner, WINDOW)
            if kind.buttons:
                kind.buttons(on, body, kind.edge)
            if kind.paint_foot:
                kind.paint_foot(on, foot)
            on.rect(body, kind.edge, corner)
            on.rect(body.grown(-1.5), BEZEL, corner - 1.5)
            screen.paint(on)
            if view.camera:
                paint_camera(on, view.camera)

        return view, Part(view.frame, paint)

    def draw(self, plan: Plan, look: Look, ground: Page) -> tuple[Image.Image, Made]:
        made = getattr(self, plan.layout)(plan, look)
        around = (18, 6, 18, 34) if plan.bare else (PAD,) * 4
        boxes = [p.box for p in made.parts if p.box]
        d = self.density
        x = math.floor((min(b.x for b in boxes) - around[0]) * d) / d
        y = math.floor((min(b.y for b in boxes) - around[1]) * d) / d
        w = math.ceil(max(b.right for b in boxes) + around[2] - x)
        h = math.ceil(max(b.bottom for b in boxes) + around[3] - y)
        size = (round(w * d), round(h * d))
        if plan.bare:
            image = Image.new("RGBA", size, (255, 255, 255, 0))
        else:
            image = paint_backdrop(look.backdrop, ground, w, h, d)
        on = Canvas(image, d, (x, y))
        for part in made.parts:
            part.paint(on)
        spots = [
            *made.cards,
            *(n["box"].around(n["target"]) for n in made.notes if n.get("box")),
        ]
        made.spots = [shares(b.grown(12), x, y, w, h) for b in spots]
        return image, made

    def annotate(
        self,
        W: float,
        H: float,
        look: Look,
        page: Page,
        marks: list[Mark],
        views: list[View],
        scale: float,
        area: Box,
        taken: list[Box] = (),
    ) -> Made:
        busy, many = Busy(W, H, views), len(marks) > 1
        taken, notes = list(taken), []
        under, lines, labels = [], [], []
        if busy.share > DENSE and not look.fixed and look.arrow == "line":
            accent = spare(page)
            look = replace(
                look, accent=accent, back=accent, ink=WHITE, number=(WHITE, accent)
            )
        ready = []
        for i, m in enumerate(marks):
            k = scale * (
                clamp(math.sqrt(m.view.s / 0.8), 0.9, 1.4)
                if m.view is views[0]
                else 1.1
            )
            size = max(13, (14.5 if i else 18) * k)
            number = i + 1 if many else 0
            w, h = measured(look, m.text, size, number)
            ready.append(
                replace(
                    m,
                    k=k * (0.92 if i else 1.12),
                    size=size,
                    number=number,
                    target=m.view.at(m.region),
                    least=LEAST.get(look.arrow, 34),
                    w=w,
                    h=h,
                )
            )
        marks = ready
        put: list[Spot | None] = [None] * len(marks)
        braces: dict[int, str] = {}

        def room(m: Mark) -> list[Box]:
            return [
                *(o.target.grown(4) for o in marks if o is not m),
                *taken,
                *(p.box.grown(6) for p in put if p),
            ]

        def hugging(m: Mark) -> tuple[Spot, str] | None:
            t, found = m.target, []
            right = t.x - area.x < area.right - t.right
            for side in "rl" if right else "lr":
                tip = brace_tip(t, m.k, side)
                x = tip[0] - 6 - m.w if side == "l" else tip[0] + 6
                box = Box(x, tip[1] - m.h / 2, m.w, m.h)
                if any(box.meets(r) for r in room(m)):
                    continue
                beyond = box.x < area.x or box.right > area.right
                covers = busy.under(box)
                found.append((covers + 6 * beyond, len(found), Spot(box, covers), side))
            return min(found)[2:] if found else None

        for i, m in enumerate(marks):
            if m.kind == "brace":
                if near := hugging(m):
                    put[i], braces[i] = near
            elif m.kind != "arrow":
                put[i] = beside(m, busy, area, room(m))
        arrows = [i for i, m in enumerate(marks) if m.kind == "arrow"]
        held = [
            *taken,
            *(p.box for p in put if p),
            *(m.target for m in marks if m.kind != "arrow"),
        ]
        spots = place([marks[i] for i in arrows], busy, area, views, held)
        for i, spot in zip(arrows, spots):
            put[i] = spot
        for i, m in enumerate(marks):
            p, kind = put[i], m.kind
            if kind == "brace" and not p:
                put[i] = p = beside(m, busy, area, room(m))
                kind = "brackets"
            if kind == "arrow" and (not p or p.covers > 14):
                put[i] = None
                near = beside(m, busy, area, room(m))
                if near and (not p or near.covers < p.covers * 0.6):
                    p, kind = near, "brackets"
                put[i] = p
            if not p:
                notes.append({"text": m.text, "problem": "has no room"})
                continue
            if kind == "brace":
                lines.append(brace(m.target, look.accent, m.k, braces[i]))
            elif kind == "underline":
                t = m.target
                y = t.bottom + 4 * m.k
                lines.append(stroked([[(t.x, y), (t.right, y)]], look.accent, m.k, 3.2))
            elif kind == "brackets":
                lines.append(brackets(m.target.grown(8), look.accent, m.k))
            else:
                lines.append(
                    arrow(look.arrow, p.start, p.end, p.bend, m.k, look.accent)
                )
                if p.crossing:
                    under.append(quad(p.start, bow(p.start, p.end, p.bend), p.end))
            labels.append(label(look, p.box, m.text, m.size, m.number))
            notes.append(
                {
                    "text": m.text,
                    "kind": kind,
                    "covers": round(p.covers),
                    "crosses": p.crossing,
                    "box": p.box,
                    "target": m.target,
                }
            )
        for a in notes:
            if a.get("box"):
                a["overlaps"] = any(
                    b is not a and b.get("box") and a["box"].meets(b["box"])
                    for b in notes
                )
        veil = [soften(under, scale, page, views[0].inside)] if under else []
        return Made([*veil, *lines, *labels], notes)

    def page(self, plan: Plan, look: Look) -> Made:
        W, page, marks = WIDTH, plan.page, plan.marks
        side = BARE if plan.bare else PAD
        heading = Type(32, 650, spacing=-0.01)
        more = heading.lines(plan.title, W - 2 * side)[1:] if plan.title else []
        lower = len(more) * heading.size * 1.3
        head = (78 if plan.subtitle else 50) + lower if plan.title else 0
        top = (6 if plan.bare else PAD) + head
        if plan.frame in HARDWARE:
            view, shown = self.hardware(
                plan.frame, page, side, top, W - 2 * side, browser=plan.browser
            )
        else:
            view, shown = self.view(
                page, side, top, W - 2 * side,
                bar=plan.frame == "browser", edge=GRAY_EDGE if plan.bare else EDGE,
            )  # fmt: skip
        listed = len(marks) > 3
        below = 20 + math.ceil(len(marks) / 3) * 38 if listed else 0
        H = view.bottom + (34 if plan.bare else PAD) + below
        parts = [shown]
        dark = not plan.bare and dark_ground(look.backdrop, page)
        ink = PALE if dark else INK
        if plan.title:
            wide = W - 2 * side
            parts += words(
                side,
                PAD - 8,
                wide,
                plan.title,
                heading,
                ink,
                "center",
            )
            if plan.subtitle:
                parts += words(
                    side,
                    PAD + 38 + lower,
                    wide,
                    plan.subtitle,
                    Type(18, 450, spacing=-0.01),
                    (*ink[:3], 0.78),
                    "center",
                )
        if listed:
            listing = in_order(marks, lambda m: view.at(m.region))
            busy, wide = Busy(W, H, [view]), (W - 2 * side) / 3
            targets = [view.at(m.region) for m in listing]
            notes, used = [], []
            for i, m in enumerate(listing):
                spot = pin_at(targets[i], busy, used, targets, view.inside)
                used.append(spot.box)
                notes.append(
                    {
                        "text": m.text,
                        "kind": "number",
                        "covers": round(spot.covers),
                        "box": spot.box,
                        "target": targets[i],
                    }
                )
                x, y = side + i % 3 * wide, view.bottom + 42 + i // 3 * 38
                parts += [
                    pin(look, *spot.end, i + 1),
                    pin(look, x + 13, y, i + 1, 12.5),
                    *words(x + 34, y - 11, wide - 38, m.text, Type(16, 560, spacing=-0.01), ink),
                ]  # fmt: skip
            return Made(parts, notes)
        if plan.drawing:
            parts.append(own(plan.drawing, view, look))
        taken, views, first = [], [view], []
        if zoom := plan.zoom:
            box, source, close, drawn = self.closeup(W, H, view, zoom, look, marks)
            parts += drawn
            taken, views = [box, source], [view, close]
            if zoom["text"]:
                kind = "plate" if zoom["round"] else "arrow"
                first = [Mark(kind, zoom["focus"], zoom["text"], close, box)]
        plates = [m for m in first if m.kind == "plate"]
        pointed = [replace(m, view=view) for m in marks]
        if first and not plates:
            pointed = first + pointed
        else:
            pointed = in_order(pointed, lambda m: view.at(m.region))
        drawn = Made([])
        if pointed:
            keep = taken[1:] if zoom and not plates else taken
            drawn = self.annotate(
                W, H, look, page, pointed, views, plan.scale, area(W, H), keep
            )
        for m in plates:
            size = 18 * plan.scale
            w, h = measured(look, m.text, size)
            x = clamp(m.plate.x + m.plate.w / 2 - w / 2, 8, W - w - 8)
            at = Box(x, m.plate.bottom - 6, w, h)
            parts.append(label(look, at, m.text, size))
            drawn.notes.insert(
                0,
                {
                    "text": m.text,
                    "kind": "plate",
                    "covers": 0,
                    "box": m.plate,
                    "target": Box(m.plate.x, m.plate.bottom, m.plate.w, h),
                },
            )
        return Made([*parts, *drawn.parts], drawn.notes)

    def pair(self, plan: Plan, look: Look) -> Made:
        W, gap, (was, now) = WIDTH, 22, plan.names
        before, after, taken = plan.before, plan.page, []
        if plan.frame in HARDWARE:
            w = 290
            left, right = (34, 340) if plan.marks else (128, 482)
            a, one = self.hardware(plan.frame, before, left, 78, w, plan.strip)
            b, two_ = self.hardware(plan.frame, after, right, 78, w, plan.strip)
            parts = [one, two_]
            for x, name, new in ((left, was, False), (right, now, True)):
                wide = chip_size(name, 17)[0]
                parts.append(chip(x + w / 2 - wide / 2, 30, name, new, 17))
            H = max(a.bottom, b.bottom) + 40
            room = Box(346, 8, W - 354, H - 16)
        elif plan.stacked:
            w = W - 2 * PAD
            a, one = self.view(before, PAD, PAD, w, plan.crop)
            b, two_ = self.view(after, PAD, a.bottom + 30, w, plan.crop)
            parts = [
                one,
                two_,
                chip(PAD + 14, a.y - 13, was, False),
                chip(PAD + 14, b.y - 13, now, True),
            ]
            taken = [
                Box(a.x, a.y - 13, a.w, a.h + 13),
                Box(PAD + 14, b.y - 13, chip_size(now)[0], 28),
            ]
            H = b.bottom + PAD
            room = area(W, H)
        else:
            w, y = (W - 2 * PAD - gap) / 2, PAD + 30
            a, one = self.view(before, PAD, y, w, plan.crop)
            b, two_ = self.view(after, PAD + w + gap, y, w, plan.crop)
            parts = [
                one,
                two_,
                chip(PAD, PAD - 10, was, False, 15),
                chip(b.x, PAD - 10, now, True, 15),
            ]
            H = b.bottom + PAD
            room = Box(b.x - 6, 8, W - 2 - b.x, H - 16)
        if not plan.marks:
            return Made(parts)
        marks = in_order(
            [replace(m, view=b) for m in plan.marks], lambda m: b.at(m.region)
        )
        drawn = self.annotate(W, H, look, after, marks, [b], plan.scale, room, taken)
        return Made([*parts, *drawn.parts], drawn.notes)

    def zoompair(self, plan: Plan, look: Look) -> Made:
        gap, after = 22, plan.page
        view, whole = self.view(
            after, PAD, PAD, WIDTH - 2 * PAD, plan.context, bar=plan.frame == "browser"
        )
        w, y = (WIDTH - 2 * PAD - gap) / 2, view.bottom + 50
        _, one = self.view(plan.before, PAD, y, w, plan.crop)
        b, two_ = self.view(after, PAD + w + gap, y, w, plan.crop)
        spot, box = view.at(plan.crop, 3), view.inside.grown(-3)
        x, top = max(spot.x, box.x), max(spot.y, box.y)
        ring = Box(
            x, top, min(spot.right, box.right) - x, min(spot.bottom, box.bottom) - top
        )
        return Made(
            [
                whole,
                outline(ring, look.accent),
                one,
                two_,
                chip(PAD + 12, y - 13, plan.names[0], False, 15),
                chip(b.x + 12, y - 13, plan.names[1], True, 15),
            ]
        )

    def grid(self, plan: Plan, look: Look) -> Made:
        W, gap, after = WIDTH, 14, plan.page
        view, whole = self.view(
            after, PAD, PAD, W - 2 * PAD, bar=plan.frame == "browser"
        )
        cells = in_order(plan.changes, lambda c: view.at(c["region"]))
        targets = [view.at(c["region"]) for c in cells]
        busy = Busy(W, view.bottom + PAD, [view])
        parts, notes, used, cards = [whole], [], [], []
        across = min(3, len(cells))
        w = (W - 2 * PAD - (across - 1) * gap) / across
        plain = LOOKS["ink"][False]
        y, tall = view.bottom + 26, 0.0
        for i, cell in enumerate(cells):
            spot = pin_at(targets[i], busy, used, targets, view.inside)
            used.append(spot.box)
            parts.append(pin(look, *spot.end, i + 1))
            notes.append(
                {"text": cell["text"], "kind": "number", "covers": round(spot.covers)}
            )
            if i and i % across == 0:
                y, tall = y + tall + gap, 0
            x = PAD + i % across * (w + gap)
            a, one = self.view(
                plan.before, x + 62, y + 44, w - 72, cell["crop"], radius=6
            )
            b, two_ = self.view(
                after, x + 62, a.bottom + 9, w - 72, cell["crop"], radius=6
            )
            card = Box(x, y, w, b.bottom + 11 - y)
            tall = max(tall, card.h)
            cards.append(card)
            title = Type(15, 620, spacing=-0.01)
            parts += [
                Part(card, lambda on, card=card: (on.shadows(card, 11, CARD), on.rect(card, WHITE, 11))),
                pin(plain, x + 23, y + 23, i + 1, 12),
                *words(x + 42, y + 13, w - 50, title.fitted(cell["text"], w - 50), title, INK),
                one,
                two_,
                *words(x + 12, a.y + a.h / 2 - 9, 48, plan.names[0], Type(13, 500), color("#6a707a")),
                *words(x + 12, b.y + b.h / 2 - 9, 48, plan.names[1], Type(13, 650), INK),
            ]  # fmt: skip
        return Made(parts, notes, cards)

    def phone(self, plan: Plan, look: Look) -> Made:
        W, zoom, page = WIDTH, plan.zoom, plan.page
        x, w = (70, 290) if zoom else (285, 330)
        if plan.frame:
            view, body = self.hardware(plan.frame, page, x, PAD, w, plan.strip)
        else:
            view, body = self.view(page, x, PAD, w, radius=w * 0.06, edge=GRAY_EDGE)
            view.handheld = True
        H, views, parts = view.bottom + 40, [view], [body]
        if plan.drawing:
            parts.append(own(plan.drawing, view, look))
        marks = [replace(m, view=view) for m in plan.marks]
        if zoom:
            w, source = 440, view.at(zoom["region"])
            h = zoom["region"][3] / zoom["region"][2] * w
            y = clamp(source.y + source.h / 2 - h / 2, 60, H - h - 120)
            close, shown = self.view(page, 420, y, w, zoom["region"], radius=16)
            beam = [
                (source.right, source.y),
                (close.x, close.y + 14),
                (close.x, close.bottom - 14),
                (source.right, source.bottom),
            ]
            parts += [
                filled(beam, (255, 255, 255, 0.5)),
                outline(source, look.accent, 13),
                shown,
            ]
            views.append(close)
            if zoom["text"]:
                marks.insert(0, Mark("arrow", zoom["focus"], zoom["text"], close))
        if not marks:
            return Made(parts)
        marks = in_order(marks, lambda m: m.view.at(m.region))
        drawn = self.annotate(W, H, look, page, marks, views, plan.scale, area(W, H))
        return Made([*parts, *drawn.parts], drawn.notes)

    def closeup(
        self, W: float, H: float, view: View, zoom: dict, look: Look, marks: list[Mark]
    ) -> tuple[Box, Box, View, list[Part]]:
        region, round_ = zoom["region"], zoom["round"]
        source, busy = view.at(region), Busy(W, H, [view])
        keep = [view.at(m.region).grown(10) for m in marks]
        w = 250 if round_ else clamp(source.w * 2.6, 300, 460)
        h = 250 if round_ else w * region[3] / region[2]
        top, least = None, math.inf
        y = view.inside.y + 10
        while y + h < view.bottom + 6:
            x = view.x + 12
            while x + w < view.x + view.w - 12:
                box = Box(x, y, w, h)
                x += 14
                room = Box(box.x - 26, y - 26, w + 52, h + (92 if zoom["text"] else 46))
                if room.meets(source) or any(room.meets(k) for k in keep):
                    continue
                a, b = box.center, source.center
                cost = (
                    busy.under(box) * 0.05 + math.hypot(a[0] - b[0], a[1] - b[1]) * 0.03
                )
                if y + h + (60 if zoom["text"] else 0) > H:
                    cost += 40
                if cost < least:
                    top, least = box, cost
            y += 14
        if not top:
            left = source.x > view.x + view.w / 2
            top = Box(
                view.x + (20 if left else view.w - w - 20),
                clamp(view.bottom - h - 40, view.inside.y, H),
                w,
                h,
            )
        close, shown = self.view(
            view.page, top.x, top.y, w, region, radius=125 if round_ else 12, flat=True
        )
        accent = LOOKS["ink"][view.page.dark].accent
        tone = WHITE if view.page.dark else INK
        rim, corner = top.grown(3), 128 if round_ else 15

        def plate(on: Canvas) -> None:
            on.shadows(rim, corner, PLATE)
            on.rect(rim, WHITE, corner)

        if round_:
            a, b, r = source.center, top.center, source.w / 2
            turn = math.atan2(b[1] - a[1], b[0] - a[0])

            def edge(c: Point, far: float, side: int) -> Point:
                at = turn + side * math.pi / 2
                return c[0] + math.cos(at) * far, c[1] + math.sin(at) * far

            beam = [edge(a, r, 1), edge(b, 125, 1), edge(b, 125, -1), edge(a, r, -1)]
            link = [
                filled(beam, (*tone[:3], 0.08)),
                stroked([circle(*a, r)], accent, 1, 2.2, shadow=False),
            ]
        else:
            link = [
                filled(hull([source, top]), (*tone[:3], 0.1)),
                outline(source, accent, 7),
            ]
        return top, source, close, [*link, Part(rim, plate), shown]


def shares(b: Box, x: float, y: float, w: float, h: float) -> list[float]:
    left, top = max(0, b.x - x), max(0, b.y - y)
    return [
        left / w,
        top / h,
        (min(w, b.right - x) - left) / w,
        (min(h, b.bottom - y) - top) / h,
    ]


def area(W: float, H: float) -> Box:
    return Box(8, 8, W - 16, H - 16)


def in_order(items: list, at: Callable) -> list:
    """Rows from top to bottom, and each row from left to right."""
    rows: list[list] = []
    for item in sorted(items, key=lambda i: at(i).y):
        if rows and at(item).y - at(rows[-1][0]).y <= 24:
            rows[-1].append(item)
        else:
            rows.append([item])
    return [i for one in rows for i in sorted(one, key=lambda i: at(i).x)]


LEAST = {"beam": 62}
SPARE = (("#c8154b", 345), ("#1f49c9", 226), ("#0f766e", 175), ("#b45309", 26))


def spare(page: Page) -> Color:
    """A color for marks that the page itself does not use."""

    def apart(hue: int) -> float:
        off = [abs(h - hue) for h in page.hues] or [0]
        return min(min(v, 360 - v) for v in off)

    return color(max(SPARE, key=lambda s: apart(s[1]))[0])


def measured(
    look: Look, text: str, size: float, number: int = 0
) -> tuple[float, float]:
    kind = Type(size, look.weight, look.font)
    wide = kind.width(text) + 2 * look.pad[1] * size + (1.592 * size if number else 0)
    return wide, (1.26 if number else 1.25) * size + 2 * look.pad[0] * size


def label(look: Look, box: Box, text: str, size: float, number: int = 0) -> Part:
    kind = Type(size, look.weight, look.font)

    def paint(on: Canvas) -> None:
        radius = min(look.radius(size), box.h / 2)
        on.shadows(box, radius, look.shadows)
        on.rect(box, look.back, radius)
        if look.shine:
            on.shine(box, radius)
        x = box.x + look.pad[1] * size
        if number:
            wide = 1.26 * size
            left = x - 0.168 * size
            disc = Box(left, box.y + (box.h - wide) / 2, wide, wide)
            back, ink = look.number
            on.rect(disc, back, 2 if look.corner == 3 else wide / 2)
            centered(on, disc, str(number), Type(0.84 * size, 700, look.font), ink)
            x = left + wide + 0.5 * size
        on.text(x, box.y, text, kind, look.ink, box.h)

    return Part(box, paint)


def centered(on: Canvas, box: Box, text: str, kind: Type, paint: Color) -> None:
    on.text(box.x + (box.w - kind.width(text)) / 2, box.y, text, kind, paint, box.h)


def pin(look: Look, x: float, y: float, number: int, size: float = 13.5) -> Part:
    wide = 1.85 * size
    box = Box(x - wide / 2, y - wide / 2, wide, wide)
    back, ink = look.pin

    def paint(on: Canvas) -> None:
        radius = min(look.pin_corner, wide / 2)
        on.shadows(box, radius, HARD)
        on.rect(box, back, radius)
        centered(on, box, str(number), Type(size, 700, look.font), ink)

    return Part(box, paint)


def words(
    x: float, y: float, w: float, text: str, kind: Type, ink: Color, align: str = "left"
) -> list[Part]:
    parts, tall = [], kind.size * 1.3
    for i, line in enumerate(kind.lines(text, w)):
        wide = kind.width(line)
        left = x + (w - wide) / 2 if align == "center" else x
        box = Box(left, y + i * tall, wide, tall)
        parts.append(
            Part(box, lambda on, b=box, t=line: on.text(b.x, b.y, t, kind, ink, tall))
        )
    return parts


def chip_size(text: str, size: float = 14) -> tuple[float, float]:
    return Type(size, 620).width(text) + 1.4 * size, 1.93 * size


def chip(x: float, y: float, text: str, new: bool, size: float = 14) -> Part:
    box = Box(x, y, *chip_size(text, size))

    def paint(on: Canvas) -> None:
        on.shadows(box, size / 2, CHIP)
        on.rect(box, INK if new else WHITE, size / 2)
        centered(on, box, text, Type(size, 620), WHITE if new else color("#4a4f58"))

    return Part(box, paint)


def stroked(
    paths: list[list[Point]],
    paint: Color,
    k: float,
    width: float = 3,
    shadow: bool = True,
) -> Part:
    return Part(
        bounds(p for path in paths for p in path),
        lambda on: on.strokes(paths, paint, width * k, k, shadow=shadow),
    )


def filled(points: list[Point], paint: Color) -> Part:
    return Part(
        bounds(points),
        lambda on: on.strokes([], paint, 0, 1, [(points, paint)], shadow=False),
    )


def outline(r: Box, paint: Color, radius: float = 8) -> Part:
    q = min(radius, r.w / 2, r.h / 2)
    path = f"M{r.x + q} {r.y}H{r.right - q}Q{r.right} {r.y} {r.right} {r.y + q}V{r.bottom - q}Q{r.right} {r.bottom} {r.right - q} {r.bottom}H{r.x + q}Q{r.x} {r.bottom} {r.x} {r.bottom - q}V{r.y + q}Q{r.x} {r.y} {r.x + q} {r.y}Z"
    return stroked(flattened(path), paint, 0.8, 3)


def brackets(r: Box, paint: Color, k: float) -> Part:
    s = min(16 * k, r.w / 3.4, r.h / 3)
    q, x, y, R, B = min(6 * k, s / 2), r.x, r.y, r.right, r.bottom
    path = (
        f"M{x} {y + s}V{y + q}Q{x} {y} {x + q} {y}H{x + s}"
        f"M{R - s} {y}H{R - q}Q{R} {y} {R} {y + q}V{y + s}"
        f"M{R} {B - s}V{B - q}Q{R} {B} {R - q} {B}H{R - s}"
        f"M{x + s} {B}H{x + q}Q{x} {B} {x} {B - q}V{B - s}"
    )
    return stroked(flattened(path), paint, k)


def brace_tip(r: Box, k: float, side: str) -> Point:
    x = r.x - 23 * k if side == "l" else r.right + 23 * k
    return x, r.y + r.h / 2


def brace(r: Box, paint: Color, k: float, side: str) -> Part:
    x = r.x - 14 * k if side == "l" else r.right + 14 * k
    o = 9 * k if side == "l" else -9 * k
    top, end = r.y - 4, r.bottom + 4
    mid, q = (top + end) / 2, min(9 * k, (end - top) / 4)
    path = f"M{x + o} {top}Q{x} {top} {x} {top + q}V{mid - q}Q{x} {mid} {x - o} {mid}Q{x} {mid} {x} {mid + q}V{end - q}Q{x} {end} {x + o} {end}"
    return stroked(flattened(path), paint, k)


def arrow(kind: str, a: Point, b: Point, bend: float, k: float, paint: Color) -> Part:
    c = bow(a, b, bend)
    end = math.atan2(b[1] - c[1], b[0] - c[0])

    def back(length: float, spread: float) -> Point:
        return b[0] - math.cos(end + spread) * length, b[1] - math.sin(
            end + spread
        ) * length

    curve, head = quad(a, c, b), []
    if kind == "line":
        head = [back(15 * k, -0.52), b, back(15 * k, 0.52)]
        how = {"paths": [curve, head], "width": 3.6 * k}
    elif kind == "dot":
        how = {
            "paths": [curve],
            "width": 2.6 * k,
            "fills": [(circle(*b, 6 * k), paint), (circle(*b, 2.4 * k), WHITE)],
        }
        head = circle(*b, 6 * k)
    elif kind == "plot":
        head = [b, back(17 * k, -0.4), back(17 * k, 0.4), b]
        how = {
            "paths": [quad(a, c, back(8 * k, 0)), head],
            "width": 2.4 * k,
            "fills": [(circle(*a, 4 * k), paint), (head, paint)],
        }
    else:
        head = tapered(a, c, b, k)
        how = {
            "paths": [[*head, head[0]]],
            "width": 2 * k,
            "fills": [(head, paint)],
            "fade": (a, b),
        }
    return Part(
        bounds([*curve, *head]).grown(1.8 * k),
        lambda on: on.strokes(paint=paint, k=k, **how),
    )


def tapered(a: Point, c: Point, b: Point, k: float) -> list[Point]:
    points, count = quad(a, c, b, 40), 40
    head = min(21 * k, math.hypot(b[0] - a[0], b[1] - a[1]) * 0.6)
    cut, length = count, 0.0
    while cut > 0 and length < head:
        length += math.dist(points[cut], points[cut - 1])
        cut -= 1
    neck = points[cut]
    angle, left, right = math.atan2(b[1] - neck[1], b[0] - neck[0]), [], []
    for i in range(cut + 1):
        (px, py), q, o = points[i], points[min(i + 1, count)], points[max(i - 1, 0)]
        turn = math.atan2(q[1] - o[1], q[0] - o[0])
        half = (3 + 4.5 * i / max(cut, 1)) * k / 2
        left.append((px - math.sin(turn) * half, py + math.cos(turn) * half))
        right.append((px + math.sin(turn) * half, py - math.cos(turn) * half))

    def wing(side: int) -> Point:
        return (
            neck[0] - math.cos(angle) * 6 * k - side * math.sin(angle) * 11.5 * k,
            neck[1] - math.sin(angle) * 6 * k + side * math.cos(angle) * 11.5 * k,
        )

    return [*left, wing(1), b, wing(-1), *reversed(right)]


def hull(boxes: list[Box]) -> list[Point]:
    points = sorted(
        p
        for r in boxes
        for p in ((r.x, r.y), (r.right, r.y), (r.right, r.bottom), (r.x, r.bottom))
    )

    def half(some) -> list[Point]:
        made: list[Point] = []
        for p in some:
            while len(made) > 1:
                (ox, oy), (ax, ay) = made[-2:]
                if (ax - ox) * (p[1] - oy) - (ay - oy) * (p[0] - ox) > 0:
                    break
                made.pop()
            made.append(p)
        return made[:-1]

    return half(points) + half(reversed(points))


def soften(paths: list[list[Point]], k: float, page: Page, box: Box) -> Part:
    """Quiet the page under an arrow that crosses text."""

    def paint(on: Canvas) -> None:
        room = bounds(p for path in paths for p in path).grown(9 * k + 14)

        def lines(pen: ImageDraw.ImageDraw, to: Callable) -> None:
            for path in paths:
                trace(pen, [to(p) for p in path], 17 * k * on.density * 4)

        mask, (left, top) = on.shape(room, lines)
        mask = mask.filter(ImageFilter.GaussianBlur(4 * on.density))
        x, y, w, h = on.frame(box)
        inside = Image.new("L", mask.size, 0)
        inside.paste(255, (x - left, y - top, x - left + w, y - top + h))
        mask = ImageChops.multiply(mask, inside)
        under = on.image.crop(
            (left, top, left + mask.width, top + mask.height)
        ).convert("RGB")
        under = under.filter(ImageFilter.GaussianBlur(2.5 * on.density))
        veil, share = ((14, 16, 19), 0.66) if page.dark else ((255, 255, 255), 0.72)
        under = Image.blend(under, Image.new("RGB", under.size, veil), share)
        on.put(under, mask, (left, top))

    return Part(None, paint)


ICONS = {
    "panel": "M4 3H12Q14 3 14 5V11Q14 13 12 13H4Q2 13 2 11V5Q2 3 4 3ZM6.5 3V13",
    "back": "M13 8H3M7 4L3 8L7 12",
    "share": "M8 10V2M5 5L8 2L11 5M4 8V13.5H12V8",
    "plus": "M8 3V13M3 8H13",
}


def top_color(page: Page) -> Color:
    row = page.image.crop((0, 0, page.image.width, 1))
    _, tone = max(row.getcolors(row.width))
    return (*tone, 1)


def paint_bar(on: Canvas, page: Page, x: float, y: float, w: float) -> None:
    quiet = color("#9aa1ab" if page.dark else "#666d78")

    def icon(name: str, left: float, size: float) -> None:
        k, top = size / 16, y + (45 - size) / 2
        paths = [
            [(left + p[0] * k, top + p[1] * k) for p in path]
            for path in flattened(ICONS[name])
        ]
        on.strokes(paths, quiet, 1.6 * k, 1, shadow=False)

    on.rect(Box(x, y + 45, w, 1), color("#000" if page.dark else "#dfe1e4"))
    for i, tone in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        dot = Box(x + 15 + 18 * i, y + 17, 11, 11)
        on.rect(dot, mix(color("#000"), 0.18, color(tone)), 5.5)
        on.rect(dot.grown(-0.5), color(tone), 5)
    icon("panel", x + 81, 15)
    icon("back", x + 115, 14)
    icon("share", x + w - 76, 15)
    icon("plus", x + w - 30, 15)
    wide = min(360, w - 30)
    field_ = Box(x + (w - wide) / 2, y + 8.5, wide, 28)
    on.rect(field_, color("#1a1c20" if page.dark else "#e7e8eb"), 8)
    kind = Type(12.5, 500)
    text = kind.fitted(page.address, wide - 45)
    left = field_.x + (wide - 21 - kind.width(text)) / 2
    badge = Box(left, y + 15.5, 14, 14)
    if icon_ := favicon(page):
        on.picture(icon_, badge, Box(0, 0, *icon_.size), (3, 3))
    else:
        on.rect(badge, color(page.brand), 4)
        letter = (page.title or page.address or "?").strip()[:1].upper()
        centered(on, badge, letter, Type(9, 750), WHITE)
    on.text(
        left + 21,
        field_.y,
        text,
        kind,
        color("#e6e8eb" if page.dark else "#23262b"),
        28,
    )


def favicon(page: Page) -> Image.Image | None:
    if not page.icon:
        return None
    try:
        data = base64.b64decode(page.icon.split(",", 1)[1])
        found = Image.open(io.BytesIO(data)).convert("RGBA")
    except (UnidentifiedImageError, IndexError, ValueError):
        return None
    under = Image.new("RGBA", found.size, "white")
    return Image.alpha_composite(under, found).convert("RGB")


def dark_ground(name: str, page: Page) -> bool:
    return name == "night" or (page.dark and name != "tint")


def paint_backdrop(name: str, page: Page, w: float, h: float, d: float) -> Image.Image:
    size = (round(w * d), round(h * d))
    brand = color(page.brand)

    def glow(
        at: tuple[float, float], reach: tuple[float, float], end: float = 1
    ) -> Image.Image:
        """How solid each pixel is: 255 in the middle, 0 at the end."""
        rx, ry = reach[0] * size[0] * end, reach[1] * size[1] * end
        far = Image.radial_gradient("L").transform(
            size,
            Image.Transform.AFFINE,
            (128 / rx, 0, 128 - at[0] * size[0] * 128 / rx, 0, 128 / ry, 128 - at[1] * size[1] * 128 / ry),
            Image.Resampling.BILINEAR,
            fillcolor=255,
        )  # fmt: skip
        # Pillow's gradient is 255 in its corners, so 181 at its edges
        return far.point([max(0, 255 - round(v * 255 / 181)) for v in range(256)])

    if name == "tint":
        share, base = (0.26, "#e9e4dd") if page.dark else (0.17, "#eeece7")
        return Image.new("RGB", size, mix(brand, share, color(base))[:3])
    if name == "night":
        image = Image.new("RGB", size, "#1b1d21")
        image.paste(
            Image.new("RGB", size, "#3b3f47"), mask=glow((0.5, 0), (1.3, 1.3), 0.7)
        )
        return image
    if name == "dots":
        back, dot = ("#2b2d31", "#4a4d53") if page.dark else ("#efece6", "#c3bfb5")
        image = Image.new("RGB", size, back)
        on = Canvas(image, d)
        tile, _ = on.shape(
            Box(0, 0, 4, 4),
            lambda pen, to: pen.ellipse(
                (*to((0.75, 0.75)), *to((3.25, 3.25))), fill=255
            ),
        )
        paint = Image.new("RGB", tile.size, dot)
        for row in range(math.ceil(h / 15)):
            for col in range(math.ceil(w / 15)):
                image.paste(paint, on.px(col * 15 + 5.5, row * 15 + 5.5), tile)
        return image
    if name == "grid":
        back, line, alpha = (
            ("#1c3170", "#9db8ff", 0.17) if page.dark else ("#7096e6", "#ffffff", 0.35)
        )
        image = Image.new("RGB", size, back)
        on = Canvas(image, d)
        for gap, share in ((20, alpha * 0.45), (100, alpha)):
            paint = color(line, share)
            for i in range(math.ceil(w / gap)):
                on.rect(Box(i * gap, 0, 1, h), paint)
            for i in range(math.ceil(h / gap)):
                on.rect(Box(0, i * gap, w, 1), paint)
        return image
    small = (max(8, round(w / 8)), max(8, round(h / 8)))
    wide = page.image.resize(
        (round(small[0] * 1.3), round(small[1] * 1.3)), Image.Resampling.BOX
    )
    wide = wide.filter(ImageFilter.GaussianBlur(5))
    left, top = round(small[0] * 0.15), round(small[1] * 0.15)
    shown = wide.crop((left, top, left + small[0], top + small[1]))
    image = ImageEnhance.Color(shown).enhance(2).resize(size, Image.Resampling.BICUBIC)
    for share, at, reach in ((0.28, (1, 0), (0.7, 0.9)), (0.45, (0, 1), (0.75, 0.95))):
        wash = Image.new("RGB", size, mix(brand, share, WHITE)[:3])
        image.paste(wash, mask=glow(at, reach))
    return image


def own(shapes: list[dict], view: View, look: Look) -> Part:
    """The agent's own SVG shapes, in CSS pixels of the page."""
    s, at = view.s, view.inside

    def to(p: Point) -> Point:
        return at.x + (p[0] - view.crop.x) * s, at.y + (p[1] - view.crop.y) * s

    def paint(on: Canvas) -> None:
        for one in shapes:
            tone = {k: named(one[k], look) for k in ("fill", "stroke") if one.get(k)}
            paths = [[to(p) for p in path] for path in one["paths"]]
            if "text" in one:
                x, y = to(one["at"])
                kind = Type(one["size"] * s, one["weight"], look.font)
                on.text(
                    x,
                    y - kind.size,
                    one["text"],
                    kind,
                    tone.get("fill", look.accent),
                    kind.size * 1.25,
                )
                continue
            if "fill" in tone:
                on.strokes(
                    [],
                    tone["fill"],
                    0,
                    1,
                    [(p, tone["fill"]) for p in paths if len(p) > 2],
                    shadow=one["shadow"],
                )
            if "stroke" in tone:
                on.strokes(
                    paths, tone["stroke"], one["width"] * s, 1, shadow=one["shadow"]
                )

    return Part(None, paint)


def named(text: str, look: Look) -> Color:
    if "accent" in text or text == "currentColor":
        return look.accent
    try:
        return color(text)
    except ValueError:
        raise Fail(
            f"{text} is not a color. Write one like #2563eb, or var(--accent)."
        ) from None
