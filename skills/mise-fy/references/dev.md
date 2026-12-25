# Dev stack (local services)

A project's services (database, cache, its own servers and workers) run as mise `[daemons]`: one command starts a checkout's stack, each HTTP service has an HTTPS name, and many checkouts run side
by side. `[daemons]` is experimental (`experimental = true`) and newer than your training: read the linked docs before using a key or flag this page doesn't show. mise runs them under
[pitchfork](https://pitchfork.jdx.dev), whose proxy gives the names. Pin `pitchfork` (and `jq`, for the tasks) in `[tools]` as [the asset](../assets/mise.toml) does: otherwise mise takes any
pitchfork 2.25.0+ on `PATH`, which may lack keys used here.

**Levels.** This page is the first level: one repo. A next level adds lines and changes none. Take one only when the repo needs it, and tell the user that the next one exists.

- **A container image or a compose file as a service** -> [`dev/compose.md`](dev/compose.md)
- **A service that calls another service**, in this repo or in another one -> [`dev/connect.md`](dev/connect.md)
- **A container that calls services on the host** -> [`dev/connect-containers.md`](dev/connect-containers.md), on top of both, and only when the user asks for it

**Setting up a repo's services? First, open a to-do list** with your harness's to-do or task tool; with none, write the checklist in the chat. One item per box of the checklist of each level you take.
Close an item only with its proof: a command and its result, a file you read, or why it does not apply. An item you did not do stays open, and the final report names it.

## Safety

- **One pitchfork supervisor serves every project of the user.** Restarting it (`pitchfork supervisor stop`, `start --force`, a proxy setting) stops everyone's daemons. Use `mise daemons …` or the
  `dev:*` tasks, which act on one project.
- **Data lives in mise's state dir** (`data_dir` in `mise daemons ls --json`), not the checkout; deleting it is `dev:reset`'s job.
- **Daemons outlive the shell and the checkout.** `mise run dev:down` before removing a worktree (a compose daemon: also `mise x -- docker compose down --volumes`). `mise daemons prune` cleans up
  checkouts already gone, for every project: read `--dry-run` first (with no terminal it needs `mise daemons prune --yes`).

## Cheat sheet

[Keys](https://mise.jdx.dev/daemons.html), [presets](https://mise.jdx.dev/daemons/presets.html), [ports and worktrees](https://mise.jdx.dev/daemons/worktrees.html),
[pitchfork options](https://pitchfork.jdx.dev/reference/configuration.html) (unknown keys pass through to pitchfork):

```toml
[daemons_settings]
namespace = "acme-app"             # the repo in a service's ID: <org>-<repo>
label = "acme"                     # the end of every address: the org or the project, the same in each of its repos (2026.12.17+, pitchfork 2.41.0+)

[daemons]
redis = "8"                        # shorthand: the preset of that name, at a version

[daemons.db]                       # one kind per entry:
preset = "postgres"                #   a preset (version, options.*, data_dir, tool)
version = "18"
# run = "exec <cmd>"               #   a custom daemon
# task = "dev:core"                #   a mise task, with args
# image = "nginx:1.28-alpine"      #   a container (dev/compose.md)
# main_checkout = true             # share the main checkout's daemon across linked worktrees (2026.12.8+)
port = { auto = true, base = 14101, stride = 10 }  # no HTTP: the port block; "auto" alone works only on a preset
# port = { expect = [3000], bump = true }           # HTTP: 3000 or the next free port, in $PORT, behind a name
# ports.admin = { auto = true, base = 14102, stride = 10 }  # <NAME>_ADMIN_PORT (custom: 2026.11.6+)
proxy = false                      # no name: a service with no HTTP
init = "<setup>"                   # before every start and restart
oneshot = true                     # runs to completion on every start; dependents wait
env = { KEY = "value" }            # this process only
depends = ["other"]                # started first, waited for until ready
watch = ["src/**"]                 # restart on change
ready_cmd = "<probe>"              # or ready_port/_http/_output/_delay
health_cmd = "<probe>"             # or health_http/_port; failures kill it
retry = 3
```

```sh
mise daemons start [NAME… | --group G | --all] [--force]  # with depends; waits until ready
mise daemons stop [NAME… | --group G | --all]             # data kept
mise daemons restart [NAME…]                              # restarts their depends too
mise daemons ls [--json] | status [NAME…] | urls [--json] # nothing starts
mise daemons logs [NAME…] [--tail] [-n N] [--since 5min] [--grep TEXT]
mise daemons register | prune [--dry-run] | tui
mise x -- pitchfork list                                  # every repo's services on the machine
```

- **Exported** to the shell, tasks, `mise x` and every daemon, per worktree: `<NAME>_URL` for each HTTP service, `<NAME>_PORT` for a service with a port block, and a preset's connection vars
  (`DATABASE_URL`, `PG*`, `REDIS_URL`). Inside a daemon pitchfork sets `PORT`/`PORT0` to its own port.
- **Templates:** `run` renders mise's (`{{ env.X }}`, `{{ vars.X }}`). Fields pitchfork renders (a daemon's `env`, `ready_http`, `ready_cmd`, `health_cmd`) know `{{ port }}` and `{{ url }}` (the
  daemon's own) and `{{ daemons.<name>.port }}` for a daemon in its `depends`, not `{{ env.X }}`, `{{ vars.X }}` or its own name. The probes run through `mise x`, so `$VAR` works there.

## Rules

1. **Simplest kind first.** An existing compose file stays, as one compose project: one compose daemon, or one per service that needs a name
   ([`dev/compose.md`](dev/compose.md#a-compose-stack)). Else a preset (mise installs it, keeps data, exports
   connection env), else a custom daemon on a mise tool, else a container daemon ([`dev/compose.md`](dev/compose.md#a-container-image)), else a compose daemon.
2. **Names.** An address holds the service and its org or project, and never the repo, so a service can move to another repo and keep its address. Only a
   caller that lists its ID in `depends` changes.
   - **The label is the org or the project:** the org for a company's repos (`acme`), else the project's own name (`shop`), never a personal account's. It is the same line in each repo of that org or
     project. The namespace is `<org>-<repo>`: it keeps a service's ID, `<namespace>/<service>`, unique on the machine.
   - **An HTTP service's name is unique under its label.** Under an org: `<system>-<component>` (`billing-api`, `billing-web`), or the system alone when it has one service (`search`). Under a project:
     the component (`api`, `web`), since the label names the system. Two repos with one name under one label: neither answers, and `mise x -- pitchfork proxy status` lists it under Conflicts.
   - **A datastore or broker takes its kind** (`postgres`, `kafka`): it has no address.
3. **An HTTP service of the project: `port = { expect = [<n>], bump = true }`.** It listens on `$PORT` (a flag in `run`, or the app's own variable: `run = 'HTTP_PORT="$PORT" exec node
   src/server.js'`), and its probes read `$PORT`. The proxy serves it at `https://<service>.<label>.localhost:8443`, exported as `<NAME>_URL`; no `<NAME>_PORT` exists for it. Never set `url` on
   it, and never `PORT` in `[env]` (it overrides every daemon's own).
   - **A service with a second port takes the port block on both** (`port` and `ports.<name>`, rule 4), with no `proxy = false`: mise refuses `expect`/`bump` next to `ports.<name>`. `port` gets
     the name, and the probes read `$<NAME>_PORT`.
4. **A service with no HTTP: one port block per project.** `port = { auto = true, base = <B+k>, stride = 10 }`, `k` 0–9, `B` a free multiple of 100 in 10000–27000, named in a comment, and
   `proxy = false` on a custom one. A worktree adds 10 × its slot (1–511). Repeat `stride = 10` on each: the default stride 1 collides across worktrees, and preset default ports clash between
   projects. A project may keep well-known ports as bases (`5432`, `6379`), each with its own last digit; never 5000 or 7000 (macOS AirPlay). A worker that listens on nothing takes no port.
   - **A service that another repo calls keeps its well-known port as the base** (`base = 6379`, with `stride = 10`), not a port of the block. (why: a caller writes that port in its `[env]`, and
     can do so before it sees this repo: [`dev/connect.md`](dev/connect.md#rules).)
5. **Apps read connection settings from env**, never a port or an address in code, also not as a fallback (it hides a missing variable and reaches another checkout's service). No `.env` file
   sets a key that mise exports ([where a key goes](env-and-secrets.md#where-a-key-goes)).
   - **Mise-fy-ing removes a fallback for another service's address** (`REDIS_URL ?? "redis://localhost:6379"`) in the same change, also with nobody to ask, and the summary names each variable
     that a start outside mise (a deployment, a start by hand) now has to set.
   - **The port that the app listens on (`PORT ?? 3000`) loses its fallback only when the repo shows every start of the app** (its start commands, Dockerfile, compose file, deploy manifests),
     and the same change sets the variable in each start that lacks it. Else the fallback stays, and the summary names it as the owner's decision. (why: a deployment that the repo does not
     show may rely on it, and under mise the daemon always gets `$PORT`.)
6. **Run the plain server process** with `exec`, and list in `watch` its sources, the env files the app loads, and the lockfile; not a dev server with its own watcher (`node --watch`, nodemon).
   The app must not exit 0 on SIGTERM: pitchfork never retries a clean exit, so the daemon stays down as `stopped`.
   - **A browser dev server with hot reload (Vite, Next.js) is the server:** `exec vite --host 127.0.0.1 --port $PORT --strictPort` (Vite binds `localhost`, which can be `::1` only), with `watch` on
     the manifest and lockfile only. Hot reload passes the proxy. A dev server that checks the request's host allows the names, worktrees too (Next.js
     `allowedDevOrigins: ["*.<label>.localhost", "*.*.<label>.localhost"]`).
   - **A compiled service builds, then `exec`s the binary** (`run = "go build -o api . && exec ./api"`), with `ready_cmd = { run = "<probe>", timeout = "2m" }` for the first build.
7. **Ready, health and a bounded retry on every custom daemon:** `ready_cmd` and `health_cmd` with a timeout in the probe (`curl -sf -m 2 http://127.0.0.1:$PORT/health`), and `retry = 3`, on presets
   too. A worker with no port takes `ready_output` and no health check; a compose daemon takes no health check.
8. **Never `retry = true`:** a daemon that fails before ready is retried forever, `mise run dev` spins, and Ctrl+C leaves the supervisor retrying until `mise daemons stop`.
9. **Tasks do the work; daemons run processes.** Migrations, queue declares and seeds are tasks that one `dev:setup` lists; `dev` runs `dev:setup`, then `mise daemons start`. A bare
   `mise daemons start app-api` skips the setup.
   - **Each step skips work already done:** by itself, or behind a `skip_if` probe (a seed: a count query that finds its rows). Cache on `sources` only when the result lives in the checkout (a
     database lives in a data dir that `dev:reset` empties).
   - **Setup that a daemon cannot run without is also on the daemon**, since more than `dev` starts it (a request to its name, a `depends` in another repo, a start at boot). A oneshot daemon runs
     the task (`task = "db:migrate"`, `oneshot = true`, `depends = ["postgres"]`; a task with a `daemons` key works here), and each daemon that needs it lists it in `depends`.
   - **`init = "{{ mise_bin }} run <task>"`** only for a task with no `daemons` key (with one, a start under `mise run dev` hangs until the ready timeout). Always `{{ mise_bin }}`, never a bare
     `mise`, in `init` and `run`: the supervisor's `PATH` may lack it (exit 127).
10. **Start infra from a task, app daemons through `dev`.** A task starts what needs nothing from `deps` (preset, compose, image) with `daemons = [...]` (`db:migrate` with
    `daemons = ["postgres"]`), not a `db:up` task that polls. App daemons are ordered by daemon `depends`, and a task reaches them with `depends = ["dev"]`: `daemons = [...]` starts before the task's
    own `depends`, so in a fresh worktree an app daemon would start before `deps`.
11. **Groups only for optional services.** Without `[daemon_groups]`, `dev` starts everything; declare `default = [...]` only for a service not needed daily.

## The machine step

Names need pitchfork's proxy on the machine and each repo registered once. Both are steps of `setup` (slow path). No step needs root, and none asks for a password. Copy the `setup` list of
[the asset](../assets/mise.toml) and the [shared tasks](reference-setup-and-patterns.md#shared-task-files) of a repo with services. A repo that already has a setup stamp raises `setup_version`.

- **`mise daemons register`** tells the machine about the repo's services without starting them; a request to the name of a stopped service then starts it.
- **`setup:proxy`** turns the proxy on, on port 8443, once per machine. The supervisor loads proxy settings at start, so the task restarts it once, which stops every project's services
  ([Safety](#safety)); it says so, and the next `mise run dev` starts them again. Where the proxy is on at that port, it only starts a supervisor that does not run (after a reboot). Then it waits
  until the proxy answers, up to a minute: on macOS the first start holds until the person answers the trust dialog (checked on macOS with pitchfork 2.38.0). It is ahead of `mise daemons register` in
  the list, so the first supervisor of a machine starts with the proxy on.
- **Trust is pitchfork's own step, not the repo's.** On macOS it adds its CA to the login keychain when it starts, behind one system dialog: the browser then shows the lock, and curl works.
  On Linux that needs root, so nothing is trusted: services, tests and tasks get the CA file through env ([`dev/connect.md`](dev/connect.md#certificates)), curl takes `--cacert`, and a
  browser warns once. Never add a trust step or `sudo` to setup.
- **A CI job that starts the stack runs `setup` first.** A repo with no HTTP service takes `mise daemons register` and no `setup:proxy`.

## The `doctor` checks

`dev` stops before anything starts when the checkout is not ready, with the command that fixes it. It never repairs, and it never runs `setup`.

- **Fast checks are `doctor:<name>` tasks.** `doctor` runs them all in parallel, and `dev` depends on it. A check that exits 1 is a must-have and stops `dev`; a warning prints one `⚠️` line to stderr
  and exits 0. Keep each one offline and in milliseconds. The shared ones: `doctor:setup` (the [stamp](reference-setup-and-patterns.md#setup-stamp) is stale), and for a repo that calls another repo
  `doctor:repos` (a service it calls is not set up on this machine, a warning, see [`dev/connect.md`](dev/connect.md)). A repo adds its own as a task in `mise.toml`, e.g. a compose daemon:
  `[tasks."doctor:docker"]` with `run = "docker info >/dev/null 2>&1 || { echo '❌ Docker is not running. Start it, then run again.' >&2; exit 1; }"` and `quiet = true`.
- **Slow checks are `[doctor.checks]`** ([prerequisite checks](reference-setup-and-patterns.md#prerequisite-checks)): what needs the network or seconds, and what proves the setup (the proxy
  answers; Docker and the Compose plugin; the secret providers). `setup` runs `mise doctor project` after its steps and before the stamp, so a failed one leaves `dev` stopped.

## The `dev:*` tasks

Every project with daemons has them. The ones that are the same in every repo are in the [shared task file](reference-setup-and-patterns.md#shared-task-files): `dev [names…]` (alias `dev:up`: the fast
checks, `dev:setup`, start, then status; safe to rerun, the repair command), `dev:logs [names…]` (follows only in a terminal), `dev:down [names…]` (data kept), `dev:open <name>` (with an HTTP service:
opens its address in the browser), `dev:reset <name>` (deletes data, behind `confirm`; nobody to ask: `mise run --yes dev:reset <name>`). Two stay in `mise.toml`, since the repo fills them:
`dev:setup` (also one with no step) and `dev:status` (the whole dev environment, compose services included, via each tool's own view).

- **A new service is one `[daemons.<name>]` block**; no task changes. No daemon takes a `dev:` verb as its name.
- **`dev:setup` depends on `deps`**, the one fast-path crossing; mise installs pitchfork and preset binaries on first run.
- **`dev` leaves a running service as it is.** A change of `[env]` reaches it at any restart (a `watch` one too); a change of its own block only at `mise run dev:down <service>`, then
  `mise run dev <service>`. (why: `mise daemons restart <service>` also restarts its datastores.)
- **`dev:down` does not keep a service down:** a request to its name starts it again. `mise x -- pitchfork disable <namespace>/<service>` does, until `pitchfork enable`.
- **Tests:** bare `test` starts nothing; `test:integration` uses `depends = ["dev"]`, calls a service by its `<NAME>_URL`, and has its runtime's CA variable in its own `env`
  ([`dev/connect.md`](dev/connect.md#certificates)); a task `lock` only for a resource worktrees share.
- **Debug the service that pitchfork runs:** a copy started by hand gets no name, and a call to the name starts the service again. Put the debugger flag in `[env]` of `mise.local.toml`
  (`NODE_OPTIONS = "--inspect=127.0.0.1:9229"`), then `dev:down <service>` and `dev <service>`. (why: a `[daemons.<service>]` block in `mise.local.toml` replaces the whole declaration, and a
  variable on the command does not reach the service.) The flag reaches every process of the checkout: the README says so.

## Worktrees

A worktree has its own names, ports and data: `mise run setup`, then `mise run dev` in it. Its address holds the folder name, `https://<service>.<worktree folder>.<label>.localhost:8443`, exported as
its `<NAME>_URL`. Name the folder after its branch, never after a service with the same label (it would take that service's name). `mise.local.toml` holds what one worktree changes, and is
git-ignored.

## On failure

- **`dev` stops on a check** -> run the command it names; `mise run doctor` runs the checks alone.
- **A name does not answer** -> `mise doctor project` names the failed part (`mise x -- pitchfork proxy doctor` says more; its certificate and port 443 lines are expected to fail on Linux).
  After a reboot, `mise run dev` in any repo starts the supervisor.
- **A name answers 404** -> not registered: `mise run dev` in its repo. A new worktree's name can take a second or two.
- **A name answers 502** -> its service does not start: `mise run dev` in that checkout, then `mise daemons logs <service>`.
- **A TLS error** from a service, a test or a task -> [`dev/connect.md`](dev/connect.md#certificates).
- **Anything else** (a daemon that never gets ready, a port in use, a missed save, a second clone, a limit of names) ->
  [`dev/trouble.md`](dev/trouble.md). Before you raise the pinned mise or pitchfork: [`dev/upstream.md`](dev/upstream.md).

## Checklist

- [ ] `experimental = true`; `pitchfork` and `jq` pinned; a namespace `<org>-<repo>`, a label: the org or the project
- [ ] Each HTTP service: `expect` and `bump`, listens on `$PORT`, no `proxy = false`, no `url`
- [ ] Each service with no HTTP: a port of the block, or its well-known port where another repo calls it; `stride = 10` everywhere, the block named in a comment, `proxy = false` on a custom one
- [ ] Custom daemons: `exec`, `watch`, `ready_cmd` and `health_cmd` with timeouts (a worker: `ready_output`), `depends`; `retry = 3` on all but oneshots
- [ ] Setup in tasks under `dev:setup`, safe to repeat; what a daemon cannot run without also on the daemon (rule 9)
- [ ] `setup` registers the services and runs `setup:proxy`, with no `sudo` and no trust step; the shared tasks are the asset's, unchanged, and `mise.toml` links to their file
- [ ] `dev` stops on a stale stamp; each must-have of the repo is a `doctor:<name>` task, each slow check a `[doctor.checks]` entry
- [ ] App code reads connection env: no port and no address in code, but a listen-port fallback that rule 5 leaves to the owner; none of these keys in a `.env` file
- [ ] The checklist of each next level the repo took; README and AGENTS.md cover the stack ([`docs.md`](docs.md))
- [ ] **Run:** a fresh clone starts with `mise run setup`, then `mise run dev`, with no step by hand, and a second `mise run dev` changes nothing
- [ ] **Run:** a second worktree runs at the same time, with its own names and data
- [ ] **Run:** each address of `mise daemons urls` answers, and a request to a stopped service starts it
