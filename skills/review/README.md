# review

*It fixes your agent's work before you see it, and drafts a review you approve on anyone else's PR.*

[All skills](../) | [SKILL.md](SKILL.md)

One reviewer for every diff that crosses your desk, held to the rules in [`coding`](../coding/README.md).

## What you get

- **Your own work, cleaned before a PR.** The agent reviews what it wrote and fixes what it finds. It also runs [`no-comments`](../no-comments/README.md), [`no-docs`](../no-docs/README.md),
  [`no-tests`](../no-tests/README.md), and [`no-ui-slop`](../no-ui-slop/README.md) on the diff.
- **Someone else's PR, reviewed for you**: a verdict, what needs your hands, and whether the description matches the code. It posts one review, after your OK.
- **Answers to the comments on your PR.** Per comment: fix it, push back with a reason, or leave it to you. [`watch-pr`](../variants/watch-pr/README.md) uses this while it watches.
- **A bug hunt in fresh context.** When you ask for the review, a subagent that did not write the code hunts bugs while the main agent applies the rules.
- **Comments people can act on.** Each opens with an emoji and a Conventional Comments label, then one paragraph of why. One summary comment carries the verdict; threads link to it.
- **A short report**: the verdict, the steps it ran (`n/N`) with proof, then numbered items for you, with links to every file, PR, and thread it names.

Nothing reaches a person before you OK it, unless the run is unattended and its prompt says to post.

## Use it

| Command              | Does                                                                                    |
| -------------------- | --------------------------------------------------------------------------------------- |
| `/review`            | Reviews your work before a PR, at `strict`. The agent also runs it before it opens one. |
| `/review #123`       | Reviews someone else's PR, at `balanced`.                                               |
| `/review loose #123` | Sets the level: `loose`, `balanced`, or `strict`.                                       |

The level sets which breaches of the `coding` rules it raises:

| Level       | Rules                                                                      | A skip needs                                                    | **review** `loose`                      | `balanced`                        | `strict`                   |
| ----------- | -------------------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------- | --------------------------------- | -------------------------- |
| **Firm**    | `M1`-`M5`, `M17`, `M9`, `V3`, `H1`, `T1`, `T3`, `C0`, and any one-way door | the owner's or a human reviewer's explicit OK; never a yolo run | raised; blocks                          | raised; blocks                    | raised; blocks             |
| **Default** | Design, Tests, `V1`, `V6`                                                  | the owner's OK, or a yolo run                                   | raised; non-blocking (own code: fix it) | raised; blocks in own code        | raised; blocks in own code |
| **Loose**   | Readability, `V2`, `V5`, `H2`, `M16`, comments, docs, human-facing text    | a stated cost                                                   | not raised                              | raised when it costs every reader | raised; blocks in own code |

On someone else's PR, a `C0` breach (a comment that should not be there) is raised and never blocks.

## Install

It needs `coding`, `no-comments`, `no-docs`, `no-tests`, `no-ui-slop` (and through it `ui`), and `git` for PRs. Install the [`sheriff` plugin](../../README.md#install) to get them all.
