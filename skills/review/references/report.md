# Report

The last message of every use. The user works on other things in between: they must get the state and what they have to do in a few seconds.

- **Rendered, not fenced.** The report is the chat message itself, never a code block. (why: a fenced report shows raw syntax and dead links)
- **State first**: the verdict, the target as a link, and the level when the user named one, then the worst problem in one sentence.
- **Then what needs the user**, numbered, so they can answer "2: keep it". An item is the failure and its fix or question, in two short sentences at most.
- **Fixed items are a count.** Name one only when its fix changed behavior the user would want to know about.
- **At most three opinions**, the ones worth the user's time.
- **The `Checked` line replaces a list of steps.** Its numbers come from the to-do list's proofs. The file total is the number of files in the diff, and the finding counts add up to the total. Name a
  dropped finding only when it would have blocked, with the proof that cleared it.
- **`Not checked` is always there**: each step left open, and what you could not run. Write "nothing" when that is true.
- **Link everything you name.** A local file as `[a.ts:12](/abs/path/a.ts:12)`, with its absolute path. A PR, thread, commit, or check run as its full GitHub URL. A file of someone else's PR as its
  GitHub URL at the head SHA (why: the review worktree is removed at the end).
- **Plain words**: no rule ID, and no emoji but the one in the first line.
- **Show what matters, count the rest.** On someone else's PR, the message lists what blocks and gives the number of smaller findings; the draft file holds every one of them. Never drop a finding to
  keep the report short.
- **Drop an empty section.** A clean review is the first line, `Checked`, and `Not checked`.
- **Loaded by another skill** (e.g. coding's `H1`)? Add only the items that need the user and the last two lines to that work's own reply.

## Own work

```markdown
### <✅ Ready for review | 🔴 Not ready> · [<branch>](<PR URL, else the repo's absolute path>)

<The worst open problem, in one sentence.>

**Needs you**

1. [<file>:<line>](<abs path>:<line>) <What fails, and when.> <The fix, or the question.>
2. Opinion: <option A> or <option B>?

Checked <n>/<N> files, <n> callers · `<test command>` <result> · <n> findings: <n> fixed, <n> open, <n> dropped
Not checked: <what, or "nothing">
```

A redesign is an item too: say that the lines it would replace wait on the user's answer.

## Someone else's PR

```markdown
### <🟢 Approve | 🔴 Request changes | 💬 Comment> · [#<n> <title>](<PR URL>) by <author>

<What the PR does and its worst problem, in one or two sentences.>

**Blocking**

1. [<file>:<line>](<GitHub URL at head SHA>#L<line>) <What fails, and when.> <The fix.>

**Needs you**

2. <A failed CI check, a manual check, or missing proof, linked.>

Checked <n>/<N> files, <n> callers · `<test command>` <result> · <n> findings: <n> blocking, <n> not, <n> dropped
Not checked: <what, or "nothing">
Draft: these and <n> smaller findings, in [<file name>](<abs path>). Post?
```

Compare the author's description with the diff. A claim the diff does not keep, and a change the description does not mention, are each an overall finding. Do not list what matches.

The draft file holds every finding, the ones on the whole PR first, each drafted as it will post.

## Replies

```markdown
### 💬 [#<n> <title>](<PR URL>) · <n>/<N> threads answered · pushed [<sha>](<commit URL>)

**Needs you**

1. [<thread, in one line>](<thread URL>) <The decision: A or B?>

**Pushed back**

2. [<thread, in one line>](<thread URL>) <The cost, in one sentence.>

<n> fixed · `<test command>` <result>
Not checked: <what, or "nothing">
```
