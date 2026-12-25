# watch-pr-ci

[All skills](../../) | [SKILL.md](SKILL.md)

**Use:** `/watch-pr-ci [PR] [duration]`, or say "watch pr ci", to watch only a PR's CI.

Like [`/watch-pr`](../watch-pr/README.md), but reviews and comments do not wake it. It fixes and pushes a red check or a merge conflict, and the watch ends when every check is green and the PR has no
conflict.

**Install:** it builds on [`watch-pr`](../watch-pr/README.md), so install the [`sheriff` plugin](../../../README.md#install).
