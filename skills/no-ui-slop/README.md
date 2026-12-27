# no-ui-slop

![On mention][trigger-mention] ![396 tokens][tokens-skill]

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** say "no ui slop" or `/no-ui-slop` to clean the UI in a diff of the mistakes agents make most.

- It hunts the usual tells first: noise (subtitles that restate headings, intros, helper text that repeats labels, happy talk, a toast for every click), hand-built widgets, mouse-only flows,
  happy-path-only views, generic labels, invented content, and generated-looking visuals. Then it runs the `ui` skill's audit page on the diff.
- When the caller asks for a report only (`review` on someone else's PR), it edits nothing and returns each fix as a finding.
- A diff with no UI changes ends at once.

**Install:** `npx skills add sherifabdlnaby/skills --skill no-ui-slop --skill ui`

[trigger-mention]: https://img.shields.io/badge/on%20mention-0969da?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNNy45IDIwQTkgOSAwIDEgMCA0IDE2LjFMMiAyMloiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-396-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
