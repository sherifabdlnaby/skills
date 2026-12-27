# so-far

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** say "so far" ("what's the goal so far?"), say "in your own words", or type `/so-far`, when you lost track of a long session or want to check that the agent understood you.

- The agent says where the chat stands in five short lists: the goal, what is decided, the approach, what is open, and what is deferred.
- It marks the decisions it took without you, and gives its pick for each open one.
- A narrow ask gets a narrow answer: "decisions so far?" returns the decisions alone.
- It tells no story of what happened, changes nothing, and ends without a question.

To catch up on what happened while you were away, use [`/recap`](../recap/README.md).

**Install:** `npx skills add sherifabdlnaby/skills --skill so-far`

**Modified** from `in-your-own-words` in [cursor/plugins](https://github.com/cursor/plugins), which restates the goal alone.
