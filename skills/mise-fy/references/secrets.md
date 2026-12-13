# Secrets

Covers: safety, rules, the first secret, grants, one machine or one deployment, CI and production, without the experimental flag, on failure.

Where a project's secrets live and how a task gets one. mise runs [fnox](https://fnox.jdx.dev) itself: fnox is a project tool, a task names the secrets it needs, and nobody installs fnox by hand or
wraps a command in `fnox exec`. The feature is experimental. Verified on mise 2026.12.6 and fnox 1.52.0; a line marked (docs) comes from the docs and did not run here.

## Safety

- **fnox is optional. Offer it, and add it only after the user says yes.** Unattended, it stays an open call. A project with no secret store keeps its secrets in the ignored local env files
  ([`env-files.md`](env-files.md#secrets)).
- **The user types the value.** Give them `mise x -- fnox set <KEY>`: it prompts without echo (docs). A value on a command line lands in the shell history and in your context.
- **`fnox.toml` is committed, so it holds references and ciphertext.** A `default = "..."` there is plaintext; use one to try the flow, and for nothing secret.
- **Look at secrets with `mise secrets ls`.** It prints names and grants. `fnox get`, `fnox export`, `fnox env` and `mise x --secrets … -- printenv` print values.

## Rules and best practices:

1. **fnox comes from `[tools]`** (`mise use fnox`). mise looks in the project's tools first, then on `PATH`, so a pin gives every contributor and CI the same fnox.
2. **A task lists the secrets it needs.** Nothing else gets them: a dependency, a hook, a daemon, `mise env`, the activated shell and a plain `mise x` get none (dependency and `mise x` tested,
   the others docs).
3. **A key is a secret or a mise env var.** One that `[env]` or a loaded `.env` file also sets fails the task.
4. **Production gets its secrets from the platform**, as OS variables. mise and fnox serve the laptop and CI.

## The first secret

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

```toml
# fnox.toml
default_provider = "age"

[providers.age]
type = "age"
recipients = ["age1..."]         # public keys; each private key stays on its owner's machine

[secrets]
STRIPE_KEY = { provider = "age", value = "YWdl..." }   # ciphertext, written by `fnox set`
```

```sh
mise x -- fnox set STRIPE_KEY    # the user runs it and types the value
mise secrets ls                  # which task gets which key
mise run dev
```

- **age keeps the secrets in the repo as ciphertext**, with no service to sign in to. Each person makes a key once and adds its public half to `recipients`
  ([key setup](https://fnox.jdx.dev/guide/quick-start.html)).
- **A team with a secret store points at it** in place of age, and `fnox.toml` then holds a reference (docs; [providers](https://fnox.jdx.dev/providers/overview.html)):

  ```toml
  [providers.op]
  type = "1password"
  vault = "Engineering"

  [secrets]
  DATABASE_URL = { provider = "op", value = "Database/url" }
  ```

## Grants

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

## One machine, one deployment

- **A personal override goes in `fnox.local.toml`.** Add that file to `.gitignore`.
- **A profile holds one deployment's secrets:** `[profiles.staging.secrets]` in `fnox.toml`, selected by `FNOX_PROFILE=staging`, or by `profile = "staging"` under `[secrets.fnox]` (a fixed name,
  mise refuses a template there). Keep it separate from the mode of [`env-files.md`](env-files.md). (why: two production deployments share a mode but not a Stripe key, and a production build on a
  laptop must not pull production secrets.)

## CI and production

- **CI keeps the secrets it already passes as variables.** fnox cannot reach the store there, so the variable goes through; `FNOX_IF_MISSING=ignore` in the job drops the warning.
- **A CI that passes nothing gets one bootstrap credential** (an age key in `FNOX_AGE_KEY`, a service account token, or cloud OIDC) with `FNOX_IF_MISSING=error`
  ([fnox in CI](https://fnox.jdx.dev/guide/ci)).

## Without the experimental flag

A project that takes no experimental feature runs `fnox exec -- <cmd>` in the task. The command then gets every secret fnox resolves, the user's global fnox config included, and mise redacts none
of them.

## On failure

- **`mise secrets is experimental`** -> `experimental = true` under `[settings]`.
- **`cannot grant secrets … fnox not found`** -> `mise use fnox`.
- **`X is both a secret and a mise env var`** -> remove the key from `[env]` and from the `.env` files that mise loads.
- **`mise secrets ls` lists a key the project does not define** -> it comes from the user's global fnox config.
- **A project that still loads secrets with `_.fnox-env`** -> that plugin is deprecated (docs): replace it with `[secrets.fnox]` and a `secrets` list on each task.

## Docs:

- [mise secrets with fnox](https://mise.jdx.dev/environments/secrets/fnox.html)
- [fnox](https://fnox.jdx.dev), [fnox with mise](https://fnox.jdx.dev/guide/mise-integration.html)
