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

Take this task from where it stands to a draft PR that is ready for me to merge, without me. Never merge it.

Do the work with the **coding**, **git**, **review** and **watch-pr** skills. I handed over the whole task, so for them this run is unattended.

## Ready means

All of this holds, read from the live PR on its latest commit:

- **Proven**: you ran every change in the diff and read what came out.
- **Reviewed**: the **review** skill went over the whole diff, and every bot review is finished, with each finding fixed or answered with a reason.
- **Green**: every required check passed.
- **Unopposed**: no person asks for changes.
- **Current**: the branch has the trunk's latest commit and no conflict.
- **Held**: the PR is a draft, marked ready only for the moment the review bots need to start. (why: nobody merges a draft by accident)

## Decide, do not ask

- **Take the option that is easiest to undo**, and list each call in the report. A coding rule that needs my OK to skip stays kept, and the question goes in the report.
- **Ask only when blocked**: you cannot prove the change, the list above cannot hold, the goal has two readings, the trunk already did this work, review fixes grow the PR, or the next step is out of
  scope (deleting data, a deploy, another PR).
- **When blocked**, stop the watch first. Then ask with the question tool: the PR as a link, the blocker, and the options, your pick first.

## Report

Give the PR as a link, what needs me, what you decided for me, and each line of the list with its proof. Then end with this, as the last thing in the message:

```markdown
## 📦 Packed ✅

[<PR title>](<PR URL>): <what the PR does, in one or two short sentences>.
```

It is my cue that the PR is ready, so write it only when every line of the list holds or I waived it: never on a progress update, and never when blocked.
