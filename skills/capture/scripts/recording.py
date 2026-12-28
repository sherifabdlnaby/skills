"""A recording from any tool, in the frame and the style of the pictures: `clip`."""

import re
import time
from bisect import bisect_left, bisect_right
from collections.abc import Iterator
from dataclasses import dataclass

from PIL import Image

import clips
from frames import has_camera, must_agree, must_be_bare
from output import Fail, warn
from page import Page, read
from stage import KINDS, must_look, read_mark
from video import LAST_HOLD, MOVE, Callout, Film, Reel, encoding, finish, reading

PAUSE_KEPT = 0.4
WIDEST = 2000
CHECKED = 12
SPAN = re.compile(r"([\d.]+)-([\d.]+):(.*)", re.S)


@dataclass
class Span:
    """What happens from one second of the recording to another."""

    begin: float
    end: float
    what: str
    least: float = 0

    @property
    def middle(self) -> float:
        return (self.begin + self.end) / 2

    @classmethod
    def read(cls, spec: str, seconds: float) -> "Span":
        timed = SPAN.fullmatch(spec)
        if not timed:
            return cls(0, seconds, spec)
        begin, end = float(timed[1]), min(float(timed[2]), seconds)
        if begin >= end:
            raise Fail(
                f"'{spec}' ends before it begins, or begins after the recording, which is {seconds:.1f} s long."
            )
        return cls(begin, end, timed[3])

    @classmethod
    def part(cls, spec: str | None, seconds: float) -> "Span":
        found = cls.read(f"{spec}:" if spec else "", seconds)
        if found.what:
            raise Fail(f"--part {spec} is no time. Write it as START-END.")
        return found


class Timeline:
    """Which frame of the recording each frame of the clip shows."""

    def __init__(self, moved: list[bool], fps: float, part: Span, keep: bool) -> None:
        self.fps, self.order, still = fps, [], 0
        for i in range(round(part.begin * fps), min(len(moved), round(part.end * fps))):
            still = 0 if moved[i] or not self.order else still + 1
            if keep or still <= PAUSE_KEPT * fps:
                self.order.append(i)

    def at(self, second: float) -> float:
        return bisect_left(self.order, second * self.fps) / self.fps

    def until(self, second: float) -> float:
        return bisect_right(self.order, second * self.fps) / self.fps

    def hold(self, second: float, more: float) -> None:
        at = max(1, bisect_right(self.order, second * self.fps))
        self.order[at:at] = [self.order[at - 1]] * round(more * self.fps)

    def make_room(self, spans: list[Span]) -> None:
        """A pause that is cut leaves a text no time to be read, so the frame in its middle waits."""
        for span in sorted(spans, key=lambda s: s.end):
            short = span.least - (self.until(span.end) - self.at(span.begin))
            if short > 0:
                self.hold(span.middle, short)

    def screens(self, frames: Iterator[bytes], size: tuple[int, int]) -> Iterator:
        have, image = -1, None
        for i, wanted in enumerate(self.order):
            while have < wanted and (data := next(frames, None)):
                have, image = have + 1, Image.frombytes("RGB", size, data)
            yield i / self.fps, image.copy()


def clip(args) -> None:
    since = time.perf_counter()
    must_look(args)
    must_agree(args)
    must_be_bare(args)
    fps = encoding(args).fps
    seconds, told = clips.facts(args.recording)
    wide, tall = clips.size(told)
    shrink = min(1, WIDEST / max(wide, tall))
    size = (round(wide * shrink / 2) * 2, round(tall * shrink / 2) * 2)

    def page_of(still: Image.Image) -> Page:
        page = read(str(args.recording), still, args.scale, args.address)
        page.sheet, page.strict = args.sheet, False
        return page

    part = Span.part(args.part, seconds)
    args.frame = args.frame or ("phone" if tall > 1.6 * wide else None)
    marks = [
        (name, Span.read(spec, seconds))
        for name in KINDS
        for spec in getattr(args, name)
    ]
    steps = [Span.read(spec, seconds) for spec in args.caption]
    zooms = [Span.read(spec, seconds) for spec in args.zoom]
    placed = [*(span for _, span in marks), *zooms]
    times = [part.begin, *(span.middle for span in placed)]
    if has_camera(args.frame):
        long = part.end - part.begin
        times += [part.begin + long * (i + 0.5) / CHECKED for i in range(CHECKED)]
    if clips.noted(args.recording, told) and not args.bare:
        warn(
            f"{args.recording} is a finished clip with its own frame. Use the recording that it was made from, or --bare."
        )
    first, *others = map(page_of, clips.stills(args.recording, times, size))
    pages, drawn = [first, *others[: len(marks)]], []
    for (name, span), page in zip(marks, others):
        drawn.append(read_mark(page, name, span.what))
        span.least = reading(drawn[-1].text)
    for span in steps:
        span.least = reading(span.what)
    for span in zooms:
        span.least = 2 * MOVE + 0.6
    line = Timeline(
        clips.moving(args.recording, fps, told), fps, part, args.keep_pauses
    )
    line.make_room([*steps, *zooms, *(span for _, span in marks)])
    line.hold(part.end, LAST_HOLD)

    reel = Reel(first.size, now=len(line.order) / fps)
    reel.camera.append((0, reel.whole()))
    looked = zip(zooms, others[len(marks) :])
    for span, page in sorted(looked, key=lambda one: one[0].begin):
        region, _ = page.region(span.what)
        reel.now = line.at(span.begin)
        reel.at(region.grown(20), 0.9, 0.8)
        reel.now = max(reel.now + MOVE, line.until(span.end) - MOVE)
        reel.look(*reel.whole())
    reel.now = len(line.order) / fps
    reel.steps = [(s.what, line.at(s.begin), line.until(s.end)) for s in steps]
    reel.callouts = [
        Callout(mark, state, line.at(span.begin), line.until(span.end))
        for state, (mark, (_, span)) in enumerate(zip(drawn, marks), 1)
    ]
    hidden = [first.region(spec)[0] for spec in args.redact]
    moments = others[len(placed) :]
    for page in [*pages, *moments]:
        page.redact(hidden)
    middles = [(c.begin + c.end) / 2 for c in reel.callouts]
    middles += [(begin + end) / 2 for _, begin, end in reel.steps]
    middles = middles or [reel.now * (i + 0.5) / 4 for i in range(4)]
    frames = clips.raw(args.recording, fps, size, "rgb24")
    finish(
        Film(pages, reel, args, hidden, moments),
        args,
        line.screens(frames, size),
        sorted({round(at, 1) for at in middles}),
        f"recording of {seconds:.1f} s",
        since,
    )
