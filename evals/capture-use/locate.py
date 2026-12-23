#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1", "imageio-ffmpeg"]
# ///
"""How well do agents read the place of a thing from a picture: from the screenshot itself, from a small `look` of it, and from a `look` of several?

The saved page of each screenshot knows the true place. A hit is a region whose middle is in the thing, and `off` is its worst edge in CSS pixels.
"""

import argparse
import json
import re
import shutil
import statistics
import subprocess
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from browser import Browser
from look import APP, SHOTS, ask
from PIL import Image
from run import image_tokens

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "skills"
    / "capture"
    / "scripts"
    / "capture.py"
)
THINGS = {
    "NEW": {"the Invite member button": "invite", "the search field": "search", "the text '6 of 10 used'": "seattext"},
    "OPEN": {"the whole dialog": "dlg", "the email field in the dialog": "mail", "the blue button in the dialog": "send"},
    "DEPLOYS": {"the Roll back button": "rollback", "the card with the latency chart": "chart"},
    "BUDGET": {"the row Eating out": "cat1"},
}  # fmt: skip
ASK = """Look at the picture {path} with your file reading tool, once. Use no other tool. It is {size} pixels.
Give the region of each of these things as [x, y, width, height] in pixels of this picture, from its top left corner:
{things}
Answer with one line of JSON: {{"<number>": [x, y, width, height], ...}}"""


def truth(shot: Path, name: str) -> list[float]:
    def find(e: dict) -> list[float] | None:
        if e["attrs"].get("id") == name:
            return e["box"]
        kids = [k for k in e.get("kids", []) if isinstance(k, dict)]
        return next(filter(None, map(find, kids)), None)

    saved = json.loads(shot.with_suffix(".json").read_text())
    return [v * saved["ratio"] for v in find(saved["root"])]


def place(picture: Path, shot: Path) -> tuple[float, float, float]:
    """Where the screenshot starts in the picture, and how large it is there."""
    with Image.open(picture) as image, Image.open(shot) as whole:
        note = str(image.getexif().get(0x010E, ""))
        if not note.startswith("sheet "):
            return 0, 0, 1
        x, y, w, _ = json.loads(note[6:])[shot.name][0]
        return x, y, w / whole.width


def score(said: str, wanted: list[tuple]) -> list[dict]:
    try:
        told = json.loads(re.findall(r"\{.*\}", said, re.S)[-1])
    except (IndexError, json.JSONDecodeError):
        told = {}
    rows = []
    for number, ((x, y, w, h), (left, top, share)) in enumerate(wanted, 1):
        got = told.get(str(number))
        if not isinstance(got, list) or len(got) != 4:
            rows.append({"hit": False, "off": None})
            continue
        gx, gy = (got[0] - left) / share, (got[1] - top) / share
        gw, gh = got[2] / share, got[3] / share
        hit = x < gx + gw / 2 < x + w and y < gy + gh / 2 < y + h
        edges = (gx - x, gy - y, gx + gw - x - w, gy + gh - y - h)
        rows.append({"hit": hit, "off": max(map(abs, edges)) / 2})
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="append", required=True)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("-j", type=int, default=6)
    parser.add_argument("-o", type=Path, required=True, help="a .jsonl of all answers")
    args = parser.parse_args()
    folder = Path(tempfile.mkdtemp(prefix="capture-locate-"))
    with Browser(folder) as browser:
        shots = {
            name: Path(browser.shot((APP / how["url"]).as_uri(), name, how.get("click", ""), how.get("phone", False)))
            for name, how in SHOTS.items() if name in THINGS
        }  # fmt: skip

    def small(*names: str) -> Path:
        out = Path(tempfile.mkdtemp(prefix="picture-")) / "look.png"
        command = ["uv", "run", "-q", SCRIPT, "look", *(shots[n] for n in names), "-o", out]  # fmt: skip
        subprocess.run(command, capture_output=True, check=True)
        return out

    def away_from_the_answers(shot: Path) -> Path:
        return shutil.copy(shot, Path(tempfile.mkdtemp(prefix="picture-")) / shot.name)

    pictures = [("file", away_from_the_answers(shots[n]), [n]) for n in THINGS]
    pictures += [("look", small(n), [n]) for n in THINGS]
    pictures += [("sheet", small(*THINGS), [*THINGS])]

    def one(job: tuple) -> list[dict]:
        model, (view, path, names), run = job
        asked = [(n, what, name) for n in names for what, name in THINGS[n].items()]
        lines = [f"{i}. {what} in {shots[n].name}" for i, (n, what, _) in enumerate(asked, 1)]  # fmt: skip
        with Image.open(path) as image:
            size = f"{image.width}x{image.height}"
        said, cost = ask(model, ASK.format(path=path, size=size, things="\n".join(lines)))  # fmt: skip
        rows = score(
            said,
            [(truth(shots[n], name), place(path, shots[n])) for n, _, name in asked],
        )
        return [
            {"model": model, "view": view, "run": run, "thing": what, "tokens": image_tokens(path) / len(asked), "cost": cost / len(asked), **row}
            for (_, what, _), row in zip(asked, rows)
        ]  # fmt: skip

    jobs = [(m, p, i) for i in range(args.runs) for p in pictures for m in args.model]
    groups = defaultdict(list)
    with ThreadPoolExecutor(args.j) as pool, args.o.open("a") as log:
        for rows in pool.map(one, jobs):
            for row in rows:
                print(json.dumps(row), file=log, flush=True)
                groups[row["model"], row["view"]].append(row)
    for (model, view), rows in sorted(groups.items()):
        off = sorted(r["off"] for r in rows if r["off"] is not None)
        print(f"{model:24} {view:6} hits {sum(r['hit'] for r in rows)}/{len(rows)}  off {statistics.median(off):.0f} px, worst {off[-1]:.0f}  {sum(r['tokens'] for r in rows) / args.runs:.0f} tokens a round")  # fmt: skip


if __name__ == "__main__":
    main()
