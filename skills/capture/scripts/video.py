"""Clips: a flow filmed from the screenshots of its steps, and the renderer that recordings use too."""

import math
import os
import time
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from itertools import islice
from pathlib import Path

from PIL import Image

import changes
import clips
import look
from frames import HARDWARE, frame_of, must_agree, must_fit, needs_strip, paint_camera
from draw import Box, Canvas, Color, Type, circle, color, corner_mask, faded, flattened
from output import Fail, kb, warn, writing
from page import Page, covered, open_page
from place import clamp
from stage import (
    INK,
    MARK_SIZES,
    PALE,
    WHITE,
    Mark,
    Stage,
    View,
    area,
    dark_ground,
    look_of,
    must_look,
    paint_backdrop,
    shared_ground,
)

DENSITY = 1.5
W, SIDE, TOP = 960, 36, 34
ZOOM = 1.65
MOVE = 0.7
ANSWER = 0.18
TYPING = 0.9
READ = 0.32
MINOR, NOTHING = 0.05, 0.004
LAST_HOLD = 1.6
STEP_GAP, STEP_SPACE = 14, 9
STEPS = "click REGION:TEXT, type REGION:TEXT, hover REGION:TEXT, press KEY:TEXT, scroll REGION:TEXT"
CLIP_TARGET_SECONDS = 15
TALLEST = 700
BARE_GROUND = "#111318"
SCREENS_AT_ONCE = 24


@dataclass
class Show:
    """From `at` on, the screen is `state`. A field that is typed in fills from left to right first."""

    at: float
    state: int
    field: Box | None = None


@dataclass
class Callout:
    mark: Mark
    state: int
    begin: float
    end: float


@dataclass
class Reel:
    size: tuple[float, float]
    shows: list[Show] = field(default_factory=lambda: [Show(0, 0)])
    pointer: list = field(default_factory=list)
    camera: list = field(default_factory=list)
    clicks: list = field(default_factory=list)
    steps: list[tuple[str, float, float]] = field(default_factory=list)
    callouts: list[Callout] = field(default_factory=list)
    now: float = 0

    def look(self, x: float, y: float, zoom: float, take: float = MOVE) -> None:
        last = self.camera[-1][1] if self.camera else (x, y, zoom)
        self.camera += [(self.now, last), (self.now + take, (x, y, zoom))]

    def at(self, box: Box, most: float, room: float) -> None:
        near = min(ZOOM, most * self.size[0] / box.w, room * self.size[1] / box.h)
        self.look(*box.center, max(1, near))

    def whole(self) -> tuple[float, float, float]:
        return self.size[0] / 2, self.size[1] / 2, 1


def changed(before: Page, after: Page) -> Box | None:
    """Where the step changed the page. A clock that ticks is small beside it, and alone it is nothing."""
    areas = changes.areas(before, after)
    most = max((a.w * a.h for a in areas), default=0)
    across, down = before.size
    large = [a for a in areas if a.w * a.h >= most * MINOR]
    return changes.union(large) if most > across * down * NOTHING else None


def reading(text: str) -> float:
    return max(1.1, READ * len(text.split()) + 0.5)


def aimed(page: Page, line: str) -> tuple[str, Box | None, str]:
    verb, _, rest = line.strip().partition(" ")
    if verb == "press" and rest:
        return verb, None, rest.partition(":")[2]
    if verb in ("click", "type", "hover", "scroll") and rest:
        return verb, *page.region(rest, labelled=True, typing=verb == "type")
    raise Fail(f"'{line}' is not a step. Write one of: {STEPS}.")


def check_steps(command: str, stills: list[str], lines: list[str]) -> None:
    if len(lines) != len(stills) - 1:
        raise Fail(
            f"{len(stills)} screenshots and {len(lines)} steps. Give one screenshot before the first step and one after each step: "
            f"{command} 0.png 1.png 2.png --do 'click text=New:Click New' --do 'type text=Name:Type a name'. Steps: {STEPS}."
        )


def result_of(page: Page, spec: str) -> tuple[Box, str]:
    region, text = page.region(spec, labelled=True)
    if not text:
        raise Fail(f"--result '{spec}' has no text. Write it as REGION:TEXT.")
    return region, text


def act(pages: list[Page], lines: list[str], zoomed: bool) -> Reel:
    width, height = pages[0].size
    reel = Reel((width, height))
    spot = (width * 0.6, height * 0.75)
    reel.pointer.append((0, spot))
    reel.camera.append((0, reel.whole()))
    reel.now, began = 0.5, 0.0
    for i, line in enumerate(lines):
        page = pages[i]
        verb, box, text = aimed(page, line)
        if box and verb != "scroll":
            aim = (
                box.x + box.w * (0.5 if box.w < 60 else 0.8),
                box.y + box.h * (0.5 if box.h < 24 else 0.8),
            )
            reel.pointer += [(reel.now, spot), (reel.now + MOVE, aim)]
            if zoomed:
                reel.at(page.row or box, 0.96 if page.row else 0.82, 0.8)
            spot = aim
            reel.now += MOVE + 0.12
        if verb in ("click", "type"):
            reel.clicks.append((reel.now, *spot))
        reel.now += ANSWER
        if verb == "type":
            reel.shows.append(Show(reel.now, i + 1, box))
            reel.now += TYPING + 0.15
        else:
            reel.shows.append(Show(reel.now, i + 1))
            reel.now += 0.1
        if zoomed and (where := changed(page, pages[i + 1])):
            reel.at(where, 0.86, 0.86)
        if text:
            end = max(reel.now + 0.35, began + reading(text))
            if i == len(lines) - 1:
                end = max(end, reel.now + LAST_HOLD)
            reel.steps.append((text, began, end))
            reel.now = began = end
        else:
            reel.now += 0.35
    return reel


def film(args) -> None:
    since = time.perf_counter()
    must_look(args)
    must_agree(args)
    how = encoding(args)
    check_steps("film", args.stills, args.do)
    pages = [
        open_page(path, args.scale, args.address, args.sheet) for path in args.stills
    ]
    for page in pages:
        page.cut([])
        page.strict = False
        if page.image.size != pages[0].image.size:
            raise Fail(
                "The screenshots have different sizes. Take them all in one window, without a change of its size."
            )
    lines = list(args.do)
    texts = [aimed(page, line)[2] for page, line in zip(pages, lines)]
    if args.result and sum(map(bool, texts)) > 1:
        lines.append(f"hover {args.result}")
        pages.append(pages[-1])
        args.result = None
    marked = bool(args.result)
    reel = act(pages, lines, zoomed=not marked)
    last = len(pages) - 1
    if marked:
        region, text = result_of(pages[-1], args.result)
        if len(reel.steps) == 1 and reel.clicks:
            verb, box, told = aimed(pages[0], args.do[0])
            reel.callouts.append(
                Callout(Mark("arrow", box, told), 0, 0.15, reel.clicks[0][0] + 0.1)
            )
        reel.steps = []
        begin = reel.shows[-1].at + 0.35
        reel.callouts.append(Callout(Mark("arrow", region, text), last, begin, 1e6))
        reel.now = begin + max(2.1, reading(text) + 0.7)
    else:
        if not reel.steps:
            warn(
                "no step has a text. Add one after a colon: --do 'click text=Save:Save it'."
            )
        reel.look(*reel.whole(), take=0.8)
        reel.now += 1.3
    ends = [end - 0.1 for _, _, end in reel.steps] or [
        reel.clicks[0][0] - 0.1 if reel.clicks else 0,
        reel.now - 0.2,
    ]
    moments: list[float] = []
    for at in sorted([*(c[0] - 0.1 for c in reel.clicks[:4]), *ends]):
        if not moments or at - moments[-1] > 0.6:
            moments.append(round(at, 1))
    made = Film(pages, reel, args)
    screens = ((i / how.fps, None) for i in range(round(reel.now * how.fps)))
    finish(made, args, screens, moments, "marks" if marked else "follow", since)


def encoding(args) -> clips.Encoding:
    names = ("fps", "width", "crf", "colors", "dither")
    return clips.Encoding.of(args.out, {name: getattr(args, name) for name in names})


def finish(
    made: "Film", args, screens: Iterable, moments: list[float], what: str, since: float
) -> None:
    with writing(args.out) as tmp:
        made.write(tmp, encoding(args), screens, moments)
    wide, tall = clips.size(clips.facts(args.out)[1])
    print(
        f"{args.out}  {wide}x{tall}  {args.style or 'bare'}, {what}  {made.reel.now:.1f} s  {kb(args.out):.0f} KB  made in {time.perf_counter() - since:.1f} s"
    )
    too_long(args.out, made.reel.now)
    for text in made.cut:
        warn(f"the text of a step is cut: '{text}'. Shorten it.")
    for text in dict.fromkeys(n for page in made.pages for n in page.notes):
        print(f"note: {text}")
    if args.look:
        print(f"look: {look.look([args.out], args.look)}")


def ease(t: float) -> float:
    return (
        0
        if t <= 0
        else 1
        if t >= 1
        else 4 * t**3
        if t < 0.5
        else 1 - (2 - 2 * t) ** 3 / 2
    )


def along(keys: list, t: float) -> tuple:
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease((t - t0) / max(0.001, t1 - t0))
            return tuple(p + (q - p) * k for p, q in zip(a, b))
    return keys[-1][1]


POINTER = "M4 2.5V19.5L8.6 15.3L11.5 21.8L14.5 20.5L11.6 14.1L17.9 13.7Z"


class Film:
    def __init__(
        self,
        pages: list[Page],
        reel: Reel,
        args,
        hidden: list[Box] = (),
        moments: list[Page] = (),
    ) -> None:
        page = pages[0]
        self.reel, self.pages, d = reel, pages, DENSITY
        self.states = [p.image for p in pages]
        self.scale = page.scale
        look_ = look_of(args.style or "ink", page, args.accent, args.backdrop)
        stage = Stage(d)
        across, down = page.size
        name = frame_of(args, page)
        side, wide = SIDE, W - 2 * SIDE
        if args.bare:
            side, wide = 0, W
            view, shell = stage.view(page, 0, 0, W, radius=0, edge=None)
        else:
            held = min(wide, TALLEST * across / down)
            x = (W - held) / 2
            must_fit(name, page)
            if name in HARDWARE:
                view, shell = stage.hardware(
                    name,
                    page,
                    x,
                    TOP,
                    held,
                    needs_strip(name, *pages, *moments),
                    not args.no_browser,
                )
            else:
                view, shell = stage.view(page, x, TOP, held, bar=name == "browser")
        self.view, self.side = view, side
        steps = [text for text, _, _ in reel.steps]
        size = 15 if len(steps) > 3 else 18
        self.wide = (wide - (len(steps) - 1) * STEP_GAP) / max(1, len(steps))
        room = self.wide - 1.24 * size - STEP_SPACE
        lines = [Type(size, 650, spacing=-0.01).lines(text, room) for text in steps]
        self.cut = [text for text, some in zip(steps, lines) if len(some) > 2]
        self.foot = 0 if args.bare else 34
        if steps:
            self.foot = 78 + (size if max(map(len, lines)) > 1 else 0)
        H = math.ceil((view.bottom + self.foot) / 4) * 4
        self.size = (round(W * d), round(H * d))
        backdrop = look_.backdrop
        dark = args.bare or (backdrop != "blur" and dark_ground(backdrop, page))
        self.ink, paper = (PALE, INK) if dark else (INK, WHITE)
        self.y = view.bottom + 20
        if args.bare:
            base = Image.new("RGB", self.size, BARE_GROUND)
        else:
            base = paint_backdrop(backdrop, shared_ground(args, page), W, H, d)
        shell.paint(Canvas(base, d))
        self.plates = []
        for state in range(3):
            plate = base.copy()
            for i, some in enumerate(lines):
                x = side + i * (self.wide + STEP_GAP)
                self.step(
                    Canvas(plate, d), i, some[:2], x, state, size, self.ink, paper
                )
            self.plates.append(plate)
        self.overlays = []
        for one in reel.callouts:
            there = self.zoomed(
                pages[one.state], (one.begin + min(one.end, reel.now)) / 2
            )
            drawn = stage.annotate(
                W,
                H,
                look_,
                page,
                [replace(one.mark, view=there)],
                [there],
                1.1 * MARK_SIZES[args.marks],
                area(W, H),
            )
            sheet = Image.new("RGBA", self.size, (0, 0, 0, 0))
            for part in drawn.parts:
                if part.box:
                    part.paint(Canvas(sheet, d))
            box = sheet.getbbox() or (0, 0, 1, 1)
            self.overlays.append((one, sheet.crop(box), box[:2]))
        self.pointer = self.sprite()
        self.hidden = hidden
        x, y, w, h = Canvas(base, d).frame(view.inside)
        self.window = (x, y, w, h)
        self.round = corner_mask(w, h, view.radius * d)
        if view.top:
            self.round.paste(255, (0, 0, w, h // 2))

    def step(
        self,
        on: Canvas,
        i: int,
        lines: list[str],
        x: float,
        state: int,
        size: float,
        ink: Color,
        paper: Color,
    ) -> None:
        """A step below the page: 0 comes later, 1 is now, 2 is done."""
        share = (0.45, 1, 0.75)[state]
        tone = (*ink[:3], share)
        on.rect(Box(x, self.y, self.wide, 4), (*ink[:3], 0.18 * share), 2)
        disc = Box(x, self.y + 15, 1.22 * size, 1.22 * size)
        number = Type(0.84 * size, 700)
        if state == 1:
            on.rect(disc, ink, disc.w / 2)
        else:
            ring = circle(*disc.center, disc.w / 2 - 0.75)
            on.strokes([ring], tone, 1.5, 1, shadow=False)
        text = str(i + 1)
        left = disc.x + (disc.w - number.width(text)) / 2
        on.text(left, disc.y, text, number, paper if state == 1 else tone, disc.h)
        kind = Type(size, 650 if state == 1 else 560, spacing=-0.01)
        for j, line in enumerate(lines):
            on.text(
                disc.right + STEP_SPACE,
                disc.y + j * 1.2 * size,
                line,
                kind,
                tone,
                1.2 * size,
            )

    def spot(self, t: float) -> tuple[float, float, float]:
        """Where the camera is: the left and top of the page in the window, and its scale."""
        cx, cy, z = along(self.reel.camera, t)
        s, inside, (across, down) = self.view.s * z, self.view.inside, self.reel.size
        ox = clamp(inside.w / 2 - cx * s, inside.w - across * s, 0)
        oy = clamp(inside.h / 2 - cy * s, inside.h - down * s, 0)
        return ox, oy, s

    def zoomed(self, page: Page, t: float) -> View:
        ox, oy, s = self.spot(t)
        inside = self.view.inside
        crop = Box(-ox / s, -oy / s, inside.w / s, inside.h / s)
        return replace(self.view, page=page, s=s, crop=crop)

    def sprite(self) -> Image.Image:
        sheet = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
        on = Canvas(sheet, 10)
        shape = flattened(POINTER)
        dark = color("#111111")
        on.strokes(shape, WHITE, 1.6, 0.35)
        on.strokes([], dark, 0, 1, [(shape[0], dark)], shadow=False)
        return sheet

    def frame(self, t: float, screen: Image.Image | None = None) -> bytes:
        reel, d, (left, top, w, h) = self.reel, DENSITY, self.window
        ox, oy, s = self.spot(t)
        inside, k = self.view.inside, self.scale / s
        if screen and self.hidden:
            covered(screen, self.hidden, self.scale)
        seen = (-ox * k, -oy * k, (inside.w - ox) * k, (inside.h - oy) * k)

        def shown(state: int) -> Image.Image:
            image = screen or self.states[state]
            box = (
                max(0, seen[0]),
                max(0, seen[1]),
                min(image.width, seen[2]),
                min(image.height, seen[3]),
            )
            return image.resize((w, h), Image.Resampling.BICUBIC, box=box)

        now = [one for one in reel.shows if one.at <= t][-1]
        typed = (t - now.at) / TYPING if now.field else 1
        window = shown(now.state if typed >= 1 else now.state - 1)

        def at(x: float, y: float) -> tuple[float, float]:
            return ox + x * s, oy + y * s

        on = Canvas(window, d)
        if typed < 1:
            box = now.field.grown(1)
            x, y = on.px(*at(box.x, box.y))
            right, bottom = on.px(*at(box.x + box.w * max(0.02, typed), box.bottom))
            part = (max(0, x), max(0, y), min(w, right), min(h, bottom))
            if part[2] > part[0] and part[3] > part[1]:
                window.paste(shown(now.state).crop(part), part[:2])
        big = math.sqrt(s / self.view.s)
        for when, x, y in reel.clicks:
            self.ring(on, *at(x, y), big, t - when)
        if reel.pointer:
            press = max([0.0, *(1 - abs(t - c[0]) / 0.12 for c in reel.clicks)])
            size = 0.95 * big * (1 - 0.14 * press)
            self.point(on, *at(*along(reel.pointer, t)), size)
        image = self.plates[0].copy()
        image.paste(window, (left, top), self.round)
        if self.view.camera:
            paint_camera(Canvas(image, d), self.view.camera)
        for one, sheet, spot in self.overlays:
            alpha = clamp(min((t - one.begin) / 0.25, (one.end - t) / 0.25), 0, 1)
            if alpha:
                image.paste(sheet, spot, faded(sheet.getchannel("A"), alpha))
        on = Canvas(image, d)
        for i, (_, begin, end) in enumerate(reel.steps):
            state = 2 if t >= end else 1 if t >= begin else 0
            if not state:
                continue
            x = self.side + i * (self.wide + STEP_GAP)
            part = (
                *on.px(x - 6, self.y - 4),
                *on.px(x + self.wide + 7, self.y + self.foot - 22),
            )
            image.paste(self.plates[state].crop(part), part[:2])
            done = clamp((t - begin) / (end - begin), 0, 1)
            if done:
                on.rect(
                    Box(x, self.y, self.wide * done, 4),
                    (*self.ink[:3], 1 if state == 1 else 0.75),
                    2,
                )
        return image.tobytes()

    @staticmethod
    def ring(on: Canvas, x: float, y: float, k: float, t: float) -> None:
        if not 0 <= t <= 0.6:
            return
        by = 0.25 + 0.75 * ease(t / 0.6)
        wide, alpha = 3.4 * k * by, 1 - t / 0.6
        r = 28 * k * by
        on.strokes(
            [circle(x, y, r + 0.75 * by)],
            (255, 255, 255, alpha),
            1.5 * by,
            1,
            shadow=False,
        )
        on.strokes(
            [circle(x, y, r - wide / 2)], (*INK[:3], alpha), wide, 1, shadow=False
        )

    def point(self, on: Canvas, x: float, y: float, k: float) -> None:
        side = max(8, round(30 * k * on.density))
        small = self.pointer.resize((side, side), Image.Resampling.BICUBIC)
        spot = on.px(x - 4 * 30 / 24 * k, y - 2.5 * 30 / 24 * k)
        on.image.paste(small, spot, small.getchannel("A"))

    def write(
        self, out: Path, how: clips.Encoding, screens: Iterable, moments: list[float]
    ) -> None:
        screens = iter(screens)
        with (
            clips.encoder(out, how, *self.size, moments) as film,
            ThreadPoolExecutor(os.cpu_count()) as pool,
        ):
            while some := list(islice(screens, SCREENS_AT_ONCE)):
                for frame in pool.map(lambda one: self.frame(*one), some):
                    film.write(frame)


def too_long(out: Path, seconds: float) -> None:
    over = [
        f"{value:.0f} {unit} (target: {target} {unit})"
        for value, target, unit in (
            (seconds, CLIP_TARGET_SECONDS, "s"),
            (kb(out), clips.MOST_KB[out.suffix], "KB"),
        )
        if value > target
    ]
    if over:
        warn(
            f"{out.name} is {' and '.join(over)}. People watch a short clip to the end: show fewer steps, or make one clip for each part. Keep it when the flow itself is long."
        )
