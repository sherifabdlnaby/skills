# no-docs

![Auto][trigger-auto] ![1,078 tokens][tokens-skill]

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself when the agent writes docs or user-facing text. Say "no docs" or `/no-docs` to cut the changed docs and human-facing text in a diff down to what their reader needs.

- It reads each changed line as its reader would, cuts what that reader takes for granted, what belongs elsewhere, and history, and rewrites stale text in place.
- The rules live in [`coding`](../coding/README.md): no dashes, sentence-case headings, plain words.
- When the caller asks for a report only, it edits nothing and returns each change as a finding.

**Install:** `npx skills add sherifabdlnaby/skills --skill no-docs --skill coding`

**Distilled** from the prose rules in [pstack](https://github.com/cursor/plugins/tree/main/pstack)'s `unslop` skill by [poteto](https://github.com/poteto) (Lauren Tan): our own text, with
parentheses and colons allowed.

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-1%2C078-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
