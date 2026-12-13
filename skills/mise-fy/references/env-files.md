# Env files and app mode

Covers: safety, rules, the layout, the app as the loader, mise as the loader, secrets, audit, gotchas, checklist.

How a project layers `.env` files by an app mode, who loads them, and where secrets live. The `[env]` keys used here (`_.file`, `default`, `redact`) are in [`env.md`](env.md). Verified on mise
2026.12.6 and fnox 1.52.0.

## Safety

- **An existing `.env` holds secrets until proven otherwise.** Before a project starts to commit `.env`: rename the current file to `.env.local`, then write the committed `.env` from the key names,
  with non-secret values.
- **Each contributor renames their `.env` to `.env.local` before they pull that change.** Say it in the PR and the README. (why: `git pull` replaces an ignored `.env` without a warning, and their
  values are gone.)
- **Ignore the local files in the same commit:** `.env.local`, `.env.*.local`, `fnox.local.toml`. Remove a blanket `.env` or `.env*` ignore line, or the committed files never reach the repo.
- **A secret never goes in a committed file**, as a default or commented out. Its committed home is a reference in `fnox.toml` (see [Secrets](#secrets)). A secret in a committed file has leaked: a
  move does not take it out of the history, so tell the user to rotate it.

## Rules and best practices:

1. **One loader per project: the app, or mise. Never both.** (why: mise exports the development values, the app's loader lets the OS environment win, and a switch to `test` keeps development
   values.)
2. **An app that has a loader keeps it**, with its file names, its order and its selector (`NODE_ENV`, `RAILS_ENV`, `APP_ENV`). mise sets the mode and delivers the secrets, and nothing else. Do not
   add `APP_MODE` next to a framework's selector.
3. **An app with no loader: ask before you pick one.** Offer the app as the loader first ([The app loads the files](#the-app-loads-the-files)); it changes app code, so it needs a yes. mise as the
   loader is the second choice ([mise loads the files](#mise-loads-the-files)): say that a file then beats the OS environment, and that production reads no file.
4. **The OS environment beats every file.** mise breaks this for `_.file` and for a granted fnox secret; their sections say how.
5. **A mode is how the app behaves, not where it runs:** `development`, `test`, `production`. Staging and every production deployment run `production`; what differs between them comes from the
   platform's environment and its secret store. (why: a mode per deployment needs a file per deployment, and the files drift.) A team that needs one more mode adds its name and its file.
6. **Commit `.env`, with a line for every key the files own.** Mode and local files only override. (why: `.env` is then the list of the app's settings, and a mode switch resets every key.)
   Values use `${VAR}` and `${VAR:-default}`, never `$(command)`: mise keeps it literal, and other loaders run it.
7. **Grant secrets per task, as fnox references** ([Secrets](#secrets)).
8. **An existing hierarchy stays.** A team with its own file names or order keeps them. What differs from this page is a suggestion, per [Audit](#audit).

## The layout

The one to offer where there is none. A later file wins.

```text
.env                  committed   a default for every key, no secrets
.env.<mode>           committed   what one mode changes, no secrets
.env.local            ignored     this machine, every mode but test
.env.<mode>.local     ignored     this machine, one mode
```

- **This is the Next.js order**, with its test rule: the loader skips `.env.local` when the mode is `test`. (why: a local file beats a mode file, so without the skip a personal dev database reaches
  the tests.) A test override for one machine goes in `.env.test.local`.
- **`APP_MODE` selects the mode.** mise sets `development` on a laptop; a task or CI sets `test`; the platform sets `production`.

## The app loads the files

A framework loads its own layers. For an app with no framework, give it a loader with this contract:

- **Load as Next.js does** (`@next/env`; Symfony's `Dotenv` and dotenv-flow do the same job), with these differences: the selector is `APP_MODE`, and a missing `APP_MODE` means `production`. (why: a
  server that forgets the variable must not start in development mode.)
- **Use the runtime's own library** when one loads layers; else a few lines of load code at the start of the program. Node -> [`runtimes/node.md`](runtimes/node.md#env-files).

mise then sets the mode only:

```toml
[env]
APP_MODE = { default = "development" }   # keeps a value set in the shell or CI

[tasks.test]
env.APP_MODE = "test"                    # enough here: the app selects the files
run = "go test ./..."
```

## mise loads the files

For an app that reads only its process environment, when the team said no to a loader in the app.

```toml
[env]
APP_MODE = { default = "development" }
_.file = [
  ".env",
  ".env.{{ env.APP_MODE }}",
  ".env.local{% if env.APP_MODE == 'test' %}.skip{% endif %}",   # no such file: not loaded in test
  ".env.{{ env.APP_MODE }}.local",
]

[tasks.test]
run = "APP_MODE=test mise x -- go test ./..."
```

- **A file beats the OS environment**, the opposite of every dotenv loader: `FOO=x mise run dev` and a CI variable both lose to `.env`. mise has no option for this
  ([discussion](https://github.com/jdx/mise/discussions/9278)).
- **Write a key that CI or a person must override as `FOO=${FOO:-value}`**, and only a key with the same value in every mode. (why: in an activated shell and inside a task, the value mise
  exported counts as set, so the key keeps the old mode's value.)
- **`APP_MODE` sits above `_.file`, and never inside a dotenv file.** `[env]` resolves in written order, and a value from a file would beat the one typed on the command line.
- **Keys that mise already exports stay out of every file:** the dev stack's connection env (`DATABASE_URL`, `<NAME>_PORT`, see [`dev.md`](dev.md)) and each fnox secret. (why: a file value replaces
  the worktree's own port, and mise refuses to grant a secret that a file also sets.)
- **A task changes the mode with a nested `mise x`**, as above. (why: a task's `env.APP_MODE` applies after `[env]` picked the files, so the task gets the name `test` with development values.)
- **From the shell, prefix the command:** `APP_MODE=test mise run build`. An `export APP_MODE=test` in an activated shell loads nothing new until you `cd` out and in.
- **mise skips a missing file without a message**, so the array needs no existence check, and a misspelled name loads nothing. `mise set` names the file each variable came from.
- **`${VAR}` reads the same file and the shell.** For a value from an earlier file, use `_.file = { path = [...], expand = true }`.
- **Production reads no file**, because mise is not in the image: the platform sets every value, and `.env.production` serves a production build on a laptop or in CI. Put mise in the image only when
  production must read the files, and advise against it (why: every start then depends on mise); such an image sets `APP_MODE=production` itself.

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
   - **A secret that fnox resolves beats an OS variable of the same name.** A personal override goes in `fnox.local.toml`, not in the shell.
   - **A secret that fnox cannot resolve falls back to the OS variable**, with a warning (`if_missing = "warn"`, the default; `ignore` drops the warning, `error` fails the task). A `default` in
     `fnox.toml` is not this fallback: it beats the OS variable.
   - **A key is a secret or a mise env var, never both.** A key that `[env]` or a loaded file also sets fails the task: `X is both a secret and a mise env var`.
   - **The fnox profile is the deployment's secret set, not the mode.** `FNOX_PROFILE=staging` selects `[profiles.staging.secrets]`; do not derive it from `APP_MODE`. (why: two production
     deployments share a mode and not a Stripe key, and a production build on a laptop must not pull production secrets.)
   - **It needs mise 2026.10.4 or later:** raise `min_version` to match.
2. **`fnox exec -- <cmd>` in the task's `run`**, for a project that takes no experimental feature. The command gets every secret fnox resolves, the user's global fnox config included, and mise
   does not know the values, so it redacts none.
3. **Plaintext in `.env.local` or `.env.<mode>.local`**, for a project with no secret store.

**In CI, use what the pipeline has.**

- **CI already passes the secret as a variable:** keep it. fnox cannot reach the store there, so the variable goes through; set `FNOX_IF_MISSING=ignore` in the job to drop the warning.
- **CI passes nothing yet:** give it one bootstrap credential (an age key in `FNOX_AGE_KEY`, a service account token, or cloud OIDC) and `FNOX_IF_MISSING=error`, so it resolves secrets as a laptop
  does ([fnox in CI](https://fnox.jdx.dev/guide/ci)).

**In production, the platform injects secrets** as OS variables. mise and fnox serve the laptop and CI.

## Audit

Every mise-fy audit ([`mise-fy.md`](mise-fy.md)) includes this one. Find how settings reach the app, then sort what you find:

- **Defects:** a secret in a committed file; a local file that git does not ignore; two loaders; with mise as the loader, a key that CI or the platform sets and a file sets too.
- **Suggestions:** a layout or order that differs from this page; a mode per deployment; plaintext local secrets with no secret store; mise as the loader where the app could load.

How to act on them:

- **A rework of how `.env` files load is a discussion with the user first:** the layout, the loader, the first commit of `.env`, the home of the secrets. Bring the findings and what each change
  does; apply what the user approves. A change to app code always needs a yes.
- **A small fix that is easy to undo needs no question**, e.g. a missing ignore line.
- **Unattended** ([`SKILL.md`](../SKILL.md#unattended)): the env setup stays as it is, the small fixes apply, and the rework is an open call in the final report.

## Notes & gotchas:

- **A mode switch keeps values of the old mode.** Two loaders: mise exported them, and the app's loader lets the OS environment win. Discriminator: `mise set` lists the key. Fix: one loader. With
  mise as the only loader, either the key is missing from `.env`, so nothing resets it (give it a line there), or the file writes it as `${KEY:-value}` (plain `KEY=value` for a key that differs by
  mode).
- **`MISE_ENV` is not the mode.** It selects mise config files (`mise.<env>.toml`), sets no variable for the app, and `mise.toml` cannot set it.

## Checklist

- [ ] One loader: the app's, or `_.file`, not both
- [ ] `.env` and the mode files are committed and hold no secret; `.env.local`, `.env.*.local` and `fnox.local.toml` are git-ignored
- [ ] Contributors were told to rename an old `.env` to `.env.local` before they pull
- [ ] An app with no loader: the user chose the loader
- [ ] Each secret has one home: a fnox reference granted to the tasks that need it, or a local file; CI gets it from a variable or a bootstrap credential
- [ ] With mise as the loader: no file sets a key that the dev stack, fnox, CI or the platform provides

## Docs:

- [`_.file`](https://mise.jdx.dev/environments/#env-file)
- [mise secrets with fnox](https://mise.jdx.dev/environments/secrets/fnox.html)
- [fnox](https://fnox.jdx.dev), [fnox with mise](https://fnox.jdx.dev/guide/mise-integration.html)
