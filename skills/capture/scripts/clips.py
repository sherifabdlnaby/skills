"""Read and write video with the ffmpeg of this machine, or with one that uv fetches."""

import io
import re
import shutil
import subprocess
from functools import cache
from pathlib import Path

from PIL import Image

from output import Fail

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
    """How long a clip is, and everything that ffmpeg says about it."""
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


def frame(path: Path, at: float, width: int) -> Image.Image:
    asked = [ffmpeg(), "-v", "error", "-ss", f"{max(0, at):.2f}", "-i", str(path)]
    asked += ["-frames:v", "1", "-vf", f"scale={width}:-2"]
    asked += ["-f", "image2pipe", "-c:v", "png", "-"]
    made = subprocess.run(asked, capture_output=True, check=True)
    return Image.open(io.BytesIO(made.stdout)).convert("RGB")


def run(command: list[str]) -> None:
    done = subprocess.run(command, capture_output=True, text=True, check=False)
    if done.returncode:
        problem = done.stderr.strip().splitlines() or ["it printed no error"]
        raise Fail(f"ffmpeg failed: {problem[-1]}. Check that the recording plays.")
