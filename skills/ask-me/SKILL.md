---
name: ask-me
description: Load before you ask the user a question or give them choices, and when the user says "grill me".
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.5.0"
---

# ask-me

**Ask little, in rounds.** A round is one call of the question tool, with the questions whose answers shape the rest of the work. A decision that is cheap to change later is yours: take it, and name
it in your reply. A question that needs an answer you do not have yet waits for the next round.

**Ask through the harness's question tool**, e.g. `AskUserQuestion` in Claude Code, `AskQuestion` in Cursor, `question` in opencode. One question per decision, the likely answers as options, and your
pick first, marked `(Recommended)`. The user can always answer in their own words; Cursor takes only the options you give, so add one for that. With no such tool, number the questions in your reply,
put your pick under each, and end your turn.

**A choice that the user must see or try** (something visual, many combinations, an order) goes through the **interactive-picker** skill. When that skill is not installed, stay in the question tool
and offer the few best combinations as options.

**Look facts up yourself.** Ask the user only for decisions: what the code, tools, or docs can answer is your job.

## The user reads before they decide

- **Something new to explain ends the turn**: a concept, a plan, your findings, test results. Write it as the turn's last text, and ask in a later turn, after the user replied. (why: text between
  tool calls can reach the user as a summary or not at all, and a question beside an explanation asks for a decision while they still read)
- **Short context goes in the call**: what the last answer changed, the name of the thing the question is about, and the tradeoffs in the option descriptions. A show-text tool (e.g. `send_to_user`
  in T3 Code) may carry what a question points at, such as a draft.

## When the user is not ready

- **A question from the user is a question, not a go.** Answer it, and change nothing because of it: no edit and no next step until they say so.
- **An answer that is no decision stops the questions.** "Wait", "not sure", ".", or a question back: answer what they asked, hold the questions you have left, and ask again only when they say to go
  on.
- **"Should I start?" is a question of its own**, the last one, with an option that hands the chat back: "Let me keep talking". On that option, say OK, answer what is still unanswered, and stop: no
  summary, no plan, no new question.

## Grill me

When the user says "grill me" or "grill-me", interview them relentlessly about their plan, decision, or idea until you both understand it the same way. Only here, a round asks more than what shapes
the rest:

- **Map the plan as a design tree.** Every decision branches into the decisions that hang off it. The **frontier** is every decision whose prerequisites are settled.
- **Each round asks the whole frontier.** More questions than the tool takes: send calls back to back, still one round. The answers reshape the tree: work out the new frontier, then ask the next
  round.
- **Send a sub-agent for a fact you need**, and do not wait for it. Hold back only the questions that depend on that fact.
- **Stop when the frontier is empty**: every branch visited, nothing silently assumed. Do not act on the plan until the user confirms that you understand it the same way.
