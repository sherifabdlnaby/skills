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

**Versions.** Checked against mise 2026.12.14, hk 2.18.0, pitchfork 2.39.0 and fnox 1.54.0 on 2026-12-20. To update this line, read the newer release notes for the changes in
[`references/dev/upstream.md`](references/dev/upstream.md).

## Router

- **Install mise on a machine** -> [`install.md`](references/install.md)
- **Add, pin, update or remove a tool** (pin policy, backends, lockfile, lazy tools, external services) -> [`tools.md`](references/tools.md); Node package managers ->
  [`runtimes/node.md`](references/runtimes/node.md)
- **`[env]` and `[vars]`** -> [`env.md`](references/env.md)
- **Layer or audit `.env` files, or place a secret** (`.env.local`, modes, fnox) -> [`env-and-secrets.md`](references/env-and-secrets.md)
- **Tasks** (TOML vs file tasks, caching, args, watch) -> [`tasks.md`](references/tasks.md)
- **Local services** (databases, caches, app servers as `[daemons]`, an HTTPS `*.localhost` name and the next free port for each HTTP service, a stack per worktree) ->
  [`dev.md`](references/dev.md). It is the first level, and each next one adds to it: a container image or a compose file as a service -> also [`dev/compose.md`](references/dev/compose.md);
  a service that calls another service, in this repo or in another one (`<NAME>_URL`, certificates, a branch across repos) -> also [`dev/connect.md`](references/dev/connect.md); a container
  that calls services on the host, only when the user asks for it -> also [`dev/connect-containers.md`](references/dev/connect-containers.md)
- **mise hooks** (`enter`/`cd`, `postinstall`) -> [`hooks.md`](references/hooks.md); **git hooks and linters (hk)** -> [`hk.md`](references/hk.md)
- **CI** (running mise, caching, SBOM and supply-chain layers) -> [`ci.md`](references/ci.md); GitHub Actions -> [`ci/github.md`](references/ci/github.md)
- **mise-fy or audit a project** -> [`mise-fy.md`](references/mise-fy.md)
- **README and AGENTS.md** -> [`docs.md`](references/docs.md)
- **Standard tasks (`setup`, `deps`, `check`, `test`, `build`, `dev`, `doctor`), the project layout, the shared task files, a monorepo** ->
  [`reference-setup-and-patterns.md`](references/reference-setup-and-patterns.md)
- **CI/CD pipelines, release, publishing** -> the **cicd-fy** skill (same author), if installed. This skill covers running mise in CI.

## Always applies

The floor for every change, a one-tool edit included:

1. **Trust.** A `mise.toml` with `[env]`, hooks, templates or task logic errors as a whole until trusted, and an untrusted file's `[settings]` (e.g. `disable_backends`,
   `minimum_release_age`) are silently ignored. Outside CI, `mise run`/`install`/`exec` record trust themselves (from 2026.12.9 dry runs and `--help` do not, and `mise use`/`set` trust only the
   file they write), so setup docs need no `mise trust` step. Until then `mise env` without a terminal errors and the shell hook skips the file; set `MISE_PROMPT=0` (2026.12.13+) to fail fast
   instead of prompting in a PTY. CI trusts every config (except in paranoid mode). `trusted_config_paths` takes only absolute or `~/` paths.
2. **Some features need `[settings] experimental = true`.** If a documented key or flag errors, check whether it is gated.
3. **`min_version`** (root key): the oldest release that supports every feature the config uses, never below `2026.10.13` (known-vulnerable), never above what the author has installed. Check it
   on every change.
4. **`[settings] github.use_git_credentials = true`** in every project config you touch, against GitHub rate limits on installs (`github.gh_cli_tokens` is already on by default). In CI a
   `GITHUB_TOKEN` works too.
5. **Fast path vs slow path.** **Fast path** is work that runs many times a day (`check`, `test`, `build`, `dev`, hooks): cheap, offline-safe, non-interactive. **Slow path** is one-time or on-demand
   setup (`setup`). Never make fast-path tasks depend on slow-path work: nag, or stop with the command to run. The [lane map](references/reference-setup-and-patterns.md#fast-path-vs-slow-path) lists
   every member.
6. **Never print an env file** (`.env`, `.env.*`), also not in the first read of a repo: list key names only ([`env-and-secrets.md`](references/env-and-secrets.md#safety)).
7. **Top-level order in `mise.toml`**, also when adding a section: `min_version` → `[tools]` → `[env]` → `[vars]` → `[tasks]` → `[daemons]` → `[hooks]` → `[doctor]` → `[settings]`. An unlisted
   section goes before `[settings]`, next to the one it works with. Root keys such as `redactions` sit above the first table.

## Unattended

When no one can answer (a cron, a trigger, an afk run) or the user handed over the whole task: where a page says to ask, take the reversible option (keep the old managers, leave a noisy linter
off, install the report-only workflow), leave the open call unapplied and list it in the final report. What the user asked for in so many words is not an open call: do it.

## Compatibility

Assume declared tools are present; do not probe for them.

Needs: `mise`, git, network (`mise install`/`mise lock` download). Docker or Podman only for container and compose daemons.
Hosts: macOS and Linux yes. Windows: the Redis preset has no build. A sandbox without network no.
