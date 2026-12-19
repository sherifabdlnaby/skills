# Audit a skill, and transform it

Findings first, edits after the user picks. (why: the owner is the judge of their own rules; an audit that edits as it reads mixes its judgment with theirs.)

1. **Read every file** of the skill, and note which task reads each one.
2. **Trace it.** Walk the skill as a stranger agent, once per task the description names, from the description down. At every hop ask: with only the text read so far, would I open this page for this
   task?

   ```
   Task: commit
     description -> SKILL.md              reached
     SKILL.md -> references/commits.md    reached
     commits.md -> branches.md#restack    weak: says "see branches", not what is there

   Orphans: references/env.md
   ```

3. **List the findings**, worst first. Each one names the file, the line, and the change.
   - **Wrong**: a claim that is false or out of date today. Check it on the real tool, and check whether the `**Versions.**` line is missing or stale for fast-moving tools.
   - **Out of reach**: a rule on a page that the task which needs it never opens, a missing sideways `#section` link, a dead link, an orphan.
   - **Undefined concepts**: important patterns, terms, or meta-rules woven into prose without a clear upfront definition or named section ([Define your concepts](../SKILL.md#define-your-concepts)).
   - **Waste**: rules obvious for ubiquitous tools, pre-checks on the fast path, lookups one `--help` gives on well-known CLIs, the same rule twice, two pages always loaded together, top-linking
     a slow-path or audit-only page in `SKILL.md` so everyday runs eagerly load it, or a tiny task split off `SKILL.md`. Do not flag cached syntax for niche, internal, or fast-moving tools as
     waste.
   - **Missing**: an ask with no `## Unattended` answer, an undeclared external need (`## Compatibility`), a missing slow-path split behind `On failure`, or missing lazy doc links for fast-moving
     surfaces.
   - **Voice**, last.

   Say which rules are the valuable ones and must stay. Where the owner's choice goes against this skill on purpose, mark it as a disagreement and not a defect. What the files cannot settle (does it
   load, does this rule change anything) goes to an empirical run, per [`evals.md`](evals.md).
4. **Apply what the user picked**, structure before wording, and trace again after a structural move.
5. **Verify**: every link and anchor resolves, and where there is an eval suite, both scores.

Unattended handling follows [`SKILL.md`](../SKILL.md#unattended).
