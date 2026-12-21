# Containers and compose stacks as services

A service in a container is a daemon like the others in [`dev.md`](../dev.md) (port block, `depends`, checks, `retry`, logs, the `dev:*` tasks): read that page first. A container that calls services
on the host is another level, [`connect-containers.md`](connect-containers.md), only when the user asks for it. Declare the engine as a `[doctor.checks]` probe, and for a compose daemon the Compose
plugin as a second one ([prerequisite checks](../reference-setup-and-patterns.md#prerequisite-checks)), and the engine also as a fast `doctor:docker` task ([`dev.md`](../dev.md#the-doctor-checks)):
mise neither starts the engine nor builds images.

## A container image

For a service with no preset and no mise tool (2026.10.24+). Each checkout gets its own container and data. TCP only.

```toml
[daemons.search]
image = "opensearchproject/opensearch:2"
port = { auto = true, base = 14102, stride = 10 }  # the host port, in the port block
container_port = 9200                              # the port inside, when it differs
ports.perf = { container = 9600, auto = true, base = 14103, stride = 10 }  # <NAME>_PERF_PORT
data_mount = "/usr/share/opensearch/data"          # the data path inside
ready_cmd = "curl -sf http://127.0.0.1:$SEARCH_PORT/ >/dev/null"
proxy = false
```

## A compose stack

For an existing compose file, or what a container daemon can't run (a built image, UDP, containers that share a network). One compose project is one custom daemon that runs `docker compose up`
in the foreground (named ports: 2026.11.6+):

```toml
[daemons.stack]
run = "docker compose up --abort-on-container-exit; exit 1" # any end but a stop is a crash
port = { auto = true, base = 14105, stride = 10 }         # the HTTP service: STACK_PORT, and the name
ports.cache = { auto = true, base = 14106, stride = 10 }  # STACK_CACHE_PORT
ready_cmd = "curl -sf -m 2 http://127.0.0.1:$STACK_PORT/ >/dev/null"
stop_signal = { signal = "SIGTERM", timeout = "30s" }     # above the slowest container's stop
retry = 3
```

```yaml
services:
  web:
    ports: ["127.0.0.1:${STACK_PORT:?run through mise}:80"]
  cache:
    ports: ["127.0.0.1:${STACK_CACHE_PORT:?run through mise}:6379"]
```

- **Every host port from the daemon's env, on `127.0.0.1`.** `:?` makes a bare `docker compose up` fail instead of taking another checkout's port; a port with no address is open on every interface.
  `[env]` builds the apps' settings from them: `DATABASE_URL = "postgres://app@127.0.0.1:{{ env.STACK_PORT }}/app"`.
- **A service that advertises its own address** (a Kafka broker) listens inside on the published port: `"127.0.0.1:${STACK_PORT:?run through mise}:${STACK_PORT}"`.
- **Name the compose project after the worktree:** `COMPOSE_PROJECT_NAME = "{{ config_root | basename | slugify }}-{{ config_root | hash(len=8) }}"` in `[env]`; otherwise two checkouts can share
  containers and volumes.
- **A crash must end the daemon:** compose can exit 0 when one service stops, and pitchfork never retries a clean exit. Hence `--abort-on-container-exit` and `; exit 1`, `init: true` on app
  containers, and no reloader inside a container.
- **No `health_cmd`:** pitchfork kills with SIGKILL, the containers keep their ports, and every retry fails on "port already allocated".
- **`ready_cmd` probes the service, not the published port** (Docker opens the host port before the service listens). HTTP: probe on the host. Another protocol: inside the container, over TCP
  (`docker compose exec -T db pg_isready -q -h 127.0.0.1 -U postgres`; a new Postgres container first listens on its Unix socket only).
- **Raise the stop timeout:** pitchfork kills the compose client after 5s, before containers are down, and the next `dev` races them.
- **One name per daemon, on its `port`.** A stack with one host port, an HTTP one, takes `expect` and `bump` ([`dev.md`](../dev.md#rules) rule 3) and publishes
  `"127.0.0.1:${PORT:?run through mise}:<container port>"`. A stack with no HTTP service sets `proxy = false`. More than one service that needs a name: one daemon per such service, each running
  `docker compose up <its services>` in the same compose project, with daemon `depends` in place of compose `depends_on`; each passes `$PORT` under its own variable
  (`run = 'APP_PORT="$PORT" docker compose up app …'`), and `[env]` holds a placeholder for each (`APP_PORT = "0"`) for the other compose commands.
- **A task that calls `docker compose` needs every variable the file requires.** One that exists only inside the daemon (`$PORT` of an `expect`/`bump` daemon) gets a placeholder:
  `PORT=0 docker compose ps`.
- **`dev:status`** adds `docker compose ps --format 'table {% raw %}{{.Service}}\t{{.Status}}\t{{.Ports}}{% endraw %}'` for labelled ports.
- **A compose repo has its own `dev:reset <name>`**, a task in `mise.toml`, which replaces the shared one, with a branch for the compose daemon ahead of the
  asset's `data_dir` lookup: `mise daemons stop <name>`, then `docker compose down --volumes` (its data is in compose
  volumes). Where several daemons share the compose project: `docker compose rm -sf db`, then `docker volume rm "${COMPOSE_PROJECT_NAME}_db-data"`.

## Checklist

- [ ] An existing compose file is kept, as one compose daemon: ports on `127.0.0.1` from the daemon's env, a stop timeout, no `health_cmd`
- [ ] A crash ends the daemon: `--abort-on-container-exit`, `; exit 1`, `init: true` on app containers
- [ ] `COMPOSE_PROJECT_NAME` comes from the worktree's path; the engine is a `[doctor.checks]` probe and a `doctor:docker` task, and a compose daemon adds the Compose plugin as a second probe
- [ ] The README says how a removed worktree's containers and volumes go: `mise x -- docker compose down --volumes` in it, after `mise run dev:down`
- [ ] **Run:** a second `mise run dev` changes nothing, and after `mise run dev:down` no container of the stack runs
