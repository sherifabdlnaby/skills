# git

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself for git and GitHub work: commits, branches, PRs, rebases, review replies, watching a PR.

- **Commits** are milestones, built from a staged set the agent read. A failing hook gets fixed, never skipped.
- **PRs** open as drafts, with a short title and a body that starts with the point. Every post carries the [`ai-disclosure`](../ai-disclosure/README.md) line.
- **Rebases** keep a recovery point and check the result before `--force-with-lease`. Never a plain force-push.
- **Review replies** go in the thread, one round in one call. [`review`](../review/README.md) decides what they say.

Works with the vendored `gh-stack` skill for stacked PRs. [`watch-pr`](../variants/watch-pr/README.md) builds on it.
