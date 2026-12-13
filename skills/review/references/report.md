# Report

The last message of every use. The user works on other things in between: they glance at it, then open only what they need.

The templates below show a shape, not a form. Keep what this list fixes; drop an empty section, rename one, or add one when the review needs it.

- **Rendered, not fenced.** The report is the chat message itself, never a code block. (why: a fenced report shows raw syntax and dead links)
- **The first line is the state**: the verdict, the target as a link, the level.
- **Emojis on headers only**: the first line and the section headers. Lines inside a section carry none.
- **Link everything you name.** A local file as `[a.ts:12](/abs/path/a.ts:12)`, with its absolute path. A PR, thread, commit, or check run as its full GitHub URL. A file of
  someone else's PR as its GitHub URL at the head SHA (why: the review worktree is removed at the end).
- **Steps n/N proves the run.** N is the steps this use runs, n the ones done. One bullet per step with its evidence: the command, a count, what it found. A skipped step says why and does not
  count in n. (why: the user cannot see the run; the evidence is the only proof it happened)
- **Number every item the user acts on**, so they can answer "2: keep it".
- **Rule IDs appear here only**, never in a posted comment ([Comment shape](../SKILL.md#comment-shape)).
- **Leave out what passed.** Detail goes to the draft file, linked.

## Own work

Steps: the five of [Every review](../SKILL.md#every-review), then `V3` (the changed path run on the real artifact).

```markdown
### <✅ Ready for review | 🔴 Not ready> · strict · [<branch>](<PR URL, else the repo's absolute path>)

**🔍 Steps <n>/6**
- correctness: <what the subagent or pass found>
- no-comments, no-docs, no-ui-slop: <result>
- past the diff: <callers read, what they need>
- tests: `<command>` <result>; no-tests: <result>
- findings checked: <n kept>, <n dropped and the proof>
- `V3`: <what ran, what it showed>

**🙋 Needs you**
1. opinion: <option A> or <option B>
2. redesign: <one line>; the lines it would replace wait on you

**🔧 Fixed**
- [<file>:<line>](<abs path>:<line>) <one line> (`<rule ID>`)

**🔴 Open**
- [<file>:<line>](<abs path>:<line>) <one line> (`<rule ID>`)
```

## Someone else's PR

Steps: the five of [Every review](../SKILL.md#every-review), as [`others-pr.md`](others-pr.md#gather) runs them.

```markdown
### <🟢 Approve | 🔴 Request changes | 💬 Comment> · [#<n> <title>](<PR URL>) by <author> · balanced

**🔍 Steps <n>/5**
- correctness: <result>
- comments and docs: <result>
- past the diff: <result>
- tests: `<command>` <result>
- findings checked: <n kept>, <n dropped and the proof>

**🚫 Blocking**
1. overall: <one line> (`<rule ID>`)
2. [<file>:<line>](<GitHub URL at head SHA>#L<line>) <one line> (`<rule ID>`)

**🙋 Needs your hands**
- CI [<check>](<run URL>): <cause>
- manual check: <what>
- missing proof: <what>

**📝 Description vs code**
- matches: <claim>
- not in the diff: <claim the diff does not keep>
- not in the description: <change the description does not mention>

**🧭 The PR**: <one line on what it does>. Start at [<file>](<GitHub URL>); risk in <where>.

**📤 Draft**: <n> comments in [<file name>](<abs path>). Post?
```

**Description vs code** walks each claim in the author's description and each change in the diff. A claim the diff does not keep, and a change the description does not mention, are each an
overall finding.

The draft file holds the rest: the PR's description rewritten from the diff in the **git** skill's PR-body shape, for the user to read, not to post; then the findings, overall first, each drafted as
it will post.

## Replies

Steps: per thread, triaged; per fix, tested; per reply, posted.

```markdown
### 💬 Round <n> · [#<n> <title>](<PR URL>) · pushed [<sha>](<commit URL>)

**🔍 Steps**
- triaged <n>/<N>
- fixes tested <n>/<n>
- replies posted <n>/<N>

| #   | Who     | Thread                     | Outcome                        |
| --- | ------- | -------------------------- | ------------------------------ |
| 1   | <login> | [<one line>](<thread URL>) | fixed in [<sha>](<commit URL>) |
| 2   | <login> | [<one line>](<thread URL>) | keeping it: <cost>             |
| 3   | <login> | [<one line>](<thread URL>) | decision needed: <A> or <B>    |

**⏸️ Holding**: <n> replies wait on 3.
```
