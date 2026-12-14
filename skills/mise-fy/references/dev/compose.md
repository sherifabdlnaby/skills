# Containers and compose stacks as services

Covers: a container image as a service, a compose stack as a service, checklist.

A service that runs in a container is a daemon like the others in [`dev.md`](../dev.md): read that page first. A container that calls services on the host needs
[`connect-containers.md`](connect-containers.md) on top.

## A container image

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
- **Docker or Podman is a prerequisite:** declare it as a `[doctor.checks]` probe (see [prerequisite checks](../reference-setup-and-patterns.md#prerequisite-checks)). mise doesn't start the engine or
  build an image.
- **TCP ports only**, and it fails on Windows.

## A compose stack

For a project that already has a compose file, and for what a container daemon can't run (an image the project builds, UDP ports, containers that share a network, etc.). One compose project
is one custom daemon running `docker compose up` in the foreground, with its host ports in the port block (named ports need mise 2026.11.6):

```toml
[daemons.stack]
run = "docker compose up --abort-on-container-exit; exit 1" # runs until pitchfork stops it; any other end is a crash
port = { auto = true, base = 14105, stride = 10 }         # the HTTP service: STACK_PORT, and the name
ports.cache = { auto = true, base = 14106, stride = 10 }  # every other host port: STACK_CACHE_PORT
ready_cmd = "curl -sf -m 2 http://127.0.0.1:$STACK_PORT/ >/dev/null"
stop_signal = { signal = "SIGTERM", timeout = "30s" }     # longer than the slowest container's stop
retry = 3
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
  instead of taking another checkout's port. `[env]` builds the apps' connection settings from them: `DATABASE_URL = "postgres://app@127.0.0.1:{{ env.STACK_PORT }}/app"`.
- **Publish on `127.0.0.1`.** A port with no address is open on every interface of the machine.
- **A service that advertises its own address listens inside on the published port** (e.g. a Kafka broker): `"127.0.0.1:${STACK_PORT:?run through mise}:${STACK_PORT}"`, with its listener
  on `${STACK_PORT}` and `127.0.0.1:${STACK_PORT}` as the address it advertises.
- **Name the compose project after the worktree.** Compose names a project after the compose file's folder, and that name can repeat across worktrees (a subfolder, or worktrees laid out as
  `<branch>/<repo>`), so two checkouts would share containers and volumes. Set
  `COMPOSE_PROJECT_NAME = "{{ config_root | basename | slugify }}-{{ config_root | hash(len=8) }}"` in `[env]`: the hash keeps two folders of one name apart.
- **A crash must end the daemon.** Compose can exit 0 when one service stops, and pitchfork never retries a clean exit: hence `--abort-on-container-exit` and `; exit 1`. Give app containers
  `init: true` and no reloader inside the container.
- **No `health_cmd`.** pitchfork kills a failed check with SIGKILL; the containers keep their ports, and every retry fails on "port already allocated".
- **`ready_cmd` probes the service, not the published port.** Docker opens the host port before the service listens, so a TCP probe on the host passes too early. An HTTP probe on the host
  waits for the service; for another protocol, probe inside the container, over TCP: `ready_cmd = "docker compose exec -T db pg_isready -q -h 127.0.0.1 -U postgres"`. (why: a new
  Postgres container first listens on its Unix socket only.)
- **Raise the stop timeout.** On stop, compose asks the engine to stop the containers (10s grace each). pitchfork kills the compose client after 5s; the engine still finishes, but `stop` returns
  before the containers are down, and an immediate `dev` races them. A `stop_signal` timeout above the slowest container's stop makes `stop` wait. (verified on mise 2026.11.6, Podman 5.8.2)
- **One name per daemon, on its `port`.** Named ports get no `<NAME>_URL` of their own and no name, so the service the browser or other services call goes on `port`. A stack with one host
  port, an HTTP one, takes `expect` and `bump` as in `dev.md` rule 3, and publishes `"127.0.0.1:${PORT:?run through mise}:<container port>"`. A stack with no HTTP service sets
  `proxy = false`. A compose project with more than one service that needs a name gets one daemon per such service: each runs `docker compose up <its services>` in the same compose
  project, with daemon `depends` between them in place of compose `depends_on`. Each passes its `$PORT` under its own variable, `run = 'APP_PORT="$PORT" docker compose up app …'` for
  `"127.0.0.1:${APP_PORT:?run through mise}:8080"`, and `[env]` holds a placeholder for each (`APP_PORT = "0"`), which the other compose commands read.
- **It is a daemon like the others:** `depends`, `ready_cmd`, `retry`, `mise daemons logs` (every service's output, prefixed) and the `dev:*` tasks work with no compose-specific branch.
- **Labelled ports in `dev:status`:** pitchfork's JSON has no names for named ports, so add compose's own view. `{% raw %}` keeps mise's templates off compose's `{{ }}`:
  `"docker compose ps --format 'table {% raw %}{{.Service}}\t{{.Status}}\t{{.Ports}}{% endraw %}'"`.
- **A task that calls `docker compose` gives it every variable the file requires** (compose reads the whole file for every command). The port block's variables reach tasks. One that
  exists only inside the daemon does not (`$PORT` of a daemon with `expect` and `bump`, `PITCHFORK_CA_FILE`): put a placeholder in front, `PORT=0 docker compose ps`.
- **`dev:reset <name>` gets a branch for the compose daemon's name**, ahead of the asset's `data_dir` lookup: `mise daemons stop <name>`, then `docker compose down --volumes`. (why: its
  data is in compose volumes, not in a `data_dir`.) Where several daemons share the compose project, remove only that service and its volume (`docker compose rm -sf db`, then
  `docker volume rm "${COMPOSE_PROJECT_NAME}_db-data"`).
- **Docker is a prerequisite:** declare it as a `[doctor.checks]` probe (see [prerequisite checks](../reference-setup-and-patterns.md#prerequisite-checks)).

## Checklist

- [ ] An existing compose file is kept, as one compose daemon: its ports on `127.0.0.1` from the daemon's env, a stop timeout, no `health_cmd`
- [ ] A crash ends the daemon: `--abort-on-container-exit`, `; exit 1`, and `init: true` on app containers
- [ ] `COMPOSE_PROJECT_NAME` comes from the worktree's path
- [ ] Docker or Podman is behind a `[doctor.checks]` probe
- [ ] The README says how a removed worktree's containers and volumes go: `mise x -- docker compose down --volumes` in it, after `mise run dev:down` and next to the `mise daemons prune` line
- [ ] **Run:** a second `mise run dev` changes nothing, and after `mise run dev:down` no container of the stack runs
