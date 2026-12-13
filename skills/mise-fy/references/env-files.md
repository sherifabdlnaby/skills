# Env files

Covers: safety, rules, the layout, the app as the loader, mise as the loader, secrets, audit, gotchas.

For a project with more than one `.env` file: which files exist, the order they load in, what loads them, and where secrets go. A **mode** is the name that picks the files and how the app behaves:
`development`, `test` or `production`. Frameworks call it `NODE_ENV`, `RAILS_ENV` or `APP_ENV`; an app with no such variable gets `APP_MODE`. The `[env]` keys used here (`_.file`, `default`,
`redact`) are in [`env.md`](env.md). Verified on mise 2026.12.6 and fnox 1.52.0.

## Safety

- **Treat an existing `.env` as full of secrets.** Before a project commits `.env` for the first time, rename the current file to `.env.local`, then write the committed `.env` from the key names,
  with values that are safe to publish.
- **Read an env file through a parser, and print key names only.** A value can span lines (a PEM key, a JSON blob), so `cut`, `grep` or `head` on the file prints part of a secret.
  `MISE_ENV_FILE=<file> mise env --json | jq -r 'keys[]'` lists the keys of one file and prints no value.
- **Each contributor renames their own `.env` to `.env.local` before they pull that change.** `git pull` replaces an ignored `.env` without a warning, and their values are gone. Say it in the PR
  and the README.
- **Ignore the local files in the same commit:** `.env.local` and `.env.*.local`. Remove a blanket `.env` or `.env*` ignore line, or the committed files never reach the repo.
- **Keep secrets out of committed files**, also as a default or in a comment. A secret that is already in a committed file has leaked: a move leaves it in the history, so tell the user to rotate
  it.

## Rules and best practices:

1. **One loader per project.** Either the app loads the files or mise does. With both, mise exports the development values, the app's loader lets the OS environment win, and a switch to `test`
   still runs on development values.
2. **An app that already loads its files keeps doing so**, with its file names, its order and its mode variable. mise then only sets the mode. `APP_MODE` is for an app that has no mode variable
   of its own.
3. **An app that loads nothing: ask who should.** Offer the app first ([The app loads the files](#the-app-loads-the-files)); that changes app code, so it needs a yes. mise is the second choice
   ([mise loads the files](#mise-loads-the-files)), and the user hears its costs first: a file then beats the OS environment, and production reads no file.
4. **The OS environment beats every file.** mise breaks this for `_.file`, and for a secret that fnox resolves; each section says how.
5. **A mode says how the app behaves. Where it runs is a deployment.** Staging and every production deployment run `production`, and what differs between them comes from the platform's
   environment and secret store. (why: a mode per deployment needs a file per deployment, and the files drift.) A team that needs another mode adds its name and its file.
6. **Commit `.env`, with a line for every key the files set.** Mode files and local files only override it, so `.env` lists the app's settings and a mode switch resets every key. Values may use
   `${VAR}` and `${VAR:-default}`. Leave `$(command)` out: mise keeps it literal, and other loaders run it.
7. **Group the keys, and sort them by name inside each group.** A one-line comment above each group says what it is for, as in [The layout](#the-layout). Mode files and local files follow the
   groups of `.env`.
8. **The user picks where secrets live** ([Secrets](#secrets)). Keep what the project has. fnox is an offer.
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
DATABASE_URL=postgres://localhost/app_dev

# HTTP server
HOST=localhost
PORT=3000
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
- **Keys that mise already exports stay out of the files:** the dev stack's connection env (`DATABASE_URL`, `<NAME>_PORT`, see [`dev.md`](dev.md)) and any fnox secret. A file value replaces the
  worktree's own port, and mise refuses to grant a secret that a file also sets.
- **A task changes the mode with a nested `mise x`**, as above. A task's `env.APP_MODE` applies after `[env]` picked the files, so the task would get the name `test` with development values.
- **From the shell, prefix the command:** `APP_MODE=test mise run build`. `export APP_MODE=test` in an activated shell loads nothing new until you `cd` out and back in.
- **mise skips a missing file without a message.** The array needs no existence check, and a misspelled name loads nothing. `mise env --json-extended | jq 'map_values(.source)'` names the file each
  variable came from and prints no value; `mise set` prints the values too.
- **`${VAR}` reads the same file and the shell.** For a value from an earlier file, use `_.file = { path = [...], expand = true }`.
- **Production reads no file**, because mise is not in the image. The platform sets every value, and `.env.production` only serves a production build on a laptop or in CI. Advise against mise in
  the image, since every start then depends on it. If production must read the files anyway, the image sets `APP_MODE=production` itself.

## Secrets

- **Keep how the project handles its secrets**, as long as none sits in a committed file.
- **With nothing in place, secrets go in the ignored local files:** `.env.local`, or `.env.<mode>.local`. That needs no tool.
- **fnox is optional. Offer it, and add it only after the user says yes.** It suits a team that wants its secrets in a store (1Password, a cloud secret manager, age) and out of every local file.
  Unattended, it stays an open call.
- **Production gets its secrets from the platform**, as OS variables. mise and fnox serve the laptop and CI.

### With fnox

The committed `fnox.toml` holds a reference to the store, or ciphertext ([providers](https://fnox.jdx.dev/providers/overview.html)). mise grants each secret to the tasks that list it:

```toml
[tools]
fnox = "1"

[secrets.fnox]               # after [env]

[tasks.dev]
secrets = ["STRIPE_KEY"]     # only this task gets it
run = "node src/server.js"

[settings]
experimental = true
```

- **Only a task that lists the key gets it**, or `mise x --secrets KEY -- cmd`. The shell, `mise env` and hooks never see it, and task output shows `[redacted]`. `mise secrets ls` shows which
  task gets which key.
- **A secret that fnox resolves beats an OS variable of the same name.** A personal override goes in `fnox.local.toml`; add that file to `.gitignore`.
- **A secret that fnox cannot resolve falls back to the OS variable**, with a warning: `if_missing = "warn"` is the default, `ignore` drops the warning, `error` fails the task. A `default` in
  `fnox.toml` does something else: it beats the OS variable.
- **A key is a secret or a mise env var.** One that `[env]` or a loaded file also sets fails the task: `X is both a secret and a mise env var`.
- **The fnox profile selects one deployment's secrets:** `FNOX_PROFILE=staging` reads `[profiles.staging.secrets]`. Keep it separate from the mode. (why: two production deployments share a mode
  but not a Stripe key, and a production build on a laptop must not pull production secrets.)
- **It needs mise 2026.10.4 or later:** raise `min_version` to match.
- **A project that takes no experimental feature** runs `fnox exec -- <cmd>` in the task. The command then gets every secret fnox resolves, the user's global fnox config included, and mise
  redacts none of them.
- **CI keeps the secrets it already passes as variables.** fnox cannot reach the store there, so the variable goes through; `FNOX_IF_MISSING=ignore` in the job drops the warning. A CI that passes
  nothing gets one bootstrap credential (an age key in `FNOX_AGE_KEY`, a service account token, or cloud OIDC) with `FNOX_IF_MISSING=error` ([fnox in CI](https://fnox.jdx.dev/guide/ci)).

## Audit

Every mise-fy audit ([`mise-fy.md`](mise-fy.md)) includes this one. Find how settings reach the app, then sort what you find:

- **Defects:** a secret in a committed file, a local file that git does not ignore, two loaders, and (with mise as the loader) a key that a file sets and CI or the platform sets too.
- **Suggestions:** a layout or order that differs from this page, a mode per deployment, mise as the loader where the app could load.

Then act:

- **Talk to the user before you rework how `.env` files load:** the layout, the loader, the first commit of `.env`, a secret store. Bring the findings and what each change does, and apply what
  they approve. A change to app code always needs a yes.
- **Fix a small thing that is easy to undo** without a question, e.g. a missing ignore line.
- **Unattended** ([`SKILL.md`](../SKILL.md#unattended)): leave the env setup as it is, apply the small fixes, and report the rework as an open call.

## Notes & gotchas:

- **A mode switch keeps values of the old mode.** With two loaders, mise exported them and the app's loader let the OS environment win; `mise env --json | jq 'keys'` lists the key. Fix: one loader.
  With mise as the only loader, the key is either missing from `.env`, so nothing resets it, or written as `${KEY:-value}` although its value differs by mode.
- **`MISE_ENV` selects mise config files** (`mise.<env>.toml`), and only mise reads it. A task cannot switch it for itself, and `mise.toml` cannot set it, so the mode stays `APP_MODE` or the
  framework's variable.

## Docs:

- [`_.file`](https://mise.jdx.dev/environments/#env-file)
- [mise secrets with fnox](https://mise.jdx.dev/environments/secrets/fnox.html)
- [fnox](https://fnox.jdx.dev), [fnox with mise](https://fnox.jdx.dev/guide/mise-integration.html)
