# Env & vars

Guidance on managing project environment and variables via Mise `[env]`.

## Rules and best practices:

1. Define project env in `[env]` and let mise load it (on `cd` with `mise activate`, and for `mise run`/`mise exec`). Don't re-export by hand.
2. Load dotenv with `_.file`, prepend PATH with `_.path`, source scripts with `_.source`. Use the table form (`{ path = ..., redact/tools = ... }`) only when you need an option, e.g.
   `position = "append"` puts a `_.path` entry after mise's tools, so a dir like `~/bin` can't shadow them. A project with more than one `.env` file (`.env.local`, `.env.test`,
   `.env.production`), a `NODE_ENV` or `APP_ENV` style switch, or a dotenv library in the app: read [`env-and-secrets.md`](env-and-secrets.md) before you add `_.file`.
3. Scope env to one task with `[tasks.x] env.FOO = "..."` instead of global `[env]` when only that task needs it. (why: smaller blast radius; note these are **not** passed to `depends` tasks.)
4. Share values between tasks with `[vars]` + `{{vars.x}}`, not `[env]`, when the value is only for task config and shouldn't leak into the process environment. (why: vars DRY task config without
   polluting env.)
   - **Naming convention:** Prefer `[env]` keys to be `UPPER_SNAKE_CASE` and `[vars]` keys are `lower_snake_case`.
5. Keep real secrets out of plaintext-committed files. An ignored `.env.local` needs no tool; fnox through mise ([`env-and-secrets.md`](env-and-secrets.md#secrets)) and a sops-encrypted `_.file`
   (JSON, YAML or TOML, not dotenv) are options the user picks. Mark sensitive values `redact = true` (or top-level `redactions = ["*_TOKEN"]`).
6. Mark must-be-set vars with `{ required = true }` so a missing value fails loud, not silent;
   `{ required = "how to set it" }` prints that hint in the error.
   For optional vars, give a soft fallback with `{ default = "..." }`:
   it keeps any value already set (shell or earlier config) and applies only when the var is unset **or empty**.
7. Multiple directives of the same kind: use array-of-tables `[[env]]` to avoid duplicate keys.
8. Inspect what loads with `mise env`, knowing secrets print in plaintext there: redaction scrubs **task output only**.
   `mise env --redacted` does NOT hide values;
   it *filters to* the redacted vars and prints their plaintext (its purpose is feeding CI masking, e.g. `::add-mask::`).
   Don't paste either into logs.
9. If a value depends on an installed tool, defer it with `tools = true` (lazy eval). (why: `[env]` resolves _before_ tools by default, so `{{tools.node.version}}` is empty otherwise.)
10. mise supports shell expansion in env values (e.g. "prefix/${VAR:-default}/suffix"); the bare `$VAR` form works too.
11. Group the `[env]` keys under a one-line comment that says what the group is for, and sort the keys by name inside each group. An entry that another one reads stays above it (`APP_MODE` above the
    `_.file` that uses it), because `[env]` resolves in written order.

## Notes & gotchas:

- **Env resolves before tools.** To use a tool's output in a value, switch to the map form with `tools = true`: `MY = { value = "{{tools.node.version}}", tools = true }`. Same flag works on
  `_.path`/`_.file`/`_.source`.
- **Tera templating is always on:** `{{env.X}}`, `{{config_root}}`, `{{cwd}}`, `{{tools.<t>.version}}`.
- **`_.path` relatives resolve against `config_root`**, not cwd.
- **Redaction is line-based.** `redact`/`redactions` scrub task output line-by-line; tasks with `raw = true` bypass it entirely and will leak secrets.
- **`_.file` vs the `env_file` setting.** `_.file` paths resolve against the config that declares them. The `[settings] env_file` (or `MISE_ENV_FILE`) loads its dotenv names from the current
  directory and each parent, so what loads depends on where you stand: use `_.file` in a project. A top-level `env_file = …` key in `mise.toml` is **deprecated (removal 2027.4.0)**.
- **`_.file` values replace the shell's.** A variable set in the shell or CI loses to the file; only `{ default = ... }` in `[env]`, or `KEY=${KEY:-value}` in the file, keeps it. mise skips a missing
  file without a message. `${VAR}` in a file reads that file and the shell; a value from an earlier file or from `[env]` needs `{ path = ..., expand = true }`. (verified on mise 2026.12.6)
- **`[vars]` entries accept `required`/`redact` too.**
- **`default` empty == unset.** `{ default = ... }` applies when the var is unset *or* an empty string, and only accepts a string/integer.
  Combining it with `value`, `required`, or `age` is a parse-time error.
  `default` also works in `[vars]`, but there it reads the **process env only**, not `[env]` values.

## Syntax

```toml
[vars]                                   # shared across tasks, NOT exported
e2e_args = "--headless"

[env]
NODE_ENV = "production"
DROP_THIS = false                        # unset a variable
DATABASE_URL = { required = true }       # error if unset
EDITOR = { default = "vim" }             # fallback if unset/empty (keeps existing); string|int
SECRET = { value = "...", redact = true }            # hide in output
NODE_V = { value = "{{tools.node.version}}", tools = true }  # lazy: after tools

_.file = ".env"                          # load dotenv/json/yaml/toml
_.path = ["./bin", "{{config_root}}/node_modules/.bin"]      # prepend PATH
_.source = "./script.sh"                 # source bash, capture exports
redactions = ["*_TOKEN", "PASSWORD"]     # bulk redact by glob

[tasks.test]
env.TEST_ENV_VAR = "ABC"                 # env for THIS task only (not depends)
vars = { e2e_args = "--headed" }         # override a var for this task
run = "./scripts/test-e2e.sh {{vars.e2e_args}}"
```

## Docs:

- [environments](https://mise.jdx.dev/environments/)
- [config environments, `MISE_ENV`](https://mise.jdx.dev/configuration/environments.html)
- [shell aliases](https://mise.jdx.dev/shell-aliases.html)
- [task vars](https://mise.jdx.dev/tasks/task-configuration.html#vars)
- [settings](https://mise.jdx.dev/configuration/settings.html)
