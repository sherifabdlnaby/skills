# git

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself for git and GitHub work: commits, branches, PRs, rebases, review replies, watching a PR.

- Each commit is a milestone, staged file by file. The agent fixes a failing hook instead of skipping it.
- PRs open as drafts, with a short title and a body that starts with the point. Every post carries the [`ai-disclosure`](../ai-disclosure/README.md) line.
- A rebase keeps a recovery point, and the agent checks the result before it pushes with `--force-with-lease`, never a plain force-push.
- Review replies go in the thread, one round in one call. [`review`](../review/README.md) decides what they say.

Works with the vendored `gh-stack` skill for stacked PRs. [`watch-pr`](../variants/watch-pr/README.md) builds on it.
