# Reference layout and standard tasks

The canonical files are in [../assets](../assets).

```text
.
├── mise.toml                  # tools, env, tasks
├── mise.lock                  # from `mise lock`, committed with its sidecars
├── .config/
│   ├── hk.pkl                 # git hooks and linters (linter configs beside it)
│   └── mise/
│       ├── .gitignore         # ignores the local setup stamp
│       └── tasks/             # file tasks
├── .github/workflows/
│   ├── check.yml              # report-only lint on PRs
│   └── check.autofix.yml      # opt-in variant that pushes fixes
├── AGENTS.md
└── README.md
```

`mise.toml` gets every top-level section of the [asset](../assets/mise.toml), with its comment banners, in the order of [SKILL.md](../SKILL.md#always-applies). Take only the content that fits
the project. Replace the workflows' mise `version:` with the current one.

## Standard tasks

Every project starts with `setup`, `check` (alias `lint`), `test`, and `build` and `dev` where they apply. Root names run the common case; variants go under the namespace (`test:e2e`), and bare
`test` runs the fast ones.

### Fast path vs slow path

- **Fast path:** `check`, `test`, `dev`, `build`, the `enter` hook, pre-commit. Many runs a day: cheap, offline-safe, non-interactive, never `depends` on the slow path. Staleness is reported here
  (the `enter` nag), never repaired. (`test depends = ["setup"]` puts online work into a loop that runs dozens of times a day.)
- **Slow path:** `setup` and `setup:*`. Run on purpose; may be slow, online, interactive. `setup` is never a dependency.
- **The one crossing: `deps`**, a no-op when fresh thanks to its cache, self-healing when stale.

### Setup

Idempotent, cheap to re-run. It is a `run` list of commands and other mise tasks, in order, so a failed step stops the rest: `mise doctor project`, then `mise install`, then `deps`, then
`setup:stamp`. hk's hooks
install through `[hooks] postinstall`, not a setup step.

#### Prerequisite checks

What mise can't install (a running Docker, a reachable VPN, the OS) is a `[doctor.checks.<name>]` with `run`, `description` and a `hint` that says exactly how to fix it. Setup runs
`mise doctor project` first, so a machine that can't finish fails in seconds; with no checks it passes, so keep the call. Check and instruct only: what a script can fix is a setup step.

- **Raw commands** (`docker info`, `nc -z host port`, `uname`), not mise tools: a missing tool downloads before the fail-fast, and project deps don't exist yet.
- **Chain with `depends`** (Compose needs the engine) so a blocked check doesn't fail twice with a misleading hint.
- **`run`, `description`, `hint` are templates:** `{{ vars.x }}` works; wrap literal braces (`docker info --format '{{.ServerVersion}}'`) in `{% raw %}…{% endraw %}`.

#### Setup stamp

A hidden `setup:stamp` task writes `vars.setup_version` to `.config/mise/setup` (git-ignored by [.config/mise/.gitignore](../assets/.config/mise/.gitignore), in a committed folder), and the `enter`
hook nags when it differs, as plain shell ([`hooks.md`](hooks.md)). Bump the counter by hand only for what nothing reconciles itself: a new manual step, a new or changed prerequisite check, a one-time
migration. Tools and dependencies don't need a bump. The stamp is a step of setup's `run` list, after every step that can fail, so a failed step leaves no stamp and the nag stays. (why: `depends_post`
tasks run also after a failed task, its own `run` included, so a setup built on them stamps a broken setup.)

### Deps

Project dependencies (`node_modules`, `.venv`, `vendor/`) get their own `deps` task, never inlined in setup, so `mise run deps` works alone after a lockfile change. `sources` = manifest +
lockfile, explicit `outputs` = the install dir. A pre-deps step (npm auth for a private registry) is a hidden idempotent task `deps` depends on (`deps:auth`), only when needed.

- An install dir outside the checkout (Go's module cache, `~/.cargo`, `~/.m2`), or a manifest with no dependency yet: `outputs = { auto = true }`. (why: with an `outputs` path that the
  install never writes, the task runs every time.)
- A venv folder that exists before the install runs (e.g. made by `_.python.venv`): a stamp that `run` writes last, `outputs = [".venv/.deps"]` with `… && touch .venv/.deps`. (why: with
  `outputs = [".venv"]` the task is fresh before it ran.)

The experimental [`[deps]` providers](https://mise.jdx.dev/dev-tools/deps.html) do the same natively (built-in per package manager, custom providers with `depends`); with `auto = true` stale deps
install before every `mise run`/`mise x`. Offer them when the team accepts `experimental = true`, prefer `auto = true` then, and keep the task as default. A provider with no lockfile counts as fresh
and does nothing: commit the lockfile first.

### Check (lint)

Every linter, formatter and static validator; never tests. It is the one command CI runs, and the git hooks run subsets of it, so a lint step outside it is invisible to CI. With hk, the task
forwards to `hk check` (the asset's `check` task): opt-in `--fix`, `--all`/`--pr`, variadic `--step`/`--skip-step` completed from `hk check --plan --json`, no branching on subcommand
([`hk.md`](hk.md)). CI wiring: [check.yml](../assets/.github/workflows/check.yml).

### Test, build, dev

`test`: the fast local tests, a no-op if there are none; it starts no services, and a test task that needs them (`test:integration`) uses `depends = ["dev"]`. `build`: with `sources` and
`outputs`. `dev` (alias `dev:up`): with local services it starts them as `[daemons]` per [`dev.md`](dev.md).
