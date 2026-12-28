# Screenshots without names, and your own drawings

`capture` stands for `uv run <capture-skill-dir>/scripts/capture.py`, written in full in each call.

## Screenshots without names

Every flag of `shot`, `change` and `film` works, with regions from a sheet:

```sh
capture look old.png new.png -o sheet.png
capture change old.png new.png -o out.png --style ink --sheet sheet.png --point "812,40,96,30:New button"
```

- **`--address "app.example.com/members"`** adds the browser bar with that text, and `--frame phone` a phone. Without them the image gets no frame.
- **Two images from `change`** must have the same size. It finds the changed areas, but can't name them: give a `--point` for each.
- **Mark the screenshot, never a finished picture.** An output has its own frame and padding, and marking it again frames it twice.
- **A soft picture:** the screenshot was taken at a pixel ratio of 1. Take it at 2 or 3. `--scale 1` or `--scale 2` corrects the ratio that the script reads from the size.
- **A desktop app:** the screenshot tool of the system, e.g. `screencapture -l <window-id> a.png` on macOS.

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
