# capture

*Your agent shows its work in pictures people understand at a glance.*

[All skills](../) | [SKILL.md](SKILL.md)

<img src="../../assets/capture/ink.webp" alt="A members page in a browser frame on a soft green backdrop. Three numbered labels point at the invite button, the menu count and the seats text." />

An agent changed a page, and you want to see it. A raw screenshot leaves you to find the change yourself. This skill teaches agents to annotate screenshots, with presets that are already designed: the
styles, the labels and arrows, and a layout for each kind of picture. The agent picks one, says what to point at, and gets a finished picture like the one above.

## What it is, and what it is not

It is:

- **A set of presets for annotation:** four styles, and a layout for one page, a close-up, a before and after, a phone and a clip.
- **A guide for the agent:** which preset fits what you want to show, and how to check the result for few tokens.
- **One command:** screenshots in, finished pictures or a clip out.

It is not:

- **A browser or a screenshot tool.** Your agent takes the screenshot with the tools it has, or you hand it one.
- **An image generator, or a tool for diagrams and charts.** It works on screenshots of real screens.
- **A test of your UI.** It shows a page to people, and does not judge it.
- **A drawing program.** When no preset fits, the agent adds its own shapes on top, in the same look.

## What to ask for

### "Show me what changed"

It compares the old page with the new one and finds the changes itself. Many small ones get a number on the page, and a before and after below.

<img src="../../assets/capture/change.webp" alt="The members page with six numbered spots, and a card for each with its before and after." width="720" />

### "Record how to invite someone"

The agent clicks through the real app and takes a screenshot after each step. The skill turns them into a clip: the pointer moves, the view zooms in on each action, and the steps stand below.

<img src="../../assets/capture/film.webp" alt="A clip: the pointer clicks Invite member, types an email address and sends it, and the new member appears in the table. The three steps fill in below." width="720" />

### "Show the new refund in four pictures"

The agent walks through the feature, and marks all its screenshots in one go. They share one look.

<img src="../../assets/capture/tour.webp" alt="Four screens of a refund: the button, the open dialog, the reason, and the message at the end. Each has one label with an arrow." width="720" />

### "Point out the latency number"

A small detail gets a close-up, on the page it comes from.

<img src="../../assets/capture/zoom.webp" alt="A dark deployments page with an enlarged latency card and the label: Latency is up 61%." width="720" />

### "Do the same on a phone"

Two phones side by side, with the label next to them.

<img src="../../assets/capture/phone.webp" alt="A budget app on two phones, before and after. A label points at the row that is over budget." width="720" />

### "Here is my screenshot, mark the total"

It works on any screenshot: one you hand over, or one from a browser, a simulator or a desktop app. A browser or a simulator also tells the skill what each thing is called, so the agent points at it
by name. With several pictures, the agent looks at one small sheet of them all.

## Pick a look

Name one, or let the agent choose by where the picture goes.

| `ink`: most changes, and bugs                                                                                     | `paper`: docs, and pages with many labels                                                                 |
| ----------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| <img src="../../assets/capture/ink.webp" alt="Black labels and arrows on a plain tint of the app's own color." /> | <img src="../../assets/capture/paper.webp" alt="White labels and thin blue lines on dotted paper." />     |
| **`blueprint`: how something works**                                                                              | **`frost`: a launch or a changelog**                                                                      |
| <img src="../../assets/capture/blueprint.webp" alt="Pale blue labels in a technical typeface on a blue grid." />  | <img src="../../assets/capture/frost.webp" alt="A title and one label over a blurred copy of the app." /> |

For a plain screen, or many in a row, ask for `bare`: rounded corners and a shadow, with no backdrop.

## What it stands for

- **One picture, one point.** A label says what to see, in a few words.
- **The page stays readable.** Labels and arrows go where the page is empty. The script measures the result and warns when a label hides text.
- **A close-up keeps its page**, so you know where it is.
- **It shows the real app, in the browser your agent already uses.** So it works on pages that need your sign-in. It waits for the data, leaves out the cookie banner, and can cover private data.
- **The look is settled.** The agent chooses what to show, and the script does the drawing. Pictures from different agents match.
- **It leaves nothing behind.** It reads the pictures it gets and writes only the files it is asked for.

## Use it

It loads itself when the agent is about to show someone a UI, for example in a pull request, a bug report or docs. You can also call it:

```text
/capture a before and after of the settings page, in blueprint
```

## Install

```bash
npx skills add sherifabdlnaby/skills --skill capture
```

It needs [`uv`](https://docs.astral.sh/uv/). To take the screenshots itself, the agent needs a browser or simulator tool, such as Chrome DevTools MCP. The skill installs none. Clips use `ffmpeg`, and
`uv` fetches it when you have none. It runs on macOS and Linux.

To put pictures on a pull request, it uses the [`git`](../git/README.md) skill and the vendored `gh-pr-artifact` skill. The [`sheriff` plugin](../../README.md#install) has all three.
