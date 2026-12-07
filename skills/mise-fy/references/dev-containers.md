# Containers that call devloop names

Covers: when, the parts and why each, adding it to a repo, rules, limits, on failure.

A service that runs in a container calls `https://<environment>.<service>.<namespace>.localhost:8443` with the same `[env]` value as a host process, with no host network. It builds on
[`dev-names.md`](dev-names.md); read that first. Verified on OrbStack (macOS), rootful Docker 25+ and rootless Docker on Linux.

## When

- **Use it** for an HTTP service that must run in a container (an image the project builds, a runtime with no mise tool) and calls other devloop services.
- **Not for datastores or a container nobody calls out of:** a container daemon or compose daemon from [`dev.md`](dev.md) is enough.

## Parts

| Part                       | Where                                           | Why                                                                                                                                                                                                               |
| -------------------------- | ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `<app>-net` sidecar (gost) | each `compose.yaml`; the app shares its network | `*.localhost` resolves to `127.0.0.1`, which in a container is the container. Two iptables rules send loopback connections that nothing in the container listens on to the relay; the app's own ports stay local. |
| `devloop-relay` container  | one per machine; `dev:machine` starts it        | On macOS the engine runs in a VM, so the container's host is not the Mac. The relay runs with host network in the engine and forwards to the host's `127.0.0.1`. Restarts with the engine.                        |
| `devloop` volume           | Docker                                          | holds the relay's Unix socket, so no port is published.                                                                                                                                                           |

## Add it to a repo

1. Copy [`assets/devloop/compose.yaml`](../assets/devloop/compose.yaml) and rename `app`/`app-net`. Keep the `x-loopback` anchor verbatim, with the pinned image digest.
2. The daemon in `mise.toml`:

   ```toml
   [env]
   COMPOSE_PROJECT_NAME = "{{ config_root | basename | slugify }}-{{ config_root | hash(len=8) }}"

   [daemons.app]
   run = "docker compose up --build --abort-on-container-exit app-net app; exit 1" # runs until pitchfork stops it; any other end is a crash
   port = { expect = [8000], bump = true }
   ready_cmd = { run = "curl -sf -m 2 http://127.0.0.1:$PORT/health", timeout = "2m" }
   stop_signal = { signal = "SIGTERM", timeout = "30s" }
   watch = ["src/**", "Dockerfile", "compose.yaml"] # a restart rebuilds the image (--build)
   retry = 3
   ```

3. `devloop.toml`'s `dev:machine` starts the relay in any repo that has `compose.yaml`, and `dev:down` runs `docker compose down`.

## Rules

- **The app listens on `0.0.0.0:<container port>`**; the sidecar publishes it as `127.0.0.1:${PORT}` on the host.
- **Pass URLs by name only** (`API_URL:` with no value): compose copies the value from mise's `[env]`, so the container gets the environment's URL.
- **Mount the CA and point the runtime at it** (`SSL_CERT_FILE`, `NODE_EXTRA_CA_CERTS`, etc.), as in the asset. `create_host_path: false` makes a missing CA an error, not an empty folder.
- **The [compose rules in `dev.md`](dev.md#compose) hold:** a crash must end the daemon (`init: true`, no reloader in the container, `; exit 1`), and no `health_cmd`.

## Limits

- **Any container that mounts the `devloop` volume reaches every port on the host's `127.0.0.1`.** Only the sidecar mounts it.
- **The sidecar needs `NET_ADMIN`** and an image with iptables TPROXY support (glibc images untested).
- **OrbStack copies the Mac's trusted CAs into its Linux VM**, so inside an OrbStack *machine* two CAs share the name "Pitchfork Local CA" and system-store TLS fails. Containers are not affected.
- Untested: Docker Desktop, Colima, Podman, Windows.

## On failure

- **`run through mise`** from compose -> started with bare `docker compose up`; use `mise run dev`.
- **The app reaches nothing on `*.localhost`** -> `docker ps -f name=devloop-relay` shows it running; else `mise run dev` (it starts the relay).
- **Port already allocated after a crash** -> `mise run dev:down`, then `mise run dev`.
