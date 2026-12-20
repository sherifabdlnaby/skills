# Env and vars

- **More than one `.env` file, a `NODE_ENV`/`APP_ENV` style switch, a dotenv library in the app, or a secret to place:** read [`env-and-secrets.md`](env-and-secrets.md) before you add `_.file`.
- **`[env]` keys are `UPPER_SNAKE_CASE`, `[vars]` keys `lower_snake_case`.** `[vars]` holds values only task config needs, so they don't leak into the environment.
- **Group the `[env]` keys** under a one-line comment saying what the group is for, sorted by name inside each group. An entry another one reads stays above it (`APP_MODE` above the `_.file` that
  uses it): `[env]` resolves in written order.
- **Table form only for an option**, e.g. `_.path = { path = "~/bin", position = "append" }` puts the entry after mise's tools so it can't shadow them.
- **Redact secrets:** `{ value = "…", redact = true }`, or the root key `redactions = ["*_TOKEN"]` above the first table (under `[env]` it rejects the whole file). Redaction covers task output
  only.
- **Shell expansion works in values:** `"prefix/${VAR:-default}/suffix"`, and bare `$VAR`.
- **`{ required = true }`** fails loud when unset; `{ required = "how to set it" }` prints that hint in the error.
- **`{ default = "…" }`** applies when the variable is unset **or empty**, takes a string or integer, and can't be combined with `value`, `required` or `age`. In `[vars]` it reads the process
  environment only, not `[env]`. `[vars]` entries take `required` and `redact` too.
- **`${VAR}` inside a `_.file` file** reads that file and the shell; a value from an earlier file or from `[env]` needs `{ path = …, expand = true }`.
- **A template that reads a tool** (`{{tools.node.version}}`) needs `tools = true` on the entry; without it the whole config fails.
