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
   - **Wrong**: a claim that is false or out of date today. Check it on the real tool.
   - **Out of reach**: a rule on a page that the task which needs it never opens, a dead link, an orphan.
   - **Waste**: what the model does anyway, a check before the work, a lookup one `--help` gives, the same rule twice, two pages every task loads together, a page for a task so small that its rules
     belong in SKILL.md.
   - **Missing**: an ask with no unattended answer, an undeclared need.
   - **Voice**, last.

   Say which rules are the valuable ones and must stay. Where the owner's choice goes against this skill on purpose, mark it as a disagreement and not a defect. What the files cannot settle (does it
   load, does this rule change anything) goes to a run, per [`evals.md`](evals.md).
4. **Apply what the user picked**, structure before wording, and trace again after a structural move.
5. **Verify**: every link and anchor resolves, and where there is an eval suite, both scores.

Unattended, or when the user said "just do it": apply the findings, and list the owner's rules you would have asked about.
