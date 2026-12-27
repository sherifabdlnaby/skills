# recap

![Manual][trigger-manual] ![490 tokens][tokens-skill]

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** `/recap` when you come back to a chat where agents ran, CI finished, or PRs moved.

- Your goal in one line, then a short catch-up of what changed since your last message.
- Then each decision that waits on you, with the agent's pick, the evidence, and the risk.
- It changes nothing.

`/recap goals` only restates your goals and problem in the agent's words, so you can check it understood.

**Install:** `npx skills add sherifabdlnaby/skills --skill recap`. For visuals it uses [`show-me`](https://github.com/humanlayer/skills/tree/HEAD/plugins/show-me/skills/show-me), which the
[`sheriff` plugin](../../README.md#install) includes.

**Modified** from `ketchup` and `in-your-own-words` in [cursor/plugins](https://github.com/cursor/plugins), cut down and without their dependencies on other skills.

[trigger-manual]: https://img.shields.io/badge/manual-6e7781?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cmVjdCB3aWR0aD0iMTgiIGhlaWdodD0iMTgiIHg9IjMiIHk9IjMiIHJ4PSIyIi8%2BPGxpbmUgeDE9IjkiIHgyPSIxNSIgeTE9IjE1IiB5Mj0iOSIvPjwvc3ZnPg%3D%3D
[tokens-skill]: https://img.shields.io/badge/tokens-490-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
