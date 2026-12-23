"""Clips: a flow filmed from the screenshots of its steps, and a recording made shorter."""

import math
import os
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import changes
import clips
import look
from draw import Box, Canvas, Color, Type, circle, color, corner_mask, faded, flattened
from output import Fail, kb, staging, warn
from page import Page, open_page
from place import clamp
from stage import (
    INK,
    MARK_SIZES,
    PALE,
    WHITE,
    Mark,
    Stage,
    area,
    look_of,
    must_look,
    paint_backdrop,
)

FPS = 30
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
CLIP_TARGET_KB = 3000
CLIP_TARGET_SECONDS = 15
PAUSE_KEPT = 0.4
MUTED = (155, 161, 166)
GIF = {
    False: (960, "fps=12", "palettegen=stats_mode=diff", "paletteuse=dither=none:diff_mode=rectangle"),
    True: (1280, "fps=15", "palettegen=stats_mode=full", "paletteuse=dither=sierra2_4a:diff_mode=rectangle"),
}  # fmt: skip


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
    """What a step does, where, and the text that stands below it."""
    verb, _, rest = line.strip().partition(" ")
    if verb == "press" and rest:
        return verb, None, rest.partition(":")[2]
    if verb in ("click", "type", "hover", "scroll") and rest:
        return verb, *page.region(rest, labelled=True, typing=verb == "type")
    raise Fail(f"'{line}' is not a step. Write one of: {STEPS}.")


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
    if args.out.suffix != ".mp4":
        raise Fail(f"{args.out.name}: write a .mp4.")
    if len(args.do) != len(args.stills) - 1:
        raise Fail(
            f"{len(args.stills)} screenshots and {len(args.do)} steps. Give one screenshot before the first step and one after each step: "
            f"film 0.png 1.png 2.png --do 'click text=New:Click New' --do 'type text=Name:Type a name'. Steps: {STEPS}."
        )
    pages = [open_page(path, args.scale, args.address) for path in args.stills]
    for page in pages:
        page.cut([])
        page.strict = False
        if page.image.size != pages[0].image.size:
            raise Fail(
                "The screenshots have different sizes. Take them all in one window, without a change of its size."
            )
    marked = bool(args.result)
    reel = act(pages, args.do, zoomed=not marked)
    last = len(pages) - 1
    if marked:
        region, text = pages[-1].region(args.result, labelled=True)
        if not text:
            raise Fail(
                f"--result '{args.result}' has no text. Write it as REGION:TEXT."
            )
        if len(reel.steps) == 1 and reel.clicks:
            verb, box, told = aimed(pages[0], args.do[0])
            reel.callouts.append(
                Callout(Mark("arrow", box, told), 0, 0.15, reel.clicks[0][0] + 0.1)
            )
        reel.steps = [] if len(reel.steps) < 2 else reel.steps
        begin = reel.shows[-1].at + 0.35
        reel.callouts.append(Callout(Mark("arrow", region, text), last, begin, 1e6))
        reel.now = max(
            reel.now if reel.steps else 0, begin + max(2.1, reading(text) + 0.7)
        )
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
    made.write(args.out, moments)
    print(
        f"{args.out}  {made.size[0]}x{made.size[1]}  {args.style}, {'marks' if marked else 'follow'}  {reel.now:.1f} s  {kb(args.out):.0f} KB  made in {time.perf_counter() - since:.1f} s"
    )
    too_long(args.out, reel.now)
    for text in made.cut:
        warn(f"the text of a step is cut: '{text}'. Shorten it.")
    for text in dict.fromkeys(n for page in pages for n in page.notes):
        print(f"note: {text}")
    print(f"look: {look.look([args.out], to=args.look)}")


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
    """Draws each frame from parts that are drawn once."""

    def __init__(self, pages: list[Page], reel: Reel, args) -> None:
        page = pages[0]
        self.reel, d = reel, DENSITY
        self.states = [p.image for p in pages]
        self.scale = page.scale
        look_ = look_of(args.style, page)
        stage = Stage(d)
        wide = W - 2 * SIDE
        view, shell = stage.view(page, SIDE, TOP, wide, bar=bool(page.address))
        self.view = view
        steps = [text for text, _, _ in reel.steps]
        size = 15 if len(steps) > 3 else 18
        self.wide = (wide - (len(steps) - 1) * STEP_GAP) / max(1, len(steps))
        room = self.wide - 1.24 * size - STEP_SPACE
        lines = [Type(size, 650, spacing=-0.01).lines(text, room) for text in steps]
        self.cut = [text for text, some in zip(steps, lines) if len(some) > 2]
        self.foot = 34 if not steps else 78 + (size if max(map(len, lines)) > 1 else 0)
        H = math.ceil((view.bottom + self.foot) / 4) * 4
        self.size = (round(W * d), round(H * d))
        backdrop = args.backdrop or look_.backdrop
        dark = page.dark and backdrop not in ("tint", "blur")
        self.ink, paper = (PALE, INK) if dark else (INK, WHITE)
        self.y = view.bottom + 20
        base = paint_backdrop(backdrop, page, W, H, d)
        shell.paint(Canvas(base, d))
        self.plates = []
        for state in range(3):
            plate = base.copy()
            for i, some in enumerate(lines):
                x = SIDE + i * (self.wide + STEP_GAP)
                self.step(
                    Canvas(plate, d), i, some[:2], x, state, size, self.ink, paper
                )
            self.plates.append(plate)
        self.overlays = []
        for one in reel.callouts:
            there = replace(view, page=pages[one.state])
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
        x, y, w, h = Canvas(base, d).frame(view.inside)
        self.window = (x, y, w, h)
        self.round = corner_mask(w, h, 11 * d)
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

    def sprite(self) -> Image.Image:
        """The pointer, large, to be made smaller for each frame."""
        sheet = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
        on = Canvas(sheet, 10)
        shape = flattened(POINTER)
        dark = color("#111111")
        on.strokes(shape, WHITE, 1.6, 0.35)
        on.strokes([], dark, 0, 1, [(shape[0], dark)], shadow=False)
        return sheet

    def frame(self, t: float) -> bytes:
        reel, d, (left, top, w, h) = self.reel, DENSITY, self.window
        cx, cy, z = along(reel.camera, t)
        s = self.view.s * z
        inside = self.view.inside
        ox = clamp(inside.w / 2 - cx * s, inside.w - reel.size[0] * s, 0)
        oy = clamp(inside.h / 2 - cy * s, inside.h - reel.size[1] * s, 0)
        k = self.scale / s
        seen = (-ox * k, -oy * k, (inside.w - ox) * k, (inside.h - oy) * k)

        def shown(state: int) -> Image.Image:
            image = self.states[state]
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
        big = math.sqrt(z)
        for when, x, y in reel.clicks:
            self.ring(on, *at(x, y), big, t - when)
        press = max([0.0, *(1 - abs(t - c[0]) / 0.12 for c in reel.clicks)])
        self.point(on, *at(*along(reel.pointer, t)), 0.95 * big * (1 - 0.14 * press))
        image = self.plates[0].copy()
        image.paste(window, (left, top), self.round)
        for one, sheet, spot in self.overlays:
            alpha = clamp(min((t - one.begin) / 0.25, (one.end - t) / 0.25), 0, 1)
            if alpha:
                image.paste(sheet, spot, faded(sheet.getchannel("A"), alpha))
        on = Canvas(image, d)
        for i, (_, begin, end) in enumerate(reel.steps):
            state = 2 if t >= end else 1 if t >= begin else 0
            if not state:
                continue
            x = SIDE + i * (self.wide + STEP_GAP)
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

    def write(self, out: Path, moments: list[float]) -> None:
        handle, name = tempfile.mkstemp(suffix=".mp4")
        os.close(handle)
        command = [
            *(clips.ffmpeg(), "-v", "error", "-y", "-f", "rawvideo"),
            *("-pix_fmt", "rgb24", "-s", "x".join(map(str, self.size))),
            *("-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20"),
            *("-preset", "veryfast", "-pix_fmt", "yuv420p"),
            *("-metadata", "comment=capture " + ",".join(map(str, moments))),
            *("-movflags", "+faststart", name),
        ]
        times = [i / FPS for i in range(round(self.reel.now * FPS))]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            with ThreadPoolExecutor(os.cpu_count()) as pool:
                for first in range(0, len(times), 24):
                    for frame in pool.map(self.frame, times[first : first + 24]):
                        encoder.stdin.write(frame)
        if encoder.returncode:
            raise Fail("ffmpeg could not write the film.")
        tmp = staging(out)
        shutil.copyfile(name, tmp)
        os.unlink(name)
        os.replace(tmp, out)


def too_long(out: Path, seconds: float) -> None:
    over = [
        f"{value:.0f} {unit} (target: {target} {unit})"
        for value, target, unit in (
            (seconds, CLIP_TARGET_SECONDS, "s"),
            (kb(out), CLIP_TARGET_KB, "KB"),
        )
        if value > target
    ]
    if over:
        warn(
            f"{out.name} is {' and '.join(over)}. People watch a short clip to the end: film fewer steps, or make one clip for each part. Keep it when the flow itself is long."
        )


def even(value: float) -> int:
    return round(value / 2) * 2


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.load_default(size)


def clip(args) -> None:
    since = time.perf_counter()
    gif = args.out.suffix == ".gif"
    if args.out.suffix not in (".mp4", ".gif"):
        raise Fail(
            f"{args.out.name}: write a .mp4, or a .gif where a video does not play."
        )
    if args.crisp and not gif:
        raise Fail("--crisp is for a .gif. An .mp4 is sharp as it is.")
    gif_width, gif_rate, palette, dither = GIF[args.crisp]
    source_seconds, told = clips.facts(args.recording)
    source_width, source_height = clips.size(told)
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
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        u = max(1.0, width / 900)
        bar = even(40 * u) if captions else 0
        inputs = ["-i", str(args.recording)]
        graph = f"[0:v]fps=30,scale={width}:{height}:flags=lanczos,pad={width}:{height + bar}:0:0:color=0x111318[v0]"
        for i, (start, end, text) in enumerate(captions):
            strip = Image.new("RGB", (width, bar), (17, 19, 24))
            draw = ImageDraw.Draw(strip)
            size = round(15 * u)
            if draw.textlength(text, font=font(size)) > width - round(120 * u):
                raise Fail(f"The caption '{text}' is wider than the clip. Shorten it.")
            draw.text(
                (round(16 * u), bar / 2),
                text,
                font=font(size),
                fill="white",
                anchor="lm",
            )
            if len(captions) > 1:
                spot = (width - round(16 * u), bar / 2)
                draw.text(
                    spot,
                    f"{i + 1} / {len(captions)}",
                    font=font(round(13 * u)),
                    fill=MUTED,
                    anchor="rm",
                )
            strip.save(work / f"caption{i}.png")
            inputs += ["-i", str(work / f"caption{i}.png")]
            graph += f";[v{i}][{i + 1}:v]overlay=0:{height}:enable='between(t,{start},{end})'[v{i + 1}]"
        graph += f";[v{len(captions)}]"
        if not args.keep_pauses:
            graph += f"mpdecimate,setpts='if(isnan(PREV_OUTPTS),0,PREV_OUTPTS+min(PTS-PREV_INPTS,{PAUSE_KEPT}/TB))',fps=30,"
        graph += f"tpad=stop_mode=clone:stop_duration={LAST_HOLD}"
        made = work / ("clip" + args.out.suffix)
        base = [clips.ffmpeg(), "-v", "error", "-y", *inputs, "-filter_complex"]
        if gif:
            clips.run(
                [
                    *base,
                    f"{graph},{gif_rate},split[a][b];[a]{palette}[p];[b][p]{dither}",
                    str(made),
                ]
            )
        else:
            encode = "-an -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p -movflags +faststart"
            clips.run([*base, graph, *encode.split(), str(made)])
        seconds = clips.facts(made)[0]
        tmp = staging(args.out)
        shutil.move(made, tmp)
        os.replace(tmp, args.out)
    print(
        f"{args.out}  {width}x{height + bar}  {seconds:.1f} s (recording: {source_seconds:.1f} s)  {kb(args.out):.0f} KB  made in {time.perf_counter() - since:.1f} s"
    )
    too_long(args.out, seconds)
    print(f"look: {look.look([args.out], to=args.look)}")
