# Mise-fy an existing project

Convert toward the target in [`reference-setup-and-patterns.md`](reference-setup-and-patterns.md) and [`assets/mise.toml`](../assets/mise.toml). Lay down every top-level section even where a
project has little for it yet, so extending the pattern is the easy path. Make the project portable: never work around a problem in the user's global config. Copied assets must not mention this
skill.

**First, open a to-do list** with your harness's to-do or task tool; with none, write the checklist in the chat. One item per step below, and one per box of the [audit checklist](#audit-checklist).
Close an item only with its proof: a command and its result, a file you read, or why it does not apply. An item you did not do stays open, and the final report names it.

## 1. Inventory

- **How the project runs:** the development/contributing parts of README, AGENTS.md, CLAUDE.md, and what they reference.
- **Tools:** install docs, `.tool-versions`, `.nvmrc`/`.node-version`, `.python-version`, `.ruby-version`, `Brewfile`; the versions in use; whether it needs Docker or Podman, and whether that
  is installed. Flag tools not everyone needs and place them by [the lazy order](tools.md#lazy-install-for-uncommon-tools).
- **Lockfile platforms:** default macOS arm64 + Linux. Interactive: ask about Windows (`windows-x64`) or Alpine (`linux-x64-musl`) contributors, runners or images. Autonomous: keep the default and
  say so.
- **Tasks:** Makefile, package.json scripts, CI steps, README commands. A watch loop (`nodemon`, `--watch`, `cargo watch`) becomes `mise watch` + accurate `sources` ([`tasks.md`](tasks.md#watch)),
  or a daemon for a background server.
- **Services:** compose files, Procfiles, `docker run` lines, `DATABASE_URL`/`REDIS_URL` in `.env.example`, "start Postgres" steps: each service's version and how the app finds it.
- **Env and secrets:** per the [env audit](env-and-secrets.md#audit). Never print an env file, also not now: list key names only.
- **Worktrees:** the git-ignored files that the project needs to run (`git status --short --ignored` in a working checkout), and any script or harness config that copies them today.
- **Tests:** the runners, what each group of tests needs to run (nothing, services, a browser, a live API), and how long it takes.
- **CI and hooks:** what runs today, and what to add ([`ci.md`](ci.md)). A `grep` check, a one-rule lint plugin or a "never use X" line in the docs may become an ast-grep rule
  ([Rules of your own](linters.md#rules-of-your-own-ast-grep)).

## 2. Plan

Ask the user how open they are to a big-bang change versus a gradual one (mise beside the old managers for a while), and settle per area what converts and how. With no one to ask: gradual, old
managers kept, open decisions listed at the end. Suggest additions (hk, [linters](linters.md)) where they fit. Services map per [`dev.md`](dev.md): an existing compose file stays as one compose
daemon. A monorepo gets one root `mise.toml`; a `mise.toml` per app folder only where the apps have their own tools or setup steps, or the user asks for it
([Monorepo](reference-setup-and-patterns.md#monorepo)).

**Pick how far the services go**, with the user. Each level adds to the one before, so a repo that stops early needs no rework later:

1. **Run** ([`dev.md`](dev.md)): the repo's services start with one command, and each HTTP service has a name. Every project with services takes it.
2. **Containers** ([`dev/compose.md`](dev/compose.md)): only when a service runs in a container.
3. **Connect** ([`dev/connect.md`](dev/connect.md)): only when a service calls another one, in this repo or in another repo. A container that calls the host is its own level
   ([`dev/connect-containers.md`](dev/connect-containers.md)): name it in the summary, and apply it only when the user asks.

Name the levels the project did not take in the summary, so the user knows they exist.

**Pick the kinds of tests and where each runs**, with the user and with measured times ([`tests.md`](tests.md#the-model)).

## 3. Convert

Per area, by the matching reference. Remove old managers only after the mise path is verified. A script or a Makefile target that a task or a daemon replaces calls the mise task or goes: never
leave one that no longer runs, or that starts the app another way.

## 4. Verify

`mise install`, then `mise lock` (on a new config, `mise lock` alone fails with "not trusted"); `mise doctor` clean (in a shell with no `mise activate` it always reports "mise is not
activated": that one is about the shell); `mise config explain` shows no unknown or deprecated key; every standard task green. **Fresh-clone smoke test:** clone into a temp dir and run
`MISE_LOCKED=1 mise install --include-lazy && mise run setup && mise run check`: green with no manual step, `git status` clean (every tool locked, setup didn't rewrite the lock). With services,
`mise run dev` there, and a second run changes nothing.

- **A machine whose global mise config has tools fails the locked install** ("`<tool>` is not in the lockfile"). Run the test with
  `MISE_IGNORED_CONFIG_PATHS="$HOME/.config/mise/config.toml"`: a variable for this run, not a change to the user's config.
- **With services, the clone is a second clone, not a worktree.** Run the three commands one by one: after the locked install and before `mise run setup`, its `mise.local.toml` gives it its own
  `namespace` and `label` ([`dev/trouble.md`](dev/trouble.md#limits)), and nothing else. Its port-block daemons ask for the ports of the main checkout: stop the main checkout's stack for the test.
  (why: a daemon block in `mise.local.toml` replaces the whole declaration and moves its tool to a `mise.local.lock`, so the locked install fails and the tree is not clean.)

Trust: the first `mise run`/`install`/`exec` trusts a fresh clone, and linked worktrees share it. A bare repo has no main checkout: `mise trust --worktrees` (2026.11.15+) covers every worktree.

## 5. Document

README and AGENTS.md per [`docs.md`](docs.md), its [Keep them true](docs.md#keep-them-true) check included.

## 6. Retrospective lint

Hooks gate only future commits, so the old tree ambushes the next person to touch it. Show the scope with `mise run check --ci --all` (report only). Never `--fix` blindly.

- **Small, safe fixes:** commit safe `--all --fix` output separately and fill `typos`/`betterleaks` ignore configs with confirmed false positives.
- **Hard-to-fix or large backlogs -> baseline (hk 2.18.0+):** for steps with a `diagnostic_format`, suggest baselining existing findings (`hk check --all --profile ci --update-baseline`, placed at
  `.config/hk-baseline.json` via root `baseline = ".config/hk-baseline.json"` when linter configs live in `.config/`). PR checks (`--pr`) and `--all` sweeps then stay green and fail only on new
  findings; verify `mise run check --ci --all` passes after creating the baseline.
- **A known vulnerability is not lint debt:** update the package or the tool. Baseline only one that has no fix yet, and name each in the report.
- **Interactive:** ask the user per bucket whether to fix now (subagent triage or hand-off prompt), baseline existing debt, or leave `--all` red until cleaned up.
- **Unattended:** baseline hard or large `diagnostic_format` debt directly (`hk check --all --profile ci --update-baseline`), commit the baseline, verify `mise run check --ci --all` passes (reporting
  any remaining non-`diagnostic_format` failures that cannot be baselined), and include exact commands in the final report for the user to verify (`mise run check --ci --all`), prune fixed items
  (`hk check --all --profile ci --prune-baseline`), or inspect the full backlog (`hk check --all --profile ci --no-baseline`).

## Audit checklist

- [ ] Every runtime in `[tools]`, pinned by policy; old version files gone (once verified; the gradual path keeps them, as an open call); lazy tools placed
- [ ] `mise.lock` and its sidecars committed, current revision, `lockfile_platforms` set, `mise-lock` gate in hk
- [ ] Prerequisites and proofs of setup as `[doctor.checks]`, run by setup before the stamp; each must-have of `dev` as a `doctor:<name>` task; no `sudo` in any task
- [ ] `shared.toml` holds the tasks that the list gives this repo, no more and no fewer, and each task in it (and in `connect.toml`, `secrets.toml` where used) equals the asset's
      ([shared task files](reference-setup-and-patterns.md#shared-task-files)); `mise.toml` links to the folder with `[task_config] includes`, and no repo detail is in a shared file
- [ ] `[env]` replaces `.envrc` and exports; shell `${VAR:-default}` fallbacks become `{ default = … }`; secrets redacted; `.env` files pass the [env audit](env-and-secrets.md#audit),
      and none sets a key that mise exports ([where a key goes](env-and-secrets.md#where-a-key-goes))
- [ ] Tasks migrated; lanes respected (only a cached `deps` crosses); watchers replaced
- [ ] Local services: the checklist of each level the project took, its run boxes included: [`dev.md`](dev.md#checklist), [`dev/compose.md`](dev/compose.md#checklist),
      [`dev/connect.md`](dev/connect.md#checklist), and [`dev/connect-containers.md`](dev/connect-containers.md#checklist) where the user asked for that level
- [ ] hk with a CI counterpart (annotations come by default; `--sarif` upload where Code Scanning is used; `diagnostic_format` maximized); `hk.pkl`, linter configs and the setup stamp under `.config/`
- [ ] Each check in one tier of `hk.pkl` ([where a check goes](hk.md#where-a-check-goes)); `mise run ci` passes, and `mise run check --step <name> --all` runs each CI gate
- [ ] Each commit gate timed on a usual commit, and the slow or low-yield ones moved to `pushGates` ([what a commit runs](hk.md))
- [ ] Tests: the [checklist](tests.md#checklist) of the tests page, its run boxes included
- [ ] Retrospective lint run, baselined (and verified green with `mise run check --ci --all`), or handed over
- [ ] CI on `jdx/mise-action`; every `run:` is plumbing or a `mise run` line that passes as typed on a laptop ([the same commands](ci.md#the-same-commands)); auto-fix variant decided
      ([`ci/github.md`](ci/github.md#optional-auto-fix-prs))
- [ ] `mise.local.toml` and `mise.local.lock` git-ignored; fresh-clone smoke test passes with no `mise trust` step
- [ ] **Run:** `git worktree add`, then `mise run setup` and `mise run test` in it, pass with no file copied by hand ([Worktrees](reference-setup-and-patterns.md#worktrees))
- [ ] README and AGENTS.md per [`docs.md`](docs.md), read line by line against the repo ([Keep them true](docs.md#keep-them-true)); no `CLAUDE.md` added
