# Tasks

## Rules

1. **Tasks are the one source of truth** for lint/test/build: local dev, hk and CI call the same names. Every repo exposes `setup`, `check` (alias `lint`) and `test`, and `build` and `dev` where
   they apply; building one of these, follow [`reference-setup-and-patterns.md`](reference-setup-and-patterns.md#standard-tasks) unless the project has its own pattern. `check` goes through hk
   when the repo uses it ([`hk.md`](hk.md)); a `dev` that starts services follows [`dev.md`](dev.md).
2. **Namespace with colons** (`test:unit`); the bare group name runs the common, fast case. Test tasks: [`tests.md`](tests.md).
3. **Mind the lane** ([lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)): a fast-path task never `depends` on the slow path.
4. **TOML only up to 5 lines of script; longer logic is an executable file task** in `.config/mise/tasks/` (not `.mise/`, to keep the root small), unless the repo already has a scripts dir. The
   [shared task file](reference-setup-and-patterns.md#shared-task-files) is the exception: its tasks stay in one TOML file, so a reader has one place to look.
5. **Every task has a `description`.** Internal helpers get `hide = true`.
6. **`depends` for order, `sources` for skip-if-unchanged.** Add explicit `outputs` when the artifact's existence matters: the internal marker tracks inputs only, so a deleted `dist/` still skips.
7. **Scope `env` and `tools` to the task** when only it needs them (`env.FOO = "1"`, `tools = { rust = "1" }`, both tables). A task's `env` and `tools` are **not** passed to its `depends`. To run
   sub-tasks sequentially in position with per-step `args` or `env` overrides, use task refs in `run`:
   `run = ["echo start", { task = "db:migrate", env = { APP_DB = "e2e.db" } }, { task = "db:seed", args = ["{{usage.seed}}"], env = { APP_DB = "e2e.db" } }]` (or `{ tasks = [...] }` in parallel).
   Static values shared between tasks go in `[vars]` ([`env.md`](env.md)).
8. **Input through the `usage` spec** (built in; not the deprecated `{{arg()}}`/`{{option()}}`/`{{flag()}}`). Values arrive as `$usage_<name>` and, in a TOML `run`, as `{{usage.<name>}}`. The
   `check` task in [`assets/mise.toml`](../assets/mise.toml) is a worked example. File-task bodies are not Tera-rendered (read `$usage_<name>`, not `{{usage.<name>}}`). Add `choices` for small
   static sets or `complete "<name>" run="<one-liner>"` for dynamic lists; don't enumerate lists that will grow. Handwritten
   completion scripts only on request, under `.config/mise/completion/` (a convention; mise doesn't load it).
9. **Gate destructive tasks with `confirm = "…"`.** `depends` run before the prompt, so keep side effects out of them. In CI mise answers yes itself; elsewhere without a terminal pass `-y`
   **before** the task name.
10. **A grouping task lists its important steps in its own `depends`**, transitive ones too, so a reader sees what runs: `dev:setup` lists `db:migrate`, `jobs:setup` and `db:seed`, though the last
    two already depend on `db:migrate`. A minor transitive step may stay out; one that changes what the others see may not.

## Several tasks in one call

`mise run lint ::: build` runs both side by side in one mise run. Nice to have for a person, a script or a CI step that needs more than one task:

- **It is faster than two calls**, and a dependency that both name in `depends` runs once (`deps` installs one time, before both).
- **Order still holds:** `wait_for = ["lint"]` makes `test` wait only when `lint` is in the same call.
- **Flags go to the task before the next `:::`:** `mise run check --all ::: build`.
- **Not for two tasks that call `deps` as a step of `run`**, as the cached test tasks do: a step is not shared, so both install at the same time. Use `test:all`, which runs them in order.

## Gotchas

- **`{{usage.X}}` only in run-time fields** (`run`, `confirm`, `sources`/`outputs`, `depends` args). In `description` it fails ``Variable `usage` is not defined`` and breaks `mise run` and
  `mise tasks` for every task.
- **`skip_if = "<shell test>"`** (exit 0 = skip) suits a one-off `setup:*` step; it skips only the task's own `run`, not its `depends`.
- **`lock`** (2026.11.0+) serializes runs that name the same lock: a string is machine-wide (a template since 2026.11.9, e.g. `"db-{{ config_root | hash(len=8) }}"` for one checkout), `true` covers
  the repo and its worktrees. Only for a resource worktrees can't each have (a simulator, a device, a shared remote DB), or on request.
- **`cache = { enabled = true, sandbox = true }`** (2026.11.14+, experimental, Linux only) fails a task that reads outside `sources` or writes outside `outputs`; it also blocks network and `/tmp`.
- **`--output summary`** (2026.11.2+) prints one line per passed task and the full output of a failed one, good for agents and CI; give long-running tasks `output = "interleave"`. `task.quiet` hides
  mise's own prefixes (the `quiet` mode is deprecated). `raw = true` bypasses secret redaction: never in a task that sees secrets.
- **A cached task that `depends` on a task with `sources` and no cache runs each time that dependency ran** ("dependency completed without a cache key"). Make the dependency the first step of `run`:
  `run = [{ task = "deps" }, "…"]`.
- **`--force` and `--task-cache` do not reach a `mise run` inside a script:** the inner tasks are skipped as up to date, and the run passes. Call a task as a step (`{ task = "test:unit" }`), or set
  `MISE_TASK_CACHE=write-only`, which every level reads.
- The Tera function `task_source_files` lists a task's `sources` ([templates](https://mise.jdx.dev/templates.html#additional-mise-functions)).

## Watch

`mise watch <task>` re-runs a task when its `sources` change; it needs `watchexec` in `[tools]`. `-r` restarts a server; `mise watch test --once` (2026.10.25+) waits for one change, runs once and
exits with its status (scripts, agents). Wrap it in a task with a standard name, e.g. `test:watch` running `mise watch test`. A server that should run in the background, restart after a crash or
start with its services is a daemon instead ([`dev.md`](dev.md)).
