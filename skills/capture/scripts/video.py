import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

import changes
import look
import page as pages
from chrome import BUSY, Browser, Fail
from output import kb, staging, warn
from stage import Stage, looks, must_look

FPS = 30
BATCH = 10
FILM_DENSITY = 1.5
ZOOM = 1.65
SETTLE = 1.6
MOVE = 0.7
READ = 0.32
MINOR, NOTHING = 0.05, 0.004
LAST_HOLD = 1.6
CLIP_TARGET_KB = 3000
CLIP_TARGET_SECONDS = 15
PAUSE_KEPT = 0.4
INK, WHITE, MUTED = (17, 19, 24), (255, 255, 255), (155, 161, 166)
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


@dataclass
class Reel:
    size: tuple[int, int]
    states: list[bytes] = field(default_factory=list)
    shows: list[list[float]] = field(default_factory=list)
    pointer: list = field(default_factory=list)
    camera: list = field(default_factory=list)
    clicks: list = field(default_factory=list)
    steps: list[dict] = field(default_factory=list)
    callouts: list[dict] = field(default_factory=list)
    now: float = 0

    def show(self, shot: bytes, at: float) -> None:
        if not self.states or shot != self.states[-1]:
            self.states.append(shot)
            self.shows.append([at, len(self.states) - 1])

    def look(self, x: float, y: float, zoom: float, take: float = MOVE) -> None:
        last = self.camera[-1][1] if self.camera else [x, y, zoom]
        self.camera += [[self.now, last], [self.now + take, [x, y, zoom]]]

    def whole(self) -> tuple[float, float, float]:
        return self.size[0] / 2, self.size[1] / 2, 1


def changed(before: bytes, after: bytes, scale: float) -> list[float] | None:
    """Where the step changed the page. A clock that ticks is small beside it, and alone it is nothing."""
    sides = [pages.Page("", pages.opened(shot), scale) for shot in (before, after)]
    areas = changes.areas(*sides)
    most = max((w * h for _, _, w, h in areas), default=0)
    across, down = sides[0].size
    large = [a for a in areas if a[2] * a[3] >= most * MINOR]
    return changes.union(large) if most > across * down * NOTHING else None


def settle(reel: Reel, tab, at: float) -> float:
    start, still = time.monotonic(), 0
    while (tab.loads() and time.monotonic() - start < BUSY) or (
        time.monotonic() - start < SETTLE and still < 3
    ):
        had = len(reel.states)
        reel.show(tab.picture(kind="jpeg"), at + time.monotonic() - start)
        still = 0 if len(reel.states) > had else still + 1
        time.sleep(0.03)
    return reel.shows[-1][0] if reel.shows[-1][0] > at else at


def reading(text: str) -> float:
    return max(1.1, READ * len(text.split()) + 0.5)


def act(page: pages.Page, lines: list[str], zoomed: bool) -> Reel:
    tab = page.tab
    width, height = tab.size
    reel = Reel((width, height))
    reel.show(tab.picture(kind="jpeg"), 0)
    spot = [width * 0.6, height * 0.75]
    reel.pointer.append([0, spot])
    reel.camera.append([0, list(reel.whole())])
    reel.now = 0.5
    began = 0.0
    for line in lines:
        step = pages.parse_step(page, line)
        if not pages.ready(page, step):
            continue
        if step.verb == "wait":
            pages.hold(page, step.text)
            reel.now = max(reel.now, settle(reel, tab, reel.now)) + 0.2
            continue
        if step.region:
            x, y, w, h = step.region
            aim = [x + w * (0.5 if w < 60 else 0.8), y + h * (0.5 if h < 24 else 0.8)]
            reel.pointer += [[reel.now, spot], [reel.now + MOVE, aim]]
            if zoomed:
                near = min(ZOOM, 0.82 * width / w, 0.8 * height / h)
                if row := page.found.get("row"):
                    x, y, w, h = row
                    near = min(near, 0.96 * width / w)
                reel.look(x + w / 2, y + h / 2, max(1, near))
            spot = aim
            reel.now += MOVE + 0.12
            tab.move(*aim)
        reel.show(tab.picture(kind="jpeg"), reel.now)
        before = reel.states[-1]
        if step.verb in ("click", "type"):
            reel.clicks.append([reel.now, *spot])
            if step.picks:
                pages.choose(page, step)
            else:
                tab.click(*spot)
            reel.now = settle(reel, tab, reel.now + 0.06) + 0.1
        if step.verb == "type" and not step.picks:
            for letter in step.text:
                tab.text(letter)
                reel.now += 0.075
                reel.show(tab.picture(kind="jpeg"), reel.now)
            reel.now += 0.15
        if step.verb == "press":
            tab.press(step.text)
        if step.verb == "scroll":
            tab.evaluate(
                f"scrollBy({{top: {step.region[1] + step.region[3] / 2 - height / 2}, behavior: 'instant'}})"
            )
        if step.verb in ("press", "scroll", "hover"):
            reel.now = settle(reel, tab, reel.now + 0.06)
        area = changed(before, reel.states[-1], page.scale)
        if zoomed and area:
            x, y, w, h = area
            near = min(ZOOM, 0.86 * width / w, 0.86 * height / h)
            reel.look(x + w / 2, y + h / 2, max(1, near))
        if step.caption:
            end = max(reel.now + 0.35, began + reading(step.caption))
            if line == lines[-1]:
                end = max(end, reel.now + LAST_HOLD)
            reel.steps.append({"text": step.caption, "from": began, "to": end})
            reel.now = began = end
        else:
            reel.now += 0.35
    return reel


def film(args) -> None:
    since = time.perf_counter()
    must_look(args)
    if args.out.suffix != ".mp4":
        raise Fail(f"{args.out.name}: write a .mp4.")
    if not args.do:
        raise Fail(
            f"Nothing to film. Add a --do for each action, with its text: --do 'click #save:Save it'. Steps: {pages.STEPS}."
        )
    lines, args.do = args.do, []
    told = [line for line in lines if says(line)]
    if args.result and len(told) > 1:
        lines.append(f"hover {args.result}")
        args.result = None
    marked = bool(args.result)
    with Browser() as browser:
        page = pages.open_page(
            args.source, pages.start(browser, args.source, args), args
        )
        page.take()
        reel = act(page, lines, zoomed=not marked)
        if marked:
            region, text = page.region(args.result, labelled=True)
            if not text:
                raise Fail(
                    f"--result '{args.result}' has no text. Write it as SELECTOR:TEXT."
                )
            steps = reel.steps
            reel.steps = []
            if steps and reel.clicks:
                first = pages.Step(
                    "click", [reel.clicks[0][1] - 2, reel.clicks[0][2] - 2, 4, 4]
                )
                spec = next(s for s in lines if not s.startswith("wait"))
                reel.callouts.append(
                    {
                        "region": targets(page, spec) or first.region,
                        "text": steps[0]["text"],
                        "state": 0,
                        "from": 0.15,
                        "to": reel.clicks[0][0] + 0.1,
                    }
                )
            reel.callouts.append(
                {
                    "region": region,
                    "text": text,
                    "state": len(reel.states) - 1,
                    "from": reel.shows[-1][0] + 0.35,
                    "to": 1e6,
                }
            )
            reel.now = reel.shows[-1][0] + max(2.4, reading(text) + 1)
        elif not reel.steps:
            warn(
                "no step has a text. Add one after a colon: --do 'click #save:Save it'."
            )
        if not marked:
            reel.look(*reel.whole(), take=0.8)
            reel.now += 1.3
        ends = [s["to"] - 0.1 for s in reel.steps]
        ends = ends or [*(c[0] - 0.1 for c in reel.clicks[:1]), reel.now]
        moments = []
        for at in sorted([*(c[0] - 0.1 for c in reel.clicks[:4]), *ends]):
            if not moments or at - moments[-1] > 0.6:
                moments.append(round(at, 1))
        stage = Stage(browser, FILM_DENSITY)
        stage.read(page)
        style = {k: v for k, v in looks(args).items() if k in ("style", "backdrop")}
        spec = {
            **style,
            "density": FILM_DENSITY,
            "page": {**page.spec(), "src": jpeg_url(reel.states[0])},
            "states": [jpeg_url(state) for state in reel.states],
            **{
                name: getattr(reel, name)
                for name in (
                    "shows",
                    "pointer",
                    "camera",
                    "clicks",
                    "steps",
                    "callouts",
                )
            },
        }
        made, drawn = render(stage, spec, reel.now, moments)
    tmp = staging(args.out)
    shutil.copyfile(made, tmp)
    made.unlink()
    os.replace(tmp, args.out)
    print(
        f"{args.out}  {round(drawn['width'] * FILM_DENSITY)}x{round(drawn['height'] * FILM_DENSITY)}  {args.style}, {'marks' if marked else 'follow'}  {reel.now:.1f} s  {kb(args.out):.0f} KB  made in {time.perf_counter() - since:.0f} s"
    )
    too_long(args.out, reel.now)
    for text in drawn["cut"]:
        warn(f"the text of a step is cut: '{text}'. Shorten it.")
    for text in page.notes:
        print(f"note: {text}")
    print(f"look: {look.look([args.out], to=args.look)}")


def says(line: str) -> bool:
    """Whether a step shows a text. The page is not open yet, so a selector with a colon can look like one."""
    verb, _, rest = line.strip().partition(" ")
    return verb != "wait" and bool(re.search(r":(?![\w-]+\()[^:\"'\]]+$", rest))


def targets(page: pages.Page, line: str) -> list[float] | None:
    try:
        return pages.parse_step(page, line).region
    except Fail:
        return None


def jpeg_url(data: bytes) -> str:
    return pages.data_url(data).replace("image/png", "image/jpeg", 1)


def render(
    stage: Stage, spec: dict, seconds: float, moments: list[float]
) -> tuple[Path, dict]:
    made = stage.tab.evaluate(f"stage.film({json.dumps(spec)})")
    size = (made["width"], made["height"])
    stage.tab.resize(*size, FILM_DENSITY)
    plates = []
    for index in range(made["plates"]):
        stage.tab.evaluate(f"stage.plate({index})")
        plates.append(pages.data_url(stage.tab.picture((0, 0, *size))))
    stage.tab.evaluate(f"stage.plates({json.dumps(plates)})")
    handle, name = tempfile.mkstemp(suffix=".mp4")
    os.close(handle)
    with subprocess.Popen(
        [
            *(ffmpeg(), "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg"),
            *("-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20"),
            *("-preset", "fast", "-pix_fmt", "yuv420p"),
            *("-metadata", "comment=capture " + ",".join(map(str, moments))),
            *("-movflags", "+faststart", name),
        ],
        stdin=subprocess.PIPE,
    ) as encoder:
        total = round(seconds * FPS)
        for first in range(0, total, BATCH):
            times = [i / FPS for i in range(first, min(total, first + BATCH))]
            for frame in stage.tab.evaluate(f"stage.frames({json.dumps(times)})"):
                encoder.stdin.write(base64.b64decode(frame))
    if encoder.returncode:
        raise Fail("ffmpeg could not write the film.")
    return Path(name), made


def ffmpeg() -> str:
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(command: list[str]) -> None:
    done = subprocess.run(command, capture_output=True, text=True, check=False)
    if done.returncode:
        problem = done.stderr.strip().splitlines() or ["it printed no error"]
        raise Fail(
            f"{Path(command[0]).name} failed: {problem[-1]}. Check that the recording plays."
        )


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
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        u = max(1.0, width / 900)
        bar = even(40 * u) if captions else 0
        inputs = ["-i", str(args.recording)]
        graph = f"[0:v]fps=30,scale={width}:{height}:flags=lanczos,pad={width}:{height + bar}:0:0:color=0x111318[v0]"
        for i, (start, end, text) in enumerate(captions):
            strip = Image.new("RGB", (width, bar), INK)
            draw = ImageDraw.Draw(strip)
            size = round(15 * u)
            if draw.textlength(text, font=font(size)) > width - round(120 * u):
                raise Fail(f"The caption '{text}' is wider than the clip. Shorten it.")
            draw.text(
                (round(16 * u), bar / 2), text, font=font(size), fill=WHITE, anchor="lm"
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
        base = [ffmpeg(), "-v", "error", "-y", *inputs, "-filter_complex"]
        if gif:
            run(
                [
                    *base,
                    f"{graph},{gif_rate},split[a][b];[a]{palette}[p];[b][p]{dither}",
                    str(made),
                ]
            )
        else:
            encode = "-an -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p -movflags +faststart"
            run([*base, graph, *encode.split(), str(made)])
        seconds = probe(made)[2]
        tmp = staging(args.out)
        shutil.move(made, tmp)
        os.replace(tmp, args.out)
    print(
        f"{args.out}  {width}x{height + bar}  {seconds:.1f} s (recording: {source_seconds:.1f} s)  {kb(args.out):.0f} KB  made in {time.perf_counter() - since:.1f} s"
    )
    too_long(args.out, seconds)
    print(f"look: {look.look([args.out], to=args.look)}")
