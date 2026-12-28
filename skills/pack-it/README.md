# pack-it

![On mention][trigger-mention] ![547 tokens][tokens-skill]

*Say "pack it", and come back to a draft PR that is reviewed, green, and ready for your merge.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **The whole way to a PR, without you.** The agent finishes the change, proves it, reviews its own diff, opens a draft PR, fixes red checks and conflicts, and answers the review bots.
- **A PR that stays a draft.** The agent marks it ready only for the few seconds the review bots need to start. It never merges.
- **A gate before it stops**: every change proven, the required checks green, the bot reviews answered, nobody asking for changes, and the branch current with the trunk.
- **No questions on the way.** The agent takes the option that is easiest to undo and lists each call. It asks only when it is blocked.
- **A short report**: the PR, what needs you, what it decided for you, and the gate. It ends with **📦 Packed ✅** and a small summary, and only when the PR is ready.

## Use it

Say "pack it", or type `/pack-it`, when the thinking is done. Add a PR number or URL to pack that PR.

[`/ship-it`](../ship-it/README.md) does the same run and then merges.

## Install

It needs [`coding`](../coding/README.md), [`git`](../git/README.md), [`review`](../review/README.md) and [`watch-pr`](../watch-pr/README.md), so install the
[`sheriff` plugin](../../README.md#install).

**Modified** from `full-stop` in **Theo**'s [t3dotgg/tstack](https://github.com/t3dotgg/tstack) (MIT). Our version runs on this repo's own skills, and keeps the PR a draft.

[trigger-mention]: https://img.shields.io/badge/on%20mention-0969da?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNNy45IDIwQTkgOSAwIDEgMCA0IDE2LjFMMiAyMloiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-547-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
