# baseline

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
