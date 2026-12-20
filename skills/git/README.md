# git

*Clean commits, draft PRs, and rebases that lose nothing, the same way every time.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **Commits you can read later.** Each commit is a step that passes its tests, staged file by file, with a conventional message. A refactor gets its own commit. A failing hook gets fixed, not
  skipped.
- **Branches, never the trunk.** New work starts on a branch off a fresh trunk, unless you say otherwise.
- **PRs that open as drafts**, with a short title and a body that starts with the point. Every post carries the [`ai-disclosure`](../ai-disclosure/README.md) line.
- **Rebases that lose nothing.** It keeps a recovery point before it resolves a conflict, checks the result with `git range-diff`, and pushes with `--force-with-lease`, never a plain force-push.
- **Stacked PRs only where they help**: at a real shipping or conflict boundary, two or three deep, built with the vendored `gh-stack` skill.
- **Review replies in the thread**, a whole round in one call. [`review`](../review/README.md) decides what they say.
- **A stuck check handled with care.** It reads the branch rules first, so a push does not throw away approvals you already have.

## Use it

Nothing to type. It loads itself for git and GitHub work. [`watch-pr`](../variants/watch-pr/README.md) builds on it to watch a PR until it is green.

## Install

It needs [`ai-disclosure`](../ai-disclosure/README.md) and [`review`](../review/README.md), and `review` needs more, so install the [`sheriff` plugin](../../README.md#install).
