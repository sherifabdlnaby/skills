# grill-me

*Every decision in your plan made before the work starts.*

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** `/grill-me <plan, design, or idea>`, or ask the agent to grill you or stress-test an idea.

- The agent maps the decisions as a tree and asks, in rounds, every question it can ask now, each with a recommended answer.
- It looks facts up itself and asks you only for decisions.
- It ends when no decision is left and you confirm. It does not start the work.

`/stop-asking` pauses the questions; `resume` picks them up again.

**Install:** `npx skills add sherifabdlnaby/skills --skill grill-me`

**Modified** from **Matt Pocock**'s [`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) and
[`grilling`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) (MIT), merged into one skill. Our version asks through the harness's question tool instead of Markdown.
