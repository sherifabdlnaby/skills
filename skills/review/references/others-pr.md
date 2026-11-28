# Someone else's PR

Commands are the usual call, cached; on a miss, read `--help`.

## Gather

One wide read into a file. Check the PR out in a separate worktree, so the user's checkout stays as it is: the harness's own worktree tool or option when it has one, else `git worktree add`
in a temp folder.

```sh
state=$(mktemp)
gh pr view <pr> --json number,title,author,body,baseRefName,headRefName,files,reviews,comments,statusCheckRollup,closingIssuesReferences > "$state"
wt=$(mktemp -d) && git worktree add --detach "$wt" && cd "$wt" && gh pr checkout <pr>
```

1. **Trace** until each file has a what and a why-here. A file you cannot place is a finding.
2. **Run it when cheap**: the tests for the changed area, and the changed path itself when the repo makes it one command. Say what you skipped (setup, secrets, a device).
3. **Proof**: a test plan, tests for the new behavior, a screenshot for UI. Thin proof is an overall finding that asks the author for it, and a manual check for the user.
4. **[Every review](../SKILL.md#every-review)**, as a reviewer: report only, no edits.
5. Remove the worktree when the review is posted or handed over.

## Report

1. **Verdict**: approve, request changes, or comment, then each blocking finding in one line.
2. **Needs the user's hands**: failing CI and its cause, manual checks, missing proof.
3. **Summary**: what changed, and what the PR leaves as it was. Then audit the description against the diff: what the diff does that the description does not say, and what the description
   claims that the diff does not do. Each gap is an overall finding. Then where to start reading, and what carries risk.
4. **Findings**: overall, then inline, drafted as they will post. A draft in a file is named, with a count of its other findings.

## Post

- **One review, event `COMMENT`** unless the user picks another. Overall findings in its body, inline ones on their lines. Load the **git** skill for the AI disclosure.
- **Show the draft first** when the user asked, the verdict is request changes on a person's work, or a finding is a judgment the user may not share.
- **Unattended**: post only when the prompt that started the run says to. Otherwise write the review to a file and name it in the report.
- **[Conventional Comments](https://conventionalcomments.org)**, plus an `opinion` label. A code change goes in a `suggestion` block. Name the coding rule in words a stranger understands.
