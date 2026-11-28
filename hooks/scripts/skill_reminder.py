#!/usr/bin/env python3
"""Skill reminder after a push or a PR command.

Wired to the post-shell hook (PostToolUse:Bash / Cursor postToolUse:Shell). After
`gh pr create`, `gh pr ready`, or `gh stack submit` the work is human-review-ready, so
it reminds the agent to run coding rule H1 if it has not; after `git push` it reminds
that a large new diff runs H1 again. A commit gets no reminder. It never blocks and
keeps no state. stdlib only. Exit 0.
"""

from __future__ import annotations

import re
import sys

import hooklib

_START = r"(?:^|[;&|(]\s*|\s)"
PR = re.compile(_START + r"gh\s+(?:pr\s+(?:create|ready)|stack\s+submit)\b")
PUSH = re.compile(
    _START + r"git(?:\s+-[cC]\s+\S+|\s+-{1,2}(?![cC]\s)\w[\w-]*(?:=\S+)?)*\s+push\b"
)

PR_MESSAGE = (
    "Reminder: a PR, a draft too, is human-review-ready. Load the coding and git skills if not loaded. "
    "If coding rule H1 (no-comments, no-docs, then review, on the whole diff) did not run before this, run it now and push the fixes."
)
PUSH_MESSAGE = (
    "Reminder: load the coding and git skills if not loaded. If this push makes the work human-review-ready, "
    "or adds a large new diff to a PR, run coding rule H1 (no-comments, no-docs, then review). A small fix does not."
)


def reminder(command: str | None) -> str | None:
    if not command:
        return None
    if PR.search(command):
        return PR_MESSAGE
    if PUSH.search(command):
        return PUSH_MESSAGE
    return None


def main() -> int:
    data = hooklib.load()
    message = reminder(hooklib.command(data)) if data is not None else None
    if message:
        hooklib.post_context(data, message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
