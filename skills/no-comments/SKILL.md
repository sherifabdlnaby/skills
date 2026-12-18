---
name: no-comments
description: Apply the coding skill's comment rules to a diff.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.3.1"
---

# no-comments

The rules live in the **coding** skill, under Writing for the stranger and Code comments. Load it first, and read its `rulebook.md` page. This skill only enforces them.

Scope: the files or diff you were given, else the current diff against the base branch, working tree included.

When the caller asks for a report only (e.g. a non-author): make no edits. Tell comment-sicko to report and not edit, and return each deletion and reshape as a finding.

1. Do the pass yourself: every comment off the keep list is deleted. Only when the caller asks for it (the **review** skill does, at `strict`, when the user asked for the review), run the
   `comment-sicko` subagent on the scope instead, on the Sonnet model (a plugin may prefix its name, e.g. `sheriff:comment-sicko`); without it, do the pass yourself.
2. When comment-sicko ran, audit its report and diff. Revert any edit to code (not comments) or to files outside the scope. Restore a deleted comment only when a keep item clearly applies
   (comment-sicko's list is narrower than coding's); when in doubt, it stays deleted. On a bad report, revert it and rerun once with the failure named. A second bad report: stop and report it open.
3. Delete each comment off the keep list. For each `MUST KILL` flag in scope, make the smallest root-cause fix: rename, extract, or type the code until it needs no comment. No symptom guards. A flag
   outside the scope goes in the report.
4. For an `IMPORTANT` or `do not remove` comment whose claim holds, offer the cheapest type, test, or lint that encodes it. Encode it and delete the comment after the user approves; otherwise keep it
   and report it open.
5. Report: comments deleted, comments restored and why, reshapes done, encodings offered or done, and flags left open.

## Unattended

No one can answer this turn (a cron, a trigger, an afk run, a background watch), or the user handed over the whole task. Step 4: keep the comment and report its encoding open.
