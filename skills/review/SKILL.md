---
name: review
description: >
  Load when asked to review a diff, a branch or a PR, before you hand off your own work, or when review comments on the user's PR need an answer.
  Sets how hard to apply the coding skill's rules.
license: MIT
argument-hint: "[loose|balanced|strict] [PR number or URL]"
metadata:
  author: sherifabdlnaby
  version: "0.5.0"
---

# review

**Load the coding skill now** if it is not loaded, before you read the diff: it holds every rule, and this skill holds none. This skill sets how hard to apply them. A finding names the coding rule it
breaks and does not restate it.

## Use

`$ARGUMENTS` may hold a level and a target. The target, or the task that loaded this skill, picks the use and the default level:

- **Own work** (no PR, or the user's PR with no open review threads): `strict`. See [Own work](#own-work).
- **Someone else's PR**: `balanced`. Read [`references/others-pr.md`](references/others-pr.md) **before** you act.
- **Replies** (review comments on the user's PR, e.g. handed over by watch-pr): `balanced`. See [Replies](#replies).

## Every review

Replies run only the last step, on each comment.

1. **Correctness, in a fresh context.** Start one subagent with only the task and the diff, and tell it to focus on correctness. It looks for bugs: wrong behavior, broken callers, lost guarantees,
   each with the input or state that fails. Run it in parallel with the next steps; its findings join yours at the last step. Without a subagent tool, make a separate bug-only pass yourself.
2. **Comments and docs**, unless this session already did them. Run the **no-comments** and **no-docs** skills at every level. At `strict`, no-comments runs its comment-sicko subagent, a
   fresh reader the author cannot bias. At `loose` and `balanced`, tell no-comments to do the pass in this context, without the subagent. A reviewer (not the author) asks both for a report
   only: findings, no edits.
3. **Past the diff.** A deleted line is a Chesterton's fence: name what it guaranteed and where the new code still does. For a changed signature, return shape, or precondition, read its callers.
4. **Tests.** Hold the diff's tests, and the ones it lacks, to coding's Tests rules. Run them. When it is cheap, break the code a new test covers (flip a condition, return a constant):
   a test that still passes is tautological, a finding.
5. **Name the failure, then raise.** Each finding names its failure: the input, state, or next change that breaks. Reproduce it when that is cheap (a test, a command); otherwise point to the lines
   that show it. Drop a finding only on proof (a quoted line, a guard). "Unlikely" is not proof. The fix it asks for obeys coding too: when a rule rejects that code (a guard the spec does not demand),
   the finding is an opinion at most. Then judge it at the level.

## Levels

Every coding rule applies at every level. The level sets how much a breach must cost before you raise it. Cost is the work to change it after merge:

- **One-way door**: persisted state, migrations, released contracts (an API, a CLI flag, a config key, an event), a structure that later changes must work around.
- **Two-way door**: a rename or refactor that an agent sweeps in one pass.

The levels add up:

- **`loose`**: broken behavior and one-way doors, when you are sure.
- **`balanced`**: also likely findings, and two-way breaches that cost every reader time. One finding per pattern, its sites named.
- **`strict`**: every breach, and your opinions.

A finding is:

- A **breach** (the rule, and its cost here) or an **opinion** (no rule covers it; prefixed `opinion:`, `strict` only, never blocks).
- **Overall** (the approach, the scope, a missing piece) or **inline** (on a line). Overall first, the rest by cost.
- **Blocking** when it breaks behavior or is a one-way door. At `strict`, every breach blocks.

The report is for a reader who decides from its first lines: the verdict or the state, then each blocking finding in one line. Name the draft, file, or commit that holds the detail, and do not
repeat it. Leave out what passed and what you checked.

## Own work

Scope: the files you were given, else the branch diff from its merge-base, working tree included. Review in the current checkout.

- **The author fixes, a non-author reports.** You wrote the code: fix each breach. You did not (e.g. a subagent, a cron run on someone's branch): report and edit nothing. The user's ask
  overrides.
- **Redesign first.** When an overall finding means a different approach, fix no line it would replace, except broken behavior: fix that now. Present the redesign and wait.
- **Opinions** go to the user to pick.
- **Handoff note**, one short block: the level, what the review fixed, what is open (overall first), the opinions.

## Replies

The **git** skill fetches the round and posts. Here, triage each comment as a finding at the level:

- **You would raise it**: fix it.
- **You would not**: push back with the cost. When it asks to break a coding rule, name the rule.
- **It asks for a decision** (a design choice, a one-way door): the user decides. Change no code for it, give the user the options, and leave the thread open.

Common cases:

- **A nit that is right and cheap**: fix it. A fix costs less than a thread.
- **A nit of taste, or against the repo's style**: push back once and name the style. It is a two-way door, so follow it if they insist.
- **"Handle this corner case"**: name the input that reaches it. Reachable: fix it, with a test. Not reachable: push back per coding's speculative edge cases rule (how likely, what the code
  costs), and offer a follow-up.
- **A bot's corner case**: the same test, on merit only.

## Posting

For someone else's PR and for replies: what a person will read.

- **Attended: the user vouches first.** Keep the draft. Give the user one line per item that will post, then put each open call to them with the ask-user tool; with nothing open, ask one
  "post these?". Post after their answers, with their changes.
- **Unattended:** replies on the user's PR post. A review on someone else's PR posts only when the prompt that started the run says to post; otherwise it goes to a file, named in the report.
- **A decision holds the round.** While one thread waits on the user's decision, nothing in that round posts, attended or not. The report lists the decision and the ready replies.

## Unattended

No one can answer this turn (a cron, a trigger, an afk run, a background watch), or the user handed over the whole task to finish without them ("get it done", "handle the reviews"). Act where a
coding rule decides. What a use sends to the user (an opinion, a redesign) stays **open**: unapplied, and in the final report.
