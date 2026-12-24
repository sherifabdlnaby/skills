---
name: review
description: >
  Load when the user asks for a code review of a diff, a branch or a PR ("review my changes", "review #123"), before you open a PR or mark one ready, and when review comments on the user's PR need an
  answer. Not for feedback on a plan, an idea or a text outside a diff, a question about how code works, a security audit, or a review the user asks another tool or skill to do.
license: MIT
argument-hint: "[loose|balanced|strict] [PR number or URL]"
metadata:
  author: sherifabdlnaby
  version: "0.13.0"
---

# review

**Load the coding skill now** if it is not loaded: it holds every rule, and this skill holds none. The rule IDs
on this page (e.g. `M7`) are for you: the report and every posted comment name the rule in plain words.

## Use

The ask picks the use; `$ARGUMENTS` may name a level and a PR.

- **Own work** (review my work, coding's `H1`). See [Own work](#own-work).
- **Someone else's PR**. Read [`references/others-pr.md`](references/others-pr.md) **before** you act.
- **Replies** (answer the review comments on the user's PR, e.g. for watch-pr): always quick. See [Replies](#replies).

How the review started picks its **depth**, the work it does:

- **Full**: the user typed `/review` (a cron or trigger prompt that names `/review` counts), or asked in words for a full or deep review.
- **Quick**: every other start: you loaded this skill yourself, also for "review my changes", or a rule or another skill did (e.g. coding's `H1`). See [Quick review](#quick-review).

The user may also name a **level**, how picky the report is, at either depth. See [Levels](#levels).

Every use ends with a report: read [`references/report.md`](references/report.md) before you write it.

## Quick review

One pass by you, over the same steps as [Every review](#every-review). It is short in effort, not in findings.

- **Open a to-do list first**, with your harness's to-do or task tool: the five steps of [Every review](#every-review), all created in one turn. Close each with its proof as you finish it, in the same
  turn as other work.
- **Start no subagent**, and load no other skill for a step: check tests and text against the coding page you have. Only own work that changes UI also runs **no-ui-slop**.
- **Read the diff once**, then only the callers of a changed signature, return shape, or precondition.
- **Report every finding**, unless the user named a level: the small ones and the ones you are not sure of too, and say when you are not sure. In own work, fix them. On someone else's PR, the small
  ones go in the draft file, and the report counts them.
- **When the diff changes a fact** (a default, a limit, a name, an output), search the whole repo for the old one, in words too ("a month" for 30 days): docs, help texts, comments, tests.
- **Reuse results.** Run the tests for the changed area only when no run or CI result covers this tree.

## Every review

**Start with a to-do list**, before you read the diff: one item per step below (for replies, one per thread). Use what your harness has, e.g. a task tool, a to-do tool, or a plan. With none, write a
checklist in the chat.

- **Close an item only with its proof**, one short line that comes from the work: a count against the diff, a command and its result, a caller you read. "Done" is not proof.
- **A step you did not do stays open**, and the report names it.

Own work and someone else's PR run every step. Replies run only step 5. A non-author asks each skill below for a report only. Take the steps one at a time, file by file.

1. **Behavior** (`M1`-`M5`, `M17`, `V1`, `V3`, `V6`). Look for wrong behavior, broken callers, and lost guarantees. A deleted line is a Chesterton's fence: name what it guaranteed and where the new
   code still does. For a changed signature, return shape, or precondition, read its callers. In your own work, run the changed path.
2. **Design** (`M6`-`M16`). Look at the approach first, then the lines.
3. **Tests** (the `T` rules). Run **no-tests** on the diff's tests, look for the tests the diff lacks, and run the tests for the changed area, unless they passed on this tree (coding's `H3`).
4. **Text and UI**, unless this session already did them. Run **no-comments** and **no-docs** on the diff under review, and **no-ui-slop** when the diff changes UI.
5. **Name the failure, then judge.** Check each finding, a subagent's too, against the current tree. Each finding names its failure: the input, state, or next change that breaks. Reproduce it when
   cheap; otherwise point to the lines. Drop a finding only on proof (a quoted line, a guard); "unlikely" is not proof. Say so when you could not prove one. When a
   coding rule rejects the fix a finding asks for, the finding is an opinion at most.

**Only a full review starts a subagent: a second reader, in a fresh context.** Before step 1, save the diff to a file and start one subagent with the task, that file, and the coding skill to load. It
reports every correctness bug and every breach of a firm rule it finds, the unsure ones too, each with the input or state that fails and a confidence. It does not filter: step 5 does. It runs while
you do the steps. Without a subagent, make a separate bug-only pass yourself.

## Levels

Only the user names a level ("/review loose #123", "a loose review of my branch"). With none named, report every breach and every likely problem. The levels add up:

- **`loose`**: broken behavior, and breaches of the firm and the unmarked rules.
- **`balanced`**: also a breach of a loose rule that costs every reader.
- **`strict`**: every breach, and your opinions.

A level sets what the report and the draft hold. It changes neither the depth nor what you look for, and in own work you still fix every breach you find.

## Findings

A finding is a **breach** (the coding rule and its cost here) or an **opinion** (no rule covers it; only at `strict`, or in a full review of own work with no level named). It is **blocking** when it
breaks behavior or a firm rule, and in own work also for any other breach. On someone else's PR, a comment that should not be there never blocks. A one-way door (a stored or released shape) is a
breach for the author, not a question for the user. A skip the author wrote down does not clear a breach of a firm or an unmarked rule; only the OK that rule needs does. (why: an author cannot grade
their own skip)

## Own work

Scope: the files you were given, else the branch diff from its merge-base, working tree included. For a PR that is not checked out, check it out as
[`references/others-pr.md`](references/others-pr.md#gather) does.

- **Fix, do not ask.** Own work is the user's branch, whether you or the user wrote the code. Fix each breach you find, of a loose rule too. Ask only about a redesign, a skip of a rule, or a fix that
  changes what the product does beyond the task.
- **A non-author reports only**: a subagent, or a cron run on someone else's branch. The user's ask overrides.
- **Redesign first.** When an overall finding means a different approach, fix no line it would replace, except broken behavior. Present the redesign and wait.
- **Opinions** go to the user to pick.

## Replies

The **git** skill fetches the round and posts. Triage each comment by merit and cost. A bot and a person get the same test.

- **It is right**, a small nit too: fix it. Fix a matter of taste too, when it is cheap and breaks no coding rule.
- **Push back once, only with evidence** of one of these: the comment is wrong (the line or run that disproves it), the case cannot happen (what prevents it), the fix breaks a coding rule (the rule),
  the fix costs more than the problem (both costs), or it is outside this PR (offer a follow-up). "Unlikely" and "by design" are not evidence.
- **Not sure**: read the code, then ask the reviewer.
- **They answer the pushback**: new evidence gets a new look. A human who insists on taste or a loose rule gets their way; on more than that, the user decides. A bot that repeats its point gets
  nothing more.
- **It asks for a decision** (a design choice, or a skip of a firm rule): the user decides, unless they told you to decide (e.g. watch-pr's `humans`); a skip of a firm rule always goes to the user.
  Change no code for it.

## Comment shape

Every comment a review posts (a reply on the user's PR, or a finding on someone else's) uses this shape and the **git** skill's voice:

````markdown
<emoji> **<label>:** <the point in one line: what you did, found, or ask>

**Why:** <one short paragraph: the failure or the cost, and the coding rule in plain words>.

```suggestion
<the code change, when there is one>
```
````

- **Label**: a [Conventional Comments](https://conventionalcomments.org) label with `(blocking)` or `(non-blocking)`, or `opinion` (never blocking). A reply on the user's PR uses `fixed in <sha>`,
  `keeping it`, `question`, or `decision needed`.
- **One emoji, first**, by outcome: 🔴 blocking, 🟡 non-blocking, 💭 opinion, ❓ question, ✅ fixed, ↩️ keeping it, 🧑‍⚖️ decision needed.
- **No level and no skill name**: the PR's readers have neither.
- **AI disclosure**: load the **ai-disclosure** skill; its line goes first in the summary and under the last line of every other comment.
- **One summary** holds the verdict and what is not about one line: the review body on someone else's PR, or one PR-level comment on the user's. For a problem in several places, comment once and list
  the other places.

## Attended and unattended

**Unattended**: no one can answer this turn (a cron, a trigger, an afk run, a background watch), or the user handed over the whole task ("get it done", "handle the reviews"). Act where a coding
rule decides; opinions and redesigns stay open, in the final report.

Posting, for someone else's PR and for replies (their fix commits included):

- **Attended: the user vouches first.** Keep the draft. List one line per item that will post, then ask each decision with the platform's question tool, or one "post these?". Push and post after their
  answers.
- **Unattended: replies post**, unless the run's ceiling blocks replies (e.g. afk). A review on someone else's PR posts only when the starting prompt says "post"; otherwise it goes to a file, named in
  the report.
- **A decision holds its own thread**, not the others. The report lists it.

## Compatibility

Assume everything below is present; do not probe for it.

Needs: `git`; `gh` (authenticated) for a PR; a subagent tool for the second reader of a full review (without one, make the bug-only pass yourself).
Hosts: Claude Code yes. Cursor yes. A sandbox without network: own work only (`gh` cannot reach GitHub).
