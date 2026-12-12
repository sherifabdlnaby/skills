# Containers that call host services

Covers: when, the two ways, the daemon, the helper way, the own-address way, limits, on failure.

A service that runs in a container calls the services on the host through the same variable as a host process, `<NAME>_URL`, with no host network. It builds on [`dev-names.md`](dev-names.md) and on
[Compose in `dev.md`](dev.md#compose); read those first. Verified on OrbStack (macOS) and rootful Docker on Linux.

## When

- **Use it** for a service that must run in a container (an image the project builds, a runtime with no mise tool) and calls services on the host.
- **Not for datastores or a container that calls nothing on the host:** a container daemon or a compose daemon from [`dev.md`](dev.md) is enough.

## Two ways

`*.localhost` and `127.0.0.1` in a container mean the container, so the host's URL does not work there as it is.

|                              | Helpers (default)                             | Own address                                                     |
| ---------------------------- | --------------------------------------------- | --------------------------------------------------------------- |
| The container's `<NAME>_URL` | the same value as on the host                 | `http://host.docker.internal:<port>`, written in `compose.yaml` |
| In `compose.yaml`            | the app, `net` and `relay`                    | the app                                                         |
| Needs                        | `NET_ADMIN` on `net`                          | on Linux, each called service listens on `0.0.0.0`              |
| Reaches                      | every name and port on the host's `127.0.0.1` | the ports that `compose.yaml` names                             |

- **Take the helpers** unless the user asks for the own-address way, or everyone on the project develops on macOS. (why: on Linux the own-address way opens each called service to the local
  network.)
- **Code is the same in both.** It reads `<NAME>_URL`; only the value differs.

## The daemon

The same in both ways, with a reference for each service the container calls:

```toml
[env]
COMPOSE_PROJECT_NAME = "{{ config_root | basename | slugify }}-{{ config_root | hash(len=8) }}"

[daemons.api]
project = "../api"

[daemons.reports]
run = "docker compose up --build --abort-on-container-exit; exit 1" # runs until pitchfork stops it; any other end is a crash
port = { auto = true, base = 14100, stride = 10 }
ready_cmd = { run = "curl -sf -m 2 http://127.0.0.1:$REPORTS_PORT/health", timeout = "2m" }
stop_signal = { signal = "SIGTERM", timeout = "30s" }
watch = ["src/**", "Dockerfile", "compose.yaml"] # a restart rebuilds the image (--build)
depends = ["api"]
retry = 3
```

- **The app listens on `0.0.0.0:<container port>`.** Compose publishes it as the daemon's port on the host's `127.0.0.1`, and the proxy gives it a name like any other daemon.
- **The [compose rules in `dev.md`](dev.md#compose) hold:** a crash must end the daemon (`init: true`, no reloader in the container, `; exit 1`), and no `health_cmd`.

## Helpers

Copy [`assets/containers/compose.yaml`](../assets/containers/compose.yaml). Change only the `app` service and the container port (`8000`). Keep `relay`, `net`, and the pinned image digest as they
are. The service names stay the same in every repo: the compose project name keeps them apart.

| Part           | Why                                                                                                                                                            |
| -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `net` (gost)   | Owns the app's network. Two iptables rules send a loopback connection that nothing in the container listens on to `relay`.                                     |
| `relay` (gost) | On macOS the engine runs in a VM, so the container's host is not the Mac. `relay` runs with host network in the engine and connects to the host's `127.0.0.1`. |
| `relay` volume | Holds the relay's Unix socket, so no port is published.                                                                                                        |

- **Pass each `<NAME>_URL` with no value** (`API_URL:`). Compose copies it from the daemon's env, so the container gets the URL of this checkout's reference.
- **Mount the CA and point the runtime at it** (`SSL_CERT_FILE`, `NODE_EXTRA_CA_CERTS`, etc.), as in the asset. pitchfork sets `PITCHFORK_CA_FILE` for the daemon. `create_host_path: false` makes a
  missing CA an error, not an empty folder.

## Own address

The container gets its own value for each variable, built from the port that the reference exports. It needs no helper, no CA and no extra permission:

```yaml
services:
  app:
    build: .
    init: true
    ports: ["127.0.0.1:${PORT:?run through mise}:8000"] # PORT: the daemon's own port, set by pitchfork
    extra_hosts: ["host.docker.internal:host-gateway"] # for Linux; Docker on macOS sets the name itself
    environment:
      PORT: 8000
      API_URL: http://host.docker.internal:${API_PORT:?run through mise}
```

- **One line per service the container calls**, from the `<NAME>_PORT` of its reference. A datastore takes the same form: `REDIS_URL: redis://host.docker.internal:${CACHE_PORT:?run through mise}`.
- **On Linux, each called service must listen on `0.0.0.0`**, not on `127.0.0.1`: there `host.docker.internal` is the bridge address. This opens the service to the local network. On macOS the
  services stay on `127.0.0.1`.
- **Plain HTTP by port.** The container does not use the names or the proxy, so a request does not start a stopped service: `depends` on the reference does.

## Limits

- **Helpers: a container that mounts the `relay` volume reaches every port on the host's `127.0.0.1`.** Only `net` mounts it.
- **Helpers: `net` needs `NET_ADMIN`** and an image with iptables TPROXY support. A Docker setup that forbids added capabilities needs the own-address way.
- Untested: Docker Desktop, Colima, Podman, rootless Docker, Windows.

## On failure

- **`run through mise`** from compose -> it was started with a bare `docker compose up`. Use `mise run dev`.
- **Helpers: the app reaches nothing on the host** -> `docker compose ps` shows `relay` and `net` running; else `mise daemons restart <name>`.
- **Own address: connection refused on Linux** -> the called service listens on `127.0.0.1`. Make it listen on `0.0.0.0`, or use the helpers.
- **Port already allocated after a crash** -> `PORT=0 PITCHFORK_CA_FILE=/dev/null mise x -- docker compose down`, then `mise run dev`.
