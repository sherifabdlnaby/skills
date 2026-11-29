# review

[All skills](../)

[Canonical skill instructions](SKILL.md)

One review skill. What you ask for picks the job:

- **Your own work** (`/review`): before the work is human-review-ready (a PR opens, a draft too), the agent that wrote the code reviews it and fixes what it finds.
- **Someone else's PR** (`/review #123`): a verdict first, then what needs your hands, the PR's description rewritten in our PR-body shape with what the author left out marked, and the findings as
  Conventional Comments. It posts one review once you OK it.
- **Comments on your PR**: per comment, fix it, push back, or leave the decision to you; the `git` skill posts the replies. `watch-pr` uses it too.

The rules are not here. They live in [`coding`](../coding/README.md), so a rule you add there applies to every review the same day. This skill only sets how strict to be:

- **`loose`, `balanced`, `strict`** (`/review loose #123`): every rule applies at every level; `coding` marks each rule firm, default, or loose, and the level sets which of those breaches to raise.
  Defaults: `strict` on your own work, `balanced` on others' PRs and on replies.

| Rule level (`coding`) | Rules                                                                      | A skip needs                       | `/review loose`                  | `/review balanced`                  | `/review strict`                  |
| --------------------- | -------------------------------------------------------------------------- | ---------------------------------- | -------------------------------- | ----------------------------------- | --------------------------------- |
| **Firm**              | behavior and contracts, any one-way door, and `M9`, `H1`, `T1`, `T3`, `C0` | a human reviewer's approval        | reported, blocks                 | reported, blocks                    | reported, blocks                  |
| **Default**           | design, tests                                                              | the user's approval, or a yolo run | reported; fixed in your own code | reported; blocks in your own code   | reported; blocks in your own code |
| **Loose**             | readability, comments, docs, human-facing text                             | a stated cost                      | not reported                     | reported when it costs every reader | reported; blocks in your own code |

A reason the author wrote down does not clear a breach; only the approval in the "A skip needs" column does.

- An opinion that no rule covers is raised only at `strict`, and never blocks.

Your own work and others' PRs also get a fresh-context subagent that hunts bugs while the main agent applies `coding`, plus [`no-comments`](../no-comments/README.md) and
[`no-docs`](../no-docs/README.md) at every level (comment-sicko only at `strict`). A reviewer that did not write the code reports findings and makes no edits.

Every comment it posts opens with one emoji and a Conventional Comments label, then a one-paragraph why. One summary comment carries the verdict, the big picture, and any finding that repeats;
the threads link to it rather than repeat it.

In an attended run, nothing reaches a person before you vouch for it. Unattended runs post replies on your PR, and a review on someone else's PR only when the run's prompt says to post.

Needs: `coding`, `no-comments`, `no-docs`, and `git` for the PR jobs. Other skills can call it, because it is model-invocable.
