#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.1"]
# ///
"""Run the capture commands that agents wrote in earlier eval runs again, on the screenshots that they took, with the script of today and without a model.

It finds a command that worked before and fails now, and how long each kind of command takes. It costs nothing, so run it after every change.
"""

import argparse
import json
import re
import shlex
import statistics
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from run import HERE, PAST, PICTURE

SCRIPT = HERE.parents[1] / "skills" / "capture" / "scripts" / "capture.py"
MAKES = ("shot", "change", "film", "compare")


def commands(shell: str) -> list[list[str]]:
    """The calls of the script in one shell command, as arguments. A call that the shell builds itself (a loop, a function) is left out."""
    shell = shell.replace("\\\n", " ")
    for name, value in re.findall(r"(\w+)=(\S*capture\.py)\b", shell):
        shell = shell.replace(f"${name}", value)
    for name, value in re.findall(r"""(?:^|[;&\s])(\w+)=["']?(/[^"';\s]+)""", shell):
        shell = re.sub(rf"\$(?:{name}\b|\{{{name}\}})", lambda _, v=value: v, shell)
    pieces = re.findall(r"capture\.py[\"']? +([^\n]*)", shell)
    for given, lines in re.findall(
        r"capture\.py[\"']? +batch ([^\n]*)<<[^\n]*\n(.*?)\n[A-Z]+(?=\n|$)", shell, re.S
    ):
        shared = " ".join(re.findall(r"--(?:style|sheet) \S+", given))
        pieces += [
            line if "--bare" in line else f"{line} {shared}"
            for line in lines.splitlines()
        ]
    calls = [shlex_split(before_the_end(p)) for p in pieces if "$" not in p]
    return [words for words in calls if words and words[0] in MAKES]


def shlex_split(piece: str) -> list[str]:
    try:
        return shlex.split(piece)
    except ValueError:
        return []


def before_the_end(piece: str) -> str:
    """The first command of a line, up to a ; a pipe or a redirect outside of quotes."""
    quote = ""
    for at, letter in enumerate(piece):
        if quote:
            quote = "" if letter == quote else quote
        elif letter in "\"'":
            quote = letter
        elif letter in ";|<>" or piece[at : at + 2] == "&&":
            return re.sub(r" \d$", "", piece[:at])
    return piece


def recorded(row: dict) -> list[tuple[list[str], bool]]:
    trace = Path(row["work"]) / "trace.jsonl"
    if not trace.exists():
        return []
    lines = [json.loads(x) for x in trace.read_text().splitlines() if x[:1] == "{"]
    failed = {
        part["tool_use_id"]
        for line in lines
        for part in (line.get("message") or {}).get("content") or []
        if isinstance(part, dict)
        and part.get("type") == "tool_result"
        and "error:" in json.dumps(part.get("content"))
    }
    uses = [
        part
        for line in lines
        for part in (line.get("message") or {}).get("content") or []
        if isinstance(part, dict) and part.get("type") == "tool_use"
    ]
    return [
        (words, use["id"] not in failed)
        for use in uses
        for words in commands(str(use["input"].get("command", "")))
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--script", type=Path, default=SCRIPT)
    parser.add_argument("-j", type=int, default=6)
    parser.add_argument("--last", type=int, default=120, help="how many earlier runs")
    args = parser.parse_args()
    rows = [json.loads(line) for line in PAST.read_text().splitlines()][-args.last :]
    jobs, seen = [], set()
    with tempfile.TemporaryDirectory() as folder:
        here = Path(folder)
        for row in rows:
            for words, worked in recorded(row):
                work = Path(row["work"])
                shots = [i for i, w in enumerate(words) if Path(w).suffix in PICTURE and i and not words[i - 1].startswith("-")]  # fmt: skip
                words = [
                    str(work / w) if i in shots else w for i, w in enumerate(words)
                ]
                if tuple(words) in seen or not shots or not all(Path(words[i]).is_file() for i in shots):  # fmt: skip
                    continue
                seen.add(tuple(words))
                jobs.append((row["case"], work, words, worked))

        def again(job: tuple) -> dict:
            case, work, words, worked = job
            index = jobs.index(job)
            out = next((i for i, w in enumerate(words) if w in ("-o", "--out")), None)
            if out is None:
                return {"case": case, "skip": True}
            words = list(words)
            words[out + 1] = str(here / f"{index}{Path(words[out + 1]).suffix}")
            if "--look" in words:
                at = words.index("--look")
                del words[at : at + 2]
            since = time.monotonic()
            done = subprocess.run(["uv", "run", "-q", args.script, *words], cwd=work, capture_output=True, text=True, check=False)  # fmt: skip
            said = done.stdout + done.stderr
            return {
                "case": case,
                "kind": words[0],
                "words": words,
                "worked": worked,
                "works": done.returncode == 0,
                "seconds": time.monotonic() - since,
                "said": said,
            }

        with ThreadPoolExecutor(args.j) as pool:
            done = [r for r in pool.map(again, jobs) if not r.get("skip")]
    for r in done:
        if r["worked"] and not r["works"]:
            print(f"BROKE {r['case']}: {shlex.join(r['words'])}\n    {r['said'].strip()[-300:]}")  # fmt: skip
    for r in done:
        if not r["works"] and not r["worked"]:
            print(f"still fails {r['case']}: {r['said'].strip()[:170]}")
    for kind in MAKES:
        times = [r["seconds"] for r in done if r["kind"] == kind and r["works"]]
        warned = sum("warning:" in r["said"] for r in done if r["kind"] == kind)
        if times:
            print(f"{kind:8} {len(times):4} work  {statistics.median(times):5.1f} s median  {max(times):5.1f} s worst  {warned} with a warning")  # fmt: skip
    print(f"{sum(r['works'] and not r['worked'] for r in done)} failed before and work now")  # fmt: skip


if __name__ == "__main__":
    main()
