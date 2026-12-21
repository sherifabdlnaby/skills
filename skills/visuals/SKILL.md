---
name: visuals
description: >
  Load before you take, mark up, or attach a screenshot, a before and after pair, or a screen recording: for a PR, an issue, a review reply, docs, or chat, also for one quick screenshot.
  A raw capture is large, points at nothing, and is sent back. Not for a drawing of structure or flow.
license: MIT
argument-hint: "[still|pair|compare|clip]"
metadata:
  author: sherifabdlnaby
  version: "0.1.0"
---

# Visuals

What to show is on this page. `scripts/shot.py` in this skill's folder makes the file: one call marks, crops, frames, and shrinks it. Commands here are the usual call, not the tool's surface:
[`shot-flags.md`](references/shot-flags.md) is the complete contract, so never open or read `scripts/shot.py`. Assume `uv` is installed; do not probe for it. The first run fetches what the script
needs, ffmpeg too.

**Versions.** Checked against uv 0.13.17, Pillow 13.0.0, imageio-ffmpeg 0.8.2 (ffmpeg 9.0) and gh-pr-artifact 0.5.1 on 2026-12-20.

## Concepts

- **Shot:** a raw capture of the running app, PNG, untouched. Keep it: the script makes every output from it, and a second try starts from it.
- **Region:** `X,Y,W,H` in CSS pixels, read from the app (element bounds), not judged by eye. `--scale` is the capture's device pixel ratio.
- **Mark:** what the script draws on a shot: a box, an arrow, a numbered step, a spotlight, a redaction.
- **Fast path:** one `shot.py` call that gets only regions and text. The script picks the label places, the crop margin, the frame, the backdrop, the layout, and the file format settings.
- **Customize:** a flag you add only when a default does not fit the case. [`shot-flags.md`](references/shot-flags.md) has them all.

## Router

- **Before and after that must match pixel for pixel, or a slider page** -> [`compare.md`](references/compare.md)
- **Record a flow and cut a clip** -> [`clip.md`](references/clip.md)
- **Change the look**: frame, backdrop, layout, step text, size -> [`shot-flags.md`](references/shot-flags.md)

## What to show

One point per picture. Pick the first row that fits:

| The change                                        | Show                                                                    | Call                                   |
| ------------------------------------------------- | ----------------------------------------------------------------------- | -------------------------------------- |
| Text output: a CLI, a log, JSON                   | The text itself, in a code block or a `diff` block. No picture of text. |                                        |
| No visible change                                 | No picture. `compare` on two shots proves they match: quote its line.   | `compare`                              |
| Motion, timing, or a flow across screens          | A clip                                                                  | `clip`                                 |
| Something that existed before (a fix, a restyle)  | Before and after                                                        | `pair`, or `compare` for a slider page |
| One new or changed element                        | A crop to its container, with a box                                     | `still --crop --box`                   |
| A detail that a box or a circle would hide        | An arrow                                                                | `still --arrow`                        |
| Places to look at in order, on one screen         | Numbered steps                                                          | `still --step`                         |
| One part of a busy screen, and the rest must stay | A spotlight                                                             | `still --spotlight`                    |
| A new screen or a new layout                      | The whole window, framed                                                | `still`                                |

- **A pair needs a before.** A new thing gets the after only. A pair whose two sides look the same at a glance proves nothing: crop tighter, add a box, or drop it.
- **An arrow is for when a box or a circle would hide too much.** In every other case use a box or a crop. More than two arrows: use steps.
- **Crop to the container, not to the element:** the card, the row, or the form that holds the mark, so its title stays in view. `--crop marks` is the quick form: the marks plus a margin.
- **At most three marks in a picture.** A fourth point is a second picture. One box around a group of like elements is one mark, and a redaction is not a mark.
- **A label says what changed, in four words or less:** "Now right-aligned", not "Button".
- **A caption is one line that states the fact,** and only when the picture stands alone. A hero image, or a picture under a sentence that says the same, needs none.
- **The shots show a change the user did not name** (a layout shift, a second new element)? Say it in the reply. Do not mark it and do not hide it.
- **The user asks for a picture that the table rules out** (a screenshot of text, a picture as proof of no change)? Give what the table says, and say why in one line.
- **Structure or flow, not pixels?** That is the **show-me** skill: a call tree, a diff, a diagram.

## Take the shot

- **The real app with fake data.** Never a mock shown as the real page, and never styles or DOM added to imitate the change. Private data: fake it at the source, and use `--redact` only when you
  cannot.
- **Set the size yourself:** 1280 x 800 at scale 2 for a still, scale 1 for a recording. Never the window's default size.
- **Wait until the screen is still:** fonts and images loaded, no spinner, no animation half way.
- **Read the region from the app in the same step as the capture.** In a browser tool:

  ```js
  (s => { const r = document.querySelector(s).getBoundingClientRect(); return `${r.x},${r.y},${r.width},${r.height} scale=${devicePixelRatio}` })("<selector>")
  ```

- **No browser tool?** Headless Chrome takes the shot:
  `<chrome> --headless=new --screenshot=shot.png --window-size=1280,800 --force-device-scale-factor=2 --hide-scrollbars <url>`.
  With a before and an after shot, `shot compare before.png after.png -o compare.html --scale 2` prints the regions that changed: use them for `--box` and `--crop`.
- **A list of regions you did not read yourself may not match the shot.** Look at the first output: a box that sits off its target means the list is from another state of the page.
- **Show enough to find the place:** the subject and a heading or a piece of the navigation.

## Fast path

`shot` below stands for `uv run <visuals-skill-dir>/scripts/shot.py`. Write it in full in each call: a shell variable that holds it does not split in zsh.

```sh
shot still shot.png -o out.png --scale 2 --crop X,Y,W,H --box "X,Y,W,H:What changed"
shot still shot.png -o out.png --scale 2 --crop marks --arrow "X,Y:What changed"
shot still shot.png -o out.png --scale 2 --step "X,Y,W,H:First" --step "X,Y,W,H:Then"
shot still shot.png -o out.webp --scale 2
shot pair before.png after.png -o pair.png --scale 2 --crop X,Y,W,H --box "X,Y,W,H:What changed"
shot compare before.png after.png -o compare.html --scale 2
shot clip recording.mp4 -o clip.mp4 --caption "0-2.5:Click Upgrade" --caption "2.5-6:The plan changes"
```

- **The script places each label** on the emptiest free side of its mark. Give the region and the text, not a position.
- **A whole window gets a frame** (padding, a shadow, a backdrop with contrast) and a cropped shot gets none. Both are defaults: `--frame` and `--backdrop` change them.
- **Read the lines the script prints:** the file, its size, and what it chose. A `warning:` line means the script wrote the file and something is off: the file is over a target, or a label covers part
  of the picture. Follow its advice, or keep the file when the case needs it.
- **Look at the output before you use it.** Open the image and check that no mark covers what it points at. For a clip, open the check sheet that `clip` prints: a sample of its frames, in order.
  Wrong? Change the call and run it on the shot again.
- **Regions stay in the units of the shot** when you crop: `--crop` does not shift them.
- **Write outputs to a temp folder,** not into the repo.

## Where it goes

- **A PR description:** the **git** skill owns the upload and the place in the body. Motion in a PR description is an `.mp4`. A `.gif` is for where a video does not play: a table cell, a README, chat.
- **More than the PR body takes** (every pair, a slider page, a long clip): a pull request artifact, with the **gh-pr-artifact** skill. The Artifacts tab is a preview that each reader turns on, so
  the one picture that carries the point stays in the PR body.
- **A README or docs page:** readers see it on a light and on a dark page. For a framed `still`, use `--backdrop clear`, and look at the file on white and on a dark color before you use it. A `pair`
  and a `clip` have no backdrop and take no such flag. GitHub shows `.png` and `.webp`.
- **Never commit an output file** to show it in a PR.

## On failure

- **`uv: command not found`** -> `brew install uv`, or `mise use -g uv`.
- **`No room for the label`** -> crop wider (`--crop X,Y,W,H`), or shorten the label.
- **`Before is ... and after is ...`** -> the two shots differ in size. Capture both again: [`compare.md`](references/compare.md#capture-both-shots-the-same-way).
- **Another error from the script** names the bad value and the fix. `shot.py <command> --help` lists the flags.

## Compatibility

Needs: `uv`, the network on the first run (PyPI), and a way to capture the app: a browser tool, a simulator tool, or Chrome.
Hosts: Claude Code yes. Another host with a shell and `uv`: not tested. A sandbox without network: only after one run with network has filled the uv cache.
