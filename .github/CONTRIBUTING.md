# Contributing

This is a personal skills repository, so I may turn a change down. You can always fork.

## Setup

[mise](https://mise.jdx.dev) pins every tool, exposes the tasks, and installs the git hooks.

<details>
<summary><b>First time on this machine: install and activate mise</b></summary>

```bash
brew install mise                                  # or: apt/dnf/pacman install mise, winget install jdx.mise
echo 'eval "$(mise activate zsh)"' >> ~/.zshrc     # bash: mise activate bash >> ~/.bashrc
mise doctor                                        # confirm the install is healthy
```

Other install methods: [installation docs](https://mise.jdx.dev/installing-mise.html).

</details>

```bash
mise run setup   # once per clone and worktree: tools, Python deps and git hooks
```

## Everyday commands

```bash
mise run check          # lint uncommitted changes (add --fix to fix, --all for the whole repo)
mise run test           # the tests
mise tasks              # every task
```

A commit runs the fast checks on staged files, a push runs the slower ones and the tests, and CI runs them all.

## Releases

Every plugin has the same version. A merge to `main` that bumps it tags and publishes one release. There is no release step to run.

1. Bump the version in your PR: `mise run version:check --fix` writes it to every plugin's manifests. The push hook and CI fail when a plugin's shipped files changed without a bump.
2. Merge. CI tags `vX.Y.Z` and writes notes from the merged PRs, grouped by label.
3. No bump, no release. A sticky comment on the PR says which release a merge would cut.
