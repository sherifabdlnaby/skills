# Replies

Review comments on the user's PR. The **git** skill fetches the round and posts the replies; this page decides what each one says. Take every comment, a nit too, by merit and cost. A bot and a person
get the same test.

**Open the to-do list**, if it is not open: one item per comment. Close each with what you did and its proof.

## Decide

- **It is right**: fix it. Fix a matter of taste too, when it is cheap and breaks no coding rule.
- **Push back once, only with evidence** of one of these: the comment is wrong (the line or run that disproves it), the case cannot happen (what prevents it), the fix breaks a coding rule (the rule),
  the fix costs more than the problem (both costs), or it is outside this PR (offer a follow-up). "Unlikely" and "by design" are not evidence.
- **It asks for a test**: add it when it would catch a realistic break that the types, the linters and the existing tests miss. Else push back, and name what already covers the case, or why a break
  there costs little.
- **Not sure**: read the code, then ask the reviewer.
- **They answer the pushback**: new evidence gets a new look. A human who insists on taste or a loose rule gets their way; on more than that, the user decides. A bot that repeats its point gets
  nothing more.
- **It asks for a decision** (a design choice, or a skip of a firm rule): the user decides, unless they told you to decide (e.g. watch-pr's `humans`). A skip of a firm rule always goes to the user.
  Change no code for it.

**Mind the [limits](../SKILL.md#limits-on-fixes)**: a round here is one set of comments and the push that answers it. Count the rounds already on the PR.

Then run the five [checks](../SKILL.md#every-review) on the fixes you made, not on the whole PR again. Reply in the [comment shape](../SKILL.md#comment-shape).

## Report

```markdown
### 💬 [#<n> <title>](<PR URL>) · <n>/<N> threads answered · <pushed [<sha>](<commit URL>) | not pushed>

**Needs you**

1. [<thread, in one line>](<thread URL>) <The decision: A or B?>

**Pushed back**

2. [<thread, in one line>](<thread URL>) <The cost, in one sentence.>

<n> fixed · `<command>` <result>
Not checked: <what, or "nothing">
```
