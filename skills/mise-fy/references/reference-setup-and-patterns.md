# Reference layout and standard tasks

The canonical files are in [../assets](../assets). **Copy only what this project uses.** Leave out each tool, task, comment and docs part that does nothing here: a repo with no services takes no
daemon, no `pitchfork`, no `dev:*` task and no "Local services" docs. (why: a task that cannot run here still shows in `mise tasks`, and fails.) **What a rule gives to every repo, or to every repo
with services, stays while it has no work yet:** `test` with no tests, `dev:reset` with no datastore. (why: the first test or datastore then needs no change to the setup.)

```text
.
├── mise.toml                  # tools, env, tasks
├── mise.lock                  # from `mise lock`, committed with its sidecars
├── .config/
│   ├── hk.pkl                 # git hooks and linters (linter configs beside it)
│   └── mise/
│       ├── .gitignore         # ignores the local setup stamp
│       └── tasks/             # shared.toml (the shared tasks) and the repo's file tasks
├── .worktreeinclude           # git-ignored files a new worktree needs
├── .github/workflows/
│   ├── check.yml              # report-only lint on PRs
│   ├── check.autofix.yml      # in place of check.yml: also pushes fixes
│   └── test.yml               # the tests, one machine per line
├── AGENTS.md
└── README.md
```

`mise.toml` gets every top-level section of the [asset](../assets/mise.toml), also one that stays empty, with its comment banner, in the order of [SKILL.md](../SKILL.md#always-applies). Replace the
workflows' mise `version:` with the current one.

## Standard tasks

Every project starts with `setup`, `check` (alias `lint`), `test`, and `build` and `dev` where they apply. Root names run the common case; variants go under the namespace (`test:e2e`), and bare
`test` runs the fast ones. `ci` runs every check and every kind of tests on the branch, as CI does.

### Fast path vs slow path

- **Fast path:** `check`, `test`, `dev`, `build`, `doctor`, the `enter` hook, pre-commit. Many runs a day: cheap, offline-safe, non-interactive, never `depends` on the slow path. Staleness is
  reported here, never repaired: the `enter` hook nags, and `dev` stops on `doctor` with the command to run. (`test depends = ["setup"]` puts online work into a loop that runs dozens of times a
  day.)
- **Slow path:** `setup`, `setup:*` and `mise doctor project`. Run on purpose; may be slow, online, interactive. `setup` is never a dependency.
- **The one crossing: `deps`**, a no-op when fresh thanks to its cache, self-healing when stale.

### Setup

Idempotent, cheap to re-run: each step looks at the state and changes only what differs, so a second run changes nothing. It is a `run` list of commands and other mise tasks, in order, so a
failed step stops the rest: `mise install`, then `setup:worktree`, `deps`, then `mise doctor project`, then `setup:stamp`. hk's hooks install through `[hooks] postinstall`, not a
setup step. No step uses `sudo`.

#### Prerequisite checks

What mise can't install (a running Docker, a reachable VPN, the OS), and what proves that setup worked, is a `[doctor.checks.<name>]` with `run`, `description` and a `hint` that says exactly how
to fix it. These are the slow checks: they may take seconds and use the network. Setup runs `mise doctor project` after its steps and before the stamp, so a machine that fails one gets no stamp;
with no checks it passes, so keep the call. Check and instruct only: what a script can fix is a setup step. `[doctor.checks]` has no warning level and no groups: a check that every `dev` needs is
a fast `doctor:<name>` task ([`dev.md`](dev.md#the-doctor-checks)).

- **Docker is the engine check** (`docker info`) for any container daemon. A repo with a compose daemon adds the Compose plugin check (`docker compose version`), with `depends` on the
  first, as in [the asset](../assets/mise.toml); an image daemon does not need the plugin.

- **Raw commands** (`docker info`, `nc -z host port`, `uname`), not mise tools: a missing tool downloads before the fail-fast, and project deps don't exist yet.
- **Chain with `depends`** (Compose needs the engine) so a blocked check doesn't fail twice with a misleading hint.
- **A check that only some people need takes `skip_if`** (`min_version = "2026.12.21"`): exit 0 skips it and the checks that depend on it. The login of an optional store:
  `skip_if = "! grep -q '^USE_VAULT=1' .env.local 2>/dev/null"`. (why: a failed check leaves no stamp, so it stops `dev` for everyone.)
  [Docs](https://mise.jdx.dev/configuration/project-diagnostics.html#skip-a-check-that-does-not-apply).
- **`run`, `skip_if`, `description`, `hint` are templates:** `{{ vars.x }}` works; wrap literal braces (`docker info --format '{{.ServerVersion}}'`) in `{% raw %}…{% endraw %}`.

#### Setup stamp

A hidden `setup:stamp` task writes `vars.setup_version` to `.config/mise/setup` (git-ignored by [.config/mise/.gitignore](../assets/.config/mise/.gitignore), in a committed folder; its line is
`/setup`, since a bare `setup` also ignores a `setup` file or folder under `tasks/`). When it differs, the `enter` hook nags, as plain shell ([`hooks.md`](hooks.md)), and `doctor:setup` stops `dev`.
Both read the version with `mise config get -f <the project's mise.toml>`, not from a template. (why: in a monorepo, a template in a root task run from an app folder gets the app's `[vars]`.) Bump the
counter by hand only for what nothing reconciles itself: a new manual step, a new or changed prerequisite check, a one-time migration. Tools and dependencies don't need a bump. The stamp is a step of
setup's `run` list, after every step that can fail, so a failed step leaves no stamp and the nag stays. (why: `depends_post` tasks run also after a failed task, its own `run` included, so a setup
built on them stamps a broken setup.)

### Worktrees

`mise run setup` makes a new worktree ready, whoever made it: a person, or any agent harness. A worktree starts with the tracked files only, so setup also copies the git-ignored ones that the project
needs.

- **List them in `.worktreeinclude`** at the repo root, in `.gitignore` syntax, and commit it. The shared `setup:worktree` task copies each match that git ignores from the main checkout, and skips one
  that is already there. Claude Code and the Codex app read the same file for [the worktrees they make](https://code.claude.com/docs/en/worktrees).
- **What goes in:** `.env.local`, and what is slow to make again (a build cache, downloaded data). The copy is copy-on-write where the file system has it (APFS, Btrfs, XFS), so a large folder takes no
  time and no disk space.
- **What stays out:** what `deps` installs (`npm ci` deletes a copied `node_modules`, a `.venv` holds absolute paths), `mise.local.toml` (one checkout's own values), the data of a service, and the
  setup stamp.
- **Copy, don't link.** (why: a write through a link changes every checkout.) Link only a large folder that nothing writes to, on a file system with no copy-on-write, in a `setup:*` task of the repo.
- **A harness hook only calls `mise run setup`.** Touch such a config when the repo has one or the user asks. Claude Code's `WorktreeCreate` hook is not one: it replaces the creation of the worktree.

### Shared task files

Tasks that do not differ between repos are in one TOML file, `.config/mise/tasks/shared.toml`. Copy from [the asset](../assets/.config/mise/tasks/shared.toml) its version line and the tasks of each
row below that fits this repo, each one whole and unchanged. The rows decide, not whether a task has work today: `dev:reset` comes with any daemon, and says so when none keeps data.

- **Every repo:** `setup:stamp`, `doctor`, `doctor:setup`.
- **With `[daemons]`:** also `dev`, `dev:down`, `dev:logs`, `dev:reset`.
- **With a `.worktreeinclude`:** also `setup:worktree`.
- **With an HTTP service:** also `setup:proxy`, `dev:open`.

A `dev` that starts no daemon is the repo's own task in `mise.toml`, with `depends = ["doctor"]`.

`mise.toml` links to the shared file with `[task_config] includes = [".config/mise/tasks"]`, ahead of its own tasks, and keeps what names this repo: `[settings]`, `[hooks]`, `[doctor.checks]`,
`setup`, `deps`, `dev:setup`, `dev:status`, its services and its own `doctor:<name>` tasks. (why: a reader sees every setting in the main file, and finds the shared tasks by a key, not by knowing a
folder.)

- **Never edit a shared task, and never put a repo's service, path or port in a shared file.** A repo that needs other behavior leaves the task out of its copy and defines it in `mise.toml`, which
  wins over a shared task of the same name. (why: an edited copy no longer takes the next version, and two repos then fail in two ways.)
- **Two more files come with a level:** `connect.toml` (`doctor:repos`) for a repo that calls another repo ([assets/connect](../assets/connect)), and `secrets.toml` (`doctor:secrets`) with fnox
  ([assets/secrets](../assets/secrets)), in the same folder.
- **Each file holds a version line.** At the same version, `diff <asset> <copy>` in an audit shows only whole tasks left out: any other difference is an edit, a defect fixed by a new copy of that
  task. A higher version in the asset is an update to offer. The audit also removes a task that no row above gives the repo, and adds one that a row gives and the copy lacks.
- **No config file in `conf.d`, and no `include` of a config file, for this.** (why: nothing in `mise.toml` points to `conf.d`, and an included file cannot hold tasks, settings or checks.)

### Monorepo

Each app folder has its own `mise.toml`, for its tools, tasks and setup stamp; the root holds the machine step and every service. The lines are in
[assets/monorepo](../assets/monorepo/mise.toml), checked on mise 2026.12.14.

- **The root sets `monorepo_root = true` and lists the app folders in `[monorepo] config_roots`.** `[task_config] cascade = true` with `includes = [".config/mise/tasks"]` gives each app folder
  every shared task as its own, run with that folder as the project.
- **`mise run setup` works at the root and in an app folder.** The root's step list is the task `setup:root`; the root's `setup` depends on it and on `//apps/*:setup`, so it sets up the repo and
  every app. The README gives that one command.
- **Each app has its own `setup_version` and stamp.** Its `setup` depends on `//:setup:root`, runs `mise doctor project` after its steps, and ends with `setup:stamp`. Its `dev` is a task in its own
  `mise.toml`: it depends on its own `doctor` and on `//:doctor:setup`, then runs its `dev:setup` and starts its service by name. So a raised version at the root or in the app stops that app's `dev`,
  and another app's does not.
- **`mise run dev` at the root starts every service, so a root `doctor:apps` task depends on `//apps/*:doctor:setup`:** it stops while an app is not set up.
- **Every service is in the root `mise.toml`, each with its own name** (`billing`, `billing-worker`), under the repo's one namespace and label: `https://billing.acme.localhost:8443`. A `[daemons]`
  block in an app folder works too from mise 2026.12.16, at the same kind of address ([Limits](dev/trouble.md#limits)), and its `depends` can name a service of the root. But `mise daemons start` at
  the root starts only the root's own services.
- **A workspace with one install at the root (pnpm, npm workspaces) keeps one `deps`, at the root:** an app's tasks depend on `//:deps`.
- **An app's setup step is a task of that app**, listed in that app's `dev:setup`; the root's `dev:setup` depends on each app's (`//apps/billing:dev:setup`), and a oneshot daemon at the root
  runs what a service cannot start without (`task = "//apps/billing:db:migrate"`, [`dev.md`](dev.md#rules) rule 9).
- **Ignore every stamp:** `**/.config/mise/setup` in the root `.gitignore`.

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

Every linter, formatter and static validator; never tests. It is the one command CI runs, and the git hooks run subsets of it, so a lint step outside it is invisible to CI. With hk, the task forwards
to `hk check` (the asset's `check` task): opt-in `--fix`, `--all`/`--pr`, variadic `--step`/`--skip-step` completed from `hk check --plan --json`, no branching on subcommand ([`hk.md`](hk.md)). With
no scope flag it checks the last commit plus uncommitted and untracked files, so a clean tree still checks something; `--pr` is the scope of CI and the pre-push hook, and `--ci` adds the checks that
no hook waits for ([where a check goes](hk.md#where-a-check-goes)). CI wiring:
[check.yml](../assets/.github/workflows/check.yml).

### Test, build, dev

`test`: the fast kinds of tests, a no-op if there are none; it starts no services, and `test:all` runs every kind ([`tests.md`](tests.md)). `test:integration`, which needs services, uses
`depends = ["dev"]`. A repo with no tests has the `test` task all the same, and the push hook runs it ([`hk.md`](hk.md)). `build`: with `sources` and `outputs`. `dev` (alias `dev:up`): with local
services it starts them as `[daemons]` per
[`dev.md`](dev.md).
