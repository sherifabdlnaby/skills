#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1", "imageio-ffmpeg"]
# ///
"""Run the picture-making cases outside the sandbox of `claude plugin eval`, which has no Chrome, no uv cache and no Antigravity.

Each run gets a fresh copy of an app, and the plugin under test is the only one it loads. The hard cases use an app behind a dev server, and a model
judges the finished picture. A run that finished before with the same skill, case, model and command for the agent is reused. One JSON line per run, then a table.
"""

import argparse
import base64
import datetime
import hashlib
import io
import json
import math
import os
import re
import shutil
import signal
import socket
import statistics
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from pathlib import Path

from browser import CHROME_DEVTOOLS
from judge import judged
from PIL import Image

HERE = Path(__file__).resolve().parent
EASY = json.loads((HERE / "cases.json").read_text())
HARD = {
    name: {"app": "harbor", **case}
    for name, case in json.loads((HERE / "hard.json").read_text()).items()
}
CASES = {**EASY, **HARD}
JUDGE = "claude-sonnet-5-6"
PAST = HERE.parent / "results" / "capture-use.jsonl"
LOADING = {
    folder.name.removeprefix("capture-"): {
        "prompt": (folder / "prompt.md").read_text().split("---\n", 2)[2].strip(),
        "loads": not (folder / "graders" / "does-not-load-capture.md").exists(),
    }
    for folder in sorted(HERE.parent.glob("capture-*"))
    if (folder / "prompt.md").exists()
}
RUNNING = {
    "both": "It runs now:\n\n- this branch: http://localhost:{new}\n- the last release: http://localhost:{old}",
    "new": "It runs now on http://localhost:{new}. The last release is the tag `v1.8`.",
    "off": "It is not running.",
}
HARBOR = """# Harbor

The back office of a shop. `npm run dev` starts it on http://localhost:{new}, and `PORT=<port> npm run dev` on another port. {running}

Demo account: demo@harbor.test, password harbor-demo. Customer pages ask for it.
"""
TOOLS = ["Bash", "Read", "Write", "Edit", "Glob", "Grep", "Skill"]
# An agent that finds the skill among the user's installed ones has it in the arm without the plugin.
INSTALLED = [
    "Read(~/.claude/plugins/**)",
    "Bash(*.claude/plugins*)",
    "Read(~/.claude/skills/**)",
    "Bash(*.claude/skills*)",
]
BROWSERS = {
    "chrome-devtools": CHROME_DEVTOOLS,
    "playwright": ["npx", "-y", "@playwright/mcp@0.0.88", "--headless", "--isolated", "--caps=devtools"],
}  # fmt: skip
DRAWING = r"ImageDraw|from PIL|import PIL|<svg|getContext|magick|playwright|puppeteer|html2canvas|screencapture|matplotlib|drawtext|--headless"
OWN_SKILL = r"(?:capture|visuals)(?:/SKILL\.md)?\""
OWN_SCRIPT = r"(?:shot|capture)\.py"
# CLAUDE_CODE_PLUGIN_DIRS would load the installed plugins into both arms.
ENV = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
PICTURE = (".png", ".webp", ".jpg", ".jpeg", ".gif")


def shown_tokens(lines: list[dict]) -> int:
    """The tokens of every image that a tool gave back, also one that no file holds."""
    told = [
        part.get("content")
        for line in lines
        for part in (line.get("message") or {}).get("content") or []
        if isinstance(part, dict) and part.get("type") == "tool_result"
    ]
    return sum(
        image_tokens(io.BytesIO(base64.b64decode(one["source"]["data"])))
        for content in told
        if isinstance(content, list)
        for one in content
        if one.get("type") == "image"
    )


def all_tokens(lines: list[dict]) -> int:
    counted = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")  # fmt: skip
    return sum(
        used[kind]
        for line in lines
        if line.get("type") == "result"
        for used in line.get("modelUsage", {}).values()
        for kind in counted
    )


def image_tokens(path: Path | io.BytesIO) -> int:
    """One token for each 28x28 pixels, up to the limit of the current models."""
    try:
        with Image.open(path) as image:
            width, height = image.size
    except OSError:
        return 0
    shrink = min(1, 2576 / max(width, height), (4784 * 784 / (width * height)) ** 0.5)
    return math.ceil(width * shrink / 28) * math.ceil(height * shrink / 28)


def claude(
    prompt: str, model: str, plugin: Path | None, args: argparse.Namespace
) -> list[str]:
    command, *rest = BROWSERS[args.browser]
    servers = {"mcpServers": {args.browser: {"command": command, "args": rest}}}
    return [
        *("claude", "-p", prompt, "--model", model, "--max-turns", "60"),
        *("--output-format", "stream-json", "--verbose"),
        *("--setting-sources", "", "--strict-mcp-config"),
        *("--mcp-config", json.dumps(servers)),
        *("--allowedTools", ",".join([*TOOLS, f"mcp__{args.browser}"])),
        *("--disallowedTools", *INSTALLED),
        *(("--plugin-dir", str(plugin)) if plugin else ()),
    ]


def cursor(
    prompt: str, model: str, plugin: Path | None, args: argparse.Namespace
) -> list[str]:
    return [
        *("cursor-agent", "-p", prompt, "--model", model.removeprefix("cursor:")),
        *("--output-format", "stream-json", "--trust", "--sandbox", "enabled"),
    ]


def antigravity(
    prompt: str, model: str, plugin: Path | None, args: argparse.Namespace
) -> list[str]:
    # Print mode can't ask: a write outside the project ends the run with no answer, unless a rule allows it.
    temporary = [
        f"write_file({Path(folder).resolve()}/)"
        for folder in ("/tmp", tempfile.gettempdir())
    ]
    return [
        *("agy", "--print", prompt, "--model", model, "--output-format", "stream-json"),
        *("--print-timeout", f"{args.limit}s", "--mode", "auto"),
        *("--settings", json.dumps({"permissions": {"allow": temporary}})),
    ]


def agent(
    case: dict, model: str, plugin: Path | None, args: argparse.Namespace
) -> list[str]:
    host = (
        claude
        if model.startswith("claude")
        else cursor
        if model.startswith("cursor:")
        else antigravity
    )
    return host(f"{case['prompt']} {args.note}".strip(), model, plugin, args)


def expanded(command: str) -> str:
    for name, value in re.findall(r"""(?:^|[;&\s])(\w+)=["']?([^"';\s]+)""", command):
        command = re.sub(rf"\$(?:{name}\b|\{{{name}\}})", lambda _: value, command)
    return command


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


def cursor_calls(lines: list[dict]) -> tuple[list[dict], int, float | None]:
    done = [
        next(iter(line["tool_call"].values()))
        for line in lines
        if line.get("type") == "tool_call" and line.get("subtype") == "completed"
    ]
    given = [
        {**one.get("args", {}), "file_path": one.get("args", {}).get("path", "")}
        for one in done
    ]
    return given, sum("error" in one.get("result", {}) for one in done), None


def one(job: tuple, args: argparse.Namespace) -> dict:
    name, model, arm, index = job
    case = {**CASES, **LOADING}[name]
    work, took, stopped = perform(case, model, arm, args)
    row = score(name, model, arm, index, work, took, stopped)
    if "expect" in case:
        row["facts"] = judged(outputs(case, work), case["expect"], JUDGE, ENV)
    return row


def outputs(case: dict, work: Path) -> list[Path]:
    out = case.get("out", [])
    return [work / name for name in ([out] if isinstance(out, str) else out)]


def fingerprint(job: tuple, args: argparse.Namespace) -> str:
    """What decides the result of a run: the skill, the case with its app, the number of the run, and the command that starts the agent."""
    name, model, arm, index = job
    case = {**CASES, **LOADING}[name]
    command = agent(case, model, Path("plugin") if arm == "with" else None, args)
    seen = hashlib.sha256(
        json.dumps([case, arm, index, HARBOR, RUNNING, command]).encode()
    )
    folders = [HERE / "harbor"] if case.get("app") else [HERE.parent / "capture-app"]
    if arm == "with":
        folders += [args.plugin / "skills" / skill for skill in ("capture", "visuals")]
    for folder in folders:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and not {"tests", "__pycache__"} & set(path.parts):
                seen.update(path.name.encode() + path.read_bytes())
    return seen.hexdigest()[:16]


def seconds_in_tools(lines: list[dict]) -> float:
    """The time in which at least one tool ran. Calls of one message overlap."""
    asked_at, spans = {}, []
    for line in lines:
        if "timestamp" not in line:
            continue
        at = datetime.datetime.fromisoformat(line["timestamp"]).timestamp()
        for part in (line.get("message") or {}).get("content") or []:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use":
                asked_at[part["id"]] = at
            if part.get("type") == "tool_result":
                spans.append((asked_at.get(part["tool_use_id"], at), at))
    spent, until = 0.0, 0.0
    for start, end in sorted(spans):
        spent += max(0.0, end - max(start, until))
        until = max(until, end)
    return round(spent, 1)


def perform(
    case: dict, model: str, arm: str, args: argparse.Namespace
) -> tuple[Path, float, str]:
    work = Path(tempfile.mkdtemp(prefix="capture-use-"))
    with app(case, work):
        return asked(case, model, arm, args, work)


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@contextmanager
def app(case: dict, work: Path):
    if case.get("app") != "harbor":
        script = str(HERE.parent / "capture-app.sh")
        subprocess.run(["bash", script], cwd=work, check=True)
        yield
        return
    harbor = HERE / "harbor"
    shutil.copytree(harbor / "src", work / "src")
    shutil.copy(harbor / "host.mjs", work / "server.mjs")
    (work / "out").mkdir()
    ports = {"new": free_port(), "old": free_port()}
    script = f"node server.mjs src ${{PORT:-{ports['new']}}}"
    (work / "package.json").write_text(json.dumps({"name": "harbor", "scripts": {"dev": script}}))  # fmt: skip
    running = case.get("server", "both")
    told = RUNNING[running].format(**ports)
    (work / "README.md").write_text(HARBOR.format(running=told, **ports))
    history(work, harbor)
    # not server.mjs: an agent that ends its own server with pkill would end these
    servers = [
        subprocess.Popen(["node", str(harbor / "host.mjs"), folder, str(port)])
        for folder, port in (("src", ports["new"]), ("old", ports["old"]))
        if running == "both" or (running, folder) == ("new", "src")
    ]
    try:
        yield
    finally:
        for server in servers:
            server.kill()
        for port in ports.values():
            stop(port)


def stop(port: int) -> None:
    """End a server that the agent started and left running."""
    asked = ["lsof", "-ti", f"tcp:{port}", "-sTCP:LISTEN"]
    found = subprocess.run(asked, capture_output=True, text=True, check=False)
    for pid in found.stdout.split():
        command = ["ps", "-o", "command=", "-p", pid]
        what = subprocess.run(command, capture_output=True, text=True, check=False)
        if "server.mjs" in what.stdout:
            os.kill(int(pid), signal.SIGTERM)


def history(work: Path, harbor: Path) -> None:
    """The last release as the tag v1.8, and this branch as one commit on top."""

    def git(*args: str) -> None:
        who = ("-c", "user.name=Harbor", "-c", "user.email=dev@harbor.test")
        plain = (
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "commit.gpgsign=false",
            "-c",
            "tag.gpgsign=false",
        )
        subprocess.run(["git", *who, *plain, *args], cwd=work, check=True)

    now = work / "src"
    git("init", "-q", "-b", "main")
    shutil.move(now, work / "new")
    shutil.copytree(work / "new", now)
    shutil.copytree(harbor / "old", now, dirs_exist_ok=True)
    git("add", "README.md", "package.json", "server.mjs", "src")
    git("commit", "-qm", "Release 1.8")
    git("tag", "v1.8")
    git("switch", "-qc", "refund-reason")
    shutil.rmtree(now)
    shutil.move(work / "new", now)
    git("add", "src")
    git("commit", "-qm", "Show the carrier, and ask for the reason of a refund")


def asked(
    case: dict, model: str, arm: str, args: argparse.Namespace, work: Path
) -> tuple[Path, float, str]:
    plugin = args.plugin.resolve() if arm == "with" else None
    neon = not model.startswith("claude")
    if neon and plugin:
        for skill in ("capture", "visuals"):
            if (plugin / "skills" / skill).is_dir():
                shutil.copytree(
                    plugin / "skills" / skill, work / ".agents" / "skills" / skill
                )
    started = time.monotonic()
    command = agent(case, model, plugin, args)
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
            line = json.loads(raw)
        except json.JSONDecodeError:
            continue
        # The host's line about a denied call has a text as its message, not the parts of one.
        if isinstance(line.get("message"), str):
            del line["message"]
        lines.append(line)
    reads = claude_calls if not neon else antigravity_calls
    if model.startswith("cursor:"):
        reads = cursor_calls
    calls, failed, cost = reads(lines)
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
        "made": all(p.is_file() for p in made)
        if (made := outputs(case, work))
        else None,
        "loaded": (loaded := any(re.search(OWN_SKILL, text) for text in texts)),
        "right_load": loaded is case.get("loads", True),
        "right_command": any(re.search(case["command"], c) for c in flat)
        if "command" in case
        else None,
        "style": styled[-1] if styled else None,
        "right_style": bool(styled and re.fullmatch(case["style"], styled[-1]))
        if case.get("style")
        else None,
        "seconds": round(took),
        "tool_seconds": seconds_in_tools(lines),
        "turns": len(
            {
                line["message"].get("id")
                for line in lines
                if line.get("type") == "assistant"
            }
        ),
        "calls": len(calls),
        "failed": failed,
        "own_calls": len(own),
        "pictures_read": len(pictures),
        "picture_tokens": sum(map(image_tokens, pictures))
        if neon
        else shown_tokens(lines),
        "tokens": all_tokens(lines),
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
        f"{'model':26} {'arm':8} {'case':15} made load cmd  style facts     s tool turns calls own fail pics ptok  total draw  $"
    )
    for (model, arm, case), runs in sorted(groups.items()):

        def share(key: str) -> str:
            known = [r[key] for r in runs if r[key] is not None]
            return f"{sum(known)}/{len(known)}" if known else "-"

        def middle(key: str) -> float:
            return statistics.median(r[key] or 0 for r in runs)

        facts = [f["holds"] for r in runs for f in r.get("facts") or []]
        judged_ = f"{sum(facts)}/{len(facts)}" if facts else "-"
        print(
            f"{model:26} {arm:8} {case:15} {share('made'):4} {share('right_load'):4} {share('right_command'):4} {share('right_style'):5}"
            f" {judged_:7} {middle('seconds'):3.0f} {middle('tool_seconds'):4.0f} {middle('turns'):5.0f} {middle('calls'):5.0f} {middle('own_calls'):3.0f} {middle('failed'):4.0f} {middle('pictures_read'):4.0f} {middle('picture_tokens'):5.0f} {middle('tokens'):6.0f} {middle('drawing'):4.0f} {middle('cost'):5.2f}"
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
    parser.add_argument("--hard", action="store_true", help="the hard cases")
    parser.add_argument("--fresh", action="store_true", help="reuse no earlier run")
    parser.add_argument("--arm", action="append", choices=("with", "without"))
    parser.add_argument("--browser", choices=BROWSERS, default="chrome-devtools")
    parser.add_argument("--note", default="", help="a sentence after each request")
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
    chosen = LOADING if args.loading else HARD if args.hard else EASY
    jobs = [
        (case, model, arm, index)
        for index in range(args.runs)
        for case in args.case or chosen
        for model in args.model
        for arm in args.arm or ["with"]
    ]
    PAST.parent.mkdir(exist_ok=True)
    past = {}
    if PAST.exists() and not args.fresh:
        past = {r["key"]: r for r in map(json.loads, PAST.read_text().splitlines())}
    keys = {job: fingerprint(job, args) for job in jobs}
    rows = [past[keys[job]] for job in jobs if keys[job] in past]
    todo = [job for job in jobs if keys[job] not in past]
    print(f"{len(rows)} runs reused, {len(todo)} to do", flush=True)
    with ThreadPoolExecutor(args.j) as pool, PAST.open("a") as log:
        running = {pool.submit(one, job, args): job for job in todo}
        for done in as_completed(running):
            try:
                row = {"key": keys[running[done]], **done.result()}
            except Exception as error:
                print(running[done], "gave no result:", error, flush=True)
                continue
            rows.append(row)
            print(json.dumps(row), file=log, flush=True)
            wrong = [
                f"{want} ({fact['why']})"
                for want, fact in zip(
                    CASES.get(row["case"], {}).get("expect", []), row.get("facts") or []
                )
                if not fact["holds"]
            ]
            print(
                f"{row['model']} {row['case']} {row['seconds']} s, {row['calls']} calls",
                *(f"\n    MISSED {w}" for w in wrong),
                flush=True,
            )
    args.o.write_text("".join(json.dumps(row) + "\n" for row in rows))
    table(rows)


if __name__ == "__main__":
    main()
