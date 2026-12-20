# Mise-fy an existing project

Convert toward the target in [`reference-setup-and-patterns.md`](reference-setup-and-patterns.md) and [`assets/mise.toml`](../assets/mise.toml). Lay down every top-level section even where a
project has little for it yet, so extending the pattern is the easy path. Make the project portable: never work around a problem in the user's global config. Copied assets must not mention this
skill.

## 1. Inventory

- **How the project runs:** the development/contributing parts of README, AGENTS.md, CLAUDE.md, and what they reference.
- **Tools:** install docs, `.tool-versions`, `.nvmrc`/`.node-version`, `.python-version`, `.ruby-version`, `Brewfile`; the versions in use; whether it needs Docker or Podman, and whether that
  is installed. Flag tools not everyone needs and place them by [the lazy order](tools.md#lazy-install-for-uncommon-tools).
- **Lockfile platforms:** default macOS arm64 + Linux. Interactive: ask about Windows (`windows-x64`) or Alpine (`linux-x64-musl`) contributors, runners or images. Autonomous: keep the default and
  say so.
- **Tasks:** Makefile, package.json scripts, CI steps, README commands. A watch loop (`nodemon`, `--watch`, `cargo watch`) becomes `mise watch` + accurate `sources` ([`tasks.md`](tasks.md#watch)),
  or a daemon for a background server.
- **Services:** compose files, Procfiles, `docker run` lines, `DATABASE_URL`/`REDIS_URL` in `.env.example`, "start Postgres" steps: each service's version and how the app finds it.
- **Env and secrets:** per the [env audit](env-and-secrets.md#audit).
- **CI and hooks:** what runs today, and what to add ([`ci.md`](ci.md)).

## 2. Plan

Ask the user how open they are to a big-bang change versus a gradual one (mise beside the old managers for a while), and settle per area what converts and how. With no one to ask: gradual,
old managers kept, open decisions listed at the end. Suggest additions (hk, linters) where they fit. Services map per [`dev.md`](dev.md): an existing compose file stays as one compose daemon.

## 3. Convert

Per area, by the matching reference. Remove old managers only after the mise path is verified.

## 4. Verify

`mise lock`, `mise install`; `mise doctor` clean; `mise config explain` shows no unknown or deprecated key; every standard task green. **Fresh-clone smoke test:** clone into a temp dir and run
`MISE_LOCKED=1 mise install --include-lazy && mise run setup && mise run check`: green with no manual step, `git status` clean (every tool locked, setup didn't rewrite the lock). With services,
`mise run dev` there, and a second run changes nothing.

Trust: the first `mise run`/`install`/`exec` trusts a fresh clone, and linked worktrees share it. A bare repo has no main checkout: `mise trust --worktrees` (2026.11.15+) covers every worktree.

## 5. Document

README and AGENTS.md per [`docs.md`](docs.md).

## 6. Retrospective lint

Hooks gate only future commits, so the old tree ambushes the next person to touch it. Show the scope with `mise run check --all` (report only), then let the user choose: a subagent that triages,
commits the safe `--all --fix` output separately, fills the typos/betterleaks ignore configs with confirmed false positives and lists what needs a human; or a prompt the user runs themselves.
Never `--fix` blindly. PR checks (`--pr`) stay green meanwhile; for steps with a `diagnostic_format`, `hk check --all --update-baseline` (hk 2.18.0+) can record existing debt so `--all` sweeps
stay green and fail only on new findings (otherwise `--all` stays red until the debt is gone).

## Audit checklist

- [ ] Every runtime in `[tools]`, pinned by policy; old version files gone (once verified); lazy tools placed
- [ ] `mise.lock` and its sidecars committed, current revision, `lockfile_platforms` set, `mise-lock` gate in hk
- [ ] Prerequisites as `[doctor.checks]`, run first by setup
- [ ] `[env]` replaces `.envrc` and exports; shell `${VAR:-default}` fallbacks become `{ default = … }`; secrets redacted; `.env` files pass the [env audit](env-and-secrets.md#audit)
- [ ] Tasks migrated; lanes respected (only a cached `deps` crosses); watchers replaced
- [ ] Services as `[daemons]` behind the `dev:*` tasks ([`dev.md`](dev.md))
- [ ] hk with a CI counterpart; `hk.pkl`, linter configs and the setup stamp under `.config/`
- [ ] Retrospective lint run or handed over
- [ ] CI on `jdx/mise-action`, same tasks; auto-fix variant decided ([`ci/github.md`](ci/github.md#optional-auto-fix-prs))
- [ ] `mise.local.toml` git-ignored; fresh-clone smoke test passes with no `mise trust` step
- [ ] README and AGENTS.md per [`docs.md`](docs.md)
