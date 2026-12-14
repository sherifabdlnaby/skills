# Limits and failures of the dev stack

Covers: a machine with no root, symptoms and their fix, limits.

Read it when something in [`dev.md`](../dev.md) fails or does not fit. A converting agent does not need it before that.

## A machine with no root

With no terminal and a `sudo` that asks for a password, `setup:proxy` turns the proxy on, skips the password step and exits 0; a second run changes
nothing. The names then work on `:8443` for services and containers, and `pitchfork proxy doctor` stays red on the certificate. Nothing there reads the CA from the system store:
curl gets `--cacert <CA file>`, and a task or a test its CA variable ([`dev/connect.md`](connect.md#certificates)). A person with a terminal and no `sudo` rights runs
`mise run setup </dev/null`.

## Symptoms

- **`mise run dev` spins on "waiting for delay (3s)…" and never returns.** A daemon fails before it is ready under `retry = true`; `mise daemons logs <name>` shows it exiting again and again. Fix:
  `retry = 3` (`dev.md` rule 8).
- **A crashed daemon stays down, and its status is `stopped`, not `errored`.** It exited 0 (a watcher, or a SIGTERM handler that exits 0), and a clean exit is never retried. Fix: `dev.md` rule 6.
- **A dev server exits 0 right after start, while its port still answers.** It put itself in the background (some do when they detect an agent or a lock file), and pitchfork lost the process. Fix:
  the tool's foreground flag.
- **`start` reports started, then the first requests get "connection refused".** No ready check: a `port` alone waits a fixed 3s. Fix: `ready_cmd`.
- **"Variable `env` is not defined" (or `vars`), and the daemon never starts.** `{{ env.X }}` or `{{ vars.X }}` in a field pitchfork renders (a daemon's `env`, `ready_http`, `ready_cmd`,
  `health_cmd`). Fix: `{{ port }}` there, or `$VAR` in `run`/`ready_cmd`/`health_cmd`. `{{config_root}}` in `run` fails the same way; paths in `run` resolve from the project root.
  **"Field `<name>` is not defined"** is `{{ daemons.<name>.port }}` or `.url` for a daemon that does not run yet, the daemon's own name included: same fix.
- **Every daemon sees the same `PORT`.** `[env] PORT = …` overrides the per-daemon `PORT` that pitchfork sets. Fix: never set `PORT` in `[env]`.
- **A service sees `Host: localhost:<port>`.** The proxy sends the name in `X-Forwarded-Host` and `X-Forwarded-Proto`, and mise gives a service its own address as `<NAME>_URL`. An app that
  builds absolute URLs or checks its host reads those.
- **"port N is already in use"** on a service with a port block. Another checkout, project, or app holds a port of the block (two worktrees on one slot, overlapping blocks, macOS AirPlay on
  5000/7000, etc.). Fix: move that daemon in `mise.local.toml`, with a copy of its whole `[daemons.<name>]` block and the new port (a block with only `port` fails: "requires run, task, image,
  preset, or project"). It is rare and loud, so no code guards against it.
- **"exceeds 65535 for this worktree".** `B` is too high for a high slot. Fix: keep `B + 5119 ≤ 65535`.
- **Named ports sit outside the port block.** A preset's, unset, is its default plus the worktree offset, and that clashes between projects; a fixed number collides across worktrees. Custom
  daemons take `ports.<name>` too (mise 2026.11.6+). Fix: give each one a slot like `port`, `ports.<name> = { auto = true, base = <B+k>, stride = 10 }`.
- **The pitchfork CLI warns "CLI version … differs from supervisor version".** Another project started the shared supervisor with its own pin. Harmless: after a reboot the first project to start sets
  the version. Restarting the supervisor to match stops every project's daemons (see [Safety](../dev.md#safety)).
- **A save right after a `watch` restart is missed**, and the service keeps the old code. With pitchfork's default `supervisor.watch_interval` (10s) it sees no change for 10 s after a restart it
  caused. `setup:proxy` sets 250ms on a new machine, at no measurable CPU cost. On a machine that was set up before: `pitchfork settings set --global supervisor.watch_interval 250ms`, then a
  supervisor restart, which stops the services of every project once (verified on pitchfork 2.37).
- **Right after `dev`, the last daemon's port shows without `(active)`.** pitchfork marks ports a few seconds later; `Status: running` is the signal.
- **`mise daemons prune` leaves an empty state dir, the project's namespace entry, and a `stopped` line in `pitchfork list` behind.** Harmless.
- **After a restart of the machine, `pitchfork proxy doctor` warns that port 443 is not redirected.** Harmless: every address holds `:8443`.
- **Setup prints "systemd-resolved is not active" and a dnsmasq recipe** (Linux). Harmless while `pitchfork proxy doctor` shows `system resolution` ok: the system already resolves
  `*.localhost` to loopback.
- **The Redis preset has no Windows build.**
- **`mise lock` fails with "failed to solve postgresql for macos-arm64".** On a Linux host the Postgres 18 preset does not lock for macOS; 16 and 17 do, and a Mac locks all of them
  (mise 2026.12.6). Fix: run `mise lock` on a Mac, or set `version = "17"`.

## Limits

- **One namespace per repo.** The second repo that registers one fails ("external configuration conflicts with namespace").
- **The address holds `:8443`, and the port is part of the origin.** The address without the port is another origin.
- **A first request to a stopped service waits 30 s for its start** (`proxy.auto_start_timeout`), then answers 502 while the start goes on; a request after the start answers. For a
  slower service (a first build, an image pull), `mise run dev` in its repo starts it and waits.
- **One clone of a repo per machine.** A second clone cannot register the same namespace: before its first `mise run setup`, its `mise.local.toml` gives it its own `namespace`. Its port-block services
  ask for the ports of the first clone: run one of the two at a time, or give each one a copy of its whole block with another base. Worktrees need neither. The clone of the fresh-clone smoke test is a
  second clone ([`mise-fy.md`](../mise-fy.md#4-verify)). After the test, `mise run dev:down` in the clone, then delete it: what the machine keeps for a deleted folder is harmless, and a namespace is
  free again when its folder is gone.
- **A worktree folder named like a service takes that service's name from the main checkout**, for every caller on the machine, and pitchfork shows no conflict.
- **Worktrees whose folders share a name get no name** (e.g. an `<id>/<repo>` layout), and their address answers from main. Commit a `pitchfork.toml` with
  `worktree_label = "{{ worktree.parent }}"`. mise 2026.12.6 does not render that rule in the `<NAME>_URL` it exports for such a worktree's own services: write those in the worktree's
  `mise.local.toml`.
