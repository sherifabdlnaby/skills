# Scaffold a new skill

Covers: intake, layout, frontmatter, build order, reference pages (commands, inventory, on-failure), cross-linking.

## Intake

Settle before touching files, with the user (ask, don't assume):

1. **What the skill encodes.** Conventions already stated, a workflow to freeze, or gotchas to
   catalog. A behavioral claim known only from docs or a changelog is a lead, not evidence:
   reproduce it (yourself, or delegate to a cheaper agent) before encoding it, and stamp the
   verified version.
2. **Who fires it.** The agent on its own, or only the user typing its name. Decision rules in [SKILL.md#descriptions](../SKILL.md#descriptions).
3. **How many distinct tasks.** One task fits a single SKILL.md; several want a router.
4. **What it needs from the environment.** Walk the three axes in [SKILL.md#environment](../SKILL.md#environment); the answer is the Compatibility section, or its absence.

## Layout

One shape this commonly takes (keep only what the skill needs):

```
<name>/
  SKILL.md
  README.md                     # the human home: what it is, when to use it; not read by the agent
  references/                   # per-task rule pages; nest a dir when an axis has variants, e.g. references/ci/github.md
    setup.md                    # slow path, one-time: install, auth, config; reached only from an On failure block
    troubleshooting.md          # slow path, diagnose; reached only from an On failure block
  assets/                       # known-good files the skill copies out, instead of retyping them from prose
  scripts/                      # executables the skill runs (long scripts live here, not inline in prose)
```

**Assets** are for anything the skill installs or starts from: a CI workflow a cicd skill drops into
`.github/workflows/`, the `mise.toml` + `AGENTS.md` a setup skill seeds a project with, a config
template, a PR-body skeleton. Copy the asset then adjust; an agent retyping a file from prose
drifts, a copied file doesn't. This skill eats its own cooking:
[`../assets/SKILL-skeleton.md`](../assets/SKILL-skeleton.md) is the starting file for a new skill.

**Slow-path pages** exist only when the skill has a slow path. Nothing in a workflow links to them; only an `On failure` block does.

## Frontmatter

The skeleton carries the minimum. Common extras, host conventions vary:

```yaml
license: MIT
argument-hint: "[<arg> | <arg>]"   # shown when the user types /<name>; only when arguments make sense
metadata:
  author: <handle>
  version: "0.1.0"
```

`name` matches the folder.

Keys beyond these change how the skill runs, and they are host-specific: Claude Code reads them ([frontmatter reference](https://code.claude.com/docs/en/skills.md#frontmatter-reference)),
and other hosts may not. Use one only in a skill that ships to Claude Code alone, e.g.:

- `paths`: file globs that load the skill.
- `context: fork` with `agent` and `model`: the skill runs in a subagent, for a pass that needs no chat history and can run on a cheaper model.
- `allowed-tools`: tools the skill may use without a prompt.

In the body, `${CLAUDE_SKILL_DIR}` is the skill's own folder; use it for a path to a bundled script, not a path the agent must work out.

## Build order

1. **Copy [`../assets/SKILL-skeleton.md`](../assets/SKILL-skeleton.md)** in as SKILL.md; fill the cross-cutting doctrine, then the router with planned entries. Keep or delete the Compatibility section
   by the intake answer.
2. **Reference pages one at a time**, each starting from [`../assets/reference-skeleton.md`](../assets/reference-skeleton.md); keep each router entry's contents line current as its page lands, and
   link pages sideways as their rules touch.
3. **Voice strip pass** over everything (the Voice doctrine in SKILL.md).
4. **Description last**, once the tasks are real. (why: written first, it bakes in branches the body ends up not having.)
5. **Trace the draft**: one walk per task the description names, per [`skill-fy.md#2-trace`](skill-fy.md#2-trace). Fix orphans, dead links, and a performative split before review.
6. **Give the user a draft.** Tell the user what you'd cut first; the distilling is theirs to do.

## Reference pages

Start a page from [`../assets/reference-skeleton.md`](../assets/reference-skeleton.md). Patterns that serve it well:

- **Standalone over DRY, once.** A page is loaded alone; a short trap restated with a link to the authoritative page beats forcing a hop. One restatement per page that needs it: the same
  rule in full at several sites has drifted or will, so it goes back to one home and the rest link.
- **Pages link sideways.** References cite other references wherever a rule leans on another page's
  mechanics: in place, anchored to the exact `#section`, with a read cue ("restack mechanics live
  in `branches.md#restacking`, read that too"). A hub page (a `-fy`/audit flow) references every
  other doc; a topic page links down into its variant pages (`ci.md` -> `ci/github.md`). This web
  is what lets an agent land on one page and still find the rest of the skill.
- **Fix discovery gaps in place.** When one route never finds a rule living on another page, add a small conditional cross-link at every entry point, anchored to the exact `#section`, not a
  restructure.
- **Covers line.** Open with `Covers: ...` naming the page's sections; it doubles as the router's contents line.
- **Safety first.** Rules that prevent damage lead the page, before workflow.
- **Commands are a fenced block**: synopsis with the flags that matter, then the usual call. No prose walkthrough; the cache line in SKILL.md sends the agent to `--help` for the rest.

  ```sh
  gh pr create [--fill] [--base <branch>] [--draft]   # synopsis
  gh pr create --fill --base main                     # usual call
  ```

- **Inventory block** when the task consumes a lot of state: one wide read into a temp file, then local `jq` queries. It runs because the task needs the data, never as a pre-check.

  ```sh
  state=$(mktemp) && gh pr view --json number,title,state,reviews,statusCheckRollup,files > "$state"
  jq '.reviews[] | {author: .author.login, state}' "$state"
  jq '.statusCheckRollup[] | select(.conclusion != "SUCCESS") | .name' "$state"
  ```

- **On failure block** closes the page: symptom, quick fix, then the slow-path page by scenario (`setup.md` for one-time install/auth/config, `troubleshooting.md` for diagnosis). The workflow above it
  never mentions prerequisites.
- **Gotcha catalogs.** Symptom -> mechanism -> discriminator -> fix. The discriminator (how to tell this case from its lookalike) is the valuable part.
