# Services across repos, by name

Covers: terms, when, the parts, adding it to a repo, rules, worktrees and branches, monorepos, browser apps, the docs a repo needs, a machine with no root, upstream changes to watch, limits,
on failure.

A service calls a service in another repo by its name, `https://<service>.<namespace>.localhost:8443`, written once in `[env]` as `<NAME>_URL`. No config holds another repo's path or port. It builds
on [`dev.md`](dev.md): every rule there holds unless this page says otherwise. One file holds the parts: [`assets/names/mise.toml`](../assets/names/mise.toml). Verified on mise 2026.12.6 and
pitchfork 2.38.0, on macOS and Linux.

## Terms

| Term           | What it is                                                                                   | Example                               |
| -------------- | -------------------------------------------------------------------------------------------- | ------------------------------------- |
| Machine        | one computer: one pitchfork supervisor, one proxy on port 8443                               |                                       |
| Project        | a repo as the machine knows it, after its one `mise run setup`; a monorepo is one project    |                                       |
| Namespace      | the project's short name, unique on the machine: `[daemons_settings] namespace`              | `acme-api`                            |
| Service        | one process that the project runs: a `[daemons.<service>]` block (the tool's word is daemon) | `api`, `postgres`                     |
| ID             | how another repo starts a service: `<namespace>/<service>` in `depends`                      | `acme-api/api`                        |
| Name           | the host name of an HTTP service, made by the proxy                                          | `api.acme-api.localhost`              |
| Address        | the name with scheme and port, what code reads from `<NAME>_URL`                             | `https://api.acme-api.localhost:8443` |
| Worktree label | the folder name of a git worktree, in the middle of the name                                 | `api.fix-login.acme-api.localhost`    |

## When

- **Use it** when a service calls a service in another repo, or the user wants HTTPS addresses for the browser.
- **Stay on [`dev.md`](dev.md)** when every service runs in one mise project and none needs a name: a caller reads the other's port from env. (why: names need a setup step on each machine that
  asks for a password.)
- **Containers** that call these services: [`dev-containers.md`](dev-containers.md), on top of this page.

## Parts

All of it is built into mise and pitchfork ([URLs and worktrees](https://mise.jdx.dev/daemons/worktrees.html), [proxy](https://pitchfork.jdx.dev/guides/port-management.html)).

| Part                                  | Where                       | Gives                                                                                     |
| ------------------------------------- | --------------------------- | ----------------------------------------------------------------------------------------- |
| pitchfork's proxy                     | the machine, once           | a name for each service that has a `port` and no `proxy = false`; HTTPS with a trusted CA |
| `<NAME>_URL` in `[env]`               | the repo that calls         | the address of a service in another repo                                                  |
| `depends = ["<namespace>/<service>"]` | the service that calls      | `mise run dev` starts a service that this one cannot start without, in its own repo       |
| `mise.local.toml`                     | one worktree, not committed | the worktree of another repo that this one calls                                          |

## Add it to a repo

1. **Name the project and its services.** The namespace is unique on the machine: `<org>-<repo>`, never a generic word. A repo with one service names it after the repo
   (`acme/web`: `[daemons.web]`), a monorepo names each service after its app folder, and a datastore or broker takes the name of its kind (`postgres`, `kafka`). (why: another repo can
   then write the name before this repo has one.)

   ```toml
   [daemons_settings]
   namespace = "acme-web"
   ```

2. **HTTP services take a name and the next free port.** Drop `proxy = false`, and replace the port block with `port = { expect = [<n>], bump = true }`: pitchfork tries `<n>` and moves up while
   it is taken, so every repo and every worktree can ask for the same port. pitchfork sets `$PORT`: an app that reads it needs no port flag, and `ready_cmd` and `health_cmd` probe `$PORT`. This
   replaces `dev.md` rules 2 and 5 for these services. Presets and other non-HTTP services keep the port block, and a custom one keeps `proxy = false`.
   - **A service with a second port keeps the port block on both** (`port` and `ports.<name>`, `dev.md` rule 2): mise refuses `expect` and `bump` next to `ports.<name>` ("ports cannot
     be combined with pitchfork's structured port"). Still drop `proxy = false`: `port` gets the name, and the probes read `$<NAME>_PORT`.
3. **Write the address of each service in another repo, with that repo's namespace in `[vars]`; list in `depends` only what this service cannot start without.** The variable is `<SERVICE>_URL`, with
   the owner in front (`ACME_API_URL`) when this repo has a service of that name. (why: mise exports `<NAME>_URL` for the repo's own services, and an `[env]` line of that name replaces it with no
   warning.) `[vars]` holds the namespace once for every address of that repo, so a worktree changes one line. (why: a variable in `[env]` cannot do that: a new value in `mise.local.toml` does not
   change an address that `mise.toml` made from it.) `depends` lists the ID of a service that has only a port (the broker or datastore of another repo), or that this one calls while it starts. It does
   not list a service that this one calls only when a request comes in: the first request to its name starts that service, with its own `depends`.

   ```toml
   [vars]
   api = "acme-api" # the namespace of repo acme/api

   [env]
   API_URL = "https://api.{{ vars.api }}.localhost:8443" # called per request: not in depends
   KAFKA_BROKERS = "127.0.0.1:9092"                      # a port only: its ID is in depends

   [daemons.web]
   run = "exec node src/server.js --port $PORT"
   port = { expect = [3000], bump = true }
   ready_cmd = "curl -sf -m 2 http://127.0.0.1:$PORT/health"
   watch = ["src/**"]
   depends = ["acme-bus/kafka"]
   retry = 3
   ```

4. **Put the setup that a service cannot run without on the service**, by `dev.md` rule 9: a certificate, a database schema, the relay of a container service. (why: a start
   from another repo or at boot runs no `dev:setup`.)
5. **Add the machine steps to `setup` and `dev`** (slow path, see the [lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)): copy `setup`, `setup:proxy`, `setup:stamp`, `dev`
   and `dev:missing` from [`assets/names/mise.toml`](../assets/names/mise.toml), and keep the `run` of `setup:proxy` and `dev:missing` as it is. A repo that already has a setup stamp
   raises `setup_version`.
   - `mise daemons register`, at the end of `setup`'s `run`, tells the machine about this repo's services without starting them, so another repo can call them and list their IDs.
   - `setup:proxy` is in `setup`'s `depends_post` and in `setup:stamp`'s `depends`. `pitchfork proxy doctor` fails while the supervisor is stopped, so the task starts it first. A supervisor
     that already runs is left alone.
   - The supervisor loads proxy settings when it starts, so the task stops it once, also when `proxy setup` fails, with the services of every project (see Safety in `dev.md`). The next
     `mise run dev` starts it again.
   - `dev:missing` runs at the end of `setup` and first in `dev`. It prints one line for each repo that an address in `[env]` names and that the machine does not know, with the command
     to run when that repo is in the folder next to this one. It reads the namespace in front of `.localhost:8443`, so it does not see a service that has only a port.
   - A CI job that starts the stack runs `setup` first.

6. **`mise run dev`** starts this repo's services and the ones in their `depends`, in other repos too. `mise daemons urls` lists this repo's addresses.

## Rules

- **Code reads `<NAME>_URL`, never a name or a port.** `[env]` gives it to the shell, tasks, and every service. The same value works on the host and in a container.
- **No path to another repo, in any committed file.** The machine finds a service by its name, wherever its repo is cloned. A git-ignored `.env` can hold such a path, which no diff
  shows: read it in the [audit](env-and-secrets.md#audit).
- **The other repo runs once on the machine before it has a name.** Its `mise run setup` or `mise run dev` registers it. Until then `depends` on its ID fails, and its address answers "Unknown
  project".
- **`depends` by ID starts the main checkout's service and waits until it is ready.** One that fails to start stops the start of everything above it, across repos, so `depends`
  lists only what step 3 names.
- **A service with `expect` and `bump` has its port in `$PORT` only, inside the service:** mise exports no `<NAME>_PORT` for it. An app that reads its port from its own variable gets
  it in `run` (`run = 'GATEWAY_PORT="$PORT" exec node src/server.js'`), and the shell and tests use `<NAME>_URL`. Never set `url` on such a service: mise renders it from the port it
  asked for.
- **A gRPC service sets `proxy_protocol = "h2c"`.** The proxy sends HTTP/1.1 to a service unless told otherwise, and a gRPC server rejects that (the name answers 502). Such a service takes
  no WebSocket. A client calls `<service>.<namespace>.localhost:8443` with TLS and the proxy's CA; one that opens a plaintext channel needs a switch in its code, with the flag in `[env]`
  next to the address (`BILLING_TLS = "true"`).
- **A plain TCP or UDP service has a port, not a name** (a datastore, a broker, a line protocol): the proxy carries HTTP, and TLS that it passes through (`proxy_tls = "passthrough"`). A datastore
  belongs to one repo, and another repo calls the service that owns it. A broker that repos share lives in one repo too, not in pitchfork's `global` config, which no repo holds. When another repo must
  reach such a port, the caller lists the ID in `depends` and writes `127.0.0.1` and the fixed port in `[env]`, under the app's own variable (`KAFKA_BROKERS = "127.0.0.1:9092"`).
- **The repo that owns a service with no name** takes step 1 and the `mise daemons register` of step 5, and no `setup:proxy` unless one of its services has a name. That service keeps
  the port block and `proxy = false`, with the well-known port as its base (not 5000 or 7000, `dev.md` rule 2). Its README gives callers the port and the ID.
- **`dev:down` stops this repo's services only, and does not keep them down:** a request to a name or a `depends` on an ID starts a stopped service again.
  `mise x -- pitchfork disable <namespace>/<service>` keeps one down until `pitchfork enable`.
- **Services trust the proxy's CA through env.** pitchfork gives each service `PITCHFORK_CA_FILE` and `NODE_EXTRA_CA_CERTS`. Another runtime gets its own variable in `run`:
  `run = 'REQUESTS_CA_BUNDLE="$PITCHFORK_CA_FILE" exec python worker.py'`.

  | Runtime                       | Reads the CA file from                                                                                   |
  | ----------------------------- | -------------------------------------------------------------------------------------------------------- |
  | Node, Bun                     | `NODE_EXTRA_CA_CERTS`, which pitchfork sets                                                              |
  | Deno                          | `DENO_CERT`                                                                                              |
  | Python                        | `REQUESTS_CA_BUNDLE` (`requests`), `SSL_CERT_FILE` (httpx), `GRPC_DEFAULT_SSL_ROOTS_FILE_PATH` (grpcio)  |
  | Go on Linux, Rust with rustls | `SSL_CERT_FILE`, in place of the system's roots                                                          |
  | Java                          | a copy of the JDK's `cacerts` with the CA added (`keytool -importcert`), as `-Djavax.net.ssl.trustStore` |
  | PHP curl                      | `php -d curl.cainfo=<file>`                                                                              |

- **Tasks, tests and the shell are not services:** pitchfork gives them no CA variable. The CA file is
  `{{ env.PITCHFORK_STATE_DIR | default(value=xdg_state_home ~ '/pitchfork') }}/proxy/ca.pem`. curl reads the system store.
  - **`[env]` takes only a variable that adds to the trust roots:** `NODE_EXTRA_CA_CERTS` with the CA file, or `NODE_USE_SYSTEM_CA = "1"` (Node 22.23 and 24).
  - **A variable that replaces the trust roots goes in the `env` of the one task that calls a name** (`SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`, etc.), never in `[env]`. (why: `[env]`
    reaches every child of every task; `mise install` and `uv sync` then trust only the proxy's CA and fail with "UnknownIssuer".)
- **WebSocket and SSE go through the proxy.** A WebSocket address is the name with `wss://` (`wss://realtime.acme-realtime.localhost:8443/ws`).
- **A service sees `Host: localhost:<port>`.** The proxy sends the name in `X-Forwarded-Host` and `X-Forwarded-Proto`, and mise gives a service its own address as `<NAME>_URL`. An app that
  builds absolute URLs or checks its host reads those.
- **Debug the service that pitchfork runs.** The name follows it only: a copy started by hand gets no name, and a call to the name starts the service again. Put the debugger flag in `[env]` of
  `mise.local.toml` (e.g. `NODE_OPTIONS = "--inspect=127.0.0.1:9229"`) and restart the service. (why: a `[daemons.<service>]` block in `mise.local.toml` replaces the whole declaration.) When
  `run` first starts a build tool (e.g. Maven before `java`), `run` passes a variable of its own to the server only (`exec java ${API_JAVA_OPTS:-} …`).
- **A request follows the caller's addresses.** A worktree of web that calls main billing gets main billing's api, also when api has a worktree.

## Worktrees and branches

- **A worktree has its own names and data**, in any folder, and it calls the main checkout of the other repos. `mise trust && mise run dev` in it is enough.
- **A branch across repos is one line per repo it calls.** The worktree that calls puts the other worktree's folder in front of that repo's namespace, in its `mise.local.toml`, then
  `mise daemons restart <caller>`:

  ```toml
  [vars]
  api = "api-fix-login.acme-api" # https://api.api-fix-login.acme-api.localhost:8443
  ```

  `mise run dev` in the other worktree gives it that name. `mise daemons register` alone does not: the name then answers 502.

- **A service with no name has another port in a worktree.** Read it from `mise run dev:status` there, and write it in the caller's `mise.local.toml`.
- **A worktree of a service that reads a queue or a topic takes messages from the main checkout:** both read main's broker. For the time of the branch, in the main checkout:
  `mise x -- pitchfork disable <namespace>/<service>`, then `mise run dev:down`; `pitchfork enable` after.
- `mise.local.toml` goes in `.gitignore`.

## Monorepo

One `mise.toml` at the git root, as in `dev.md`. mise exports `<NAME>_URL` for each of its HTTP services, so they read each other's with no line in `[env]`. Another repo writes
`https://ledger.acme-platform.localhost:8443`, and the ID is `acme-platform/ledger`.

## Browser apps

- **The browser treats each repo as its own site.** A call from a page of one repo to a service of another needs CORS headers from that service, and a `SameSite` cookie does not go with it; inside one
  repo both work. A frontend sends such calls through its own dev server, which passes them on to `API_URL` (Vite `server.proxy`, Next.js `rewrites`).
- **Linux Chrome reads its own CA database, not the system store:** add the CA with `certutil -d sql:$HOME/.pki/nssdb -A -t C,, -n pitchfork -i <CA file>`.
- **A dev server that checks the host of a request refuses the proxy's names** until its allow-list holds them, the worktree names too (Next.js:
  `allowedDevOrigins: ["*.<namespace>.localhost", "*.*.<namespace>.localhost"]`).
- **A list of allowed origins in another repo** (CORS origins, redirect URIs) holds the frontend's main origin, with `:8443`: `https://web.acme-web.localhost:8443`. For a worktree
  of the frontend, `[env]` in the `mise.local.toml` of the service that owns the list holds the whole list plus the new origin.

## Docs in the repo

The repo must run without this skill. Add to `AGENTS.md` (and the same in the README's "Run it locally"), adapted to the repo:

```markdown
## Local services across repos

- `mise run dev` starts this repo's services, and the services of other repos that they cannot start without. A request to the name of any other service starts it.
  `mise daemons urls` prints this repo's addresses: `https://<service>.[<worktree>.]<namespace>.localhost:8443`, with the `namespace` of `mise.toml`. `mise x -- pitchfork list` shows the
  services of every repo on this machine.
- A service in another repo is reached by name. `[env]` in `mise.toml` holds its address as `<NAME>_URL`, made from that repo's namespace in `[vars]`. `depends` lists its ID,
  `<namespace>/<service>`, only when the service that calls it cannot start without it (a broker, a datastore, a call at start). Code reads the variable, never a name, a port, or a path
  to the other repo.
- A new HTTP service is a `[daemons.<service>]` block with `port = { expect = [<n>], bump = true }` that listens on `$PORT`. Every service may ask for the same port.
- A worktree calls the main checkout of other repos. To call another repo's worktree, set that repo's namespace in `[vars]` of this worktree's `mise.local.toml` to
  `<its worktree folder>.<namespace>`, then `mise daemons restart <service>`.
- The names need pitchfork's proxy on this machine, and each repo set up once, the repos this one calls too. `mise run setup` does both for this repo, and names each repo it calls that
  is not set up. `mise x -- pitchfork proxy doctor` checks the proxy.
```

A README that has a "debug in the foreground" section says to debug the running service instead.

## A machine with no root

With no terminal and a `sudo` that asks for a password, `setup:proxy` turns the proxy on, skips the password step and exits 0; a second run changes
nothing. The names then work on `:8443` for services and containers, and `pitchfork proxy doctor` stays red on the certificate. Nothing there reads the CA from the system store:
curl gets `--cacert <CA file>`, and a task or a test its CA variable (see Rules). A person with a terminal and no `sudo` rights runs `mise run setup </dev/null`.

## Upstream changes to watch

Read the release notes of a newer mise or pitchfork for these. Test one before this page takes it.

- **HTTP and HTTPS on one proxy** (pitchfork). `proxy.https` picks one of the two for the machine, and the HTTPS port answers a plain request with a redirect. With
  both, services call `http://` names and need no CA variable, and the browser keeps HTTPS.
- **`proxy = "@"`** ([pitchfork#1222](https://github.com/jdx/pitchfork/pull/1222), merged after 2.38.0): a service answers at `<namespace>.localhost`, so a repo with one service gets
  `https://acme-web.localhost:8443`, with no part that repeats the repo. mise must pass the key and export its `<NAME>_URL`.
- **One namespace for more than one repo:** names like `web.acme.localhost`. Today the second repo fails to register, see [Limits](#limits).
- **`:8443` addresses on macOS after a request with no port** ([pitchfork#1215](https://github.com/jdx/pitchfork/issues/1215), fixed after 2.38.0): on 2.38 the report says they stall. Use
  the address with `:8443` only.

## Limits

- **One namespace per repo.** The second repo that registers one fails ("external configuration conflicts with namespace").
- **The address holds `:8443`, and the port is part of the origin.** The address without the port is another origin.
- **A first request to a stopped service waits 30 s for its start** (`proxy.auto_start_timeout`), then answers 502 while the start goes on; a request after the start answers. For a
  slower service (a first build, an image pull), `mise run dev` in its repo starts it and waits.
- **Python 3.13 and later reject the proxy's certificates** ("Missing Authority Key Identifier", pitchfork 2.38). Such a client turns the strict flag off for local runs
  (`ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT`). Python 3.12 and Node accept them.
- **One clone of a repo per machine.** A second clone cannot register the same namespace: before its first `mise run setup`, its `mise.local.toml` gives it its own `namespace`,
  and gives each port-block service a copy of its whole block with another base. Worktrees need neither. The clone of the fresh-clone smoke test is a second clone
  ([`mise-fy.md`](mise-fy.md#4-verify)).
- **A worktree folder named like a service takes that service's name from the main checkout**, for every caller on the machine, and pitchfork shows no conflict. Name a worktree folder after
  its branch.
- **Worktrees whose folders share a name get no name** (e.g. an `<id>/<repo>` layout), and their address answers from main. Commit a `pitchfork.toml` with
  `worktree_label = "{{ worktree.parent }}"`. mise 2026.12.6 does not render that rule in the `<NAME>_URL` it exports for such a worktree's own services: write those in the worktree's
  `mise.local.toml`.

## On failure

- **`missing_dependency`** from `mise run dev`, or **"Unknown project"** from a name -> that repo never ran on this machine: `mise run setup` (or `mise run dev`) in it. A
  name that was called before that setup keeps the answer for about 3 s. To start without that repo, `mise.local.toml` holds a copy of the service's whole block without the ID.
- **A name does not answer** -> `mise x -- pitchfork proxy doctor` names the failed part, and `mise run setup:proxy` repairs it. After a reboot, `mise run dev` in any repo starts the supervisor.
- **TLS errors from a service** -> its runtime does not read `NODE_EXTRA_CA_CERTS`; pass `PITCHFORK_CA_FILE` in its own variable (see Rules).
- **TLS errors from a test, a task or the shell** -> it is not a service: set its CA variable (see Rules).
- **A name answers 404** -> the service is not registered yet: `mise run dev` in its repo (or `mise daemons register`). The name of a new worktree can take a second or two after its first start.
- **A name answers 502** -> its service does not start: `mise run dev` in that checkout, then `mise daemons logs <service>`.
