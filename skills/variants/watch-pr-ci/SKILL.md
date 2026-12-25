---
name: watch-pr-ci
description: Fix a PR's red CI. Load when the user says "watch pr ci".
license: MIT
argument-hint: "[PR number or URL] [duration|forever] (defaults to current branch's PR, 30m)"
metadata:
  author: sherifabdlnaby
  version: "0.2.0"
---

# watch-pr-ci

Load the **watch-pr** skill and follow it for CI only:

- Watch until `green`, with `forever` too.
- Leave the PR's reviews and comments unread and unanswered, and do not flick a draft.
