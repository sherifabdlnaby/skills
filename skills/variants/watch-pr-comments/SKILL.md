---
name: watch-pr-comments
description: Answer a PR's review comments. Load when the user says "watch pr comments".
license: MIT
argument-hint: "[PR number or URL] [duration|forever] [humans] (defaults to current branch's PR, 30m)"
metadata:
  author: sherifabdlnaby
  version: "0.2.0"
---

# watch-pr-comments

Load the **watch-pr** skill and follow it for reviews only:

- Watch until `closed`, for reviews and comments.
- Leave CI alone: do not fix a red check or a merge conflict, and do not stop on green.
