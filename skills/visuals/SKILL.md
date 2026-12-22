---
name: visuals
description: >
  Load before you take, mark up, or attach a screenshot, a before and after pair, or a screen recording: for a PR, an issue, a review reply, docs, or chat, also for one quick screenshot.
  Its script takes the shot and draws the marks in one call, with the same look each time. Not for a drawing of structure or flow.
license: MIT
argument-hint: "[still|pair|compare|clip|capture|sheet]"
metadata:
  author: sherifabdlnaby
  version: "0.2.0"
---

# Visuals

`scripts/shot.py` in this skill's folder opens the page, marks it, crops it, frames it, and shrinks it, in one call. This page says what to show. Commands here are the usual call, not the tool's
surface: [`shot-flags.md`](references/shot-flags.md) is the complete contract, so never open or read `scripts/shot.py`. Assume `uv` and Chrome are installed; do not probe for them.

`shot` below stands for `uv run <visuals-skill-dir>/scripts/shot.py`. Write it in full in each call: a shell variable that holds the whole command does not split in zsh.

**Versions.** Checked against uv 0.13.17, Pillow 13.0.0, imageio-ffmpeg 0.8.2 (ffmpeg 9.0), Chrome 159 and gh-pr-artifact 0.5.1 on 2026-12-21.

## Concepts

- **Shot:** the page as it is. A URL that the script opens in Chrome, or a `.png` from your own browser or simulator tool.
- **Region:** where a mark or a crop goes. On a URL shot: a CSS selector. On a `.png`: `X,Y,W,H` in CSS pixels.

## Router

- **Before and after that must match pixel for pixel, or a slider page** -> [`compare.md`](references/compare.md)
- **Record a flow and cut a clip** -> [`clip.md`](references/clip.md)
- **Change the look, or use a shot from your own tool** -> [`shot-flags.md`](references/shot-flags.md)

## What to show

One point per picture. Pick the first row that fits:

| The change                                        | Show                                                                    | Call                                   |
| ------------------------------------------------- | ----------------------------------------------------------------------- | -------------------------------------- |
| Text output: a CLI, a log, JSON                   | The text itself, in a code block or a `diff` block. No picture of text. |                                        |
| No visible change                                 | No picture. `compare` prints that the two shots match: quote its line.  | `compare`                              |
| Motion, timing, or a flow across screens          | A clip                                                                  | `clip`                                 |
| Something that existed before (a fix, a restyle)  | Before and after                                                        | `pair`, or `compare` for a slider page |
| A detail that a box or a circle would hide        | An arrow                                                                | `still --arrow`                        |
| One new or changed element                        | A crop to its container, with a box                                     | `still --crop --box`                   |
| Places to look at in order, on one screen         | Numbered steps                                                          | `still --step`                         |
| One part of a busy screen, and the rest must stay | A spotlight                                                             | `still --spotlight`                    |
| A new screen or a new layout                      | The whole window, framed                                                | `still`                                |

- **A pair needs a before.** A new thing gets the after only, also when it sits in an old container. A pair whose two sides look the same at a glance proves nothing: crop tighter, add a box, or drop
  it.
- **Crop to the container, not to the element:** the card, the row, or the form that holds the mark, so a reader can find the place.
- **At most three marks in a picture.** A fourth point is a second picture.
- **A label says what changed, in four words or less:** "Now right-aligned", not "Button". A caption is one line, and only when the picture stands alone.
- **The user asks for a picture that the table rules out?** Give what the table says, and say why in one line.
- **The real app with fake data.** Never a mock shown as the real page, and never styles or DOM added to imitate the change.

## Make it

```sh
shot still <url> -o out.webp
shot still <url> -o out.png --crop ".plan-card" --box "#upgrade:Now right-aligned"
shot still <url> -o out.png --crop marks --arrow ".badge:New count"
shot still <url> -o out.webp --step "#name:Type a name" --step "#save:Then save"
shot capture <url> -o before.png
shot pair before.png <url> -o pair.png --crop ".plan-card" --box "#upgrade:Now right-aligned"
shot compare before.png <url> -o compare.html
shot clip recording.mp4 -o clip.mp4 --caption "0-2.5:Click Upgrade" --caption "2.5-6:The plan changes"
shot sheet out.png pair.png -o check.png
```

- **Give a region and a text. The script decides the rest:** the place of each label, the crop margin, a macOS window frame on a backdrop for a whole window, no frame for a crop, the pair layout, and
  the file settings. Add a flag only when a default does not fit the case: [`shot-flags.md`](references/shot-flags.md) has them all.
- **`capture` keeps a shot for later:** take the before shot, change the code, then give that `.png` and the URL to `pair` or `compare`.
- **A state that a URL does not show** (signed in, a dialog open, a simulator): take the `.png` with your own tool and give regions as numbers:
  [a shot from your own tool](references/shot-flags.md#a-shot-from-your-own-tool).
- **2x is the minimum for every shot,** also one from your own tool. The script takes a URL at 2x and keeps every pixel. On a warning about text that looks blurry, take the shot again.
- **Another `warning:` line means the script wrote the file and something is off.** Follow its advice, or keep the file when the case needs it.
- **Look before you use it.** Open the output, and check that each mark sits on its target and covers nothing. Several outputs? `shot sheet` puts them in one picture. Wrong? Change the call and
  run it again.
- **The script cannot make the picture that the case needs?** Keep the shot from `capture`, and draw that one picture with your own code.
- **Write outputs to a temp folder.** Never commit an output file to show it in a PR.

## Where it goes

- **A PR description:** the **git** skill owns the upload and the place in the body. Motion is an `.mp4`. A `.gif` is for where a video does not play: a table cell, a README, chat.
- **More than the PR body takes** (every pair, a slider page, a long clip): a pull request artifact, with the **gh-pr-artifact** skill. Keep the one picture that carries the point in the PR body.
- **A README or docs page:** [`--backdrop clear`](references/shot-flags.md#frame-and-backdrop-still-only), so the picture fits a light and a dark page.

## On failure

- **`uv: command not found`** -> `brew install uv`, or `mise use -g uv`.
- **`No Chrome ...`** -> take the `.png` with your own tool: [a shot from your own tool](references/shot-flags.md#a-shot-from-your-own-tool).
- **Another error from the script** names the bad value and the fix. `shot <command> --help` lists the flags.

## Compatibility

Needs: `uv`, the network on the first run (PyPI), and Chrome, Chromium, Edge or Brave for a URL shot. With none of those browsers: a browser tool or a simulator tool that gives a `.png`.
Hosts: Claude Code on macOS yes. Linux, and another host with a shell and `uv`: not tested. A sandbox without network: only after one run with network has filled the uv cache.
