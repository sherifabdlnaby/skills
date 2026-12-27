---
name: so-far
description: >
  Say where this chat stands: the goal, what is decided, the approach, what is open, and what is deferred.
  Load when the user says "so far" ("what's the goal so far?", "decisions so far?") or "in your own words".
license: MIT
argument-hint: "[goal|decided|approach|open|deferred]"
metadata:
  author: sherifabdlnaby
  version: "0.1.0"
---

# so-far

Say where this chat stands, so the user can check that you both understand it the same way. They are in the chat: they lost track of a long session, or they want to check you before work starts.

- **Read-only turn.** Change nothing and start nothing. End without a question and without a next step: the user reads, then says what comes next.
- **Where things stand, not what happened.** No story of the chat and no list of the steps you took.
- **In your own words.** Restate, never quote the user back. (why: a quote hides a misunderstanding, and finding one is the point)

## The five lists

In this order, each under its own heading:

1. **Goal**: what the user wants and the problem behind it, in one or two sentences.
2. **Decided**: one line per decision. Mark each one you took without the user as yours.
3. **Approach**: how the work goes: the method and the rules the user set for it.
4. **Open**: each decision not made yet, with your pick. With none, write "Nothing open".
5. **Deferred**: what was put off on purpose, and until when.

- **A narrow ask gets a narrow answer.** `$ARGUMENTS` or the user's words name the lists they want: "goal so far?" returns the goal alone.
- **Only the goal exists yet?** Give the goal and stop.
- **One line per item, and each line stands alone**: name the thing, and link the PR, file, or page it is about. No "as above".
- **Drop an empty list**, except Open.
