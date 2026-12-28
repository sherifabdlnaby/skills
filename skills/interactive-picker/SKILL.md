---
name: interactive-picker
description: Load before you ask the user to pick something visual (colors, a style, a layout), to choose between many combinations, or to sort or rank things, also when you are about to use the question tool for it. Shows a small page to try the options on, and gets the choice back as text. Load also when the user says "let me play with it". Not when a few words per option are enough, and not for building a picker in an app.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.1.0"
---

# interactive-picker

**Build a small page that the user can play with, and get their choice back as text.** It is for a choice that they must see or try: something visual, many combinations, an order.

**Text is enough? Use the question tool.** A few options that words describe well need no page.

**The page is yours to design.** Fit the controls to the choice, use the real content, and show the effect of each change at once.

**Function over looks.** Follow the harness's own styling: its theme variables and fonts, in a few rules that all controls share. When it has none, use a small neutral set. Do no design work beyond
that, and spend the effort on what helps the user choose. Only the thing they choose gets a look of its own.

## Always

- **A "Copy answer" button.** The answer is short text with names and exact values, clear without the page. A chat frame can block form submits and the clipboard API: use plain buttons, and fall back
  to `document.execCommand("copy")`, then open the answer and select it.
- **The answer stays folded**: one line that opens on a click (e.g. `<details>`). The space belongs to the choice.
- **Room for the user's own words**: a note on anything they can pick or move, a way to add an option you did not think of, and a note on the whole. Keep the small notes behind a button.
- **Your guesses, on the page**, when the choice rests on them, e.g. how long a ticket takes. Let the user change them.

## Often worth it

Take what helps this choice, and leave out the rest:

- **Your pick, already set** and marked "Recommended", with a button back to it.
- **Presets**: a few complete combinations.
- **Keep to compare**: save one, try others, come back.
- **What changed from your pick**, in the answer.

## Show it

- **In the chat**, when the harness has an HTML tool. Its rules win.
- **Else as a file** that you open in the user's browser.
- **One file, nothing loaded from outside.** It saves nothing: a reload loses the choice.

## Send, an extra beside Copy

Add it when the end of a background command wakes you. Before you show the page, start a one-shot listener in the background: threaded, on `127.0.0.1`, open to any origin, on a random port and a
secret path that you write into the page. It prints the one answer that the page posts and exits, or gives up after an hour. When any of it fails, the page points to Copy. No answer is not a choice.

## Unattended

Build no page. Take your pick, and name it in the final report as an open call.

## Compatibility

Needs: a way to show HTML in the chat, or a browser. Optional: Python or Node, for Send.
