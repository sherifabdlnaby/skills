# Limits and failures of the dev stack

Read it when something in [`dev.md`](../dev.md) fails or does not fit, not before.

## Certificates the machine does not trust

Setup has no trust step ([`dev.md`](../dev.md#the-machine-step)). On Linux, and on a Mac where nobody answered the keychain dialog, `pitchfork proxy doctor` stays red on the certificate and
the names still work: services get the CA file from pitchfork, a task or a test takes its CA variable ([`connect.md`](connect.md#certificates)), and curl takes
`--cacert ~/.local/state/pitchfork/proxy/ca.pem`. For the lock in a browser, a person runs one command by hand:
`mise x -- pitchfork proxy trust` (macOS, no `sudo`), or on Linux the Chrome line of [`connect.md`](connect.md#certificates).

## Symptoms

- **`mise run dev` spins on "waiting for delay (3s)…".** A daemon fails before ready under `retry = true`. Fix: `retry = 3`, then `mise daemons logs <name>`.
- **A crashed daemon stays `stopped`, not `errored`.** It exited 0 (a watcher, a SIGTERM handler). Fix: the plain process ([`dev.md`](../dev.md#rules) rule 6).
- **A dev server exits 0 right after start, while its port answers.** It backgrounded itself (some do when they detect an agent). Fix: its foreground flag.
- **Started, then "connection refused".** No ready check: a bare `port` waits a fixed 3s. Fix: `ready_cmd`.
- **"Variable `env` is not defined" (or `vars`).** `{{ env.X }}` in a field pitchfork renders. Fix: `{{ port }}` there, or `$VAR` in `run` and the probes. `{{ config_root }}` in `run` fails the
  same way (paths resolve from the project root). **"Field `<name>` is not defined":** `{{ daemons.<name>.port }}` for a daemon that does not run yet, its own name included.
- **Every daemon sees the same `PORT`.** `[env]` sets `PORT`. Fix: remove it.
- **A service sees `Host: localhost:<port>`.** The proxy sends the name in `X-Forwarded-Host` and `X-Forwarded-Proto`; an app that builds absolute URLs reads those, or its own `<NAME>_URL`.
- **"port N is already in use"** on a port-block service. Fix: `mise.local.toml` with a copy of the whole `[daemons.<name>]` block and the new port (a block with only `port` fails).
- **"exceeds 65535 for this worktree".** Fix: keep `B + 5119 ≤ 65535`.
- **A named port collides.** A preset's, unset, is its default plus the offset. Fix: a slot in the block, `ports.<name> = { auto = true, base = <B+k>, stride = 10 }`.
- **A save right after a `watch` restart is missed.** pitchfork sees no change for one `supervisor.watch_interval` (default 10s) after a restart it caused. Fix: save again
  after it.
- **`mise lock` fails with "failed to solve postgresql for macos-arm64"** (also with "under the minimum_release_age cutoff"). On Linux the Postgres 18 preset does not lock for macOS
  (mise 2026.12.14). Fix: lock on a Mac, or `version = "17"`.
- **Harmless:** "CLI version … differs from supervisor version" (don't restart it); the last daemon's port without `(active)` right after `dev`; what `mise daemons prune` leaves (an empty state
  dir, the namespace entry, a `stopped` line); "port 443 is not redirected" from `proxy doctor` (every address holds `:8443`); "systemd-resolved is not active" while `proxy doctor` shows
  `system resolution` ok.

## Limits

- **One repo per namespace:** the second repo that registers the same one fails ("external configuration conflicts with namespace").
- **One service per name in the org:** with two, neither address answers, `mise daemons urls` still prints it, and `doctor:repos` says that the service is not set up. `mise x -- pitchfork proxy
  status` names both under Conflicts. Fix: rename one after its system ([`dev.md`](../dev.md#rules) rule 2).
- **A label is one part of a hostname:** lowercase letters, digits and hyphens, no dot (`billing-api.acme`, not `api.billing.acme`).
- **Services in the app folders of a monorepo** need mise 2026.12.16 and pitchfork 2.41.0. Under the root's namespace each answers at `<service>.<label>.localhost`, with
  the `label` set once, at the root. With an older mise the second app does not start.
- **The address holds `:8443`**, and the port is part of the origin.
- **A first request to a stopped service waits 30 s** (`proxy.auto_start_timeout`), then answers 502 while the start goes on. For a slow start (a first build, an image pull), `mise run dev` in its
  repo.
- **One clone of a repo per machine.** A second clone gets its own `namespace` and `label` in its `mise.local.toml` before its first `mise run setup`, and its port-block services ask for the first
  clone's ports: run one of the two at a time. Worktrees need neither. The fresh-clone smoke test is a second clone ([`mise-fy.md`](../mise-fy.md#4-verify)): `mise run dev:down` in it, then delete it.
- **A worktree folder named like a service takes that service's name** from the main checkout, for every caller, with no conflict shown.
- **Worktrees whose folders share a name get no name** (an `<id>/<repo>` layout): commit a `pitchfork.toml` with `worktree_label = "{{ worktree.parent }}"`, and write such a worktree's own
  `<NAME>_URL`s in its `mise.local.toml` (mise 2026.12.6 does not render that rule).
- **The Redis preset has no Windows build.**
