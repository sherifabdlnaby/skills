---
name: afk-soon
description: Ask questions first, then afk. Load when the user says "afk soon".
license: MIT
argument-hint: "[max questions] (default 5)"
metadata:
  author: sherifabdlnaby
  version: "0.3.0"
---

# afk-soon

I'm leaving shortly. Two phases:

1. **While I'm here**: read the task, then ask the clarifying questions worth asking, batched, highest-leverage first. Follow-ups are fine while I keep answering.
   - **Budget:** a number in `$ARGUMENTS` is the most questions I will answer, follow-ups included. With no number, the budget is 5; go over it only when the task needs more, and say how many and why
     in the first round.
2. **When I stop answering or say I'm off**: load and apply the **afk** skill, or the posture variant given alongside (the **afk-careful** or **afk-yolo** skill).
