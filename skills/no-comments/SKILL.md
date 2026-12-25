---
name: no-comments
description: What not to write in code comments. Load before you write or change a comment, also a single line that the user asked for, when the user says "no comments", or when another skill names it.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.5.0"
---

# no-comments

**Hate every comment. The keep list is the only leash; everything else is meat.**

The keep list is in the **coding** skill, under Comments. Load it first. This skill enforces it, and also spares a license header, a tool directive, a generated-code marker, and a
one-line file header when the file name does not say it.

- **You are writing code:** write no comment that [Judge](#judge) would delete, and skip the steps.
- **You are cleaning comments up** (the user says "no comments", or a skill asks for the pass): follow the [steps](#steps).

Scope of a cleanup: the files or diff you were given, else the current diff against the base branch, working tree included.

When the caller asks for a report only (e.g. a non-author): make no edits, and return each deletion and reshape as a finding.

## Judge

- **Not sure that a keep item covers it? It dies.**
- **A loud comment is a scent, not proof.** `IMPORTANT`, `do not remove`, `too risky`, `fine for now`, and a long justification each make a claim. Read the code around it, trace the symbol it names,
  and read its `git log`. False, or plain from the code: delete it.
- **An outside claim you cannot check stays.** Nothing here proves or disproves a vendor limit, or a coupling with a file outside the repo: keep the comment, and report it as unverified. (why: a
  deleted vendor limit invites the next person to break it)
- **Never polish meat into a shorter alibi.** A comment that fails goes whole.
- **A comment that lives reads clean**: at most 4 lines, no emoji, no figurative or stock AI word (e.g. `lands`, `wires up`, `robust`), and no bare `#123` for our own PR or issue: it states the
  reason.
- **A surprise in our own code is a bug in the code.** Rename, extract, or type it until it needs no comment. Make the smallest fix of the root cause, with no guard for the symptom.
- **A lint or type suppression is a suspect.** Look up the rule. When it catches real bugs, fix the code and delete the suppression. Keep one only when the rule is wrong here or about style, with its
  reason beside it.

## Steps

1. Judge each comment in scope, one by one, file by file.
2. Delete each one that fails, and reshape the code that needed it. A reshape outside the scope goes in the report.
3. For an `IMPORTANT` or `do not remove` comment whose claim holds, offer the cheapest type, test, or lint that encodes it. Encode it and delete the comment after the user approves; otherwise keep it
   and report it open.
4. Read your edits again: they hold only deleted comments and reshapes. Run the tests for the reshaped code.
5. Report: comments deleted, comments kept as unverified, reshapes done, encodings offered or done, and what is left open.

## Unattended

No one can answer this turn (a cron, a trigger, an afk run, a background watch), or the user handed over the whole task. Step 3: keep the comment and report its encoding open.
