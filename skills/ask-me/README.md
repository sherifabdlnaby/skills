# ask-me

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself before the agent asks you something. `/ask-me` loads it by hand.

- Questions come in rounds, through the harness's question tool, recommended answer first. You can always answer in your own words.
- Context you must read goes where you can see it: in the question, at the end of the turn, or in a tool that shows text mid-turn. Text between tool calls can end up hidden.

For an interview that stress-tests a plan, use [`grill-me`](../grill-me/README.md).

**Install:** `npx skills add sherifabdlnaby/skills --skill ask-me`
