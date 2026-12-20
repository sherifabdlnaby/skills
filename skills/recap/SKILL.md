---
name: recap
description: Catch me up on this chat since my last message.
license: MIT
argument-hint: "[goals]"
disable-model-invocation: true
metadata:
  author: sherifabdlnaby
  version: "0.2.0"
---

# recap

Catch the user up on what changed in this chat since the last message they wrote, then lay out every call waiting on them so they can make it from this reply alone. They remember their last
message and nothing after it; notifications and subagent results are not their messages.

With `goals` in `$ARGUMENTS`: only restate, in your own words, what you think the user's goals are and the problem they are trying to solve, then stop.

## Gather

- **Read-only turn.** Change no code, start nothing, post nothing.
- **Check the current state** of each PR, CI run, or agent the chat touched, and each number you will show against its source.
- **An action item is a call only the user can take**: a product choice, an approval, an irreversible action, access you lack. Include ones from before their last message that still wait. Work you
  can do yourself is not one; never invent one.

## Write

1. **One sentence**: the user's goal in your own words, and what waits on them, or that nothing does.
2. **What happened**, under 100 words: one line per thing the user asked for, with what came of it and whether it is done, running, failed, or not checked. Say what changed for them, not how
   ("the tests pass", not "CI is green"). No hashes, paths, or commands they do not need to act. Never mark done what still waits on them.
3. **Action items**, about 30 words each: the call, your pick, what it changes for users, the evidence, and the risk. Name each PR, issue, or agent by number or link. Never merge or count items to
   save words.

## Visuals

Load the **show-me** skill for the shape of a visual. Use only real artifacts: screenshots and videos the work made, and diagrams of a change. A visible change with no screenshot gets "No screenshot
yet". Never draw a status list or the action items.
