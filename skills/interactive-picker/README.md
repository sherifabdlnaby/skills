# interactive-picker

![Auto][trigger-auto] ![868 tokens][tokens-skill]

When a choice is hard to make from a list of words, your agent builds a small page where you can try it. You play with the options, add notes, and give your pick back to the agent as text.

[All skills](../) | [SKILL.md](SKILL.md)

<img src="../../assets/interactive-picker/style.webp" alt="A page for choosing the look of a booking card. The card is red with a large 19:30. Under it are five looks to start from and one kept look. Beside it are controls for color, font, corners and spacing, and a note on the color: a bit darker." />

An agent made this page for "Our booking card looks bland. I want a new look for it." It had this skill and the [`ui`](../ui/README.md) skill, which this one uses when you have it. The page opened on
the look the agent recommends. In the picture, someone has kept the yellow look for later, switched to red, and asked for it "a bit darker".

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

<img src="../../assets/interactive-picker/tickets.webp" alt="A page with tickets in the groups Now and Next. A bar shows that the tickets in Now take 8 of 10 days. Two tickets say which group they were in before, and one has the note: CSV is enough." />

Drag a ticket, and the bar shows what still fits in the two weeks. The days are the agent's estimate, and you can change them. The agent gets the plan as text, with your notes and what you changed.
This is part of it:

```text
Now, 8 of 10 days
1. BK-134 A double tap on Book makes two bookings
2. BK-127 The date picker opens behind the menu on iPhone
3. BK-112 Guests can move a booking to another day
4. BK-133 Export bookings to a spreadsheet
   Note: CSV is enough

Changed from your recommendation
- BK-133 from Next to Now
- BK-118 from Now to Next
```

## How you answer

There is no template, so each page looks different. Every page lets you write a note on an item, add an option the agent missed, and copy your answer to paste in the chat.

Claude Code can also add a Send button, which gives your answer to the agent in one click.

In T3 Code the page opens in the chat. In other apps it opens in your browser.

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
[tokens-skill]: https://img.shields.io/badge/tokens-868-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
