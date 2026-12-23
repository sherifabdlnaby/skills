# Before and after, pixel for pixel

`change` makes one picture. `compare` makes a page with a slider, side by side, fade, and a Difference view. `capture` stands for `uv run <capture-skill-dir>/scripts/capture.py`, written in full in
each call.

```sh
capture raw <page> -o before.png
capture compare before.png <page> -o compare.html --title "Billing: usage meter" --caption "The plan card shows usage." \
  --before-label "Before, main 1a2b3c4" --after-label "After, 5d6e7f8"
```

## Take both sides the same way

Color in the Difference view where the change does not reach means that one side is wrong. Fix the shot, never the picture.

- **Same machine and same build mode.** Text renders differently on another machine.
- **Same data and clock:** the same seed data, a frozen time, the same locale and time zone.
- **`--do` runs on both sides.** The old side stops at a step that it does not have, and a `note` says so.
- **A `.png` from your own tool:** the same size and scroll position, the text cursor hidden, the pointer away.
- **Two identical sides write no page.** For a change with no visible effect, quote the line that `compare` prints. It proves only that state, that size and that theme.

## Publish the page

It is one self-contained `.html` file with lossless images. A pull request artifact shows it in the Artifacts tab of the PR: load the **gh-pr-artifact** skill for the command and its approval rules.

- **Publish under one stable name** (`Before and after`) after each push, so that it replaces the last version.
- **Pass the commit of the new side** as `--commit <full SHA>`, on a retry too. Without it GitHub ties the page to the head at the time of the publish.
- **Keep one `change` picture in the PR body** for a reader who has the tab off.
