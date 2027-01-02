# Linters

Which linters to add, and how to configure each one. A linter is a tool in `[tools]` plus a step in a tier of `hk.pkl`: [`hk.md`](hk.md) says [what a commit runs](hk.md) and holds the
[rules for a step](hk.md#rules).

## Recommended linters

Each one is a commit gate while the whole commit hook stays under about 5 seconds; a step that does not fit goes to the push gates, whose hook stays under about 20 ([time targets](hk.md)).

| Linter                                                               | For                                                      | Add it                                            |
| -------------------------------------------------------------------- | -------------------------------------------------------- | ------------------------------------------------- |
| the runtime's own linters and formatters                             | the project's languages                                  | by default                                        |
| `mise`                                                               | the mise config                                          | by default                                        |
| [file hygiene](#file-hygiene)                                        | whitespace, line endings, large files, symlinks          | by default                                        |
| `arbitre` (hk 2.18.0+)                                               | GitHub Actions: correctness, security audits, SHA pins   | by default                                        |
| `ryl`, `taplo` (alt: `tombi`)                                        | YAML and TOML structure                                  | by default                                        |
| [`lychee`](#lychee)                                                  | dead local links                                         | by default                                        |
| [`betterleaks`](#betterleaks), `typos`, `rumdl`, `ryl_format`        | secrets, spelling, Markdown and YAML style               | after the user agrees: noisy, scaffold its config |
| [`ast-grep`](#rules-of-your-own-ast-grep)                            | the project's own rules, with autofix                    | only when a rule already waits for it             |
| `jactionlint`, `zizmor`, `pinact`                                    | GitHub Actions                                           | only as a fallback for `arbitre` (hk < 2.18.0)    |

- **arbitre:** pin `shellcheck` for the `run:` blocks. It works offline; `--online` adds GitHub API checks, and `arbitre update` refreshes pins.
- **mise:** formats and lints the mise config (`mise fmt`). It splits an array or an inline table when the line, with its end-of-line comment, passes 80 columns: put that comment on the line
  above, as [`assets/mise.toml`](../assets/mise.toml) does. Keep `mise.toml` out of another formatter's files (e.g. oxfmt): the two disagree.
- **rumdl:** add `rumdl` to `[tools]`; scaffold `.config/rumdl.toml`. Ask whether they want table formatting: `extend-enable = ["MD060"]` plus `[MD060] style = "aligned"`. `MD013` fixes only with
  `[MD013] reflow = true`, after the user agrees (`200` is a good start). `[global] cache = false` avoids `.rumdl_cache/`.
- **ruff:** step `env { ["RUFF_NO_CACHE"] = "true" }` (not `"1"`, which fails every ruff step) avoids a root `.ruff_cache/`.
- **typos:** scaffold `.config/typos.toml` with commented `extend-exclude`, `extend-words`, `extend-identifiers`, `extend-ignore-re` examples.
- **ryl:** pin `"aqua:owenlamont/ryl" = "0.26"`. With no config it exits 2, so scaffold `.config/ryl.toml`, structural rules only (`ryl_format` owns style):
  `[lint.rules]` with `anchors`, `indentation`, `key-duplicates` = `"enable"`.
- **pinact (fallback only, when not using `arbitre`):** `--verify-comment` makes one GitHub API call per pin, and the anonymous limit (60/hour) blocks commits. Wrap it with a `sh -c` prefix so
  local runs without `GITHUB_TOKEN` pass `--no-api --fix=false` (checks for SHAs only); CI sets the token. To pin a new action locally, `GITHUB_TOKEN=<token> mise run check --fix`. Never pass
  `gh auth token` (full account access), and never commit or share a token in `[env]`.

### File hygiene

Builtins: newlines, trailing_whitespace, mixed_line_ending, byte_order_marker, check_added_large_files, check_case_conflict, check_merge_conflict, check_symlinks, destroyed_symlinks,
check_executables_have_shebangs, detect_private_key.

With `detect_private_key` or `betterleaks`, set `min_hk_version = "2.20.0"`: an older hk takes a file that starts with `-----BEGIN` for binary, so the step never sees a PEM key and passes.

### lychee

Local links only, over the whole tree, in `commitGates`:

```toml
# .config/lychee.toml
offline = true
include_fragments = "anchor-only" # an enum: `true` fails to parse. Without it, a link to a renamed heading passes
```

```pkl
// No glob: hk passes no deleted files, so a glob would skip the change that only deletes a page.
["lychee"] {
  check = "lychee --config=.config/lychee.toml --no-progress --exclude-path '(^|/)vendor/' . .github"
}
```

- **Do not mount `Builtins.lychee`, and add no changed-files step:** a renamed heading or a deleted page breaks links in files the change never touched. The whole tree is cheap offline: 5,000 pages
  take about 0.6 seconds, 20,000 about 2.3. When it takes too much of the commit's 5 seconds, move this same step to `pushGates`.
- **Online links** only after the user agrees, and in no hook: they are slow, and fail for reasons outside the change.
- **Name each dot folder that holds docs.** `.` honors `.gitignore` and skips dot folders. Name only folders that exist: lychee stops with an error on a missing `.github`.
- **Exclude git submodules** as the vendored files; drop the exclude when there is neither. `--exclude-path` takes regexes on the whole path (`.mise` matches `/mise`): anchor them.
- **When another step's `fix` generates links**, make that step `exclusive = true` and mount lychee below it: otherwise a commit that deletes a page fails on the old generated file.
- **Prove it:** a run with no files exits 0 with `0 OK`. Confirm a non-zero `OK` count, and that renaming a linked heading fails `hk check --step lychee <the renamed file>`.

### betterleaks

- **Scaffold `.config/betterleaks.toml`** with `[extend] useDefault = true` and a fully commented-out `[allowlist]` (an empty block is a config error; uncomment the block with an entry).
- **Point the step at it:** `config = ".config/betterleaks.toml"` (hk 2.18.0+); it never loads a config or ignore file by default. An ignore file goes in
  `extra_args = List("--ignore-file=…")`. Prove it with a malformed file that fails the step.
- **Version:** the builtin targets betterleaks 2 by default (hk 2.18.0+; v1 needs `version = "1"`).
- **In `pre-push`, also mount** `(Builtins.betterleaks) { scan = "commits"; config = ".config/betterleaks.toml" }`, to catch a secret a later commit removed. It needs a ref range, so `check` keeps
  the file scan.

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

## Rules of your own (ast-grep)

[ast-grep](https://ast-grep.github.io) matches code by its syntax tree, so a YAML file per rule bans a pattern and can rewrite it. An option, not a default: with no rule to write, leave it out.

**Recommend it when a rule would:**

- **fix something that comes back:** a repeated review correction, a bug pattern that returned, an old API that a migration must keep out;
- **replace another way of doing the same:** a `grep` script in CI or a hook, a custom plugin for one lint rule, a "never use X" line in AGENTS.md. Remove the old way in the same change.

First look for the rule in the linter the project has (e.g. `no-restricted-imports`, ruff's `banned-api`): turning it on is cheaper. ast-grep sees no types: a rule that needs them stays in a
type-aware linter.

**Set up:** `ast-grep` in `[tools]`, and in `.config/ast-grep/` a `sgconfig.yml`, a `rules/` and a `tests/` folder. hk has no builtin for it, so mount two commit gates:

```yaml
# .config/ast-grep/sgconfig.yml
ruleDirs: [rules]
testConfigs:
  - testDir: tests
```

```pkl
["ast-grep"] {
  glob = "**/*.ts" // every language that has a rule
  check = "ast-grep scan --config=.config/ast-grep/sgconfig.yml --format=sarif {{files}}"
  fix = "ast-grep scan --config=.config/ast-grep/sgconfig.yml --update-all {{files}}"
  diagnostic_format = "sarif"
}
["ast-grep-rules"] {
  glob = ".config/ast-grep/**"
  check = "ast-grep test --config=.config/ast-grep/sgconfig.yml"
}
```

**Write a rule** with the **ast-grep** skill, if installed (`npx skills add ast-grep/agent-skill --skill ast-grep`): it has the pattern syntax. A rule and its test:

```yaml
# .config/ast-grep/rules/no-fetch-user.yml
id: no-fetch-user
language: TypeScript
severity: error
message: db.fetchUser() skips the cache. Use db.getUser().
rule: { pattern: db.fetchUser($ID) }
fix: db.getUser($ID)
```

```yaml
# .config/ast-grep/tests/no-fetch-user-test.yml
id: no-fetch-user
valid: ["db.getUser(id)"]
invalid: ["db.fetchUser(id)"]
```

- **Set `severity: error`.** The default is `hint`, and everything below `error` exits 0: the step passes.
- **One rule per language.** `TypeScript` does not read `.tsx` (`Tsx`) or `.js` (`JavaScript`), and skips those files without a word.
- **`message` says why, and names the replacement:** the author of a failed commit reads it, not the rule.
- **Add `fix` only when the rewrite is always right.** It runs in every commit with nobody watching, and adds no import. Otherwise leave `fix` out: the step then only reports.
- **`files` and `ignores` match from the folder the command runs in** while the config sits in `.config/`: write them from the repo root, with no `./`, and run ast-grep there, as hk does.
- **Record the test snapshot** with `ast-grep test --config=.config/ast-grep/sgconfig.yml --update-all` and commit it: it holds the output of `fix`, and the test fails without it.
- **After you add or change a rule, run `mise run check --all --step ast-grep`:** a commit scans only its own files. Fix or baseline what it finds
  ([retrospective lint](mise-fy.md#6-retrospective-lint)).
- **An exception** is `// ast-grep-ignore: <rule-id>` on the line above. Always name the rule: without an id, the comment turns off every rule.
