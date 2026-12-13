# Dev stack (local services)

How to run a project's local services (a database, a cache, the project's own servers and workers) as mise `[daemons]`, so one command starts a checkout's whole stack and many checkouts run side by
side.

`[daemons]` is experimental: set `experimental = true` in the project's `[settings]`. mise runs them under [pitchfork](https://pitchfork.jdx.dev) and starts it on its own, so there is no global mise
or pitchfork config to write. Pin `pitchfork` in `[tools]`, as [`assets/mise.toml`](../assets/mise.toml) does. (why: without a pin, mise takes any pitchfork 2.25.0+ on `PATH` (mise 2026.12.4+), and an
older one lacks keys this page uses, such as `url` (pitchfork 2.36+).) Verified on mise 2026.10.18 and pitchfork 2.32.

**A service that calls a service in another repo, or HTTPS names for the browser** -> [`dev-names.md`](dev-names.md), on top of this page. **A container that calls services on the host** ->
[`dev-containers.md`](dev-containers.md). A project whose services only call each other and their own datastores stays on this page.

## Safety

- **One pitchfork supervisor serves every project of the user.** Restarting it (`pitchfork supervisor stop`, `supervisor start --force`, a proxy setting change) stops the daemons of every project.
  Start and stop daemons through `mise daemons …` or the `dev:*` tasks, which act on one project.
- **Data lives outside the checkout**, in mise's state dir (`data_dir` in `mise daemons ls --json`), so `git clean` never touches it. Deleting it is `dev:reset`'s job.
- **Data, ports and the compose project follow the checkout's path, not its branch.** A new worktree on a path that was used before gets the database of the old one: delete it first
  (`dev:reset`). A moved worktree (`git worktree move`) is a new checkout, with empty data and new ports: run `mise run dev:down` before the move, and after it make each install that
  holds absolute paths again (e.g. a Python `.venv`, which `deps` reports as up to date).
- **Daemons outlive the shell and the checkout.** Nothing stops them when the terminal closes. Run `mise run dev:down` in a worktree before removing it, and for a compose daemon also
  `mise x -- docker compose down --volumes` (its containers, volumes and network stay after `dev:down`). When the folder is gone already, stop its daemons by ID
  (`mise x -- pitchfork stop <ID>`, with the ID from `mise x -- pitchfork list`) and its compose project by name (`docker compose -p <project> down --volumes`, with the name from
  `docker ps -a`). `mise daemons prune` removes the state
  of checkouts that are gone, for every project on the machine: read `mise daemons prune --dry-run` first, and leave it alone on a machine that other people share.

## Cheat sheet

`[daemons]` is newer than most models' training. The blocks below are the usual surface; read the linked docs before you use a key or a flag they don't show.

**Declare** ([keys](https://mise.jdx.dev/daemons.html), [presets and their options](https://mise.jdx.dev/daemons/presets.html), [ports](https://mise.jdx.dev/daemons/worktrees.html)):

```toml
[daemons]
redis = "8"                        # shorthand: the preset named like the entry, at a version

[daemons.db]                       # one entry, one daemon, of one kind:
preset = "postgres"                #   a preset, with version, options.*, data_dir, tool
version = "18"
options.database = "app"
# run = "exec <cmd>"               #   a shell command (custom daemon)
# task = "dev:core"                #   a mise task, with args
# project = "../svc"               #   another repo's daemon (with name); provider = a shared server
# image = "nginx:1.28-alpine"      #   a container image, run with docker or podman (with container_port, data_mount)

port = { auto = true, base = 14101, stride = 10 }  # or a fixed port; "auto" alone works only on a preset
# ports.admin = { auto = true, base = 14102, stride = 10 }  # more ports: <NAME>_ADMIN_PORT (custom daemons: 2026.11.6+)
proxy = false                      # a hostname label, or false
init = "<setup>"                   # before every start and restart; a string or a list
oneshot = true                     # runs to completion on every start; what depends on it waits
env = { KEY = "value" }            # this process only
depends = ["other"]                # starts them first and waits until they are ready
watch = ["src/**"]                 # restart on a file change
ready_cmd = "<probe>"              # or ready_port, ready_http, ready_output, ready_delay
health_cmd = "<probe>"             # or health_http, health_port; failed probes kill it
retry = 3                          # restarts after a crash or a health kill
# stop_signal, hooks (on_exit, on_fail, …), mise = false, etc.: pitchfork daemon options
```

Keys mise doesn't know go to pitchfork unchanged ([pitchfork daemon options](https://pitchfork.jdx.dev/reference/configuration.html)).

**Run** (`mise daemons <cmd> --help`, [CLI docs](https://mise.jdx.dev/cli/daemons.html)). Names are short (`api`) or full (`shop/api`), and other flags go to pitchfork:

```sh
mise daemons start [NAME… | --group G | --all] [--force]  # with depends; waits until ready
mise daemons stop  [NAME… | --group G | --all]            # the data is kept
mise daemons restart [NAME…]                              # a changed declaration applies here
mise daemons ls [--json]                                  # status, port, data_dir, etc.; starts nothing
mise daemons status [NAME…]                               # status, PID and port (active or not) per daemon
mise daemons urls [--json]                                # hostnames: they work only with the machine-wide proxy
mise daemons logs [NAME…] [--tail] [-n N] [--since 5min] [--grep TEXT]
mise daemons register | prune [--dry-run] | tui
```

**Env and templates:**

- **Exported** to the shell, tasks, `mise x` and every daemon: `<NAME>_PORT`, and each preset's connection vars (e.g. `DATABASE_URL`, `PG*`, `REDIS_URL`; the presets page lists them). Inside a daemon,
  pitchfork also sets `PORT`/`PORT0` to that daemon's own port.
- **Templates:** `run` renders mise's (`{{ env.X }}`, `{{ vars.X }}`). Fields that pitchfork renders (a daemon's `env`, `ready_http`, `ready_cmd`, `health_cmd`, etc.) know the daemon's own
  `{{ port }}` and `{{ url }}`, not `{{ env.* }}` or `{{ vars.* }}`. `{{ daemons.<name>.port }}` there holds only the daemons that already run: one in `depends` works, the daemon's own name fails on
  its first start. (verified on mise 2026.12.6)
- **Elsewhere:** a task's `daemons = [...]` starts daemons before it runs (rule 10 says when to use it), and `[daemon_groups]` names sets of daemons (`default` is what `start` uses
  with no names).

## Rules and best practices:

1. **Pick the simplest kind of daemon.** A project that already runs its services with a compose file keeps it, as one compose daemon (see [Compose](#compose)). Otherwise a preset first
   (`preset = "postgres"`, `"redis"`, etc.): mise installs the binary, keeps the data, and exports the connection env. Else a custom daemon (`run = …`) on a mise-managed tool. Else a container daemon
   (see [Containers](#containers)). Else a compose daemon. (why: rewriting a working compose file into daemons is a migration the project did not ask for.)
2. **One port block per project** (with [`dev-names.md`](dev-names.md), HTTP daemons take the next free port instead). Each daemon gets `port = { auto = true, base = <B+k>, stride = 10 }`, with `k`
   from 0 to 9 and one `B` per project: a free multiple of 100 in 10000–27000, named in a comment. The main checkout uses `B+k`; a linked worktree adds 10 × its slot (1–511, derived from its path).
   `stride` has no project-wide setting, so repeat it on every daemon. (why: the default stride of 1 makes two daemons whose bases differ by less than 512 collide in some worktree, and presets on
   their default ports clash between projects.) A project that already has well-known ports may keep them as per-service bases (`base = 5432`, `6379`, `8081`, etc.), so the main checkout keeps its
   ports. Give each base its own last digit, or keep two that share one more than 5110 apart, so no worktree shift lands one daemon on another's port. These ports can still clash with another
   project's. Never 5000 or 7000 as a base: macOS holds both (AirPlay Receiver).
3. **Apps read connection settings from env, never hard-coded ports.** Presets export `DATABASE_URL`, `PG*`, `REDIS_URL`, etc.; a daemon with a port exports `<NAME>_PORT` (its name upper-cased,
   punctuation to `_`). They follow the worktree offset and reach the activated shell, tasks, `mise x`, and every daemon.
4. **Pass a daemon its own port in the command:** `run = "exec node src/server.js --port $API_PORT"`. An app that reads its port from its own variable gets it there too:
   `run = 'HTTP_PORT="$API_PORT" exec node src/server.js'`. `[env]` holds what the shell, tasks and tests need; a daemon's `env` holds settings for that process only.
5. **`proxy = false` on custom daemons** (with [`dev-names.md`](dev-names.md), non-HTTP daemons only). Otherwise mise exports `<NAME>_URL` with a `https://<name>.<project>.localhost` hostname that
   only the machine-wide pitchfork proxy serves. (why: hostnames need global pitchfork config, a supervisor restart and certificate trust: the machine step that `dev-names.md` adds.) Such a daemon
   has no URL until you set `url = "http://127.0.0.1:{{ port }}"` on it (pitchfork 2.36+). mise then exports it as `<NAME>_URL` (mise 2026.11.13+), for `[env]` (`{{ env.API_URL }}`) and for `run`
   (`$API_URL`).
6. **Run the plain server process, and let pitchfork reload it.** `exec` the server itself and list its sources in `watch = ["src/**", …]`, not a dev server that runs its own watcher (`node --watch`,
   nodemon, etc.). The app must not exit 0 on SIGTERM. (why: pitchfork never retries a clean exit, and a watcher survives the crash and exits 0 when stopped, so the daemon never heals.)
   - **A browser dev server with hot reload (Vite, Next.js, etc.) is the server.** `exec` it on the daemon's port (`exec vite --port $WEB_PORT --strictPort`) and keep its hot reload; `watch`
     lists only what it does not reload by itself (the package manifest and lockfile).
   - **A compiled service builds, then `exec`s the binary:** `run = "go build -o api . && exec ./api"`, not `go run` or `cargo run`, with the sources in `watch`. Give its ready check a
     timeout that covers the first build: `ready_cmd = { run = "<probe>", timeout = "2m" }`.
7. **Readiness, health, and a bounded retry** on every custom daemon (no health check on a compose daemon, see [Compose](#compose)):
   - `ready_cmd`: `start`, and every daemon or task that waits on this one, blocks until it passes. A `port` alone only waits a fixed 3s.
   - `health_cmd`: probes for the daemon's whole life (every 10s; 3 failures kill it).
   - `retry = 3`: restarts it after a crash or a health kill; each `mise run dev` resets the count. Presets ship their own ready check; give them `retry = 3` too.
   - A timeout in each probe (`curl -sf -m 2 http://127.0.0.1:$API_PORT/health`) makes a hung process fail fast.
   - `ready_cmd` and `health_cmd` run through `mise x`, so `$API_PORT` works there. pitchfork renders them, as it does `ready_http` and a daemon's `env`: they know `{{ port }}`,
     not `{{ env.* }}` or `{{ vars.* }}`.
8. **Never `retry = true`.** A daemon that fails before it is ready is then retried forever, with a doubling delay. `start` (and `mise run dev`) waits with only a spinner, and Ctrl+C leaves the
   supervisor retrying until `mise daemons stop`.
9. **Tasks do the work; daemons run processes.** Setup the stack needs before it starts (migrations, queue declares, seed data, etc.) lives in tasks that one `dev:setup` task lists. The entry
   tasks (`dev`, etc.) depend on `dev:setup`, then run `mise daemons start`. (why: a task caches, and a test that needs the schema but not the app can depend on it; a daemon can do neither.)
   - **Start the stack through `dev`.** A bare `mise daemons start api` skips the setup.
   - **Each step skips work already done**, since an uncached step runs on every `dev`. Cache a step on `sources` only when its result lives in the checkout: a database lives in a daemon's data
     dir, and `dev:reset` empties it without the cache knowing.
   - **`init` holds setup that belongs to one process.** (why: an `init` on each daemon runs shared setup once per daemon, at the same time.)
   - **No bare `mise` in a daemon's `init` or `run`, or in the `run` of a task that a oneshot daemon runs.** They get the `PATH` of whoever started the supervisor. Under pitchfork's
     boot unit (also an IDE or cron) `mise` is not on it: `mise: not found`, exit 127, and a `mise run dev` from a shell fails the same way. Write
     `init = "{{ mise_bin }} run dev:cert"`, which holds mise's full path; a daemon's `task` and that task's `depends` need none. (verified on mise 2026.12.6 and pitchfork 2.38, systemd)
   - **A oneshot daemon only when no entry task starts the stack:** a daemon that needs the setup starts on `cd` (`auto = ["start"]`), on demand through the proxy (a request to its name), or from
     another project (`project = "../svc"`, or a `depends` on its ID in another repo, see [`dev-names.md`](dev-names.md#rules)); or the setup must run again on every restart of what it needs (e.g. a
     queue or bucket in a container that loses its data). (why: a oneshot's only gain is ordering inside pitchfork's start graph, and an entry task already gives that order.)
   - **A oneshot runs the grouping task:** `oneshot = true` with `task = "dev:setup"`, and every daemon that needs the result `depends` on it. (why: the task keeps its cache, so a second start
     logs `sources up-to-date, skipping`; an inline `run` has no cache.) (verified on mise 2026.11.9)
10. **Start infra from a task; reach app daemons through `dev`.** A task starts a daemon that needs nothing from `deps` (a preset, a compose file, an image) with `daemons = [...]`, e.g.
    `db:migrate` with `daemons = ["postgres"]`, instead of a `db:up` task that starts the service and polls it. A daemon that runs project code is ordered with daemon `depends`
    (`mise daemons start api` starts `api`'s `depends` first and waits until each is ready), and a task reaches it with `depends = ["dev"]`. (why: `daemons = [...]` starts the daemons before the
    task's own `depends`, so in a fresh worktree an app daemon would start before `deps` installed its packages.)
11. **Groups only for optional services.** Without `[daemon_groups]`, `dev` starts every daemon. Declare `default = [...]` only when a service shouldn't start every day; `mise run dev <name>` and
    `mise run dev --all` reach the rest.

## The `dev:*` tasks

Every project with daemons exposes the same set. Copy it from [`assets/mise.toml`](../assets/mise.toml), and keep every task, also one with nothing to do: a `dev:setup` with no step keeps only
its `depends` (`["deps"]`, or none in a project with no `deps` task), and `dev` still depends on it.

| Task                            | Does                                                                                                                                                       |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `dev [names…]` (alias `dev:up`) | Start every daemon (or the named ones and their `depends`) in the background, then show `dev:status`. Safe to run again, so it is also the repair command. |
| `dev:setup`                     | The setup the stack needs before it starts (migrations, etc.), as `depends` on its steps.                                                                  |
| `dev:status`                    | The state of the dev environment, without starting anything.                                                                                               |
| `dev:logs [names…]`             | Follow the logs (history first; `-n 50` skips old lines). Ctrl+C closes the view only.                                                                     |
| `dev:down [names…]`             | Stop; the data is kept.                                                                                                                                    |
| `dev:reset <name>`              | Stop one daemon and delete its data, behind `confirm`. A compose daemon needs its own (see [Compose](#compose)).                                           |

- **Thin wrappers.** Each task `run`s `mise daemons <cmd>`. A `usage` arg (`var=#true double_dash="automatic"`) takes names and flags, `{{usage.daemons | join(sep=' ')}}` puts them in `run`
  (with a spec, args no longer append on their own), and `complete` lists the daemon names from `mise daemons ls --json` (`mise daemons` itself doesn't complete them). The `join` splits an arg that
  holds spaces (`--grep "a b"`); call `mise daemons logs` directly for that.
- **`dev:status` is the state of the dev environment**, not only of the daemons: whatever `dev` starts (compose services, etc.), and `dev` ends by showing it. Use each tool's own status view
  rather than parsing text; skip `mise daemons urls`, whose hostnames only the proxy serves.
- **`dev:reset` with nobody to ask:** `mise run --yes dev:reset <name>`. The flag goes before the task name; after it, mise still asks and fails.
- **Adding a service** is one `[daemons.<name>]` block. The tasks and their completion need no change. The `dev:` verbs are reserved: no daemon takes one as its name.
- **`dev` depends on `deps`**, the one allowed fast-path crossing (see the [lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)). Everything else it needs, pitchfork and the preset
  binaries, mise installs on the first run; `setup`'s `mise install` and `mise lock` cover them too. A new worktree needs only `mise run dev`.
- **Tests:** bare `test` stays fast and starts nothing. A test task that needs services (`test:integration`, `test:e2e`, etc.) uses `depends = ["dev"]`, and takes a task `lock` only when it competes
  for a resource the worktrees share (see [`tasks.md`](tasks.md)).
- **Foreground debugging:** `mise run dev:down api`, then `mise x -- node src/server.js --port $API_PORT` (same env), then `mise run dev` to put it back.

## Containers

For a service with no preset and no mise tool, `image = "<image>:<tag>"` runs it with `docker run` (or `podman run`) as a custom daemon. Experimental, from mise 2026.10.24.

```toml
[daemons.search]
image = "opensearchproject/opensearch:2"
port = { auto = true, base = 14102, stride = 10 }  # the host port, in the port block
container_port = 9200                              # the port inside the image, when it differs
ports.perf = { container = 9600, auto = true, base = 14103, stride = 10 }  # more ports: <NAME>_PERF_PORT
data_mount = "/usr/share/opensearch/data"          # a per-checkout data dir, mounted here
ready_cmd = "curl -sf http://127.0.0.1:$SEARCH_PORT/ >/dev/null"
proxy = false
```

- **It is a daemon like the others:** the port block, `<NAME>_PORT`, `depends`, ready checks, `retry` and `mise daemons logs` work the same. Each checkout gets its own container and data dir.
- **Docker or Podman is a prerequisite:** declare it as a `[doctor.checks]` probe (see [prerequisite checks](reference-setup-and-patterns.md#prerequisite-checks)). mise doesn't start the engine or
  build an image.
- **TCP ports only**, and it fails on Windows.

## Compose

For a project that already has a compose file, and for what a container daemon can't run (an image the project builds, UDP ports, containers that share a network, etc.). One compose project
is one custom daemon running `docker compose up` in the foreground, with its host ports in the port block (named ports need mise 2026.11.6):

```toml
[daemons.stack]
run = "docker compose up --abort-on-container-exit; exit 1" # runs until pitchfork stops it; any other end is a crash
port = { auto = true, base = 14105, stride = 10 }         # the HTTP service: STACK_PORT, and the hostname
ports.cache = { auto = true, base = 14106, stride = 10 }  # every other host port: STACK_CACHE_PORT
ready_cmd = "curl -sf -m 2 http://127.0.0.1:$STACK_PORT/ >/dev/null"
stop_signal = { signal = "SIGTERM", timeout = "30s" }     # longer than the slowest container's stop
retry = 3
proxy = false
```

```yaml
# compose.yaml
services:
  web:
    ports: ["127.0.0.1:${STACK_PORT:?run through mise}:80"]
  cache:
    ports: ["127.0.0.1:${STACK_CACHE_PORT:?run through mise}:6379"]
```

- **Every host port comes from the daemon's env.** mise exports `<NAME>_PORT` and `<NAME>_<PORT>_PORT` to the compose process, with the worktree offset. `:?` makes a bare `docker compose up` fail
  instead of taking another checkout's port.
- **Publish on `127.0.0.1`.** A port with no address is open on every interface of the machine. A container of another project that calls `host.docker.internal:<port>` loses that port; it
  moves to [`dev-containers.md`](dev-containers.md), or the port stays on every interface until it does.
- **A service that advertises its own address listens inside on the published port** (e.g. a Kafka broker): `"127.0.0.1:${STACK_PORT:?run through mise}:${STACK_PORT}"`, with its listener
  on `${STACK_PORT}` and `127.0.0.1:${STACK_PORT}` as the address it advertises. (why: with a fixed port inside, the address it hands to clients is wrong in every worktree.)
- **Name the compose project after the worktree.** Compose names a project after the compose file's folder, and that name can repeat across worktrees (a subfolder, or worktrees laid out as
  `<branch>/<repo>`), so two checkouts would share containers and volumes. Set
  `COMPOSE_PROJECT_NAME = "{{ config_root | basename | slugify }}-{{ config_root | hash(len=8) }}"` in `[env]`: the hash keeps two folders of one name apart.
- **A crash must end the daemon.** Compose can exit 0 when one service stops, and pitchfork never retries a clean exit: hence `--abort-on-container-exit` and `; exit 1`. Give app containers
  `init: true` and no reloader inside the container.
- **No `health_cmd`.** pitchfork kills a failed check with SIGKILL; the containers keep their ports, and every retry fails on "port already allocated".
- **`ready_cmd` probes the service, not the published port.** Docker opens the host port before the service listens, so a TCP probe on the host passes too early. An HTTP probe on the host
  waits for the service; for another protocol, probe inside the container, over TCP: `ready_cmd = "docker compose exec -T db pg_isready -q -h 127.0.0.1 -U postgres"`. (why: on a new
  data folder the Postgres image first runs a setup server on its Unix socket only; a probe through the socket passes on that one, before the real server listens.)
- **Raise the stop timeout.** On stop, compose asks the engine to stop the containers (10s grace each). pitchfork kills the compose client after 5s; the engine still finishes, but `stop` returns
  before the containers are down, and an immediate `dev` races them. A `stop_signal` timeout above the slowest container's stop makes `stop` wait. (verified on mise 2026.11.6, Podman 5.8.2)
- **One hostname per daemon, on its `port`.** Named ports get no `<NAME>_URL` of their own and no proxy hostname, so the service the browser or other services call goes on `port`. Rule 5
  (`proxy = false`) holds here too. A compose project with more than one service that needs a hostname ([`dev-names.md`](dev-names.md)) gets one daemon per such service: each runs
  `docker compose up <its services>` in the same compose project, with daemon `depends` between them and no compose `depends_on` across them. (why: `up` also starts what its
  services depend on, so each daemon would start the containers of another one.)
- **It is a daemon like the others:** `depends`, `ready_cmd`, `retry`, `mise daemons logs` (every service's output, prefixed) and the `dev:*` tasks work with no compose-specific branch.
- **Labelled ports in `dev:status`:** pitchfork's JSON has no names for named ports, so add compose's own view. `{% raw %}` keeps mise's templates off compose's `{{ }}`:
  `"docker compose ps --format 'table {% raw %}{{.Service}}\t{{.Status}}\t{{.Ports}}{% endraw %}'"`.
- **A task that calls `docker compose` gives it every variable the file requires.** The port block's variables reach tasks. A variable that exists only inside the daemon does not (`$PORT` of
  a daemon with `expect` and `bump`, `PITCHFORK_CA_FILE`): put a placeholder in front, `PORT=0 docker compose ps`. (why: compose reads the whole file for every command; without the value
  an older Compose fails, and Compose 5 warns and falls back to the project's labels.) A command by hand takes the port block's variables from `mise x --`
  (`mise x -- docker compose down`), with the same placeholders: a bare one in a shell with no activation fails with "required variable … is missing a value".
- **`dev:reset` for a compose daemon:** `mise daemons stop <name>`, then `docker compose down --volumes`. (why: its data is in compose volumes, not in a `data_dir`, so the asset's
  `dev:reset` reports that it keeps no data.) Where several daemons share the compose project, `down` stops and empties all of them: stop the daemons that use the data, then
  remove that one service and its volume (`docker compose rm -sf db`, then `docker volume rm "${COMPOSE_PROJECT_NAME}_db-data"`).
- **Docker is a prerequisite:** declare it as a `[doctor.checks]` probe (see [prerequisite checks](reference-setup-and-patterns.md#prerequisite-checks)).

## Notes & gotchas:

- **`mise run dev` spins on "waiting for delay (3s)…" and never returns.** A daemon fails before it is ready under `retry = true`; `mise daemons logs <name>` shows it exiting again and again. Fix:
  `retry = 3` (rule 8).
- **A crashed daemon stays down, and its status is `stopped`, not `errored`.** It exited 0 (a watcher, or a SIGTERM handler that exits 0), and a clean exit is never retried. Fix: rule 6.
- **A dev server exits 0 right after start, while its port still answers.** It put itself in the background (some do when they detect an agent or a lock file), and pitchfork lost the process. Fix:
  the tool's foreground flag.
- **`start` reports started, then the first requests get "connection refused".** No ready check: a `port` alone waits a fixed 3s. Fix: `ready_cmd`.
- **"Variable `env` is not defined" (or `vars`), and the daemon never starts.** `{{ env.X }}` or `{{ vars.X }}` in a field pitchfork renders (a daemon's `env`, `ready_http`, `ready_cmd`,
  `health_cmd`). Fix: `{{ port }}` there, `$VAR` in `run`/`ready_cmd`/`health_cmd`, or the value written out. `{{config_root}}` in `run` fails the same way; paths in `run` resolve from the project
  root.
- **"Field `<name>` is not defined", and the daemon never starts.** `{{ daemons.<name>.port }}` or `.url` names a daemon that does not run yet, the daemon's own name included. Fix:
  `{{ port }}` or `{{ url }}` for its own, or `$<NAME>_PORT` and `$<NAME>_URL` in `run`.
- **Every daemon sees the same `PORT`.** `[env] PORT = …` overrides the per-daemon `PORT` that pitchfork sets. Fix: never set `PORT` in `[env]`; alias another name
  (`HTTP_PORT = "{{ env.API_PORT }}"`).
- **"port N is already in use".** Another checkout, project, or app holds a port of the block (two worktrees on one slot, overlapping blocks, macOS AirPlay on 5000/7000, etc.). Fix: move that daemon
  in `mise.local.toml`, with a copy of its whole `[daemons.<name>]` block and the new port, then `mise daemons restart <name>`. A block with only `port` fails ("requires run, task,
  image, preset, or project"). A repo that calls the port by its number needs the new number in `[env]` of its own `mise.local.toml`. It is rare and loud for the owner, so no code
  guards against it.
- **"port N is already in use …, but no process holding it could be found".** A container of this compose daemon outlived its supervisor (a kill, or a stop through systemd) and
  still holds the published port. `mise run dev` and `dev:down` do not remove it. Fix: `mise x -- docker compose down` in that checkout, then `mise run dev`.
- **"all predefined address pools have been fully subnetted".** Each checkout with a compose daemon holds one Docker network, also after `dev:down`, and Docker's default pools hold
  about 30. Fix: `mise x -- docker compose down` in the checkouts that are stopped (their volumes stay).
- **"exceeds 65535 for this worktree".** `B` is too high for a high slot. Fix: keep `B + 5119 ≤ 65535`.
- **Named ports sit outside the port block.** A preset's, unset, is its default plus the worktree offset, and that clashes between projects; a fixed number collides across worktrees. Custom
  daemons take `ports.<name>` too (mise 2026.11.6+). Fix: give each one a slot like `port`, `ports.<name> = { auto = true, base = <B+k>, stride = 10 }`.
- **A worktree in a folder under the repo (`.worktrees/<name>`) also reads the main checkout's `mise.local.toml`.** mise reads the configs of parent folders, so a value that main sets
  there applies in the worktree too. A `**` pattern in the `watch` of a main daemon also covers the worktree's files: a save there restarts main's daemon. Fix: keep worktrees outside
  the repo's folder.
- **The pitchfork CLI warns "CLI version … differs from supervisor version".** Another project started the shared supervisor with its own pin. Harmless: after a reboot the first project to start sets
  the version. Restarting the supervisor to match stops every project's daemons (see Safety).
- **A save right after a `watch` restart is missed.** pitchfork drops a change within about 10s of the restart it caused. Save again, or `mise daemons restart <name>`.
- **Right after `dev`, the last daemon's port shows without `(active)`.** pitchfork marks ports a few seconds later; `Status: running` is the signal.
- **`mise daemons urls` lists `project: https://<project>.localhost`** with the proxy off. Only the proxy serves it; `mise daemons status` shows the ports without it.
- **`mise daemons prune --yes` keeps the state of a checkout whose parent folder is gone too** (e.g. a worktree folder `<id>/<repo>` removed whole): "keeping state that may still
  be in use; prune without --yes to decide". Without `--yes` it asks, so it needs a terminal. What it prunes is mise's state of the checkout, and it stops a daemon of it that
  still runs. It leaves the row in `pitchfork list` (`mise x -- pitchfork clean` removes it, and sets the stopped daemons of every project to `available`), an empty state dir,
  the `[namespaces.<label>]` entry in `~/.config/pitchfork/config.toml`, and a compose daemon's containers, volumes, network and image (see Safety).
- **The Redis preset has no Windows build.**

## Checklist

- [ ] `experimental = true`; `pitchfork` and `jq` pinned in `[tools]`
- [ ] An existing compose file kept as one compose daemon (ports from env, a stop timeout); else each service a preset, a custom daemon, a container daemon, or a compose daemon; containers behind a
      Docker doctor check
- [ ] One port block: `base = B+k` and `stride = 10` on every daemon, the block named in a comment
- [ ] Custom daemons: the plain process with `exec` and its port in the command, `watch`, `proxy = false`, `ready_cmd` and `health_cmd` (not on compose) with a timeout, `depends`
- [ ] A service in another repo, or names for the browser: [`dev-names.md`](dev-names.md#add-it-to-a-repo)
- [ ] `retry = 3` on every daemon but oneshots, never `true`
- [ ] Shared setup in tasks that `dev:setup` lists and the entry tasks depend on, safe to repeat; a oneshot daemon only for the rule 9 cases
- [ ] The `dev:*` tasks from the asset; tests that need services use `depends = ["dev"]`
- [ ] App code reads connection env, not hard-coded ports
- [ ] `mise run dev` works from a fresh clone and in a second worktree at the same time, and a second run changes nothing
- [ ] README and AGENTS.md document the stack (see [`docs.md`](docs.md))

## Docs:

- [daemons](https://mise.jdx.dev/daemons.html), [presets](https://mise.jdx.dev/daemons/presets.html), [worktrees and ports](https://mise.jdx.dev/daemons/worktrees.html)
- pitchfork: [ready checks](https://pitchfork.jdx.dev/guides/ready-checks.html), [health checks](https://pitchfork.jdx.dev/guides/health-checks),
  [auto-restart](https://pitchfork.jdx.dev/guides/auto-restart), [lifecycle hooks](https://pitchfork.jdx.dev/guides/lifecycle-hooks.html)
