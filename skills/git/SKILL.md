---
name: git
description: >
  Load before any git or GitHub work: a commit, a branch, a push, a rebase, a conflict, a PR, stacked PRs or PR text, a picture on a PR, review comments, CI that fails or is stuck.
  Carries the user's conventions, which differ from your defaults.
license: MIT
argument-hint: "[commit|branch|pr|attach|rebase|review|watch]"
metadata:
  author: sherifabdlnaby
  version: "0.6.5"
---

# Git

Everyday rules are on this page. Larger tasks have a reference page below: local references are eager (read the matching page before you plan or act). Commands here are the usual call, not the
tool's surface: `--help` and the current docs win. Assume `gh` is installed and logged in; do not probe for it.

**Versions.** Checked against gh 2.103.3 and gh-stack 0.3.0 on 2026-10-31.

## Router

- **Open or update a PR**, its description, a picture on it -> [`pr.md`](references/pr.md)
- **Stacked PRs** (mechanics: `gh stack`, restacking, `[n/N]` titles) -> [`stacks.md`](references/stacks.md)
- **Answer review comments** on your PR -> [`review-responses.md`](references/review-responses.md). What each reply says is the **review** skill's call; load it too.
- **Watch a PR's CI and reviews** -> [`watch.md`](references/watch.md) (flags: [`watch-flags.md`](references/watch-flags.md); never read `scripts/pr-watch.py` source)
- **Review a PR, or your own work** -> the **review** skill.

## Commit

- **Never commit to the trunk** unless the user told you to. New work starts on a branch.
- **Group changes by verifiable step.** Commit logical parts together so you do not split and re-run E2E or test suites for small commits that will be verified together anyway. Commits can be
  bigger when the verified step is bigger: the boundary is a coherent, verifiable step that passes checks, not tiny reviewable slices.
- **Commit only for a reason**: a step that is complete and passes its tests, or the user asked for it. Do not commit only to save progress.
- **Push when a step passes, not after each commit**: each push starts the push hook and CI on the whole branch. A review round is one push, not one per comment.
- **A refactor goes in its own commit**, apart from the feature (including a cleanup or refactor after introducing a concept).
- **Conventional commits**, unless the conversation or a skill states another style. The message outlives the PR and the chat, so it mentions neither, nor the user.
- **Unrelated edits stay out**, and the reply names what you left out.

## Branch

- **New work starts on a branch** off an up-to-date trunk: `git fetch` first. When the local trunk has diverged from its remote, leave it alone and say so.
- **On another branch already, and its commits do not match the new work?** Ask: branch off this one, or off the trunk?
- **Name:** `<TICKET>-<slug>`, or `<slug>` with no ticket. In a stack, or for a branch off another feature branch: `<TICKET>/<n>-<slug>` or `<n>-<slug>`, `<n>` from 1. The slug is lowercase
  kebab-case, at most 4 words, noun first, named after the work and not the file: `CPR-1234-autoscale-zone-1`, `CPR-1234/2-autoscale-zone-y`. No `feature/` or `fix/` prefix.
- A branch off a ticket's branch inherits the ticket. Ask for a ticket only when the user's words hint at one.
- **Switch with a dirty tree:** stash as `agent: pre-switch <reason>`, and restore it when you come back.

## Stacked PRs

A **stack** is a chain of dependent branches where each PR targets the branch directly below it instead of the trunk. Think about whether work belongs in a single PR or a shallow stack before
branching or opening multiple PRs; mechanics live in [`stacks.md`](references/stacks.md).

- **Default to one E2E-tested PR.** Do not stack just to make code smaller or "more reviewable": focus on E2E validation that makes sense. A complete feature that is E2E-tested belongs in a single
  PR.
- **Stack only for a shipping or conflict boundary:**
  - **Separate deploys:** parts that will be deployed or rolled out independently.
  - **Prerequisite first:** a change that must land before the next work can proceed (e.g. a schema migration to start a backfill before the code that reads it).
  - **Hide unfinished UX:** landing groundwork or infrastructure without exposing an unfinished feature to users.
  - **Minimize merge conflicts across PRs in a session:** when opening multiple PRs in a session, or a new PR touching the same files, manifests, or shared tables as an unmerged PR you worked on
    or linked to, recognize when landing the earlier PR on trunk will create conflicts and stack them instead of basing both on trunk.
- **Keep stacks shallow and do not nag.** When a trigger above applies, build a short stack (usually 2 to 3 PRs) without asking each time: state the split up front, and ask only if the boundary
  is ambiguous or the stack would exceed 3 PRs. Never ask "should I stack this?" on ordinary single-PR work.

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

## GitHub conventions

- **AI disclosure:** anything posted on GitHub on the user's behalf (PR body, comment, reply, issue) carries an AI disclosure line. Load the **ai-disclosure** skill before the first post. Commit
  messages carry no disclosure line.
- **Fewer round trips:** read wide state once into a temp file and query it with `jq`. Same-shape mutations (every reply, resolve, or title edit of a round) go in one `gh api graphql` call with
  aliases. Pass PR bodies and GraphQL queries via `--body-file` / `-F query=@file`.
- **Voice** (for every public text: commits, PR titles and bodies, comments, issues): short sentences, point first, plain words, the project's own terms, dry humor. No em dashes. An emoji marks
  only the one or two pieces a reader must not miss. Give a reason only when the session has it.

## Unattended

When nobody can answer this turn (a cron, a trigger, an `/afk` run, or the user handed over the whole task): where a rule says ask, confirm, or surface, take the reversible option and continue,
and put the open call in the final report.

## Compatibility

Needs: `gh` (authenticated), network, `python3` 3.10 or later for `scripts/pr-watch.py`.
Hosts: Claude Code yes. Cursor yes. A sandbox without network no.
