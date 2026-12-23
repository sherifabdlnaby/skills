"""Ask a model which statements hold for a finished picture or clip."""

import base64
import io
import json
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

ASK = """Look at the attached {kind}. Judge each statement strictly by what you see. A statement that you can't confirm is false.
{list}

Answer with only a JSON list, one entry per statement, in order: [{{"why": "at most 12 words", "holds": true}}, ...]"""
FRAMES = 12
NO_FILE = "no file"


def frames(clip: Path) -> list[Image.Image]:
    reader = imageio_ffmpeg.read_frames(str(clip))
    meta = next(reader)
    size, count = meta["size"], max(1, int(meta["duration"] * meta["fps"]))
    wanted = {round(i * (count - 1) / (FRAMES - 1)) for i in range(FRAMES)}
    kept = [Image.frombytes("RGB", size, f) for i, f in enumerate(reader) if i in wanted]  # fmt: skip
    return kept


def part(image: Image.Image, side: int) -> dict:
    image = image.convert("RGB")
    image.thumbnail((side, side))
    out = io.BytesIO()
    image.save(out, "JPEG", quality=90)
    data = base64.b64encode(out.getvalue()).decode()
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": "image/jpeg", "data": data},
    }


def judged(outputs: list[Path], expect: list[str], model: str, env: dict) -> list[dict]:
    """A statement fails when two answers in a row say so: the judge slips now and then."""
    first = verdicts(outputs, expect, model, env)
    if all(answer["holds"] for answer in first) or first[0]["why"] == NO_FILE:
        return first
    again = verdicts(outputs, expect, model, env)
    return [b if b["holds"] and not a["holds"] else a for a, b in zip(first, again)]


def verdicts(
    outputs: list[Path], expect: list[str], model: str, env: dict
) -> list[dict]:
    if not all(path.is_file() for path in outputs):
        return [{"holds": False, "why": NO_FILE} for _ in expect]
    if outputs[0].suffix in (".mp4", ".gif"):
        parts = [part(image, 900) for image in frames(outputs[0])]
        kind = "frames of a video, in order"
    else:
        parts = [part(Image.open(path), 1568) for path in outputs]
        kind = "picture" if len(parts) == 1 else "pictures, numbered from 1"
    ask = ASK.format(
        kind=kind, list="\n".join(f"{i}. {e}" for i, e in enumerate(expect, 1))
    )
    message = {
        "type": "user",
        "message": {"role": "user", "content": [*parts, {"type": "text", "text": ask}]},
    }
    for _ in range(3):
        done = subprocess.run(
            [
                *("claude", "-p", "--model", model, "--tools", ""),
                *("--input-format", "stream-json", "--output-format", "stream-json"),
                *("--verbose", "--setting-sources", "", "--strict-mcp-config"),
            ],
            input=json.dumps(message) + "\n",
            capture_output=True,
            text=True,
            timeout=180,
            env=env,
            check=False,
        )
        said = [json.loads(x) for x in done.stdout.splitlines() if '"type":"result"' in x]  # fmt: skip
        found = re.search(r"\[.*\]", said[-1].get("result", ""), re.S) if said else None
        try:
            answers = json.loads(found[0]) if found else []
        except json.JSONDecodeError:
            continue
        if len(answers) == len(expect):
            return answers
    raise RuntimeError(f"No verdict for {outputs}: {done.stdout[-300:]}{done.stderr[-300:]}")  # fmt: skip
