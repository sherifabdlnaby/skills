# hk (git hooks and linters)

Start from [assets/.config/hk.pkl](../assets/.config/hk.pkl) and the hk parts of [assets/mise.toml](../assets/mise.toml) (`hk` in `[tools]`, `[hooks] postinstall = "hk install --mise"`).

**Tier model:** steps belong to one of three named tier mappings by when they run: `commitGates` (fast linters at commit), `pushGates` (slower or branch-scoped checks, stubbed empty by default), and
`testGates` (only `mise run test`, at push). Hooks only compose tiers (`check` = `commitGates` + `pushGates`; `pre-commit` = `commitGates`; `pre-push` = one step that runs
`mise run check --pr`, then `testGates`). A step placed
outside those tiers is invisible to CI.

**What a commit runs.** A commit gate costs its seconds on every commit, so weigh them against what it finds:

- **Measure the seconds** on a usual commit: `HK_TIMING_JSON=<file> hk check <a few changed files>`, then `jq '.steps | map_values(.wall_time_ms)' <file>`. Keep the whole hook under about 3 seconds.
- **Estimate the finds:** how often the step fails in recent CI runs or hook output, and whether the author had already seen it from another run.
- **Slow, or rarely finds something new -> `pushGates`.** CI and the push still run it. (why: T3 Code measured an unused-code check at 10 seconds a commit that flagged 3.2% of commits, and
  [took it out of the commit hook](https://github.com/pingdotgg/t3code/pull/49847).)
- **A secret scan stays at commit** however rarely it finds one: after the push, the secret is out.

## Rules

1. **Every linter comes from mise `[tools]`.** Don't install `pkl`: hk bundles an evaluator (only the `pkl`/`pkl_format` builtins need the `pkl` CLI).
2. **Builtins first** (`hk builtins`), with their default settings. Custom linters and tests are mise tasks that a step calls; keep logic out of `hk.pkl`.
3. **`hk.pkl` amends `hk:/Config.pkl` and imports `hk:/Builtins.pkl`** (hk 2.15.0+), served by the hk binary: offline, matching the installed hk, no edit on a bump. A
   `package://…/hk@<version>#/…` URL only for pkl-lsp 0.9.0 and older.
4. **Put every step in its tier mapping** (`commitGates`, `pushGates`, or `testGates`; a second test step goes inside the `test` mise task, not a second `testGates` entry). Hooks compose those
   tiers only.
5. **`hk check` needs its own `check` hook** (no fallback to `pre-commit`). Define **no** `fix` hook (`hk fix` then fails, on purpose) and no top-level `steps` block, which hk 2 turns into implicit
   `check`/`fix`/`pre-commit` hooks. One `check` task forwards to `hk check` with an opt-in `--fix` ([`reference-setup-and-patterns.md`](reference-setup-and-patterns.md#check-lint)).
6. **Linter configs live in `.config/`** (see below), and every one is proven to be read.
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
  `mise x pkl -- pkl eval --external-module-reader 'hk=hk read' -f json .config/hk.pkl | jq '.hooks.check.steps | map_values(.diagnostic_format)'` (`null` = none). Your own step can set one
  (`"gcc"` for `file:line:col: message`). Use `--no-fail-fast`: a cancelled step reports nothing. For existing debt, `hk check --all --update-baseline` (hk 2.18.0+) records current findings from
  `diagnostic_format` steps in `hk-baseline.json` (put it in `.config/` via root `baseline = ".config/hk-baseline.json"`) so only new findings fail.
- **Pre-push runs `mise run check --pr`, not the push gates on hk's range.** hk's pre-push range holds only the commits new to the remote branch (the whole branch only on its first push), so a
  commit that skipped its hooks passes every later push. A hook cannot set its own range: `--from-ref` is a flag of the command that `hk install` writes, and `HK_FROM_REF` does nothing. `--pr`
  needs the default branch: hk reads `origin/HEAD`, or the root `default_branch` (`"origin/main"`) where a clone has none.
- **Leave `cache` off** (hk 2.13.0+, checked on 2.18.0). The key holds the step's rendered command and the contents of its files, not its config file or the tool's version, so a changed linter
  config or a new linter release keeps an old pass. `cache_inputs` replaces the files' contents in the key, it does not add to it: listing only the config passes a file whose content changed.
  The key also holds the file list, so a pre-push on a growing branch misses it on every push. Turn it on only for a slow step, with `cache_inputs` = the step's own globs, its config files and
  `mise.lock`.
- **`Builtins.hk_validate`** (hk 2.14.0+) lints `hk.pkl` itself; the asset mounts it. A misspelled property or a glob that never matches otherwise checks nothing, green. hk 2.19.0+ evaluates
  `hk.pkl` with Pkl's own scoping: call a function value with `.apply(...)` (`lint.apply("eslint")`), pass a method as a lambda (`.map((n) -> ext(n))`), and amend an inherited property without
  `local`.
- **`arbitre`** (hk 2.18.0+) covers workflow correctness (with `shellcheck` pinned for `run:` blocks), security audits, and SHA-pinning policy offline (`--online` for GitHub API checks;
  `arbitre update` refreshes pins). Replaces `jactionlint`, `zizmor`, and `pinact`.
- **Never prefix a string to a builtin command** (`"X=1 " + Builtins.pinact.fix`): `hk validate` hangs.

## Recommended linters

Suggest the project's runtime linters, plus: `mise` (see below); file hygiene (newlines, trailing_whitespace, mixed_line_ending, byte_order_marker, check_added_large_files, check_case_conflict,
check_merge_conflict, check_symlinks, destroyed_symlinks, check_executables_have_shebangs, detect_private_key); GitHub Actions: `arbitre` (replaces `jactionlint`, `zizmor`, and `pinact`; offer
those only as a fallback, e.g. on hk < 2.18.0); structure: `ryl`, `taplo` (alt:
`tombi`); `lychee`. Confirm with the user first, each noisy and given a scaffolded config: `betterleaks`, `typos`, `rumdl`, `ryl_format`.

- **mise:** formats and lints the mise config (`mise fmt`). It splits an array or an inline table when the line, with its end-of-line comment, passes 80 columns: put that comment on the line
  above, as [`assets/mise.toml`](../assets/mise.toml) does. Keep `mise.toml` out of another formatter's files (e.g. oxfmt): the two disagree.
- **lychee:** local links only (`offline = true` in `.config/lychee.toml`); online links after the user agrees. Set `include_fragments = "anchor-only"` (an enum: `true` fails to parse), or a link to a
  renamed heading passes. Do not mount `Builtins.lychee`: it reads only the changed files, so a renamed heading or a deleted page passes while it breaks links in files the change never touched. Read
  the whole tree in `commitGates`; offline it takes well under a second on hundreds of pages:

  ```pkl
  // No glob: hk passes no deleted files, so a glob would skip the change that only deletes a page.
  ["lychee"] {
    check = "lychee --config=.config/lychee.toml --no-progress --exclude-path '(^|/)vendor/' . .github"
  }
  ```

  `.` honors `.gitignore` and skips dot folders: name each one that holds docs, and only folders that exist (lychee stops with an error on a missing `.github`). It reads git submodules: exclude them
  as the vendored files, and drop the exclude when there is neither. When another step's `fix` generates links, make that step `exclusive = true` and mount lychee below it: otherwise a commit that
  deletes a page fails on the old generated file. `--exclude-path` takes regexes on the whole path (`.mise` matches `/mise`): anchor them. A run with no files exits 0 with `0 OK`: confirm a non-zero
  `OK` count, and that renaming a linked heading fails `hk check --step lychee <the renamed file>`.
- **rumdl:** add `rumdl` to `[tools]`; scaffold `.config/rumdl.toml`. Ask whether they want table formatting: `extend-enable = ["MD060"]` plus `[MD060] style = "aligned"`. `MD013` fixes only with
  `[MD013] reflow = true`, after the user agrees (`200` is a good start). `[global] cache = false` avoids `.rumdl_cache/`.
- **ruff:** step `env { ["RUFF_NO_CACHE"] = "true" }` (not `"1"`, which fails every ruff step) avoids a root `.ruff_cache/`.
- **typos:** scaffold `.config/typos.toml` with commented `extend-exclude`, `extend-words`, `extend-identifiers`, `extend-ignore-re` examples.
- **ryl:** pin `"aqua:owenlamont/ryl" = "0.26"`. With no config it exits 2, so scaffold `.config/ryl.toml`, structural rules only (`ryl_format` owns style):
  `[lint.rules]` with `anchors`, `indentation`, `key-duplicates` = `"enable"`.
- **betterleaks:** scaffold `.config/betterleaks.toml` with `[extend] useDefault = true` and a fully commented-out `[allowlist]` (an empty block is a config error; uncomment the block with an
  entry). It never loads a config or ignore file by default: set `config = ".config/betterleaks.toml"` (hk 2.18.0+; pass an ignore file via `extra_args = List("--ignore-file=…")`), and prove it
  with a malformed file that fails the step. The builtin targets betterleaks 2 by default (hk 2.18.0+; v1 needs `version = "1"`). In `pre-push`, mount
  `(Builtins.betterleaks) { scan = "commits"; config = ".config/betterleaks.toml" }` to catch a secret a later commit removed; it needs a ref range, so `check` keeps the file scan.
- **pinact (fallback only, when not using `arbitre`):** `--verify-comment` makes one GitHub API call per pin, and the anonymous limit (60/hour) blocks commits. Wrap it with a `sh -c` prefix so
  local runs without `GITHUB_TOKEN` pass `--no-api --fix=false` (checks for SHAs only); CI sets the token. To pin a new action locally, `GITHUB_TOKEN=<token> mise run check --fix`. Never pass
  `gh auth token` (full account access), and never commit or share a token in `[env]`.

## Linter config lives in `.config/` (default)

Mise-fy-ing: `hk.pkl` and every linter config under `.config/` from the start. Adding one linter: follow the repo's layout, move nothing. Adding 3+ config-carrying linters: offer to consolidate
first. Auditing with 3+ relocatable root configs: suggest moving them, non-blocking.

Route by the cheapest option: **native discovery > env var > splicing `--config` into the builtin's command** with the helper below. Never retype a builtin's command: it freezes today's flags.

- native: `rumdl`, `ryl` (just place the file)
- builtin option / env: `betterleaks` → `config = ".config/betterleaks.toml"` (hk 2.18.0+); `taplo` → `env { ["TAPLO_CONFIG"] = ".config/taplo.toml" }` (`env { }` amends; `env = new { }` would
  drop the builtin's `RUST_LOG`)
- splice: `typos` into `check_diff`/`fix`, `markdown_lint` (`.config/markdownlint.yaml`) into `check`/`fix`

```pkl
// Adds `flag` right after `bin` in a builtin command, keeping the builtin's own args.
local function withFlag(spec: CommandSpec, bin: String, flag: String): CommandSpec = (spec) {
  command =
    if (spec.command is String) (spec.command as String).replaceAll(bin + " ", bin + " " + flag + " ")
    else (spec.command as Command) { argv = List(bin, flag) + (spec.command as Command).argv.filter((a) -> a != bin) }
}
// ["typos"] = (Builtins.typos) {
//   check_diff = withFlag(Builtins.typos.check_diff, "typos", "--config=.config/typos.toml")
//   fix = withFlag(Builtins.typos.fix, "typos", "--config=.config/typos.toml")
// }
```

**Prove every route.** A config the tool can't find falls back to defaults and the step stays green: test a case only the config changes (an accepted word for typos, a rule for ryl, `👻 Excluded`
counts for lychee), or a broken file that must fail the step.
