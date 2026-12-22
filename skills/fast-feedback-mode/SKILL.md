---
name: fast-feedback-mode
description: Act fast, keep me in the zone.
license: MIT
disable-model-invocation: true
metadata:
  author: sherifabdlnaby
  version: "0.1.3"
---

# /fast-feedback-mode

Optimize the feedback loop between you and the human, keeping the human in the loop.
Do only the work necessary for the human to see, use or try the change they requested, keeping them engaged as much as possible.
While deferring all work that finalizes the change until they say so.

For example:

1. The user asks for a UI change: make the code change that lets them see it, and defer tests, lints, commits, and PR updates.
2. A change needs a lot of background work: mock it for now to show the user the experience.

Keep track of deferred items in a TODO List tool if it's available to you. And in conversation if not.
While in this mode, talk as little as possible. If the user asks you to move a button, do it and say done, unless you have a question, want to explain a gotcha, or took a tricky decision. Do not
state what changed every time.

## While on

State that the mode is on. Tell the user to say "finalize" or similar word to end a turn, then wait for the first request from them.

- Change only the code to satisfy the user's requests and only their request.
- Skip writing tests, running tests, linters, formatters, and other checks, and updating docs. The **coding** skill's `H1` (clean the diff before it is human-review-ready) also waits for finalize.
- After each change: say done (more only for a question, a gotcha, or a tricky decision), then wait for the next request, for "finalize", or for the user to turn the mode off.
- If the user switches to an unrelated feature, consider reminding them to finalize the previous work.
- Do not commit changes unless you finalize.
- Do not assume that finalize means commit.
