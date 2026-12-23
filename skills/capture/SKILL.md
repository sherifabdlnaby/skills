---
name: capture
description: >
  Load before you show a person how a UI looks, what changed in it, or how to do something in it: for a PR, an issue, a bug report, a README, docs, a chat or an email, also for one quick screenshot, and
  when nobody says "screenshot". It turns a screenshot from your own browser, or one you already have, into a marked picture or a clip in a finished look, with one command. Not for checking your
  own UI work, a diagram, or a chart.
license: MIT
argument-hint: "[shot|change|film|compare|clip|look]"
metadata:
  author: sherifabdlnaby
  version: "1.0.0"
---

# capture

Your browser takes the screenshot, and one command turns it into a finished picture or clip. Pick the row and the style, run it, read the lines it prints. Assume `uv` is installed; do not probe for
it, and never open the scripts.

`capture` below stands for `uv run <this-skill-dir>/scripts/capture.py`. Write it in full in each call: a shell variable that holds the whole command does not split in zsh.

**Versions.** Checked against uv 0.13.17, Pillow 13.0.0, ffmpeg 9.0, chrome-devtools-mcp 1.17.0 and gh-pr-artifact 0.5.1 on 2026-12-23.

The script reads the files that you give it and writes the files that you name with `-o` and `--look`, and nothing else. Your shots are yours to keep or delete.

## Concepts

- **Shot:** `NAME.png` and `NAME.json` side by side. The `.png` is your screenshot. The `.json` is the **saved page**: what `page.js` returned, with each text and where it stands. With it, you name
  things by their text, and the script adds the address bar, the pixel ratio and the phone frame itself.
- **Region:** where a mark goes. The first match counts:
  - `text=Roll back`: the element with that text or label. An exact match wins.
  - `tr:has-text("10476")`: the row that holds a text. `text=Deck shoes >> b` is the `b` in that element or next to it.
  - `text=Rope & text=Deck shoes`: everything from the one to the other.
  - Any CSS selector, or `X,Y,W,H` in pixels of the image, for a canvas or a shot without a saved page.
- **Mark:** `REGION:TEXT`, for example `--point "text=Save:Saves at once"`. The text says what is new or what to see, in four words or less, not the name of the control.
- **Style:** the finished look. There is no default: choose it.
- **Bare:** round corners and a shadow, with no backdrop.

## Take the shot

Use the browser you have, with its session. Start the app when it does not run. Read its source only to learn the steps of a flow.

1. **In one message:** choose a folder for the shots (`DIR` below) and copy `page.js` into it, load your browser tools, and read what you need of the project. Then open the page.
   `DIR=$(mktemp -d); cp <this-skill-dir>/scripts/page.js "$DIR"; echo "$DIR"` works for most browser tools: many may write only to the project and to the folder for temporary files.
2. **In one message, in this order:** set the window, act on the page, save the page, take the screenshot, run the command and read its `--look` file. The calls run one after the other, so nothing
   here needs a turn of its own.

| Do                  | Chrome DevTools MCP                                                                                                | Another tool                                                      |
| ------------------- | ------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------- |
| Set the window once | `emulate` with `viewport: "1040x640x2"`, `colorScheme: "light"`. A phone: `"390x844x2"`                            | 1040 x 640 at a pixel ratio of 2, in light colors                 |
| Act on the page     | `evaluate_script` with `() => [...document.querySelectorAll("button")].find(b => b.innerText == "Refund").click()` | The same, or its click tool                                       |
| Save the page       | `evaluate_script` with `sourcePath: "DIR/page.js"`, `filePath: "DIR/a.json"`                                       | Run the file `page.js` in the page and write the result to a file |
| Take the screenshot | `take_screenshot` with `filePath: "DIR/a.png"`, `fullPage: true`                                                   | The whole page, as a `.png`                                       |

- **A browser that you drive from the shell** (`playwright-cli`, `agent-browser` and others): chain all of it in one call, up to the `capture` command.
- **`page.js` waits by itself** for data, fonts and animations, and hides a cookie banner. Save the page first and take the screenshot right after it, each time the page changed.
- **Write no wait loop of your own:** one that never ends blocks the browser for minutes. To act on a page that still loads, run `page.js` once before the first action.
- **A message that goes away after seconds:** make it stay 9 seconds longer, with this before the click, in the same call:
  `window.tick ??= setTimeout; window.setTimeout = (f, ms, ...a) => tick(f, ms > 1000 ? ms + 9000 : ms, ...a)`. Then save the page and take the screenshot in the same message, without a wait.
- **`fullPage` always.** The script cuts it to one window, or to where the lowest mark ends.
- **A thing in a panel that scrolls:** `scrollIntoView({ block: "center" })` on it first.
- **A tool that can't run a file, or a simulator or a desktop app** -> [`custom.md`](references/custom.md#shots-without-a-saved-page). Never type `page.js` out or print its result: it costs thousands
  of tokens.

## Pick the command

`a.png` stands for `DIR/a.png`.

| You want to show                              | Run                                                                                                                                            |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| One page, and one to three things on it       | `capture shot a.png -o out.png --style ink --point "text=Save:Saves at once"`                                                                  |
| Four or more things on one page               | The same with more `--point`. The texts move below the page.                                                                                   |
| A number, an icon or a part too small to read | `capture shot a.png -o out.png --style ink --zoom "#p95:Up 61%"`                                                                               |
| A new screen or feature, to announce it       | `capture shot a.png -o out.png --style frost --title "Undo a deploy" --point "text=Undo:One click"`                                            |
| What changed, one thing or many               | `capture change old.png new.png -o out.png --style ink`                                                                                        |
| One part of what changed                      | `capture change old.png new.png -o out.png --style ink --at "[role=dialog]" --point "text=Reason:New field"`                                   |
| One page in light and in dark                 | `capture change light.png dark.png -o out.png --style ink`                                                                                     |
| How to do something, in two or more actions   | `capture film 0.png 1.png 2.png -o out.mp4 --style ink --do "click text=New:Click New" --do "type text=Name:Type a name"`                      |
| One action with a result that is easy to miss | `capture film 0.png 1.png -o out.mp4 --style ink --do "click text=Save:Save" --result "[role=status]:Saved"`                                   |
| A plain screen, or many screens in a row      | `capture shot a.png -o out.png --bare`                                                                                                         |
| Text output, or a change that nobody can see  | No picture. Paste the text. `change` prints that both sides are identical: quote that line.                                                    |

- **`change` finds the changes, names them, and picks the layout itself**, also the grid of numbered close-ups for many small changes, and it shows an open dialog whole. When one of its texts is
  vague, run it once more with a `--point` for each. A `warning` about changes with no mark names what the picture leaves out.
- **The old side** is the old build on a second port, or a shot from before you changed the code. Take both in the same window.
- **`film` needs one shot before the first step and one after each step**, all in one window. It draws the pointer, the clicks, the typing and the camera itself. More: [`film.md`](references/film.md).
- **More than one picture for one place:** make the one that carries the point first. Extra screens are `--bare`. Make them all in one call, chained with `;`.
- **Every other flag:** `--full` (the whole page), `--redact REGION` (private data, one flag for each), `--brace REGION:TEXT` (a group), `--bracket REGION:TEXT` (an area, such as two bars of a chart),
  `--underline REGION:TEXT` (a word), `--subtitle`, `--address`, `--marks S`. For `change`: `--names "Free,Pro"` in place of Before and After.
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
- **Add `--look` with a new, literal path** (`--look /tmp/capture-save-3f7.png`, no variable) **and read that file in the same message as the command**: it saves a turn. Without the flag there is no
  check picture.
- **Read the `--look` file once, and never the output as well.** It has the whole picture small and each marked spot sharp, for a fraction of the tokens: what is right in it is right in the output.
  Check that each arrow points at the right thing.
- **Several outputs?** End the same call with `capture look a.png b.png c.mp4 --look /tmp/capture-all-3f7.png`: one picture of them all. Read only that one, in the same message.
- **A `warning`** names the text and the fix. The file is written either way.

## Deliver it

- **A PR:** the **git** skill owns the upload and the place in the body. Write to a temp folder and never commit the file.
- **More than the PR body takes:** a pull request artifact, with the **gh-pr-artifact** skill.
- **`.png` or `.webp`, and `.mp4` for motion.** A `.gif` only where a video does not play: `capture clip a.mp4 -o a.gif --keep-pauses`.

## Router

- **Mark up a screenshot without a saved page, or draw something the flags can't** -> [`custom.md`](references/custom.md)
- **Every step and choice for a clip, or a recording from another tool** -> [`film.md`](references/film.md)
- **A page with a slider and a pixel difference view** -> [`compare.md`](references/compare.md)

## On failure

- **An `error:` line** names the bad value and the fix. `capture <command> --help` lists every flag.
- **The browser tool can't find or write a file:** it runs in another folder. Give it full paths, in a folder that it may write to.
- **No browser tool at all:** ask the user for a screenshot, or use a browser on this machine from the shell (e.g. `google-chrome --headless --screenshot`), and mark that file by pixels.
- **`uv: command not found`** -> `brew install uv`, or `mise use -g uv`.

## Compatibility

Needs: `uv`, and the network on the first run (PyPI). A browser tool that can save a screenshot to a file. For clips, `ffmpeg`; without one, `uv` fetches it.
Hosts: Claude Code on macOS yes. Linux: the script yes. A host whose browser tool only shows a screenshot and can't save it: no.
