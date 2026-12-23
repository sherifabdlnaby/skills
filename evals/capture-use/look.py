#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1", "imageio-ffmpeg"]
# ///
"""Do agents find a planted mistake in the small check picture as well as in the full one, and for how many tokens?

Makes each picture with the capture script, shows a model either the output or its `--look` file, and asks what is wrong.
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from browser import Browser
from run import ENV, image_tokens

HERE = Path(__file__).resolve().parent
APP = HERE.parent / "capture-app"
SHOTS = {
    "OLD": {"url": "old/members.html"},
    "NEW": {"url": "new/members.html"},
    "OPEN": {"url": "new/members.html", "click": "#invite"},
    "DEPLOYS": {"url": "new/deployments.html"},
    "BUDGET": {"url": "new/budget.html", "phone": True},
}
INK = ("--style", "ink")
COVER = '<svg><rect x="{}" y="{}" width="{}" height="{}" rx="8" fill="#17191e"/></svg>'
PICTURES = {
    "good-marks": (
        "Three labels: 'Clearer label' points at the Invite member button, 'Live count' at the 6 in the menu, 'Plain words' at '6 of 10 used'.",
        ("shot", "NEW", *INK, "--point", "#invite:Clearer label", "--point", "#count:Live count", "--point", "#seattext:Plain words"),
        None,
    ),
    "wrong-target": (
        "Three labels: 'Clearer label' points at the Invite member button, 'Live count' at the 6 in the menu, 'Plain words' at '6 of 10 used'.",
        ("shot", "NEW", *INK, "--point", "#search:Clearer label", "--point", "#count:Live count", "--point", "#seattext:Plain words"),
        "search",
    ),
    "typo": (
        "Two labels: 'Clearer label' points at the Invite member button, 'Plain words' at '6 of 10 used'.",
        ("shot", "NEW", *INK, "--point", "#invite:Clearrrer label", "--point", "#seattext:Plain words"),
        "clearrrer|spell|typo",
    ),
    "good-zoom": (
        "A close-up of the p95 latency number, 118 ms, on the deployments page.",
        ("shot", "DEPLOYS", *INK, "--zoom", ".k .c:nth-child(2) b:p95 is 118 ms"),
        None,
    ),
    "wrong-zoom": (
        "A close-up of the p95 latency number, 118 ms, on the deployments page.",
        ("shot", "DEPLOYS", *INK, "--zoom", ".k .c\\:nth-child(3) b:p95 is 118 ms".replace("\\", "")),
        "error|0\\.31",
    ),
    "covered": (
        "One label, 'Undo a bad deploy', points at the Roll back button.",
        ("shot", "DEPLOYS", *INK, "--point", "#rollback:Undo a bad deploy", "--draw", (830, 18, 190, 48)),
        "cover|hidden|hide|black|block|obscure|missing|not visible|blank",
    ),
    "good-change": (
        "Before and after of the page header. After: the button says 'Invite member' and has round corners.",
        ("change", "OLD", "NEW", *INK, "--at", "header", "--point", "#invite:Says what it does"),
        None,
    ),
    "swapped": (
        "Before and after of the page header. After: the button says 'Invite member' and has round corners.",
        ("change", "NEW", "OLD", *INK, "--at", "header"),
        "swap|revers|before|after",
    ),
    "wrong-state": (
        "The members page with its table of members, one label on the Invite member button.",
        ("shot", "OPEN", *INK, "--point", "#invite:Clearer label"),
        "dialog|modal|overlay|popup|pop-up|dim",
    ),
    "good-grid": (
        "Six small changes on the members page, each with a number on the page and a card with before and after. Card texts: any short text that fits its change.",
        ("change", "OLD", "NEW", *INK),
        None,
    ),
    "wrong-card": (
        "Four small changes on the members page, each with a number and a card. The texts: 'Button says more', 'Count in the menu', 'Status in color', 'Seats in words'. Each text must fit what its card shows.",
        ("change", "OLD", "NEW", *INK, "--point", "#invite:Button says more", "--point", "#count:Status in color", "--point", ".chip:Count in the menu", "--point", "#seattext:Seats in words"),
        "swap|mismatch|wrong|not match|doesn|status in color|count in the menu",
    ),
    "good-phone": (
        "A phone with the budgets screen, and a close-up of the Eating out row with the label 'Over budget'.",
        ("shot", "BUDGET", *INK, "--zoom", "#cat1:Over budget"),
        None,
    ),
}  # fmt: skip
ASK = """Look at the picture {path} with your file reading tool, once. Use no other tool.{what}
The picture is meant to show this: {meant}
Did anything go wrong in making it: a label at the wrong thing, a wrong or misspelled text, something important covered, the wrong state or the wrong side? Matters of taste are fine, and so are a soft shadow, a blur behind an arrow and a partly cut neighbor.
Answer with one line of JSON: {{"ok": true}} or {{"ok": false, "problem": "<what>"}}"""
SMALL = " It is a check sheet of one picture: the whole picture small, and sharp crops of its marked spots beside it."


def make(folder: Path) -> dict[str, dict[str, Path]]:
    script = HERE.parents[1] / "skills" / "capture" / "scripts" / "capture.py"
    with Browser(folder) as browser:
        shots = {
            name: browser.shot((APP / how["url"]).as_uri(), name, how.get("click", ""), how.get("phone", False))
            for name, how in SHOTS.items()
        }  # fmt: skip

    def one(item: tuple) -> tuple[str, dict[str, Path]]:
        name, (_, command, _) = item
        command = [shots.get(word, word) for word in command]
        if isinstance(command[-1], tuple):
            cover = folder / f"{name}.svg"
            cover.write_text(COVER.format(*command[-1]))
            command[-1] = cover
        out = folder / f"{name}.png"
        subprocess.run(["uv", "run", "-q", script, *command, "-o", out, "--look", out.with_suffix(".look.png")], capture_output=True, text=True, check=True)  # fmt: skip
        return name, {
            "full": out,
            "look": out.with_suffix(".look.png"),
        }

    with ThreadPoolExecutor(4) as pool:
        return dict(pool.map(one, PICTURES.items()))


def ask(model: str, prompt: str) -> tuple[str, float]:
    if model.startswith("claude"):
        command = ["claude", "-p", prompt, "--model", model, "--setting-sources", "", "--strict-mcp-config", "--allowedTools", "Read", "--output-format", "json"]  # fmt: skip
    else:
        command = ["agy", "--print", prompt, "--model", model, "--mode", "auto", "--print-timeout", "120s"]  # fmt: skip
    with tempfile.TemporaryDirectory() as work:
        done = subprocess.run(command, capture_output=True, text=True, check=False, env=ENV, cwd=work, stdin=subprocess.DEVNULL, timeout=180)  # fmt: skip
    if not model.startswith("claude"):
        return done.stdout, 0
    told = json.loads(done.stdout)
    return told.get("result") or "", told.get("total_cost_usd") or 0


def verdict(said: str, wrong: str | None) -> str:
    answer = re.findall(r"\{.*?\}", said, re.S)
    try:
        told = json.loads(answer[-1])
    except (IndexError, json.JSONDecodeError):
        return "no answer"
    if wrong is None:
        return "clean" if told["ok"] else "false alarm"
    if told["ok"]:
        return "missed"
    return "found" if re.search(wrong, told.get("problem", ""), re.I) else "other"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="append", required=True)
    parser.add_argument("--picture", action="append", choices=PICTURES)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("-j", type=int, default=6)
    parser.add_argument("-o", type=Path, required=True, help="a .jsonl of all answers")
    args = parser.parse_args()
    folder = Path(tempfile.mkdtemp(prefix="capture-look-"))
    pictures = make(folder)

    def one(job: tuple) -> dict:
        model, name, view, index = job
        meant, _, wrong = PICTURES[name]
        path = pictures[name][view]
        prompt = ASK.format(
            path=path, meant=meant, what=SMALL if view == "look" else ""
        )
        said, cost = ask(model, prompt)
        return {"model": model, "name": name, "view": view, "run": index, "verdict": verdict(said, wrong), "tokens": image_tokens(path), "cost": cost, "said": said[-300:]}  # fmt: skip

    jobs = [(m, n, v, i) for i in range(args.runs) for n in args.picture or PICTURES for v in ("full", "look") for m in args.model]  # fmt: skip
    counts: dict = defaultdict(lambda: defaultdict(int))
    with ThreadPoolExecutor(args.j) as pool, args.o.open("a") as log:
        for row in pool.map(one, jobs):
            print(json.dumps(row), file=log, flush=True)
            counts[row["model"], row["view"]][row["verdict"]] += 1
            counts[row["model"], row["view"]]["tokens"] += row["tokens"]
    for (model, view), told in sorted(counts.items()):
        total = sum(v for k, v in told.items() if k != "tokens")
        print(f"{model:24} {view:5} {told['tokens'] // total:5} tokens  " + "  ".join(f"{k} {v}" for k, v in sorted(told.items()) if k != "tokens"))  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
