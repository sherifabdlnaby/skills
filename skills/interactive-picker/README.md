# interactive-picker

![Auto][trigger-auto] ![766 tokens][tokens-skill]

Your agent builds a small page where you try the options, then gets your choice back as text.

[All skills](../) | [SKILL.md](SKILL.md)

<img src="../../assets/interactive-picker/hero.webp" alt="The same booking card picker in T3 Code, Claude Desktop and Cursor, each in the look of its app. Arrows on the T3 Code page point at the presets with the agent's pick, the live card, the note buttons, Keep to compare, the field for your own words, and the Copy and Send buttons." />

**Tested on T3 Code, Claude Desktop and Cursor**, where the page opens in the chat. Terminal agents and other apps get an HTML file that opens in your browser.

## Install

```bash
npx skills add sherifabdlnaby/skills --skill interactive-picker
```

## Use it

The skill loads itself when you have to pick a look, choose between many combinations, or put things in order. You can also say "let me play with it", or call it:

```text
/interactive-picker what goes in the next release
```

<img src="../../assets/interactive-picker/tickets.webp" alt="A board with the columns Now, Next and Drop. Now takes 8 of 10 days. Each ticket has a reason and a number of days, and one has the note: Start with this one." />

## Send your choice

- **Copy answer**: paste it in the chat.
- **Send**: one click, in agents that can wait for it, such as Claude Code. It works only on the computer that runs the agent, and for one hour.

A reload clears your choice. If a page has no copy button or no place for notes, ask your agent to add it.

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-766-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
