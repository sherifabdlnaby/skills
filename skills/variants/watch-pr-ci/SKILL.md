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

Load the **watch-pr** skill. Same contract (target PR, time budget, the background run, the
verdict reactions), narrowed to CI: load the git skill and its watch reference, skip review-responses,
the flick and the existing-threads pass; reviews do not wake you and are not addressed. `forever`
here drops the budget and keeps `--until green`.

```
python3 <git-skill-dir>/scripts/pr-watch.py watch --pr <N> --repo <OWNER/REPO> --watcher <id> --until green --on fail,done,state --max-total <s>
```

On a red check: debug from its link, fix, push, relaunch. On a merge conflict: rebase, push, relaunch. On `DONE`: a one-line digest, what went
red and what fixed it.
