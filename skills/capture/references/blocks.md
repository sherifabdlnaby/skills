# HTML blocks

`capture` stands for `uv run <capture-skill-dir>/scripts/capture.py`, written in full in each call, and `DIR` for the folder of your screenshots. Each command writes one `.html` file with its pictures
inside. `--title` and `--caption` put a headline and one sentence above it. `--redact REGION` covers private data.
`--accent` and `--backdrop` work as in a picture, and there is no `--frame`.

```sh
capture compare DIR/old.png DIR/new.png -o fix.html --style ink --title "Billing: usage meter" --before-label "Before, main 1a2b3c4" --after-label "After, 5d6e7f8"
capture compare DIR/old.png DIR/new.png DIR/old-dark.png DIR/new-dark.png --states "Light,Dark" -o themes.html --style ink
capture states DIR/list.png DIR/empty.png DIR/phone.png --names "List,Empty,Phone" -o states.html --style paper
capture steps DIR/0.png DIR/1.png DIR/2.png -o invite.html --style paper --do "click text=Invite:Click Invite" --do "type text=Work email:Type an email" --result "[role=status]:Invite sent"
capture hotspots DIR/a.png -o tour.html --style blueprint --point "text=Seats:Counts invited people too, so it can pass the number of members"
capture player DIR/rec.mp4 -o flicker.html --style ink --part 2-4
```

- **`steps` takes the screenshots and the `--do` lines of `film`**, so one set of screenshots makes both. A reader clicks through at their own speed.
- **A `hotspots` note is a sentence**, not the four words of a mark. The note that the reader picks lights up its part of the screen.
- **`player` shows a recording or an `.mp4` of `film` or `clip`** frame by frame. It has no sound. When 60 frames a second do not fit, it shows fewer and says so: `--part` with fewer seconds
  keeps more. An `.mp4` that is only there to be watched is smaller and sharper on its own.
- **A block shows what to click by moving.** Until the reader first uses it, everything that they can pick breathes and the slider sways. After that, only what they pick breathes, a few times. It
  holds still for a reader whose system asks for less motion.

## Before and after, pixel for pixel

Color in the Difference view of `compare` where the change does not reach means that one side is wrong. Fix the screenshot, never the picture.

- **Same machine and same build mode.** Text renders differently on another machine.
- **Same data and clock:** the same seed data, a frozen time, the same locale and time zone.
- **Same window, same scroll position,** the text cursor hidden, the pointer away.
- **A pair with two identical sides is left out.** For a change with no visible effect, quote the line that `compare` prints. It proves only that state, that size and that theme.

## Put blocks in your own page

A block changes nothing outside itself, and each can have its own style:

```sh
cat intro.html DIR/fix.html DIR/states.html > page.html
```

- **`intro.html` is yours:** any HTML, such as text, a table or an SVG. Give it its own text and background color, because the page behind it can be light or dark.
- **To match the blocks**, use their CSS variables: `--capture-accent`, `--capture-on-accent`, `--capture-card`, `--capture-text`, `--capture-muted`, `--capture-canvas`, `--capture-line`,
  `--capture-font`, `--capture-corner`. The last block in the page sets them.
- **Never open or edit a finished block:** its pictures are thousands of lines of text. To change it, run its command again.

## Publish it on a pull request

A pull request artifact shows the page in the Artifacts tab of the PR: load the **gh-pr-artifact** skill for the command and its approval rules.

- **Give each page its own name** (`Before and after`, `Sign-up flow`), and publish under the same name after each push, so that it replaces the last version.
- **Pass the commit of the new side** as `--commit <full SHA>`, on a retry too. Without it GitHub ties the page to the head at the time of the publish.
- **Keep one picture of the point in the PR body**, from `change` or `shot`, for a reader who has the tab off.
- **The tab blocks more than a browser does** ([reports](https://github.com/orgs/community/discussions/214960)): a `<script>` element never runs, no video plays, and nothing loads from the network.
  Blocks work there. In your own HTML, use CSS, `<details>`, `data:` images, and script in attributes such as `onclick`, which does run.
- **Stay under 3 MB.** GitHub names no limit, and some larger pages failed. The script warns.
