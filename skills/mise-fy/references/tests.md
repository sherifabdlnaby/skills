# Tests

Start from the `test` tasks of [assets/mise.toml](../assets/mise.toml) (Node's own runner), or from [node.toml](../assets/tests/node.toml) (Vitest, Playwright), [rust.toml](../assets/tests/rust.toml)
(cargo-nextest) or [monorepo.toml](../assets/tests/monorepo.toml). Checked on mise 2026.12.18.

## The model

- **A kind** is a group of tests that need the same things to run. Each kind is one task, `test:<kind>`, and the only thing that a laptop, a hook and CI call.
- **`mise run test` runs the fast kinds, `--all` adds the slow ones.** Which kind is fast is the one list in the `test` task.
- **A pass is kept per content.** mise stores a pass under a hash of the task's `sources`, tools and arguments. The same content again, in any branch, worktree or CI machine, is skipped, and a failure
  is never kept. (why not a git diff: a diff against the last commit misses what the commit before it broke, a diff against `main` trusts a red `main`, and both need a base that a shallow clone
  lacks.)
- **Three tools, one job each.** mise decides whether a kind runs, the test runner finds and spreads its tests, hk only starts `mise run test` at push. hk is no test runner: it sees one command that
  passed or failed, and it passes no deleted files, so a change that only deletes a file runs nothing.

| Kind                              | Needs                                 | `test` | `test --all` | Push | PR         | Default branch, daily |
| --------------------------------- | ------------------------------------- | ------ | ------------ | ---- | ---------- | --------------------- |
| `test:unit`                       | nothing                               | yes    | yes          | yes  | yes        | yes                   |
| `test:integration`                | the local services                    |        | yes          |      | yes        | yes                   |
| `test:e2e`                        | the built app, a browser              |        | yes          |      | yes, split | yes                   |
| `test:slow`                       | minutes (ignored tests, large inputs) |        | yes          |      |            | yes                   |
| `test:live`                       | a real API, a secret, or money        |        |              |      |            | daily, or by hand     |
| `test:fuzz`, mutation, benchmarks | hours, or no clear end                |        |              |      |            | daily, or by hand     |

A project has only the kinds it has tests for: one kind and one `test` task is a complete setup.

## Ask, then measure

Interactive: ask which kinds the project has and which ones guard a push, with the measured time of each in the question. Unattended: the table above, and the times in the report.

- **A commit stays under about 3 seconds**, so no test runs there. **A push stays under about 30 seconds**: checks and fast kinds together, on a usual change.
- **Over the budget**, in this order: spread the tests over the cores, move the slow tests to a slow kind, then take the kind out of the push. CI runs it in every case.
- **Under it with integration tests?** Offer them for the push: put the kind in the fast list.

## Rules for a cached kind

1. **`min_version = "2026.12.18"` or later.** (why: before it, a task with `!@gitignore` in a worktree under a git-ignored folder, e.g. `.claude/worktrees/`, matches no file and a broken test passes
   as "up-to-date".) The author has an older mise? Ask them to update, or leave out `sources`, `outputs` and `cache`: the kind then runs every time.
2. **`sources` start from every file, then exclude**: `["**", "!@gitignore", "!**/*.md"]`. A list of the folders you know misses the next one, and the test passes without running. Exclude only
   what no test of the kind can read; drop `!**/*.md` when a test reads a doc.
3. **Exclusions go last.** Each one drops files only from the entries before it.
4. **`!@gitignore` is not optional.** Without it `**` takes in `.git`, `node_modules` and `target`, and no other checkout ever matches.
5. **`outputs = []` with `cache = { enabled = true }`**, under `experimental = true`.
6. **Install in `run`, not in `depends`**: `run = [{ task = "deps" }, "vitest run"]`. (why: a dependency that ran gives the test no cache key, and on a CI machine `deps` always runs. As a step it runs
   only when the tests do, so a skipped kind installs nothing.) Two kinds that install must not start side by side: `test` runs them with `-j1`.
7. **What the hash cannot see is not cached.** A kind that calls a live service, or `depends` on `dev`, has no `sources`. A variable that changes the result goes in `cache.env`. `.env.local` is
   git-ignored, so a change in it does not run the tests again: `mise run --force test:unit` does.
8. **A task that runs a part of a kind has no `sources`.** Its pass would count for the whole. A runner's flags are safe: arguments are in the hash, so `--shard=1/2` and `--shard=2/2` are two records.
9. **Never put `global_inputs` in `[task_config]`.** It gives `sources` to every task: `test`, `dev` and `setup` then skip themselves, and pass. Shared files go in a named group
   ([monorepo.toml](../assets/tests/monorepo.toml)).

## Runners

The runner owns the tests inside a kind. Arguments after the task name go to the last command of `run`, so its own flags need no wiring.

| Runner          | One slice                  | Only what a change touches             | Watch out                                                                                                                                   |
| --------------- | -------------------------- | -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `node --test`   | `--test-shard=1/2`         | none                                   | with no path it runs every folder named `test`, `test/integration` too: give each kind its glob                                             |
| Vitest          | `--shard=1/2`, by file     | `--changed=<base>`, follows imports    | misses a file that a test reads from disk: for a quick look on a laptop, never in CI. Fails when there is no test yet (`--passWithNoTests`) |
| Playwright      | `--shard=1/2`              | `--only-changed`, a guess per its docs | set `fullyParallel: true`, or it splits by file; don't cache its browsers, the download is as fast as the restore                           |
| cargo-nextest   | `--partition slice:1/2`    | none, it does not know git             | runs no doctests: `test:doc` is its own kind. Exits 4 when a filter matches nothing (`--no-tests=pass`)                                     |
| none of its own | mise's `shard` (see below) |                                        | experimental                                                                                                                                |

- **Split with the runner's flag, not with mise's.** `mise run --shard 1/4` deals out whole files by name. On six random layouts of 24 Playwright files the slowest of four machines took 3.6s with
  Playwright's split and 4.0 to 6.2s with mise's; with Vitest, which also splits by file, the two were level. Use mise's `shard` key only for a runner that has no split (pytest without a plugin).
- **Rust: one kind for the whole workspace.** Running only the touched crates saved about 0.4 of 1.5 seconds on 8 small crates, for one more thing to maintain. Look at it again when a warm run of the
  whole workspace takes longer than the push budget.
- **A flaky test is fixed or skipped with an issue, not retried in general.** (why: a pass is kept, so a lucky one hides the failure until the next daily run.)

## Monorepo

[monorepo.toml](../assets/tests/monorepo.toml) gives every app's `test:unit` the same `sources` once, and an app adds only its command. `^**` stands for the files of the packages that the app depends
on, from the Cargo, pnpm, uv or Go manifests: a change in `ui` runs `ui` and the apps that use it. A link that no manifest shows (a client that reads the API's schema) goes in that app's own
`sources`: `["@group:root", "**", "^**", "../api/openapi.json", "!@gitignore"]`.

`mise run --affected 'test:*'` picks by git diff instead. Use it only when experimental features are out of the question. Its traps: a root `package.json` with a `name` owns every root file, so a
change to `mise.toml` selects nothing; a `test` task that lists its kinds in `depends` runs all of them; and the default branch must run everything.

## CI

The `tests` job of [check.yml](../assets/.github/workflows/check.yml): one matrix line is one machine, and the line is the command a laptop runs.

- **Require the check `test`, not the matrix lines.** It passes only when every line did, and its name stays when you split a kind. (why: a renamed or removed required check blocks each PR, and a
  check that is skipped counts as passed.)
- **PRs skip what already passed; the default branch and the daily run use `--force`.** The safety net for a `sources` list that misses a file, and for a flaky pass.
- **A kind that skips PRs** is a job of its own that `test` does not need, with `if: ${{ github.event_name == 'schedule' }}` for daily, or `!= 'pull_request'` to add the default branch.
- **Split when the tests take longer than the setup.** Each machine pays for checkout and install again. Measure first, and add one line at a time.
- **A slow kind in the matrix takes a machine even when it is skipped**, for the seconds of the setup. That is the price of having no job that plans the others.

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
- [ ] **Run:** break one test, run twice: both runs fail. Put it back: skipped again
- [ ] **Run:** the same break in a worktree at the place where the user's tools make them: it fails there too
- [ ] **Run:** delete a source file that a test imports: the kind runs. Change a README: it does not
- [ ] **Run:** in a monorepo, change a shared package: the apps that use it run, the others do not
- [ ] Commit hook and push hook timed on a usual change; the times are in the report
- [ ] The required check is `test`; the first PR shows it, and a PR with a broken test is red
