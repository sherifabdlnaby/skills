# Project docs (README and AGENTS.md)

A mise-fy or audit isn't finished until the docs teach a **human** (README.md; see [assets/README.md](../assets/README.md)) and an **agent** (AGENTS.md; see
[assets/AGENTS.md](../assets/AGENTS.md)) to install mise, set the project up, run it, and (agents) extend it. If the repo already has a clean structure for this, use it.

- **Teach discovery, don't enumerate.** One or two examples (`mise run check`, `mise run test`), then `mise tasks` for the list and `mise run <task> --help` for a task's flags.
- **Point at `mise.toml`** as the source of truth for tools, tasks and env; don't copy it into prose.
- **Concise:** one short section makes a contributor productive. Examples are the commands run most.
- **No `mise trust` step:** `mise run setup` trusts the project. Where the README runs `mise doctor` before setup, it says that a "not trusted" line in a new clone is normal.
- **Mention hk only if the repo uses it.** Drop instructions for tools and managers the project no longer uses.
- **Declare prerequisites mise can't install** (a Docker engine, a cluster, a database not run as a daemon): what to install, and that `mise run setup` checks it and names what is missing (the
  `[doctor.checks]` probe that covers it). `mise doctor project` runs the checks alone, after the first setup: before it, the checks that prove the setup fail. With secrets: which ones a person must
  have, and how to get access.

## Keep them true

A change to a task, a hook tier, a service or setup changes both files in the same diff. In an audit, read each file line by line against the repo: every command it names runs, every path exists, and
what it says runs at commit and at push is what `hk.pkl` mounts there. Then compare AGENTS.md with [its asset](../assets/AGENTS.md) for parts that the repo lacks.

## README.md, in order

1. **mise as a dependency:** install steps in a collapsible section (brew first) with a link to the install docs; activate the shell, confirm with `mise doctor`.
2. **Prerequisites mise can't install**, only if any.
3. **Set up:** `mise run setup`, and what the first setup on a machine changes (with `[daemons]`: it turns on a proxy for the whole machine, asks for no password, stops every project's services
   once, and on macOS one system dialog asks to trust the proxy's certificate). `mise run dev` stops with the command to run when setup is missing or stale.
4. **Run it locally** (only with `[daemons]`): `mise run dev` and what it starts; safe to run again and outlives the terminal; the `dev:*` tasks; the address of each service (a curl example carries
   `--cacert <CA file>`, which Linux needs) and connection through env; a stack per worktree (own names and data, `mise run setup` then `mise run dev` in a new one, `dev:down` before removing one and
   `mise daemons prune` after, `--yes` with no terminal); debugging the running service, with the debugger flag of the repo's runtime and what else the flag reaches.
5. **Everyday commands:** `check` and `test`, and `mise tasks` for the rest.
6. **Git hooks** (hk only): that they exist, where they live, `mise run check` to run them.

## AGENTS.md

What the README covers, plus how to work in and extend the setup, in one dense block:

- **`AGENTS.md` only.** Add no `CLAUDE.md`, neither a copy nor a link.
- **Setup:** `mise run setup`. Never install a tool by hand or add an ad-hoc script; add a mise tool or task.
- **Run via mise:** `mise run check` / `mise run test` outside the hooks; discovery as above.
- **Hooks** (hk only): commits run the commit gates on staged files, a push runs every gate on the whole branch (`check --pr`, the scope CI runs) and the tests, so a green commit is not yet a green
  push. Fix a commit with `mise run check --fix` and a push with `mise run check --fix --pr`, never by disabling steps. Setup installs them; on Git 2.54+ they live in git config, so an empty
  `.git/hooks/` doesn't mean none. Say when a new step is a commit, a push or a CI gate ([where a check goes](hk.md#where-a-check-goes)).
- **Reading results:** no `| tail` on a check, no `sleep` for a service.
- **One step at a time:** `mise run check --step <name>` / `--skip-step <name>` for a shorter loop.
- **Local services** (only with `[daemons]`): `mise run dev` first, and as the repair command; each service's address and connection through env, never a port or an address in code; `dev:status`,
  `dev:logs <name> -n 50`, `dev:down`; how schema changes land; a new service is one `[daemons.<name>]` block ([`dev.md`](dev.md)) and the `dev:*` tasks need no change;
  `.config/mise/tasks/shared.toml` is shared with other repos and is never edited.
- **Extending:** where tools, tasks, hooks and linter configs live, and how to add one; where a setting that is no secret goes, and how to add a dependency.
- **`mise fmt`** after each edit of `mise.toml`, when the `mise` lint step is on.
