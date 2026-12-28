---
name: capture
description: >
  Load before you show a person how a UI looks, what changed in it, or how to do something in it: for a PR, an issue, a bug report, a README, docs, a chat or an email, also for one quick screenshot, and
  when nobody says "screenshot". It turns any screenshots or screen recording, that you take or that you got, into marked pictures, a clip or an interactive HTML page in a finished look, with one command. Load it before you open those
  files: it shows them to you for a tenth of the tokens. Not for checking your own UI work, a diagram, or a chart.
license: MIT
argument-hint: "[shot|change|film|clip|compare|states|steps|hotspots|player|look|batch]"
metadata:
  author: sherifabdlnaby
  version: "1.0.0"
---

# capture

Screenshots or a recording in, finished pictures, a clip or HTML out. It does not matter which tool took them. Pick the row and the style, run it, read the lines it prints. Assume `uv` is installed;
do not probe for it, and never open the scripts.

`capture` below stands for `uv run <this-skill-dir>/scripts/capture.py`. Write it in full in each call: a shell variable that holds the whole command does not split in zsh.

**Versions.** Checked against uv 0.13.17, Pillow 13.0.0, ffmpeg 9.0, chrome-devtools-mcp 1.17.0, agent-device 0.21.41 and gh-pr-artifact 0.5.1 on 2026-12-23.

It writes only the files that you name with `-o` and `--look`.

## Concepts

- **Screenshot:** a `.png` of a UI, from any tool or from the user.
- **Names:** `NAME.json` beside `NAME.png`, from a browser or a simulator. It says what stands where, so that you point at things by their text and need not read the screenshot. Optional.
- **Region:** where a mark goes. The first match counts:
  - `text=Roll back`: the element with that text or label. An exact match wins.
  - `tr:has-text("10476")`: the row that holds a text. `text=Deck shoes >> b` is the `b` in that element or next to it.
  - `text=Rope & text=Deck shoes`: everything from the one to the other.
  - Any CSS selector.
  - `X,Y,W,H` for a screenshot without names, or for a canvas: pixels of the screenshot, or of a sheet when you add `--sheet`.
- **Sheet:** one small picture of many screenshots or outputs, from `capture look a.png b.png -o sheet.png`, or from `--look sheet.png` on a command. Read it in place of the files, for a fraction of
  the tokens.
- **Mark:** `REGION:TEXT`, for example `--point "text=Save:Saves at once"`. The text says what is new or what to see, in four words or less, not the name of the control. The script numbers two or
  more marks itself: write no number in a text.
- **Style:** the look of the marks and the texts. There is no default: choose it.
- **Backdrop:** the ground behind the screenshot and its frame. You choose it apart from the style, by its use and never by a look: [Pick the backdrop](#pick-the-backdrop).
- **Frame:** what is drawn around the screenshot, a browser or hardware. A page that was saved in a browser gets a browser bar, and a narrow one a phone, by themselves:
  [Pick the frame](#pick-the-frame).
- **Block:** an `.html` file that a reader can click through. It opens on its own, and joins with your own HTML.
- **Bare:** only the screenshot, with round corners and a shadow: no backdrop and no frame.

## Get the screenshots

| You have                              | Do                                                                                                                                                       |
| ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Screenshots, and nothing else         | `capture look a.png b.png -o /tmp/sheet-3f7.png` and read that sheet, in one message. Take each `X,Y,W,H` from it, and pass the sheet as `--sheet`.      |
| A web page and a browser tool         | Save the page and take the screenshot, as below. Then use names.                                                                                         |
| A simulator, with a tool on the shell | `agent-device snapshot --json > a.json` and `agent-device screenshot a.png --pixel-density 3`, or `idb ui describe-all --json > a.json`. Then use names. |

- **Never read a screenshot itself**, one that you took or one that you got: a sheet shows it for a tenth of the tokens. With names, and a request that names the thing, read neither: point at its
  text.
- **The script converts the scale of the sheet.** Do no math, and take no position from another picture.
- **Another tool that knows where things are:** write `a.json` yourself, with only what you point at: `[{"text": "Pay", "x": 20, "y": 200, "width": 100, "height": 40}]`.
- **Take the box of the whole control**, not a point in it. The arrow stops at its edge.
- **All screenshots of one feature in one message**, in one window: act, save, shoot, act, save, shoot.

### In a browser

Use the browser you have, with its session. Start the app when it does not run. Read its source only to learn the steps of a flow.

1. **In one message:** choose a folder for the screenshots (`DIR` below) and copy `page.js` into it, load your browser tools, and read what you need of the project. Then open the page.
   `DIR=$(mktemp -d); cp <this-skill-dir>/scripts/page.js "$DIR"; echo "$DIR"` works for most browser tools: many may write only to the project and to the folder for temporary files.
2. **In one message, in this order:** set the window, act on the page, save the page, take the screenshot, run the command and read its `--look` file. The calls run one after the other, so nothing
   here needs a turn of its own.

| Do                  | Chrome DevTools MCP                                                                                                | Another tool                                                      |
| ------------------- | ------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------- |
| Set the window once | `emulate` with `viewport: "1040x640x2"`, `colorScheme: "light"`. A phone: `"390x844x2"`                            | 1040 x 640 at a pixel ratio of 2, in light colors                 |
| Act on the page     | `evaluate_script` with `() => [...document.querySelectorAll("button")].find(b => b.innerText == "Refund").click()` | The same, or its click tool                                       |
| Save the page       | `evaluate_script` with `sourcePath: "DIR/page.js"`, `filePath: "DIR/a.json"`                                       | Run the file `page.js` in the page and write the result to a file |
| Take the screenshot | `take_screenshot` with `filePath: "DIR/a.png"`, `fullPage: true`                                                   | The whole page, as a `.png`                                       |

- **No browser tool, only a shell** -> [`shell.md`](references/shell.md), before you write a script of your own. With another browser on the shell (`playwright-cli`, `agent-browser`), chain all of it
  in one call, up to the `capture` command.
- **`page.js` waits by itself** for data, fonts and animations, and hides a cookie banner. Save the page first and take the screenshot right after it, each time the page changed.
- **Write no wait loop of your own:** one that never ends blocks the browser for minutes. To act on a page that still loads, run `page.js` once before the first action.
- **A message that goes away after seconds:** make it stay 9 seconds longer, with this before the click, in the same call:
  `window.tick ??= setTimeout; window.setTimeout = (f, ms, ...a) => tick(f, ms > 1000 ? ms + 9000 : ms, ...a)`. Then save the page and take the screenshot in the same message, without a wait.
- **`fullPage` always.** The script cuts it.
- **A thing in a panel that scrolls:** `scrollIntoView({ block: "center" })` on it first.
- **A tool that can't run a file:** never type `page.js` out or print its result, it costs thousands of tokens. Use the sheet.

## Pick the command

`a.png` stands for `DIR/a.png`. Every command in this table ends with `--look` and a new path that you write out, with no variable in it, and you read that file in the same message:
[Check it](#check-it).

| You want to show                                                       | Run                                                                                                                       |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| One page, and one to three things on it                                | `capture shot a.png -o out.png --style ink --point "text=Save:Saves at once" --look /tmp/capture-save-3f7.png`            |
| Four or more things on one page                                        | The same with more `--point`. The texts move below the page.                                                              |
| A number, an icon or a part too small to read                          | `capture shot a.png -o out.png --style ink --zoom "#p95:Up 61%"`                                                          |
| A new screen or feature, to announce it                                | `capture shot a.png -o out.png --style frost --title "Undo a deploy" --point "text=Undo:One click"`                       |
| What changed, one thing or many                                        | `capture change old.png new.png -o out.png --style ink`                                                                   |
| One part of what changed                                               | `capture change old.png new.png -o out.png --style ink --at "[role=dialog]" --point "text=Reason:New field"`              |
| One page in light and in dark                                          | `capture change light.png dark.png -o out.png --style ink`                                                                |
| How to do something, in two or more actions                            | `capture film 0.png 1.png 2.png -o out.mp4 --style ink --do "click text=New:Click New" --do "type text=Name:Type a name"` |
| One action with a result that is easy to miss                          | `capture film 0.png 1.png -o out.mp4 --style ink --do "click text=Save:Save" --result "[role=status]:Saved"`              |
| Real motion or time: an animation, a load, a drag, a bug that flickers | Record it with your tool, then `capture clip rec.mp4 -o out.mp4 --style ink`: [`film.md`](references/film.md#a-recording) |
| A plain screen, or many screens in a row                               | `capture shot a.png -o out.png --bare`                                                                                    |
| Text output, or a change that nobody can see                           | No picture. Paste the text. `change` prints that both sides are identical: quote that line.                               |

- **`change` finds the changes, names them, and picks the layout itself**, also the grid of numbered close-ups for many small changes, and it shows an open dialog whole. When one of its texts is
  vague, run it once more with a `--point` for each. Keep a grid with `--layout grid`: with fewer than four points the script picks another layout. A `warning` about changes with no mark names what
  the picture leaves out.
- **A picture shows the first window of the page**, and more when a mark sits lower. A page that must show to its end gets `--full`.
- **The old side** is the old build on a second port, or a screenshot from before you changed the code. Take both in the same window.
- **`film` needs one screenshot before the first step and one after each step**, all in one window. It draws the pointer, the clicks, the typing and the camera itself. More:
  [`film.md`](references/film.md).
- **Every other flag:** `--redact REGION` (private data, one flag for each), `--brace REGION:TEXT` (a group), `--bracket REGION:TEXT` (an area, such as two bars of a chart),
  `--underline REGION:TEXT` (a word), `--subtitle`, `--address`, `--marks S`. For `change`: `--names "Free,Pro"` in place of Before and After.
- **Real app, fake data.** Never a mock shown as the real page.

### More than one picture

`batch` reads one command from each line, without `capture` in front, and makes one sheet of all outputs:

```sh
D=<your DIR>; capture batch --style ink --look /tmp/undo-3f7.png <<END
shot $D/1.png -o out/1.png --point 'text=Undo:One click'
shot $D/2.png -o out/2.png --point 'text=Undone:Back in a second'
shot $D/3.png -o out/3.png --bare
END
```

- **`--style` and `--sheet` of the batch** count for each line that has none of its own.
- **A line that fails does not stop the others.** Run only that one again.
- **Each picture has its own backdrop.** `--shared-backdrop` gives all of them the one of the first, for pictures that stand next to each other.
- **Make the picture that carries the point first.** Extra screens are `--bare`.

### HTML that the reader can click

Show the change in the way that is clearest for its reader. A picture, a clip, a table, a page that you write yourself, or no page at all can each be the best one. When one of these blocks happens to
fit, it costs you one line in place of a page of HTML and CSS:

| Block                                                     | The reader                                                |
| --------------------------------------------------------- | --------------------------------------------------------- |
| `capture compare old.png new.png -o x.html --style ink`   | Drags a slider over before and after, also for each state |
| `capture states a.png b.png --names "Light,Dark" ...`     | Switches one screen between its states                    |
| `capture steps 0.png 1.png --do "click text=New:..." ...` | Goes through a flow at their own speed                    |
| `capture hotspots a.png --point "text=Seats:..." ...`     | Picks a note, and its part of the screen lights up        |
| `capture player rec.mp4 ...`                              | Steps through a clip frame by frame                       |

`cat intro.html x.html y.html > page.html` joins blocks with HTML of your own, and yours can use their colors. Flags, joining, and what a PR allows: [`blocks.md`](references/blocks.md).

## Pick the style

| Style       | Use it for                                                            |
| ----------- | --------------------------------------------------------------------- |
| `ink`       | Most changes, and always when something is wrong                      |
| `paper`     | Four or more labels on one page, and docs                             |
| `blueprint` | How something works: an API, a setup, an internal tool                |
| `frost`     | A launch, a changelog, a post                                         |
| `--bare`    | A single plain screen that is only there to be read, or many in a row |

The user names a style: use it. **One or two pictures that lead** a PR, a post or a page get a style. So does a picture made of several screenshots.

## Pick the frame

| `--frame`           | Use it for                                                                                                                         |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `browser`           | A page saved in a browser, by itself. `--address` changes its text, and gives a screenshot without a saved page its bar            |
| `phone`             | A narrow page, by itself                                                                                                           |
| `iphone`, `android` | A narrow page or an app, when you know the platform                                                                                |
| `laptop`, `monitor` | **Only when the user asks for one**, also not for a launch: they make the text smaller. A saved page keeps its browser bar in them |
| `none`              | A backdrop with only the screenshot on it                                                                                          |

- **A laptop or a monitor takes one shape of screenshot:** set the window to `1280x800` or `1440x810` first.
- **`--no-browser`** leaves the browser bar out, also on a laptop or a monitor: for a full-screen app or a desktop app.
- **`change` takes the phones and `none`.** It adds the browser bar itself where the layout has room.

## Pick the backdrop

Leave `--backdrop` out and the picture gets the one that suits its style. Name one when the picture is for something else than its style:

| `--backdrop` | Use it for                                                                |
| ------------ | ------------------------------------------------------------------------- |
| `tint`       | A review: one calm color, taken from the page. Comes with `ink`           |
| `dots`       | Docs and guides: dotted paper. Comes with `paper`                         |
| `grid`       | How something works: blueprint lines. Comes with `blueprint`              |
| `blur`       | A launch or a post: the page itself, blurred. Comes with `frost`          |
| `night`      | A light page that must stand out: dark gray. Never for a dark page        |

## Check it

- **`check: ok`** means that the script measured it: no mark hides text, and no two overlap. Taste is done: do not try other placements, styles or wordings. It can't know that you named the wrong
  element or wrote the wrong text.
- **Done is the first picture that is right.** Add nothing that nobody asked for, and do not read the output again.
- **`--look` writes the check picture**, and without the flag there is none. A read in the same message can't expand `$DIR`, so a path with a variable in it costs one more turn.
- **Read that sheet once, and never the output as well.** It has the whole picture small and each marked spot sharp. Check that each arrow points at the right thing.
- **A block has no `--look`.** Open it in your browser tool. With no browser, check the regions that the command prints.
- **A `warning`** names the text and the fix. The file is written either way.

## Deliver it

- **A PR:** the **git** skill owns the upload and the place in the body. Write to a temp folder and never commit the file.
- **More than the PR body takes, or a page to click:** a pull request artifact, with the **gh-pr-artifact** skill. Many pictures and clips go in a Markdown one, where videos play. HTML goes in as
  [`blocks.md`](references/blocks.md#publish-it-on-a-pull-request) says.
- **`.png` or `.webp`, and `.mp4` for motion.** Name the output `.gif` only where a video does not play.

## Router

- **A desktop app, a soft picture, or a drawing that the flags can't make** -> [`custom.md`](references/custom.md)
- **Every step and choice for a clip, a recording, or a GIF** -> [`film.md`](references/film.md)
- **An HTML page: a slider, states, a flow, notes, a player, or your own** -> [`blocks.md`](references/blocks.md)

## On failure

- **An `error:` line** names the bad value and the fix. `capture <command> --help` lists every flag.
- **The browser tool can't find or write a file:** it runs in another folder. Give it full paths, in a folder that it may write to.
- **No shell, no browser, no screenshot:** ask the user for one.
- **`uv: command not found`** -> `brew install uv`, or `mise use -g uv`.

## Compatibility

Needs: `uv`, and the network on the first run (PyPI). Screenshots as files. For clips, `ffmpeg`; without one, `uv` fetches it.
Hosts: Claude Code, Cursor and Antigravity on macOS yes. Linux and Windows: the script yes. A host whose tools only show a screenshot and can't save it: no.
