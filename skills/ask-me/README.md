# ask-me

![Auto][trigger-auto] ![827 tokens][tokens-skill]

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself before the agent asks you something. `/ask-me` loads it by hand.
Say "grill me" with a plan, design, or idea to be interviewed about it.

- The agent asks little: only the questions that shape the rest of the work. It takes the decisions that are cheap to change, and names them.
- Questions come through the harness's question tool, recommended answer first. You can always answer in your own words.
- For a choice you have to see or try, it uses [`interactive-picker`](../interactive-picker/README.md) when you have that skill. Without it, you get the best few options as a question.
- You read before you decide: an explanation ends the turn, and the question comes after you replied.
- A question from you is a question, not a go: the agent answers it and changes nothing because of it.
- "Wait", "not sure", or a question back stops the questions until you say to go on.
- "Should I start?" comes last, with a "Let me keep talking" option. Pick it, and the agent says OK, answers what is pending, and waits.

**Grill me:** the agent maps your plan as a tree of decisions and asks every open one, round after round, until none is left and you confirm. It does not start the work.
[`/stop-asking`](../stop-asking/README.md) pauses the questions; `resume` picks them up again.

**Install:** `npx skills add sherifabdlnaby/skills --skill ask-me`

**Modified:** the grilling part comes from **Matt Pocock**'s [`grill-me`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) and
[`grilling`](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) (MIT). Our version asks through the harness's question tool instead of Markdown.

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-827-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
