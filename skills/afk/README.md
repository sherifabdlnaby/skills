# afk

![On mention][trigger-mention] ![527 tokens][tokens-skill]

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

[trigger-mention]: https://img.shields.io/badge/on%20mention-0969da?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNNy45IDIwQTkgOSAwIDEgMCA0IDE2LjFMMiAyMloiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-527-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
