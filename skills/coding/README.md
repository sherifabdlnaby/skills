# Coding

[All skills](../)

This skill keeps code and documentation maintainable after the immediate task is forgotten. It prevents chat-specific solutions, premature abstractions, and comments that become misleading as the
project changes.

[Read the canonical skill instructions.](SKILL.md)

## How it works

Rules are grouped by what a breach costs after merge, and that cost sets how firm each one is and how [`review`](../review/README.md) treats a breach at each of its levels:

| Level       | Rules                                                                      | A skip needs                                                    | **review** `loose`                      | `balanced`                        | `strict`                   |
| ----------- | -------------------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------- | --------------------------------- | -------------------------- |
| **Firm**    | `M1`-`M5`, `M17`, `M9`, `V3`, `H1`, `T1`, `T3`, `C0`, and any one-way door | the owner's or a human reviewer's explicit OK; never a yolo run | raised; blocks                          | raised; blocks                    | raised; blocks             |
| **Default** | Design, Tests, `V1`, `V6`                                                  | the owner's OK, or a yolo run                                   | raised; non-blocking (own code: fix it) | raised; blocks in own code        | raised; blocks in own code |
| **Loose**   | Readability, `V2`, `V5`, `H2`, `M16`, comments, docs, human-facing text    | a stated cost                                                   | not raised                              | raised when it costs every reader | raised; blocks in own code |

On someone else's PR, a `C0` breach is raised at every level and never blocks.

The rules: take the simple, idiomatic path and the smallest diff, ask before adding code for unlikely edge cases, keep one source of truth, separate concerns, tolerate limited duplication until the
shared concept is clear, and make established extension points easy to extend. Opportunistic cleanup stays separate from feature work so each change remains reviewable. State changes converge safely
on rerun, and validation sits at system boundaries.

Debugging fixes the first place the system went wrong, not where the symptom showed, and work counts as done only when the real artifact shows it. For a repeated correction, the agent suggests a
check. While working, the agent runs the tests of the code it changes and of its callers, and the repo's commit and push hooks run the linters and the rest of the suite. Before the owner gets the work
to review, a draft PR included, the main agent makes one pass for comments, docs, and review; the review subagents run only when you ask for a review (`/review`, or in your own words). Tests check
what callers can observe, so they fail when behavior breaks and survive a refactor.

Comments, docs, and human-facing text share the Writing for the stranger rules: write for a reader who knows the project but not the conversation that produced the change, and describe the steady
state. Human-facing text (UI, README, CLI help, release notes, user guides) uses the product's words, says what to do on an error, and hides what its layer hides. Explanations are reserved for facts
the code cannot show, such as a workaround's cause, a deliberate limit and its threshold, or the event that ends a TODO. Lists that can drift are replaced by the rule that defines the set.

## Use

The skill is intended to load for any task that changes code or documentation. It can also be requested explicitly when reviewing a proposed implementation, refactor, comment, or document against
these conventions.

The comment keep list and the principles draw on [pstack](https://github.com/cursor/plugins/tree/main/pstack) by [poteto](https://github.com/poteto) (Lauren Tan), and on the comment and docs rules in
[t3code](https://github.com/pingdotgg/t3code).

Works with: [`no-comments`](../no-comments/README.md) and [`no-docs`](../no-docs/README.md), which enforce these rules on a diff, and [`review`](../review/README.md), which cites them by ID.
