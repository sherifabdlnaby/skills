# Services that call each other

A service calls another by its address, `https://<service>.<label>.localhost:8443`, read from `<NAME>_URL`: in one repo and across repos, with no path or port of another repo in any config. It
adds lines to the setup of [`dev.md`](../dev.md) and changes none. What a caller adds is in [`assets/connect/mise.toml`](../../assets/connect/mise.toml). Containers that call these services:
[`connect-containers.md`](connect-containers.md), on top, only when the user asks for it. A repo that calls no other repo yet takes steps 1 and 3: tell the user that step 2 is all it needs to join
another repo.

## The address of a service

1. **In the same repo, read the `<NAME>_URL` that mise exports**, with no line in `[env]`.
2. **In another repo: the service and its label in `[vars]`, its address in `[env]`** as the service's own `<NAME>_URL`. The repo that has the service is not named. (why `[vars]`: a worktree then
   changes one line; a new `[env]` value in `mise.local.toml` does not change an address that `mise.toml` made from it.)

   ```toml
   [vars]
   billing_api = "billing-api.acme" # <service>.<label>

   [env]
   BILLING_API_URL = "https://{{ vars.billing_api }}.localhost:8443"
   ```

3. **`depends` lists only what a service cannot start without.** Across repos it holds the ID, `<namespace>/<service>`, of a service that has only a port (another repo's broker or datastore), or
   that this one calls while it starts. Not a service called only when a request comes in: the first request to its name starts it. (why: a `depends` that fails to start stops everything above it.)

   ```toml
   [env]
   KAFKA_BROKERS = "127.0.0.1:9092" # a port only: its ID is in depends

   [daemons.web]
   depends = ["acme-bus/kafka"]
   ```

## Rules

- **Code reads `<NAME>_URL`, never a name or a port.** The same value works on the host and in a container. An app key with another name refers to it
  ([where a key goes](../env-and-secrets.md#where-a-key-goes)).
- **No path to another repo in any committed file.** A git-ignored `.env` can hold one: read it in the [audit](../env-and-secrets.md#audit).
- **The other repo runs once on the machine before it has a name** (`mise run setup` or `mise run dev` in it). Until then `depends` on its ID fails, its address answers "Unknown project", and
  `doctor:repos` names it, at each `mise run dev`: copy [`connect.toml`](../../assets/connect/.config/mise/tasks/connect.toml) as it is
  ([shared task files](../reference-setup-and-patterns.md#shared-task-files)). It compares the addresses in the env with the ones the proxy serves, so it does not see a service that has only a port.
- **A plain TCP or UDP service has a port, not a name** (a datastore, a broker). It belongs to one repo, which gives it the well-known port as its base, not a port of its block
  ([`dev.md`](../dev.md#rules) rule 4), and whose README gives callers the port and the ID. A caller lists the ID in `depends` and writes `127.0.0.1` and the port in `[env]` under the app's own
  variable.
- **A request follows the caller's addresses:** a worktree of web that calls main billing gets main billing's api, also when api has a worktree.

## Certificates

- **Services trust the proxy's CA through env.** pitchfork gives each service `PITCHFORK_CA_FILE` and `NODE_EXTRA_CA_CERTS`. Another runtime gets its own variable in `run`
  (`run = 'REQUESTS_CA_BUNDLE="$PITCHFORK_CA_FILE" exec python worker.py'`):

  | Runtime                       | Reads the CA file from                                                                                   |
  | ----------------------------- | -------------------------------------------------------------------------------------------------------- |
  | Node, Bun                     | `NODE_EXTRA_CA_CERTS`, which pitchfork sets                                                              |
  | Deno                          | `DENO_CERT`                                                                                              |
  | Python                        | `REQUESTS_CA_BUNDLE` (`requests`), `SSL_CERT_FILE` (httpx), `GRPC_DEFAULT_SSL_ROOTS_FILE_PATH` (grpcio)  |
  | Go on Linux, Rust with rustls | `SSL_CERT_FILE`, in place of the system's roots                                                          |
  | Java                          | a copy of the JDK's `cacerts` with the CA added (`keytool -importcert`), as `-Djavax.net.ssl.trustStore` |
  | PHP curl                      | `php -d curl.cainfo=<file>`                                                                              |

  A variable that replaces the trust roots (`REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE`) leaves only the proxy's CA: a service that also calls public HTTPS hosts points it at a file that holds the
  system bundle and the CA (`cat` both into a git-ignored file in a setup step).

- **Tasks, tests and the shell get no CA variable.** The file is `{{ env.PITCHFORK_STATE_DIR | default(value=xdg_state_home ~ '/pitchfork') }}/proxy/ca.pem`. curl reads the system store, which holds
  the CA only on macOS: on Linux it takes `--cacert <file>`. `[env]` takes only a variable that adds to the trust roots (`NODE_EXTRA_CA_CERTS`, or `NODE_USE_SYSTEM_CA = "1"` on Node 22.23 and 24). One
  that replaces them (`SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`) goes in the `env` of the one task that calls a name. (why: in `[env]`, `mise install` and `uv sync` then trust only the proxy's CA and fail
  with "UnknownIssuer".)
- **Python 3.13+ rejects the proxy's certificates** ("Missing Authority Key Identifier", pitchfork 2.38), with any CA variable. The client turns the strict flag off for `*.localhost` hosts and
  keeps the certificate check on (`ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT`; `requests` takes the context from an `HTTPAdapter` that passes it as `ssl_context` in `init_poolmanager`). This is
  a change to app code: tell the user.
- **Linux Chrome reads its own CA database.** A person who wants the lock there runs, by hand: `certutil -d sql:$HOME/.pki/nssdb -A -t C,, -n pitchfork -i <CA file>`.

## Other protocols

- **A gRPC service sets `proxy_protocol = "h2c"`** (else the name answers 502), and then takes no WebSocket. A client calls `<service>.<label>.localhost:8443` with TLS and the proxy's CA; one
  that opens a plaintext channel needs a switch in its code, with the flag in `[env]` next to the address.
- **WebSocket and SSE pass the proxy:** `wss://<service>.<label>.localhost:8443/ws`.

## A branch across repos

A worktree calls the main checkout of the other repos. To call another repo's worktree, the caller's `mise.local.toml` puts that worktree's folder in front of the label, then
`mise run dev:down <caller>` and `mise run dev <caller>`:

```toml
[vars]
billing_api = "billing-api.fix-login.acme" # https://billing-api.fix-login.acme.localhost:8443
```

- **`mise run dev` in the other worktree gives it that name;** `mise daemons register` alone does not (502).
- **A service with no name has another port in a worktree:** read it from `mise run dev:status` there, and write it in the caller's `mise.local.toml`.
- **A worktree of a queue or topic reader takes messages from the main checkout** (both read main's broker). For the branch, in the main checkout:
  `mise x -- pitchfork disable <namespace>/<service>`, then `mise run dev:down`; `pitchfork enable` after.

## Browser apps

- **The browser treats one label as one site, and each service as its own origin:** a call from a page to another service needs CORS there. It carries its `SameSite`
  cookies only with `credentials: "include"` in the call, and `Access-Control-Allow-Credentials: true` with the exact origin (not `*`) in the answer. With no CORS on that service, the frontend
  sends such calls through its own dev server, which passes them on to `BILLING_API_URL` (Vite `server.proxy`, Next.js `rewrites`).
- **A list of allowed origins in another repo** holds the frontend's main origin with `:8443`. For a worktree of the frontend, the `mise.local.toml` of the service that owns the list holds the
  whole list plus the new origin.

## Docs in the repo

The repo must run without this skill. Add to the "Local services" part of `AGENTS.md` (and to the README's "Run it locally"), adapted:

```markdown
- A service in another repo is reached by name. `[env]` in `mise.toml` holds its address as `<NAME>_URL`, made from `<service>.<label>` in `[vars]`. `depends` lists its ID,
  `<namespace>/<service>`, only when the service that calls it cannot start without it. Code reads the variable, never a name, a port, or a path to the other repo.
- Each repo this one calls is set up once on this machine. `mise run setup` and `mise run dev` name one that is not.
- A worktree calls the main checkout of other repos. To call another repo's worktree, set that service in `[vars]` of this worktree's `mise.local.toml` to
  `<service>.<its worktree folder>.<label>`, then `mise run dev:down <service>` and `mise run dev <service>`.
```

## On failure

- **`missing_dependency`** from `mise run dev`, or **"Unknown project"** from a name -> that repo never ran on this machine: `mise run setup` in it. To start without it, `mise.local.toml` holds a
  copy of the service's whole block without the ID.
- **A TLS error** -> the caller lacks its runtime's CA variable ([Certificates](#certificates)); a test, a task and the shell are not services.
- **A name does not answer, or answers 404 or 502** -> [`dev.md`](../dev.md#on-failure). Limits of names -> [`trouble.md`](trouble.md#limits).

## Checklist

- [ ] A call inside the repo reads the `<NAME>_URL` that mise exports
- [ ] A call to another repo: `<service>.<label>` in `[vars]`, its address in `[env]`, no name, port or path of that repo in any committed file
- [ ] `depends` across repos lists only what a service cannot start without
- [ ] Each caller has its runtime's CA variable; a test or a task in its own `env`, not in `[env]`
- [ ] A gRPC service sets `proxy_protocol = "h2c"`; a frontend's call to another service has CORS there, or goes through its own dev server
- [ ] `AGENTS.md` and the README hold the lines of [Docs in the repo](#docs-in-the-repo)
- [ ] **Run:** with a called repo not set up, `mise run dev` names it; after its setup the call answers
- [ ] **Run:** one `[vars]` line in a worktree's `mise.local.toml` moves every address of that repo
- [ ] **Run:** a search of the committed files finds no `localhost:<port>` and no path of another repo
