import os
from pathlib import Path


class Fail(Exception):
    """A problem that the person can fix. The text says how."""


def kb(path: Path) -> float:
    return path.stat().st_size / 1024


def warn(text: str) -> None:
    print(f"warning: {text}")


def staging(out: Path) -> Path:
    return out.with_name(f"{out.stem}.{os.getpid()}.tmp{out.suffix}")
