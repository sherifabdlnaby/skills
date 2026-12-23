# review

*It fixes your agent's work before you see it, and drafts a review you approve on anyone else's PR.*

[All skills](../) | [SKILL.md](SKILL.md)

One reviewer for every diff that crosses your desk, held to the rules in [`coding`](../coding/README.md).

## What you get

- **Your own work, cleaned before a PR.** The agent reviews your branch and fixes what it finds, without asking about each fix. A full review also runs
  [`no-comments`](../no-comments/README.md), [`no-docs`](../no-docs/README.md), [`no-tests`](../no-tests/README.md), and [`no-ui-slop`](../no-ui-slop/README.md) on the diff.
- **Someone else's PR, reviewed for you**: a verdict, what needs your hands, and whether the description matches the code. It posts one review, after your OK.
- **Answers to the comments on your PR.** Per comment: fix it, push back with a reason, or leave it to you. [`watch-pr`](../variants/watch-pr/README.md) uses this while it watches.
- **A second reader in fresh context.** When you type `/review`, a subagent that did not write the code looks for bugs and breaches of the firm rules while the main agent does its own passes.
- **Steps you can follow.** The agent keeps a to-do list, in whatever your harness has for it, and closes each step with proof of the work.
- **Comments people can act on.** Each opens with an emoji and a Conventional Comments label, then one paragraph of why. One summary comment carries the verdict.
- **A short report**: the verdict, numbered items for you, one line on what it checked, and what it did not check. The small findings on someone else's PR wait in the draft file.

Nothing reaches a person before you OK it, unless the run is unattended and its prompt says to post.

## Use it

| You                                          | You get                                                                                            |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| type `/review`, or `/review #123`            | **A full review**: a pass each for behavior, design, tests, and text, and the second reader.       |
| say "review my changes" or "review #123"     | **A quick review**: one pass, no subagents. The agent also runs it by itself before it opens a PR. |
| ask to answer the review comments on your PR | A decision and a reply for each comment.                                                           |

Asking in words for a full or deep review works like `/review`. Name a level to set how picky the report is, as in `/review loose #123` or "a loose review of #123":

| Level           | The report holds                                                              |
| --------------- | ----------------------------------------------------------------------------- |
| `loose`         | Bugs, and breaches of the rules that matter most. Few nits for a colleague.   |
| `balanced`      | Also small breaches that cost every reader.                                   |
| `strict`        | Every breach, and the agent's opinions.                                       |
| none            | Every breach and likely problem.                                              |

On your own branch, the agent fixes every breach it finds at any level.

The skill stays out of feedback on a plan or an idea, questions about how code works, and security audits.

## Install

It needs `coding`, `no-comments`, `no-docs`, `no-tests`, `no-ui-slop` (and through it `ui`), and `git` for PRs. Install the [`sheriff` plugin](../../README.md#install) to get them all.
