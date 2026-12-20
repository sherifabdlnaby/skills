# afk-soon

[All skills](../../) | [SKILL.md](SKILL.md)

**Use:** `/afk-soon [max questions]`, or say "afk soon", when you leave soon but can answer questions now.

The agent reads the task and asks its most useful questions first, at most the number you give. With no number it asks up to 5, more only when it says why. When you say you are leaving, or stop
answering, it goes on as [`/afk`](../../afk/README.md). Combine it with `/afk-careful` or `/afk-yolo` to pick how it acts after you leave.

**Install:** `npx skills add sherifabdlnaby/skills --skill afk --skill afk-soon`
