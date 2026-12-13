# review

[All skills](../) | [SKILL.md](SKILL.md)

**Use:**

- `/review` on your own work before a PR. The agent reviews what it wrote and fixes what it finds.
- `/review #123` on someone else's PR: a verdict, what needs your hands, whether the description matches the code, then one review it posts once you OK it.
- On the comments on your PR: per comment, fix it, push back, or leave it to you. [`watch-pr`](../variants/watch-pr/README.md) uses this too.

Add a level: `/review loose #123`. The rules live in [`coding`](../coding/README.md); the level sets which breaches to raise. Defaults: `strict` on your work, `balanced` otherwise.

| Level       | Rules                                                                      | A skip needs                                                    | **review** `loose`                      | `balanced`                        | `strict`                   |
| ----------- | -------------------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------- | --------------------------------- | -------------------------- |
| **Firm**    | `M1`-`M5`, `M17`, `M9`, `V3`, `H1`, `T1`, `T3`, `C0`, and any one-way door | the owner's or a human reviewer's explicit OK; never a yolo run | raised; blocks                          | raised; blocks                    | raised; blocks             |
| **Default** | Design, Tests, `V1`, `V6`                                                  | the owner's OK, or a yolo run                                   | raised; non-blocking (own code: fix it) | raised; blocks in own code        | raised; blocks in own code |
| **Loose**   | Readability, `V2`, `V5`, `H2`, `M16`, comments, docs, human-facing text    | a stated cost                                                   | not raised                              | raised when it costs every reader | raised; blocks in own code |

On someone else's PR, a `C0` breach is raised and never blocks.

- When you ask for a review, a fresh-context subagent hunts bugs while the main agent applies the rules. Before a PR opens without your ask, the main agent does it all alone.
- Each comment it posts opens with an emoji and a Conventional Comments label, then a one-paragraph why. One summary comment carries the verdict; threads link to it.
- Each use ends with a short report: the verdict, the steps it ran (`n/N`) with proof, then numbered items for you, with links to every file, PR, and thread it names.
- Nothing reaches a person before you OK it, unless the run is unattended and its prompt says to post.

Needs: `coding`, `no-comments`, `no-docs`, `no-tests`, `no-ui-slop` (and through it `ui`), and `git` for PRs.
