# Env files and app mode

Covers: safety, the recommended layout, who loads the files, mise as the loader, secrets, gotchas, checklist.

How a project layers `.env` files by an app mode, who loads them, and where secrets live. The `[env]` keys used here (`_.file`, `default`, `redact`) are in [`env.md`](env.md). Verified on mise
2026.12.6 and fnox 1.52.0.

## Safety

- **An existing `.env` holds secrets until proven otherwise.** Before a project starts to commit `.env`: rename the current file to `.env.local`, then write the committed `.env` from the key names,
  with non-secret values.
- **Each contributor renames their `.env` to `.env.local` before they pull that change.** Say it in the PR and the README. (why: `git pull` replaces an ignored `.env` without a warning, and their
  values are gone.)
- **Ignore the local files in the same commit:** `.env.local`, `.env.*.local`, `fnox.local.toml`. Remove a blanket `.env` or `.env*` ignore line, or the committed files never reach the repo.
- **A secret never goes in a committed file**, as a default or commented out. Its committed home is a reference in `fnox.toml` (see [Secrets](#secrets)).

## The recommended layout

A project that already has a layout keeps it (see the last rule). This is the one to offer where there is none.

```text
.env                  committed   a default for every key, no secrets
.env.local            ignored     this machine, every mode
.env.<mode>           committed   what one mode changes, no secrets
.env.<mode>.local     ignored     this machine, one mode
```

- **A later file wins, and the real environment wins over every file.** (why: mode above local means a committed `.env.test` beats a personal `.env.local`, so a test run cannot reach the dev database
  a contributor points at.)
- **`APP_MODE` selects the mode:** `development` (the default), `test`, `production`. A framework that has its own selector (`NODE_ENV`, `RAILS_ENV`, `APP_ENV`) keeps it; when both must exist, derive
  one from the other (`NODE_ENV = "{{ env.APP_MODE }}"`).
- **A mode is how the app behaves, not where it runs.** Staging and every production region run `production`. What differs between deployments comes from the platform's real environment and the
  secret store, and mise is not part of that runtime. (why: a mode per deployment needs a file per deployment, and the files drift.) Any mode name selects its files, so a team that wants
  `.env.staging` needs no other change.
- **`.env` has a line for every key the files own.** Mode and local files only override. (why: `.env` is then the list of the app's settings, and a mode switch resets every key.)
- **Values use `${VAR}` and `${VAR:-default}` only.** No `$(command)`: mise keeps it literal, and other loaders run it.
- **An existing hierarchy stays.** A team with its own file names or order keeps them, written in one place: the loader's config, or the `_.file` array below.

## Who loads the files

One loader per project, picked in this order:

1. **The app loads them** (preferred): a framework with its own layers, or a dotenv library. Keep its order and its selector. mise sets the mode and nothing else. Per runtime: Node ->
   [`runtimes/node.md`](runtimes/node.md#env-files).
2. **mise loads them**, for an app that only reads its process environment. See [mise as the loader](#mise-as-the-loader).

**Never both.** (why: mise exports the development values, the app's loader lets the real environment win, and a switch to `test` keeps development values.)

```toml
[env]
APP_MODE = { default = "development" }   # keeps a value set in the shell or CI

[tasks.test]
env.APP_MODE = "test"                    # enough here: the app selects the files
run = "npm test"
```

## mise as the loader

```toml
[env]
APP_MODE = { default = "development" }
_.file = [
  ".env",
  ".env.local",
  ".env.{{ env.APP_MODE }}",
  ".env.{{ env.APP_MODE }}.local",
]

[tasks.test]
run = "APP_MODE=test mise x -- npm test"
```

- **`APP_MODE` sits above `_.file`, and never inside a dotenv file.** `[env]` resolves in written order, and a value from a file would beat the one typed on the command line.
- **File values replace the real environment**, the opposite of every dotenv loader: `FOO=x mise run dev` and a CI variable both lose to `.env`. Write a key that must take an override as
  `FOO=${FOO:-value}` in the file.
- **Keys that mise already exports stay out of every file:** the dev stack's connection env (`DATABASE_URL`, `<NAME>_PORT`, see [`dev.md`](dev.md)) and each fnox secret. (why: a file value replaces
  the worktree's own port, and mise refuses to grant a secret that a file also sets.)
- **A task changes the mode with a nested `mise x`**, as above. (why: a task's `env.APP_MODE` applies after `[env]` picked the files, so the task gets the name `test` with development values.)
- **From the shell, prefix the command:** `APP_MODE=test mise run build`. An `export APP_MODE=test` in an activated shell loads nothing new until you `cd` out and in.
- **mise skips a missing file without a message**, so the array needs no existence check, and a misspelled name loads nothing. `mise set` names the file each variable came from.
- **`${VAR}` reads the same file and the shell.** For a value from an earlier file, use `_.file = { path = [...], expand = true }`.

## Secrets

In order of preference:

1. **A fnox reference, granted per task.** The committed `fnox.toml` holds a reference to a secret store, or ciphertext ([providers](https://fnox.jdx.dev/providers/overview.html)).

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

   - **Only a task that lists the key gets it**, and `mise x --secrets KEY -- cmd`. It never reaches the shell, `mise env`, or a hook, and task output shows `[redacted]`. `mise secrets ls` shows
     which task gets which key.
   - **A granted secret beats a real environment variable of the same name.**
   - **A key is a secret or a mise env var, never both.** A key that `[env]` or a loaded file also sets fails the task: `X is both a secret and a mise env var`. A personal override goes in
     `fnox.local.toml`, not in `.env.local`.
   - **The fnox profile is the deployment's secret set, not the mode.** CI and deploy jobs set `FNOX_PROFILE`; do not derive it from `APP_MODE`.
   - **It needs mise 2026.10.4 or later:** raise `min_version` to match.
2. **`fnox exec -- <cmd>` in the task's `run`**, for a project that takes no experimental feature. The command gets every secret fnox resolves, the user's global fnox config included, and mise
   does not know the values, so it redacts none.
3. **Plaintext in `.env.local` or `.env.<mode>.local`**, for a project with no secret store.

## Notes & gotchas

- **A mode switch keeps values of the old mode.** Two loaders: mise exported them, and the app's loader lets the real environment win. Discriminator: `mise set` lists the key. Fix: one loader. With
  mise as the only loader, the key is missing from `.env`, so nothing resets it: give it a line there.
- **`MISE_ENV` is not the mode.** It selects mise config files (`mise.<env>.toml`), sets no variable for the app, and `mise.toml` cannot set it.
- **Other tools read `.env` on their own** (e.g. Docker Compose, for `${VAR}` in a compose file). They see that one file: no layers, no mode.

## Checklist

- [ ] One loader: the app's, or `_.file`, not both
- [ ] `.env` and the mode files are committed and hold no secret; `.env.local`, `.env.*.local` and `fnox.local.toml` are git-ignored
- [ ] Contributors were told to rename an old `.env` to `.env.local` before they pull
- [ ] Each secret has one home: a fnox reference granted to the tasks that need it, or a local file
- [ ] With mise as the loader: no file sets a key that the dev stack or fnox provides

## On failure

- **`mise secrets is experimental`** -> `experimental = true` under `[settings]`.
- **`cannot grant secrets`** -> the message names each key that `[env]` or a file also sets; remove it there.

## Docs:

- [`_.file`](https://mise.jdx.dev/environments/#env-file)
- [mise secrets with fnox](https://mise.jdx.dev/environments/secrets/fnox.html)
- [fnox](https://fnox.jdx.dev), [fnox with mise](https://fnox.jdx.dev/guide/mise-integration.html)
