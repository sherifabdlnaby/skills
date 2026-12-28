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

**The page is yours to design.** Fit the controls to the choice, use the real content, and show the effect of each change at once. Load the **ui** skill first, when it is installed.

## Always

- **A "Copy answer" button.** The answer is short text with names and exact values, clear without the page. A chat frame can block the clipboard API: fall back to `document.execCommand("copy")`, then
  open the answer and select it.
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

- **In the chat**, with the harness's tool for HTML (e.g. `html_render` in T3 Code). Its rules for size, theme and background win.
- **No such tool**: write a file with its own light and dark colors, and open it in the user's browser.
- **One file, nothing loaded from outside.** It saves nothing: a reload loses the choice.

## Send, an extra beside Copy

One click, no paste. Add it only when the end of a background command wakes you, and the user is on this computer.

- **Pick a random port and token first**, and write both into the page and into a small listener.
- **Start the listener in the background, then show the page.** It listens on `127.0.0.1` in threads (a browser can hold an idle connection open), accepts one POST of plain text on `/<token>`,
  answers with `Access-Control-Allow-Origin: *`, prints the text, and exits. After an hour it exits by itself.
- **It fails to start**: try another port once, then leave Send out.
- **The user clicks and nothing answers**: the page says so and points to Copy. After a Send that worked, a later change goes through Copy too.
- **It ends without an answer**: that is no choice. Do not ask again; the user can still paste.
- **The answer comes by paste**: stop it.

## Unattended

Build no page. Take your pick, and name it in the final report as an open call.

## Compatibility

Needs: for Send, a runtime that can serve HTTP on this computer, e.g. Python or Node.
Hosts: Claude Code in T3 Code yes, with Send. Others: a file in the browser, with Copy.
