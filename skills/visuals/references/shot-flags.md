# shot.py flags

The complete contract of `scripts/shot.py`. Never read the script. Every default is the fast path: add a flag only when the default does not fit.

```sh
shot still   <shot>           -o <out.png|.webp>  [marks] [look]
shot pair    <before> <after> -o <out.png|.webp>  [marks] [--layout horizontal|vertical]
shot compare <before> <after> -o <out.html>       [--crop X,Y,W,H] [--title ..] [--caption ..] [--before-label ..] [--after-label ..]
shot clip    <recording>      -o <out.mp4|.gif>   [--caption [START-END:]TEXT].. [--crisp] [--keep-pauses]
```

`shot` stands for `uv run <visuals-skill-dir>/scripts/shot.py`. Write it in full in each call: a shell variable that holds it does not split in zsh.

## Regions and scale

- **A region is `X,Y,W,H` in CSS pixels of the shot**, an arrow target is `X,Y`. `--scale` is the device pixel ratio the shot was taken at (default 1). A shot at 1280 x 800 and scale 2 is
  2560 x 1600 pixels, and its regions stay in the 1280 x 800 space.
- **Regions never shift.** With `--crop`, marks keep the coordinates of the whole shot.

## Marks (`still` and `pair`; on a pair they go on the after side)

Repeat a flag for more marks.

| Flag                          | Draws                                                                                                   |
| ----------------------------- | ------------------------------------------------------------------------------------------------------- |
| `--box X,Y,W,H[:LABEL]`       | An outline. The label is optional.                                                                      |
| `--arrow X,Y:LABEL`           | An arrow to a point, from its label.                                                                    |
| `--step X,Y,W,H:LABEL`        | A numbered outline, numbered in the order given.                                                        |
| `--spotlight X,Y,W,H[:LABEL]` | Dims everything but the region.                                                                         |
| `--redact X,Y,W,H`            | A solid block over private data. On a pair it covers both sides.                                        |
| `--caption TEXT`              | One line under the picture.                                                                             |
| `--step-text below\|beside`   | Step text in a legend under the picture (default), or beside each number on the picture.                |
| `--accent COLOR`              | The color of the marks, red by default. Change it when the subject itself is red: `--accent "#2563eb"`. |

- **The script puts each label on the emptiest free side of its mark.** It warns when every side covers part of the picture, and fails with `No room for the label` when no side fits.
- **Rows closer than a box is thick?** A box outline covers its neighbors: box the group, or use an arrow.
- **A pair gets a `Before` and an `After` title bar.**

## Crop and size

| Flag             | Does                                                                                                  |
| ---------------- | ----------------------------------------------------------------------------------------------------- |
| `--crop marks`   | Cuts to the marks plus a margin, and never smaller than a readable piece of the page. The quick crop. |
| `--crop X,Y,W,H` | Cuts to a region you choose. Use it to keep a heading in view, and for both sides of a pair.          |
| `--width PX`     | The largest output width. Lower it when the file is over the size target.                             |

- **The output is at most 1600 pixels wide** unless `--width` says otherwise: a wide crop makes small text.
- **`.png` or `.webp`.** Pick `.webp` for a framed shot: a backdrop needs full color, and the PNG is about twice the size.
- **No JPEG.** It smears text.

## Frame and backdrop (`still` only)

| Flag               | Value                 | Use it for                                                                                        |
| ------------------ | --------------------- | ------------------------------------------------------------------------------------------------- |
| `--frame shadow`   | default, whole window | Padding, round corners, a shadow, and a backdrop. A web page, a panel, a terminal.                |
| `--frame mac`      |                       | The same with a macOS title bar. Only a whole window of a desktop app.                            |
| `--frame none`     | default with `--crop` | The plain shot. Use it when the picture sits in a table or beside others.                         |
| `--backdrop auto`  | default               | A color with contrast to the shot: deep for a light app, light for a dark app.                    |
| `--backdrop NAME`  | below                 | A fixed look.                                                                                     |
| `--backdrop COLOR` | `#0ea5e9`             | A brand color. Two colors, `#0ea5e9,#6366f1`, make a gradient.                                    |
| `--backdrop clear` |                       | Transparent: the padding and the shadow stay. For a README or docs, where the page theme changes. |

| Name     | Looks like            | Good with                | Avoid with  |
| -------- | --------------------- | ------------------------ | ----------- |
| `ocean`  | blue to violet        | a light app, a dark app  |             |
| `sunset` | orange to pink        | a dark app               |             |
| `mint`   | green to cyan         | a dark app               |             |
| `slate`  | gray blue, dark       | a light app              |             |
| `paper`  | near white            | a dark app               | a light app |
| `night`  | near black            | a light app              | a dark app  |

- **A clear backdrop has no shadow on a dark page:** a dark app on a dark page keeps only a thin outline. Look at the file on white and on a dark color.
- **One backdrop for every shot in one PR.** The script prints the colors `auto` chose (`backdrop #2f54bc,#6f2fbc`): pass them to `--backdrop` on the next shots.
- **A caption and a step legend sit on the backdrop** of a framed shot, and in a dark bar under an unframed one.

## Pair layout

`--layout vertical` stacks before over after, `horizontal` puts them side by side. The default is vertical for a wide region (a row, a toolbar, a table) and horizontal for the rest. Both shots must
have the same size.

## What the script prints

```text
out.png  1600x1176  backdrop #2f54bc,#6f2fbc  77 KB  145 ms
warning: out.png is 720 KB. Target: 500 KB. Crop to the subject (--crop marks), or lower --width.
```

- **One line for the file:** path, pixel size, what it chose, file size, time.
- **A `warning:` line** when the file is over a size or length target. The script writes the file and exits with code 0.
- **`error: ...` and exit code 1** when it cannot make the file. The message names the fix.

`compare` and `clip` have their own pages: [`compare.md`](compare.md), [`clip.md`](clip.md).
