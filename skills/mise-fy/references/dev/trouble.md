# Limits and failures of the dev stack

Read it when something in [`dev.md`](../dev.md) fails or does not fit, not before.

## A machine with no root

With no terminal and a `sudo` that asks for a password, `setup:proxy` turns the proxy on, skips the password step and exits 0. Names then work on `:8443` for services and containers, and
`pitchfork proxy doctor` stays red on the certificate: curl gets `--cacert <CA file>`, and a task or a test its CA variable ([`connect.md`](connect.md#certificates)). A person with a terminal and
no `sudo` rights runs `mise run setup </dev/null`.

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
- **A save right after a `watch` restart is missed.** pitchfork sees no change for one `supervisor.watch_interval` (default 10s) after a restart it caused. `setup:proxy` sets 500ms on a new
  machine. On one set up before: `pitchfork settings set --global supervisor.watch_interval 500ms`, then a supervisor restart, which stops every project's services once.
- **`mise lock` fails with "failed to solve postgresql for macos-arm64".** On Linux the Postgres 18 preset does not lock for macOS (mise 2026.12.6). Fix: lock on a Mac, or `version = "17"`.
- **Harmless:** "CLI version … differs from supervisor version" (don't restart it); the last daemon's port without `(active)` right after `dev`; what `mise daemons prune` leaves (an empty state
  dir, the namespace entry, a `stopped` line); "port 443 is not redirected" after a reboot (every address holds `:8443`); "systemd-resolved is not active" while `proxy doctor` shows
  `system resolution` ok.

## Limits

- **One namespace per repo:** the second repo that registers one fails ("external configuration conflicts with namespace").
- **The address holds `:8443`**, and the port is part of the origin.
- **A first request to a stopped service waits 30 s** (`proxy.auto_start_timeout`), then answers 502 while the start goes on. For a slow start (a first build, an image pull), `mise run dev` in its
  repo.
- **One clone of a repo per machine.** A second clone gets its own `namespace` in its `mise.local.toml` before its first `mise run setup`, and its port-block services ask for the first clone's
  ports: run one of the two at a time. Worktrees need neither. The fresh-clone smoke test is a second clone ([`mise-fy.md`](../mise-fy.md#4-verify)): `mise run dev:down` in it, then delete it.
- **A worktree folder named like a service takes that service's name** from the main checkout, for every caller, with no conflict shown.
- **Worktrees whose folders share a name get no name** (an `<id>/<repo>` layout): commit a `pitchfork.toml` with `worktree_label = "{{ worktree.parent }}"`, and write such a worktree's own
  `<NAME>_URL`s in its `mise.local.toml` (mise 2026.12.6 does not render that rule).
- **The Redis preset has no Windows build.**
