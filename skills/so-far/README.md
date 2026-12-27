# so-far

![On mention][trigger-mention] ![368 tokens][tokens-skill]

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** say "so far" ("what's the goal so far?"), say "in your own words", or type `/so-far`, when you lost track of a long session or want to check that the agent understood you.

- The agent says where the chat stands in five short lists: the goal, what is decided, the approach, what is open, and what is deferred.
- It marks the decisions it took without you, and gives its pick for each open one.
- A narrow ask gets a narrow answer: "decisions so far?" returns the decisions alone.
- It tells no story of what happened, changes nothing, and ends without a question.

To catch up on what happened while you were away, use [`/recap`](../recap/README.md).

**Install:** `npx skills add sherifabdlnaby/skills --skill so-far`

**Modified** from `in-your-own-words` in [cursor/plugins](https://github.com/cursor/plugins), which restates the goal alone.

[trigger-mention]: https://img.shields.io/badge/on%20mention-0969da?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNNy45IDIwQTkgOSAwIDEgMCA0IDE2LjFMMiAyMloiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-368-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
