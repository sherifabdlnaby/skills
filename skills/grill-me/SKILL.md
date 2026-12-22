---
name: grill-me
description: Interview me about a plan. Load when the user says "grill me".
license: MIT
metadata:
  author: sherifabdlnaby
  forked-from: mattpocock/skills
  version: "0.2.1"
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the
whole frontier in one round, then wait for the user's answers before the next round.

**Put every round through the harness's ask-the-user tool.** Whatever this harness names it: `AskUserQuestion` in Claude Code, `AskQuestion` (`cursor/ask_question`) in Cursor, `question` in opencode.
Each frontier question becomes one question in the call, its candidate answers become the options, and the recommended option goes first, labelled `(Recommended)`. A frontier wider than the tool's
question cap goes out as back-to-back calls, still one round.

**Every question stays answerable off-list.** Claude Code and opencode already offer free text beside the options, and Claude Code rejects an explicit "Other", so add nothing there. Cursor accepts
only the options it is handed, so give it one that invites a custom answer.

**Put nothing the user must read between tool calls.** It can come back as thinking, and the user sees a summary or nothing. Short context goes in the call: the question text carries what the last
round changed, the option descriptions carry the tradeoffs. A long explanation is the turn's last text, and the round goes out in the next turn, unless the harness has a show-text tool (e.g.
`send_to_user` in T3 Code): then send the explanation with it and ask in the same turn. The `ask-me` skill, when installed, has the details.

**Without such a tool, ask in the reply itself.** Number the questions and put your recommended answer under each one. This is what a missing tool falls back to, not a style to pick when you have one.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question
whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (the filesystem, a tool), look it up yourself; don't ask the user for anything you could
look up. Give a wide search to a background sub-agent, and don't block on it: a running search is an unsettled prerequisite, so only the questions downstream of it wait for its report; ask the rest
of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared
understanding.
