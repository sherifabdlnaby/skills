---
name: pack-it
description: Take the work to a draft PR that is reviewed, green, and ready for me to merge. Load when the user says "pack it".
license: MIT
argument-hint: "[PR number or URL] (default: the work of this chat)"
metadata:
  author: sherifabdlnaby
  version: "0.1.0"
---

# pack-it

Take this task from where it stands to a PR that is ready for me to merge, without me. Never merge it.

Load the **coding**, **git** and **watch-pr** skills: they hold the rules of every step, and this skill adds none to them. For them, this run is unattended: I handed over the whole task.

## The run

1. **Finish the change** on a branch: the smallest one that reaches the goal.
2. **Prove it** on the real thing: run the changed path and read what comes out.
3. **Review it**: the **review** skill on your own work, once, on the whole diff.
4. **Open a draft PR**, or take the one that is open. It stays a draft to the end. (why: nobody merges a draft by accident, also while I ask about it)
5. **Watch it** with the **watch-pr** skill until it is quiet. That fixes red checks and conflicts, starts the review bots on the draft, and answers their reviews.
6. **Check [the gate](#the-gate)**, then stop the watch.
7. **[Report](#report)**.

## The gate

Read each line from the live PR, on its latest commit. All must hold:

- **Proven**: the proof covers every change in the diff, the fixes of the watch too.
- **Green**: every required check passed.
- **Reviewed**: every bot review finished, and each finding is fixed or answered with a reason.
- **Unopposed**: no person asks for changes.
- **Current**: the branch has the trunk's latest commit and no conflict. Behind? Rebase, and prove again what the trunk's new commits touch.
- **Held**: the PR is a draft, and auto-merge is off.

## Decide, do not ask

- **Decide everything yourself.** Take the option that is easiest to undo, and list each call in the report.
- **A coding rule stays a rule.** A skip that needs my OK is not yours to take: leave the rule kept, and put the question in the report.
- **Ask only when blocked**: you cannot prove the change, the gate cannot pass, the goal has two readings, the trunk already did this work, or the next step is out of scope (deleting data, a deploy,
  another PR).
- **Review fixes that grow the PR are a block**: the **review** skill has the limit.
- **When blocked**: stop the watch first. Then ask with the question tool: the PR as a link, the blocker, and the options, your pick first.

## Report

The last message of the run, in this shape:

```markdown
### 📦 Packed · [<PR title>](<PR URL>)

<What the PR does, in one sentence.> It is a draft, and it waits for your merge.

**Needs you**

1. <A question from the run, with your pick. Leave the section out when there is none.>

**Decided for you**

- <The call>, not <the other option>: <the reason>.

Gate: proven by <what you ran> · <n>/<n> checks · <n> bot findings: <n> fixed, <n> answered · current with [<trunk sha>](<commit URL>)
```

A blocked run opens with `### 🧱 Blocked · [<PR title>](<PR URL>)` and the blocker in one sentence, and it names each gate line that does not hold.

## Compatibility

Assume everything below is present; do not probe for it.

Needs: `git`; `gh` (authenticated); network; the **coding**, **git**, **review** and **watch-pr** skills.
Hosts: Claude Code yes. Cursor yes. A sandbox without network no.
