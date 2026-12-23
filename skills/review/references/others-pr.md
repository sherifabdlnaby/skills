# Someone else's PR

**Versions.** Checked against gh 2.105.0 on 2026-11-28. On a miss, read `--help`.

## Gather

**Quick review:** read `gh pr view <pr>` and `gh pr diff <pr>`, and take the test results from the PR's CI. Check nothing out. Then go to [Report](#report).

**Full review:**

From the repo root, save the PR to files and check it out in a separate worktree, so the user's checkout stays as it is. Shell variables do not
carry over between calls: print the folder and use its literal path after.

```sh
d=$(mktemp -d) && echo "$d" &&
  gh pr view <pr> --json number,title,author,body,files,reviews,comments,statusCheckRollup,closingIssuesReferences > "$d/pr.json" &&
  gh pr diff <pr> > "$d/pr.diff" &&
  gh pr checkout <pr> --detach --worktree "$d/wt"
```

Start the second reader on `pr.diff` now, then:

1. **Trace** until each file has a what and a why-here. A file you cannot place is a finding.
2. **Run it when cheap**: the tests for the changed area, and the changed path itself when the repo makes it one command. Say what you skipped (setup, secrets, a device).
3. **Proof**: a test plan, tests for the new behavior, a screenshot for UI. Thin proof is an overall finding that asks the author for it, and a manual check for the user.
4. **[Every review](../SKILL.md#every-review)**, as a non-author: report only.
5. Remove the worktree when done: `git worktree remove <folder>/wt`.

## Report

[`report.md`](report.md#someone-elses-pr): the verdict, what blocks, what needs the user, and the draft file.

## Post

One review, event `COMMENT` unless the user picks another: the summary and overall findings in its body, inline ones on their lines, each in the
[comment shape](../SKILL.md#comment-shape). Load the **ai-disclosure** skill for the disclosure line. When to post:
[Attended and unattended](../SKILL.md#attended-and-unattended).
