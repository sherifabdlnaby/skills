# Linters

Which linters to add, and how to configure each one. A linter is a tool in `[tools]` plus a step in a tier of `hk.pkl`: [`hk.md`](hk.md) says [what a commit runs](hk.md) and holds the
[rules for a step](hk.md#rules).

## Recommended linters

Suggest the project's runtime linters, plus: `mise` (see below); file hygiene (newlines, trailing_whitespace, mixed_line_ending, byte_order_marker, check_added_large_files, check_case_conflict,
check_merge_conflict, check_symlinks, destroyed_symlinks, check_executables_have_shebangs, detect_private_key); GitHub Actions: `arbitre` (replaces `jactionlint`, `zizmor`, and `pinact`; offer
those only as a fallback, e.g. on hk < 2.18.0); structure: `ryl`, `taplo` (alt:
`tombi`); `lychee`. Confirm with the user first, each noisy and given a scaffolded config: `betterleaks`, `typos`, `rumdl`, `ryl_format`.

- **`arbitre`** (hk 2.18.0+) covers workflow correctness (with `shellcheck` pinned for `run:` blocks), security audits, and SHA-pinning policy offline (`--online` for GitHub API checks;
  `arbitre update` refreshes pins). Replaces `jactionlint`, `zizmor`, and `pinact`.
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
