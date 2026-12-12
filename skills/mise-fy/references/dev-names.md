# Services across repos, by name

Covers: when, the parts, adding it to a repo, rules, worktrees and branches, monorepos, the docs a repo needs, limits, on failure.

A service calls a service in another repo through one variable that mise exports, `<NAME>_URL`, and every HTTP service answers at `https://<service>.<project>.localhost:8443`. It builds on
[`dev.md`](dev.md): every rule there holds unless this page says otherwise. Verified on mise 2026.12.5 and pitchfork 2.38.0, on macOS and Linux.

## When

- **Use it** when a service calls a service in another repo, or the user wants HTTPS URLs for the browser.
- **Stay on [`dev.md`](dev.md)** when every service runs in one mise project and none needs a name: a caller reads the other's port from env. (why: names need a setup step on each machine that
  asks for a password.)
- **Ports in place of names, only when the user rules out the machine step:** keep `proxy = false` and `url = "http://127.0.0.1:{{ port }}"` on each HTTP daemon (`dev.md` rule 5). A reference
  then exports `<NAME>_URL` with the port, and steps 1, 2 and 4 below go away: the daemons keep the port block. Never choose this on your own: names are the default.
- **Containers** that call these services: [`dev-containers.md`](dev-containers.md), on top of this page.

## Parts

All of it is built into mise and pitchfork ([sharing](https://mise.jdx.dev/daemons/sharing.html), [URLs and worktrees](https://mise.jdx.dev/daemons/worktrees.html),
[proxy](https://pitchfork.jdx.dev/guides/port-management.html)).

| Part                                  | Where                       | Gives                                                                                        |
| ------------------------------------- | --------------------------- | -------------------------------------------------------------------------------------------- |
| pitchfork's proxy                     | the machine, once           | a hostname for each daemon that has a `port` and no `proxy = false`; HTTPS with a trusted CA |
| `[daemons_settings] namespace`        | each repo                   | the `<project>` part of its hostnames                                                        |
| `[daemons.<name>] project = "<path>"` | the repo that calls         | `<NAME>_URL` and `<NAME>_PORT` of a daemon in another repo; `mise daemons start` starts it   |
| `mise.local.toml`                     | one worktree, not committed | that worktree's own `project` path                                                           |

```text
https://api.acme-api.localhost:8443             the main checkout of the api repo
https://api.<worktree>.acme-api.localhost:8443  a linked worktree of it, named by its folder
```

## Add it to a repo

1. **Name the project.** The label is unique on the machine: `<org>-<repo>`, never a generic word.

   ```toml
   [daemons_settings]
   namespace = "acme-web"
   ```

2. **HTTP daemons take a name and the next free port.** Drop `proxy = false`, and replace the port block with `port = { expect = [<n>], bump = true }`: pitchfork tries `<n>` and moves up while
   it is taken, so every repo and every worktree can ask for the same port. The app listens on `$PORT`, and `ready_cmd` probes `$PORT`. This replaces `dev.md` rules 2 and 5 for these daemons.
   Datastores and other non-HTTP daemons keep both `proxy = false` and the port block.
3. **Declare each service in another repo as a reference**, and list it in the `depends` of the daemon that calls it:

   ```toml
   [daemons.api]       # exports API_URL and API_PORT
   project = "../api"  # name = "<daemon>" when the daemon there has another name

   [daemons.web]
   run = "exec node src/server.js --port $PORT"
   port = { expect = [3000], bump = true }
   ready_cmd = "curl -sf -m 2 http://127.0.0.1:$PORT/health"
   watch = ["src/**"]
   depends = ["api"]
   retry = 3
   ```

   Trust the other repo once, after you read its config: `mise trust ../api`. mise never trusts it for you.

4. **Add the machine step to `setup`** (slow path, see the [lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)): `setup:proxy` in `setup`'s `depends_post`, and a bumped setup stamp.

   ```toml
   [tasks."setup:proxy"]
   description = "Once per machine: turn on pitchfork's HTTPS proxy and trust its certificate, for https://*.localhost names (asks for a password)"
   raw = true
   run = '''
   pitchfork proxy doctor >/dev/null 2>&1 && exit 0
   pitchfork settings set --global proxy.enable true
   pitchfork settings set --global proxy.port 8443
   pitchfork proxy setup --yes
   pitchfork supervisor stop
   '''
   ```

   The supervisor loads proxy settings when it starts, so the task stops it once, with the daemons of every project (see Safety in `dev.md`). The next `mise run dev` starts it again. A CI job that
   starts the stack runs this task first. An agent that cannot answer the password prompt still adds the task: when `mise x -- pitchfork proxy doctor` fails, it tells the user to run
   `mise run setup`.

5. **`mise run dev`** starts this repo's daemons and each reference in its own repo. `mise daemons urls` lists the URLs.

## Rules

- **Code reads `<NAME>_URL`, never a hostname or a port.** mise exports it for the repo's own HTTP daemons and for each reference, to the shell, tasks, and every daemon. The same value works on the
  host and in a container.
- **`<NAME>_PORT` of an HTTP daemon is the port it asked for, not always the port it got.** Use `<NAME>_URL` in the shell and in tests too. Never set `url` on a daemon with `bump`: mise renders
  it from the port it asked for.
- **A reference in `depends` fails loudly.** When the other repo is not cloned or not trusted, `mise run dev` stops with the path mise expected and the command that fixes it. Without `depends`,
  mise drops the reference with a warning and the variable is not set.
- **A template over a reference's variable takes a default:** `"{{ env.CACHE_PORT | default(value='') }}"`. (why: with the reference dropped, an undefined variable fails every mise command in the
  repo.)
- **Datastores have no name.** The proxy carries HTTP only. In the same repo a preset exports its connection variables. For one in another repo, the reference exports its port, and the caller
  writes the URL: `REDIS_URL = "redis://127.0.0.1:{{ env.CACHE_PORT | default(value='') }}"`.
- **`project` is a plain path, with no templates.** `../api` fits repos cloned side by side, and works from the main checkout and from worktrees beside it. `~/code/acme/api` works from a worktree
  in any folder, when every developer uses that layout.
- **`dev:down` also stops the referenced daemons**, in their repo. A stopped daemon starts again on the first request to its name.
- **Daemons trust the proxy's CA through env.** pitchfork gives each daemon `PITCHFORK_CA_FILE` and `NODE_EXTRA_CA_CERTS`. Another runtime gets its own variable in `run`:
  `run = 'REQUESTS_CA_BUNDLE="$PITCHFORK_CA_FILE" exec python worker.py'`.
- **A request follows the caller's references.** A worktree of web that calls main billing gets main billing's api, also when api has a worktree.

## Worktrees and branches

- **A worktree has its own names and data**, and its references still point at the main checkout of the other repos. `mise trust && mise run dev` in it is enough.
- **A branch across repos is one line per repo it touches.** In the worktree that calls, a `mise.local.toml` points the reference at the other repo's worktree, then
  `mise daemons restart <caller>`:

  ```toml
  [daemons.api]
  project = "../api-fix-login"
  ```

- **A worktree outside the repo's parent folder** (`.worktrees/`, an agent's folder) breaks a relative `project`. mise names the folder it expected. Set the full path in that worktree's
  `mise.local.toml`, or use the `~/` form in `mise.toml`.
- `mise.local.toml` goes in `.gitignore`.

## Monorepo

One `mise.toml` at the git root, as in `dev.md`. Its services read each other's `<NAME>_URL` with no reference. Another repo references one of them with
`project = "../platform"` and `name = "ledger"`.

## Docs in the repo

The repo must run without this skill. Add to `AGENTS.md` (and the same in the README's "Run it locally"), adapted to the repo:

```markdown
## Local services across repos

- `mise run dev` starts this repo's services and the services of other repos it calls. `mise daemons urls` prints their URLs: `https://<service>.[<worktree>.]<project>.localhost:8443`.
- A service in another repo is a `[daemons.<name>] project = "<path>"` block in `mise.toml`. mise exports its URL as `<NAME>_URL`. Code reads that variable, never a hostname or a port.
- A new HTTP service is a `[daemons.<name>]` block with `port = { expect = [<n>], bump = true }` that listens on `$PORT`. Every service may ask for the same port.
- A worktree calls the main checkout of other repos. To call another repo's worktree, put `[daemons.<name>] project = "<path to it>"` in this worktree's `mise.local.toml`, then
  `mise daemons restart <service>`.
- The names need pitchfork's proxy on this machine. `mise run setup` turns it on once. `mise x -- pitchfork proxy doctor` checks it.
```

## Limits

- **Each machine runs `mise run setup` once.** Until then the URLs mise exports do not answer.
- **One project label per repo.** Two repos or two worktrees whose labels are the same get no hostname; `pitchfork proxy status` lists them under Conflicts.
- **mise's URLs carry `:8443`.** `pitchfork proxy setup` also redirects port 443, so a URL typed without the port works too.

## On failure

- **`[daemons.<name>] is unavailable`** -> the other repo is missing, untrusted, or the path is wrong for this worktree. mise prints the fix: clone it, `mise trust <path>`, or set `project`.
- **A name does not answer** -> `mise x -- pitchfork proxy doctor` names the failed part, and `mise run setup:proxy` repairs it. After a reboot, `mise run dev` in any repo starts the supervisor.
- **TLS errors from a service** -> its runtime does not read `NODE_EXTRA_CA_CERTS`; pass `PITCHFORK_CA_FILE` in its own variable (see Rules).
- **A name answers 404** -> the daemon is not registered yet: `mise run dev` in its repo (or `mise daemons register`).
