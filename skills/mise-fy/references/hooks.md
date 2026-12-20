# mise hooks (`enter`, `cd`, `leave`, `watch_files`, `postinstall`)

Git hooks are [`hk.md`](hk.md). Hooks are not experimental.

- **`enter`/`cd` hooks are fast path:** offline-safe, quick, idempotent. A `cd` hook runs on every directory change, `enter` each time the shell comes into the project.
- **Write them as plain shell, not `mise run`:** `mise run` installs every missing tool first, so a fresh clone or a new pin downloads on `cd` (and with `MISE_OFFLINE=1` errors on each one). The
  hook string is a template (`{{config_root}}`), so a staleness check needs no task; `mise config get` in it installs nothing.
- **`enter`, `leave` and `watch_files` start in the project root; a `cd` hook runs in the shell's current directory**, maybe a subfolder: reach files through `{{config_root}}`.
- **With experimental `[deps]` and `auto = true`, a `mise run` in a hook installs stale deps first**, and `MISE_OFFLINE` doesn't stop it. Add `--no-deps`, the only switch.
