---
name: recap
description: Catch me up on this chat from the last thing I knew. Load when the user says "catch me up" or "recap".
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.3.0"
---

# recap

Catch the user up on what changed in this chat since the last thing they knew, then lay out every call waiting on them so they can make it from this reply alone.

## Find where they stopped

The recap starts at **the last thing the user knew**, not at their last message. Read back through the chat for it:

- **A message that discusses your findings, or decides the next step with you**, shows they read up to there.
- **An approval** shows they saw the one thing they approved.
- **A short steer, an answer, or a new task** ("check mobile too") shows nothing: they may have read none of your updates.
- **Not sure?** Start earlier. Notifications and subagent results are not their messages.

## Gather

- **Read-only turn.** Change no code, start nothing, post nothing, rebase nothing.
- **Check the current state** of each PR, CI run, or agent the chat touched, and each number you will show against its source.
- **Check the trunk** for each branch or PR of this chat: fetch, then read how far behind it is, whether it conflicts, and whether it is merged or closed. Skim the subjects of the trunk's new commits,
  and read a commit only when its subject touches this work.
- **An action item is a call only the user can take**: a product choice, an approval, an irreversible action, access you lack. Include ones from before the start that still wait. Work you can do
  yourself is not one; never invent one.

## Write

1. **One sentence**: the user's goal in your own words, the time the recap covers when the chat has timestamps, and what waits on them, or that nothing does.
2. **What happened**, under 100 words: one line per thing the user asked for, with what came of it and whether it is done, running, failed, or not checked. Say what changed for them, not how
   ("the tests pass", not "CI is green"). No hashes, paths, or commands they do not need to act. Never mark done what still waits on them.
3. **The trunk**, one line per branch or PR: "14 commits behind `main`, no conflict", or "already merged". Add a second line only when the trunk already did this work or changed what it builds on.
4. **Action items**, about 30 words each: the call, your pick, what it changes for users, the evidence, and the risk. Name each PR, issue, or agent by number or link. Never merge or count items to
   save words.

## Visuals

Load the **show-me** skill for the shape of a visual. Use only real artifacts: screenshots and videos the work made, and diagrams of a change. A visible change with no screenshot gets "No screenshot
yet". Never draw a status list or the action items.
