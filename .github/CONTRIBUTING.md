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

You also need the [`gh` CLI](https://cli.github.com), logged in. The `pinact` check step uses its token to resolve action tags; without it, that step runs unauthenticated and gets
rate-limited.

```bash
mise trust && mise run setup   # once per clone: tools and git hooks
```

## Everyday commands

```bash
mise run check          # lint uncommitted changes (add --fix to fix, --all for the whole repo)
mise run test           # the tests
mise tasks              # every task
```

A commit runs the fast checks on staged files, a push runs the slower ones and the tests, and CI runs them all.

## Releases

A merge to `main` that bumps a plugin's version tags and publishes it. There is no release step to run.

1. Bump the plugin's manifests in your PR: `mise run version:check --fix` writes the bump. The push hook and CI fail when a plugin's shipped files changed without one.
2. Merge. CI tags the release (`sheriff` tags `vX.Y.Z`, any other plugin `<name>-vX.Y.Z`) and writes notes from the merged PRs, grouped by label.
3. No bump, no release. A sticky comment on the PR says which one a merge would cut.
