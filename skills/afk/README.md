# afk

*Leave, and the agent keeps working. Come back to what it did and what waits on you.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **Work that goes on without you.** A question it would have asked gets the most reversible sensible answer, written down.
- **A ceiling it does not cross.** It edits, commits, and pushes its branch. It does not delete data, deploy or publish, force-push a shared branch, or reply to people.
- **Hard calls parked for you**, each with its pick, while it moves on to the next piece of work.
- **A summary when you return**: what it did and the calls it made, what waits on you, what to look at first, and how to try the result.

## Use it

Say "I'm afk", or type `/afk`, before you leave. Add a mode to change how it works:

| Command                     | Use it when                                                                                                                           |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `/afk careful`              | A wrong call costs more than unfinished work. It does only the work with one obvious answer, and the rest waits for you.              |
| `/afk yolo`                 | You want the most progress. It also answers review comments and watches the PR until CI is green.                                     |
| `/afk soon [max questions]` | You leave soon and can answer a few questions first, up to 5 unless you give a number. Add `careful` or `yolo` for when you are gone. |

## Install

```bash
npx skills add sherifabdlnaby/skills --skill afk
```
