# Tests

Start from the `test` tasks of [assets/mise.toml](../assets/mise.toml) (Node's own runner), or from [node.toml](../assets/tests/node.toml) (Vitest, Playwright), [rust.toml](../assets/tests/rust.toml)
(cargo-nextest) or [monorepo.toml](../assets/tests/monorepo.toml). Checked on mise 2026.12.18.

## The model

- **A kind** is a group of tests that need the same things to run. Each kind is one task, `test:<kind>`, and the only thing that a laptop, a hook and CI call.
- **`mise run test` runs the fast kinds, `mise run test:all` every kind.** Each is a list of task steps: a new kind goes in one of them or in both.
- **A pass is kept per content.** mise stores a pass under a hash of the task's `sources`, tools and arguments. The same content again, in any branch, worktree or CI machine, is skipped, and a failure
  is never kept. (why not a git diff: it answers "did this change?", not "did this pass?". It runs a kind again on every push of a branch, it trusts a `main` that may be red, and it needs a base that
  a shallow clone lacks.)
- **Three tools, one job each.** mise decides whether a kind runs, the test runner finds and spreads its tests, hk only starts `mise run test` at push. hk is no test runner: it sees one command that
  passed or failed. Its `test` step has no `glob`: hk passes no deleted files, so with a glob a change that only deletes a file runs nothing.

| Kind                              | Needs                                 | `test` | `test:all` | Push | PR         | Default branch, daily |
| --------------------------------- | ------------------------------------- | ------ | ---------- | ---- | ---------- | --------------------- |
| `test:unit`                       | nothing                               | yes    | yes        | yes  | yes        | yes                   |
| `test:integration`                | the local services                    |        | yes        |      | yes        | yes                   |
| `test:e2e`                        | the built app, a browser              |        | yes        |      | yes, split | yes                   |
| `test:slow`                       | minutes (ignored tests, large inputs) |        | yes        |      |            | yes                   |
| `test:live`                       | a real API, a secret, or money        |        |            |      |            | daily, or by hand     |
| `test:fuzz`, mutation, benchmarks | hours, or no clear end                |        |            |      |            | daily, or by hand     |

A project has only the kinds it has tests for: one kind and one `test` task is a complete setup.

## Ask, then measure

Interactive: ask which kinds the project has and which ones guard a push, with the measured time of each in the question. Unattended: the table above, and the times in the report.

- **No test runs at commit, and the fast kinds run at push**, inside the [time target of the whole push](hk.md#where-a-check-goes), which the linters share.
- **Over the target**, in this order: spread the tests over the cores, then move the slow tests to a slow kind. Still over: keep the kind at push, and tell the user how long it takes.
- **Under it with integration tests?** Offer them for the push: put the kind in the fast list.

## Rules for a cached kind

1. **`min_version = "2026.12.18"` or later.** (why: before it, a task with `!@gitignore` in a worktree under a git-ignored folder, e.g. `.claude/worktrees/`, matches no file and a broken test passes
   as "up-to-date".) The author has an older mise? Ask them to update, or leave out `sources`, `outputs` and `cache`: the kind then runs every time. One case is left on every version: a copy of the
   repo with no `.git`, inside a git-ignored folder. Test a copy outside the repo, or in a real worktree.
2. **`sources` start from every file, then exclude**: `["**", "!@gitignore", "!**/*.md"]`. A list of the folders you know misses the next one, and the test passes without running. Exclude only
   what no test of the kind can read; drop `!**/*.md` when a test reads a doc.
3. **Exclusions go last.** Each one drops files only from the entries before it, and a folder named after `!@gitignore` makes mise walk `node_modules` on every run (a skip took 1s in place of 0.04s).
4. **`!@gitignore` is not optional.** Without it `**` takes in `.git`, `node_modules` and `target`, and no other checkout ever matches.
5. **`cache = { enabled = true }` with `outputs = []`**, under `experimental = true`. A file that a later step needs goes in `outputs` (`["coverage/**"]` for an upload in CI): a skipped run then
   brings it back.
6. **Install in `run`, not in `depends`**: `run = [{ task = "deps" }, "vitest run"]`. (why: a dependency that ran gives the test no cache key, and on a CI machine `deps` always runs. As a step it runs
   only when the tests do, so a skipped kind installs nothing.) Two kinds that install must not start side by side: `test` lists them as steps, which run in order.
7. **What the hash cannot see is added to it, or the kind is not cached.** It holds file contents, mise's tools, the arguments, and the task's own `env`. It does not hold:
   - **file permissions**: a script that lost its executable bit passes. A kind that starts the repo's own scripts adds `command_inputs = ["find scripts hooks -type f -perm -u+x | sort"]` to `cache`.
   - **a runtime from outside mise** (rustup, a CI matrix, uv's own Python): `command_inputs = ["rustc -vV"]`, or its variable in `cache.env`.
   - **a variable that changes the result** (`RUSTFLAGS`, `PYTEST_ADDOPTS`): `cache.env`.
   - **git-ignored files** (`.env.local`): `mise run --force test:unit` after a change.
   - **the installed packages of a repo with no lockfile**: a new release changes the result, and no file. Commit a lockfile, or say in the report that only the daily run catches it.
   - **the network and live services**: no `sources`. A test that downloads something is `test:live`, not `test:unit`, else a push fails when the network does.
8. **A part of a kind never counts as the whole.** Arguments are in the hash, so `--shard=1/2` and `-k name` get their own record. A stray `.only` is not: make it fail on the laptop too
   ([Runners](#runners)). A task that narrows inside `run` (`test:changed`) has no `sources`.
9. **Never put `global_inputs` in `[task_config]`.** It gives `sources` to every task: `test`, `dev` and `setup` then skip themselves, and pass. Shared files go in a named group
   ([monorepo.toml](../assets/tests/monorepo.toml)).

**A kind that runs again with nothing changed** has a test that writes into the repo (`git status` after the run; use a temp folder), or a worktree folder that git does not ignore (add it to
`.gitignore`).

## Move existing tests

1. **List every test command first**: package scripts, Makefile, and each CI workflow. Type tests, doctests, shell completions and nightly runs hide there.
2. **Count before and after.** Same number passed, skipped and ignored, per kind. A difference is explained in the report.
3. **Break one test of each kind, and see it fail**, with the old command too. (why: in one library the type tests could not fail, because the `tsconfig.json` in use did not include them.) One that
   cannot fail is a finding for the user.
4. **Read the skipped tests.** A test that skips itself when a program is missing passes on the machine that lacks it: put the program in `[tools]`.
5. **Keep the version matrix** ([More cases](#more-cases)). The version must reach the hash: through mise's `[tools]`, or as a variable in the task's `env`.
6. **Keep the job names that a ruleset may require**, or say in the report which name to require now.

## Runners

The runner owns the tests inside a kind. **Every kind splits with `--shard=1/2`**, whatever its runner calls it. Arguments after the task name go to the end of the last command of `run`; a runner that
needs another flag, or needs it before its files, declares `--shard` in the task's `usage`, as the Node and Rust examples do.

| Runner        | One slice                                                                               | Only what a change touches                                                                                                      | Watch out                                                                                                                                                            |
| ------------- | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `node --test` | `--test-shard=1/2`, before the files: a flag after them is ignored, and every test runs | none                                                                                                                            | with no path it runs every folder named `test`, `test/integration` too: give each kind its glob                                                                      |
| Vitest        | `--shard=1/2`, by file                                                                  | `--changed=<base>`, follows imports, so it misses a file that a test reads from disk: for a quick look on a laptop, never in CI | `--allowOnly=false`: outside CI a stray `.only` passes. `--typecheck` checks only the files of its `tsconfig`. Fails when there is no test yet (`--passWithNoTests`) |
| Playwright    | `--shard=1/2`                                                                           | `--only-changed`, a guess per its docs                                                                                          | `forbidOnly: true` and `fullyParallel: true` in the config; without the second it splits by file. Don't cache its browsers, the download is as fast as the restore   |
| cargo-nextest | `--partition slice:1/2`                                                                 | none                                                                                                                            | runs no doctests: `test:doc` is its own kind. Exits 4 when a filter matches nothing (`--no-tests=pass`)                                                              |
| `go test`     | none                                                                                    | its own cache, per package                                                                                                      | the kind takes `sources` and `cache` as any other, for a skip that starts no compiler. Go remembers passes too: a forced run needs `-count=1`                        |
| pytest        | `pytest-split`, or mise's `shard` (see below)                                           | none that is safe                                                                                                               | `-n auto` (pytest-xdist) uses every core, once the tests share no state. Read `addopts` in its config: it may leave tests out                                        |

- **Split with the runner's flag, not with mise's.** `mise run --shard 1/4` deals out whole files by name. On six random layouts of 24 Playwright files the slowest of four machines took 3.6s with
  Playwright's split and 4.0 to 6.2s with mise's; with Vitest, which also splits by file, the two were level. mise's experimental `shard` key is for a runner that has no split.
- **Rust: one kind for the whole workspace.** Running only the touched crates saved about 0.4 of 1.5 seconds on 8 small crates, for one more thing to maintain. Look at it again when a warm run of the
  whole workspace takes longer than the push target.
- **A flaky test is fixed or skipped with an issue, not retried in general.** (why: a pass is kept, so a lucky one hides the failure until the next daily run.)

## Monorepo

[monorepo.toml](../assets/tests/monorepo.toml) gives every app's `test:unit` the same `sources` once, and an app adds only its command. `^**` stands for the files of the packages that the app depends
on, from the Cargo, pnpm, uv or Go manifests: a change in `ui` runs `ui` and the apps that use it. A link that no manifest shows (a client that reads the API's schema) goes in that app's own
`sources`: `["@group:root", "**", "^**", "../api/openapi.json", "!@gitignore"]`.

**The repo already has Nx or Turborepo? Keep it, inside the kind:** `run = "nx run-many -t test"`, and its own cache skips the packages that did not change. Never `nx affected` or `turbo --affected`
in a kind with `sources`: it tests a part, and mise remembers a pass of the whole. Their package scripts often call it.

`mise run --affected 'test:*'` picks by git diff instead. Use it only when experimental features are out of the question. Its traps: a root `package.json` with a `name` owns every root file, so a
change to `mise.toml` selects nothing; a `test` task that lists its kinds in `depends` runs all of them; and the default branch must run everything.

## CI

The `tests` job of [check.yml](../assets/.github/workflows/check.yml): one matrix line is one machine, and the line is the command a laptop runs.

- **Require the check `test`, not the matrix lines.** It passes only when every line did, and its name stays when you split a kind. (why: a renamed or removed required check blocks each PR, and a
  check that is skipped counts as passed.)
- **PRs skip what already passed; the default branch and the daily run test everything**, with `MISE_TASK_CACHE=write-only`. The safety net for a `sources` list that misses a file, and for a flaky
  pass. The user wants no repeat there either? Their call: say that a wrong skip then stays unnoticed. Not with `--force`: it does not reach a task that calls `mise run` itself, and the job
  then passes without a test. A runner with its own cache needs its own switch too (`go test -count=1`).
- **A kind that skips PRs** is a job of its own that `test` does not need, with `if: ${{ github.event_name == 'schedule' }}` for daily, or `!= 'pull_request'` to add the default branch.
- **Split when the tests take longer than the setup.** Each machine pays for checkout and install again. Measure first, and add one line at a time.
- **`test:all` and the matrix list the same kinds.** `mise run ci` on a laptop runs the first, CI the second.
- **A slow kind in the matrix takes a machine even when it is skipped**, for the seconds of the setup. That is the price of having no job that plans the others.

### More cases

The answer is a line of the matrix, a flag or a task: never a second script for CI.

| Case                                     | Do                                                                                                                                                                 |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Split a slow kind                        | one line per share: `test:e2e --shard=1/2`, `test:e2e --shard=2/2`                                                                                                 |
| Another version                          | `node = ["24", "22"]` in `[tools]` (the first is the default), and the line `--tool node@22 test:unit`. A version that `mise.lock` lacks fails under `MISE_LOCKED` |
| Another system                           | an `os` on every line, `runs-on: ${{ matrix.os }}`                                                                                                                 |
| A kind needs the local services          | `setup: true` on its line: the job runs `mise run setup` first                                                                                                     |
| CI runs in a container                   | names under `*.localhost` do not resolve there: install `libnss-myhostname`                                                                                        |
| Only one test, on a laptop               | Vitest, Playwright, nextest: `mise run test:unit <file or name>`                                                                                                   |
| Browser tests against a deployed preview | its address in a variable, and no `sources`: the app under test is not in the hash                                                                                 |
| A failed browser test in CI              | `trace: "retain-on-failure"` in the Playwright config; the job uploads `test-results`                                                                              |
| A merge queue                            | `merge_group:` under `on:`, else the required check never reports. It runs everything, as the default branch does                                                  |
| A new kind                               | a task `test:<kind>`, a step in `test:all` (and in `test` when it is fast), a line in the matrix                                                                   |

### What to cache

| What                                | Saves                                     | Who may write it                                                                                       |
| ----------------------------------- | ----------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| Test results (`task-artifacts`)     | the install and the run; a few KB         | every run: GitHub keeps what a PR writes away from other branches                                      |
| mise downloads (`downloads-cas`)    | tool downloads                            | every run: checked against `mise.lock`                                                                 |
| npm's `~/.npm`                      | package downloads                         | every run: `npm ci` checks each package against the lockfile                                           |
| pnpm's store, `~/.cargo`, `target/` | downloads, and for `target/` the compile  | **the default branch only** (`Swatinem/rust-cache`: `save-if: ${{ github.ref == 'refs/heads/main' }}`) |

- **cargo and pnpm use a tampered package from their cache without a word**, with `--locked` and `--frozen-lockfile` too (tested with cargo 1.100 and pnpm 10.34; pnpm notices only a file with a new
  date). Hence the last row.
- **Keep a cache only when the restore beats the download**, measured on the runner. T3 Code stopped saving several caches
  [that cost more than they saved](https://github.com/pingdotgg/t3code/pull/65056). A new cache is the exception, not the default.
- **A release build reads none of these.**
- **Results do not move between a Mac and Linux:** the system is in the hash. A shared server ([remote cache](https://mise.jdx.dev/tasks/remote-cache.html)) helps only a team on one platform.
- **Rust in many worktrees:** each new one compiles from zero. [mbx](https://github.com/jdx/mr-boxington), by mise's author, shares the compiled crates (a fresh worktree: 5.1s to 1.7s on 8 small
  crates): `rust = { version = "1", mr_boxington = true }`. It is a few months old and takes disk space: offer it, don't add it.

## Checklist

- [ ] **Run:** `mise run test` twice: the second run skips every cached kind
- [ ] The number of tests is the same as with the old commands
- [ ] **Run:** break one test of each kind, run twice: both runs fail. Put it back: skipped again
- [ ] **Run:** the same break in a worktree at the place where the user's tools make them: it fails there too
- [ ] **Run:** delete a source file that a test imports: the kind runs. Change a README: it does not
- [ ] **Run:** in a monorepo, change a shared package: the apps that use it run, the others do not
- [ ] Commit hook and push hook timed on a usual change; the times are in the report
- [ ] **Run:** `mise run --force test` runs every fast kind, with nothing changed
- [ ] The required check is `test`; the first PR shows it, and a PR with a broken test is red
