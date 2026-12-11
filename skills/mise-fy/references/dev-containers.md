# Containers that call host services

Covers: when, the parts and why each, adding it to a repo, rules, limits, on failure.

A service that runs in a container calls the services on the host with the same `<NAME>_URL` as a host process, a `https://*.localhost` name or a `127.0.0.1` port, with no host network. It builds
on [`dev-names.md`](dev-names.md) and on [Compose in `dev.md`](dev.md#compose); read those first. Verified on OrbStack (macOS) and rootful Docker on Linux.

## When

- **Use it** for a service that must run in a container (an image the project builds, a runtime with no mise tool) and calls services on the host.
- **Not for datastores or a container that calls nothing on the host:** a container daemon or a compose daemon from [`dev.md`](dev.md) is enough.

## Parts

All three are in the repo's `compose.yaml`. The machine needs nothing more.

| Part           | Why                                                                                                                                                                                                   |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `net` (gost)   | `*.localhost` and `127.0.0.1` in a container mean the container. `net` owns the app's network, and two iptables rules send a loopback connection that nothing in the container listens on to `relay`. |
| `relay` (gost) | On macOS the engine runs in a VM, so the container's host is not the Mac. `relay` runs with host network in the engine and connects to the host's `127.0.0.1`.                                        |
| `relay` volume | Holds the relay's Unix socket, so no port is published.                                                                                                                                               |

## Add it to a repo

1. **Copy [`assets/containers/compose.yaml`](../assets/containers/compose.yaml).** Change only the `app` service and the container port (`8000`). Keep `relay`, `net`, and the pinned image digest
   as they are. The service names stay the same in every repo: the compose project name keeps them apart.
2. **The daemon in `mise.toml`**, with a reference for each service the container calls:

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

## Rules

- **The app listens on `0.0.0.0:<container port>`.** `net` publishes it as the daemon's port on the host's `127.0.0.1`, and the proxy gives it a name like any other daemon.
- **Pass each `<NAME>_URL` with no value** (`API_URL:`). Compose copies it from the daemon's env, so the container gets the URL of this checkout's reference.
- **Mount the CA and point the runtime at it** (`SSL_CERT_FILE`, `NODE_EXTRA_CA_CERTS`, etc.), as in the asset. pitchfork sets `PITCHFORK_CA_FILE` for the daemon. `create_host_path: false` makes a
  missing CA an error, not an empty folder.
- **The [compose rules in `dev.md`](dev.md#compose) hold:** a crash must end the daemon (`init: true`, no reloader in the container, `; exit 1`), and no `health_cmd`.

## Limits

- **A container that mounts the `relay` volume reaches every port on the host's `127.0.0.1`.** Only `net` mounts it.
- **`net` needs `NET_ADMIN`** and an image with iptables TPROXY support.
- Untested: Docker Desktop, Colima, Podman, rootless Docker, Windows.

## On failure

- **`run through mise`** from compose -> it was started with a bare `docker compose up`. Use `mise run dev`.
- **The app reaches nothing on the host** -> `docker compose ps` shows `relay` and `net` running; else `mise daemons restart <name>`.
- **Port already allocated after a crash** -> `PORT=0 PITCHFORK_CA_FILE=/dev/null mise x -- docker compose down`, then `mise run dev`.
