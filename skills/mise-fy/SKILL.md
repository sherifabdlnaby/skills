---
name: mise-fy
description: >
  Use when installing or working with mise (mise-en-place) or planning to update mise.toml.
  If the project uses mise, consult it even for one-line edits to mise.toml/hk.pkl, hooks, or CI tool setup, as it has the practices and security defaults you'd otherwise skip.
  Trigger on the intent even when the user never says "mise" (e.g. "update/pin the node version", "set up pre-commit", "sort out our .env files or secrets") as long as the project already uses mise.
  Don't load for routine mise *use* (run/trust/`mise install`) that isn't changing config. Optionally use the skill to transform local development into using mise, aka (mise-fy).
license: MIT
argument-hint: "Mise-fy this project | Audit this project | Add x tool via Mise"
metadata:
  author: sherifabdlnaby
  version: "0.9.3"
---

# mise-fy

# How to use the skill

The skill uses progressive disclosure: each area routes to a `references/` file holding the actual rules and best practices.
Read the matching one **before** planning or acting, not after. SKILL.md alone is not enough. Plan ahead, and read all references you'll need!

**Versions.** Checked against mise 2026.12.6, hk 2.16.0 and pitchfork 2.38.0 on 2026-12-11, and fnox 1.52.0 on 2026-12-12. To update this line, read the newer release notes for the
changes in [`references/dev/upstream.md`](references/dev/upstream.md).

## When to read references

Always read at-least 1 reference from the router below. Depending on your goal you might want to read more than 1 reference.
Be eager to load local .md references. Do not load online links/references unless you really need to, default to trust your knowledge. Only load online reference when you need to learn more.
Commands and keys in the references are the usual call, not the full surface: `--help` and the current docs win. Experimental features (e.g. `[daemons]`) are thin in your training, so read their
linked docs before you use anything a page doesn't show.

## Router

**Install mise** (machine setup, not project setup) -> [`references/install.md`](references/install.md)
Install via package manager, activate the shell, shims for non-interactive shells, completions.

**Add, pin, update, or remove a tool or runtime** -> [`references/tools.md`](references/tools.md)
Version pin policy, `mise use`, backends by safety, `disable_backends`, `minimum_release_age`, `mise.lock` and locked mode, lazy and task-scoped tools, tool stubs, external services.

**Runtime integration** (per-runtime: package managers, dep install) -> [`references/runtimes/`](references/runtimes/).

- Node -> [`runtimes/node.md`](references/runtimes/node.md)

**Env & vars** (project env, dotenv, secrets) -> [`references/env.md`](references/env.md)
`[env]`, `_.file`/`_.path`/`_.source`, templating, required vars, default fallbacks, redaction, updating PATH, loading .env files, config environments (`MISE_ENV`), shell aliases.

**Layer or audit `.env` files, or place a secret** (`.env.local`, `.env.test`, `NODE_ENV`, API keys) -> [`references/env-and-secrets.md`](references/env-and-secrets.md)
Committing `.env` safely, the file order, modes (`development`, `test`, `production`) and `APP_MODE`, one loader (the app's dotenv or mise `_.file`), the `_.file` override trap, grouping and
redaction, where secrets live (`.env.local`, or a store the user names), fnox run by mise with `secrets = [...]` on a task, the env audit.

**Tasks** (run scripts, build pipelines, watch) -> [`references/tasks.md`](references/tasks.md)
TOML vs file tasks, `depends`/`wait_for`, `sources`/`outputs` caching, running and parallelism, `mise watch` (re-run on change).

**Local dev stack** (databases, caches, app servers and workers in the background; a stack per worktree) -> [`references/dev.md`](references/dev.md)
`[daemons]` presets and custom daemons, an HTTPS `*.localhost` name and the next free port for each HTTP service, the port block, ready/health/retry, migrations, the `dev:*` tasks, the
machine step, worktrees. It is the first level, and each next one adds to it:
a container image or a compose file as a service -> also [`references/dev/compose.md`](references/dev/compose.md); a service that calls another service, in this repo or in another one
(`<NAME>_URL`, certificates, a branch across repos) -> also [`references/dev/connect.md`](references/dev/connect.md); a container that calls services on the host -> also
[`references/dev/connect-containers.md`](references/dev/connect-containers.md).

**Hooks** (directory & lifecycle: `enter`/`cd`, `watch_files`, `postinstall`) -> [`references/hooks.md`](references/hooks.md)
Keeping `enter`/`cd` hooks offline-safe (plain shell, not `mise run`), trust impact, the shim caveat. For git/pre-commit hooks specifically, see hk below.

**hk Hooks** (pre-commit / git hooks) -> [`references/hk.md`](references/hk.md)
`hk.pkl` (Pkl, lives at `.config/hk.pkl`), `check` vs `fix`, builtins, mise integration, install, extending with custom steps, the `.config/` home for linter configs.

**CI** (running mise tasks/tools in CI: shims, caching, pinning, tokens) -> [`references/ci.md`](references/ci.md)
General platform-agnostic CI rules; platform specifics under [`references/ci/`](references/ci/):

- GitHub Actions -> [`ci/github.md`](references/ci/github.md)

**mise-fy an existing project** (migrate + audit) -> [`references/mise-fy.md`](references/mise-fy.md)
Step-by-step conversion from custom/asdf/Makefile, plus a full audit checklist. References every other doc.

**Project docs** (README + AGENTS.md onboarding) -> [`references/docs.md`](references/docs.md)
What to put in README.md and AGENTS.md/CLAUDE.md so a human and an agent can install mise, set up, run tasks, and extend the setup. Part of every mise-fy/audit.

**Build a standard task or lay out a project** (`setup`, `deps`, `check`, `test`, `build`, `dev`) -> [`references/reference-setup-and-patterns.md`](references/reference-setup-and-patterns.md)
Canonical file tree, the fast path vs slow path lane map, setup stamp and `enter` nag, `[doctor.checks]` prerequisites, the `deps` task and `[deps]` providers, `check` on hk, adapting the assets.

### Complementary skills

**CI/CD** (checks/release/publish workflows, gating, signing, and community hygiene) -> load **cicd-fy** skill, if installed (from same author).
This skill covers running mise *in* CI; the pipeline's shape is cicd-fy's domain.


## Always applies (regardless of task)

These hold no matter which reference you loaded; check them even when fixated on one task.
Unlike the opinionated best practices (scope those to your goal), these are the
safety/correctness floor: apply them even on a one-tool change, not polish you'd defer.

1. **Untrusted config errors out.** A `mise.toml` containing `[env]`, hooks, templates, or task logic hard-errors as a *whole file* until it is trusted. Only a bare `min_version` + plain-string
   `[tools]`/`[tasks]` file loads untrusted. Outside CI, `mise run`/`install`/`exec` record trust on their own (from mise 2026.11.15, any mise command typed on a terminal does too). Setup docs need no
   `mise trust` step: `mise run setup` trusts the project. Until a command records trust, `mise env` without a terminal errors and the shell hook skips the file with a warning. In CI (`CI` or another
   CI variable set), mise trusts every config and records nothing, so CI needs no trust step either, except in paranoid mode. A `trusted_config_paths` entry must be an absolute or `~/` path; mise
   ignores a relative one. An untrusted file's `[settings]` are silently ignored, so security settings such as `disable_backends` and `minimum_release_age` stay off until trust.
2. **Some features need `experimental = true`** and may change between releases. If a documented flag errors, check whether it's gated.
3. **Set `min_version`** (root level, not under `[settings]`): the oldest release that supports every feature the config uses, never below the known-vulnerable floor (`2026.10.13`), and never
   above what the author has installed. An old client is then told to update instead of failing on a feature it lacks.
4. **Avoid GitHub rate limits** on tool installs (local *and* CI): set
   `github.gh_cli_tokens` and `github.use_git_credentials` under `[settings]`.
   mise tries the gh CLI token first, falls back to git credentials, fails open.
   In CI a `GITHUB_TOKEN` env var works too (see [`ci.md`](references/ci.md)).
5. **Mise moves fast.** When you hit a wall, check the recent changelog alongside the docs.
6. **Shims don't expose every `mise activate` feature** (e.g. some env-on-`cd`); local-vs-CI mismatches often trace here. See [`install.md`](references/install.md) / [`ci.md`](references/ci.md).
7. Always be aware of **Fast path vs slow path concept.**
   Whatever runs many times a day is fast-path: cheap, offline-safe, non-interactive.
   A setup is slow-path: allowed to be slow, online, interactive. Never make a fast-path task depend on a slow-path one, nag instead;
   the [lane map](references/reference-setup-and-patterns.md#fast-path-vs-slow-path) is the one list of members.
8. More Generally, always think of how often a task is going to be run by the user. And never make tasks that belong to different cadences depend on each other.
9. **Keep `mise.toml` top-level sections in order**, including when adding one for the first time: `min_version` → `[tools]` → `[env]` → `[vars]` → `[tasks]` → `[daemons]` → `[hooks]` →
   `[doctor]` → `[settings]`. A section not listed goes before `[settings]`, next to the section it works with.

## Unattended

No one can answer this turn (a cron, a trigger, an afk run, a background watch), or the user handed over the whole task. Where a page says to ask or confirm with the user, take the reversible option
(e.g. keep the old managers, leave a noisy linter off, install the report-only workflow). The open call stays **open**: unapplied, and in the final report.

## Compatibility

Assume everything below is present; do not probe for it. Stop early only on a host listed as unsupported.

Needs: `mise`, git, network (tool installs, the GitHub API); Docker or Podman for container and compose daemons only.
Hosts: Claude Code CLI yes. Sandbox no (no network: `mise install` and `mise lock` download). Windows partly (container daemons fail, the Redis preset has no build). Autonomous runs yes (see
Unattended).
