# Mise-fy an existing project

Guidance on converting an existing project to be Mise-managed, or auditing one that already is.

## Rules and best practices:

1. **Know the target.** The ideal end-state layout (file tree + every supporting file) is in [`reference-setup-and-patterns.md`](reference-setup-and-patterns.md); the canonical config is
   [`assets/mise.toml`](../assets/mise.toml). Convert _toward_ that picture.
2. **Inventory first**, with the list below.
3. **Lay down the structure**: Some project might have no need for specific sections but we include them so the path of least resistance is extending the patterns we embedded.
4. **No Global Config Workarounds**: Your goal is to make a project portable, working around problems by modifying user global settings is not a good strategy.

## Notes & gotchas:

- **`~/.tool-versions` is not global** in mise (unlike asdf); global config is `~/.config/mise/config.toml`.
- **The first `mise run` (or `install`/`exec`) trusts a fresh clone** outside CI, so setup needs no `mise trust` step. Linked worktrees share the main checkout's trust. A bare repo
  has no main checkout: there `mise trust --worktrees` (mise 2026.11.15+) trusts the config's path in every worktree, later ones included. Trust is a record in the user's trust store, not in
  the repo.
- **Remove old managers only after** the mise path is verified, parallel mechanisms drift.
- **Copied assets don't reference the skill.** The skill won't always be available to future readers.

## Procedure

### 1. Discover existing projects

#### Development
Explore Development and or Contribution section in README.md, AGENTS.md, or CLAUDE.md and trace references to understand how running the project locally, in the CI, in testing, or in Production.

#### Tools & runtimes
1. Explore how the repo local dependencies are installed. Read its README.md or AGENTS/CLAUDE.md look for installation instructions, and or (`.tool-versions` (asdf), `.nvmrc`/`.node-version`,
   `.python-version`, `.ruby-version`, `Brewfile`).
2. Explore existing tools versions (node version, npm version, mise version)
3. Explore if Repository relies on Docker (or Podman), check if it's installed.
4. Flag lazy / uncommon tools. For each tool, ask "does *everyone* need this on `mise install`, or only some workflows?" then place it by the decision order (and lockfile gotchas) in
   [`tools.md`](tools.md#lazy-install-for-uncommon-tools).
5. Pick the lockfile platforms. The default is macOS arm64 and Linux glibc. Interactive: ask whether the project also runs on Windows (`windows-x64`) or Alpine/musl (`linux-x64-musl`), e.g. a
   Windows contributor or CI runner, an Alpine image. Autonomous: keep the default and name it in the summary.

#### Tasks
Explore how the repo manage repetitive tasks. Look for Makefile, package.json (or similar) scripts. Check tasks run by the CI or references in README.md or AGENTS.md. **Flag watch candidates** while
you're here: any existing watch/rerun loop (`nodemon`, `webpack --watch`, `cargo watch`, etc) maps to `mise watch <task>` + accurate `sources` drop the bespoke watcher and pin `watchexec` in
`[tools]`. (See [`tasks.md`](tasks.md#watch).) A watched server that should keep running in the background is a daemon instead (see [`dev.md`](dev.md)).

#### Services
Find what the project runs next to its code: a compose file, a Procfile, `docker run` lines in docs or scripts, `DATABASE_URL`/`REDIS_URL` in `.env.example`, "start Postgres" steps in the README, etc.
Note each service's version and how the app finds it (an env var, or a hard-coded port).

#### Env files and secrets

Find how settings reach the app: the `.env*` files and which of them are committed, what loads them (a framework, a dotenv library, an `.envrc`, nothing), the selector (`NODE_ENV`, `APP_ENV`, etc.),
and where secrets come from. Sort what you find per [`env-and-secrets.md`](env-and-secrets.md#audit): a rework of the loading is a discussion with the user, and its Safety rules
come before any `.env` is committed.

#### CI & hooks

Explore the CI, and Local Validations / Tests / Setup / Linters and identify what's already being done, and what can we add. Read [`ci.md`](ci.md) (and Github's if using github actions).

### 2. Plan: map each to its mise target

For each, we need to identify the path to convert to mise. You need to ask the user how open are we to big-bang changes, vs gradual iterative changes.
Iterative changes mean we can have interim phase where mise live side by side with other system (e.g asdf, .tool-versions, .ruby-version, whatever) with a plan to migrate.
You need to converse with the user, and grill them until you reach common understanding of the pros, cons, and what and how you're going to convert each area.
When there is no user to ask, pick the gradual path, keep the old managers, and list the open decisions at the end.

Depending on user request, you might suggest new additions (like introduction of hk for pre-commit, as well as other linters)

A project that already has a compose file keeps it, as one compose daemon. Map every other service to a preset, a custom daemon, a container daemon, or a compose daemon, per
[`dev.md`](dev.md).

**Pick how far the services go**, with the user. Each level adds to the one before, so a repo that stops early needs no rework later:

1. **Run** ([`dev.md`](dev.md)): the repo's services start with one command, and each HTTP service has a name. Every project with services takes it.
2. **Containers** ([`dev/compose.md`](dev/compose.md)): only when a service runs in a container.
3. **Connect** ([`dev/connect.md`](dev/connect.md)): only when a service calls another one, in this repo or in another repo; with a container that calls the host, also
   [`dev/connect-containers.md`](dev/connect-containers.md).

Name the levels the project did not take in the summary, so the user knows they exist.

### 3. Convert

Per area, follow the matching reference, converse with user when required.

### 4. Verify

`mise install`, then `mise lock` (on a new config, `mise lock` alone fails with "not trusted"); `mise doctor` reports no issues, and `mise config explain` marks no unknown or deprecated
key. In a shell with no `mise activate` (an agent's shell, a CI step), `mise doctor` always reports "mise is not activated": that one is about the shell. Every standard task runs green via
`mise run`. Fresh-clone smoke test:
clone into a temp dir, `MISE_LOCKED=1 mise install --include-lazy && mise run setup && mise run check`, all green with no manual step in between, and `git status` clean at the end. The
locked install proves every tool, lazy ones too, has a lock entry; the clean tree proves setup did not rewrite the lock. With services, `mise run dev` brings the stack up in that clone, and a second
run changes nothing.

- **A machine whose global mise config has tools fails the locked install** ("`<tool>` is not in the lockfile"). Run the test with
  `MISE_IGNORED_CONFIG_PATHS="$HOME/.config/mise/config.toml"`: a variable for this run, not a change to the user's config (rule 4).
- **With services, the clone is a second clone, not a worktree.** After the locked install, its `mise.local.toml` gives it its own `namespace` ([`dev/trouble.md`](dev/trouble.md#limits)), and
  nothing else. Its port-block daemons ask for the ports of the main checkout: stop the main checkout's stack for the test. (why: a daemon block in `mise.local.toml` replaces the whole
  declaration and moves its tool to a `mise.local.lock`, so the locked install fails and the tree is not clean.)

### 5. Document it (README + AGENTS.md)

The migration isn't done until the docs onboard a **human** and an **agent**: how to install mise, set up, run tasks, and (for agents) extend the setup, including hk if added. Follow
[`docs.md`](docs.md); copy from [assets/README.md](../assets/README.md) and [assets/AGENTS.md](../assets/AGENTS.md).

### 6. Retrospective lint (existing repos only)

Hooks only gate _future_ commits; the existing tree was never linted, so the first
contributor to touch an old file gets ambushed by unrelated failures. Do a one-time
whole-tree pass now with `--all`. **This can be large and noisy** (especially
`typos`/`betterleaks` false positives, and big auto-format diffs), so don't just run
`--fix` blindly. Surface it to the user and let them choose:

- **Let the user know** the scope first: `mise run check --all` (report-only) shows how much is outstanding before anything changes.
- **Offer a subagent** to do it properly: triage the report, apply safe auto-fixes
  (`mise run check --all --fix`) as a separate "retrospective lint" commit kept off the
  feature work, populate ignore scaffolds (`.config/typos.toml`, `.config/betterleaks.toml`) for confirmed
  false positives, and flag anything needing a human call.
- **Or hand the user a prompt** to run themselves / paste to a fresh agent, e.g.:
  > "Run `mise run check --all` on this repo. Triage the failures: apply mechanical auto-fixes
  > via `mise run check --all --fix` in a standalone commit, add confirmed false positives to
  > the typos / betterleaks ignore configs rather than disabling steps, and list anything that
  > needs my decision. Don't mix these fixes into unrelated changes."

PR checks run `--pr`, so they stay green meanwhile. The push-to-trunk and scheduled sweeps run `--all` and stay red until the debt is cleared; expected, not a reason to hold the workflow back.

## Checklist

The mise-fy isn't done until every box is accounted for:

- [ ] Inventoried existing tool/env/task/hook/CI mechanisms
- [ ] `mise.toml` `[tools]` covers all runtimes; old version files removed (the gradual path keeps them, as an open call)
- [ ] Lazy/uncommon tools placed by the decision order in [`tools.md`](tools.md#lazy-install-for-uncommon-tools)
- [ ] Lockfile decision made (`mise.lock`, plus anything `mise lock` writes beside it, committed if enabled); an older lockfile revision upgraded (`mise lock --upgrade`) with `min_version` raised to
      match; `lockfile_platforms` set and `mise lock --check` passing as the `mise-lock` commit gate
- [ ] Prerequisites mise can't install declared as `[doctor.checks]`, run first by setup
      ([`reference-setup-and-patterns.md`](reference-setup-and-patterns.md#prerequisite-checks))
- [ ] `[env]` replaces `.envrc`/manual exports; secrets policy applied; shell `${VAR:-default}` fallbacks converted to `{ default = ... }`.
- [ ] `.env` files have one loader, no committed file holds a secret, no `.env` file sets a key that mise exports ([`env-and-secrets.md`](env-and-secrets.md#where-a-key-goes)), and the user
      chose any rework of the loading ([`env-and-secrets.md`](env-and-secrets.md#audit))
- [ ] Secret redaction applied
- [ ] Tasks migrated; lint/test/build runnable via `mise run`; each new task passes the [task checklist](tasks.md#checklist)
- [ ] Lanes respected: no fast-path task depends on `setup`; only a cached `deps` crosses
      ([`reference-setup-and-patterns.md`](reference-setup-and-patterns.md#fast-path-vs-slow-path))
- [ ] Bespoke file-watchers (nodemon/`--watch`/cargo-watch) replaced by `mise watch` + `sources` (`watchexec` pinned if used), or by a daemon's `watch` for a background server
- [ ] Local services: the checklist of each level the project took, its run boxes included: [`dev.md`](dev.md#checklist), [`dev/compose.md`](dev/compose.md#checklist),
      [`dev/connect.md`](dev/connect.md#checklist), [`dev/connect-containers.md`](dev/connect-containers.md#checklist)
- [ ] Pre-commit hooks configured, and have a CI counterpart.
- [ ] `.config/` layout applied: `hk.pkl`, linter configs, and the setup stamp live under `.config/`, not the repo root
      ([`hk.md`](hk.md#linter-config-lives-in-config-default)). Auditing an existing repo: 3+ relocatable configs at root → suggest migrating (non-blocking).
- [ ] Retrospective lint run (`mise run check --all`) and existing debt triaged or cleared
- [ ] CI uses `jdx/mise-action` and runs the same tasks
- [ ] CI auto-fix variant decided: report-only by default; opt-in write-access variant raised interactively or suggested without blocking when autonomous
      ([`ci/github.md`](ci/github.md#optional-auto-fix-prs))
- [ ] `mise.local.toml` and `mise.local.lock` git-ignored; `mise run setup` works in a fresh clone with no `mise trust` step
- [ ] `mise doctor` clean; fresh-clone smoke test passes
- [ ] README + AGENTS.md/CLAUDE.md onboard a human and an agent per [`docs.md`](docs.md#audit-checklist) (install, setup, run-via-mise + discovery, hk if used, how to extend).
- [ ] Old managers (asdf/direnv/pre-commit/etc.) removed once verified

## Docs:

- [configuration](https://mise.jdx.dev/configuration.html)
- [faq](https://mise.jdx.dev/faq.html)
