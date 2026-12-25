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

- Watch with the `--until green` command, with `forever` too.
- Leave reviews alone: no flick, no review threads, no **review** skill.
