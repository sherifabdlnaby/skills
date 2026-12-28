# capture

![Auto][trigger-auto] ![4,122 tokens][tokens-skill]

Get your agent to make well-thought-out, beautiful annotated screenshots and videos, consistently, with **83% fewer image tokens** and in **30% less time**.

[All skills](../) | [SKILL.md](SKILL.md)

<img src="../../assets/capture/collage.webp" alt="Five annotated screenshots: a members page with numbered labels, a launch picture with a title, a phone app before and after, a dashboard on a blueprint grid, and a page with thin blue lines on dotted paper." />

I obsessed over how these pictures look, down to the arrows. All of it is in one script that your agent reuses, so it doesn't write new drawing code for every screenshot.

## Install

```bash
npx skills add sherifabdlnaby/skills --skill capture
```

**You need:**

- [`uv`](https://docs.astral.sh/uv/). It fetches the rest on the first run.
- A browser or simulator tool that your agent can take screenshots with, such as [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp),
  [Playwright MCP](https://github.com/microsoft/playwright-mcp) or [agent-device](https://github.com/callstack/agent-device). You can skip this and hand over your own screenshots.

It runs on macOS, Linux and Windows. If you want your agent to put the pictures on pull requests too, install the [`sheriff` plugin](../../README.md#install), which includes the skills for that.

Then ask for a picture in your own words. The skill loads itself, or you can call it:

```text
/capture a before and after of the settings page
```

## Pick a style

Each style has its own arrows, braces, brackets and close-ups. Name one in your request, or let the agent choose.

<img src="../../assets/capture/styles.webp" alt="A grid of small pictures. The rows are the styles ink, paper, blueprint and frost. The columns are an arrow, a brace, brackets and a close-up, each drawn in the style of its row." />

- **`ink`** is for most changes, and for bugs.
- **`paper`** is for docs, and for pages with many labels.
- **`blueprint`** is for how something works.
- **`frost`** is for a launch or a changelog.

For a plain screen, ask for `bare`: rounded corners and a shadow, with no backdrop, browser or phone around it.

## The same request, four times

"In the incident review I need the p95 latency number. People must be able to read it, and see where on the page it is."

**Without the skill**, the agent designs a new picture each time:

<img src="../../assets/capture/repeat-without.webp" alt="Four pictures of the same dashboard, each marked in its own way: a blue box above the page, a yellow box above the page, a yellow box below the content, and a pink outline with no close-up." />

**With the skill**, you know what you will get:

<img src="../../assets/capture/repeat-with.webp" alt="Four pictures of the same dashboard that look alike: a browser frame, a close-up of the latency number, and one label with an arrow." />

Across 12 kinds of request, it was also faster and made fewer mistakes:

|                                   | Without the skill | With the skill |
| --------------------------------- | ----------------- | -------------- |
| Image tokens per request          | 8,508             | **1,413**      |
| Time per request                  | 33 s              | **23 s**       |
| Checks that the pictures passed   | 150 of 160        | **160 of 160** |

[How I measured this](#details)

## What you can ask for

### "Show me what changed on the members page"

It finds the changes between two screenshots and marks each one. When there are many small ones, each gets a number on the page and a card below it.

<img src="../../assets/capture/change.webp" alt="The members page with six numbered spots, and a card for each with its before and after." width="720" />

### "Make a clip of how to invite someone"

Your agent takes a screenshot after each step, and the script turns them into a smooth clip. It can also clean up a screen recording that you already have.

<img src="../../assets/capture/film.webp" alt="A clip: the pointer clicks Invite member, types an email address and sends it, and the new member appears in the table. The three steps fill in below." width="720" />

### "Show the budget screen before and after"

Phone screens get a phone around them. Ask for an iPhone or an Android phone when it matters which. For one picture or a clip, you can also ask for a laptop or a monitor.

<img src="../../assets/capture/phone.webp" alt="A budget app on two phones, before and after. A label points at the row that is over budget." width="720" />

### "Put a before and after slider on the PR"

It makes an HTML page to click, in the same styles. Your agent can publish it on the Artifacts tab of the pull request, join it with a page of its own, or give you the file.

<img src="../../assets/capture/slider.webp" alt="A page with a slider over the deployments screen, the old version on the left and the new one on the right, and buttons for side by side, fade and difference." width="720" />

It can also show the states of a screen, a flow step by step, notes on a screen, or a clip frame by frame:

<img src="../../assets/capture/blocks.webp" alt="Four HTML pages: a before and after slider with a button for each screen, a flow with a ring around the next click, a screen where the picked note lights up its part, and a player with frame buttons." width="720" />

**Try them** on the Artifacts tab of [the pull request that added them](https://github.com/sherifabdlnaby/skills/pull/232), as a reviewer sees them:
[before and after](https://github.com/sherifabdlnaby/skills/pull/232/artifacts/3), [before and after for each state](https://github.com/sherifabdlnaby/skills/pull/232/artifacts/2),
[states](https://github.com/sherifabdlnaby/skills/pull/232/artifacts/6), [steps](https://github.com/sherifabdlnaby/skills/pull/232/artifacts/7),
[hotspots](https://github.com/sherifabdlnaby/skills/pull/232/artifacts/4), [player](https://github.com/sherifabdlnaby/skills/pull/232/artifacts/5), and
[all of them joined in one page](https://github.com/sherifabdlnaby/skills/pull/232/artifacts/1). The tab is a GitHub preview feature.

## Details

<details>
<summary>Everything it can do</summary>

- **Point at things:** labels with arrows, braces, brackets, underlines and close-ups. The script looks for empty parts of the page to put them in, and warns when one covers text.
- **Find things by name:** when a browser or a simulator lists what is on the screen, the agent asks for "Save" and the script finds it.
- **Compare:** a before and after picture.
- **Make a page to click:** a before and after slider, the states of one screen, a flow step by step, notes on a screen, or a clip frame by frame. Each is one HTML file, and your agent can join them
  with its own.
- **Film a flow from screenshots:** a moving pointer, clicks, typing, zoom and step texts. The screens are real, and the script draws the pointer, the typing and the time between them.
- **Clean up a recording:** the same frame and style, without the pauses, and with labels, zoom and step texts.
- **Export for the web:** `.png`, `.webp`, `.mp4` at 60 frames a second, and `.gif` with sharp text and smooth gradients.
- **Make many at once:** one command for a whole set of pictures, and one small image to check them all.
- **Hide private data:** it covers the parts you name.
- **Draw custom shapes:** the agent can add its own SVG in the same style.

</details>

<details>
<summary>More examples: a screen recording, and four screens of one feature</summary>

"Make a GIF from this recording, without the waits." Record the screen when the real motion or speed matters, such as for an animation, a page load or a bug.

<img src="../../assets/capture/recording.gif" alt="A clip: an arrow points at the Refund button, a note is typed in a dialog, and a message says that the order was refunded. Three steps stand below." width="720" />

"Show the new refund in four pictures."

<img src="../../assets/capture/tour.webp" alt="Four screens of a refund: the button, the open dialog, the reason, and the message at the end. Each has one label with an arrow." width="720" />

A close-up stays on the page it comes from, so readers see where the number is.

<img src="../../assets/capture/zoom.webp" alt="A dark deployments page with an enlarged latency card and the label: Latency is up 61%." width="720" />

</details>

<details>
<summary>What it does not do</summary>

- **Take screenshots or record the screen.** Your agent does that with its own browser or simulator, so pages behind a sign-in work too.
- **Generate images or diagrams.** It works on screenshots of real screens.
- **Test your UI.** It does not check whether the page is correct.

</details>

<details>
<summary>What it runs on</summary>

- [Pillow](https://python-pillow.org/) draws every picture and every frame. `uv` fetches it, and Python.
- [`ffmpeg`](https://ffmpeg.org/) with x264 reads recordings, and writes `.mp4` and `.gif`. `uv` fetches one when you have none.
- The [`git`](../git/README.md) skill and the vendored `gh-pr-artifact` skill add pictures to a pull request. The [`sheriff` plugin](../../README.md#install) includes both.

The script writes only the files it is asked for.

</details>

<details>
<summary>How I measured it</summary>

Claude Sonnet 5.6 and Claude Opus 5.6 each got the same 12 requests twice with the skill and twice without it, in December 2026. Both sides had the same browser tool. A second model checked the
pictures against a list of statements, such as "A mark points at the total €69.00".

Image tokens are the tokens of every picture that the agent looked at while it worked. All tokens together, cached ones included, went down by 19%.

The four pictures on each side are every run of that request, two from each model.

</details>

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-4%2C122-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
