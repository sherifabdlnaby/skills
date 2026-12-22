# afk

*Leave, and the agent keeps working. Come back to what it did and what waits on you.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **Work that goes on without you.** A question it would have asked gets the most reversible sensible answer, written down.
- **A ceiling it does not cross.** It edits, commits, and pushes its branch. It does not delete data, deploy or publish, force-push a shared branch, or reply to people.
- **Hard calls parked for you.** It parks each one with its pick and moves on to the next piece of work.
- **A summary when you return.** It says what it did and the calls it made, what it could not check, what waits on you, what to look at first, and how to try the result.

## Use it

`/afk` before you leave. Pick a variant to move the ceiling:

| Command                                             | Use it when                                                                 |
| --------------------------------------------------- | --------------------------------------------------------------------------- |
| [`/afk-careful`](../variants/afk-careful/README.md) | A wrong call costs more than unfinished work.                               |
| [`/afk-yolo`](../variants/afk-yolo/README.md)       | You want the most progress: it also answers review comments and watches CI. |
| [`/afk-soon`](../variants/afk-soon/README.md)       | You leave soon and can answer a few questions first.                        |

## Install

```bash
npx skills add sherifabdlnaby/skills --skill afk
```

Add `--skill afk-careful`, `--skill afk-yolo`, or `--skill afk-soon` for a variant.
