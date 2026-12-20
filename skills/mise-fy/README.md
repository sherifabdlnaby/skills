# mise-fy

*One command sets up a fresh clone, and the same tasks run on your laptop, in your git hooks, and in CI.*

[All skills](../) | [SKILL.md](SKILL.md)

Your project's tools, tasks, local services, and hooks, all in [mise](https://mise.jdx.dev). New teammates and agents run the project the same way you do.

## What you get

- **Pinned, locked tools.** Node, Python, Go, and every CLI the project needs, at one version for everyone.
- **Standard tasks**: `setup`, `deps`, `check`, `test`, `build`, `dev`, with the same names locally, in hooks, and in CI.
- **Git hooks and linters** through [hk](https://hk.jdx.dev), the same checks CI runs.
- **Local services**: Postgres, Redis, or your API as mise daemons, each with an HTTPS `*.localhost` name and a free port. Each worktree gets its own stack.
- **`.env` files layered by mode**, with secrets kept out of git.
- **Docs that match**: the README and `AGENTS.md` say how to run the project.
- **A move at your pace.** Switch the whole project at once, or run mise beside your old version managers for a while.
- **An audit** of an existing setup against a checklist.

## Use it

It loads itself when the agent changes mise, hk, or their CI setup. Ask to "mise-fy this project" to move a whole dev setup to mise. Other asks:

- "pin Node and pnpm"
- "set up pre-commit checks"
- "run Postgres and our API locally"
- "layer our `.env` files by mode and keep secrets out of git"
- "audit this mise config"

## Install

```bash
npx skills add sherifabdlnaby/skills --skill mise-fy
```

Pairs with [`cicd-fy`](../cicd-fy/README.md) for the pipeline side. `SKILL.md` says which mise, hk, pitchfork, and fnox releases it was checked against.
