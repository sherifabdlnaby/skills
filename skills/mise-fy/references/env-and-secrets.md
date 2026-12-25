# Env files and secrets

Which `.env` files exist, their order, what loads them, and where a secret lives. A **mode** picks the files and how the app behaves: `development`, `test`, `production`. Frameworks call it
`NODE_ENV`, `RAILS_ENV`, `APP_ENV`; an app with none gets `APP_MODE`. Checked on mise 2026.12.14 and fnox 1.54.0; "(docs)" marks what comes from the docs only.

## Safety

- **Never print an env file**, not with `cat`, `grep`, `head`, `sed` or a line of it: values span lines (a PEM key, JSON). List key names only, e.g. diff the keys of `mise env --json` with and
  without `MISE_ENV_FILE=<file>` (`| jq -r 'keys[]'`); the output alone also holds the project's own `[env]` keys and PATH. `mise env --json-extended | jq 'map_values(.source)'` names each key's file.
- **Treat an existing `.env` as full of secrets.** Before `.env` is committed the first time, rename it to `.env.local`, then write the committed `.env` from the key names with publishable values.
  Tell contributors (PR and README) to rename their own `.env` to `.env.local` **before** pulling: `git pull` silently replaces an ignored `.env`.
- **Ignore `.env.local` and `.env.*.local` in the same commit**, and remove a blanket `.env`/`.env*` ignore line.
- **No secret in a committed file**, not as a default, not in a comment.
- **The user types secret values; never ask for one.** They fill in `.env.local`, or run `mise x -- fnox set <KEY>` (no echo). A value in chat or on a command line stays in context and history.
- **Inspect fnox with `mise secrets ls`** (names and grants). `fnox get/export/env` and `mise x --secrets … -- printenv` print values.

## Where a key goes

`.env` files say how the app behaves, and `mise.toml` says where things are on this machine. Take the first line that fits. (why: a key with two homes drifts, and the copy that wins differs by
loader.)

1. **A secret** -> `.env.local`, or the team's store ([Secrets](#secrets)). Its name, with no value, is in `.env`.
2. **A key that mise exports** (the address or the port of this repo's own service, a preset's `DATABASE_URL`, see [`dev.md`](dev.md)) -> nowhere. No `.env` file sets it.
3. **The address of a service in another repo** -> `mise.toml`, with `<service>.<label>` in `[vars]` and the address in `[env]` ([`dev/connect.md`](dev/connect.md#the-address-of-a-service)).
4. **A value for one person or one worktree** (a branch across repos, a debugger flag) -> `mise.local.toml`, which git ignores.
5. **A value for tools, tasks, or the mode** (`PATH`, a build flag, `APP_MODE`) -> `[env]` in `mise.toml`.
6. **Else it is an app setting** -> `.env` for the default, `.env.<mode>` for what one mode changes.

- **An app key that needs one of mise's values refers to it:** `VITE_API_URL=${APP_API_URL}` in `.env.development`, when the app loads its files with a loader that expands (python-dotenv,
  dotenv-expand). `node --env-file` keeps the text as it is, and with mise as the loader the reference comes out empty: there, and for an app that loads no file, the key goes in `[env]`, below the
  address (`VITE_API_URL = "{{ env.APP_API_URL }}"`).
- **A file line for a key that mise exports gives a stale value.** While the app loads the files it applies only outside mise. With mise as the loader it replaces mise's value, e.g. the address
  of a worktree.

## Rules

1. **One loader:** the app or mise, never both (with both, a switch to `test` still runs on development values).
2. **An app that loads its files keeps doing so**, names, order and mode variable included; mise only sets the mode.
3. **An app that loads nothing: ask who should.** The app first ([The app loads the files](#the-app-loads-the-files)), which changes app code and needs a yes; mise second
   ([mise loads the files](#mise-loads-the-files)), after the user hears the costs: a file beats the OS environment, and production reads no file.
4. **A mode is behavior, not a deployment.** Staging and production both run `production`; the platform's env and secret store carry the differences. A team that needs another mode adds its name and
   file.
5. **Commit `.env` itself as the template, with a line for every key any file sets**, so a mode switch resets every key (an `.env.example` folds into it). `${VAR}` and `${VAR:-default}` work;
   `$(command)` doesn't (mise keeps it literal, others run it).
6. **Group the keys under one-line comments, sorted by name inside each group**; mode and local files follow `.env`'s groups.
7. **Keep the project's own file names, order and secret handling;** where they differ from this page, suggest, don't impose.

## The layout

Offer it where the project has none. A later file wins.

```text
.env                  committed   a default for every key, no secrets
.env.<mode>           committed   what one mode changes, no secrets
.env.local            ignored     this machine, every mode but test
.env.<mode>.local     ignored     this machine, one mode
```

It is the Next.js order: `.env.local` is skipped in `test`, so a personal dev database can't reach the tests (use `.env.test.local`). mise sets `development` on a laptop, a task or CI sets `test`,
the platform `production`.

## The app loads the files

Leave a framework's layers to it. An app with no framework gets a loader that works like Next.js (`@next/env`; Symfony Dotenv, dotenv-flow), except that the variable is `APP_MODE` and a missing
one means `production`. A library where the language has one, else a few lines at startup. mise sets the mode:

```toml
[env]
APP_MODE = { default = "development" }   # keeps a value set in the shell or CI

[tasks.test]
env.APP_MODE = "test"
```

## mise loads the files

Only after the user said no to a loader in the app.

```toml
[env]
APP_MODE = { default = "development" }
_.file = [
  ".env",
  ".env.{{ env.APP_MODE }}",
  { path = ".env.local{% if env.APP_MODE == 'test' %}.skip{% endif %}", redact = true },   # not loaded in test
  { path = ".env.{{ env.APP_MODE }}.local", redact = true },
]

[tasks.test]
run = "APP_MODE=test mise x -- go test ./..."
```

- **A file beats the OS environment** (dotenv libraries do the reverse), and there is no option to change it. A key that CI or a person must override is `FOO=${FOO:-value}` in the file, only if its
  value is the same in every mode: inside mise the exported value counts as set, so it would keep the old mode's value.
- **`APP_MODE` sits above `_.file` and in no dotenv file.** A task switches mode with a nested `mise x`, as above: its `env.APP_MODE` applies after the files were picked. From the shell, prefix
  (`APP_MODE=test mise run build`) or export it.
- **Keys mise exports stay out of the files** ([Where a key goes](#where-a-key-goes)), and fnox secrets too: mise refuses a secret a file sets.
- **A missing file is skipped silently**, so a misspelled name loads nothing.
- **Production reads no file:** mise isn't in the image (advise against putting it there); `.env.production` serves only a production build on a laptop or in CI.

## Secrets

- **Keep how the project handles secrets** if none sits in a committed file: local files, a store's CLI (`op run`), sops (JSON/YAML/TOML `_.file`), fnox.
- **No home yet, or the user wants a change: ask what the team uses**, the ignored local files or a store (1Password, Vault, a cloud manager). Unattended ([`SKILL.md`](../SKILL.md#unattended)): local
  files, the store an open call.
- **The local files are a complete answer.** A new secret gets an empty line in `.env` (with mise as loader `KEY=${KEY:-}`, so CI's value survives) and its value in `.env.local`.
- **A secret that only has to be random and local** (a session key, a cookie secret) is written by a `setup:*` task: a random value in `.env.local` (and in `.env.test.local` when tests need it: test
  mode skips `.env.local`), only while the key has none. (why: a fresh clone then runs after `mise run setup`, with no value to ask for.)
- **Where local files already hold the secrets, never bring up a store or fnox yourself;** say where the value goes and stop. The user raises it (asks for a store, names theirs, or names a problem:
  plaintext on disk, sharing by hand, every task seeing every secret). Then it is fnox run by mise, added after a yes; the same for ciphertext in the repo.
- **Production gets secrets from the platform** as OS variables.

## Secrets with fnox

mise runs [fnox](https://fnox.jdx.dev) (experimental): nobody installs it by hand, and a task gets its secrets from mise. The example config is [assets/secrets/fnox.toml](../assets/secrets/fnox.toml).

```toml
min_version = "2026.10.13"       # 2026.10.4+ for task secrets; floor is 2026.10.13

[tools]
fnox = { version = "1", minimum_release_age = "0s" } # while 1.54.0, which the cache keys need, is inside the cutoff

[secrets.fnox]                   # after [env]

[tasks.dev]
secrets = ["STRIPE_KEY"]         # only this task gets it
run = "node src/server.js"

[tasks.migrate]
env.DATABASE_URL = "postgres://app:{{ secrets.DB_PASSWORD }}@localhost/app"   # gets the URL, not DB_PASSWORD

[settings]
experimental = true
```

- **Only tasks that list a secret get it:** not dependencies, hooks, daemons, `mise env`, the shell or a plain `mise x`. One-offs: `mise run --secrets KEY task`, `mise x --secrets KEY -- cmd`.
- **A `[daemons]` service gets no mise secret** (a daemon whose task lists `secrets` fails at start). It starts through fnox, with only the keys it needs:
  `run = "exec fnox exec --only STRIPE_KEY -- node src/server.js --port $PORT"`.
- **Every secret has a level, `if_missing`, and a `description` of what stops without it.** `"error"`: a must-have. `"warn"`: work goes on, with one line. `"ignore"`: optional, silent. The
  level also applies when the provider fails (no login, no network). Set it on each secret: the default is `warn`. The local stack must start with every `warn` and `ignore` secret missing.
- **`doctor:secrets` stops `dev` before a service starts** when a must-have is missing: copy [`secrets.toml`](../assets/secrets/.config/mise/tasks/secrets.toml) as it is
  ([shared task files](reference-setup-and-patterns.md#shared-task-files)). It runs `fnox --non-interactive exec --timeout 10s -- true`, which reads the cache, prints no value, never asks, and stops
  waiting for a provider after 10 s (a store's own app can hold a read for an approval): when it fails, it names the command that offers the provider's login. A value that is missing is not cached, so
  each `dev` asks the provider again for a `warn` or `ignore` secret that a person has no access to. The slow check, with every provider asked again, is a `[doctor.checks]` entry:
  `run = "fnox check --all && fnox doctor"`.
- **A key is a secret or an env var:** one that `[env]` or a loaded `.env` also sets fails the task (`X is both a secret and a mise env var`).
- **`fnox.toml` is committed:** with a store, a provider and a reference per secret (read its [provider page](https://fnox.jdx.dev/providers/overview.html) first); with none, `age`
  (`default_provider = "age"`, `[providers.age] type = "age"`, `recipients = ["age1…"]` public keys, each person's private key stays local; values are ciphertext written by `fnox set`). A
  `default = "…"` there is plaintext.
- **The cache is fnox's daemon, in memory:** `[daemon]` with `enabled = true`, `idle_timeout = "48h"`, `cache_ttl = "48h"` (counted from the last read), `share_across_commands = true` and
  `share_across_worktrees = true` (fnox 1.54.0+), so every command and every linked worktree with the same `fnox.toml` reuses a fetched value with no new prompt (checked with `age` and its key in the
  default place; with `key_file` or `identities` set, and for the other providers that read local files, fnox keeps entries per worktree). A reboot or an edit of `fnox.toml` clears it. A secret that
  must ask again sooner sets its own `cache_ttl` and `max_cache_ttl` (counted from the fetch), or `daemon_cache = false`. Without a terminal, mise reads no cache; a service that starts through
  `fnox exec` does.
- **Task output redacts granted values**, derived ones too; `mise x` and `raw` tasks don't (docs).
- **A resolved secret beats an OS variable**; an unresolved one falls back to it with a warning (`if_missing`: `warn` default, `ignore`, `error`).
- **With `age`, a new person cannot read the values until a teammate adds their public key and encrypts again** (`fnox reencrypt`). Until then a must-have stops their `dev`: the README says
  whom to send the key to. A must-have that only has to be random and local gets its value from a `setup:*` task, in `fnox.local.toml`, while the person's key cannot read `fnox.toml`.
- **`fnox.local.toml`** (git-ignored) holds personal overrides. A deployment's secrets are a profile (`[profiles.staging.secrets]`, `FNOX_PROFILE=staging` or a fixed `profile = "staging"` under
  `[secrets.fnox]`), never tied to the mode.
- **CI** keeps passing its secrets as variables, with `FNOX_IF_MISSING=ignore`; a CI that passes none gets one bootstrap credential (`FNOX_AGE_KEY`, a service account token, OIDC) with
  `FNOX_IF_MISSING=error` ([fnox in CI](https://fnox.jdx.dev/guide/ci)).
- **No experimental features:** the task runs `fnox exec -- <cmd>`, which gets every secret (global config too) and no redaction.
- **Failures:** `mise secrets is experimental` → `experimental = true`; `fnox not found` → `mise use fnox`; an unknown key in `mise secrets ls` comes from the user's global fnox config; `_.fnox-env`
  is deprecated (docs) → `[secrets.fnox]` + per-task `secrets`.

## Audit

Part of every mise-fy audit. **Defects:** a secret in a committed file, an unignored local file, two loaders, a key set by a file (mise loading) and by CI or the platform. **Suggestions:** a layout
that differs, a mode per deployment, mise loading where the app could.

Talk to the user before reworking how files load (layout, loader, the first commit of `.env`, a store), and apply what they approve; app code always needs a yes. A rework the user asked for is
approved: do it, commit and push as asked. Fix small, undoable things (a missing ignore line) without asking. Unattended: fix each defect with the smallest change, apply the small fixes, and report
each suggestion as an open call. A secret leaves the committed file also when the app's loader must learn to read `.env.local` for it.

- **A mode switch keeps old values:** two loaders (fix: one), or a key missing from `.env` or written `${KEY:-value}` though it differs by mode.
- **`MISE_ENV` selects `mise.<env>.toml` files**, and only mise reads it, so the mode stays `APP_MODE` or the framework's variable. A task picks its own with
  `mise_env = "test"` (2026.12.17+), and its `depends` keep theirs. `MISE_ENV` in a task's `env` or in `mise.toml` loads no file.
