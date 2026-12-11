# Names across repos (devloop)

Covers: when to use it, terms, adding it to a repo, daemon rules that change, environments, monorepos, the docs a repo needs, limits, on failure.

Services in several repos (or one monorepo) call each other by name, `https://<service>.<namespace>.localhost:8443`, and a branch runs as one environment across repos. It builds on
[`dev.md`](dev.md): every rule there holds unless this page says otherwise. Verified on mise 2026.12.5 and pitchfork 2.38.0, on macOS and Linux.

## When

- **Use it** when a service calls a service in another repo, or the user wants a feature branch to span repos.
- **Stay on [`dev.md`](dev.md)** when every service the project calls runs in the same mise project, a monorepo's included: a caller reads the other's port from env
  (`USERS_URL = "http://127.0.0.1:{{ env.USERS_PORT }}"`), and the port block gives each worktree its own stack. (why: devloop changes pitchfork's global proxy settings and asks to trust a
  certificate authority; one mise project gains nothing from that.)
- **Containers** that call these names: [`dev-containers.md`](dev-containers.md), on top of this page.

## Terms

| Term        | Meaning                                                               | Where                                        |
| ----------- | --------------------------------------------------------------------- | -------------------------------------------- |
| namespace   | the repos whose services call each other                              | `DEVLOOP_NAMESPACE` in each repo's `[env]`   |
| service     | one HTTP daemon; its name is unique in the namespace                  | `[daemons.<name>]`                           |
| environment | `main`, or a linked worktree's branch, lowercased, other chars to `-` | `DEVLOOP_ENVIRONMENT`, set by `devloop.toml` |

A request to `https://<environment>.<service>.<namespace>.localhost:8443` reaches the worktree of that service's repo on that branch, else the repo's main checkout. A stopped service starts on the
first request.

## Add it to a repo

1. **Copy [`assets/devloop/.config/mise/conf.d/devloop.toml`](../assets/devloop/.config/mise/conf.d/devloop.toml) verbatim** to `.config/mise/conf.d/devloop.toml`. mise loads it on its own. Never
   edit it per repo. (why: every repo carries the same file, so an update is a copy; a repo's own config goes in `mise.toml`.) It defines `dev`, `dev:machine`, `dev:trust`, `dev:names`,
   `dev:urls`, `dev:down`, `dev:rm` and `dev:https`. Keep `dev:status`, `dev:logs` and `dev:reset` from `dev.md` in `mise.toml`. A repo with `deps` or `dev:setup` redefines `dev` in
   `mise.toml`, which wins over `conf.d`: `depends = ["deps", "dev:setup", "dev:names"]`, `run = ["mise daemons start", "{{ mise_bin }} run dev:urls"]`.
2. **`mise.toml`:**

   ```toml
   min_version = "2026.11.14"
   [settings]
   experimental = true
   [tools]
   pitchfork = "2" # 2.38 or later
   [env]
   DEVLOOP_NAMESPACE = "acme"
   API_URL = "https://{{ env.DEVLOOP_ENVIRONMENT }}.api.{{ env.DEVLOOP_NAMESPACE }}.localhost:8443" # one per service this repo calls
   NODE_EXTRA_CA_CERTS = "{{ env.PITCHFORK_CA_FILE }}" # the CA variable the runtime reads (SSL_CERT_FILE, REQUESTS_CA_BUNDLE, etc.)

   [daemons.web]
   run = "exec node server.js"
   port = { expect = [3000], bump = true }
   ready_cmd = "curl -sf -m 2 http://127.0.0.1:$PORT/health"
   watch = ["server.js"]
   retry = 3
   ```

   - **The namespace is the product or org name**, never a generic word (`shop`, `dev`): names are global on the machine, and two products in one namespace share it.
   - **pitchfork 2.38 or later** (the first release whose `proxy add` takes a name with a dot). An older 2.x that is already installed also satisfies `"2"`: run `mise upgrade pitchfork`, and commit
     the lockfile so every machine gets that version. With `lockfile = true`, `mise lock` writes two files, `mise.lock` and `.config/mise/mise.lock` (the task tools of `devloop.toml`): commit both.

3. **`setup` depends on `dev:trust`** (slow path: it may ask for a password). `dev` never asks; `dev:machine` prints a hint while the CA is untrusted (the
   [lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)).
4. **Run `mise run dev`** in the main checkout once per machine. It sets pitchfork's proxy settings, starts the supervisor from `~` without the repo's env, and registers each HTTP service's name.

## Daemon rules that change

- **HTTP services: `port = { expect = [<n>], bump = true }`, and the app listens on `$PORT` at `127.0.0.1`.** pitchfork takes the next free port when `n` is taken, and the proxy follows it. Callers
  use the name, never the port. Replaces `dev.md` rule 2 for these daemons, and rule 5 (`proxy = false`) does not apply to them.
- **Datastores keep the port block** (`dev.md` rule 2) and `proxy = false`, so the shell and tests get `<NAME>_PORT` and the preset's URLs. A custom datastore may `bump` instead; its consumers read
  the port as `env = { REDIS_URL = "redis://127.0.0.1:{{ daemons.redis.port }}" }` in their own daemon.
- **Never `url` on a daemon with `bump`.** mise renders it from the first-try port and exports it as `<NAME>_URL`, so a bumped daemon's consumers reach another checkout's server.
- **A service calls another by its `<NAME>_URL` from `[env]`**, built from `DEVLOOP_ENVIRONMENT`, as in step 2. The same value works on the host and in a container.
- **Service names are the namespace's API.** The second repo that claims `api.acme` fails `dev:names` with the owner's path. Rename one daemon.

## Environments

```sh
git worktree add .worktrees/<dir> -b <branch>    # the branch names the environment; the folder does not
cd .worktrees/<dir> && mise run dev              # prints https://<branch>.<service>.<namespace>.localhost:8443
mise run dev:rm                                  # in the worktree: stop, unregister, remove it
```

- **Same branch in several repos, one environment.** A repo with no worktree on that branch answers from its main checkout.
- **A request stays in the environment of the service that sends it.** web on `fix-login` calls billing from main when billing has no `fix-login` worktree, and that billing calls api from main.
- **Each checkout has its own datastores**, empty at the start; seed them in `dev:setup`.
- `.worktrees/` goes in `.gitignore`.
- **Commit the mise config before `git worktree add`.** A worktree holds committed files only. One under `.worktrees/` without its own `mise.toml` loads the main checkout's from the folder
  above, and `mise run dev` there acts on main.
- **`dev:rm` refuses a worktree with untracked or changed files** (`git worktree remove`); commit or delete them first.

## Monorepo

A monorepo needs this page only when its services call, or are called from, other repos.

- **One `mise.toml` and one `devloop.toml` at the git root**; each daemon `cd`s into its folder: `run = "cd services/ledger && exec node server.js"`, `watch = ["services/ledger/**"]`.
- **Not a mise project per subfolder.** It gets main names, but pitchfork finds worktrees only for a folder that holds `.git`, so its environments always answer from main.

## Docs in the repo

The repo must run without this skill. Add to `AGENTS.md` (and the same in the README's "Run it locally"), adapted to the repo:

```markdown
## Local services across repos

- `mise run dev` starts this repo's services and prints their URLs: `https://[<branch>.]<service>.<namespace>.localhost:8443`. Safe to run again; it is the repair command.
- Services call each other by the `*_URL` variables in `mise.toml`'s `[env]`, never by port. A new service is a `[daemons.<name>]` block with `port = { expect = [<n>], bump = true }` that
  listens on `$PORT`; `mise run dev` names it. After an `[env]` change, `mise daemons restart <name>`.
- An environment for a branch: `git worktree add .worktrees/<dir> -b <branch>`, then `mise run dev` there. Repos with no worktree on that branch answer from their main checkout.
- `mise run dev:rm` in a worktree stops and removes it. `mise run dev:down` stops the services and keeps the data.
- `.config/mise/conf.d/devloop.toml` is the same file in every repo of the namespace: update it by copying, never edit it here.
```

## Limits

- **A branch must map to its label unchanged:** letters, digits, `-` and `/` only. `dev:names` refuses others (`fix__login`), and a detached HEAD.
- **Names reach a repo only after `mise run dev` ran in its main checkout** once on the machine.
- **For about 2 s after a worktree starts, its environment still answers from main** (pitchfork's worktree cache).
- **`mise daemons start` prints pitchfork's own names** (`https://web.fix-login.web.localhost:8443`). They work, but services use the devloop names.
- **A bare repo with no main checkout** is not supported.

## On failure

- **`... already belongs to <path>`** -> two repos claim one service name; rename a daemon, or `pitchfork proxy remove <slug>` when the other path is gone.
- **`Slug '...' contains a dot`** -> pitchfork resolved older than 2.38 (an older install, or a lock written before it): `mise upgrade pitchfork`, `mise lock`, then `mise run dev`.
- **`cannot name an environment`** -> rename the branch (`git branch -m fix-login`).
- **TLS errors from a client** -> `mise run dev:trust`, and set the runtime's CA variable from `PITCHFORK_CA_FILE` (step 2).
- **A name answers 404 or from main** -> `mise run dev` in that repo's main checkout (registers the names), then in the worktree.
- **The supervisor will not start** (`auto_start` is off) -> `mise run dev`, which starts it.
