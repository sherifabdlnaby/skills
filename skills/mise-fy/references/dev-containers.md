# Containers that call host services

Covers: when, the parts and why each, adding it to a repo, rules, limits, on failure.

A service that runs in a container calls the services on the host with the same `<NAME>_URL` as a host process, a `https://*.localhost` name or a `127.0.0.1` port, with no host network. Each compose
project keeps its own network: a container reaches a container of another project through the host, by name. It builds on [`dev-names.md`](dev-names.md) and on
[Compose in `dev.md`](dev.md#compose); read those first. Verified with Alpine and Debian images on OrbStack (macOS), and on Linux with rootful Docker, rootless Docker, and Podman 4.9 through its
Docker socket (one compose project per machine, see [Limits](#limits)).

## When

- **Use it** for a service that must run in a container (an image the project builds, a runtime with no mise tool) and calls services on the host.
- **Not for datastores or a container that calls nothing on the host:** a container daemon or a compose daemon from [`dev.md`](dev.md) is enough.

## Parts

| Part                    | Where                                   | Why                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ----------------------- | --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `net` (gost)            | each `compose.yaml`                     | `*.localhost` and `127.0.0.1` in a container mean the container. `net` owns the app's network and sends a loopback connection that nothing in it listens on to the relay. It is also the DNS server of that network: it answers `*.localhost` with `127.0.0.1` and passes every other name to the engine's DNS, because only Alpine images resolve `*.localhost` by themselves. IPv6 is off in `net`: musl and Go answer `*.localhost` with `::1` first, and `net` carries IPv4 only. |
| `dev-host-relay` (gost) | one container per machine               | On macOS the engine runs in a VM, so the container's host is not the Mac. The relay runs with host network in the engine and connects to the host's `127.0.0.1`.                                                                                                                                                                                                                                                                                                                      |
| `dev-host-relay` volume | Docker, shared by every compose project | Holds the relay's Unix socket, so no port is published.                                                                                                                                                                                                                                                                                                                                                                                                                               |

## Add it to a repo

1. **Copy [`assets/containers/compose.yaml`](../assets/containers/compose.yaml).** Change only the `app` service and the container port (`8000`). Keep `net` and the pinned image digest as they are.
   The service names stay the same in every repo: the compose project name keeps them apart.
   - **A repo that already has a compose file keeps it** (`dev.md` rule 1), with its file name and its service names. Add `net` from the asset, give the service that calls the host the
     lines of `app`, and set `net`'s alias to that service's name.
   - **An image whose `CMD` is a reloader** gets `command:` with the plain process on that service. The `Dockerfile` stays as it is.
2. **The daemon in `mise.toml`**, with the address and the ID of each service the container calls ([`dev-names.md`](dev-names.md#add-it-to-a-repo) step 3):

   ```toml
   [env]
   API_URL = "https://api.acme-api.localhost:8443"
   COMPOSE_PROJECT_NAME = "{{ config_root | basename | slugify }}-{{ config_root | hash(len=8) }}"

   [daemons.reports]
   run = "docker compose down --remove-orphans; docker compose up --build --abort-on-container-exit; exit 1" # any end but a stop is a crash
   port = { expect = [8000], bump = true }
   ready_cmd = { run = "curl -sf -m 2 http://127.0.0.1:$PORT/health", timeout = "2m" }
   stop_signal = { signal = "SIGTERM", timeout = "30s" }
   watch = ["src/**", "Dockerfile", "compose.yaml"] # a restart rebuilds the image (--build)
   depends = ["acme-api/api"]
   retry = 3
   ```

3. **The relay task**, listed in `dev:setup` so every `mise run dev` makes sure the relay runs. It is safe to run again and from any repo: the first repo to run it starts the one relay, and Docker
   restarts it with the engine. No `dev:down` stops it: `docker stop dev-host-relay` does.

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

- **The app listens on `0.0.0.0:<container port>`**, the same port in every container. `net` publishes it as the daemon's port on the host's `127.0.0.1`, and the proxy gives it a name like any
  other daemon.
- **Other containers of the compose project keep their compose names.** The app reaches them by service name (`db:5432`), and they reach the app as `app`, an alias on `net`. `net`
  keeps a DNS answer for 1 second (`ttl=1s`). (why: with the engine's own time to live, the app does not find a container that starts late for a minute, and calls one that was made
  again at its old address.)
- **Two apps in one compose project get one daemon and one `net` each.** Each `net` (a YAML anchor holds the shared lines) publishes its app's port and has its app's name as alias. Each
  daemon removes and starts only its own containers:
  `run = "docker compose rm -sf <its app> <its net>; docker compose up --abort-on-container-exit <its net> <its app>; exit 1"`. (why: `docker compose down` stops the other daemon's
  containers too, and with no removal a restart on Podman fails with "has dependent containers".)
- **Pass each `<NAME>_URL` with no value** (`API_URL:`). Compose copies it from the daemon's env, so the container gets this checkout's value.
- **Mount the CA and point the runtime at it**, as in the asset. pitchfork sets `PITCHFORK_CA_FILE` for the daemon. `create_host_path: false` makes a missing CA an error, not an empty folder.
  The asset's `SSL_CERT_FILE` is a placeholder: set the variable that each library in the app reads, more than one when it has more than one (the table in
  [`dev-names.md`](dev-names.md#rules)). `requests`, grpcio and PHP's curl do not read `SSL_CERT_FILE`. OrbStack copies the Mac's own root CAs into
  every container, so a run there proves neither the mount nor the variable: a run on Linux does.
- **A broker or a datastore of another repo has the same address as on the host:** `127.0.0.1` and its fixed port (`KAFKA_BROKERS = "127.0.0.1:9092"`), passed with no value like a
  `<NAME>_URL`. The relay carries it. A container that calls only such ports, and no `https://` name, needs no CA mount and no CA variable.
- **A one-off command in the app's image that calls a name** (a test, a script) runs in a task that depends on `dev`: `docker compose exec -T app <cmd>`, or
  `docker compose run --rm --no-deps app <cmd>` for a new container. The task's `env` sets `PORT = "0"` and `PITCHFORK_CA_FILE` to the CA file (its path is in the
  [rules of `dev-names.md`](dev-names.md#rules)), because only the daemon has them. Keep `--no-deps`. (why: without it compose sees another `PORT`, makes `net` again, and the running
  app loses its network.) A plain `docker run <image>` is outside `net`, so no name reaches the host.
- **The [compose rules in `dev.md`](dev.md#compose) hold:** a crash must end the daemon (`init: true`, no reloader in the container, `; exit 1`), and no `health_cmd`.
- **`docker compose down` before each `up`, and `--pids-limit=-1` on the relay, are for Podman.** Podman cannot replace `net` while `app` uses its network, and its Docker API gives a
  `docker run` container a limit of no extra processes. Both are harmless on Docker.
- **A checkout picks its engine with `DOCKER_CONTEXT`** in `[env]` of its `mise.local.toml` (`DOCKER_CONTEXT = "rootless"`). It reaches the daemon and the tasks, and each engine gets
  its own relay from `dev:relay`.
- **One image digest in two places:** `net` in `compose.yaml` and the `dev:relay` task. Change both together.

## Limits

- **A container that mounts the `dev-host-relay` volume reaches every port on the host's `127.0.0.1`.** Only `net` mounts it.
- **`net` needs `NET_ADMIN`**, a permission inside that one container, and an image with iptables TPROXY support.
- **`net` carries TCP only.** A UDP packet to `127.0.0.1` (e.g. StatsD) stays in the container and does not reach the host.
- **Podman 4.9 runs one compose project per machine.** With two, a container that stops in one project ends `docker compose up --abort-on-container-exit` in the other, so every
  container service on the machine restarts. Docker, rootful and rootless, keeps the projects apart.
- Untested: Docker Desktop, Colima, Windows.

## On failure

- **`run through mise`** from compose -> it was started with a bare `docker compose up`. Use `mise run dev`.
- **`failed to set IPV6_TRANSPARENT`** in `net`'s log -> harmless: the helper carries IPv4 loopback only.
- **`external volume "dev-host-relay" not found`** -> the relay never ran on this engine: `mise run dev:relay`, then `mise run dev`.
- **Every call from the app to the host fails (TLS end of file, `ECONNRESET`, a timeout) while the daemons show `running`** -> the relay is gone: `mise run dev` in any repo that has
  `dev:relay`. The apps need no restart.
