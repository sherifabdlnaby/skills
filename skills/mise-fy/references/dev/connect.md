# Services that call each other

Covers: when, the address of a service, rules, certificates, other protocols, a branch across repos, monorepos, browser apps, the docs a repo needs, limits, on failure, checklist.

A service calls another service by its address, `https://<service>.<namespace>.localhost:8443`, which it reads from `<NAME>_URL`. That holds in one repo and across repos, and no config holds
another repo's path or port. It builds on [`dev.md`](../dev.md), which gives each HTTP service its name: this page adds lines to that setup and changes none. One file holds what a caller adds:
[`assets/connect/mise.toml`](../../assets/connect/mise.toml). Verified on mise 2026.12.6 and pitchfork 2.38.0, on macOS and Linux.

## When

- **Use it** when a service calls another service: one of the same repo, or one of another repo.
- **A repo that calls no other repo yet** takes steps 1 and 3 only. Tell the user that step 2 is all it needs to join another repo.
- **Containers** that call these services: [`connect-containers.md`](connect-containers.md), on top of this page.

## The address of a service

1. **In the same repo, read the `<NAME>_URL` that mise exports.** mise exports one for each HTTP service of the repo, so its services read each other's with no line in `[env]`.
2. **In another repo, write the address in `[env]`, with that repo's namespace in `[vars]`.** The variable is `<SERVICE>_URL`, with the owner in front (`ACME_API_URL`) when this repo has a
   service of that name. (why: mise exports `<NAME>_URL` for the repo's own services, and an `[env]` line of that name replaces it with no warning.) `[vars]` holds the namespace once for every
   address of that repo, so a worktree changes one line. (why: a variable in `[env]` cannot do that: a new value in `mise.local.toml` does not change an address that `mise.toml` made from it.)

   ```toml
   [vars]
   api = "acme-api" # the namespace of repo acme/api

   [env]
   API_URL = "https://api.{{ vars.api }}.localhost:8443"
   ```

3. **List in `depends` only what a service cannot start without.** Inside the repo, `depends` names the datastores and the services that this one needs to start. Across repos it holds the ID,
   `<namespace>/<service>`, of a service that has only a port (the broker or datastore of another repo), or that this one calls while it starts. It does not list a service that this one calls only
   when a request comes in: the first request to its name starts that service, with its own `depends`.

   ```toml
   [env]
   KAFKA_BROKERS = "127.0.0.1:9092" # a port only: its ID is in depends

   [daemons.web]
   depends = ["acme-bus/kafka"]
   ```

## Rules

- **Code reads `<NAME>_URL`, never a name or a port.** `[env]` gives it to the shell, tasks, and every service. The same value works on the host and in a container. An app key with another
  name refers to it in the app's own `.env.<mode>` file ([`env-and-secrets.md`](../env-and-secrets.md#where-a-key-goes)).
- **No path to another repo, in any committed file.** The machine finds a service by its name, wherever its repo is cloned. A git-ignored `.env` can hold such a path, which no diff
  shows: read it in the [audit](../env-and-secrets.md#audit).
- **The other repo runs once on the machine before it has a name.** Its `mise run setup` or `mise run dev` registers it. Until then `depends` on its ID fails, its address answers "Unknown
  project", and `dev:missing` names it in `mise run setup` and `mise run dev`, with the command to run when that repo is in the folder next to this one. `dev:missing` reads the namespace in
  front of `.localhost:8443`, so it does not see a service that has only a port.
- **`depends` by ID starts the main checkout's service and waits until it is ready.** One that fails to start stops the start of everything above it, across repos, so `depends`
  lists only what step 3 names.
- **A plain TCP or UDP service has a port, not a name** (a datastore, a broker, a line protocol): the proxy carries HTTP, and TLS that it passes through (`proxy_tls = "passthrough"`). A datastore
  belongs to one repo, and another repo calls the service that owns it. A broker that repos share lives in one repo too, not in pitchfork's `global` config, which no repo holds. When another repo
  must reach such a port, the caller lists the ID in `depends` and writes `127.0.0.1` and the fixed port in `[env]`, under the app's own variable (`KAFKA_BROKERS = "127.0.0.1:9092"`).
- **The repo that owns a service with no name** keeps the port block on it, with the well-known port as its base (not 5000 or 7000, `dev.md` rule 4). Its README gives callers the port and the
  ID.
- **A request follows the caller's addresses.** A worktree of web that calls main billing gets main billing's api, also when api has a worktree.

## Certificates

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
- **Python 3.13 and later reject the proxy's certificates** ("Missing Authority Key Identifier", pitchfork 2.38), with any CA variable. Such a client turns the strict flag off for `*.localhost` hosts
  (`ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT`; `requests` takes the context from an `HTTPAdapter` that passes it as `ssl_context` in `init_poolmanager`), and keeps the certificate check on.
  Python 3.12 and Node accept them. Tell the user: this is a change to app code.
- **Linux Chrome reads its own CA database, not the system store:** add the CA with `certutil -d sql:$HOME/.pki/nssdb -A -t C,, -n pitchfork -i <CA file>`.

## Other protocols

- **A gRPC service sets `proxy_protocol = "h2c"`.** The proxy sends HTTP/1.1 to a service unless told otherwise, and a gRPC server rejects that (the name answers 502). Such a service takes
  no WebSocket. A client calls `<service>.<namespace>.localhost:8443` with TLS and the proxy's CA; one that opens a plaintext channel needs a switch in its code, with the flag in `[env]`
  next to the address (`BILLING_TLS = "true"`).
- **WebSocket and SSE go through the proxy.** A WebSocket address is the name with `wss://` (`wss://realtime.acme-realtime.localhost:8443/ws`).

## A branch across repos

- **A worktree calls the main checkout of the other repos.**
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

## Monorepo

One `mise.toml` at the git root, as in `dev.md`, and step 1 for the calls between its services. Another repo writes `https://ledger.acme-platform.localhost:8443`, and the ID is
`acme-platform/ledger`.

## Browser apps

- **The browser treats each repo as its own site.** A call from a page of one repo to a service of another needs CORS headers from that service, and a `SameSite` cookie does not go with it; inside one
  repo both work. A frontend sends such calls through its own dev server, which passes them on to `API_URL` (Vite `server.proxy`, Next.js `rewrites`).
- **A list of allowed origins in another repo** (CORS origins, redirect URIs) holds the frontend's main origin, with `:8443`: `https://web.acme-web.localhost:8443`. For a worktree
  of the frontend, `[env]` in the `mise.local.toml` of the service that owns the list holds the whole list plus the new origin.

## Docs in the repo

The repo must run without this skill. Add to the "Local services" part of `AGENTS.md` (and the same in the README's "Run it locally"), adapted to the repo:

```markdown
- A service in another repo is reached by name. `[env]` in `mise.toml` holds its address as `<NAME>_URL`, made from that repo's namespace in `[vars]`. `depends` lists its ID,
  `<namespace>/<service>`, only when the service that calls it cannot start without it (a broker, a datastore, a call at start). Code reads the variable, never a name, a port, or a path
  to the other repo.
- Each repo this one calls is set up once on this machine. `mise run setup` and `mise run dev` name one that is not.
- A worktree calls the main checkout of other repos. To call another repo's worktree, set that repo's namespace in `[vars]` of this worktree's `mise.local.toml` to
  `<its worktree folder>.<namespace>`, then `mise daemons restart <service>`.
```

## Limits

- **Each repo runs `mise run setup` once per machine**, the repos it calls too.
- **Python 3.13 and later need a change in app code** to call a name (see [Certificates](#certificates)).
- **The limits of names** (one namespace per repo, one clone per machine, the 30 s wait of a first request) are in [`trouble.md`](trouble.md#limits).

## On failure

- **`missing_dependency`** from `mise run dev`, or **"Unknown project"** from a name -> that repo never ran on this machine: `mise run setup` (or `mise run dev`) in it. A name that was called
  before that setup keeps the answer for about 3 s. To start without that repo, `mise.local.toml` holds a copy of the service's whole block without the ID.
- **TLS errors from a service** -> its runtime does not read `NODE_EXTRA_CA_CERTS`; pass `PITCHFORK_CA_FILE` in its own variable (see [Certificates](#certificates)).
- **TLS errors from a test, a task or the shell** -> it is not a service: set its CA variable (see [Certificates](#certificates)).
- **A name does not answer, or answers 404 or 502** -> [`dev.md`](../dev.md#on-failure).

## Checklist

The last three boxes are runs.

- [ ] A call inside the repo reads the `<NAME>_URL` that mise exports
- [ ] A call to another repo: that repo's namespace in `[vars]`, its address in `[env]`, and no port or path of that repo in any committed file
- [ ] `depends` across repos lists only what a service cannot start without
- [ ] Each caller has the CA variable of its runtime; a test or a task has it in its own `env`, not in `[env]`
- [ ] A gRPC service sets `proxy_protocol = "h2c"`, and its clients use TLS
- [ ] A frontend sends calls to another repo through its own dev server
- [ ] `AGENTS.md` and the README hold the lines of [Docs in the repo](#docs-in-the-repo)
- [ ] **Run:** with a called repo not set up, `mise run dev` names it; after its setup the call answers
- [ ] **Run:** one `[vars]` line in a worktree's `mise.local.toml` moves every address of that repo
- [ ] **Run:** a search of the committed files finds no `localhost:<port>` and no path of another repo
