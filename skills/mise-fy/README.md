# mise-fy

*One command sets up a fresh clone, and the same tasks run on your laptop, in your git hooks, and in CI.*

[All skills](../) | [SKILL.md](SKILL.md)

Your project's tools, tasks, local services, and hooks, all in [mise](https://mise.jdx.dev). New teammates and agents run the project the same way you do.

## What you get

- **Pinned, locked tools.** Node, Python, Go, and every CLI the project needs, at one version for everyone.
- **Standard tasks**: `setup`, `deps`, `check`, `test`, `build`, `dev`, with the same names locally, in hooks, and in CI.
- **Tests that run once.** What already passed on the same files is skipped, on your laptop, in every worktree, and in CI. One command for the fast tests, one for all of them.
- **Tests that run once.** What already passed on the same files is skipped, on your laptop, in every worktree, and in CI. One command for the fast tests, a flag for all of them.
- **Git hooks and linters** through [hk](https://hk.jdx.dev), the same checks CI runs. A rule only your project has can become an [ast-grep](https://ast-grep.github.io) lint rule, with
  autofix.
- **Local services**: Postgres, Redis, or your API as mise daemons, each with an HTTPS `*.localhost` name and a free port. Each worktree gets its own stack.
- **Worktrees that work at once.** `mise run setup` brings the git-ignored files a new worktree needs, copy-on-write where the disk supports it.
- **`.env` files layered by mode**, with secrets kept out of git.
- **Docs that match**: the README and `AGENTS.md` say how to run the project.
- **A move at your pace.** Switch the whole project at once, or run mise beside your old version managers for a while.
- **An audit** of an existing setup against a checklist.

## The doctrine

A fresh clone reaches green with one command, and every command but `dev:reset`, which deletes data, is safe to run again.

1. **Declare, don't script.** What the project needs is in `mise.toml`, not in scripts.
2. **Idempotent everywhere.** A second run changes nothing, so `setup` and `dev` are also the repair commands. After you change a service's config, stop it with `dev:down` before you run `dev`.
3. **One name per intent.** `setup`, `check`, `test`, `build`, `dev` run the same on your laptop, in git hooks, and in CI.
4. **The fast path reports, the slow path repairs.** Daily commands are quick and offline, and name the fix. Only `setup` changes your machine.
5. **Env is the contract.** Code reads addresses from env, never a port or a host.
6. **Each checkout is its own world.** Every worktree has its own names, ports, and data.
7. **Pinned, locked, verified.** Every tool has one version for everyone and comes from the most verified source.
8. **No `sudo`, no hidden changes.** For services with a web address, `setup` turns on one local proxy for the whole machine and tells you. Nothing prints a secret.
9. **Adopt in levels.** Start with tools and tasks; add services, containers, and cross-repo calls when you need them.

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

Pairs with [`cicd-fy`](../cicd-fy/README.md) for the pipeline side, and with the [`ast-grep`](../vendor/ast-grep/SKILL.md) skill for the syntax of your own lint rules. `SKILL.md` says which release
of each tool it was checked against.
