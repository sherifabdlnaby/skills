#!/usr/bin/env python3
"""Post-shell hook (Claude, Cursor, and Antigravity PostToolUse + PreInvocation): after a PR
command or a push, it reminds the agent of coding rule H1. It never blocks."""

from __future__ import annotations

import re
import sys

import hooklib

_START = r"(?:^|[;&|(]\s*|\s)"
QUOTED = re.compile(r"'[^']*'|\"[^\"]*\"")
PR = re.compile(
    _START
    + r"gh\s+(?:pr\s+(?:create|ready(?![^;&|]*--undo))|stack\s+(?:submit|link))\b"
)
PUSH = re.compile(
    _START
    + r"(?:git(?:\s+-[cC]\s+\S+|\s+-{1,2}(?![cC]\s)\w[\w-]*(?:=\S+)?)*\s+push|gh\s+stack\s+(?:push|sync))\b"
)

PR_MESSAGE = (
    "Reminder: a PR, a draft too, is human-review-ready. Load the coding and git skills if not loaded. "
    "If coding rule H1 (no-comments, no-docs, then review, on the whole diff) did not run before this, run it now and push the fixes."
)
PUSH_MESSAGE = (
    "Reminder: load the coding and git skills if not loaded. If this push makes the work human-review-ready, "
    "or adds a function, a file, or a command to a PR (a review round too), run coding rule H1 (no-comments, no-docs, then review). "
    "A one-line nit or a rebase does not."
)


def reminder(command: str | None) -> str | None:
    if not command:
        return None
    command = QUOTED.sub("", command)
    if PR.search(command):
        return PR_MESSAGE
    if PUSH.search(command):
        return PUSH_MESSAGE
    return None


def main() -> int:
    data = hooklib.load()
    if data is None:
        return 0
    if hooklib.is_pre_invocation(data):
        hooklib.inject_pending_context(data)
        return 0
    message = reminder(hooklib.command(data))
    if message:
        hooklib.post_context(data, message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
