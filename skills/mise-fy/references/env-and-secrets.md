# Env files and secrets

Covers: safety, where a key goes, rules, the layout, the app as the loader, mise as the loader, where secrets live, fnox run by mise, audit, gotchas, on failure.

For a project with more than one `.env` file, or with a secret to place: which files exist, the order they load in, what loads them, and where a secret lives. A **mode** is the name that picks the
files and how the app behaves: `development`, `test` or `production`. Frameworks call it `NODE_ENV`, `RAILS_ENV` or `APP_ENV`; an app with no such variable gets `APP_MODE`. The `[env]` keys used here
(`_.file`, `default`, `redact`) are in [`env.md`](env.md). Verified on mise 2026.12.6 and fnox 1.52.0; a line marked (docs) comes from the docs and did not run here.

## Safety

- **Treat an existing `.env` as full of secrets.** Before a project commits `.env` for the first time, rename the current file to `.env.local`, then write the committed `.env` from the key names,
  with values that are safe to publish.
- **Read an env file through a parser, and print key names only.** A value can span lines (a PEM key, a JSON blob), so `cut`, `grep` or `head` on the file prints part of a secret.
  `MISE_ENV_FILE=<file> mise env --json | jq -r 'keys[]'` lists the keys of one file and prints no value.
- **Each contributor renames their own `.env` to `.env.local` before they pull that change.** `git pull` replaces an ignored `.env` without a warning, and their values are gone. Say it in the PR
  and the README.
- **Ignore the local files in the same commit:** `.env.local` and `.env.*.local`. Remove a blanket `.env` or `.env*` ignore line, or the committed files never reach the repo.
- **Keep secrets out of committed files**, also as a default or in a comment.
- **The user enters a secret's value, and you never ask for one.** They fill in `.env.local`, or run `mise x -- fnox set <KEY>`, which prompts without echo (docs). A value in chat or on a
  command line stays in your context and in the shell history.
- **Look at fnox secrets with `mise secrets ls`.** It prints names and grants. `fnox get`, `fnox export`, `fnox env` and `mise x --secrets … -- printenv` print values.

## Where a key goes

`.env` files say how the app behaves, and `mise.toml` says where things are on this machine. Take the first line that fits. (why: a key with two homes drifts, and the copy that wins differs by
loader.)

1. **A secret** -> `.env.local`, or the team's store ([Secrets](#secrets)). Its name, with no value, is in `.env`.
2. **A key that mise exports** (the address or the port of this repo's own service, a preset's `DATABASE_URL`, see [`dev.md`](dev.md)) -> nowhere. No `.env` file sets it.
3. **The address of a service in another repo** -> `mise.toml`, with the namespace in `[vars]` and the address in `[env]` ([`dev/connect.md`](dev/connect.md#the-address-of-a-service)).
4. **A value for one person or one worktree** (a branch across repos, a debugger flag) -> `mise.local.toml`, which git ignores.
5. **A value for tools, tasks, or the mode** (`PATH`, a build flag, `APP_MODE`) -> `[env]` in `mise.toml`.
6. **Else it is an app setting** -> `.env` for the default, `.env.<mode>` for what one mode changes.

- **An app key that needs one of mise's values refers to it:** `VITE_API_URL=${API_URL}` in `.env.development`, when the app loads its files with a loader that expands (python-dotenv, dotenv-expand).
  `node --env-file` keeps the text as it is, and with mise as the loader the reference comes out empty: there, and for an app that loads no file, the key goes in `[env]`, below the address
  (`VITE_API_URL = "{{ env.API_URL }}"`).
- **A file line for a key that mise exports gives a stale value.** While the app loads the files it applies only outside mise (rule 4). With mise as the loader it replaces mise's value, e.g.
  the address of a worktree.

## Rules and best practices:

1. **One loader per project.** Either the app loads the files or mise does. With both, mise exports the development values, the app's loader lets the OS environment win, and a switch to `test`
   still runs on development values.
2. **An app that already loads its files keeps doing so**, with its file names, its order and its mode variable. mise then only sets the mode. `APP_MODE` is for an app that has no mode variable
   of its own.
3. **An app that loads nothing: ask who should.** Offer the app first ([The app loads the files](#the-app-loads-the-files)); that changes app code, so it needs a yes. mise is the second choice
   ([mise loads the files](#mise-loads-the-files)), and the user hears its costs first: a file then beats the OS environment, and production reads no file.
4. **The OS environment beats every file.** mise breaks this for `_.file` ([mise loads the files](#mise-loads-the-files)), and for a secret that fnox resolves ([Grants](#grants)).
5. **A mode says how the app behaves. Where it runs is a deployment.** Staging and every production deployment run `production`, and what differs between them comes from the platform's
   environment and secret store. (why: a mode per deployment needs a file per deployment, and the files drift.) A team that needs another mode adds its name and its file.
6. **Commit `.env`, with a line for every key the files set.** Mode files and local files only override it, so `.env` lists the app's settings and a mode switch resets every key. Values may use
   `${VAR}` and `${VAR:-default}`. Leave `$(command)` out: mise keeps it literal, and other loaders run it.
7. **Group the keys, and sort them by name inside each group.** A one-line comment above each group says what it is for, as in [The layout](#the-layout). Mode files and local files follow the
   groups of `.env`.
8. **The user picks where secrets live** ([Secrets](#secrets)). Keep what the project has.
9. **A project's own file names and order stay.** Where they differ from this page, suggest a change ([Audit](#audit)).

## The layout

Offer this one where the project has none. A later file wins.

```text
.env                  committed   a default for every key, no secrets
.env.<mode>           committed   what one mode changes, no secrets
.env.local            ignored     this machine, every mode but test
.env.<mode>.local     ignored     this machine, one mode
```

- **It is the Next.js order, test rule included:** the loader skips `.env.local` when the mode is `test`. (why: a local file beats a mode file, so a personal dev database would reach the tests.)
  A test override for one machine goes in `.env.test.local`.
- **Who sets the mode:** mise sets `development` on a laptop, a task or CI sets `test`, the platform sets `production`.

Inside a file:

```sh
# Database
DATABASE_POOL_SIZE=5
DATABASE_STATEMENT_TIMEOUT_MS=3000

# HTTP server
LOG_LEVEL=info
REQUEST_TIMEOUT_MS=5000
```

## The app loads the files

A framework loads its own layers, so leave them to it. An app with no framework gets a loader that works as Next.js does (`@next/env`; Symfony's `Dotenv` and dotenv-flow do the same job), with
these changes: `APP_MODE` is the mode variable, and a missing `APP_MODE` means `production`, so a server that forgets the variable does not start in development mode. Use a library when the
language has one that loads layers; otherwise write the few lines at the start of the program.

mise sets the mode:

```toml
[env]
APP_MODE = { default = "development" }   # keeps a value set in the shell or CI

[tasks.test]
env.APP_MODE = "test"                    # enough here: the app selects the files
run = "go test ./..."
```

## mise loads the files

For an app that reads only its process environment, after the user said no to a loader in the app.

```toml
[env]
APP_MODE = { default = "development" }
_.file = [
  ".env",
  ".env.{{ env.APP_MODE }}",
  { path = ".env.local{% if env.APP_MODE == 'test' %}.skip{% endif %}", redact = true },   # no such file: not loaded in test
  { path = ".env.{{ env.APP_MODE }}.local", redact = true },
]

[tasks.test]
run = "APP_MODE=test mise x -- go test ./..."
```

- **A file beats the OS environment.** Dotenv libraries do the reverse. `FOO=x mise run dev` and a CI variable both lose to `.env`, and mise has no option to change that
  ([discussion](https://github.com/jdx/mise/discussions/9278)).
- **Write a key that CI or a person must override as `FOO=${FOO:-value}`.** Use the form only for a key with the same value in every mode: in an activated shell and inside a task, the value mise
  exported counts as set, so the key keeps the old mode's value.
- **The local files load with `redact = true`**, so task output shows their values as `[redacted]`. mise cannot redact a value that the app loads itself.
- **`APP_MODE` sits above `_.file`, and in no dotenv file.** `[env]` resolves in written order, and a value from a file would beat the one typed on the command line.
- **A key that mise exports stays out of the files** ([Where a key goes](#where-a-key-goes)), and any fnox secret too: mise refuses to grant a secret that a file also sets.
- **A task changes the mode with a nested `mise x`**, as above. A task's `env.APP_MODE` applies after `[env]` picked the files, so the task would get the name `test` with development values.
- **From the shell, prefix the command:** `APP_MODE=test mise run build`. `export APP_MODE=test` in an activated shell loads nothing new until you `cd` out and back in.
- **mise skips a missing file without a message.** The array needs no existence check, and a misspelled name loads nothing. `mise env --json-extended | jq 'map_values(.source)'` names the file each
  variable came from and prints no value; `mise set` prints the values too.
- **`${VAR}` reads the same file and the shell.** For a value from an earlier file, use `_.file = { path = [...], expand = true }`.
- **Production reads no file**, because mise is not in the image. The platform sets every value, and `.env.production` only serves a production build on a laptop or in CI. Advise against mise in
  the image, since every start then depends on it. If production must read the files anyway, the image sets `APP_MODE=production` itself.

## Secrets

- **Keep how the project handles its secrets**, as long as none sits in a committed file: the local files, a store's own CLI (e.g. `op run`), sops, fnox.
- **When a secret needs a home and the project has none, or the user wants a change, ask what the team uses:** the ignored local files, or a secret store (e.g. 1Password, Vault, a cloud secret
  manager). Unattended ([`SKILL.md`](../SKILL.md#unattended)): the local files, and a store stays an open call.
- **The local files alone are a complete answer.** `.env.local` (or `.env.<mode>.local`) needs no tool: git ignores it, the loader reads it, and mise redacts it when mise is the loader. A new
  secret gets a line with an empty value in `.env`, so the next person sees what to set, and the user puts the value in their `.env.local`. With mise as the loader, write the line as
  `KEY=${KEY:-}`: a plain `KEY=` replaces the variable that CI passes with an empty one.
- **A secret that only has to be random and local** (a session key, a cookie secret) is written by a `setup:*` task: a random value in `.env.local`, only while the key has none. (why: a fresh
  clone then runs after `mise run setup`, with no value to ask for.)
- **Where the local files already hold the secrets, the user brings up a store, never you.** The reply says where the value goes and stops there: no store, no fnox, no "if this becomes a problem". The
  user brings it up when they ask for a store, name the one they have, or name a problem with the local files (plaintext on disk, values shared by hand, every task sees every secret).
- **Then a store goes through fnox, run by mise** ([Secrets with fnox](#secrets-with-fnox)). The same route serves a team with no store that wants its secrets in the repo as ciphertext. Offer
  it, and add it only after a yes.
- **Production gets its secrets from the platform**, as OS variables. mise and fnox serve the laptop and CI.

## Secrets with fnox

mise runs [fnox](https://fnox.jdx.dev) itself: fnox is a project tool, a task names the secrets it needs, and nobody installs fnox by hand or wraps a command in `fnox exec`. The feature is
experimental.

```toml
min_version = "2026.10.4"        # older mise rejects `secrets` on a task

[tools]
fnox = "1"                       # mise runs it

[secrets.fnox]                   # after [env]

[tasks.dev]
secrets = ["STRIPE_KEY"]         # only this task gets it
run = "node src/server.js"

[settings]
experimental = true
```

- **fnox comes from `[tools]`** (`mise use fnox`). mise looks in the project's tools first, then on `PATH`, so a pin gives every contributor and CI the same fnox.
- **A task lists the secrets it needs.** Nothing else gets them: a dependency, a hook, a daemon, `mise env`, the activated shell and a plain `mise x` get none (dependency and `mise x` tested,
  the others docs).
- **A key is a secret or a mise env var.** One that `[env]` or a loaded `.env` file also sets fails the task.

`fnox.toml` is committed, and what it holds follows the user's answer:

- **A store the team has:** a provider for it and a reference per secret. Read the page of that store in the [providers](https://fnox.jdx.dev/providers/overview.html) docs first.
- **No store:** age, which keeps each secret in the repo as ciphertext, with no service to sign in to. Each person makes a key once and adds its public half to `recipients`
  ([key setup](https://fnox.jdx.dev/guide/quick-start.html)):

  ```toml
  default_provider = "age"

  [providers.age]
  type = "age"
  recipients = ["age1..."]         # public keys; each private key stays on its owner's machine

  [secrets]
  STRIPE_KEY = { provider = "age", value = "YWdl..." }   # ciphertext, written by `fnox set`
  ```

- **A `default = "..."` in `fnox.toml` is plaintext.** Use one to try the flow, and for nothing secret.

```sh
mise x -- fnox set STRIPE_KEY    # the user runs it and types the value
mise secrets ls                  # which task gets which key
mise run dev
```

### Grants

```toml
[tasks.dev]
secrets = ["STRIPE_KEY", "DATABASE_URL"]

[tasks.migrate]
env.DATABASE_URL = "postgres://app:{{ secrets.DB_PASSWORD }}@localhost/app"   # the task gets the URL and no DB_PASSWORD
run = "migrate up"
```

```sh
mise run --secrets STRIPE_KEY smoke             # one run of a task that does not list the key
mise x --secrets GH_TOKEN -- gh release list    # one command
```

- **Task output shows a granted value as `[redacted]`**, a value built from one too. `mise x` output prints it as it is, and so does a `raw` task (docs).
- **A secret that fnox resolves beats an OS variable of the same name.** One that fnox cannot resolve falls back to the OS variable, with a warning: `if_missing = "warn"` is the default, `ignore`
  drops the warning, `error` fails the task.

### One machine, one deployment

- **A personal override goes in `fnox.local.toml`.** Add that file to `.gitignore`.
- **A profile holds one deployment's secrets:** `[profiles.staging.secrets]` in `fnox.toml`, selected by `FNOX_PROFILE=staging`, or by `profile = "staging"` under `[secrets.fnox]` (a fixed name,
  mise refuses a template there). Keep it separate from the mode. (why: two production deployments share a mode but not a Stripe key, and a production build on a laptop must not pull production
  secrets.)

### CI

- **CI keeps the secrets it already passes as variables.** fnox cannot reach the store there, so the variable goes through; `FNOX_IF_MISSING=ignore` in the job drops the warning.
- **A CI that passes nothing gets one bootstrap credential** (an age key in `FNOX_AGE_KEY`, a service account token, or cloud OIDC) with `FNOX_IF_MISSING=error`
  ([fnox in CI](https://fnox.jdx.dev/guide/ci)).

### Without the experimental flag

A project that takes no experimental feature runs `fnox exec -- <cmd>` in the task. The command then gets every secret fnox resolves, the user's global fnox config included, and mise redacts none
of them.

## Audit

Every mise-fy audit ([`mise-fy.md`](mise-fy.md)) includes this one. Find how settings reach the app, then sort what you find:

- **Defects:** a secret in a committed file, a local file that git does not ignore, two loaders, and (with mise as the loader) a key that a file sets and CI or the platform sets too.
- **Suggestions:** a layout or order that differs from this page, a mode per deployment, mise as the loader where the app could load.

Then act:

- **Talk to the user before you rework how `.env` files load:** the layout, the loader, the first commit of `.env`, a secret store. Bring the findings and what each change does, and apply what
  they approve. A change to app code always needs a yes.
- **Fix a small thing that is easy to undo** without a question, e.g. a missing ignore line.
- **Unattended** ([`SKILL.md`](../SKILL.md#unattended)): fix each defect with the smallest change, apply the small fixes, and report each suggestion as an open call. A secret leaves the committed
  file also when the app's loader must learn to read `.env.local` for it.

## Notes & gotchas:

- **A mode switch keeps values of the old mode.** With two loaders, mise exported them and the app's loader let the OS environment win; `mise env --json | jq 'keys'` lists the key. Fix: one loader.
  With mise as the only loader, the key is either missing from `.env`, so nothing resets it, or written as `${KEY:-value}` although its value differs by mode.
- **`MISE_ENV` selects mise config files** (`mise.<env>.toml`), and only mise reads it. A task cannot switch it for itself, and `mise.toml` cannot set it, so the mode stays `APP_MODE` or the
  framework's variable.

## On failure

- **`mise secrets is experimental`** -> `experimental = true` under `[settings]`.
- **`cannot grant secrets … fnox not found`** -> `mise use fnox`.
- **`X is both a secret and a mise env var`** -> remove the key from `[env]` and from the `.env` files that mise loads.
- **`mise secrets ls` lists a key the project does not define** -> it comes from the user's global fnox config.
- **A project that still loads secrets with `_.fnox-env`** -> that plugin is deprecated (docs): replace it with `[secrets.fnox]` and a `secrets` list on each task.

## Docs:

- [`_.file`](https://mise.jdx.dev/environments/#env-file)
- [mise secrets with fnox](https://mise.jdx.dev/environments/secrets/fnox.html)
- [fnox](https://fnox.jdx.dev), [fnox with mise](https://fnox.jdx.dev/guide/mise-integration.html)
