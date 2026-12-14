# Containers that call host services

Covers: when, the parts and why each, adding it to a repo, rules, all services in containers, limits, on failure, checklist.

A service that runs in a container calls the services on the host with the same `<NAME>_URL` as a host process, a `https://*.localhost` name or a `127.0.0.1` port, with no host network. Each compose
project keeps its own network: a container reaches a container of another project through the host, by name. It builds on [`connect.md`](connect.md) and on
[`compose.md`](compose.md#a-compose-stack); read those first. Verified with Alpine and Debian images on OrbStack (macOS), and on Linux with rootful Docker, rootless Docker, and Podman 4.9 through its
Docker socket (one compose project per machine, see [Limits](#limits)).

## When

- **Use it** for a service that must run in a container (an image the project builds, a runtime with no mise tool) and calls services on the host.
- **Not for datastores or a container that calls nothing on the host:** a container daemon or a compose daemon from [`dev.md`](../dev.md) is enough.
- **Every service of every repo is a container:** one shared network needs no helper, at a cost, see [All in containers](#all-in-containers).

## Parts

| Part                    | Where                                   | Why                                                                                                                                                                                                                                                                                                                                                                             |
| ----------------------- | --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `net` (gost)            | each `compose.yaml`                     | `*.localhost` and `127.0.0.1` in a container mean the container. `net` owns the app's network and sends a loopback connection that nothing in it listens on to the relay. It is also the DNS server of that network: it answers `*.localhost` with `127.0.0.1` and passes every other name to the engine's DNS, because only Alpine images resolve `*.localhost` by themselves. |
| `dev-host-relay` (gost) | one container per machine               | On macOS the engine runs in a VM, so the container's host is not the Mac. The relay runs with host network in the engine and connects to the host's `127.0.0.1`.                                                                                                                                                                                                                |
| `dev-host-relay` volume | Docker, shared by every compose project | Holds the relay's Unix socket, so no port is published.                                                                                                                                                                                                                                                                                                                         |

## Add it to a repo

1. **Copy [`assets/containers/compose.yaml`](../../assets/containers/compose.yaml).** Change only `app` and the container port (`8000`). Keep `net` and the pinned image digest as they are.
   The compose names stay the same in every repo: the compose project name keeps them apart.
   - **A repo that already has a compose file keeps it** (`dev.md` rule 1), with its file name and its compose names. Add `net` from the asset, give the container that calls the host the
     lines of `app`, and set `net`'s alias to its name. An image whose `CMD` is a reloader gets `command:` with the plain process.
2. **The service in `mise.toml`**, with the address of each service the container calls, and the ID of each one it cannot start without ([`connect.md`](connect.md#the-address-of-a-service) step 3):

   ```toml
   [env]
   API_URL = "https://api.acme-api.localhost:8443"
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

3. **The relay task**, which the service's `init` runs: every start makes sure the relay runs, also a start from another repo (`dev.md` rule 9). It is safe to run again and from any
   repo: the first repo to run it starts the one relay, and Docker restarts it with the engine.

   ```toml
   [tasks."dev:relay"]
   description = "Start the machine's relay container, which lets containers reach services on this host (safe to run again, from any repo)"
   run = '''
   docker start dev-host-relay >/dev/null 2>&1 ||
     docker run -d --name dev-host-relay --restart unless-stopped --pids-limit=-1 --network host -v dev-host-relay:/relay \
       -e GOST_LOGGER_LEVEL=warn --entrypoint sh \
       gogost/gost@sha256:f266f957c6e4f8d433ed23202a5745fa4969d08f3f0ef034fb9357345e16ad67 \
       -c "rm -f /relay/sock && exec gost -L 'relay+unix:///relay/sock?bypass=~127.0.0.0/8'" >/dev/null 2>&1 ||
     [ -n "$(docker ps -q -f name=^dev-host-relay$)" ] # another repo started it at the same time
   '''
   ```

## Rules

- **The app listens on `0.0.0.0:<container port>`**, the same port in every container. `net` publishes it as the service's port on the host's `127.0.0.1`, and the proxy gives it a name like any
  other service.
- **Other containers of the compose project keep their compose names.** The app reaches them by compose name (`db:5432`), and they reach the app as `app`, an alias on `net`.
- **Two apps in one compose project get one `[daemons]` block and one `net` each** (a YAML anchor holds the shared lines of `net`). Each service removes and starts only its own containers:
  `run = "docker compose rm -sf <its app> <its net>; docker compose up --abort-on-container-exit <its net> <its app>; exit 1"`. (why: `docker compose down` stops the other service's
  containers too.)
- **Pass each `<NAME>_URL` with no value** (`API_URL:`). Compose copies it from the service's env, so the container gets this checkout's value.
- **Mount the CA and point the runtime at it**, as in the asset. pitchfork sets `PITCHFORK_CA_FILE` for the service. `create_host_path: false` makes a missing CA an error, not an empty folder.
  The asset's `SSL_CERT_FILE` is a placeholder: set the variable that each library in the app reads (the table in [`connect.md`](connect.md#certificates)). `requests`, grpcio and
  PHP's curl do not read `SSL_CERT_FILE`.
- **A broker or a datastore of another repo has the same address as on the host:** `127.0.0.1` and its fixed port (`KAFKA_BROKERS = "127.0.0.1:9092"`), passed with no value like a
  `<NAME>_URL`. A container that calls only such ports needs no CA mount and no CA variable.
- **The [compose rules](compose.md#a-compose-stack) hold:** a crash must end the service (`init: true`, no reloader in the container, `; exit 1`), and no `health_cmd`.
- **`docker compose down` before each `up`, and `--pids-limit=-1` on the relay, are for Podman.** Podman cannot replace `net` while `app` uses its network, and its Docker API gives a
  `docker run` container a limit of no extra processes. Both are harmless on Docker.
- **One image digest in two places:** `net` in `compose.yaml` and the `dev:relay` task. Change both together.

## All in containers

When every service of every repo runs in a container, the compose projects can share one network, with no `net`, no relay and no CA. Offer it; do not pick it for the user. Verified on Docker.

- **One network for the machine**, from a task that is safe to run again (`docker network inspect dev >/dev/null 2>&1 || docker network create dev`). Each `compose.yaml` declares it
  `external: true`.
- **A service that another repo calls takes the alias `<service>.<namespace>` on that network**, and the caller's `[env]` holds `http://<service>.<namespace>:<container port>`.
- **The cost:** a process on the host and the browser reach such a service by its published port or its `https://*.localhost` name, which is not the address that containers use. Two
  checkouts of a repo answer one alias, and callers reach both, so one worktree of it runs at a time.

## Limits

- **A container that mounts the `dev-host-relay` volume reaches every port on the host's `127.0.0.1`.** Only `net` mounts it.
- **`net` needs `NET_ADMIN`**, a permission inside that one container, and an image with iptables TPROXY support.
- **`net` carries TCP only.** A UDP packet to `127.0.0.1` (e.g. StatsD) stays in the container and does not reach the host.
- **Podman 4.9 runs one compose project per machine.** With two, a container that stops in one project restarts every container service on the machine. Docker keeps the projects
  apart.
- Untested: Docker Desktop, Colima, Windows.

## On failure

- **`run through mise`** from compose -> it was started with a bare `docker compose up`. Use `mise run dev`.
- **`failed to set IPV6_TRANSPARENT`** in `net`'s log -> harmless: the helper carries IPv4 loopback only.
- **`external volume "dev-host-relay" not found`, or every call from the app to the host fails while `mise daemons status` shows `running`** -> the relay is not running:
  `mise run dev:relay`, then `mise run dev`.

## Checklist

- [ ] `net` is the asset's, unchanged, with the same image digest as the `dev:relay` task
- [ ] The app uses `network_mode: service:net`, listens on `0.0.0.0`, and gets each `<NAME>_URL` with no value
- [ ] The service's `init` runs `dev:relay`
- [ ] The CA file is mounted, and the variable of each library in the app points to it
- [ ] **Run:** the container reaches a name on the host, and a caller on the host reaches the container by its name
- [ ] **Run:** `dev:relay` from two repos leaves one `dev-host-relay` container
