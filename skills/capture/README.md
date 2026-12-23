# capture

*Annotated screenshots and short clips, made by your agent.*

[All skills](../) | [SKILL.md](SKILL.md)

<img src="../../assets/capture/ink.webp" alt="A members page in a browser frame on a soft green backdrop. Three numbered labels point at the invite button, the menu count and the seats text." />

This skill teaches an agent to annotate screenshots of an app. It comes with presets for the style, the labels and the layout. The agent picks a preset, says what to point at, and runs one command.
Use it for pull requests, bug reports, docs and changelogs.

> [!NOTE]
> **Features**
>
> - **Fewer tokens:** agents read 83% fewer image tokens than without the skill.[^tokens]
> - **Marks:** labels with arrows, braces, brackets, underlines and close-ups. The script looks for empty parts of the page to put them in, and warns when one covers text.
> - **Before and after:** it finds what changed between two screenshots and marks each change. It can also make a web page with a slider.
> - **Clips from screenshots:** it turns the screenshots of a flow into a smooth video with a moving pointer, clicks, typing, zoom and step texts.
> - **Clips from recordings:** it puts a screen recording in the same frame and style, cuts the pauses, and adds labels, zoom and step texts.
> - **Video and GIF settings for the web:** `.mp4` at 60 frames a second, and `.gif` with sharp text and smooth gradients. Agents can change the settings.
> - **Styles:** `ink`, `paper`, `blueprint` and `frost`, for light and dark pages, or no backdrop at all.
> - **Frames:** a browser window or a phone around the screenshot.
> - **Any source:** a screenshot or a recording from a browser, a simulator or a desktop app, or one that you already have.
> - **Pointing by name:** when a browser or a simulator lists what is on the screen, the agent asks for "Save" and the script finds it.
> - **Batches:** many pictures in one command, and one small image to check them all.
> - **Small check picture:** the agent checks its work on one small image, for a few hundred tokens a picture.
> - **Private data:** it covers the parts you name.
> - **Custom shapes:** the agent can add its own SVG shapes in the same style.

## What it is not

- **A screenshot tool or a screen recorder.** Your agent captures the screen with its own browser or simulator, or you provide the file.
- **An image generator or a diagram tool.** It works on screenshots of real screens.
- **A UI test.** It does not check whether the page is correct.

## Examples

### Before and after

Ask: "Show me what changed on the members page." When there are many small changes, each one gets a number on the page and a card below it.

<img src="../../assets/capture/change.webp" alt="The members page with six numbered spots, and a card for each with its before and after." width="720" />

### A clip of a flow

Ask: "Record how to invite someone." The agent goes through the steps in the app and takes a screenshot after each one. The script makes the clip from them. The screens are real, and the script draws
the pointer, the typing and the time between them.

<img src="../../assets/capture/film.webp" alt="A clip: the pointer clicks Invite member, types an email address and sends it, and the new member appears in the table. The three steps fill in below." width="720" />

### A screen recording

Ask: "Make a GIF from this recording, without the waits." When the real motion or speed matters, such as for an animation, a page load or a bug, the agent records the screen with its own tool.

<img src="../../assets/capture/recording.gif" alt="A clip: an arrow points at the Refund button, a note is typed in a dialog, and a message says that the order was refunded. Three steps stand below." width="720" />

### Several screens of one feature

Ask: "Show the new refund in four pictures."

<img src="../../assets/capture/tour.webp" alt="Four screens of a refund: the button, the open dialog, the reason, and the message at the end. Each has one label with an arrow." width="720" />

### A close-up

Ask: "Point out the latency number." The close-up stays on the page it comes from, so readers see where the number is.

<img src="../../assets/capture/zoom.webp" alt="A dark deployments page with an enlarged latency card and the label: Latency is up 61%." width="720" />

### A phone screen

Ask: "Show the budget screen before and after."

<img src="../../assets/capture/phone.webp" alt="A budget app on two phones, before and after. A label points at the row that is over budget." width="720" />

## Styles

Name a style in your request, or let the agent choose one for the place where the picture goes.

| `ink`: most changes, and bugs                                                                                     | `paper`: docs, and pages with many labels                                                                 |
| ----------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| <img src="../../assets/capture/ink.webp" alt="Black labels and arrows on a plain tint of the app's own color." /> | <img src="../../assets/capture/paper.webp" alt="White labels and thin blue lines on dotted paper." />     |
| **`blueprint`: how something works**                                                                              | **`frost`: a launch or a changelog**                                                                      |
| <img src="../../assets/capture/blueprint.webp" alt="Pale blue labels in a technical typeface on a blue grid." />  | <img src="../../assets/capture/frost.webp" alt="A title and one label over a blurred copy of the app." /> |

For a plain screen, or many in a row, ask for `bare`: rounded corners and a shadow, with no backdrop.

## Usage

The skill loads when the agent is about to show someone a UI. You can also call it:

```text
/capture a before and after of the settings page, in blueprint
```

The agent uses the browser it already has, so pages behind a sign-in work too. The script writes only the files it is asked for.

## Install

```bash
npx skills add sherifabdlnaby/skills --skill capture
```

It runs on macOS, Linux and Windows, with these tools:

| Tool                                                                                                                                                                                                                                          | What for                                                                       | You install it             |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ | -------------------------- |
| [`uv`](https://docs.astral.sh/uv/)                                                                                                                                                                                                            | Runs the script, and fetches Python and Pillow                                 | Yes                        |
| [Pillow](https://python-pillow.org/)                                                                                                                                                                                                          | Draws every picture and every frame                                            | No, `uv` does              |
| [`ffmpeg`](https://ffmpeg.org/) with x264                                                                                                                                                                                                     | Reads recordings, and writes `.mp4` and `.gif`                                 | Optional: `uv` fetches one |
| A browser or simulator tool, such as [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp), [Playwright MCP](https://github.com/microsoft/playwright-mcp) or [agent-device](https://github.com/callstack/agent-device) | Takes the screenshots and recordings, and tells where things are on the screen | Only if the agent captures |

To add pictures to a pull request, the agent uses the [`git`](../git/README.md) skill and the vendored `gh-pr-artifact` skill. The [`sheriff` plugin](../../README.md#install) includes all three.

[^tokens]: Average of 12 kinds of request, twice each on Claude Sonnet 5.6 and Claude Opus 5.6, in December 2026. Both sides had the same browser tool.
