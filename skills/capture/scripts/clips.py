"""Read and write video with the ffmpeg of this machine, or with one that uv fetches."""

import re
import shutil
import subprocess
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from typing import IO

from PIL import Image, ImageChops

from output import Fail

SMALL = 320
STIRRED = [255 if v > 12 else 0 for v in range(256)]
STIRS = 24
STILL = 0.25
NOTE_WITHIN = 400


DITHERS = ("sierra2_4a", "bayer", "none")


@dataclass(frozen=True)
class Encoding:
    """How a clip is written. The defaults fit an app screen that people watch on the web."""

    fps: int
    width: int | None = None
    crf: int = 23
    colors: int = 256
    dither: str = "sierra2_4a"

    @classmethod
    def of(cls, out: Path, asked: dict) -> "Encoding":
        if out.suffix not in DEFAULTS:
            raise Fail(
                f"{out.name}: write a .mp4, or a .gif where a video does not play."
            )
        gif = out.suffix == ".gif"
        given = {k: v for k, v in asked.items() if v is not None}
        if wrong := given.keys() & ({"crf"} if gif else {"colors", "dither"}):
            raise Fail(f"--{wrong.pop()} does nothing for a {out.suffix}.")
        made = replace(DEFAULTS[out.suffix], **given)
        if gif and (100 % made.fps or made.fps > 50):
            raise Fail(
                f"A GIF counts time in 1/100 s, so {made.fps} frames a second stutter. Use 10, 20, 25 or 50."
            )
        if not (1 <= made.fps <= 60 and 2 <= made.colors <= 256):
            raise Fail("Use 1 to 60 frames a second, and 2 to 256 colors.")
        return made

    def mp4(self) -> list[str]:
        # a file that does not name its colors plays with a shift of its reds
        size = f"{self.width // 2 * 2}:-2:flags=lanczos:" if self.width else ""
        return [
            *("-vf", f"scale={size}out_color_matrix=bt709:out_range=tv,format=yuv420p"),
            *("-color_primaries", "bt709", "-color_trc", "bt709"),
            *("-colorspace", "bt709", "-c:v", "libx264", "-preset", "medium"),
            *("-tune", "animation", "-crf", str(self.crf), "-movflags", "+faststart"),
        ]

    def gif(self) -> list[str]:
        # without dithering, a soft gradient breaks into rings
        graph = (
            f"[0:v]scale='min({self.width},iw)':-2:flags=lanczos,split[a][b];"
            f"[a]palettegen=max_colors={self.colors}[p];"
            f"[b][p]paletteuse=dither={self.dither}:diff_mode=rectangle"
        )
        return ["-filter_complex", graph]


DEFAULTS = {".mp4": Encoding(60), ".gif": Encoding(20, 960)}
MOST_KB = {".mp4": 3000, ".gif": 8000}

FETCH = "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"


@cache
def ffmpeg() -> str:
    own = shutil.which("ffmpeg")
    if own:
        asked = [own, "-hide_banner", "-encoders"]
        if (
            "libx264"
            in subprocess.run(asked, capture_output=True, text=True, check=False).stdout
        ):
            return own
    fetch = [
        "uv",
        "run",
        "--no-project",
        "--with",
        "imageio-ffmpeg",
        "python",
        "-c",
        FETCH,
    ]
    try:
        found = subprocess.run(fetch, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        raise Fail(
            "A clip needs ffmpeg, and it could not be fetched. Install it: brew install ffmpeg."
        ) from None
    return found.stdout.strip()


def facts(path: Path) -> tuple[float, str]:
    asked = [ffmpeg(), "-hide_banner", "-i", str(path)]
    told = subprocess.run(asked, capture_output=True, text=True, check=False).stderr
    length = re.search(r"Duration: (\d+):(\d+):([\d.]+)", told)
    if not length:
        raise Fail(
            f"{path} is not a clip that plays. Give a recording as .mp4, .webm or .mov."
        )
    return int(length[1]) * 3600 + int(length[2]) * 60 + float(length[3]), told


def size(told: str) -> tuple[int, int]:
    found = re.search(r"Video:.*?\b(\d{2,5})x(\d{2,5})\b", told)
    return int(found[1]), int(found[2])


def noted(path: Path, told: str) -> list[float]:
    """The moments worth a look in a clip that this script wrote."""
    if path.suffix == ".gif":
        told = path.read_bytes()[-NOTE_WITHIN:].decode("latin-1")
    found = re.search(r"capture ([\d., ]+)", told)
    return [float(t) for t in found[1].split(",") if t.strip()] if found else []


def add_note(gif: Path, note: str) -> None:
    """ffmpeg writes no comment into a GIF, so this puts one before its last byte."""
    data = gif.read_bytes()
    comment = b"\x21\xfe" + bytes([len(note)]) + note.encode("ascii") + b"\x00"
    gif.write_bytes(data[:-1] + comment + data[-1:])


def stills(path: Path, times: list[float], to: tuple[int, int]) -> list[Image.Image]:
    """What the screen shows at these seconds. A browser writes a frame only when something changes, so a seek would find the next one."""
    fps = 20
    wanted = {round(at * fps) for at in times}
    found, last = {}, None
    for i, data in enumerate(raw(path, fps, to, "rgb24")):
        last = data
        if i in wanted:
            found[i] = data
        if len(found) == len(wanted):
            break
    if not last:
        raise Fail(f"{path} has no picture in it. Check that the recording plays.")
    return [
        Image.frombytes("RGB", to, found.get(round(at * fps), last)) for at in times
    ]


def moving(path: Path, fps: float, told: str) -> list[bool]:
    """For each frame, whether something moved since the last one that did."""
    wide, tall = size(told)
    small = (SMALL, max(2, round(tall * SMALL / wide / 2) * 2))
    moved, last = [], None
    for data in raw(path, fps, small, "gray"):
        now = Image.frombytes("L", small, data)
        apart = last and ImageChops.difference(now, last).point(STIRRED)
        moved.append(last is None or apart.histogram()[255] >= STIRS)
        last = now if moved[-1] else last
    return moved


def still(path: Path, told: str, most: int) -> list[tuple[float, float]]:
    """From when to when nothing moves: the longest such times, in their order."""
    fps = 20
    moved = [*moving(path, fps, told), True]
    starts = [i for i, now in enumerate(moved) if now]
    runs = [(a / fps, b / fps) for a, b in zip(starts, starts[1:])]
    runs = [run for run in runs if run[1] - run[0] >= STILL]
    if not runs:
        part = len(moved) / fps / most
        return [(i * part, (i + 1) * part) for i in range(most)]
    return sorted(sorted(runs, key=lambda run: run[0] - run[1])[:most])


def raw(path: Path, fps: float, to: tuple[int, int], kind: str) -> Iterator[bytes]:
    asked = [ffmpeg(), "-v", "error", "-i", str(path)]
    asked += ["-vf", f"fps={fps},scale={to[0]}:{to[1]}:flags=bicubic,format={kind}"]
    asked += ["-f", "rawvideo", "-"]
    length = to[0] * to[1] * (3 if kind == "rgb24" else 1)
    with subprocess.Popen(
        asked, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=length
    ) as reader:
        try:
            while len(data := reader.stdout.read(length)) == length:
                yield data
        finally:
            reader.kill()


@contextmanager
def encoder(
    out: Path, how: Encoding, wide: int, tall: int, moments: list[float]
) -> Iterator[IO]:
    """Takes raw frames, and writes them with the settings for the kind of file."""
    note = "capture " + ",".join(map(str, moments))
    command = [
        *(ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24"),
        *("-s", f"{wide}x{tall}", "-r", str(how.fps), "-i", "-"),
        *(how.gif() if out.suffix == ".gif" else how.mp4()),
        *("-metadata", f"comment={note}", str(out)),
    ]
    with subprocess.Popen(
        command, stdin=subprocess.PIPE, stderr=subprocess.PIPE
    ) as made:
        try:
            yield made.stdin
        except BrokenPipeError:
            pass
        made.stdin.close()
        problem = made.stderr.read().decode().strip()
    if made.returncode:
        raise Fail(f"ffmpeg could not write {out.suffix}: {problem[-200:]}")
    if out.suffix == ".gif":
        add_note(out, note[: NOTE_WITHIN // 2])
