---
name: git
description: >
  Load before any git or GitHub work: a commit, a branch, a push, a rebase, a conflict, a PR, stacked PRs or PR text, a picture on a PR, review comments, CI that fails or is stuck.
  Carries the user's conventions, which differ from your defaults.
license: MIT
argument-hint: "[commit|branch|pr|attach|rebase|review|watch]"
metadata:
  author: sherifabdlnaby
  version: "0.6.3"
---

# Git

The everyday rules are on this page. The larger tasks have a page each: read it before you plan or act.

- **Open or update a PR**, its description, a picture on it -> [`pr.md`](references/pr.md)
- **Stacked PRs** -> [`stacks.md`](references/stacks.md)
- **Answer review comments** on your PR -> [`review-responses.md`](references/review-responses.md). What each reply says is the **review** skill's call; load it too.
- **Watch a PR's CI and reviews** -> [`watch.md`](references/watch.md)
- **Review a PR, or your own work** -> the **review** skill.

Commands here are the usual call, not the tool's surface: `--help` and the current docs win. Assume `gh` is installed and logged in, and do not probe for it.

**Versions.** Checked against gh 2.103.3 and gh-stack 0.3.0 on 2026-10-31.

## Commit

- **Never commit to the trunk** unless the user told you to. New work starts on a branch.
- **Conventional commits**, unless the conversation or a skill states another style. The message outlives the PR and the chat, so it mentions neither, nor the user.
- **A refactor goes in its own commit**, apart from the feature.
- **Unrelated edits stay out**, and the reply names what you left out.

## Branch

- **New work starts on a branch** off an up-to-date trunk: `git fetch` first. When the local trunk has diverged from its remote, leave it alone and say so.
- **On another branch already, and its commits do not match the new work?** Ask: branch off this one, or off the trunk?
- **Name:** `<TICKET>-<slug>`, or `<slug>` with no ticket. In a stack, or for a branch off another feature branch: `<TICKET>/<n>-<slug>` or `<n>-<slug>`, `<n>` from 1. The slug is lowercase
  kebab-case, at most 4 words, noun first, named after the work and not the file: `CPR-1234-autoscale-zone-1`, `CPR-1234/2-autoscale-zone-y`. No `feature/` or `fix/` prefix.
- A branch off a ticket's branch inherits the ticket. Ask for a ticket only when the user's words hint at one.
- **Switch with a dirty tree:** stash as `agent: pre-switch <reason>`, and restore it when you come back.

## Rebase, merge, conflicts

- **Rebase a branch onto the trunk; do not merge the trunk in.** Pull with `--ff-only`: a branch that has diverged from its remote stops there, and you say so.
- **On a rebase conflict, snapshot the pre-rebase tip first** (`git branch <branch>-bk ORIG_HEAD`), then resolve mechanical hunks yourself (imports, formatting, lockfiles, edits side by side).
  **Both sides changed behavior?** Stop and ask, with both sides and your proposed fix. Resolved one anyway? Run the repo's tests before you push.
- **Run `git range-diff ORIG_HEAD...HEAD` after every rebase and before every force-push**, also after a clean one. A commit that vanished or a diff you cannot explain is an error in the rebase: fix
  it or stop. (why: a resolution drops lines easily, and `rerere` replays an old one without stopping.) When `ORIG_HEAD` has moved, the old tip is `<branch>@{1}` in the reflog.
- **After a merge**, `git diff HEAD^1 HEAD` is what came in. Every line should trace to the other side, and a new caller of code you changed still works.
- **Finish a conflict non-interactively:** `GIT_EDITOR=true git rebase --continue` or `GIT_EDITOR=true git merge --continue`.
- **Force-push only with `--force-with-lease`.**

## A check that is stuck

Try the check's own retry first (`gh run rerun` or `check-runs/<id>/rerequest`). Only when a check offers no retry, or its run never started, does an empty commit start CI again: it is the last
resort, costing a full CI run and putting a new SHA on the branch.

- **Approvals are at stake.** Read the ruleset first: `gh api repos/<OWNER/REPO>/rules/branches/<base> --jq '.[]|select(.type=="pull_request").parameters.dismiss_stale_reviews_on_push'`. On `true` the
  push may drop the approvals: say so and let the user decide before you push.
- `git commit --allow-empty -m "Retrigger CI"` (never `--no-verify`), then check that `git show --stat HEAD` names no file. If a hook staged a rewrite, run `git reset --soft HEAD~1` and handle the
  rewrite as its own commit. Tell the user in chat.

## Always

- **Disclose AI.** Load the **ai-disclosure** skill before the first thing you post on GitHub (a PR body, a comment, a reply, an issue). Commit messages carry no disclosure line.
- **Fewer round trips.** Read wide state once into a temp file and query it with `jq`. Same-shape mutations (every reply, resolve or title of a round) go in one `gh api graphql` call with aliases.
- **Voice**, for everything public: short sentences, the point first, plain words, the project's own terms, dry humor. No em dashes. An emoji marks only the one or two pieces a reader must not miss.
  Give a reason only when the session has it.
- **When nobody can answer** (a cron, an afk run), take the reversible option where a rule says ask, and put the open call in the final report.

## Compatibility

Needs: `gh` (authenticated), network, `python3` 3.10 or later for `scripts/pr-watch.py`.
Hosts: Claude Code yes. Cursor yes. A sandbox without network no.
