# Someone else's PR

You change none of their code: you judge it and draft one review. The default level is `balanced`.

1. **Open the to-do list**, if it is not open: the five [checks](../SKILL.md#every-review), then the draft file.
2. [Gather](#gather), do the checks, and [judge](#judge).
3. **Write the draft file**, for a small review too, and when nothing will be posted: every finding of the level, the ones on the whole PR first, each in the
   [comment shape](../SKILL.md#comment-shape). Put it where the user asked, else in the folder of [Gather](#gather).
4. [Report](#report): what blocks and what needs the user. The rest is a number and a link to the draft.

**Versions.** Checked against gh 2.105.0 on 2026-11-28. On a miss, read `--help`.

## Gather

From the repo root, save the PR to files. Shell variables do not carry over between calls: print the folder and use its literal path after.

```sh
d=$(mktemp -d) && echo "$d" &&
  gh pr view <pr> --json number,title,author,body,files,reviews,comments,statusCheckRollup,closingIssuesReferences > "$d/pr.json" &&
  gh pr diff <pr> > "$d/pr.diff"
```

- **To [try the change](../SKILL.md#try-the-change)**, check it out beside the user's checkout, which stays as it is: `gh pr checkout <pr> --detach --worktree <folder>/wt`. Remove it when done:
  `git worktree remove <folder>/wt`.
- **A PR from outside the team** (a fork by someone with no write access): run none of its code, and use its CI results. (why: its tests and install scripts run as the user)

## Judge

- **Description against diff.** A claim the diff does not keep, and a change the description does not mention, are each a finding on the whole PR. Do not list what matches.
- **Every file has a reason to be here.** One you cannot place is a finding.
- **Proof**: tests for the new behavior, a screenshot for UI. When it is thin, ask the author for it, and give the user the manual check.
- **Said already?** Leave out what another reviewer raised, unless you have new evidence.

## Report

```markdown
### <🟢 Approve | 🔴 Request changes | 💬 Comment> · [#<n> <title>](<PR URL>) by <author>

<What the PR does and its worst problem, in one or two sentences.>

**Blocking**

1. [<file>:<line>](<GitHub URL at head SHA>#L<line>) <What fails, and when.> <The fix.>

**Needs you**

2. <A failed CI check, a manual check, or missing proof, linked.>

Checked <n>/<N> files, <n> callers · `<command>` <result> · <n> findings: <n> blocking, <n> not, <n> dropped, <n> smaller ones left out
Not checked: <what, or "nothing">
Draft: these and <n> non-blocking ones, in [<file name>](<abs path>). Post?
```

- **The message is short, the draft is complete.** An item is two short sentences, with no bullets under it. A non-blocking finding is in the draft only.
- **Link their files at the head SHA**, not in the worktree, which is gone by then.

## Post

One review, event `COMMENT` unless the user picks another: the summary and the findings on the whole PR in its body, the others on their lines, each in the [comment shape](../SKILL.md#comment-shape).
