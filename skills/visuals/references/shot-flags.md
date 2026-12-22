# shot.py flags

The complete contract of `scripts/shot.py`. Never read the script. Every default is the fast path: add a flag only when the default does not fit.

```sh
shot still   <shot|url>       -o <out.png|.webp>  [marks] [look] [page]
shot pair    <before> <after> -o <out.png|.webp>  [marks] [--layout horizontal|vertical] [page]
shot compare <before> <after> -o <out.html>       [--crop REGION] [--title ..] [--caption ..] [--before-label ..] [--after-label ..] [page]
shot capture <url>            -o <shot.png>       [--selector SELECTOR].. [page]
shot sheet   <picture>..      -o <check.png>      [--columns N]
shot clip    <recording>      -o <out.mp4|.gif>   [--caption [START-END:]TEXT].. [--crisp] [--keep-pauses]
```

`shot` stands for `uv run <visuals-skill-dir>/scripts/shot.py`. Write it in full in each call: a shell variable that holds the whole command does not split in zsh.

## Shots and regions

A shot is a URL (`http`, `https`, `file`) or a `.png` file. `<before>` and `<after>` each take one or the other.

- **On a URL shot, a region is a CSS selector:** `--box "#save:Now right-aligned"`. The first element that matches is the region. The text after the last colon that leaves a selector which
  matches is the label, so `--step "li:nth-child(2):Second row"` works.
- **On a `.png`, a region is `X,Y,W,H` in CSS pixels,** and an arrow target is `X,Y`. Numbers work on a URL shot too.
- **A pair finds its selectors on the after page,** and cuts both sides with that one region. When the change moves the layout, crop to a wider container. The before side is a `.png` from
  `capture`, or the URL of a second server that runs the base commit.
- **An arrow to a selector points at the middle of the element.**
- **Regions never shift.** With `--crop`, marks keep the coordinates of the whole shot.

| Page flag             | Does                                                                                                           |
| --------------------- | -------------------------------------------------------------------------------------------------------------- |
| `--size WxH`          | The viewport of a URL shot, 1280x800 by default. The shot is the viewport: make it taller for content below.   |
| `--scale N`           | The device pixel ratio. A URL shot is taken at 2. For a `.png` it is 1 by default: give the shot's true ratio. |
| `--wait-for SELECTOR` | Takes the URL shot only after this element is on the page. For content that loads after the page does.         |
| `--dark`              | Takes the URL shot in the page's dark mode.                                                                    |

- **The script waits for the page load and the fonts, and asks the page for reduced motion.** Content that comes later needs `--wait-for`.
- **A URL shot comes from a new browser profile:** not signed in, no stored state, and no click or scroll before the shot.

`capture` writes the shot and prints one line for each `--selector`: `#save: 1010,640,120,36`.

## A shot from your own tool

For a state that a URL does not show: signed in, a dialog open, a simulator.

- **Set the size yourself,** 1280 x 800 at scale 2, and save a PNG. Wait until the screen is still.
- **Read each region from the app in the same step as the shot,** never by eye. In a browser tool:

  ```js
  (s => { const r = document.querySelector(s).getBoundingClientRect(); return `${r.x},${r.y},${r.width},${r.height} scale=${devicePixelRatio}` })("<selector>")
  ```

- **Pass `--scale`** with the ratio that the snippet printed. Under 2, set the device pixel ratio of your tool to 2 and take the shot again: a larger `--scale` adds no detail.
- **A list of regions that you did not read yourself may not match the shot.** A box that sits off its target means that the list is from another state of the page.
- **Two shots and no regions?** `shot compare before.png after.png -o compare.html` prints the regions that changed.

## Marks (`still` and `pair`; on a pair they go on the after side)

Repeat a flag for more marks.

| Flag                         | Draws                                                                                                    |
| ---------------------------- | -------------------------------------------------------------------------------------------------------- |
| `--box REGION[:LABEL]`       | An outline. The label is optional.                                                                       |
| `--arrow POINT:LABEL`        | An arrow to a point, from its label.                                                                     |
| `--step REGION:LABEL`        | A numbered outline, numbered in the order given.                                                         |
| `--spotlight REGION[:LABEL]` | Dims everything but the region.                                                                          |
| `--redact REGION`            | A solid block over private data. On a pair it covers both sides. Fake the data at the source if you can. |
| `--caption TEXT`             | One line under the picture.                                                                              |
| `--step-text below\|beside`  | Step text in a legend under the picture (default), or beside each number on the picture.                 |
| `--accent COLOR`             | The color of the marks, red by default. Change it when the subject itself is red: `--accent "#2563eb"`.  |

- **The script puts each label on the emptiest free side of its mark.** A box or a spotlight label with no free side goes under the picture, and the script says so. An arrow or a step label warns
  when it covers part of the picture, and fails with `No room for the label` when no side fits: crop wider, or shorten the label.
- **Rows closer than a box is thick?** A box outline covers its neighbors: box the group, or use an arrow.
- **One box around a group of like elements is one mark,** and a redaction is not a mark.

## Crop and size

| Flag            | Does                                                                                                  |
| --------------- | ----------------------------------------------------------------------------------------------------- |
| `--crop marks`  | Cuts to the marks plus a margin, and never smaller than a readable piece of the page. The quick crop. |
| `--crop REGION` | Cuts to a region you choose: the container of the change. A selector crop keeps a small margin.       |
| `--width PX`    | The largest output width. No limit by default. Only for a place that needs a smaller picture.         |

- **The picture keeps every pixel of the shot, and 2x is the minimum.** The script warns when the page shows at less than 2x, from a 1x shot or from `--width`. Fix the shot; do not ship the file.
- **A page wider than about 900 CSS pixels shows with small text in a PR,** at any resolution: crop to the subject.
- **`.png` or `.webp`.** Pick `.webp` for a framed shot: a backdrop needs full color, and the PNG is about twice the size.
- **No JPEG.** It smears text.

## Frame and backdrop (`still` only)

| Flag               | Value                 | Use it for                                                                                        |
| ------------------ | --------------------- | ------------------------------------------------------------------------------------------------- |
| `--frame mac`      | default, whole window | Padding, round corners, a shadow, a backdrop, and a macOS title bar with its three lights.        |
| `--frame shadow`   |                       | The same with no title bar. A phone screen, a panel, or a shot that has its own title bar.        |
| `--frame none`     | default with `--crop` | The plain shot. Use it when the picture sits in a table or beside others.                         |
| `--backdrop auto`  | default               | A color with contrast to the shot: deep for a light app, light for a dark app.                    |
| `--backdrop NAME`  | below                 | A fixed look.                                                                                     |
| `--backdrop COLOR` | `#0ea5e9`             | A brand color. Two colors, `#0ea5e9,#6366f1`, make a gradient.                                    |
| `--backdrop clear` |                       | Transparent: the padding and the shadow stay. For a README or docs, where the page theme changes. |

| Name     | Looks like      | Good with               | Avoid with  |
| -------- | --------------- | ----------------------- | ----------- |
| `ocean`  | blue to violet  | a light app, a dark app |             |
| `sunset` | orange to pink  | a dark app              |             |
| `mint`   | green to cyan   | a dark app              |             |
| `slate`  | gray blue, dark | a light app             |             |
| `paper`  | near white      | a dark app              | a light app |
| `night`  | near black      | a light app             | a dark app  |

- **A clear backdrop has no shadow on a dark page:** a dark app on a dark page keeps only a thin outline. Look at the file on white and on a dark color. A `pair` and a `clip` have no backdrop.
- **One backdrop for every shot in one PR.** The script prints the colors `auto` chose (`backdrop #2f54bc,#6f2fbc`): pass them to `--backdrop` on the next shots.
- **A caption and a step legend sit on the backdrop** of a framed shot, and in a dark bar under an unframed one.

## Pair layout

`--layout vertical` stacks before over after, `horizontal` puts them side by side. The default is vertical for a wide region (a row, a toolbar, a table) and horizontal for the rest. Both shots must
have the same size: `capture` and a URL shot with the same page flags match.

## Sheet

`shot sheet a.png b.webp c.png -o check.png` puts the pictures in one, each under its number and file name, so one look checks them all. It is for your check, not for the reader. For a clip, give
it the check sheet that `clip` printed.

## What the script prints

```text
out.png  2918x2014  backdrop #2f54bc,#6f2fbc  77 KB  145 ms
warning: out.png is 720 KB. Target: 500 KB. Crop to the subject (--crop marks), or write a .webp.
```

- **One line for the file:** path, pixel size, what it chose, file size, time.
- **A `warning:` line** when the file is over a size or length target, or a label covers part of the picture. The script writes the file and exits with code 0.
- **`error: ...` and exit code 1** when it cannot make the file. The message names the fix.

`compare` and `clip` have their own pages: [`compare.md`](compare.md), [`clip.md`](clip.md).
