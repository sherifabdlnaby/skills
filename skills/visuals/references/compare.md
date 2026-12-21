# Before and after, pixel for pixel

Two shots that differ only where the change is. `pair` makes one picture of them, `compare` makes a page with a slider. `shot` stands for
`uv run <visuals-skill-dir>/scripts/shot.py`, written in full in each call.

## Capture both shots the same way

A pair is only as good as its two shots. Color in the Difference view where the change does not reach means a shot is wrong: fix the capture, never the picture.

```sh
shot capture <url> -o before.png
shot compare before.png <url> -o compare.html
```

Take the before shot on the base commit, change to the head commit, then give the `.png` and the URL. With two servers, give two URLs. The script takes both shots at the same size and scale, waits
for the fonts, and stops motion. The rest is yours:

- **Same machine and same build mode** for both shots. Text renders differently on another machine.
- **Same data and clock:** the same seed data, a frozen time, the same locale, time zone, and theme.
- **A `.png` from your own tool** follows [its own rules](shot-flags.md#a-shot-from-your-own-tool), and also: the same scroll position, the text cursor hidden, the pointer moved away, and no resize.

## A slider page: `compare`

```sh
shot compare before.png <url> -o compare.html \
  --title "Billing: usage meter" --caption "The plan card shows usage." \
  --before-label "Before, main 1a2b3c4" --after-label "After, 5d6e7f8"
```

```text
compare.html  2560x1600  13.9% changed  83 KB  175 ms
changed regions (X,Y,W,H): 352,248,824,384
```

- **One self-contained `.html` file:** a slider, side by side, fade, and a Difference view (black is identical, any color is a changed pixel). The images inside are lossless, at the size of the shots.
- **The changed regions it prints are regions of the shot.** Pass one to `--box` or `--crop` of `still` and `pair`.
- **`--crop REGION`** cuts both shots to one region.
- **Two shots of different sizes stop it with an error.**
- **Two identical shots write no page.** It prints `Before and after are identical: all N pixels match` and exits with code 0. For a change with no visible effect that line is the proof: quote it,
  and add no picture. It proves only the state, the size, and the theme of the two shots.
- **Read the Difference view before you publish the page.** With no browser to open it, the printed share and regions are the check: a region far from the change means a shot is wrong.

## One picture: `pair`

```sh
shot pair before.png <url> -o pair.png --crop ".plan-card" --box "#upgrade:What changed"
```

Marks go on the after side. Flags: [`shot-flags.md`](shot-flags.md#pair-layout).

## Publish the page

A pull request artifact shows the page in the Artifacts tab of the PR. Load the **gh-pr-artifact** skill for the command and its approval rules.

- **Publish under one stable name** (`Before and after`), again after each push: the same name replaces the last version, and GitHub ties each version to its commit.
- **Pass the commit of the after shot** as `--commit <full SHA>`, on a retry too. Without it GitHub ties the page to the head at the time of the publish, which can be newer than the shots.
- **The tab is a preview that each reader turns on.** Keep one `pair` picture in the PR body for a reader who has it off.
- **An `.html` artifact takes no attachments,** which is why the page carries its images inside.
