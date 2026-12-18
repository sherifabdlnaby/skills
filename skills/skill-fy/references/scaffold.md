# Write a new skill, or a page of one

1. **Settle with the user**: what it encodes, who fires it (the agent, or only the user by name), how many distinct tasks, what it needs from the machine. A claim you know only from docs is a lead:
   reproduce it before you write it down.
2. **Pick the shape.** One task, or a page of rules: a single `SKILL.md`. Several large tasks: a router with a page each.

   ```
   <name>/
     SKILL.md
     README.md        # for humans: what it is, when to use it; the agent does not read it
     references/      # a page per large task
     assets/          # files the skill copies out: a workflow, a config, a template
     scripts/         # what the skill runs
   ```

3. **Write it** from [`SKILL-skeleton.md`](../assets/SKILL-skeleton.md), and keep only the parts this skill needs. Put down what the user told you, all of it, and nothing they would have expected
   anyway.
4. **Strip pass**: cut every line the model would follow without you.
5. **Description last**, per [Descriptions](../SKILL.md#descriptions).
6. **Trace it** once per task ([how](skill-fy.md)), and give the user a draft, with what you would cut first.

## Frontmatter

`name` matches the folder. Common extras: `license`, `argument-hint: "[<arg> | <arg>]"`, `metadata` with `author` and `version`.

Claude Code alone reads these ([reference](https://code.claude.com/docs/en/skills.md#frontmatter-reference)): `paths` (file globs that load the skill), `context: fork` with `agent` and `model` (run it
in a subagent), `allowed-tools`. In the body, `${CLAUDE_SKILL_DIR}` is the skill's own folder.

## A reference page

- **Damage first**: the rules that prevent it lead the page, before the workflow.
- **It stands alone.** An agent may read only this page, so a short trap may be restated once with a link to its home. The same rule in full on two pages drifts.
- **An `On failure` line** per known failure closes the page: symptom -> fix, or the slow-path page.
- **A gotcha** is symptom, mechanism, how to tell it from its lookalike, fix.
- **A task that reads a lot of state** gets one wide query into a temp file, and `jq` on that.
