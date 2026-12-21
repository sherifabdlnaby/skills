# Record a flow and cut a clip

`clip` turns a raw recording into a short file: it cuts the still moments, holds the last frame, adds captions, and encodes it small. `shot` stands for
`uv run <visuals-skill-dir>/scripts/shot.py`, written in full in each call. The recording comes from your own browser or simulator tool.

## Record

- **One flow in one clip.** Plan the steps first: each action moves the story. Aim for 12 seconds or less after the cut.
- **1280 x 800 at scale 1.** A larger recording makes a larger file and no sharper clip.
- **The real app with fake data,** never the user's own account.
- **Note the second each action starts,** from the start of the recording. Captions use those times, and the script maps them onto the cut clip. Change the caption at the click, not when the pointer
  starts to move. A guessed time shows the caption before the screen changes.
- **Make the pointer visible** when the recorder can, so the reader sees where each click lands.
- **Thinking time between steps is free.** The script cuts every moment where no pixel changes down to a short pause. A spinner or a blinking text cursor counts as change and is not cut.
- **End on the result and stop.** The script holds the last frame.

## Cut

```sh
shot clip recording.mp4 -o clip.mp4 \
  --caption "0-2.5:Click Upgrade" --caption "2.5-6:Confirm" --caption "6-20:The plan is Pro, with no reload"
```

```text
clip.mp4  1280x856  4.4 s (recording: 6.9 s)  39 KB  350 ms
check sheet, 6 frames in order: /tmp/clip.mp4.k3x9v2.check.png
```

| Flag                       | Does                                                                                                                               |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `--caption START-END:TEXT` | A caption under the clip between two times of the recording, in seconds. Repeat it for each step.                                  |
| `--caption TEXT`           | One caption for the whole clip.                                                                                                    |
| `--keep-pauses`            | Keeps the still moments. For a clip that shows a wait, such as a loading time.                                                     |
| `--crisp`                  | For a `.gif` only: full width, more frames, full color with dither. A larger file, several times larger for a clip with gradients. |

- **`.mp4` for a PR description** and for an artifact: the smallest file and the sharpest picture.
- **`.gif` only where a video does not play:** a table cell, a README, chat. Add `--crisp` when its text must be sharp.
- **A caption time past the end is fine:** the last caption stays through the held frame.
- **A caption over a still stretch keeps a short pause of its own,** so each caption shows in the clip.

## Over the target

```text
warning: clip.mp4 is 30 s (target: 12 s). A reviewer watches a short clip to the end: record fewer steps, or make one clip for each step. Keep it only if the change needs it.
```

The script still writes the file. A short clip is the default, and a long one is right when the flow itself is long: keep it then, and put it in a pull request artifact rather than the PR body.

## Check it

- **Open the check sheet** that `clip` prints: a sample of frames of the finished clip, in order, with their captions. Check that the first frame is the start, that the last frame is the result,
  and that each caption in the sample matches its frame.
- **The sheet is a sample, not the whole clip.** A short step can fall between two frames, and a clean sheet does not prove that nothing private is in the clip. Privacy comes from the recording:
  fake data, never a real account. For a step that the sheet does not show, say that you did not see it, or record that step alone.
- **One file, one sheet.** A second run to the same output path replaces the clip. Upload a clip only after you read the sheet that its own run printed, and give each take that you keep its own file
  name.
- **Caption only what the clip shows.** When the recording and your notes disagree, the recording is right: drop the caption, and say that the recording does not show that step.
- **Record a rough take again.** Do not ship it.
