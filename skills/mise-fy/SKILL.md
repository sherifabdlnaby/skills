---
name: mise-fy
description: >
  Load before you change mise.toml, hk.pkl, git hooks, .env files, tool versions or CI tool setup in a project that uses mise, also for a one-line edit and when the user does not say "mise".
  Load also to install mise, or to move a project to it or audit it ("mise-fy"). Not for running tasks or installing what is already configured.
license: MIT
argument-hint: "Mise-fy this project | Audit this project | Add x tool via Mise"
metadata:
  author: sherifabdlnaby
  version: "0.9.4"
---

# mise-fy

Before you plan, read every reference below that matches the goal (at least one). SKILL.md alone is not enough. Assume `mise` and declared tools are installed; do not probe with `--version` or
`which`. Trust your own knowledge for the rest, and open online docs only when a page links them for a key or flag it doesn't show; experimental features (`[daemons]`, secrets) are thin in your
training. `--help` and the current docs win over a page.

**Versions.** Checked against mise 2026.12.20, hk 2.19.0, pitchfork 2.41.0, fnox 1.55.0 and ast-grep 0.51.4 on 2026-12-27. To update this line, read the newer release notes for the changes in
[`references/dev/upstream.md`](references/dev/upstream.md).

## Doctrine

A fresh clone reaches green with one command, and every command but `dev:reset`, which deletes data, is safe to run again. Each rule on these pages serves one of the lines below; where no page covers
a case, decide by them.

1. **Declare, don't script.** The project states what it needs as keys in `mise.toml`: tools, env, services, checks, a task's `sources` and `outputs`. Use a script only for what no key can say.
2. **Idempotent everywhere.** Each step reads the state and changes only what differs, so a second run changes nothing. This is what makes `setup` and `dev` the repair commands. `dev` starts what is
   down and leaves a running service as it is: a change to a service's own block needs `dev:down` first ([`dev.md`](references/dev.md#the-dev-tasks)).
3. **One name per intent, and what CI runs, a laptop runs.** `setup`, `check`, `test`, `build`, `dev` run the same on a laptop, in git hooks and in CI. No exceptions: every check, test, scan and build
   in CI is a `mise run` line that works as typed on a laptop ([`ci.md`](references/ci.md#the-same-commands)).
4. **The fast path reports, the slow path repairs.** The **fast path** runs many times a day (`check`, `test`, `build`, `dev`, hooks): cheap, offline-safe, non-interactive. The **slow path** is
   one-time or on-demand setup (`setup`), and may be slow, online and interactive. A fast-path task never depends on the slow path: it nags, or stops with the command to run. The
   [lane map](references/reference-setup-and-patterns.md#fast-path-vs-slow-path) lists every member.
5. **Env is the contract.** Code reads addresses and settings from env, never a port or a host, and each key has one home
   ([where a key goes](references/env-and-secrets.md#where-a-key-goes)).
6. **Each checkout is its own world.** A worktree gets its own names, ports and data ([`dev.md`](references/dev.md#worktrees)).
7. **Pinned, locked, verified.** Each tool is pinned by policy, locked for every platform, and taken from the most verified backend ([`tools.md`](references/tools.md)).
8. **No `sudo`, no hidden changes.** Only `setup` changes the user's global config: it turns on the local proxy, and says that this stops the running services of every project
   ([the machine step](references/dev.md#the-machine-step)). Never change it in any other way, and never print or ask for a secret value.
9. **Adopt in levels.** Each level adds lines and changes none of the level before ([`mise-fy.md`](references/mise-fy.md#2-plan)).

## Router

- **Install mise on a machine** -> [`install.md`](references/install.md)
- **Add, pin, update or remove a tool** (pin policy, backends, lockfile, lazy tools, external services) -> [`tools.md`](references/tools.md); a Node project, plain npm
  too (`packageManager`, project bins on `PATH`) -> also [`runtimes/node.md`](references/runtimes/node.md)
- **`[env]` and `[vars]`** -> [`env.md`](references/env.md)
- **Layer or audit `.env` files, or place a secret** (`.env.local`, modes, fnox) -> [`env-and-secrets.md`](references/env-and-secrets.md)
- **Tasks** (TOML vs file tasks, caching, args, watch) -> [`tasks.md`](references/tasks.md)
- **Tests** (unit, integration, end-to-end, live; skip what already passed, split over CI machines, Vitest, Playwright, cargo-nextest) -> [`tests.md`](references/tests.md)
- **Local services** (databases, caches, app servers as `[daemons]`, an HTTPS `*.localhost` name and the next free port for each HTTP service, a stack per worktree) ->
  [`dev.md`](references/dev.md). It is the first level, and each next one adds to it: a container image or a compose file as a service -> also [`dev/compose.md`](references/dev/compose.md);
  a service that calls another service, in this repo or in another one (`<NAME>_URL`, certificates, a branch across repos) -> also [`dev/connect.md`](references/dev/connect.md); a container
  that calls services on the host, only when the user asks for it -> also [`dev/connect-containers.md`](references/dev/connect-containers.md)
- **mise hooks** (`enter`/`cd`, `postinstall`) -> [`hooks.md`](references/hooks.md); **git hooks and the check pipeline (hk)** -> [`hk.md`](references/hk.md)
- **Add or configure a linter, or write a lint rule of your own** (ast-grep) -> [`linters.md`](references/linters.md), and [`hk.md`](references/hk.md) for its step
- **CI** (running mise, caching, SBOM and supply-chain layers) -> [`ci.md`](references/ci.md); GitHub Actions -> [`ci/github.md`](references/ci/github.md)
- **mise-fy or audit a project** -> [`mise-fy.md`](references/mise-fy.md)
- **README and AGENTS.md** -> [`docs.md`](references/docs.md)
- **Standard tasks (`setup`, `deps`, `check`, `test`, `build`, `dev`, `doctor`), the project layout, a repo that works in git worktrees, the shared task file, a monorepo** ->
  [`reference-setup-and-patterns.md`](references/reference-setup-and-patterns.md)
- **CI/CD pipelines, release, publishing** -> the **cicd-fy** skill (same author), if installed. This skill covers running mise in CI.

## Always applies

The floor for every change, on top of the doctrine, a one-tool edit included:

1. **Trust.** A `mise.toml` with `[env]`, hooks, templates or task logic errors as a whole until trusted, and an untrusted file's `[settings]` (e.g. `disable_backends`,
   `minimum_release_age`) are silently ignored. Outside CI, `mise run`/`install`/`exec` record trust themselves (from 2026.12.9 dry runs and `--help` do not, and `mise use`/`set` trust only the
   file they write), so setup docs need no `mise trust` step. Until then `mise env` without a terminal errors and the shell hook skips the file; set `MISE_PROMPT=0` (2026.12.13+) to fail fast
   instead of prompting in a PTY. CI trusts every config, except in paranoid mode and, from 2026.12.20, for `mise mcp` and the env that an agent
   plugin loads. `trusted_config_paths` takes only absolute or `~/` paths.
2. **Some features need `[settings] experimental = true`.** If a documented key or flag errors, check whether it is gated.
3. **`min_version`** (root key): the oldest release that supports every feature the config uses, never below `2026.10.13` (known-vulnerable), never above what the author has installed. Check it
   on every change.
4. **`[settings] github.use_git_credentials = true`** in every project config you touch, against GitHub rate limits on installs (`github.gh_cli_tokens` is already on by default). In CI a
   `GITHUB_TOKEN` works too.
5. **Never print an env file** (`.env`, `.env.*`), also not in the first read of a repo: list key names only ([`env-and-secrets.md`](references/env-and-secrets.md#safety)).
6. **Top-level order in `mise.toml`**, also when adding a section: `min_version` → `[tools]` → `[env]` → `[vars]` → `[tasks]` → `[daemons]` → `[hooks]` → `[doctor]` → `[settings]`. An unlisted
   section goes before `[settings]`, next to the one it works with. Root keys such as `redactions` sit above the first table.
7. **README and AGENTS.md change with the setup:** a change to a task, a hook tier, a service or setup updates them in the same diff ([`docs.md`](references/docs.md#keep-them-true)).

## Unattended

When no one can answer (a cron, a trigger, an afk run) or the user handed over the whole task: where a page says to ask, take the reversible option (keep the old managers, leave a noisy linter
off, install the report-only workflow), leave the open call unapplied and list it in the final report. What the user asked for in so many words is not an open call: do it.

## Compatibility

Assume declared tools are present; do not probe for them.

Needs: `mise`, git, network (`mise install`/`mise lock` download). Docker or Podman only for container and compose daemons.
Hosts: macOS and Linux yes. Windows: the Redis preset has no build. A sandbox without network no.
