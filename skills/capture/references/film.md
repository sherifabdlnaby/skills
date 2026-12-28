# Clips

`film` makes a clip from still screenshots, so it needs no recorder: one before the first step, and one after each step. It moves the pointer, shows the clicks, fills the typed field, moves the camera
to each action, and lists the steps below. `capture` stands for `uv run <capture-skill-dir>/scripts/capture.py`, written in full in each call, and `DIR` for the folder of your screenshots.

```sh
capture film DIR/0.png DIR/1.png DIR/2.png DIR/3.png -o invite.mp4 --style ink \
  --do "click text=Invite:Click Invite" --do "type text=Work email:Type an email" --do "click text=Send:They show up at once"
```

| Step                   | Shows                                              |
| ---------------------- | -------------------------------------------------- |
| `click REGION[:TEXT]`  | The pointer goes there and clicks                  |
| `type REGION[:TEXT]`   | The same, then the field or its label fills        |
| `hover REGION[:TEXT]`  | The pointer goes there                             |
| `press KEY[:TEXT]`     | The next screen, with no pointer                   |
| `scroll REGION[:TEXT]` | The next screen, with no pointer                   |

- **Take all screenshots in one message:** save and screenshot, act, save and screenshot, act, and so on. `page.js` waits until the page has settled after each action.
- **A region is looked up in the screenshot before its step**, and `--result` in the last screenshot.
- **The text after the last colon is the step** that stands below. Say what the person does, and in the last step what they get. A step with no text joins the next one, so give a text to two to four
  steps.
- **`--result REGION:TEXT`** points at what the flow leads to. With one step that has a text, the camera stays still and both texts are labels: for one action with a result that is easy to miss.
- **Leave out what is not the point:** sign in before the first screenshot.
- **One flow in one clip, 15 seconds or less.** Longer: film fewer steps, or one clip for each part.
- **`film` explains, and proves nothing.** Each screen is real, but the script draws the pointer, the typing and the time between them. Record instead, as below, when the motion or the time is the
  point: an animation, a load, a drag, how fast something is, or a bug that happens between two screens.

## A recording

For what stills can't show, or a recording that you were given. `clip` puts it in the same frame and style as every other picture, and cuts the pauses.

1. **Record**, with the tool you have. In one message: start, act, wait for the result, stop.

   | Tool                | Start and stop                                                                                       |
   | ------------------- | ---------------------------------------------------------------------------------------------------- |
   | Chrome DevTools MCP | `screencast_start` with `filePath: "DIR/rec.mp4"`, and `screencast_stop`                             |
   | Playwright MCP      | `browser_start_video` with `filename`, and `browser_stop_video`                                      |
   | A simulator         | `agent-device record start DIR/rec.mp4`, and `agent-device record stop`                              |
   | macOS               | `screencapture -v -V 10 DIR/rec.mov` records the screen for 10 seconds                               |

2. **See when and where:** `capture look DIR/rec.mp4 -o DIR/sheet.png`. Each picture on the sheet is a moment where nothing moves, with its seconds above it.
3. **Make the clip**, with those seconds, and positions from the sheet:

   ```sh
   capture clip DIR/rec.mp4 -o out.mp4 --style ink --sheet DIR/sheet.png --look /tmp/clip-3f7.png \
     --caption "0-1.8:Open the order" --caption "1.9-7:Say why" --point "0-1.8:338,37,28,10:Start here" --zoom "2-7:491,90,148,102"
   ```

- **The `--look` file shows each mark and step at its moment.** Extract no pictures yourself.
- **`START-END:` in front of a mark** limits it to these seconds. Without it, the mark stays for the whole clip. `--redact REGION` always covers the whole clip.
- **`--part 0.9-3.2`** keeps only these seconds. Write all other seconds as before.
- **Seconds count in the recording**, not in the clip. The script moves them when it cuts pauses, and gives each text time to be read.
- **A sharp recording from Chrome:** it records one pixel for each CSS pixel. Set the window to twice the size (`2080x1280x1`) and run `() => { document.documentElement.style.zoom = 2 }` first.
- **`--bare`** leaves the frame and the backdrop out. `--keep-pauses` is for a clip that shows a wait.
- **The sheet shows some moments, not all.** Privacy comes from the recording: fake data, never a real account.

## The file

- **`.mp4`** wherever a video plays: sharp, 60 frames a second, and small.
- **`.gif`** where only pictures play, such as a README. It is 960 px wide with 20 frames a second, and several times larger. Fewer steps and no zoom make it smaller.
- **The defaults fit an app screen on the web.** Change them only for a limit that you know: `--fps`, `--width`, `--crf` for an `.mp4`, `--colors` and `--dither` for a `.gif`. `--help` has their
  values.
