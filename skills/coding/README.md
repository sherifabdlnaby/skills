# coding

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself before any code, test, comment, or doc the agent writes or changes, even a one-line fix.

- **Code:** the simple, idiomatic path and the smallest diff. No extra code for an unlikely edge case without your OK.
- **Tests:** they check what a caller can see, so they fail when behavior breaks and survive a refactor.
- **Comments and docs:** only what the code cannot say, written for a reader who was not in the chat.
- **Before you review it** (a PR opens, a draft too): the agent runs [`no-comments`](../no-comments/README.md), [`no-docs`](../no-docs/README.md), then [`review`](../review/README.md) on
  the whole diff.

Each rule has an ID (`M1`, `T2`) and a level. The level says who can approve a skip, and how [`review`](../review/README.md) raises a breach:

| Level       | Rules                                                                      | A skip needs                                                    | **review** `loose`                      | `balanced`                        | `strict`                   |
| ----------- | -------------------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------- | --------------------------------- | -------------------------- |
| **Firm**    | `M1`-`M5`, `M17`, `M9`, `V3`, `H1`, `T1`, `T3`, `C0`, and any one-way door | the owner's or a human reviewer's explicit OK; never a yolo run | raised; blocks                          | raised; blocks                    | raised; blocks             |
| **Default** | Design, Tests, `V1`, `V6`                                                  | the owner's OK, or a yolo run                                   | raised; non-blocking (own code: fix it) | raised; blocks in own code        | raised; blocks in own code |
| **Loose**   | Readability, `V2`, `V5`, `H2`, `M16`, comments, docs, human-facing text    | a stated cost                                                   | not raised                              | raised when it costs every reader | raised; blocks in own code |

Draws on [pstack](https://github.com/cursor/plugins/tree/main/pstack) by [poteto](https://github.com/poteto) (Lauren Tan) and the comment and docs rules in
[t3code](https://github.com/pingdotgg/t3code).
