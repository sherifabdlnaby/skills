# Someone else's PR

## Gather

From the repo root, save the PR to files and check it out in a separate worktree, so the user's checkout stays as it is. Shell variables do not
carry over between calls: print the folder and use its literal path after.

```sh
d=$(mktemp -d) && echo "$d" &&
  gh pr view <pr> --json number,title,author,body,files,reviews,comments,statusCheckRollup,closingIssuesReferences > "$d/pr.json" &&
  gh pr diff <pr> > "$d/pr.diff" &&
  gh pr checkout <pr> --detach --worktree "$d/wt"
```

Start the correctness subagent on `pr.diff` now, then:

1. **Trace** until each file has a what and a why-here. A file you cannot place is a finding.
2. **Run it when cheap**: the tests for the changed area, and the changed path itself when the repo makes it one command. Say what you skipped (setup, secrets, a device).
3. **Proof**: a test plan, tests for the new behavior, a screenshot for UI. Thin proof is an overall finding that asks the author for it, and a manual check for the user.
4. **[Every review](../SKILL.md#every-review)**, as a non-author: report only.
5. Remove the worktree when done: `git worktree remove <folder>/wt`.

## Report

1. **Verdict**: approve, request changes, or comment, then each blocking finding in one line.
2. **Needs the user's hands**: failing CI and its cause, manual checks, missing proof.
3. **The PR, described**: rewrite the PR's description in the **git** skill's PR-body shape (summary, changes, decisions), from the diff, for the user to read, not to post.
   Mark each change the author's description does not mention `⚠️ not in their description`, and each claim the diff does not keep `❌ not in the diff`; each mark is an overall finding.
   End with where to start reading and what carries risk.
4. **Findings**: overall, then inline, drafted as they will post.

## Post

One review, event `COMMENT` unless the user picks another: overall findings in its body, inline ones on their lines, as [Conventional Comments](https://conventionalcomments.org) plus an `opinion`
label. A code change goes in a `suggestion` block. Name the coding rule in words a stranger understands, not by its ID alone. Load the **ai-disclosure** skill for the disclosure line. When to post:
[Attended and unattended](../SKILL.md#attended-and-unattended).
