# interactive-picker

![Auto][trigger-auto] ![766 tokens][tokens-skill]

When a choice is hard to make from a list of words, your agent builds a small page where you can try it. You play with the options, add notes, and give your pick back to the agent as text.

[All skills](../) | [SKILL.md](SKILL.md)

<img src="../../assets/interactive-picker/hero.webp" alt="The same booking card picker in T3 Code, Claude Desktop and Cursor, each in the look of its app. Arrows on the T3 Code page point at the presets with the agent's pick, the live card, the note buttons, Keep to compare, the field for your own words, and the Copy and Send buttons." />

Three agents made these pages so that someone could pick the look of a booking card. The agent designs the page for each choice, so the controls differ.

## Where it works

| App                                  | Where the page opens              |
| ------------------------------------ | --------------------------------- |
| T3 Code, Claude Desktop, Cursor      | In the chat. Tested in all three. |
| Terminal agents (TUI) and other apps | In your browser, as an HTML file  |

## Install

```bash
npx skills add sherifabdlnaby/skills --skill interactive-picker
```

The skill loads itself when your agent needs you to pick something visual, choose between many combinations, or put things in order. When a few words are enough, you still get a normal question.

You can also say "let me play with it", or call it:

```text
/interactive-picker what goes in the next release
```

## Plan a release

"We have two weeks for the next release. What do we do now, what comes next, and what do we drop?"

<img src="../../assets/interactive-picker/tickets.webp" alt="A board with the columns Now, Next and Drop. Now takes 8 of 10 days. Each ticket has a reason and a number of days, and one has the note: Start with this one." />

The board opens on the agent's plan, with a reason on each ticket. Drag one somewhere else, and the page counts the days again. The days are the agent's guesses, and you can change them.

The agent gets the plan as text, with your notes and what you changed. This is part of it:

```text
Now:
1. BK-127 The date picker opens behind the menu on iPhone (1 day)
2. BK-134 A double tap on Book makes two bookings (3 days)
   Note: Start with this one
3. BK-112 Guests can move a booking to another day (3 days)
4. BK-133 Export bookings to a spreadsheet (1 day)

Changed from your recommendation: BK-118 from Now to Next; BK-133 from Next to Now.
```

## How you answer

The agent designs each page for the choice, in the style of the app you chat in when that app shares one. The skill asks for a place to write notes, a
way to add an option the agent missed, and a button that copies your answer to paste in the chat. When a page lacks one of these, ask your agent to add it.

Claude Code can also add a Send button, which gives your answer to the agent in one click.

## Details

<details>
<summary>How Send works</summary>

The agent starts a small program on your computer that waits for one answer, then stops. It takes the answer only from this computer, and only with the secret code in the page. It stops after an hour
without an answer.

On your phone, or when Send fails, use Copy.

</details>

<details>
<summary>What it does not do</summary>

A page does not save your choice. Copy or send it before you reload.

</details>

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-766-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
