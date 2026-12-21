# visuals

*Screenshots, before and after pairs, and short clips that point at the change and stay small.*

[All skills](../) | [SKILL.md](SKILL.md)

## What you get

- **The right kind of picture.** A crop with a box for one element, a pair for a fix, numbered steps for an order, a clip for motion, and no picture when nothing visible changed.
- **One command from a URL to a marked picture.** The script opens the page in Chrome, finds each element by its CSS selector, draws boxes, arrows, steps, spotlights and captions, and puts each
  label where it covers nothing.
- **The same look each time.** A whole window gets a macOS frame, a shadow, and a backdrop with contrast. Each default has a flag that changes it.
- **One picture to check them all.** A sheet puts every output side by side, so the agent looks one time.
- **Before and after that line up.** A pair in one picture, or a page with a slider and a pixel difference view, to publish as a pull request artifact.
- **Small files.** Clips with the pauses cut, an MP4 for a PR and a GIF where a video does not play. A file over its target gets a warning, not a refusal.

## Use it

Nothing to type. It loads itself when the agent is about to take or attach a screenshot or a recording. `/visuals` works too.

## Install

It needs [`uv`](https://docs.astral.sh/uv/), which fetches the rest on the first run, and Chrome (or Chromium, Edge, Brave) to open a URL. It works with [`git`](../git/README.md) for the upload to a
PR, and with the vendored `gh-pr-artifact` skill for the Artifacts tab, so install the [`sheriff` plugin](../../README.md#install).
