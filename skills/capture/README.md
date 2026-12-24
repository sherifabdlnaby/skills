# capture

*Screenshots from your agent that you are happy to share.*

[All skills](../) | [SKILL.md](SKILL.md)

<img src="../../assets/capture/ink.webp" alt="A members page in a browser frame on a soft green backdrop. Three numbered labels point at the invite button, the menu count and the seats text." />

Ask your agent to show you what it built. You get a picture that is ready for a pull request, a bug report or your docs, with labels that point at what matters.

I obsessed over how these pictures look, down to the arrows. All of it is in one script that your agent reuses, so it doesn't write new drawing code for every screenshot. Your pictures look alike, and
they take less time and fewer tokens to make.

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

Phone screens get a phone around them.

<img src="../../assets/capture/phone.webp" alt="A budget app on two phones, before and after. A label points at the row that is over budget." width="720" />

## Pick a style

Name one in your request, or let the agent choose.

| `ink`: most changes, and bugs                                                                                     | `paper`: docs, and pages with many labels                                                                 |
| ----------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| <img src="../../assets/capture/ink.webp" alt="Black labels and arrows on a plain tint of the app's own color." /> | <img src="../../assets/capture/paper.webp" alt="White labels and thin blue lines on dotted paper." />     |
| **`blueprint`: how something works**                                                                              | **`frost`: a launch or a changelog**                                                                      |
| <img src="../../assets/capture/blueprint.webp" alt="Pale blue labels in a technical typeface on a blue grid." />  | <img src="../../assets/capture/frost.webp" alt="A title and one label over a blurred copy of the app." /> |

For a plain screen, ask for `bare`: rounded corners and a shadow, with no backdrop.

## Details

<details>
<summary>Everything it can do</summary>

- **Point at things:** labels with arrows, braces, brackets, underlines and close-ups. The script looks for empty parts of the page to put them in, and warns when one covers text.
- **Find things by name:** when a browser or a simulator lists what is on the screen, the agent asks for "Save" and the script finds it.
- **Compare:** a before and after picture, or a web page with a slider.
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
