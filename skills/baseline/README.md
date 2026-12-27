# baseline

![Auto][trigger-auto] ![980 tokens][tokens-skill]

*How the agent talks to you and works for you, in every session.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **Replies you can skim**: the point first, short bullets, a table for a comparison, and a heading with one emoji per topic.
- **Links on everything the agent names**: a file, a PR, a commit, or a doc is a link on its own words.
- **Answers that fit the question.** A confirmation gets one line. When you quote parts of a reply, each answer opens with what you asked and carries one point.
- **No push**: the agent answers and stops, with no plan or summary you did not ask for.
- **A question stays a question**: the agent answers it and changes nothing because of it, until you say go.
- **A thread worth reading later**: findings and finished parts, not a play-by-play, sent where the harness shows them to you.
- **Sherif's taste for work**: simple designs, small diffs, and the [`coding`](../coding/README.md), [`git`](../git/README.md) and [`review`](../review/README.md) skills at the right moments.

It is written in the first person and holds one person's preferences. Fork it and make it yours.

## Use it

It loads itself before the first reply of a session. To make that certain, put one line in your global agent instructions (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`):

```markdown
Load the **baseline** skill before your first reply in every session.
```

## Install

```bash
npx skills add sherifabdlnaby/skills --skill baseline
```

It names [`ask-me`](../ask-me/README.md), [`coding`](../coding/README.md), [`git`](../git/README.md), [`review`](../review/README.md) and
[`ai-disclosure`](../ai-disclosure/README.md), which the [`sheriff` plugin](../../README.md#install) includes.

"Findings, not a play-by-play" comes from `spare-me` in [altryne/vstack](https://github.com/altryne/vstack).

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-980-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
