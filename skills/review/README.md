# review

[All skills](../)

[Canonical skill instructions](SKILL.md)

One review skill, and the job is picked from what you point it at:

- **Your own work** (`/review`): before handoff, the agent that wrote the code reviews it and fixes what it finds.
- **Someone else's PR** (`/review #123`): a suggested verdict first, then failing CI and what to check by hand, a tour of the change, and the findings drafted as Conventional Comments, posted as one
  review once you OK it (unattended runs post on their own).
- **Comments on your PR**: it decides per comment whether to fix it, push back, or leave a decision to you, then the `git` skill posts the replies. `watch-pr` uses it too.

The rules are not here. They live in [`coding`](../coding/README.md), so a rule you add there applies to every review the same day. This skill only sets how strict to be:

- **`loose`, `balanced`, `strict`** (`/review loose #123`). Every rule applies at every level; the level sets how much a breach must cost before it is raised. A rename an agent can sweep later is
  cheap. Persisted state, migrations, and anything released that others depend on are costly.
- **Defaults:** `strict` on your own work, `balanced` on others' PRs and on comments left on yours.
- An opinion that no rule covers is marked as one, raised only at `strict`, and never blocks.
- Every report starts with the verdict and the blocking findings, and points to the draft or the commits for the rest.

Bugs get their own reader: a subagent with a fresh context sees only the task and the diff and focuses on wrong behavior while the main agent applies `coding`. Your own work
and others' PRs get it at every level; replies do not. It also runs [`no-comments`](../no-comments/README.md) and [`no-docs`](../no-docs/README.md) at every level; `no-comments` starts its
comment-sicko subagent only at `strict`. A reviewer that did not write the code gets findings from them, never edits.

Needs: `coding`, `no-comments`, `no-docs`, and `git` for the PR jobs. Other skills can call it, because it is model-invocable.
