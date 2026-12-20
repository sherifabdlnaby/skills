# Dev stack (local services)

A project's services (database, cache, its own servers and workers) run as mise `[daemons]`: one command starts a checkout's stack, and many checkouts run side by side. `[daemons]` is
experimental (`experimental = true`) and newer than your training: read the linked docs before using a key or flag this page doesn't show. mise runs them under
[pitchfork](https://pitchfork.jdx.dev) and starts it itself; there is no global config to write. Pin `pitchfork` (and `jq`, for the tasks) in `[tools]` as [the asset](../assets/mise.toml)
does: otherwise mise takes any pitchfork 2.25.0+ on `PATH`, which may lack keys used here (`url` needs 2.36).

## Safety

- **One pitchfork supervisor serves every project of the user.** Restarting it (`pitchfork supervisor stop`, `start --force`, a proxy setting) stops everyone's daemons. Use `mise daemons …` or the
  `dev:*` tasks, which act on one project.
- **Data lives in mise's state dir** (`data_dir` in `mise daemons ls --json`), not the checkout; deleting it is `dev:reset`'s job.
- **Daemons outlive the shell and the checkout.** `mise run dev:down` before removing a worktree; `mise daemons prune` cleans up checkouts already gone.

## Cheat sheet

[Keys](https://mise.jdx.dev/daemons.html), [presets](https://mise.jdx.dev/daemons/presets.html), [ports and worktrees](https://mise.jdx.dev/daemons/worktrees.html),
[pitchfork options](https://pitchfork.jdx.dev/reference/configuration.html) (unknown keys pass through to pitchfork):

```toml
[daemons]
redis = "8"                        # shorthand: the preset of that name, at a version

[daemons.db]                       # one kind per entry:
preset = "postgres"                #   a preset (version, options.*, data_dir, tool)
version = "18"
# run = "exec <cmd>"               #   a custom daemon
# task = "dev:core"                #   a mise task, with args
# project = "../svc"               #   another repo's daemon (with name); provider = a shared server
# main_checkout = true             #   share the main checkout's daemon across linked worktrees (2026.12.8+)
# image = "nginx:1.28-alpine"      #   a container (container_port, data_mount)
port = { auto = true, base = 14101, stride = 10 }  # "auto" alone works only on a preset
# ports.admin = { auto = true, base = 14102, stride = 10 }  # <NAME>_ADMIN_PORT (custom: 2026.11.6+)
proxy = false                      # or a hostname label
init = "<setup>"                   # before every start and restart
oneshot = true                     # runs to completion; dependents wait
env = { KEY = "value" }            # this process only
depends = ["other"]                # started first, waited for until ready
watch = ["src/**"]                 # restart on change
ready_cmd = "<probe>"              # or ready_port/_http/_output/_delay
health_cmd = "<probe>"             # or health_http/_port; failures kill it
retry = 3
```

```sh
mise daemons start [NAME… | --group G | --all] [--force]  # with depends; waits until ready
mise daemons stop [NAME… | --group G | --all]             # data kept
mise daemons restart [NAME…]                              # applies a changed declaration
mise daemons ls [--json] | status [NAME…] | urls [--json] # nothing starts
mise daemons logs [NAME…] [--tail] [-n N] [--since 5min] [--grep TEXT]
mise daemons register | prune [--dry-run] | tui
```

- **Exported** to the shell, tasks, `mise x` and every daemon, with the worktree offset: a preset's connection vars (`DATABASE_URL`, `PG*`, `REDIS_URL`; no `<NAME>_PORT`), and
  `<NAME>_PORT` (name upper-cased, punctuation to `_`) for custom, task and container daemons. Inside a daemon pitchfork sets `PORT`/`PORT0` to its own port.
- **Templates:** `run` renders mise's (`{{ vars.X }}`); `{{ config_root }}` fails there, and paths resolve from the project root. Fields pitchfork renders (a daemon's `env`, `ready_http`, `url`) know
  `{{ port }}` (the daemon's own) and `{{ daemons.<name>.port }}` for a daemon in its `depends`, not `{{ env.X }}` ("Variable `env` is not defined") nor its own name ("Field `api` is not
  defined"). `ready_cmd`/`health_cmd` run through `mise x`, so `$API_PORT` works there.
- A task's `daemons = [...]` starts daemons before it runs (rule 10); `[daemon_groups]` names sets (`default` = what a bare `start` uses).

## Rules

1. **Simplest kind first.** An existing compose file stays, as one compose daemon ([Compose](#compose)). Else a preset (mise installs it, keeps data, exports connection env), else a custom daemon on a
   mise tool, else a container daemon ([Containers](#containers)), else a compose daemon.
2. **One port block per project.** Every daemon: `port = { auto = true, base = <B+k>, stride = 10 }`, `k` 0–9, `B` a free multiple of 100 in 10000–27000, named in a comment. A worktree adds
   10 × its slot (1–511). Repeat `stride = 10` on each (no project setting): the default stride 1 collides across worktrees, and preset default ports clash between projects. Keep `B + 5119 ≤ 65535`.
   A project may keep well-known ports as bases (`5432`, `6379`) if each has its own last digit (or two sharing one are >5110 apart). Named ports (`ports.<name>`, presets' included) get a slot
   in the block too.
3. **Apps read connection settings from env**, never hard-coded ports. Never set `PORT` in `[env]` (it overrides every daemon's own); alias another name (`HTTP_PORT = "{{ env.API_PORT }}"`).
4. **A daemon gets its port in the command:** `run = "exec node src/server.js --port $API_PORT"`; an app that can't take it there gets `env = { HTTP_PORT = "{{ port }}" }`. `[env]` is for the shell,
   tasks and tests; a daemon's `env` for that process.
5. **`proxy = false` on custom daemons.** Otherwise `<NAME>_URL` is a `https://<name>.<project>.localhost` hostname that only the machine-wide proxy serves (global config, supervisor restart,
   certificate trust). For a URL, set `url = "http://127.0.0.1:{{ port }}"` (pitchfork 2.36+); mise exports it as `<NAME>_URL` (2026.11.13+).
6. **Run the plain server process** with `exec`, and list its sources in `watch`; not a dev server with its own watcher (`node --watch`, nodemon). The app must not exit 0 on SIGTERM: pitchfork never
   retries a clean exit, so the daemon stays down as `stopped`. A server that backgrounds itself (some do when they detect an agent) needs its foreground flag.
7. **Ready, health and a bounded retry on every custom daemon:** `ready_cmd` (start and dependents wait for it; a bare `port` waits a fixed 3s, then "connection refused"); `health_cmd` (every 10s,
   3 failures kill it); `retry = 3` (each `mise run dev` resets it; presets too). A timeout in each probe: `curl -sf -m 2 http://127.0.0.1:$API_PORT/health`.
8. **Never `retry = true`:** a daemon that fails before ready is retried forever with a doubling delay, and `mise run dev` spins on "waiting for delay (3s)…"; Ctrl+C leaves the supervisor retrying
   until `mise daemons stop`. Fix: `retry = 3`, then `mise daemons logs <name>`.
9. **Tasks do the work; daemons run processes.** Migrations, queue declares and seeds are tasks that one `dev:setup` lists; the entry tasks depend on `dev:setup`, then run `mise daemons start`. A
   bare `mise daemons start api` skips the setup. Each step skips work already done; cache on `sources` only when the result lives in the checkout (a database lives in a data dir that `dev:reset`
   empties). `init` holds setup for one process only. A oneshot daemon (`oneshot = true`, `task = "dev:setup"`, dependents `depends` on it) only when no entry task starts the stack (auto-start on
   `cd`, on demand through the proxy, another project), or the setup must rerun on every restart of what it serves.
10. **Start infra from a task, app daemons through `dev`.** A task starts what needs nothing from `deps` (preset, compose, image) with `daemons = [...]` (`db:migrate` with
    `daemons = ["postgres"]`), not a `db:up` task that polls. App daemons are ordered by daemon `depends`, and a task reaches them with `depends = ["dev"]`: `daemons = [...]` starts before the task's
    own `depends`, so in a fresh worktree an app daemon would start before `deps`.
11. **Groups only for optional services.** Without `[daemon_groups]`, `dev` starts everything; declare `default = [...]` only for a service not needed daily.

## The `dev:*` tasks

Every project with daemons has them; copy from [the asset](../assets/mise.toml): `dev [names…]` (alias `dev:up`: start, then show status; safe to rerun, the repair command), `dev:setup`,
`dev:status` (the whole dev environment, compose services included, via each tool's own view; not `mise daemons urls`), `dev:logs [names…]` (`-n 50` skips history), `dev:down [names…]` (data
kept), `dev:reset <name>` (deletes data, behind `confirm`).

- **Thin wrappers:** a `usage` arg (`var=#true double_dash="automatic"`) passes names and flags via `{{usage.daemons | join(sep=' ')}}`, and `complete` lists names from `mise daemons ls --json`.
- **A new service is one `[daemons.<name>]` block**; no task changes. No daemon takes a `dev:` verb as its name.
- **`dev` depends on `deps`**, the one fast-path crossing; mise installs pitchfork and preset binaries on first run. A new worktree needs only `mise run dev`.
- **Tests:** bare `test` starts nothing; `test:integration` uses `depends = ["dev"]`, with a task `lock` only for a resource worktrees share.
- **Foreground debugging:** `mise run dev:down api`, `mise x -- node src/server.js --port $API_PORT`, then `mise run dev`.

## Containers

For a service with no preset and no mise tool (2026.10.24+): `image = "<image>:<tag>"`, run with docker or podman, a daemon like the others (port block, `<NAME>_PORT`, `depends`, checks,
`retry`, logs), with its own container and data per checkout. `container_port` is the port inside when it differs; `ports.<name> = { container = 9600, auto = true, base = …, stride = 10 }` adds
more; `data_mount` is the data path inside. TCP only. Declare Docker/Podman as a `[doctor.checks]` probe ([prerequisite checks](reference-setup-and-patterns.md#prerequisite-checks)); mise neither
starts the engine nor builds images.

## Compose

For an existing compose file, or what a container daemon can't run (a built image, UDP, shared networks). One custom daemon runs `docker compose up` in the foreground (named ports: 2026.11.6+):

```toml
[daemons.stack]
run = "docker compose up"
port = { auto = true, base = 14105, stride = 10 }         # the HTTP service: STACK_PORT
ports.cache = { auto = true, base = 14106, stride = 10 }  # STACK_CACHE_PORT
ready_cmd = "curl -sf -m 2 http://127.0.0.1:$STACK_PORT/ >/dev/null"
stop_signal = { signal = "SIGTERM", timeout = "30s" }     # above the slowest container's stop
retry = 3
proxy = false
```

- **Every host port from env:** `ports: ["${STACK_PORT:?run through mise}:80"]`; `:?` makes a bare `docker compose up` fail instead of taking another checkout's port.
- **Name the compose project after the worktree:** `COMPOSE_PROJECT_NAME = "<app>-{{ config_root | basename }}"` in `[env]` (`| dirname | basename` when `mise.toml` sits one folder down);
  otherwise two checkouts can share containers and volumes.
- **Raise the stop timeout:** pitchfork kills the compose client after 5s, before containers are down, and the next `dev` races them.
- **The service browsers or others call goes on `port`:** named ports get no URL or hostname.
- **`dev:status`** adds `docker compose ps --format 'table {% raw %}{{.Service}}\t{{.Status}}\t{{.Ports}}{% endraw %}'` for labelled ports.
- **Declare Docker as a `[doctor.checks]` probe.**

## More gotchas

- **"CLI version … differs from supervisor version":** another project started the shared supervisor with its pin. Harmless; don't restart it.
- **The last daemon's port lacks `(active)` right after `dev`:** pitchfork marks it seconds later; `Status: running` is the signal.
- **"port N is already in use":** move that daemon in `mise.local.toml`, as mise suggests.

## Checklist

- [ ] `experimental = true`; `pitchfork` and `jq` pinned
- [ ] One port block, `stride = 10` everywhere, named in a comment
- [ ] Custom daemons: `exec`, port in the command, `watch`, `proxy = false`, `ready_cmd` and `health_cmd` with timeouts, `depends`; `retry = 3` on all but oneshots
- [ ] Setup in tasks under `dev:setup`; the `dev:*` tasks; tests needing services `depends = ["dev"]`; app reads env
- [ ] `mise run dev` works from a fresh clone and in a second worktree at once, and reruns change nothing; README and AGENTS.md cover it ([`docs.md`](docs.md))
