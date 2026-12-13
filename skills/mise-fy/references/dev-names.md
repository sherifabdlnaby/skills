# Services across repos, by name

Covers: when, the parts, adding it to a repo, rules, worktrees and branches, monorepos, browser apps, the docs a repo needs, a machine with no root, limits, on failure.

A service calls a service in another repo by its name, `https://<service>.<project>.localhost:8443`, written once in `[env]` as `<NAME>_URL`. No config holds another repo's path or port. It builds
on [`dev.md`](dev.md): every rule there holds unless this page says otherwise. Verified on mise 2026.12.5 and pitchfork 2.38.0, on macOS and Linux.

## When

- **Use it** when a service calls a service in another repo, or the user wants HTTPS URLs for the browser.
- **Stay on [`dev.md`](dev.md)** when every service runs in one mise project and none needs a name: a caller reads the other's port from env. (why: names need a setup step on each machine that
  asks for a password.)
- **Containers** that call these services: [`dev-containers.md`](dev-containers.md), on top of this page.

## Parts

All of it is built into mise and pitchfork ([URLs and worktrees](https://mise.jdx.dev/daemons/worktrees.html), [proxy](https://pitchfork.jdx.dev/guides/port-management.html)).

| Part                                  | Where                       | Gives                                                                                        |
| ------------------------------------- | --------------------------- | -------------------------------------------------------------------------------------------- |
| pitchfork's proxy                     | the machine, once           | a hostname for each daemon that has a `port` and no `proxy = false`; HTTPS with a trusted CA |
| `[daemons_settings] namespace`        | each repo                   | the `<project>` part of its hostnames and of its daemon IDs                                  |
| `<NAME>_URL` in `[env]`               | the repo that calls         | the address of a service in another repo, by name                                            |
| `depends = ["<project>/<service>"]`   | the daemon that calls       | `mise run dev` starts that service too, in its own repo                                      |
| `mise.local.toml`                     | one worktree, not committed | that worktree's own `<NAME>_URL`                                                             |

```text
https://api.acme-api.localhost:8443             the main checkout of the api repo
https://api.<worktree>.acme-api.localhost:8443  a linked worktree of it, named by its folder
```

## Add it to a repo

1. **Name the project and its daemons.** The label is unique on the machine: `<org>-<repo>`, never a generic word. A repo with one service names the daemon after the repo
   (`acme/web`: `[daemons.web]`, so `web.acme-web` and `acme-web/web`); a monorepo names each daemon after its app folder, and a datastore or broker takes the name of its kind (`postgres`,
   `kafka`). (why: another repo can then write the name before this repo has one.)

   ```toml
   [daemons_settings]
   namespace = "acme-web"
   ```

2. **HTTP daemons take a name and the next free port.** Drop `proxy = false`, and replace the port block with `port = { expect = [<n>], bump = true }`: pitchfork tries `<n>` and moves up while
   it is taken, so every repo and every worktree can ask for the same port. pitchfork sets `$PORT`: an app that reads it needs no port flag, and `ready_cmd` and `health_cmd` probe `$PORT`. This
   replaces `dev.md` rules 2 and 5 for these daemons. Presets and other non-HTTP daemons keep the port block, and a custom one keeps `proxy = false`.
   - **A daemon with a second port** (an HTTP port and one more in one process) lists both: `port = { expect = [8126, 8125], bump = true }`. The first one gets the name. `run` and the
     probes read `$PORT0` and `$PORT1`, and when one port is taken both move up by the same step. (verified on mise 2026.12.6)
   - **The port block on every port** (`port` and `ports.<name>`, `dev.md` rule 2) stays where the list does not fit: a task, the shell or another repo reads the second port (mise
     exports no variable for a port of the list, and a taken port moves the service with no error), or it is a UDP port (`bump` tests TCP only). mise refuses `expect` and `bump` next
     to `ports.<name>` ("ports cannot be combined with pitchfork's structured port"). Still drop `proxy = false`: `port` gets the name, and the probes read `$<NAME>_PORT`. E.g. a
     broker with a management UI: `port` is the UI, which gets the name, and `ports.amqp` is the port that other repos write (`127.0.0.1:5672`).
3. **Write the address of each service in another repo, and depend on it by ID.** Both are names: the address is `<service>.<project>`, the ID is `<project>/<service>`, with the other repo's
   `namespace` as `<project>`. The variable is `<SERVICE>_URL`, with the owner in front (`ACME_API_URL`) when this repo has a daemon of that name or calls two services of that
   name. (why: mise exports `<NAME>_URL` for each of the repo's own daemons, and an `[env]` line of that name replaces the repo's own address with no warning.)

   ```toml
   [env]
   API_URL = "https://api.acme-api.localhost:8443"

   [daemons.web]
   run = "exec node src/server.js --port $PORT"
   port = { expect = [3000], bump = true }
   ready_cmd = "curl -sf -m 2 http://127.0.0.1:$PORT/health"
   watch = ["src/**"]
   depends = ["acme-api/api"]
   retry = 3
   ```

4. **Add the machine steps to `setup`** (slow path, see the [lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)): `mise daemons register` at the end of `setup`'s `run`, and
   `setup:proxy` in `setup`'s `depends_post` and in `setup:stamp`'s `depends`. A repo that already has a setup stamp raises `setup_version`.

   ```toml
   [tasks."setup:proxy"]
   description = "Once per machine: turn on pitchfork's HTTPS proxy and trust its certificate, for https://*.localhost names (asks for a password)"
   raw = true
   run = '''
   pitchfork supervisor start >/dev/null 2>&1
   pitchfork proxy doctor >/dev/null 2>&1 && exit 0
   pitchfork settings set --global proxy.enable true
   pitchfork settings set --global proxy.port 8443
   status=0
   pitchfork proxy setup --yes || status=$?
   pitchfork supervisor stop
   exit "$status"
   '''
   ```

   - `pitchfork proxy doctor` fails while the supervisor is stopped, so the task starts it first. A supervisor that already runs is left alone.
   - The supervisor loads proxy settings when it starts, so the task stops it once, with the daemons of every project (see Safety in `dev.md`). The next `mise run dev` starts it again.
     It stops it also when `proxy setup` fails. (why: a supervisor that keeps running has the proxy off, and `mise run dev` then prints addresses that refuse connections.)
   - `mise daemons register` tells the machine about this repo's services without starting them, so another repo can depend on them and call them.
   - A CI job that starts the stack runs `setup` first. An agent that cannot answer the password prompt still adds the task: when `mise x -- pitchfork proxy doctor` fails, it tells the user to
     run `mise run setup`.

5. **`mise run dev`** starts this repo's daemons and the ones they depend on in other repos. `mise daemons urls` lists this repo's URLs.

## Rules

- **Code reads `<NAME>_URL`, never a hostname or a port.** `[env]` gives it to the shell, tasks, and every daemon. The same value works on the host and in a container.
- **No path to another repo, in any committed file.** The machine finds a service by its name, wherever its repo is cloned. A git-ignored `.env` can hold such a path, which no
  diff shows (e.g. the CA file of another repo's service): the service then fails to start where that repo is in another folder. Read the local `.env` in the
  [audit](env-and-secrets.md#audit), and tell the user.
- **The other repo runs once on the machine before it has a name.** Its `mise run setup` or `mise run dev` registers it. Until then `depends` on its ID fails, and its address answers "Unknown
  project". On a new machine, `mise run setup` runs in every repo first, in any order, then `mise run dev`.
- **`depends` by ID is the start order, not the address.** It starts the main checkout's service. A stopped service also starts on the first request to its name.
- **A dependency that fails to start stops the start of everything above it**, across repos, and also when the direct dependency already runs: pitchfork starts the whole chain
  ("Dependency failed, aborting remaining starts"). One broken repo stops `mise run dev` in every repo that reaches it. Repair that repo: the output names its daemon and its
  error. To work without it until then, `mise.local.toml` holds a copy of the calling daemon's whole block without that ID.
- **A start from another repo runs the daemon only.** A `depends` on its ID and a request to its name skip the `dev:setup` of the service's repo: the service then runs with no schema
  or no certificate, and its ready check can still pass. Setup that the service cannot run without goes on the daemon (`dev.md` rule 9): its `init` for setup of that one process
  (`init = "{{ mise_bin }} run dev:cert"`, never a bare `mise`), or a oneshot daemon with `task = "dev:setup"` that the service lists in `depends`.
- **Other repos start the declaration that the machine last saw.** After a change to a `[daemons]` block (a `git pull` too), run `mise run dev` or `mise daemons register` in that repo.
- **A daemon with `expect` and `bump` has its port in `$PORT` only, inside the daemon.** mise exports no `<NAME>_PORT` for it, and pitchfork's `{{ port }}` is the port it asked for, not
  always the port it got (mise 2026.12.6). An app that reads its port from its own variable gets it in `run`: `run = 'GATEWAY_PORT="$PORT" exec node src/server.js'`. Use `<NAME>_URL` in the
  shell and in tests. Never set `url` on such a daemon: mise renders it from the port it asked for.
- **A gRPC service sets `proxy_protocol = "h2c"`.** The proxy sends HTTP/1.1 to a service unless told otherwise, and a gRPC server rejects that (the name answers 502). Such a daemon takes
  no WebSocket.
  - **A client calls `<service>.<project>.localhost:8443` with TLS and the proxy's CA.** A client that opens a plaintext channel needs a switch in its code, since no env variable turns
    TLS on: `[env]` holds it next to the address (`BILLING_ADDR = "billing.acme-billing.localhost:8443"`, `BILLING_TLS = "true"`).
  - **The probes call the daemon's own port, in plaintext:** `ready_cmd = "grpcurl -plaintext -max-time 2 127.0.0.1:$PORT grpc.health.v1.Health/Check"`, with `grpcurl` in `[tools]`.
- **A plain TCP or UDP service has a port, not a name** (a datastore, a broker, a line protocol): the proxy carries HTTP, and TLS that it passes through (below). A datastore
  belongs to one repo, and another repo calls the service that owns it. When another repo must reach such a port, the caller lists the ID in `depends` and writes `127.0.0.1` and the
  fixed port in `[env]`, under the app's own variable (`KAFKA_BROKERS = "127.0.0.1:9092"`). A caller cannot tell who listens on a fixed port: when another program holds it (macOS AirPlay on
  7000, a port that OrbStack forwards), the connection opens and the caller talks to that program.
- **The repo that owns a service with no name** takes step 1 and the `mise daemons register` of step 4. Its daemon keeps the port block, with the well-known port as its base, and
  `proxy = false`. A well-known port of 5000 or 7000 is not kept: `dev.md` rule 2 wins, the daemon takes a base from the project's block, and its callers write that port. (why: on
  macOS AirPlay holds both, so the daemon does not start there.) It needs no `setup:proxy` unless one of its daemons has a name. Its README gives callers the address and the ID.
  Its probes speak its protocol. A line protocol with no client tool takes bash's `/dev/tcp`:
  `ready_cmd = '''bash -c 'exec 3<>/dev/tcp/127.0.0.1/$LEDGER_PORT && echo PING >&3 && read -t 2 -r r <&3 && [[ $r == PONG* ]]' '''`. (why: a probe that only opens the port
  passes on any program that holds it.)
- **A service that speaks TLS from its first byte can have a name:** `proxy_tls = "passthrough"` on its daemon (e.g. a TLS line protocol; Postgres 17 with clients that set
  `sslnegotiation=direct`). The proxy reads the name from the TLS hello and passes the bytes on, on the host and from a container. Use it where callers must follow a worktree of the
  service: the name follows the checkout, a port does not. It is no reason to put TLS on a datastore that has none.
  - **The daemon** has the TLS port as `port` and no `proxy = false`: the proxy passes to the first port, never to a `ports.<name>`. mise exports its `<NAME>_URL` with `https://`,
    whatever the protocol. (verified on pitchfork 2.38, Linux)
  - **The certificate** holds the name of this checkout, and the proxy's CA signs it. The daemon's `init` makes it: the name is the host in the daemon's own `$<NAME>_URL`, and the CA's
    key is `ca-key.pem` next to `$PITCHFORK_CA_FILE`. (why: each worktree has another name, and callers in other repos already trust that CA.)
  - **A caller** connects to `<service>.<project>.localhost:8443`, sends that name as the TLS server name, and verifies with `PITCHFORK_CA_FILE` (a container: the mounted CA). No
    file holds a path into the other repo.
- **`dev:down` stops this repo's daemons only.** The services it started in other repos keep running; stop them in their repo.
- **`dev:down` does not keep a service down.** The first request to its name and any `depends` on its ID start it again: stop its callers first. `mise x -- pitchfork disable <project>/<service>`
  keeps it down until `pitchfork enable`: its name answers 502, and `depends` skips it.
- **One command stops every project of the machine:** `mise x -- pitchfork stop --all --force`, from any repo. It stops a service before the services it depends on, so no caller
  starts one again. The proxy stays up, and so does the relay of the containers (`docker stop dev-host-relay`). `mise daemons stop --all` stops this project only.
- **No command starts every repo.** `mise run dev` in a repo starts what it depends on, so the repos that no other repo depends on start the rest. `mise x -- pitchfork list` shows
  every daemon of the machine, from any folder.
- **A person can let idle services stop:** `mise x -- pitchfork settings set --global proxy.idle_timeout 30m`, then one supervisor restart (it stops every project's daemons, see
  Safety in `dev.md`). A service that a request to its name started then stops after that time with no request through the proxy, with what it started through `depends`. What
  `mise run dev` started stays, and so does a service that a running one depends on. No task sets it: it is the person's own setting.
- **After a reboot only the relay container runs**, and every daemon that ran shows `errored` in `mise daemons ls` and `pitchfork list`. That is normal: `mise run dev` in any repo
  starts the supervisor and the proxy, and a request to a name starts its stack.
- **`mise x -- pitchfork boot enable`, once per machine, starts the supervisor at boot** (on Linux a systemd user unit; a person's choice, no task runs it). The proxy and most
  services that ran come back with no command. The unit holds the path of the pitchfork version that wrote it, and its supervisor runs `init` and `run` with systemd's `PATH`
  (`dev.md` rule 9). Stop that supervisor with `mise x -- pitchfork supervisor stop`: a kill or `systemctl stop` can leave the containers of compose daemons running, on their ports.
- **Daemons trust the proxy's CA through env.** pitchfork gives each daemon `PITCHFORK_CA_FILE` and `NODE_EXTRA_CA_CERTS`. Another runtime gets its own variable in `run`:
  `run = 'REQUESTS_CA_BUNDLE="$PITCHFORK_CA_FILE" exec python worker.py'`.

  | Runtime                                    | Reads the CA file from                                                                                                                  |
  | ------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------- |
  | Node, Bun                                  | `NODE_EXTRA_CA_CERTS`, which pitchfork sets                                                                                             |
  | Deno                                       | `DENO_CERT`                                                                                                                             |
  | Python                                     | `REQUESTS_CA_BUNDLE` (`requests`), `SSL_CERT_FILE` (httpx), `GRPC_DEFAULT_SSL_ROOTS_FILE_PATH` (grpcio)                                 |
  | Go on Linux, Rust with rustls-native-certs | `SSL_CERT_FILE`, in place of the system's roots                                                                                         |
  | Java                                       | no variable and no PEM: a copy of the JDK's `cacerts` with the CA added (`keytool -importcert`), passed as `-Djavax.net.ssl.trustStore` |
  | PHP curl                                   | `php -d curl.cainfo=<file>`                                                                                                             |

- **Tasks, tests and the shell are not daemons:** pitchfork gives them no CA variable. The CA file is
  `{{ env.PITCHFORK_STATE_DIR | default(value=xdg_state_home ~ '/pitchfork') }}/proxy/ca.pem`. curl reads the system store.
  - **`[env]` takes only a variable that adds to the trust roots:** `NODE_EXTRA_CA_CERTS` with the CA file, or `NODE_USE_SYSTEM_CA = "1"` (Node 22.23 and 24).
  - **A variable that replaces the trust roots goes in the `env` of the one task that calls a name** (`SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`, etc.), never in `[env]`. (why: `[env]`
    reaches every child of every task; `mise install` inside `mise run setup` and `uv sync` then trust only the proxy's CA and fail with "invalid peer certificate: UnknownIssuer".)
- **A run on macOS does not prove the CA setup.** There curl, Go, Rust with native roots and Apple's Python read the keychain, which holds the CA, and need no variable; Node, Bun,
  a Python from mise and Java need theirs on both systems. A variable that is missing for the first group fails on Linux only.
- **WebSocket and SSE go through the proxy.** A WebSocket address is the name with `wss://` (`wss://realtime.acme-realtime.localhost:8443/ws`). After the response headers, a
  response, a stream or a socket can be silent for any time; before them, the 120 s limit holds (see [Limits](#limits)).
- **A subdomain under a service name reaches the service** (`https://t1.edge.globex-edge.localhost:8443`, e.g. one per tenant), in a worktree too, with the full host in
  `X-Forwarded-Host`.
- **A service sees `Host: localhost:<port>`.** The proxy sends the name in `X-Forwarded-Host` and `X-Forwarded-Proto`, and mise gives a service its own address as `<NAME>_URL`. An app that
  builds absolute URLs or checks its host reads those. A redirect that a framework builds from `Host` leaves the name (FastAPI's slash redirect answers
  `location: https://localhost:8000/…`), and the framework's proxy switch does not repair it: uvicorn reads no forwarded host, and Express `trust proxy` gives the host with no `:8443`.
  Send relative redirects, or build the address from `<NAME>_URL`.
- **Debug a service as a daemon.** The name follows the daemon only: a copy started by hand gets no name, and a call to the name starts the daemon again. Put the debugger flag in `[env]` of
  `mise.local.toml` (e.g. `NODE_OPTIONS = "--inspect=127.0.0.1:9229"`) and restart the daemon. (why: a `[daemons.<name>]` block in `mise.local.toml` replaces the whole declaration.) When a
  second process of that runtime reads the same variable (a build tool that `run` starts first, e.g. Maven before `java`), both take the debug port and one fails: `run` then passes a
  variable of its own to the server only (`exec java ${API_JAVA_OPTS:-} …`), and `mise.local.toml` sets that one.
- **A request follows the caller's addresses.** A worktree of web that calls main billing gets main billing's api, also when api has a worktree.

## Worktrees and branches

- **A worktree has its own names and data**, in any folder (one under the repo's own folder also reads main's `mise.local.toml`, see the gotchas in `dev.md`), and it calls the main
  checkout of the other repos. `mise trust && mise run dev` in it is enough.
- **A branch across repos is one line per repo it calls.** The worktree that calls sets the address of the other repo's worktree in its `mise.local.toml`, then `mise daemons restart <caller>`:

  ```toml
  [env]
  API_URL = "https://api.api-fix-login.acme-api.localhost:8443"
  ```

  `mise run dev` in the other worktree gives it that name. `mise daemons register` alone is not enough in a new worktree: the first request then starts the daemon with no `deps` and no
  `dev:setup`, and the name answers 502.

- **A value that a template builds from an address keeps the committed address.** With `VITE_AUTH_URL = "{{ env.AUTH_URL }}"` in `mise.toml`, an `AUTH_URL` in `mise.local.toml`
  reaches the server and not the browser: mise renders the template before it reads the local file. The worktree's `mise.local.toml` sets both.
- **A service with no name has another port in a worktree.** Read it from `mise run dev:status` there, and write it in the caller's `mise.local.toml`.
- **A worktree of a service that reads a queue or a topic takes messages from the main checkout.** Both read the main checkout's broker: a queue splits the messages between them, and a
  Kafka group gives them to one member. For the time of the branch, keep main's consumer down (`mise x -- pitchfork disable <project>/<service>`, then `mise run dev:down`, in the main
  checkout), or give the branch its own broker: a worktree of the broker's repo, with its port in this worktree's `mise.local.toml`.
- `mise.local.toml` goes in `.gitignore`.

## Monorepo

One `mise.toml` at the git root, as in `dev.md`. mise exports `<NAME>_URL` for each of its HTTP daemons, so its services read each other's with no line in `[env]`. Another repo writes
`https://ledger.acme-platform.localhost:8443` and depends on `acme-platform/ledger`.

## Browser apps

- **The browser treats each repo as its own site.** A call from a page of one repo to a service of another needs CORS headers from that service, and a `SameSite` cookie does not go with it; inside one
  repo both work. The cookie fails in silence: the call that sets it answers 200, the browser drops it, and the next call answers 401. A frontend sends such calls through its own dev server, which
  passes them on to `API_URL` (Vite `server.proxy`, Next.js `rewrites`): a few lines in the frontend's config.
- **Linux browsers do not read the system store**, which is the only place where `pitchfork proxy setup` puts the CA and where `pitchfork proxy doctor` looks. Chrome and Chromium
  reject every name until the CA is in their own database:
  `certutil -d sql:$HOME/.pki/nssdb -A -t C,, -n pitchfork -i <CA file>` (package `libnss3-tools`; a machine with no database first runs
  `certutil -d sql:$HOME/.pki/nssdb -N --empty-password`). Firefox reads neither store. A test browser is the same: Chromium reads that database, WebKit the system store.
- **A dev server that checks the host of a request refuses the proxy's names** until its allow-list holds them, the worktree names too (Next.js:
  `allowedDevOrigins: ["*.<project>.localhost", "*.*.<project>.localhost"]`). Vite accepts `.localhost` names as it is.
- **A list of allowed origins in another repo** (CORS origins, redirect URIs) holds the frontend's main origin, with `:8443`: `https://web.acme-web.localhost:8443`. A worktree of the
  frontend has another origin, which the list lacks: a login from it answers 400. For that worktree, `[env]` in the `mise.local.toml` of the service that owns the list holds the whole
  list plus the new origin, then `mise daemons restart <service>`: a value in `[env]` there wins over the daemon's own `env`, and it replaces the list. (why: a `[daemons.<name>]` block
  there must repeat the whole declaration; one with only the changed key fails with "requires run".)

## Docs in the repo

The repo must run without this skill. Add to `AGENTS.md` (and the same in the README's "Run it locally"), adapted to the repo:

```markdown
## Local services across repos

- `mise run dev` starts this repo's services and the services of other repos they depend on. `mise daemons urls` prints this repo's URLs: `https://<service>.[<worktree>.]<project>.localhost:8443`.
- A service in another repo is reached by name. `[env]` in `mise.toml` holds its address as `<NAME>_URL`, and the daemon that calls it lists `<project>/<service>` in `depends`. Code reads the
  variable, never a hostname, a port, or a path to the other repo.
- A new HTTP service is a `[daemons.<name>]` block with `port = { expect = [<n>], bump = true }` that listens on `$PORT`. Every service may ask for the same port.
- A worktree calls the main checkout of other repos. To call another repo's worktree, put its address in `[env]` of this worktree's `mise.local.toml`
  (`https://<service>.<its worktree folder>.<project>.localhost:8443`), then `mise daemons restart <service>`.
- The names need pitchfork's proxy on this machine, and each repo set up once, the repos this one depends on too. `mise run setup` does both. `mise x -- pitchfork proxy doctor` checks the proxy.
```

A README that has a "debug in the foreground" section says to debug the service as a daemon instead (see Rules).

## A machine with no root

Nobody can answer the password prompt (a cloud machine with no sudo, an agent with no terminal). `pitchfork proxy setup` then cannot add the CA to the system store or redirect port 443.

- **`mise run setup` exits 1 there, each time**, in every repo that has `setup:proxy`, and `pitchfork proxy doctor` stays red. Each run stops the supervisor, with the daemons of every
  project. The setup writes no stamp, so the `enter` hook keeps its warning.
- **The names still work, on `:8443`.** The next `mise run dev` starts the supervisor with the proxy on. Daemons trust the CA through their env, and a container through its mount.
- **Nothing there can read the CA from the system store.** curl gets the CA file (`curl --cacert <file>`, or `CURL_CA_BUNDLE`), a task or a test gets its CA variable (see Rules), and
  `NODE_USE_SYSTEM_CA` has no effect.

## Limits

- **Each machine runs `mise run setup` once per repo.** Until then the repo's names do not answer.
- **One project label per repo.** The second repo that registers a label fails, in `mise run setup` and in `mise run dev`: "external configuration conflicts with namespace
  '<label>' (<folder of the first>)". `pitchfork proxy status` shows no conflict.
- **A label belongs to the project that registered it first.** When an older project on the machine holds the label of another repo, `depends` on its ID and a call to its name reach
  that project, with no error, and start its stopped daemons. `mise x -- pitchfork proxy status` shows the folder (`Dir`) behind each label.
- **The address holds `:8443`, and the port is part of the origin.** `pitchfork proxy setup` also redirects port 443, but the address without the port is another origin: lists of
  origins, CORS and host checks that hold `:8443` reject it (a login answers 400). It is also not there on every machine: another program can hold 443 (e.g. Tailscale), and on
  Linux a reboot removes the redirect. `mise run setup` does not put it back: `pitchfork proxy doctor` passes with `[warn] standard port`, so `setup:proxy` ends early
  (`mise x -- pitchfork proxy setup --yes` does, until the next reboot). Write and open the address with the port.
- **A first request to a stopped service waits 30 s for its start** (`proxy.auto_start_timeout`), then answers 502 while the start goes on; a request after the start answers. A
  caller gets the 502, not a longer wait: a service that starts slower (a first build, an image pull) is started by `mise run dev` or a `depends` on its ID, which wait for its
  ready check.
- **The proxy waits 120 s for the response headers**, counted from the start of the request, then answers 504. pitchfork 2.38 has no setting for it. A route that computes for longer
  before its first byte, a gRPC stream whose first message comes later, and an upload that takes longer all fail by name and pass by port. A service with such a response sends its headers
  first (Node `res.flushHeaders()`, gRPC `SendHeader`).
- **Python 3.13 and later reject the proxy's certificates** ("Missing Authority Key Identifier", pitchfork 2.38). Such a client turns the strict flag off for local runs
  (`ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT`). Python 3.12 and Node accept them.
- **One clone of a repo per machine.** A second clone cannot register the same `namespace`: before its first `mise run setup`, give it its own in its `mise.local.toml`. It is a
  main checkout, so its port-block daemons ask for the ports of the first clone ("daemon <name> would use port <n>, in use by <name> running in <folder>"): each one gets a copy
  of its whole block there, with another base. Daemons with `expect` and `bump` move by themselves, and worktrees need nothing. The clone of the fresh-clone smoke test is a second
  clone: `[daemons_settings] namespace = "<label>-smoke"` ([`mise-fy.md`](mise-fy.md#4-verify)).
- **A worktree folder named like a service takes that service's name from the main checkout.** `<folder>.<project>.localhost` is the worktree's stack page, so with a worktree in a folder
  `auth`, `auth.acme-auth.localhost` serves that page to every caller on the machine, and `pitchfork proxy status` shows no conflict. A registered worktree is enough, e.g. the first one in an
  `<id>/<repo>` layout of a repo whose service has the repo's name. Name a worktree folder after its branch; the name comes back when the worktree is removed.
- **Worktrees whose folders share a name get no name** (e.g. an `<id>/<repo>` layout), and their address answers from main. Commit a `pitchfork.toml` with
  `worktree_label = "{{ worktree.parent }}"`. mise 2026.12.6 does not render that rule in the `<NAME>_URL` it exports for such a worktree's own services: write those in the worktree's
  `mise.local.toml`.

## On failure

- **`missing_dependency`** from `mise run dev`, or **"Unknown project"** from a name -> that repo never ran on this machine: `mise run setup` (or `mise run dev`) in it.
  pitchfork's own `help:` line (add the daemon to `pitchfork.toml`) does not apply.
- **A name does not answer** -> `mise x -- pitchfork proxy doctor` names the failed part, and `mise run setup:proxy` repairs it. After a reboot, `mise run dev` in any repo starts the supervisor.
  Where `setup:proxy` fails on the password, see [A machine with no root](#a-machine-with-no-root).
- **"Failed to bind proxy server to port 8443"** in the output of `mise run dev`, which still exits 0 and prints the addresses -> another program holds 8443, and no name answers.
  Stop that program, then `mise x -- pitchfork supervisor stop` (it stops every project's daemons) and `mise run dev`: the proxy does not come back by itself.
- **TLS errors from a service** -> its runtime does not read `NODE_EXTRA_CA_CERTS`; pass `PITCHFORK_CA_FILE` in its own variable (see Rules).
- **TLS errors from a test, a task or the shell** -> it is not a daemon: set its CA variable (see Rules).
- **"invalid peer certificate: UnknownIssuer" from `mise install`, `uv` or another download** -> `[env]` holds a variable that replaces the trust roots (`SSL_CERT_FILE`, etc.): move it to the
  task that needs it (see Rules).
- **A name answers 404** -> the daemon is not registered yet: `mise run dev` in its repo (or `mise daemons register`). The name of a new worktree can take a second or two after its first start.
- **A name answers 502** -> its daemon does not start: `mise run dev` in that checkout (a new worktree needs it once), then `mise daemons logs <name>`.
