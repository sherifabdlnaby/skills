# Write a new skill, or a page of one

1. **Settle with the user**: what it encodes, who fires it (the agent, or only the user by name), how many distinct tasks, whether its tools are fast-moving or unfamiliar to models, and what it needs
   from the machine. A claim you know only from docs is a lead: reproduce it before you write it down.
2. **Pick the shape.** One task, or a page of rules: a single `SKILL.md`. Several large tasks: everyday rules in `SKILL.md`, with a router to one page per larger task.

   ```
   <name>/
     SKILL.md
     README.md        # for humans: what it is, when to use it; the agent does not read it
     references/      # a page per large task
     assets/          # files the skill copies out: a workflow, a config, a template
     scripts/         # what the skill runs
   ```

3. **Write it** from [`SKILL-skeleton.md`](../assets/SKILL-skeleton.md), keeping only the sections this skill needs:
   - Define every key concept, pattern, or meta-rule upfront in a named section before rules cite it ([Define your concepts](../SKILL.md#define-your-concepts)).
   - Add the `**Versions.**` line whenever the skill teaches an external or fast-moving tool.
   - Include `## Unattended` if any step asks or confirms, and `## Compatibility` if the skill needs anything beyond the model and filesystem.
4. **Strip pass**: cut narration and obvious defaults for ubiquitous tools; keep cached syntax and gotchas for niche, internal, or fast-moving tools.
5. **Description last**, per [Descriptions](../SKILL.md#descriptions).
6. **Trace it** once per task ([how](skill-fy.md)), and give the user a draft with what you would cut first.

## Frontmatter

`name` matches the folder. Common extras: `license`, `argument-hint: "[<arg> | <arg>]"`, `metadata` with `author` and `version`.

Claude Code alone reads these ([reference](https://code.claude.com/docs/en/skills.md#frontmatter-reference)): `paths` (file globs that load the skill), `context: fork` with `agent` and `model` (run it
in a subagent), `allowed-tools`. In the body, `${CLAUDE_SKILL_DIR}` is the skill's own folder.

## A reference page

- **Damage first**: the rules that prevent it lead the page, before the workflow.
- **It stands alone.** An agent may read only this page, so a short trap may be restated once with a sideways link to its home `#section`. The same rule in full on two pages drifts.
- **Link sideways and link upstream docs lazily.** Point sideways to exact `#section` anchors with a label naming what is there; link authoritative upstream docs inline where a fast-moving surface
  goes deeper than the page covers.
- **An `On failure` section** closes the page when slow-path recovery exists: symptom -> quick fix, or link to `setup.md` / `troubleshooting.md`.
- **A gotcha** is symptom, mechanism, how to tell it from its lookalike, fix.
- **A task that reads a lot of state** gets one wide query into a temp file, and `jq` on that.
