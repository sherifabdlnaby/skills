# Containers that call host services

A service in a container calls the services on the host with the same `<NAME>_URL` as a host process (a `https://*.localhost` name or a `127.0.0.1` port), with no host network, and each compose
project keeps its own network. It builds on [`connect.md`](connect.md) and [`compose.md`](compose.md#a-compose-stack): read those first. Use it for a service that must run in a container and calls
the host; a datastore or a container that calls nothing on the host needs only `compose.md`. Verified on OrbStack (macOS), and on Linux with rootful Docker, rootless Docker and Podman 4.9.

**Only on request, and experimental.** Apply this page when the user asks for it in so many words. In a conversion or an audit, do not apply it and do not offer it: say in one line of the
summary that a container of the project calls the host and that this level exists. (why: it adds two helper containers and a pinned image to a setup that is else only mise config.)

**Parts.** `net` (gost, in each `compose.yaml`) owns the app's network: it sends a loopback connection that nothing in the container listens on to the relay, and answers `*.localhost` with
`127.0.0.1` as the network's DNS server. `dev-host-relay` (gost, one container per machine, host network) connects to the host's `127.0.0.1`; its Unix socket lives in the `dev-host-relay` volume,
so no port is published.

## Add it to a repo

1. **Copy [`assets/containers/compose.yaml`](../../assets/containers/compose.yaml).** Change only `app` and the container port (`8000`); keep `net` and the pinned image digest. The compose names
   stay the same in every repo. A repo that already has a compose file keeps it: add `net` from the asset, give the container that calls the host the lines of `app`, and set `net`'s alias to its
   name. An image whose `CMD` is a reloader gets `command:` with the plain process.
2. **The service in `mise.toml`**, with the address of each service the container calls ([`connect.md`](connect.md#the-address-of-a-service)):

   ```toml
   [vars]
   billing_api = "billing-api.acme"

   [env]
   BILLING_API_URL = "https://{{ vars.billing_api }}.localhost:8443"
   COMPOSE_PROJECT_NAME = "{{ config_root | basename | slugify }}-{{ config_root | hash(len=8) }}"

   [daemons.reports]
   run = "docker compose down --remove-orphans; docker compose up --build --abort-on-container-exit; exit 1" # any end but a stop is a crash
   init = "{{ mise_bin }} run dev:relay"
   port = { expect = [8000], bump = true }
   ready_cmd = { run = "curl -sf -m 2 http://127.0.0.1:$PORT/health", timeout = "2m" }
   stop_signal = { signal = "SIGTERM", timeout = "30s" }
   watch = ["src/**", "Dockerfile", "compose.yaml"] # a restart rebuilds the image (--build)
   retry = 3
   ```

3. **The relay task**, which the service's `init` runs, so every start makes sure the relay runs. Copy it as it is:

   ```toml
   [tasks."dev:relay"]
   description = "Start the machine's relay container, which lets containers reach services on this host (safe to run again, from any repo)"
   run = '''
   docker start dev-host-relay >/dev/null 2>&1 ||
     docker run -d --name dev-host-relay --restart unless-stopped --pids-limit=-1 --network host -v dev-host-relay:/relay \
       -e GOST_LOGGER_LEVEL=warn --entrypoint sh \
       gogost/gost@sha256:f266f957c6e4f8d433ed23202a5745fa4969d08f3f0ef034fb9357345e16ad67 \
       -c "rm -f /relay/sock && exec gost -L 'relay+unix:///relay/sock?bypass=~127.0.0.0/8'" >/dev/null 2>&1 ||
     docker start dev-host-relay >/dev/null # another repo made it at the same time
   '''
   ```

## Rules

- **The app listens on `0.0.0.0:<container port>`.** `net` publishes it on the host's `127.0.0.1`, and the proxy gives it a name like any other service.
- **Containers of the compose project keep their compose names:** the app reaches them as `db:5432`, and they reach the app as `app`, an alias on `net`.
- **Pass each `<NAME>_URL` with no value** (`BILLING_API_URL:`), so the container gets this checkout's value. A broker or datastore of another repo keeps its host address (`127.0.0.1` and the port),
  passed the same way.
- **Mount the CA and point the runtime at it**, as in the asset (`create_host_path: false` makes a missing CA an error). The asset's `SSL_CERT_FILE` is a placeholder: set the variable that each
  library in the app reads ([`connect.md`](connect.md#certificates)). A container that calls only ports needs no CA.
- **Two apps in one compose project get one `[daemons]` block and one `net` each** (a YAML anchor for the shared lines). Each removes and starts only its own containers:
  `run = "docker compose rm -sf <its app> <its net>; docker compose up --build --abort-on-container-exit <its net> <its app>; exit 1"` (`docker compose down` stops the other service too).
- **The [compose rules](compose.md#a-compose-stack) hold:** a crash ends the service, and no `health_cmd`.
- **`docker compose down` before each `up`, and `--pids-limit=-1` on the relay, are for Podman;** harmless on Docker. The image digest is in two places (`net` and `dev:relay`): change both.

## All in containers

When every service of every repo runs in a container, the compose projects can share one network, with no `net`, no relay and no CA. Offer it; do not pick it for the user.

- **One network for the machine**, from a task that is safe to run again (`docker network inspect dev >/dev/null 2>&1 || docker network create dev`); each `compose.yaml` declares it
  `external: true`. A service that another repo calls takes the alias `<service>.<label>` on it, and the caller's `[env]` holds `http://<service>.<label>:<container port>`.
- **The cost:** the host and the browser reach such a service by another address than containers do, and two checkouts of a repo answer one alias, so one worktree of it runs at a time.

## Limits

- **A container that mounts the `dev-host-relay` volume reaches every port on the host's `127.0.0.1`.** Only `net` mounts it. `net` needs `NET_ADMIN` inside that one container.
- **TCP only:** a UDP packet to `127.0.0.1` (StatsD) stays in the container.
- **Podman 4.9 runs one compose project per machine** (with two, a container that stops restarts every container service). Untested: Docker Desktop, Colima, Windows.

## On failure

- **`run through mise`** from compose -> it was started with a bare `docker compose up`: use `mise run dev`.
- **`failed to set IPV6_TRANSPARENT`** in `net`'s log -> harmless.
- **`external volume "dev-host-relay" not found`, or every call to the host fails while the service runs** -> the relay is down: `mise run dev:relay`, then `mise run dev`.

## Checklist

- [ ] `net` is the asset's, unchanged, with the same image digest as the `dev:relay` task; the service's `init` runs `dev:relay`
- [ ] The app uses `network_mode: service:net`, listens on `0.0.0.0`, and gets each `<NAME>_URL` with no value
- [ ] The CA file is mounted, and the variable of each library in the app points to it
- [ ] **Run:** the container reaches a name on the host, and a caller on the host reaches the container by its name
- [ ] **Run:** `dev:relay` from two repos leaves one `dev-host-relay` container
