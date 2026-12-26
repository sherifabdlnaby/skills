# Project

> One-line description of what this project is.

## Getting started

This project uses [**mise**](https://mise.jdx.dev) to pin its tools (languages, CLIs), expose common tasks, run the local services, and wire up git hooks, so everyone works with the same versions and
commands. You only deal with mise once; after that it's a couple of `mise run` commands.

### 1. Install mise (first time on this machine)

<details>
<summary><b>macOS / Linux</b></summary>

```sh
brew install mise          # macOS / Linux (Homebrew)
# or: apt install mise · dnf install mise · pacman -S mise · …
```

No package manager? See the [installation docs](https://mise.jdx.dev/installing-mise.html) for other install methods.

</details>

<details>
<summary><b>Windows</b></summary>

```sh
winget install jdx.mise
```

See [installation docs](https://mise.jdx.dev/installing-mise.html) for Scoop/Chocolatey and WSL.

</details>

### 2. Activate mise in your shell

<details>
<summary><b>zsh / bash</b></summary>

```sh
echo 'eval "$(mise activate zsh)"'  >> ~/.zshrc   # zsh
echo 'eval "$(mise activate bash)"' >> ~/.bashrc  # bash
```

Restart your shell afterwards. Other shells: [activation docs](https://mise.jdx.dev/getting-started.html).

</details>

Confirm your install is healthy:

```sh
mise doctor
```

In a new clone it can say that the config files are not trusted. That is normal: the setup command trusts them.

### 3. Set up the project

From the repo root:

```sh
mise run setup  # install the pinned tools (git hooks self-install via mise)
```

The first setup on a machine turns on the HTTPS names of the local services (`https://*.localhost`) for every repo on the machine: pitchfork's proxy on port 8443. It asks for no password. It
stops the services of every project on this machine once; `mise run dev` starts them again. On macOS, one system dialog asks to trust the proxy's certificate: say yes, and the browser shows the
lock. On Linux, setup prints that the certificate is not trusted, and the browser shows a certificate warning once; everything else works without it.

That's everything. You're ready to work.

## Run it locally

```sh
mise run dev    # alias: mise run dev:up
```

This starts the local services (Postgres, Redis, and the API) in the background, then prints their status. The API answers at `https://app-api.acme.localhost:8443`, and a request to that address
starts the stack when it is down. No Docker is needed: mise downloads the services like any other project tool. `mise run dev` is safe to run again: it starts what is down and leaves the rest alone,
so it is also the repair command. The services keep running after you close the terminal.

| Command                     | What it does                                                        |
| --------------------------- | ------------------------------------------------------------------- |
| `mise run dev [name…]`      | Start everything, or one service and what it needs                  |
| `mise run dev:status`       | Show the state of the local services: each one's status and port    |
| `mise run dev:logs [name…]` | Follow the logs (add `-n 50` to skip old lines); Ctrl+C closes them |
| `mise run dev:down [name…]` | Stop everything, or one service; the data is kept                   |
| `mise run dev:open <name>`  | Open a service's address in the browser                             |
| `mise run dev:reset <name>` | Delete a service's data, e.g. a broken local database (asks first)  |
| `mise run doctor`           | Run the checks that `mise run dev` runs first                       |

Connection settings come from mise, not from a `.env` file: `DATABASE_URL`, `PGHOST`/`PGPORT`/…, `REDIS_URL`, and `APP_API_URL`, the API's address. `mise daemons urls` prints the addresses. In your
shell (with mise activated), `psql` connects with no flags and `redis-cli -u $REDIS_URL` reaches Redis.

The API restarts when you save a file under `src/` or install a dependency. Each `mise run dev` applies new migrations first, and the API waits for them. If it crashes or stops answering its health
check, it restarts a few times on its own; after that it shows as `errored` (`mise run dev:status`) until `mise run dev`, or a request to its address. After a pull or an edit that changes `mise.toml`,
run `mise run dev:down`, then `mise run dev`: `mise run dev` alone leaves a running service as it is. After a restart of the machine, run `mise run dev` again.

### Many checkouts at once

Each git worktree runs its own stack, with its own data, ports and names: the API of a worktree in the folder `fix-login` answers at `https://app-api.fix-login.acme.localhost:8443`. In a new worktree:

```sh
mise run setup
mise run dev
```

Setup copies the git-ignored files that `.worktreeinclude` names, such as `.env.local`, from the main checkout. It never replaces one that is there: after a change in the main checkout, delete the
file in the worktree and run setup again.

Before you delete a worktree, run `mise run dev:down` in it. `mise daemons prune` then removes what the machine keeps for worktrees that are gone: their registration and their data (in a script:
`mise daemons prune --yes`).

### Debug a service

Debug the service that runs in the background: its address follows it. Put the debugger flag in `mise.local.toml`, which git ignores, then stop and start the service:

```toml
[env]
NODE_OPTIONS = "--inspect=127.0.0.1:9229"
```

```sh
mise run dev:down app-api
mise run dev app-api
```

The flag reaches every process that mise starts in this checkout, tasks and tests too: take the line out when you are done.

## Everyday commands

| Command                                  | What it does                                                          |
| ---------------------------------------- | --------------------------------------------------------------------- |
| `mise run check` (alias `mise run lint`) | Run all linters, formatters, and validators. Add `--fix` to auto-fix. |
| `mise run test`                          | Run the fast tests (no services); skips what already passed.          |
| `mise run test:all`                      | Run every test, the slow ones too.                                    |
| `mise run ci`                            | Run what CI runs on your branch: all checks and all tests.            |
| `mise run test:integration`              | Run the integration tests; starts the local services when needed.     |
| `mise tasks`                             | List every available task.                                            |

Run `mise run <task> --help` to see a task's options.

## Git hooks

`mise run setup` runs `mise install`, which self-installs git hooks (via [hk](https://hk.jdx.dev))
through a postinstall step. On **commit**, your staged files are formatted and linted; a **push** checks every file your branch changed, as CI
does, and runs the tests, so problems surface before review.

Need to skip them for a work-in-progress commit? `git commit --no-verify`.
