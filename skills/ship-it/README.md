# ship-it

![Manual][trigger-manual] ![323 tokens][tokens-skill]

*Type `/ship-it`, and the work ends as a merged PR.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **Everything [`/pack-it`](../pack-it/README.md) does**, to a PR that passed its gate.
- **Then the merge**, of the exact commit that passed the gate, with the repo's usual merge method. The agent never bypasses a branch rule or a required check.
- **A stop where a person must approve.** In a repo that requires an approval, the agent marks the PR ready, says who can approve, and stops.
- **A clear end**: the report closes with **🚢 Shipped 🎉** and a small summary, once the PR is merged.

## Use it

Type `/ship-it`, with a PR number or URL to ship that PR. Only the typed command starts it: the words "ship it" in a message do nothing, because this is the one skill that merges.

## Install

It needs [`pack-it`](../pack-it/README.md) and the skills that one needs, so install the [`sheriff` plugin](../../README.md#install).

**Modified** from `full-send` in **Theo**'s [t3dotgg/tstack](https://github.com/t3dotgg/tstack) (MIT). Our version runs on this repo's own skills.

[trigger-manual]: https://img.shields.io/badge/manual-6e7781?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cmVjdCB3aWR0aD0iMTgiIGhlaWdodD0iMTgiIHg9IjMiIHk9IjMiIHJ4PSIyIi8%2BPGxpbmUgeDE9IjkiIHgyPSIxNSIgeTE9IjE1IiB5Mj0iOSIvPjwvc3ZnPg%3D%3D
[tokens-skill]: https://img.shields.io/badge/tokens-323-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
