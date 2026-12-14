# Dev stack (local services)

Covers: the levels, terms, safety, cheat sheet, rules, the machine step, the `dev:*` tasks, worktrees, on failure, checklist.

How to run a project's local services (a database, a cache, the project's own servers and workers) as mise `[daemons]`: one command starts a checkout's whole stack, each HTTP service has an HTTPS
name, and many checkouts run side by side.

`[daemons]` is experimental: set `experimental = true` in the project's `[settings]`. mise runs them under [pitchfork](https://pitchfork.jdx.dev), and pitchfork's proxy gives the names. Pin
`pitchfork` in `[tools]`, as [`assets/mise.toml`](../assets/mise.toml) does. (why: without a pin, mise takes any pitchfork 2.25.0+ on `PATH` (mise 2026.12.4+), and an older one lacks keys this page
uses, such as `url` (pitchfork 2.36+).) Verified on mise 2026.12.6 and pitchfork 2.38.0, on macOS and Linux.

## The levels

This page is the first level: one repo. A next level adds lines to this one and changes none. Take a level only when the repo needs it, and tell the user that the next one exists.

- **A service runs in a container, or the project has a compose file** -> [`dev/compose.md`](dev/compose.md).
- **A service calls another service**, in this repo or in another one -> [`dev/connect.md`](dev/connect.md).
- **A container calls services on the host** -> [`dev/connect-containers.md`](dev/connect-containers.md), on top of the two above.

## Terms

| Term      | What it is                                                                                   | Example                               |
| --------- | -------------------------------------------------------------------------------------------- | ------------------------------------- |
| Machine   | one computer: one pitchfork supervisor, one proxy on port 8443                               |                                       |
| Namespace | the repo's name on the machine, one per repo: `[daemons_settings] namespace`                 | `acme-api`                            |
| Service   | one process that the project runs: a `[daemons.<service>]` block (the tool's word is daemon) | `api`, `postgres`                     |
| ID        | a service as commands and `depends` name it: `<namespace>/<service>`                         | `acme-api/api`                        |
| Name      | the host name of an HTTP service, made by the proxy                                          | `api.acme-api.localhost`              |
| Address   | the name with scheme and port, what code reads from `<NAME>_URL`                             | `https://api.acme-api.localhost:8443` |

## Safety

- **One pitchfork supervisor serves every project of the user.** Restarting it (`pitchfork supervisor stop`, `supervisor start --force`, a proxy setting change) stops the daemons of every project.
  Start and stop daemons through `mise daemons …` or the `dev:*` tasks, which act on one project.
- **Data lives outside the checkout**, in mise's state dir (`data_dir` in `mise daemons ls --json`), so `git clean` never touches it. Deleting it is `dev:reset`'s job.
- **Daemons outlive the shell and the checkout.** Nothing stops them when the terminal closes. Run `mise run dev:down` in a worktree before removing it, and for a compose daemon also
  `mise x -- docker compose down --volumes`. `mise daemons prune` removes the state of checkouts that are gone, for every
  project on the machine: read `mise daemons prune --dry-run` first.

## Cheat sheet

`[daemons]` is newer than most models' training. The blocks below are the usual surface; read the linked docs before you use a key or a flag they don't show.

**Declare** ([keys](https://mise.jdx.dev/daemons.html), [presets and their options](https://mise.jdx.dev/daemons/presets.html), [ports](https://mise.jdx.dev/daemons/worktrees.html)):

```toml
[daemons_settings]
namespace = "acme-app"             # the repo's name on the machine: <org>-<repo>

[daemons]
redis = "8"                        # shorthand: the preset named like the entry, at a version

[daemons.db]                       # one entry, one daemon, of one kind:
preset = "postgres"                #   a preset, with version, options.*, data_dir, tool
version = "18"
options.database = "app"
# run = "exec <cmd>"               #   a shell command (custom daemon)
# task = "dev:core"                #   a mise task, with args
# image = "nginx:1.28-alpine"      #   a container image (dev/compose.md)

port = { auto = true, base = 14101, stride = 10 }  # no HTTP: a port in the project's block; "auto" alone works only on a preset
# port = { expect = [3000], bump = true }           # HTTP: 3000 or the next free port, in $PORT, behind a name
# ports.admin = { auto = true, base = 14102, stride = 10 }  # more ports: <NAME>_ADMIN_PORT (custom daemons: 2026.11.6+)
proxy = false                      # no name: for a service with no HTTP
init = "<setup>"                   # before every start and restart; a string or a list
oneshot = true                     # runs to completion on every start; what depends on it waits
env = { KEY = "value" }            # this process only
depends = ["other"]                # starts them first and waits until they are ready
watch = ["src/**"]                 # restart on a file change
ready_cmd = "<probe>"              # or ready_port, ready_http, ready_output, ready_delay
health_cmd = "<probe>"             # or health_http, health_port; failed probes kill it
retry = 3                          # restarts after a crash or a health kill
# stop_signal, hooks (on_exit, on_fail, …), mise = false, etc.: pitchfork daemon options
```

Keys mise doesn't know go to pitchfork unchanged ([pitchfork daemon options](https://pitchfork.jdx.dev/reference/configuration.html)).

**Run** (`mise daemons <cmd> --help`, [CLI docs](https://mise.jdx.dev/cli/daemons.html)). Names are short (`api`) or full (`acme-app/api`), and other flags go to pitchfork:

```sh
mise daemons start [NAME… | --group G | --all] [--force]  # with depends; waits until ready
mise daemons stop  [NAME… | --group G | --all]            # the data is kept
mise daemons restart [NAME…]                              # a changed declaration applies here
mise daemons ls [--json]                                  # status, port, data_dir, etc.; starts nothing
mise daemons status [NAME…]                               # status, PID and port (active or not) per daemon
mise daemons urls [--json]                                # this repo's addresses
mise daemons logs [NAME…] [--tail] [-n N] [--since 5min] [--grep TEXT]
mise daemons register | prune [--dry-run] | tui
mise x -- pitchfork list                                  # the services of every repo on the machine
```

**Env and templates:**

- **Exported** to the shell, tasks, `mise x` and every daemon: `<NAME>_URL` for each HTTP service, `<NAME>_PORT` for a service with a port block, and each preset's connection vars (e.g.
  `DATABASE_URL`, `PG*`, `REDIS_URL`; the presets page lists them). Inside a daemon, pitchfork also sets `PORT`/`PORT0` to that daemon's own port.
- **Templates:** `run` renders mise's (`{{ env.X }}`, `{{ vars.X }}`). Fields that pitchfork renders (a daemon's `env`, `ready_http`, `ready_cmd`, `health_cmd`, etc.) know the daemon's own
  `{{ port }}` and `{{ url }}`, not `{{ env.* }}` or `{{ vars.* }}`. `{{ daemons.<name>.port }}` there holds only the daemons that already run: one in `depends` works, the daemon's own name fails on
  its first start. (verified on mise 2026.12.6)
- **Elsewhere:** a task's `daemons = [...]` starts daemons before it runs (rule 10 says when to use it), and `[daemon_groups]` names sets of daemons (`default` is what `start` uses
  with no names).

## Rules and best practices:

1. **Pick the simplest kind of daemon.** A project that already runs its services with a compose file keeps it, as one compose daemon ([`dev/compose.md`](dev/compose.md#a-compose-stack)).
   Otherwise a preset first (`preset = "postgres"`, `"redis"`, etc.): mise installs the binary, keeps the data, and exports the connection env. Else a custom daemon (`run = …`) on a mise-managed
   tool. Else a container daemon ([`dev/compose.md`](dev/compose.md#a-container-image)). Else a compose daemon. (why: rewriting a working compose file into daemons is a migration the project did
   not ask for.)
2. **Name the project and its services.** The namespace is unique on the machine: `<org>-<repo>`, never a generic word. A repo with one service names it after the repo (`acme/web`:
   `[daemons.web]`), a monorepo names each service after its app folder, and a datastore or broker takes the name of its kind (`postgres`, `kafka`). (why: another repo can then write the name
   before it sees this repo.)
3. **An HTTP service of the project takes a name and the next free port:** `port = { expect = [<n>], bump = true }`. pitchfork tries `<n>` and moves up while it is taken, so every repo and every
   worktree can ask for the same port. pitchfork sets `$PORT`: the app listens on it (a flag in `run`, or the app's own variable: `run = 'HTTP_PORT="$PORT" exec node src/server.js'`), and `ready_cmd`
   and `health_cmd` probe `$PORT`. The proxy serves the service at `https://<service>.<namespace>.localhost:8443`, and mise exports that address as `<NAME>_URL`. The port is in `$PORT` only, inside
   the service: mise exports no `<NAME>_PORT` for it. Never set `url` on such a service (mise renders it from the port it asked for), and never set `PORT` in `[env]`: it replaces the one that
   pitchfork gives each daemon.
   - **A service with a second port keeps a port block on both** (`port` and `ports.<name>`, rule 4), with no `proxy = false`: mise refuses `expect` and `bump` next to `ports.<name>` ("ports
     cannot be combined with pitchfork's structured port"). `port` gets the name, and the probes read `$<NAME>_PORT`.
4. **A service with no HTTP keeps a port, in one port block per project** (a preset, a datastore, a broker, a line protocol): `port = { auto = true, base = <B+k>, stride = 10 }`, and
   `proxy = false` on a custom one. `k` goes from 0 to 9 with one `B` per project: a free multiple of 100 in 10000 to 27000, named in a comment. The main checkout uses `B+k`; a linked worktree adds
   10 × its slot (1 to 511, derived from its path). `stride` has no project-wide setting, so repeat it on every daemon. (why: the default stride of 1 makes two daemons whose bases differ by less than
   512 collide in some worktree, and presets on their default ports clash between projects.) A project that already has well-known ports may keep them as per-service bases (`base = 5432`, `6379`,
   etc.), so the main checkout keeps its ports. Give each base its own last digit, or keep two that share one more than 5110 apart. These ports can still clash with another project's. Never 5000
   or 7000 as a base: macOS AirPlay holds both (an `expect` port moves up by itself). A service that listens on nothing (a worker) takes no port and no `proxy = false`.
5. **Apps read connection settings from env, never a port or an address in code**, also not as a fallback for an address (it hides a missing variable, and reaches another checkout's service). mise
   exports `<NAME>_URL`, `<NAME>_PORT` (the name upper-cased, punctuation to `_`), and the presets' `DATABASE_URL`, `PG*`, `REDIS_URL`, etc. They follow the worktree and reach the activated shell,
   tasks, `mise x`, and every daemon. No `.env` file sets them: [`env-and-secrets.md`](env-and-secrets.md#where-a-key-goes) says which file holds a key. `[env]` holds what the shell, tasks and tests
   need; a daemon's `env` holds settings for that process only, and cannot replace a key that mise exports: the exported value wins.
6. **Run the plain server process, and let pitchfork reload it.** `exec` the server itself, not a dev server that runs its own watcher (`node --watch`, nodemon, etc.), and list its sources in
   `watch = ["src/**", …]`, with the env files that the app loads. The app must not exit 0 on SIGTERM. (why: pitchfork never retries a clean exit, and a watcher survives the crash and exits 0 when
   stopped, so the daemon never heals.)
   - **A browser dev server with hot reload (Vite, Next.js, etc.) is the server.** `exec` it on the daemon's port (`exec vite --port $PORT --strictPort`) and keep its hot reload; `watch`
     lists only what it does not reload by itself (the package manifest and lockfile).
   - **A dev server that checks the host of a request refuses the proxy's names** until its allow-list holds them, the worktree names too (Next.js:
     `allowedDevOrigins: ["*.<namespace>.localhost", "*.*.<namespace>.localhost"]`).
   - **A compiled service builds, then `exec`s the binary** (`run = "go build -o api . && exec ./api"`, not `go run` or `cargo run`), with a ready timeout that covers the first build:
     `ready_cmd = { run = "<probe>", timeout = "2m" }`.
7. **Readiness, health, and a bounded retry** on every custom daemon (no health check on a compose daemon, see [`dev/compose.md`](dev/compose.md#a-compose-stack)):
   - `ready_cmd`: `start`, and every daemon or task that waits on this one, blocks until it passes. A `port` alone only waits a fixed 3s. A worker with no port takes `ready_output` (a line of
     its log) and no health check.
   - `health_cmd`: probes for the daemon's whole life (every 10s; 3 failures kill it).
   - `retry = 3`: restarts it after a crash or a health kill; each `mise run dev` resets the count. Presets ship their own ready check; give them `retry = 3` too.
   - A timeout in each probe (`curl -sf -m 2 http://127.0.0.1:$PORT/health`) makes a hung process fail fast. The probes run through `mise x`, so the exported variables work there too.
8. **Never `retry = true`.** A daemon that fails before it is ready is then retried forever, with a doubling delay. `start` (and `mise run dev`) waits with only a spinner, and Ctrl+C leaves the
   supervisor retrying until `mise daemons stop`.
9. **Tasks do the work; daemons run processes.** Setup the stack needs before it starts (migrations, queue declares, seed data, etc.) lives in tasks that one `dev:setup` task lists. The entry
   tasks (`dev`, etc.) depend on `dev:setup`, then run `mise daemons start`. (why: a task caches, and a test that needs the schema but not the app can depend on it; a daemon can do neither.)
   - **Start the stack through `dev`.** A bare `mise daemons start api` skips the setup.
   - **Each step skips work already done**, since an uncached step runs on every `dev`. Cache a step on `sources` only when its result lives in the checkout: a database lives in a daemon's data
     dir, and `dev:reset` empties it without the cache knowing.
   - **Setup that a daemon cannot run without is also on the daemon.** More than `dev` can start it: a request to its name, a `depends` in another repo
     ([`dev/connect.md`](dev/connect.md)), `auto = ["start"]`, a start at boot. (why: those starts run no task.) The step stays a task:
     - **A oneshot daemon runs it** (`task = "db:migrate"`, `oneshot = true`, `depends = ["postgres"]`), and each daemon that needs it lists it in `depends`. It runs on every start, also
       after a restart of what it needs (e.g. a queue in a container that loses its data).
     - **`init = "{{ mise_bin }} run <task>"` fits a task with no `daemons` key** (e.g. `dev:cert`), on one daemon. With that key, a start under `mise run dev` hangs until the ready
       timeout: the task waits for the start, and the start waits for the task.
     - **`{{ mise_bin }}`, never a bare `mise`, in `init` and `run`:** they get the `PATH` of whoever started the supervisor (pitchfork's boot unit, an IDE), where `mise` can be
       missing (exit 127). A daemon's `task` needs none.

     (verified on mise 2026.12.6 and pitchfork 2.38, also under pitchfork's boot unit)
10. **Start infra from a task; reach app daemons through `dev`.** A task starts a daemon that needs nothing from `deps` (a preset, a compose file, an image) with `daemons = [...]`, e.g.
    `db:migrate` with `daemons = ["postgres"]`, instead of a `db:up` task that starts the service and polls it. A daemon that runs project code is ordered with daemon `depends`
    (`mise daemons start api` starts `api`'s `depends` first and waits until each is ready), and a task reaches it with `depends = ["dev"]`. (why: `daemons = [...]` starts the daemons before the
    task's own `depends`, so in a fresh worktree an app daemon would start before `deps` installed its packages.)
11. **Groups only for optional services.** Without `[daemon_groups]`, `dev` starts every daemon. Declare `default = [...]` only when a service shouldn't start every day; `mise run dev <name>` and
    `mise run dev --all` reach the rest.

## The machine step

Names need pitchfork's proxy on the machine, and each repo registered once. Both are in `setup` (slow path, see the [lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)): copy
`setup`, `setup:proxy`, `setup:stamp`, `dev` and `dev:missing` from [`assets/mise.toml`](../assets/mise.toml), and keep the `run` of `setup:proxy` and `dev:missing` as it is. A repo that already has
a setup stamp raises `setup_version`.

- `mise daemons register`, a step of `setup`, tells the machine about this repo's services without starting them. A request to the name of a stopped service then starts it.
- `setup:proxy` turns the proxy on once per machine and asks for a password. It is a step of `setup`, before the stamp. `pitchfork proxy doctor` fails while the supervisor
  is stopped, so the task starts it first. A supervisor that already runs is left alone.
- The supervisor loads proxy settings when it starts, so the task stops it once, also when `proxy setup` fails, with the services of every project (see Safety). The next `mise run dev` starts it
  again.
- `dev:missing` runs at the end of `setup` and first in `dev`. It prints one line for each repo that an address in `[env]` names and that the machine does not know
  ([`dev/connect.md`](dev/connect.md)). With no such address it prints nothing.
- A CI job that starts the stack runs `setup` first.
- A repo whose services all have no HTTP takes `mise daemons register` and no `setup:proxy`.
- With no terminal and a `sudo` that asks for a password, `setup:proxy` turns the proxy on and skips the password step:
  [`dev/trouble.md`](dev/trouble.md#a-machine-with-no-root).

## The `dev:*` tasks

Every project with daemons exposes the same set. Copy it from [`assets/mise.toml`](../assets/mise.toml), and keep every task, also a `dev:setup` with no step.

| Task                            | Does                                                                                                                                                       |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `dev [names…]` (alias `dev:up`) | Start every daemon (or the named ones and their `depends`) in the background, then show `dev:status`. Safe to run again, so it is also the repair command. |
| `dev:setup`                     | The setup the stack needs before it starts (migrations, etc.), as `depends` on its steps.                                                                  |
| `dev:status`                    | The state of the dev environment, without starting anything.                                                                                               |
| `dev:logs [names…]`             | Follow the logs (history first; `-n 50` skips old lines). Ctrl+C closes the view only. Outside a terminal it prints them and ends.                         |
| `dev:down [names…]`             | Stop; the data is kept.                                                                                                                                    |
| `dev:reset <name>`              | Stop one daemon and delete its data, behind `confirm` (nobody to ask: `mise run --yes dev:reset <name>`).                                                  |
| `dev:missing`                   | Name the repos that this one calls and that are not set up on the machine.                                                                                 |

- **Thin wrappers.** Each task `run`s `mise daemons <cmd>`. A `usage` arg (`var=#true double_dash="automatic"`) takes names and flags, `{{usage.daemons | join(sep=' ')}}` puts them in `run`
  (with a spec, args no longer append on their own), and `complete` lists the daemon names from `mise daemons ls --json` (`mise daemons` itself doesn't complete them). The `join` splits an arg that
  holds spaces (`--grep "a b"`); call `mise daemons logs` directly for that.
- **`dev:status` is the state of the dev environment**, not only of the daemons: whatever `dev` starts (compose services, etc.), and `dev` ends by showing it. Use each tool's own status view
  rather than parsing text.
- **Adding a service** is one `[daemons.<name>]` block. The tasks and their completion need no change. The `dev:` verbs are reserved: no daemon takes one as its name.
- **`dev` depends on `deps`**, the one allowed fast-path crossing (see the [lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)). Everything else it needs, pitchfork and the preset
  binaries, mise installs on the first run; `setup`'s `mise install` and `mise lock` cover them too.
- **`dev` leaves a running service as it is.** A change in `mise.toml` reaches it at its next restart: `[env]` at any restart (a `watch` restart too), its own block only at
  `mise daemons restart <service>`. (verified on mise 2026.12.6)
- **`dev:down` stops this repo's services, and does not keep them down:** a request to a name starts a stopped service again. `mise x -- pitchfork disable <namespace>/<service>` keeps one
  down until `pitchfork enable`.
- **Tests:** bare `test` stays fast and starts nothing. A test task that needs services (`test:integration`, `test:e2e`, etc.) uses `depends = ["dev"]`, calls a service by its `<NAME>_URL`, and
  has the CA variable of its runtime in its own `env` ([`dev/connect.md`](dev/connect.md#certificates)). It takes a task `lock` only when it competes for a resource the worktrees share (see
  [`tasks.md`](tasks.md)).
- **Debug the service that pitchfork runs.** The name follows it only: a copy started by hand gets no name, and a call to the name starts the service again. Put the debugger flag in `[env]` of
  `mise.local.toml` (e.g. `NODE_OPTIONS = "--inspect=127.0.0.1:9229"`) and restart the service. (why: a `[daemons.<service>]` block in `mise.local.toml` replaces the whole declaration.) When
  `run` first starts a build tool (e.g. Maven before `java`), `run` passes a variable of its own to the server only (`exec java ${API_JAVA_OPTS:-} …`).

## Worktrees

- **A worktree has its own names, ports and data**, in any folder: `mise run setup`, then `mise run dev` in it. Its address holds the folder name,
  `https://<service>.<worktree folder>.<namespace>.localhost:8443`, and mise exports that as the worktree's `<NAME>_URL`.
- **Name a worktree folder after its branch**, never after a service: it would take that service's name ([`dev/trouble.md`](dev/trouble.md#limits)).
- `mise.local.toml` holds what one worktree changes, and goes in `.gitignore`.

## On failure

- **A name does not answer** -> `mise x -- pitchfork proxy doctor` names the failed part, and `mise run setup:proxy` repairs it. After a reboot, `mise run dev` in any repo starts the supervisor.
- **A name answers 404** -> the service is not registered yet: `mise run dev` in its repo (or `mise daemons register`). The name of a new worktree can take a second or two after its first start.
- **A name answers 502** -> its service does not start: `mise run dev` in that checkout, then `mise daemons logs <service>`.
- **A TLS error** from a service, a test or a task -> [`dev/connect.md`](dev/connect.md#certificates).
- **Any other symptom** (a daemon that never gets ready, a port in use, a second clone, a machine with no root) -> [`dev/trouble.md`](dev/trouble.md).

## Checklist

Each box is a fact of the config, and the last three are runs.

- [ ] `experimental = true`; `pitchfork` and `jq` pinned in `[tools]`
- [ ] A namespace, `<org>-<repo>` (rule 2)
- [ ] Each service is a preset, a custom daemon, a container daemon or a compose daemon; an existing compose file is kept ([`dev/compose.md`](dev/compose.md#checklist))
- [ ] Each HTTP service of the project: `expect` and `bump`, listens on `$PORT`, no `proxy = false`, no `url` (rule 3)
- [ ] Each service with no HTTP that listens on a port: the port block with `stride = 10`, the block named in a comment, `proxy = false` on a custom one (rule 4)
- [ ] Custom daemons: the plain process with `exec`, `watch`, `ready_cmd` and `health_cmd` with a timeout (a worker with no port: `ready_output`), `depends`; `retry = 3` on every daemon but
      oneshots, never `true`
- [ ] Setup in tasks that `dev:setup` lists, safe to repeat; what a daemon cannot run without also on the daemon (rule 9)
- [ ] `setup` registers the services and runs `setup:proxy`; the `dev:*` tasks and `dev:missing` are the asset's
- [ ] App code reads connection env; no port and no address in code, and none of these keys in a `.env` file (rule 5)
- [ ] A service that calls another one: [`dev/connect.md`](dev/connect.md#checklist)
- [ ] README and AGENTS.md document the stack (see [`docs.md`](docs.md))
- [ ] **Run:** a fresh clone starts with `mise run setup`, then `mise run dev`, with no step by hand, and a second `mise run dev` changes nothing
- [ ] **Run:** a second worktree runs at the same time, with its own names and data
- [ ] **Run:** each address of `mise daemons urls` answers, and a request to a stopped service starts it

## Docs:

- [daemons](https://mise.jdx.dev/daemons.html), [presets](https://mise.jdx.dev/daemons/presets.html), [worktrees, ports and URLs](https://mise.jdx.dev/daemons/worktrees.html)
- pitchfork: [ready checks](https://pitchfork.jdx.dev/guides/ready-checks.html), [health checks](https://pitchfork.jdx.dev/guides/health-checks),
  [auto-restart](https://pitchfork.jdx.dev/guides/auto-restart), [lifecycle hooks](https://pitchfork.jdx.dev/guides/lifecycle-hooks.html),
  [proxy](https://pitchfork.jdx.dev/guides/port-management.html)
