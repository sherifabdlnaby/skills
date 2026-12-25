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

A commit runs the fast checks on staged files, a push runs the slower ones and the tests, and CI runs them all. Pushes and pull requests skip the slow capture tests, unless they touch what those tests
read.

## Releases

Every plugin has the same version. A merge to `main` that changes what a plugin ships cuts one release for all of them. CI writes the version and the token tables, so leave both out of your PR.

A label on the PR picks the size, and a comment on the PR says what a merge would cut:

| Label           | On merge                                    |
| --------------- | ------------------------------------------- |
| none            | patch release                               |
| `release:minor` | minor release                               |
| `release:major` | major release                               |
| `release:skip`  | no release; the change ships with the next  |
