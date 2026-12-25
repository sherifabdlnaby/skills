# ask-me

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself before the agent asks you something. `/ask-me` loads it by hand.
Say "grill me" with a plan, design, or idea to be interviewed about it.

- Questions come in rounds, through the harness's question tool, recommended answer first. You can always answer in your own words.
- Context you must read goes where you can see it: in the question, at the end of the turn, or in a tool that shows text mid-turn. Text between tool calls can end up hidden.

**Grill me:** the agent maps your plan as a tree of decisions and asks round after round until none is left and you confirm. It does not start the work. [`/stop-asking`](../stop-asking/README.md)
pauses the questions; `resume` picks them up again.

**Install:** `npx skills add sherifabdlnaby/skills --skill ask-me`

**Modified:** the grilling part comes from **Matt Pocock**'s [`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) and
[`grilling`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) (MIT). Our version asks through the harness's question tool instead of Markdown.
