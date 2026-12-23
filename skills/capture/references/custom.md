# Your own shots and drawings

For what the page commands can't reach. `capture` stands for `uv run <capture-skill-dir>/scripts/capture.py`, written in full in each call.

## Mark up a screenshot you have

Every flag of `shot` and `change` works on a `.png` or `.webp`, except `--do`, `--dark` and `--wait-for`. A region is `X,Y,W,H` in pixels of the file, because an image has no elements to select.

```sh
capture look --ruler shot.png
capture shot shot.png -o out.png --style ink --point "1790,40,140,70:New button" --address "app.example.com/members"
capture change old.png new.png -o out.png --style ink
```

- **Read regions from the ruler picture, never from the plain image.** Your view of an image is scaled down, so a position read from it is off. The ruler shows lines with the pixel numbers of the
  file.
- **Take the box of the whole control**, not a point in it. The arrow stops at its edge.
- **`--address`** adds the browser bar with that text. Without it the image gets no bar.
- **Two images from `change`** must have the same size. It finds the changed areas, but can't name them: give a `--point` for each.
- **A soft picture:** the shot was taken at 1x. Take it at a device pixel ratio of 2. `--scale 1` or `--scale 2` corrects the ratio that the script reads from the size.

## A page the script can't open

A sign-in that `--do` steps can't do (SSO, a passkey), a desktop app, a simulator: take the shot with your browser or device tool at 1040 x 640 and ratio 2, and mark that file. In a browser tool, read
each region in the same step as the shot, and multiply by the ratio:

```js
(s => { const r = document.querySelector(s).getBoundingClientRect(), k = devicePixelRatio; return [r.x, r.y, r.width, r.height].map(v => Math.round(v * k)).join() })("<selector>")
```

## Draw your own marks

`--draw FILE` puts your HTML or SVG on the page of a `shot`, under the frame, the backdrop and the other marks. Use it for a path, a shape or a layout that no flag has.

```html
<div data-at="#chart" data-pad="6" style="border: 3px solid var(--accent); border-radius: 14px"></div>
<svg width="1040" height="640"><path d="M700 300C640 420 480 420 420 330" fill="none" stroke="var(--accent)" stroke-width="4" style="filter: var(--shadow)" /></svg>
```

- **Coordinates are CSS pixels of the page.** Give an `svg` the size of the window.
- **`data-at="REGION"`** lays an element over that region, and `data-pad` grows it. Prefer it to numbers: it moves with the page.
- **`var(--accent)`, `var(--font)` and `var(--shadow)`** match the style, light and dark.
- **The script does not check your drawing** for overlap. Read the `look:` file.

## Something else entirely

`capture raw <page> -o shot.png --region "#save"` writes the untouched shot at 2x and prints the region of each selector. Build on that file with your own code.
