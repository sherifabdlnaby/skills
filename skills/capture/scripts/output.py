import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class Fail(Exception):
    pass


def kb(path: Path) -> float:
    return path.stat().st_size / 1024


def warn(text: str) -> None:
    print(f"warning: {text}")


def tell(notes: list[str]) -> None:
    for text in dict.fromkeys(notes):
        print(f"note: {text}")


@contextmanager
def writing(out: Path) -> Iterator[Path]:
    """A path beside `out` that becomes `out` when all went well, and leaves nothing behind when not."""
    tmp = out.with_name(f"{out.stem}.{os.getpid()}.tmp{out.suffix}")
    try:
        yield tmp
        os.replace(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
