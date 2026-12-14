# Project docs (README & AGENTS.md)

mise-fy-ing or auditing a project isn't finished until the docs teach a **human** and an **agent** how to install mise, set the project up, drive it, and (for agents) extend it. Two audiences, two
files:

- **README.md**: onboard a human. Refer to [assets/README.md](../assets/README.md) for inspiration.
- **AGENTS.md / CLAUDE.md** -> onboard an agent. Refer to [assets/AGENTS.md](../assets/AGENTS.md) for inspiration.

## Rules and best practices:

- **Teach discovery, don't enumerate everything.** Show one or two examples (`mise run check`, `mise run test`) and point at the discovery path: `mise tasks` lists all, `mise run <task> --help` shows
  a task's flags.
- **Point at the source of truth.** Tools/tasks/env live in `mise.toml`. Docs teach how to *read and run* it, they don't duplicate it.
- **Concise and dense.** One short section should make a contributor productive. No tour.
- **Examples should be the examples expected to be run the most**.
- **Only mention hk if the repo uses it.**
- **Declare external prerequisites mise can't install.** If the project
  needs a daemon/service outside mise's scope (a running Docker engine, a
  k8s cluster, a database the project doesn't run as a mise daemon; see [`tools.md`](tools.md)), say so up
  front: what to install, and point at `mise doctor project` to confirm it's
  running (each prerequisite is a `[doctor.checks]` probe). mise sets up the
  toolchain; these are the things `mise run setup` can't.

## Notes & gotchas:

1. If the Repo have a different structure to expose these information, and it's clean, then use it.

## README.md (humans)

Cover, in order (mirror [assets/README.md](../assets/README.md)):

1. **Declare mise as dependency**, in a collapsible section show install steps (brew preferred), and then link to install steps. Guide user to also activate and confirm with doctor.
2. **Prerequisites mise can't install** (only if any); external daemons/services like a Docker engine or DB server: what to install, and `mise doctor project` to confirm it's up. Skip the section
   entirely when there are none.
3. **Set up the project**; `mise run setup`, and whatever get the user running.
4. **Run it locally** (only with `[daemons]`): `mise run dev` and what it starts; that it is safe to run again and outlives the terminal; the `dev:*` table; the address of each service and connection
   through env; many checkouts at once (own names and data, `mise run setup` then `mise run dev` in a new worktree, `dev:down` before removing one and `mise daemons prune` after); debugging the
   running service, with the debugger flag of the repo's runtime and what else the flag reaches.
5. **Everyday commands**; a tiny list with `check`/`lint` and `test`, and `mise tasks` to find the rest.
6. **Git hooks** (hk if exists): Give a quick intro that the repo has it, where to find it, how to run locally (e.g mise run check) for example.

## AGENTS.md / CLAUDE.md (agents)

Everything the README covers, plus how to *work in* and *extend* the setup. Keep it to one dense block (reference [assets/AGENTS.md](../assets/AGENTS.md)):

- **Setup**: `mise run setup`. Tools/tasks/env all come from `mise.toml`. Never install a tool by hand or add an ad-hoc script; add a mise tool/task instead.
- **Run via mise**: `mise run check` and `mise run test` when you need a run outside the hooks; discover with `mise tasks`, inspect flags with `mise run <task> --help`.
- **Hooks** (hk only): commits run the commit gates through `hk`, pushes run the push gates and the tests, and CI runs the gates as `check`, so a green commit is not yet a
  green CI. Fix with `mise run check --fix`; don't disable steps to get a commit through. State that setup installs them and where they land: on Git 2.54+ that's git *config*, so an empty
  `.git/hooks/` doesn't mean no hooks.
- **How to run a specific hk step**: Agent needs to learn to use --step or --skip-step flags for mise run check when they need shorter feedback loop.
- **Local services** (only with `[daemons]`): `mise run dev` before running the app or the tests that need services, and it is the repair command; each service's address and connection through env,
  never a port or an address in code; the services outlive the shell (`dev:status`, `dev:logs <name> -n 50`, `dev:down`); how schema changes land; adding a service is one `[daemons.<name>]` block
  (rules in [`dev.md`](dev.md)), and the `dev:*` tasks need no change.
- **Extending the setup**: Refer the agent where to find tasks, add them, and how to extend hooks.

## Audit checklist

- [ ] README: install mise, activate + `mise doctor`, `mise run setup`, everyday commands.
- [ ] External prerequisites (Docker engine, a DB server outside `[daemons]`, etc.) declared in README/AGENTS when the project depends on them, not stuffed into `[tools]`.
- [ ] With `[daemons]`: README "Run it locally" and AGENTS "Local services" sections.
- [ ] AGENTS.md / CLAUDE.md: setup, run-via-mise + discovery, hk (if used), how to extend (where tools, tasks, and hooks live).
- [ ] Examples not enumerations; `mise tasks` taught as the discovery path.
- [ ] hk mentioned only when the repo actually uses it.
