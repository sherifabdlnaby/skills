# hk (git hooks and the check pipeline)

Start from [assets/.config/hk.pkl](../assets/.config/hk.pkl) and the hk parts of [assets/mise.toml](../assets/mise.toml) (`hk` in `[tools]`, `[hooks] postinstall = "hk install --mise"`).
This page is how checks run. Which linters to add, and their configs: [`linters.md`](linters.md).

## Where a check goes

Each check is defined once: a linter or a scan as a step in one tier of `hk.pkl`, a kind of tests as a task in `mise.toml` ([`tests.md`](tests.md)). Hooks and CI only compose them.

| Tier in `hk.pkl` | What belongs there                               | Commit | Push | CI, `mise run ci` |
| ---------------- | ------------------------------------------------ | ------ | ---- | ----------------- |
| `commitGates`    | fast linters, on staged files                    | yes    | yes  | yes               |
| `pushGates`      | slower, or needs the whole branch (a type check) |        | yes  | yes               |
| `ciGates`        | needs the network, or minutes (`mise audit`)     |        |      | yes               |

- **The tier says when a check runs**, not what it is (lint, format, security) nor how slow it is: a hook asks only what to run now. Slowness is a reason to move a check, not a group.
- **Tests have no tier.** `pre-push` runs `mise run test` beside the checks, and CI has jobs for them. Fast and slow tests are the lists `test` and `test:all` in `mise.toml`.
- **By hand:** `mise run check` runs the first two tiers, `--ci` adds `ciGates`, `--step <name>` runs one check of any tier. `--pr`, `--all` and `--fix` work with each.
- **CI runs the same commands, no exceptions** ([the same commands](ci.md#the-same-commands)): `check --ci` as one job, the tests as a matrix that can split them
  ([the test jobs](ci/github.md#the-test-jobs)). `mise run ci` is all of it on a laptop: `check --ci --pr`, then `test:all`. Nothing starts it for you.
- **A step outside these tiers is invisible to CI.** `ciGates` are steps of the `check` hook under the hk profile `ci`, which the hook sets for the whole tier: never set `profiles` on a step.

**Time targets**, for the whole hook on a usual change: a commit about 5 seconds, a push about 20, tests included. Over the target, optimize first: narrower files, a faster tool or flag, or a move
from commit to push. When a push still does not fit, keep its gates, and tell the user how long a push takes and which step takes it.

**What a commit runs.** A commit gate costs its seconds on every commit, so weigh them against what it finds:

- **Measure the seconds** on a usual commit: `HK_TIMING_JSON=<file> hk check <a few changed files>`, then `jq '.steps | map_values(.wall_time_ms)' <file>`.
- **Estimate the finds:** how often the step fails in recent CI runs or hook output, and whether the author had already seen it from another run.
- **Slow, or rarely finds something new -> `pushGates`.** CI and the push still run it. (why: T3 Code measured an unused-code check at 10 seconds a commit that flagged 3.2% of commits, and
  [took it out of the commit hook](https://github.com/pingdotgg/t3code/pull/49847).)
- **The tests at push** cost nothing when they already passed on the same files ([`tests.md`](tests.md#the-model)).
- **A secret scan stays at commit** however rarely it finds one: after the push, the secret is out.

## Rules

1. **Every linter comes from mise `[tools]`.** Don't install `pkl`: hk bundles an evaluator (only the `pkl`/`pkl_format` builtins need the `pkl` CLI).
2. **Builtins first** (`hk builtins`), with their default settings. Custom linters and tests are mise tasks that a step calls; keep logic out of `hk.pkl`.
3. **`hk.pkl` amends `hk:/Config.pkl` and imports `hk:/Builtins.pkl`** (hk 2.15.0+), served by the hk binary: offline, matching the installed hk, no edit on a bump. A
   `package://…/hk@<version>#/…` URL only for pkl-lsp 0.9.0 and older.
4. **Put every step in its tier mapping** (`commitGates`, `pushGates`, or `ciGates`).
   Hooks compose those tiers only.
5. **`hk check` needs its own `check` hook** (no fallback to `pre-commit`). Define **no** `fix` hook (`hk fix` then fails, on purpose) and no top-level `steps` block, which hk 2 turns into implicit
   `check`/`fix`/`pre-commit` hooks. One `check` task forwards to `hk check` with an opt-in `--fix` ([`reference-setup-and-patterns.md`](reference-setup-and-patterns.md#check-lint)).
6. **Linter configs live in `.config/`** ([how each tool finds it](linters.md#linter-config-lives-in-config-default)), and every one is proven to be read.
7. **Maximize GitHub-native reporting (`diagnostic_format`).** Prefer builtins that set `diagnostic_format`; for any custom linter step (or a builtin whose `diagnostic_format` is `null`), emit a
   machine-readable format the tool supports (SARIF, JSON, GCC/unix `file:line:col: msg`) and declare `diagnostic_format` on the step. One declaration unlocks inline PR annotations
   (on by default in GitHub Actions), Security-tab aggregation (`--sarif`), and findings baselines (`--update-baseline`).

## Gotchas

- **`pre-commit` with `fix = true` needs `stash = "git"`**, so tools judge the staged snapshot. Set the root key `recheck_after_fix = true` (hk 2.14.0+; inside a hook it fails): parallel fixers
  can rewrite a file another step already passed.
- **`hk check --fix` writes; `hk fix` runs the `fix` hook.** `check_first = true` runs check before fix (off since hk 2.2).
- **Scope:** default is uncommitted changes; `--all`; `--pr` = `--from-ref DEFAULT_BRANCH --to-ref HEAD`; `--staged` (no stash, conflicts with `--all`).
- **A step sees only the files in scope.** A check whose result depends on other files too (links, orphan pages, a list that must match a folder) takes no `glob` and no `{{files}}`, and reads the
  whole tree itself. A slow one goes in `pushGates`.
- **Builtin variants are options:** `(Builtins.pinact) { version = "3" }`, `(Builtins.betterleaks) { scan = "commits" }`.
- **Ignores in one place:** `local commonIgnores = List(...)` and root `exclude = commonIgnores`, for committed paths only (`.gitignore` is honored). A step's `exclude` adds to it, so never repeat
  the common ones.
- **User config** is `~/.config/hk/config.pkl` (`.hkrc.pkl`, `hk.toml`, `UserConfig.pkl` are gone in hk 2). `hk check --plan --json` prints the plan, e.g. for step completion.
- **Findings** (Actions annotations, `--sarif`, `--format json`) come only from steps with a `diagnostic_format`; others fail without findings. Audit coverage with
  `mise x pkl -- pkl eval --external-module-reader 'hk=hk read' -f json .config/hk.pkl | jq '.hooks.check.steps | map_values(.diagnostic_format)'` (`null` = none). Your own step can set one (`"gcc"`
  for `file:line:col: message`). Use `--no-fail-fast`: a cancelled step reports nothing. For existing debt, `hk check --all --profile ci --update-baseline` (hk 2.18.0+) records current findings from
  `diagnostic_format` steps in `hk-baseline.json` (put it in `.config/` via root `baseline = ".config/hk-baseline.json"`) so only new findings fail.
- **Pre-push runs `mise run check --pr`, not the push gates on hk's range.** hk's pre-push range holds only the commits new to the remote branch (the whole branch only on its first push), so a
  commit that skipped its hooks passes every later push. A hook cannot set its own range: `--from-ref` is a flag of the command that `hk install` writes, and `HK_FROM_REF` does nothing. `--pr`
  needs the default branch: hk reads `origin/HEAD`, or the root `default_branch` (`"origin/main"`) where a clone has none.
- **Leave `cache` off** (hk 2.13.0+, checked on 2.20.0). The key holds the step's rendered command and the contents of its files, not its config file or the tool's version, so a changed linter
  config or a new linter release keeps an old pass. `cache_inputs` replaces the files' contents in the key, it does not add to it: listing only the config passes a file whose content changed.
  The key also holds the file list, so a pre-push on a growing branch misses it on every push. Turn it on only for a slow step, with `cache_inputs` = the step's own globs, its config files and
  `mise.lock`. With `cache_scope = "repository"` (hk 2.20.0+) the worktrees of a repo share that step's passes; leave it out when the result depends on a git-ignored file or on the branch.
- **`Builtins.hk_validate`** (hk 2.14.0+) lints `hk.pkl` itself; the asset mounts it. A misspelled property or a glob that never matches otherwise checks nothing, green. hk 2.19.0+ evaluates
  `hk.pkl` with Pkl's own scoping: call a function value with `.apply(...)` (`lint.apply("eslint")`), pass a method as a lambda (`.map((n) -> ext(n))`), and amend an inherited property without
  `local`. From hk 2.20.0 a `Mapping`'s `default` skips an entry written as `new Step { … }`: that step then has no command and passes, with only a warning. Write `["name"] { … }`.
- **Never prefix a string to a builtin command** (`"X=1 " + Builtins.pinact.fix`): `hk validate` hangs.
