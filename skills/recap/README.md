# recap

![On mention][trigger-mention] ![673 tokens][tokens-skill]

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** say "catch me up", or type `/recap`, when you come back to a chat where agents ran, CI finished, or PRs moved.

- Your goal in one line, then a short catch-up that starts at the last thing you knew. A quick steer you sent in between does not count as having read the updates before it.
- One line per branch or PR on where it stands against the trunk: how far behind, in conflict, or already merged.
- Then each decision that waits on you, with the agent's pick, the evidence, and the risk.
- It changes nothing, and it does not rebase.

To check where a chat stands without the story of what happened, use [`/so-far`](../so-far/README.md).

**Install:** `npx skills add sherifabdlnaby/skills --skill recap`. For visuals it uses [`show-me`](https://github.com/humanlayer/skills/tree/HEAD/plugins/show-me/skills/show-me), which the
[`sheriff` plugin](../../README.md#install) includes.

**Modified** from `ketchup` in [cursor/plugins](https://github.com/cursor/plugins), cut down and without its dependencies on other skills. Starting at the last thing you knew comes from `im-back` in
[altryne/vstack](https://github.com/altryne/vstack), and the look at the trunk from `catch-up` in [t3dotgg/tstack](https://github.com/t3dotgg/tstack).

[trigger-mention]: https://img.shields.io/badge/on%20mention-0969da?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNNy45IDIwQTkgOSAwIDEgMCA0IDE2LjFMMiAyMloiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-673-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
