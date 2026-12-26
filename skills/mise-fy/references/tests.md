# Tests

Start from the `test` tasks of [assets/mise.toml](../assets/mise.toml) (Node's own runner), or from [node.toml](../assets/tests/node.toml) (Vitest, Playwright), [rust.toml](../assets/tests/rust.toml)
(cargo-nextest) or [monorepo.toml](../assets/tests/monorepo.toml). Checked on mise 2026.12.18.

## The model

- **A kind** is a group of tests that need the same things to run. Each kind is one task, `test:<kind>`. A laptop, the push hook and CI all call that task, with the same flags
  ([the test jobs](ci/github.md#the-test-jobs): one matrix line is one `mise run` line).
- **`test` runs the fast kinds, `test:all` every kind.** Both are lists of task steps. `mise run ci` runs every check, then `test:all`.
- **A pass is kept per content.** mise stores a pass under a hash of the task's `sources`, tools and arguments. The same content again, in any branch, worktree or CI machine, is skipped. A failure is
  never kept.
- **mise decides whether a kind runs; the test runner finds, spreads and splits its tests.** hk only starts `mise run test` at push ([where a check goes](hk.md#where-a-check-goes)).

| Kind                    | Needs                          | `test`, push | `test:all`, `ci` | PR  | Default branch, daily |
| ----------------------- | ------------------------------ | ------------ | ---------------- | --- | --------------------- |
| `test:unit`             | nothing                        | yes          | yes              | yes | yes                   |
| `test:integration`      | the local services             |              | yes              | yes | yes                   |
| `test:e2e`              | the built app, a browser       |              | yes              | yes | yes                   |
| `test:slow`             | minutes                        |              | yes              |     | yes                   |
| `test:live`             | a real API, a secret, or money |              |                  |     | daily, or by hand     |
| `test:fuzz`, benchmarks | hours, or no clear end         |              |                  |     | daily, or by hand     |

A project has only the kinds it has tests for: one kind and one `test` task is a complete setup. A new kind is a task, a step in `test:all` (and in `test` when it is fast), and a line in the matrix.

**Which kinds guard a push?** Interactive: ask, with the measured time of each in the question. Unattended: the table, and the times in the report. The push has one
[time target](hk.md#where-a-check-goes) for checks and tests together. Over it: spread the tests over the cores, then move the slow ones to a slow kind. Still over: keep the kind at push, and tell the
user how long it takes.

## Rules for a cached kind

1. **`min_version = "2026.12.18"` or later.** (why: before it, a broken test in a worktree under a git-ignored folder, e.g. `.claude/worktrees/`, passes as "up-to-date".) The author has an older mise?
   Ask them to update, or leave out `sources`, `outputs` and `cache`: the kind then runs every time. On every version, a copy of the repo with no `.git` in such a folder still does it: test in a real
   worktree.
2. **`sources` start from every file, then exclude**: `["**", "!@gitignore", "!**/*.md"]`. A list of the folders you know misses the next one, and the test passes without running. Exclude only
   what no test of the kind can read; drop `!**/*.md` when a test reads a doc.
3. **Exclusions go last**: each one drops files only from the entries before it. A folder named after `!@gitignore` makes mise walk `node_modules` on every run.
4. **`!@gitignore` is not optional.** Without it `**` takes in `.git`, `node_modules` and `target`, and no other checkout ever matches.
5. **`cache = { enabled = true }` with `outputs = []`**, under `experimental = true`. A file that a later step needs goes in `outputs` (`["coverage/**"]`): a skipped run then brings it back.
6. **Install in `run`, not in `depends`**: `run = [{ task = "deps" }, "vitest run"]`. (why: a dependency that ran gives the test no cache key, and on a CI machine `deps` always runs.) Two kinds that
   install must not start side by side: `test` lists them as steps, which run in order. A skipped kind installs nothing: a later CI step
   that needs the packages calls `mise run deps` first.
7. **What the hash cannot see is added to it, or the kind is not cached.** It holds file contents, mise's tools, the arguments, and the task's own `env`, but not:
   - **file permissions**: a kind that starts the repo's own scripts adds `command_inputs = ["find scripts hooks -type f -perm -u+x | sort"]` to `cache`.
   - **a runtime from outside mise** (rustup, uv's own Python): `command_inputs = ["rustc -vV"]`, or its variable in `cache.env`.
   - **a variable that changes the result** (`RUSTFLAGS`, `PYTEST_ADDOPTS`): `cache.env`.
   - **git-ignored files** (`.env.local`): `mise run --force test:unit` after a change.
   - **new package releases in a repo with no lockfile**: commit a lockfile, or say in the report that only the daily run catches them.
   - **the network and live services**: no `sources`. A test that downloads something is `test:live`, else a push fails when the network does.
8. **A part of a kind never counts as the whole.** Arguments are in the hash, so `--shard=1/2` gets its own record. A stray `.only` is not: make it fail on the laptop too ([Runners](#runners)). A task
   that narrows inside `run` (`test:changed`, `nx affected`) has no `sources`.
9. **Never put `global_inputs` in `[task_config]`.** It gives `sources` to every task: `test`, `dev` and `setup` then skip themselves, and pass. Shared files go in a named group
   ([monorepo.toml](../assets/tests/monorepo.toml)).

**A kind that runs again with nothing changed** has a test that writes into the repo (use a temp folder), or a worktree folder that git does not ignore (add it to `.gitignore`).

## Move existing tests

1. **List every test command first**: package scripts, Makefile, and each CI workflow. Type tests, doctests, shell completions and nightly runs hide there.
2. **Count before and after.** Same number passed, skipped and ignored, per kind. A difference is explained in the report.
3. **Break one test of each kind, and see it fail**, with the old command too: type tests that the `tsconfig.json` leaves out cannot fail. One that cannot is a finding for the user.
4. **Read the skipped tests.** A test that skips itself when a program is missing passes on the machine that lacks it: put the program in `[tools]`.

## Runners

**Every kind whose runner can split takes `--shard=1/2`**, whatever the runner calls it; a type check stays whole. A file or a name after the task runs only that: `mise run test:unit <file>`. Both go
to the end of the last command of `run`; a runner that needs another flag, or needs it before its files, declares them in the task's `usage`, as the Node and Rust examples do. mise's own `--shard` is
for a runner that cannot split.

| Runner        | Its own split                                             | Watch out                                                                                                                                                                                                                                                            |
| ------------- | --------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `node --test` | `--test-shard=1/2`, ignored when it comes after the files | with no path it runs every folder named `test`, `test/integration` too: give each kind its glob                                                                                                                                                                      |
| Vitest        | `--shard=1/2`                                             | `--allowOnly=false`: outside CI a stray `.only` passes. `--changed` misses a file that a test reads from disk: for a quick look, never in CI. No test yet: `--passWithNoTests`                                                                                       |
| Playwright    | `--shard=1/2`                                             | runs `*.test.*` files too, so its `sources` exclude unit tests by folder. `forbidOnly: true`, and `fullyParallel: true`, else it splits by file. `trace: "retain-on-failure"` for CI to upload. Against a deployed preview: no `sources`, the app is not in the hash |
| cargo-nextest | `--partition slice:1/2`                                   | runs no doctests: `test:doc` is its own kind. Exits 4 when a filter matches nothing (`--no-tests=pass`). One kind for the whole workspace                                                                                                                            |
| `go test`     | none                                                      | `sources` and `cache` as any other kind. Go remembers passes too: a forced run needs `-count=1`                                                                                                                                                                      |
| pytest        | `pytest-split`                                            | `-n auto` (pytest-xdist) once the tests share no state. Read `addopts` in its config: it may leave tests out                                                                                                                                                         |

**A flaky test is fixed or skipped with an issue, not retried in general.** (why: a pass is kept, so a lucky one hides the failure until the next daily run.)

## Monorepo

[monorepo.toml](../assets/tests/monorepo.toml) gives every app's `test:unit` the same `sources` once, and an app adds only its command. `^**` stands for the files of the packages that the app depends
on: a change in `ui` runs `ui` and the apps that use it. A link that no manifest shows (a client that reads the API's schema) goes in that app's own `sources`:
`["@group:root", "**", "^**", "../api/openapi.json", "!@gitignore"]`.

- **The repo already has Nx or Turborepo? Keep it, inside the kind:** `run = "nx run-many -t test"`, with `sources` and `cache` as any other: mise skips the whole, Nx the packages that did not change.
  Never `nx affected` or `turbo --affected` there, which its package scripts often call.
- **`mise run --affected 'test:*'`** picks by git diff instead: only when experimental features are out of the question. A root `package.json` with a `name` then owns every root file, so a change to
  `mise.toml` selects nothing.

## Checklist

- [ ] **Run:** `mise run test` twice: the second run skips every cached kind. `mise run --force test` runs them all
- [ ] The number of tests is the same as with the old commands
- [ ] **Run:** break one test of each kind, run twice: both runs fail. The same in a worktree, at the place where the user's tools make them. Put it back: skipped again
- [ ] **Run:** delete a source file that a test imports: the kind runs. Change a README: it does not
- [ ] **Run:** in a monorepo, change a shared package: the apps that use it run, the others do not
- [ ] **Run:** each line of the CI matrix, typed on the laptop as `mise run <line>`
- [ ] Commit hook and push hook timed on a usual change; the times are in the report
