#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1"]
# ///
"""Run the picture-making cases outside the sandbox of `claude plugin eval`, which has no Chrome, no uv cache and no Antigravity.

Each run gets a fresh copy of the sample app, and the plugin under test is the only one it loads. One JSON line per run, then a table.
"""

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text())
LOADING = {
    folder.name.removeprefix("capture-"): {
        "prompt": (folder / "prompt.md").read_text().split("---\n", 2)[2].strip(),
        "loads": not (folder / "graders" / "does-not-load-capture.md").exists(),
    }
    for folder in sorted(HERE.parent.glob("capture-*"))
    if (folder / "prompt.md").exists()
}
TOOLS = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "Skill"]
DRAWING = r"ImageDraw|from PIL|import PIL|<svg|getContext|magick|playwright|puppeteer|html2canvas|screencapture|matplotlib|drawtext|--headless"
OWN_SKILL = r"(?:capture|visuals)(?:/SKILL\.md)?\""
OWN_SCRIPT = r"(?:shot|capture)\.py"
# CLAUDE_CODE_PLUGIN_DIRS would load the installed plugins into both arms.
ENV = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
PICTURE = (".png", ".webp", ".jpg", ".jpeg", ".gif")


def image_tokens(path: Path) -> int:
    try:
        with Image.open(path) as image:
            width, height = image.size
    except OSError:
        return 0
    shrink = min(1, 1568 / max(width, height), (1_150_000 / (width * height)) ** 0.5)
    return round(width * shrink * height * shrink / 750)


def claude(prompt: str, model: str, plugin: Path | None, limit: int) -> list[str]:
    return [
        *("claude", "-p", prompt, "--model", model, "--max-turns", "60"),
        *("--output-format", "stream-json", "--verbose"),
        *("--setting-sources", "", "--strict-mcp-config"),
        *("--allowedTools", ",".join(TOOLS)),
        *(("--plugin-dir", str(plugin)) if plugin else ()),
    ]


def antigravity(prompt: str, model: str, plugin: Path | None, limit: int) -> list[str]:
    return [
        *("agy", "--print", prompt, "--model", model, "--output-format", "stream-json"),
        *("--print-timeout", f"{limit}s", "--mode", "auto"),
    ]


def expanded(command: str) -> str:
    for name, value in re.findall(r"""(?:^|[;&\s])(\w+)=["']?([^"';\s]+)""", command):
        command = re.sub(rf"\$(?:{name}\b|\{{{name}\}})", lambda _: value, command)
    return command


def on_target(commands: list[str], target: list[float]) -> bool:
    found = [m for c in commands for m in re.findall(r"(\d+),(\d+),(\d+),(\d+):", c)]
    if not found:
        return False
    x, y, w, h = map(float, found[-1])
    left, top, wide, tall = target
    return left < x + w / 2 < left + wide and top < y + h / 2 < top + tall


def claude_calls(lines: list[dict]) -> tuple[list[dict], int, float | None]:
    parts = [
        part
        for line in lines
        for part in (line.get("message") or {}).get("content") or []
        if isinstance(part, dict)
    ]
    cost = [line["total_cost_usd"] for line in lines if line.get("type") == "result"]
    return (
        [part["input"] for part in parts if part.get("type") == "tool_use"],
        sum(part.get("is_error") is True for part in parts),
        cost[-1] if cost else None,
    )


def antigravity_calls(lines: list[dict]) -> tuple[list[dict], int, float | None]:
    steps = [
        step
        for line in lines
        if (step := line.get("step_update") or {}).get("step_type") == "tool"
        and step.get("state") != "ACTIVE"
    ]
    tools = [step.get("tool_info") or {} for step in steps]
    failed = sum(
        step["state"] != "DONE"
        or bool(re.search(r"exited with code [1-9]", str(tool.get("output"))))
        for step, tool in zip(steps, tools)
    )
    return [tool.get("parameters") or {} for tool in tools], failed, None


def one(job: tuple, args: argparse.Namespace) -> dict:
    name, model, arm, index = job
    case = {**CASES, **LOADING}[name]
    work, took, stopped = perform(case, model, arm, args)
    return score(name, model, arm, index, work, took, stopped)


def perform(
    case: dict, model: str, arm: str, args: argparse.Namespace
) -> tuple[Path, float, str]:
    work = Path(tempfile.mkdtemp(prefix="capture-use-"))
    subprocess.run(["bash", str(HERE.parent / "capture-app.sh")], cwd=work, check=True)
    plugin = args.plugin.resolve() if arm == "with" else None
    neon = not model.startswith("claude")
    if neon and plugin:
        for skill in ("capture", "visuals"):
            if (plugin / "skills" / skill).is_dir():
                shutil.copytree(
                    plugin / "skills" / skill, work / ".agents" / "skills" / skill
                )
    started = time.monotonic()
    command = (antigravity if neon else claude)(
        case["prompt"], model, plugin, args.limit
    )
    try:
        done = subprocess.run(
            command,
            cwd=work,
            capture_output=True,
            text=True,
            timeout=args.limit,
            stdin=subprocess.DEVNULL,
            env=ENV,
            check=False,
        )
        said, stopped = (
            done.stdout,
            (done.stderr or "")[-300:] if done.returncode else "",
        )
    except subprocess.TimeoutExpired as late:
        said, stopped = (late.stdout or b"").decode(errors="replace"), "timeout"
    took = time.monotonic() - started
    (work / "trace.jsonl").write_text(said)
    return work, took, stopped


def score(
    name: str, model: str, arm: str, index: int, work: Path, took: float, stopped: str
) -> dict:
    case = {**CASES, **LOADING}[name]
    neon = not model.startswith("claude")
    said = (work / "trace.jsonl").read_text()
    lines = []
    for raw in said.splitlines():
        try:
            lines.append(json.loads(raw))
        except json.JSONDecodeError:
            continue
    calls, failed, cost = (antigravity_calls if neon else claude_calls)(lines)
    shell = [
        expanded(str(given.get("command") or given.get("CommandLine") or ""))
        for given in calls
    ]
    texts = [json.dumps(given) for given in calls]
    pictures = [
        work / path
        for given in calls
        for path in [str(given.get("file_path") or given.get("Path") or "")]
        if path.endswith(PICTURE)
    ]
    own = [c for c in shell if re.search(OWN_SCRIPT + r" [a-z]", c)]
    drawn = [
        text
        for text in texts
        if re.search(DRAWING, text) and not re.search(OWN_SCRIPT, text)
    ]
    flat = [c.replace("\\\n", " ").replace("\n", " ") for c in own]
    styled = [m for c in flat for m in re.findall(r"--style[ =](\S+)", c)]
    return {
        "case": name,
        "model": model,
        "arm": arm,
        "run": index,
        "made": (work / case["out"]).is_file() if "out" in case else None,
        "loaded": (loaded := any(re.search(OWN_SKILL, text) for text in texts)),
        "right_load": loaded is case.get("loads", True),
        "on_target": on_target(flat, case["target"]) if "target" in case else None,
        "right_command": any(re.search(case["command"], c) for c in flat)
        if "command" in case
        else None,
        "style": styled[-1] if styled else None,
        "right_style": bool(styled and re.fullmatch(case["style"], styled[-1]))
        if case.get("style")
        else None,
        "seconds": round(took),
        "calls": len(calls),
        "failed": failed,
        "own_calls": len(own),
        "pictures_read": len(pictures),
        "picture_tokens": sum(map(image_tokens, pictures)),
        "drawing": len(drawn),
        "cost": cost,
        "stopped": stopped,
        "work": str(work),
    }


def table(rows: list[dict]) -> None:
    groups: dict = {}
    for row in rows:
        groups.setdefault((row["model"], row["arm"], row["case"]), []).append(row)
    print(
        f"{'model':26} {'arm':8} {'case':15} made load cmd  spot style   s calls  own fail pics ptok draw  $"
    )
    for (model, arm, case), runs in sorted(groups.items()):

        def share(key: str) -> str:
            known = [r[key] for r in runs if r[key] is not None]
            return f"{sum(known)}/{len(known)}" if known else "-"

        def middle(key: str) -> float:
            return statistics.median(r[key] or 0 for r in runs)

        print(
            f"{model:26} {arm:8} {case:15} {share('made'):4} {share('right_load'):4} {share('right_command'):4} {share('on_target'):4} {share('right_style'):5}"
            f" {middle('seconds'):4.0f} {middle('calls'):5.0f} {middle('own_calls'):4.0f} {middle('failed'):4.0f} {middle('pictures_read'):4.0f} {middle('picture_tokens'):5.0f} {middle('drawing'):4.0f} {middle('cost'):5.2f}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rescore", type=Path, help="score the traces of an earlier -o file again"
    )
    parser.add_argument("--plugin", type=Path, default=HERE.parents[1])
    parser.add_argument("--model", action="append", default=[])
    parser.add_argument(
        "--case", action="append", choices=[*CASES, *LOADING], default=[]
    )
    parser.add_argument(
        "--loading",
        action="store_true",
        help="the loading cases, not the picture cases",
    )
    parser.add_argument("--arm", action="append", choices=("with", "without"))
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("-j", type=int, default=4)
    parser.add_argument("--limit", type=int, default=600, help="seconds for one run")
    parser.add_argument("-o", type=Path, help="a .jsonl of all runs")
    args = parser.parse_args()
    if args.rescore:
        old = [json.loads(line) for line in args.rescore.read_text().splitlines()]
        keys = ("case", "model", "arm", "run")
        table(
            [
                score(
                    *(row[k] for k in keys),
                    Path(row["work"]),
                    row["seconds"],
                    row["stopped"],
                )
                for row in old
            ]
        )
        return
    if not args.model or not args.o:
        parser.error("give --model and -o, or --rescore")
    jobs = [
        (case, model, arm, index)
        for index in range(args.runs)
        for case in args.case or (LOADING if args.loading else CASES)
        for model in args.model
        for arm in args.arm or ["with"]
    ]
    rows = []
    with ThreadPoolExecutor(args.j) as pool, args.o.open("a") as log:
        for row in pool.map(lambda job: one(job, args), jobs):
            rows.append(row)
            print(json.dumps(row), file=log, flush=True)
    table(rows)


if __name__ == "__main__":
    main()
