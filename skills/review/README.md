# review

![Auto][trigger-auto] ![2,567 tokens][tokens-skill]

*It fixes your agent's work before you see it, and drafts a review you approve on anyone else's PR.*

[All skills](../) | [SKILL.md](SKILL.md)

One reviewer for every diff that crosses your desk, held to the rules in [`coding`](../coding/README.md). What it does depends on whose code it is.

## What happens

| Target                       | Start it with                                                  | Level      | What the agent does                                              | What you get                                        | What leaves your machine         |
| ---------------------------- | -------------------------------------------------------------- | ---------- | ---------------------------------------------------------------- | --------------------------------------------------- | -------------------------------- |
| **Your branch**              | `/review`, or "review my changes"                              | `strict`   | Fixes everything, small nits too, and deletes needless comments  | A short report, and what needs you                  | Nothing                          |
| **Your branch, before a PR** | nothing, the agent does it                                     | `strict`   | The same                                                         | A few lines in the agent's own reply                | The PR that the agent opens      |
| **Your open PR**             | `/review #123`                                                 | `strict`   | The same, on that PR's branch                                    | The same report                                     | The fixes, after your OK         |
| **Someone else's PR**        | `/review #123`, or "review #123"                               | `balanced` | Changes none of their code                                       | A verdict, what blocks, and a draft review          | One review, after your OK        |
| **Comments on your PR**      | "answer the comments", or [`/watch-pr`](../watch-pr/README.md) | `strict`   | Fixes what is right, pushes back once with evidence, or asks you | What needs you, what it pushed back on, and a count | Fixes and replies, after your OK |

Every time, the agent also:

- opens a to-do list first (behavior, design, tests, text and UI, then a check of each finding) and closes each item with proof;
- tries the change for real when the project runs on your machine, a colleague's PR in a separate checkout. Otherwise it uses the CI results and says so;
- ends with what it checked and what it did not;
- stops and asks you when its fixes grow the change, or after three rounds of fixes on your work or your PR's comments.

It never starts a subagent.

## Levels

A level sets how picky the review is. Name one to change the default: `/review loose #123`, or "a loose review of my branch".

|            | Bugs and important rules | Small things that bother every reader | Other nits | Opinions |
| ---------- | ------------------------ | ------------------------------------- | ---------- | -------- |
| `loose`    | ✓                        |                                       |            |          |
| `balanced` | ✓                        | ✓                                     |            |          |
| `strict`   | ✓                        | ✓                                     | ✓          | up to 3  |

On your own work, the level decides what the agent fixes; opinions are only listed. On someone else's PR, it decides what goes in the draft. The report counts what it left out.

## When you are away

| Target              | What the agent does alone                                                                           |
| ------------------- | --------------------------------------------------------------------------------------------------- |
| Your work           | Fixes what the rules decide. Opinions and redesigns wait for you.                                   |
| Someone else's PR   | Writes the draft to a file. It posts only when your request said so.                                |
| Comments on your PR | Pushes fixes and posts replies, unless you used [`/afk`](../afk/README.md). Decisions wait for you. |

For a risky change, run `/review` in a new chat: that agent has not seen how the code was written.

The skill stays out of feedback on a plan or an idea, questions about how code works, and security audits.

## Install

It needs `coding`, `no-ui-slop` (and through it `ui`) for a diff with UI, and `git` and `ai-disclosure` for PRs. Install the [`sheriff` plugin](../../README.md#install) to get them all.

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-2%2C567-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
