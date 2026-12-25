# Own work

The user's branch, whether you or the user wrote the code. You find problems and fix them. The default level is `strict`.

## Scope

The files you were given, else the branch diff from its merge-base, working tree included. A PR that is not checked out gets its own worktree, so the user's checkout stays as it is:
`gh pr checkout <pr> --worktree <folder outside the repo>`. Name that folder in the report, and keep it until its fixes are pushed.

## Fix

- **Fix, do not ask.** Fix each breach the [level](../SKILL.md#levels) holds, the needless comments and small nits too. Ask only about a redesign, a skip of a rule, a fix that changes what the
  product does beyond the task, or when you reach a [limit on fixes](../SKILL.md#limits-on-fixes).
- **A review writes no skip.** A loose rule is skipped by the author, who writes down what the skip costs while writing. A breach without that note gets its fix, also when you can name the cost of
  keeping it, and the report names what the fix removed.
- **Redesign first.** When a finding means a different approach, fix no line it would replace, except broken behavior. Present the redesign and wait.
- **Run the tests again** for what you fixed, and the changed path once more when a fix touched behavior.
- **Search again for the old facts**, with the search that found them, the words too, and read each hit that is left: one that still states the old fact as current gets its fix. (why: a second
  search for the digits alone finds nothing, and passes over the old fact in words)
- **Fixes stay in the working tree.** Commit or push only when the user asked, or when the task you are on opens the PR.
- **Not the author's agent?** A subagent, or a cron run on someone else's branch, reports only.

## Report

```markdown
### <✅ Ready for review | 🔴 Not ready> · [<branch>](<PR URL, else the repo's absolute path>)

<The worst open problem, in one sentence.>

**Needs you**

1. [<file>:<line>](<abs path>:<line>) <What fails, and when.> <The fix, or the question.>
2. Opinion: <option A> or <option B>?

Checked <n>/<N> files, <n> callers · `<command>` <result> · <n> findings: <n> fixed, <n> open, <n> dropped, <n> smaller ones left out
Not checked: <what, or "nothing">
```

- **A redesign is an item too**: say that the lines it would replace wait on the user's answer.
- **Part of another task** (coding's `H1`)? Give no report of its own: add only the items that need the user and the last two lines to that task's reply.
