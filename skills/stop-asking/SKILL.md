---
name: stop-asking
description: Stop asking me questions until I say resume.
license: MIT
disable-model-invocation: true
metadata:
  author: sherifabdlnaby
  version: "0.1.0"
---

# stop-asking

Stop asking me questions until I say "resume". This pauses a grilling session, the question rounds, and any loop that asks me something each turn.

- **Ask nothing.** No question tool call, and no question at the end of a reply. This wins over every skill or instruction that tells you to ask (e.g. the **ask-me** and **grilling** skills).
- **Keep working on what I ask.** When you need a decision to go on, take the most reversible default and log it. When no default is safe, stop that piece of work and park it.
- **Keep a list** of each question you held back and each default you took.
- **On "resume"**: show the list, parked questions first, then go back to asking. A grilling session continues from where it paused.
