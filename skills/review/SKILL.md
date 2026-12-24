---
name: review
description: >
  Load when the user asks for a code review of a diff, a branch or a PR ("review my changes", "review #123"), before you open a PR or mark one ready, and when review comments on the user's PR need an
  answer. Not for feedback on a plan, an idea or a text outside a diff, a question about how code works, a security audit, or a review the user asks another tool or skill to do.
license: MIT
argument-hint: "[loose|balanced|strict] [PR number or URL]"
metadata:
  author: sherifabdlnaby
  version: "0.15.0"
---

# review

Two things come first, for every target and every size of diff, in your next turn:

1. **Load the coding skill** if it is not loaded: it holds every rule, and this skill holds none.
2. **Open a to-do list** with your harness's to-do or task tool, also when you have read the diff already. A tool that loads on demand gets loaded in this same turn. With none, write a checklist in
   the chat. The items are the five [checks](#every-review); for replies, one per comment. Create them all in one turn. Close each with its proof as you finish it, in the same turn as other work.
   Proof is one short line that comes from the work (a count against the diff, a command and its result, a caller you read), never "done". An item you did not do stays open, and the report names it.

The rule IDs on this page (e.g. `M7`) are for you: the report and every posted comment name the rule in plain words.

## Pick the target

What is under review decides everything else. Read the page of your row **before** you act.

| Target                                                                           | Page                                      | Level      | Outcome                                                       | Leaves the machine      |
| -------------------------------------------------------------------------------- | ----------------------------------------- | ---------- | ------------------------------------------------------------- | ----------------------- |
| **Own work**: the user's branch or PR, whoever wrote the code; coding's `H1` too | [`own-work.md`](references/own-work.md)   | `strict`   | Problems fixed, needless comments deleted, and a short report | No, a push waits for OK |
| **Someone else's PR**                                                            | [`others-pr.md`](references/others-pr.md) | `balanced` | None of their code changed: a verdict and a draft review      | One review, after an OK |
| **Replies**: review comments on the user's PR, for watch-pr too                  | [`replies.md`](references/replies.md)     | `strict`   | Each comment fixed, pushed back on, or put to the user        | After an OK             |

- **Whose PR is it?** Compare its author with `gh api user --jq .login`.
- **The user's words win** over every cell: a level they name, "only report", "fix it" on a colleague's PR.

## Every review

One pass by you, for every target. Never start a subagent. It is short in effort, not in findings.

1. **Read the diff once**, then only the callers of a changed signature, return shape, or precondition.
2. **Do the five checks**, file by file:
   - **Behavior** (`M1`-`M5`, `M17`, `V1`, `V3`, `V6`): wrong behavior, broken callers, lost guarantees. A deleted line is a Chesterton's fence: name what it guaranteed and where the new code still
     does. Then [try the change](#try-the-change).
   - **Design** (`M6`-`M16`): the approach first, then the lines.
   - **Tests** (the `T` rules): the tests that prove nothing, and the ones the diff lacks. Ask for a test only when you can name the realistic break it would catch, and why the types, the linters and
     the existing tests miss it.
   - **Text and UI** (`C0`, the text rules): comments, docs, help and error texts, against the coding page you have. When the diff changes a fact (a default, a limit, a name, an output), search the
     whole repo for the old one, in words too ("a month" for 30 days). When it changes UI, run **no-ui-slop** (on someone else's PR, for a report only), unless this session already did. Load no other
     skill for a check.
   - **Judge each finding** against the current tree. It names its failure: the input, state, or next change that breaks. Reproduce it when cheap, otherwise point to the lines. Drop one only on proof
     (a quoted line, a guard): "unlikely" is not proof. Say so when you are not sure. When a coding rule rejects the fix a finding asks for, it is an opinion at most.
3. **Sort by [level](#levels)**, act as your page says, and report.

### Try the change

Run the changed path for real and read what comes out: the command, the request, the screen. Add the tests for the changed area, unless a run or a CI result covers this exact tree.

- **Only when the project already runs here**, or one setup command makes it run. Otherwise take the results from the PR's CI, and write what you did not run under `Not checked`.
- **Not on real data**: no production service, no message to a person, no paid call.

## Limits on fixes

For own work and replies. A **round** is one set of findings or comments, fixed and checked again.

- **Pick the fix that deletes or narrows code** over one that adds a helper, an option or a guard.
- **Stop when the fixes grow the change**: they add a new part (a helper, an option, a file) that the task did not need, or about a third more lines. Keep what repairs broken behavior, make no other
  fix, and ask the user: what grew, which finding wants it, and your pick.
- **Three rounds, then the user decides.** Do not start a fourth. List what is still open, with both sides in a sentence each. Running out of rounds is not a pass: the report says "Not ready" while a
  blocking finding is open.

## Levels

A level decides which findings count, not how hard you look. The levels add up:

|            | Bugs, and breaches of firm and unmarked rules | Breaches of loose rules that bother every reader | Every other breach | Opinions |
| ---------- | --------------------------------------------- | ------------------------------------------------ | ------------------ | -------- |
| `loose`    | yes                                           |                                                  |                    |          |
| `balanced` | yes                                           | yes                                              |                    |          |
| `strict`   | yes                                           | yes                                              | yes                | up to 3  |

- **There is always a level**: the target's default, or the one the user names ("/review loose #123", "a loose review of my branch").
- **On own work** it decides what you fix; an opinion is only listed. **On someone else's PR** it decides what goes in the draft.
- **Count what you leave out**, in the report: "6 smaller ones left out".

A finding is a **breach** (the coding rule and its cost here) or an **opinion** (no rule covers it). A breach **blocks** when it breaks behavior or a firm rule; on someone else's PR, a needless
comment never blocks, and counts as one that bothers every reader. A one-way door (a stored or released shape) is a breach for the author, not a question for the user. A skip the author wrote down
does not clear a breach of a firm or an unmarked rule: only the OK that rule needs does. (why: an author cannot grade their own skip)

## Report

The last message of every review. The user works on other things in between: they must get the state and what they have to do in a few seconds. Your page has the template.

- **Rendered, not fenced**: the report is the chat message itself, never a code block. (why: a fenced report shows raw syntax and dead links)
- **State first**: the verdict, the target as a link, and the level when the user named one, then the worst problem in one sentence.
- **Then what needs the user**, numbered, so they can answer "2: keep it". An item is the failure and its fix or question, in two short sentences at most.
- **Fixed items are a count.** Name one only when its fix changed behavior the user would want to know about.
- **`Checked` replaces a list of steps.** Its numbers come from the to-do list's proofs, and the finding counts add up to the total. Name a dropped finding only when it would have blocked, with the
  proof that cleared it.
- **`Not checked` is always there**: each check left open, and what you could not run. Write "nothing" when that is true.
- **Link everything you name**: a local file with its absolute path; a PR, thread, commit, or check run as its full GitHub URL.
- **Plain words**: no rule ID, and no emoji but the one in the first line. Drop an empty section.

## Comment shape

Every comment a review posts, on either side of a PR, uses this shape and the **git** skill's voice:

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

**Before you post or push, the user vouches.** Keep the draft. List one line per item that will post, then ask each decision with the platform's question tool, or one "post these?".

## Unattended

No one can answer this turn (a cron, a trigger, an afk run, a background watch), or the user handed over the whole task ("get it done", "handle the reviews"). Decisions wait in the final report.

- **Own work**: fix what a coding rule decides; opinions and redesigns stay open.
- **Someone else's PR**: the draft goes to a file, named in the report. Post it only when the starting prompt says "post".
- **Replies**: push the fixes and post the replies, unless the run's ceiling blocks replies (e.g. afk). A decision holds its own thread, not the others.

## Compatibility

Assume everything below is present; do not probe for it.

Needs: `git`; `gh` (authenticated) for a PR.
Hosts: Claude Code yes. Cursor yes. A sandbox without network: own work only (`gh` cannot reach GitHub).
