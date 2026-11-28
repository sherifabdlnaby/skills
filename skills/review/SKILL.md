---
name: review
description: >
  Load when asked to review a diff, a branch or a PR, before your own work is human-review-ready (a PR, a draft too), or when review comments on the user's PR need an answer.
  Sets how hard to apply the coding skill's rules.
license: MIT
argument-hint: "[loose|balanced|strict] [PR number or URL]"
metadata:
  author: sherifabdlnaby
  version: "0.8.1"
---

# review

**Load the coding skill now** if it is not loaded: it holds every rule, and this skill holds none. A finding cites the ID of the coding rule it breaks (e.g. `M7`); it does not restate it.

## Use

The ask picks the use; `$ARGUMENTS` may add a level and a PR.

- **Own work** (review my work, coding's `H1`): `strict`. See [Own work](#own-work).
- **Someone else's PR**: `balanced`. Read [`references/others-pr.md`](references/others-pr.md) **before** you act.
- **Replies** (answer the review comments on the user's PR, e.g. for watch-pr): `balanced`. See [Replies](#replies).

## Every review

Own work and someone else's PR run every step. Replies run only step 5, with no subagent.

1. **Correctness, in a fresh context.** Save the diff to a file and start one subagent with the task and that file. Tell it to focus on correctness: wrong behavior, broken callers, lost
   guarantees, each with the input or state that fails. It runs while you do the next steps. Without a subagent tool, make a separate bug-only pass yourself.
2. **Comments and docs**, unless this session already did them. Run **no-comments** and **no-docs** on the diff under review, at every level. At `strict`, no-comments runs its comment-sicko
   subagent; at `loose` and `balanced`, load them anyway and tell no-comments to do the pass in its own context. A non-author asks both for a report only.
3. **Past the diff.** A deleted line is a Chesterton's fence: name what it guaranteed and where the new code still does. For a changed signature, return shape, or precondition, read its callers.
4. **Tests.** Hold the diff's tests, and the ones it lacks, to coding's Tests rules, and run the tests for the changed area. When it is cheap, break the code a new test covers (flip a condition,
   return a constant), run it, and revert at once: a test that still passes is tautological.
5. **Name the failure, then judge.** Check each finding, the subagent's too, against the current tree. Each finding names its failure: the input, state, or next change that breaks. Reproduce it when
   cheap; otherwise point to the lines. Drop a finding only on proof (a quoted line, a guard); "unlikely" is not proof. When a coding rule rejects the fix a finding asks for, the finding is an opinion
   at most. Then judge it at the level.

## Levels

Every coding rule applies at every level. The level sets how costly a breach must be to fix after merge before you raise it:

- **One-way door**: persisted state, migrations, released behavior others rely on (an API, a CLI flag, a config key, an event), a structure later changes must work around. A doc or a name
  that describes one is a two-way door.
- **Two-way door**: a rename or refactor an agent sweeps in one pass.

coding's change groups map to the doors: Behavior and contracts is often a one-way door, Design becomes one once other code builds on it, Readability is a
two-way door.

The levels add up:

- **`loose`**: broken behavior and one-way doors, when you are sure.
- **`balanced`**: also likely findings, and two-way breaches that cost every reader time. One finding per pattern, its sites named.
- **`strict`**: every breach, and your opinions.

A finding is a **breach** (the rule and its cost here) or an **opinion** (no rule covers it; `opinion:`, `strict` only, never blocks). It is **overall** (the approach, the scope, a missing piece)
or **inline**. It is **blocking** when it breaks behavior or is a one-way door; at `strict`, every breach in code you wrote blocks.

The report starts with the verdict or the state, then each blocking finding in one line, overall first. Point to the draft, file, or commit for the rest. Leave out what passed.

## Own work

Scope: the files you were given, else the branch diff from its merge-base, working tree included. For a PR that is not checked out, check it out as
[`references/others-pr.md`](references/others-pr.md#gather) does.

- **The author fixes, a non-author reports.** You wrote the code: fix each breach. You did not (a subagent, a cron run on someone's branch): report only. The user's ask overrides.
- **Redesign first.** When an overall finding means a different approach, fix no line it would replace, except broken behavior. Present the redesign and wait.
- **Opinions** go to the user to pick.
- **Review note**, one short block: the level, what was fixed, what is open, the opinions.

## Replies

The **git** skill fetches the round and posts. Triage each comment, by merit and cost, as a finding at the level. A bot and a person get the same test.

- **You would raise it**: fix it. A right nit costs less to fix than to argue.
- **You would not**: push back once, with the cost; when it asks to break a coding rule, name the rule. On a two-way door (taste, style), follow the reviewer if they insist.
- **"Handle this corner case"**: name the input that reaches it. Reachable: fix it, with a test. Not reachable: push back per `M9`, and offer a follow-up.
- **It asks for a decision** (a design choice, a one-way door): the user decides, unless they told you to decide (e.g. watch-pr's `humans`). Change no code for it.

## Attended and unattended

**Unattended**: no one can answer this turn (a cron, a trigger, an afk run, a background watch), or the user handed over the whole task ("get it done", "handle the reviews"). Act where a coding
rule decides; opinions and redesigns stay open, in the final report.

Posting, for someone else's PR and for replies (their fix commits included):

- **Attended: the user vouches first.** Keep the draft. List one line per item that will post, then ask each decision with the platform's question tool, or one "post these?". Push and post after their
  answers.
- **Unattended: replies post**, unless the run's ceiling blocks replies (e.g. afk). A review on someone else's PR posts only when the starting prompt says "post"; otherwise it goes to a file, named in
  the report.
- **A decision holds the round.** While one thread waits on the user, nothing in that round posts. The report lists the decision and the ready replies.
