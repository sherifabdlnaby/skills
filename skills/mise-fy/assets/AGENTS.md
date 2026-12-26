# AGENTS.md

## Toolchain (mise)

This project uses [**mise**](https://mise.jdx.dev) to pin tools, expose tasks, run the local services, and wire git hooks. `mise.toml` is the source of truth. Don't install tools by hand or add
ad-hoc scripts; add a mise tool or task instead.

**Setup** (once, and per new worktree): `mise run setup`. The first one on a machine turns on the HTTPS names of the local services; it asks for no password. `mise run dev` stops and names
`mise run setup` when the setup is missing or stale: run it, never work around it. In a new worktree, setup also copies the git-ignored files that `.worktreeinclude` names from the main checkout.

**Run via mise.** The git hooks run `mise run check` and the tests; run them by hand only outside the hooks. A few examples, not the full list:

```sh
mise run check          # all linters/formatters/validators (alias: lint); add --fix to auto-fix
mise run test           # fast tests, no services; skips what already passed on the same files (test:all: the slow ones too)
mise run ci             # what CI runs on this branch: every check, then every kind of tests
mise run dev            # start the local services in the background (safe to run again)
mise tasks              # discover every task
mise run <task> --help  # a task's flags
```

Prefer `mise run <task>` over calling the tool directly, so local, hooks, and CI stay in sync.

- **Don't pipe a check into `tail` or `head`:** the pipe hides its exit code, so a failed check looks green. For short output: `mise run --output summary check`.
- **Don't wait with `sleep`:** `mise run dev` returns when the services are ready.

## Local services (mise daemons)

- **`mise run dev`** starts the local stack in the background and prints its status and ports. It is safe to run again, and it is the repair command for a crashed or `errored` service. In a new
  worktree, `mise run setup`, then `mise run dev`, bring up that checkout's own stack. It leaves a running service as it is: after a change in `mise.toml`, `mise run dev:down [name]`, then
  `mise run dev [name]`, apply it.
- **Connect through env**, never a port or an address in code: `DATABASE_URL`, `PG*`, `REDIS_URL`, and each service's address, `<NAME>_URL`, come from mise (the shell, tasks, `mise x`). No `.env` file
  sets them. In a shell with no mise activation (an agent's shell), run a command as `mise x -- <command>` to give it these variables. Every checkout has its own names, ports and data: read a port
  from env, since a worktree's port is not at a fixed distance from the main checkout's.
- **Each HTTP service has an address**, `https://<service>.[<worktree>.]<label>.localhost:8443`, with the `label` of `mise.toml`. `mise daemons urls` prints them, and a request to
  a stopped service starts it. `mise x -- pitchfork list` shows the services of every repo on this machine.
- **The services outlive your shell.** See them with `mise run dev:status`, read `mise run dev:logs <name> -n 50`, and stop them with `mise run dev:down`. `mise run --yes dev:reset <name>` deletes a
  service's data with nobody to ask.
- **Schema changes** are a new migration file. `mise run dev` applies it (through `dev:setup`) before the services start. Start the stack through `mise run dev`, not `mise daemons start`, which
  skips that setup.
- **Adding a service** is one `[daemons.<name>]` block in `mise.toml`: a preset when mise has one, else the plain process (`exec`, `watch`). An HTTP service listens on `$PORT` with
  `port = { expect = [<n>], bump = true }`; a service with no HTTP takes the next free port in the project's block (its well-known port when another repo calls it) with `stride = 10`, and
  `proxy = false`. A ready and a health check; `retry = 3`; `depends` on what it cannot start without. The `dev:*` tasks and their completion pick it up with no change.

## Git hooks (hk)

Commits run [hk](https://hk.jdx.dev) commit gates on staged files, and a push runs every gate on the whole branch (`mise run check --pr`, as CI does) and the tests. Leave lint and full test runs to
the hooks. Fix a failed commit with `mise run check --fix`, and a failed push with `mise run check --fix --pr`. Don't disable steps to push a commit through; `git commit --no-verify` skips hooks for a
WIP commit the user asked for.

**A new lint step** is a commit gate only when it is quick on a few staged files and often finds something. Else it is a push gate, or a CI gate when it needs the network or minutes (`ciGates` in
`.config/hk.pkl`; `mise run check --ci` runs them here). `HK_TIMING_JSON=<file> mise run check` writes the time of each step.

## Extending the setup

Changing tools, tasks, env, mise hooks, or pre-commit hooks? This is where things live:

- **`mise.toml`**: the source of truth for `[tools]`, `[tasks]`, `[daemons]`, `[env]`/`[vars]`, `[settings]`, and `[hooks]`.
- **`mise.lock`**: resolved versions plus checksums, the services' binaries included. Commit it; regenerate with `mise lock` after a `[tools]` or service version change (the commit hook fails until
  you do).
- **`.config/mise/`**: project-local state, like the gitignored setup stamp that `setup`, the `enter` hook and `mise run doctor` read. `.config/mise/tasks/shared.toml` holds tasks shared with
  other repos (`mise.toml` links to it): do not edit it. A new task, or a check that `mise run dev` must pass first (`doctor:<name>`), goes in `mise.toml`.
- **`.config/hk.pkl`**: the pre-commit and `check` pipeline (linters and formatters, in Pkl). Add or edit a lint step here; linter configs live beside it in `.config/`.
