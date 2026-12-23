---
name: capture
description: >
  Load before you show a person how a UI looks, what changed in it, or how to do something in it: for a PR, an issue, a bug report, a README, docs, a chat or an email, also for one quick screenshot, and
  when nobody says "screenshot". One command opens the page, acts on it, and makes a marked picture or a clip in a finished look. It also marks up a screenshot you already have. Not for checking your
  own UI work, a diagram, or a chart.
license: MIT
argument-hint: "[shot|change|film|compare|clip|look|raw]"
metadata:
  author: sherifabdlnaby
  version: "1.0.0"
---

# capture

One command makes one finished picture or clip. Pick the row and the style, run it, read the lines it prints. Assume `uv` and Chrome are installed; do not probe for them, and never open the scripts.

**Go straight to the command.** All you need is the URL, from the README or `package.json`, and the text that a person sees. Start the app when it does not run. Read its source only to learn the steps
of a flow: a wrong name costs one second, and the error lists what is on the page.

`capture` below stands for `uv run <this-skill-dir>/scripts/capture.py`. Write it in full in each call: a shell variable that holds the whole command does not split in zsh. A page is a URL or an
`.html` file.

**Versions.** Checked against uv 0.13.17, Pillow 13.0.0, imageio-ffmpeg 0.8.2 (ffmpeg 9.0), Chrome 159 and gh-pr-artifact 0.5.1 on 2026-12-22.

## Concepts

- **Region:** where a mark or a step goes. The first match counts, also inside a web component, a frame or a panel that scrolls:
  - `text=Roll back`: the element with that text or label. An exact match wins.
  - `tr:has-text("10476")`: the row that holds a text. `text=Deck shoes >> b` is the `b` in that element or next to it.
  - `text=Rope & text=Deck shoes`: everything from the one to the other.
  - Any CSS selector, or `X,Y,W,H` in CSS pixels, for a canvas or an image.
- **Mark:** `REGION:TEXT`, for example `--point "text=Save:Saves at once"`. The text says what is new or what to see, in four words or less, not the name of the control.
- **Step:** `--do "click text=Refund"`, `"type text=Email=ada@acme.test"` (it also picks from a select), `"hover text=?"`, `"press Escape"`, `"scroll text=Billing"`. Repeat it for each step, sign-in
  included.
- **Style:** the finished look. There is no default: choose it.
- **Bare:** round corners and a shadow, with no backdrop.

## Pick the command

| You want to show                              | Run                                                                                                              |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| One page, and one to three things on it       | `capture shot <page> -o a.png --style ink --point "text=Save:Saves at once"`                                     |
| Four or more things on one page               | The same with more `--point`. The texts move below the page.                                                     |
| A number, an icon or a part too small to read | `capture shot <page> -o a.png --style ink --zoom "#p95:Up 61%"`                                                  |
| A new screen or feature, to announce it       | `capture shot <page> -o a.png --style frost --title "Undo a deploy" --point "text=Undo:One click"`               |
| What changed, one thing or many               | `capture change <old> <new> -o a.png --style ink`                                                                |
| One part of what changed                      | `capture change <old> <new> -o a.png --style ink --at "[role=dialog]" --point "text=Reason:New field"`           |
| One page in light and in dark                 | `capture change <page> <page> -o a.png --style ink --after-dark`                                                 |
| How to do something, in two or more actions   | `capture film <page> -o a.mp4 --style ink --do "click text=New:Click New" --do "type text=Name=Ada:Type a name"` |
| One action with a result that is easy to miss | `capture film <page> -o a.mp4 --style ink --do "click text=Save:Save" --result "[role=status]:Saved"`            |
| A plain screen, or many screens in a row      | `capture shot <page> -o a.png --bare`                                                                            |
| Text output, or a change that nobody can see  | No picture. Paste the text. `change` prints that both sides are identical: quote that line.                      |

- **It waits by itself** for data, fonts and animations, makes the window taller for a mark further down, and leaves out a cookie banner.
- **`change` finds the changes, names them, and picks the layout itself**, also the grid of numbered close-ups for many small changes. Steps run on both sides, and a dialog they open is shown whole.
  When one of its texts is vague, run it once more with a `--point` for each. A `warning` about changes with no mark names what the picture leaves out.
- **The old side** is the old build, a second server, or a `.png` you saved with `capture raw <page> -o before.png` before you changed the code.
- **More than one picture for one place:** make the one that carries the point first. Extra screens are `--bare`. Make them all in one call, chained with `;`.
- **Every other flag:** `--phone` (390x844 in a phone frame), `--size 1280x800` (default 1040x640), `--full` (the whole page), `--dark`, `--wait-for REGION` (rarely needed), `--redact REGION` (private
  data, one flag for each), `--brace REGION:TEXT` (a group), `--bracket REGION:TEXT` (an area, such as two bars of a chart), `--underline REGION:TEXT` (a word), `--subtitle`, `--address`, `--marks S`.
  For `change`: `--names "Free,Pro"` in place of Before and After.
- **Real app, fake data.** Never a mock shown as the real page.

## Pick the style

| Style       | Use it for                                                            |
| ----------- | --------------------------------------------------------------------- |
| `ink`       | Most changes, and always when something is wrong                      |
| `paper`     | Four or more labels on one page, and docs                             |
| `blueprint` | How something works: an API, a setup, an internal tool                |
| `frost`     | A launch, a changelog, a post                                         |
| `--bare`    | A single plain screen that is only there to be read, or many in a row |

The user names a style: use it. **One or two pictures that lead** a PR, a post or a page get a style. So does a picture made of several shots.

## Check it

- **`check: ok`** means that the script measured it: no mark hides text, and no two overlap. Taste is done: do not try other placements, styles or wordings. It can't know that you named the wrong
  element or wrote the wrong text.
- **Done is the first picture that is right.** Add nothing that nobody asked for, and do not read the output again.
- **Add `--look` with a new, literal path** (`--look /tmp/capture-save-3f7.png`, no variable) **and read that file in the same message as the command**: it saves a turn. Without the flag, the `look:`
  line names the file.
- **Read the `look` file once, and never the output as well.** It has the whole picture small and each marked spot sharp, for a fraction of the tokens: what is right in it is right in the output.
  Check that each arrow points at the right thing.
- **Several outputs?** End the same call with `capture look a.png b.png c.mp4 --look /tmp/capture-all-3f7.png`: one picture of them all. Read only that one, in the same message.
- **A `warning`** names the text and the fix. The file is written either way.

## Deliver it

- **A PR:** the **git** skill owns the upload and the place in the body. Write to a temp folder and never commit the file.
- **More than the PR body takes:** a pull request artifact, with the **gh-pr-artifact** skill.
- **`.png` or `.webp`, and `.mp4` for motion.** A `.gif` only where a video does not play: `capture clip a.mp4 -o a.gif --keep-pauses`.

## Router

- **Mark up a screenshot you have, reach a simulator or a page behind SSO, or draw something the flags can't** -> [`custom.md`](references/custom.md)
- **Every step and choice for a clip, or a recording from another tool** -> [`film.md`](references/film.md)
- **A page with a slider and a pixel difference view** -> [`compare.md`](references/compare.md)

## On failure

- **An `error:` line** names the bad value and the fix. `capture <command> --help` lists every flag.
- **`uv: command not found`** -> `brew install uv`, or `mise use -g uv`.
- **`No Chrome ...`** -> set `CHROME` to the path of a Chromium browser.

## Compatibility

Needs: `uv`, the network on the first run (PyPI), and Chrome, Chromium, Edge or Brave. `look`, `clip` and `compare` of two images also work without a browser.
Hosts: Claude Code and Antigravity on macOS yes. Linux: the script yes. A sandbox that can't start a browser: no.
