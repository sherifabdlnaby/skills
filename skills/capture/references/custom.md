# Your own shots and drawings

For what the saved page can't reach. `capture` stands for `uv run <capture-skill-dir>/scripts/capture.py`, written in full in each call.

## Shots without a saved page

A screenshot that you were given, a simulator, a desktop app, or a browser tool that can't run a file in the page. Every flag of `shot`, `change` and `film` works, and a region is `X,Y,W,H` in pixels
of the file.

```sh
capture look --ruler shot.png -o ruler.png
capture shot shot.png -o out.png --style ink --point "1790,40,140,70:New button" --address "app.example.com/members"
capture change old.png new.png -o out.png --style ink
```

- **Your tool can run a line of JavaScript:** ask the page for the region, in the same message as the screenshot. It takes the smallest element with that text, and prints `X,Y,W,H`:

  ```js
  (t => { const e = [...document.querySelectorAll("body *")].filter(e => e.textContent.includes(t) && e.offsetWidth).pop(), r = e.getBoundingClientRect(), k = devicePixelRatio; return [r.x, r.y, r.width, r.height].map(v => Math.round(v * k)).join() })("Save changes")
  ```

- **Otherwise read regions from the ruler picture, never from the plain image.** Your view of an image is scaled down, so a position read from it is off. The ruler shows lines with the pixel numbers
  of the file.
- **Take the box of the whole control**, not a point in it. The arrow stops at its edge.
- **`--address`** adds the browser bar with that text, and `--phone` a phone frame. Without them the image gets neither.
- **Two images from `change`** must have the same size. It finds the changed areas, but can't name them: give a `--point` for each.
- **A soft picture:** the shot was taken at a pixel ratio of 1. Take it at 2. `--scale 1` or `--scale 2` corrects the ratio that the script reads from the size.

## Draw your own marks

`--draw FILE` puts the shapes of your SVG file on the page of a `shot`, under the other marks. Use it for a path, a shape or a layout that no flag has.

```html
<svg xmlns="http://www.w3.org/2000/svg">
  <rect data-at="#chart" data-pad="6" rx="14" stroke="var(--accent)" stroke-width="3" />
  <path d="M700 300C640 420 480 420 420 330" stroke="var(--accent)" stroke-width="4" style="filter: var(--shadow)" />
</svg>
```

- **It knows `path`, `line`, `rect`, `circle`, `ellipse`, `polyline`, `polygon`, `text` and `g`**, with `stroke`, `stroke-width`, `fill`, `rx`, `font-size` and `font-weight`. A path takes M, L, H, V,
  Q, C and Z. There are no transforms.
- **Coordinates are CSS pixels of the page.**
- **`data-at="REGION"`** lays a rect or an ellipse over that region, and `data-pad` grows it. Prefer it to numbers.
- **`var(--accent)`** matches the style, light and dark. A `filter` gives the shape the shadow of the other marks.
- **The script does not check your drawing** for overlap. Read the `--look` file.
