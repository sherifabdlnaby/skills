# Clips

`film` makes a clip from still shots: one before the first step, and one after each step. It moves the pointer, shows the clicks, fills the typed field, moves the camera to each action, and lists the
steps below. `capture` stands for `uv run <capture-skill-dir>/scripts/capture.py`, written in full in each call, and `KIT` for the folder of `capture kit`.

```sh
capture film KIT/0.png KIT/1.png KIT/2.png KIT/3.png -o invite.mp4 --style ink \
  --do "click text=Invite:Click Invite" --do "type text=Work email:Type an email" --do "click text=Send:They show up at once"
```

| Step                   | Shows                                              |
| ---------------------- | -------------------------------------------------- |
| `click REGION[:TEXT]`  | The pointer goes there and clicks                  |
| `type REGION[:TEXT]`   | The same, then the field or its label fills        |
| `hover REGION[:TEXT]`  | The pointer goes there                             |
| `press KEY[:TEXT]`     | The next screen, with no pointer                   |
| `scroll REGION[:TEXT]` | The next screen, with no pointer                   |

- **Take all shots in one message:** save and screenshot, act, save and screenshot, act, and so on. `page.js` waits until the page has settled after each action.
- **A region is looked up in the shot before its step**, and `--result` in the last shot.
- **The text after the last colon is the step** that stands below. Say what the person does, and in the last step what they get. A step with no text joins the next one, so give a text to two to four
  steps.
- **`--result REGION:TEXT`** points at what the flow leads to. With one step that has a text, the camera stays still and both texts are labels: for one action with a result that is easy to miss.
- **Leave out what is not the point:** sign in before the first shot.
- **One flow in one clip, 15 seconds or less.** Longer: film fewer steps, or one clip for each part.
- **An animation is the point:** stills can't show it. Record the page with your browser tool, and use `clip`.

## A recording from another tool

```sh
capture clip recording.mp4 -o out.mp4 --caption "0-2.5:Click Upgrade" --caption "2.5-6:The plan changes"
```

- **It cuts every moment where nothing moves** to a short pause and holds the last frame. `--keep-pauses` keeps them, for a clip that shows a wait.
- **Caption times are seconds in the recording.** Note them while you record. A guessed time shows the text before the screen changes.
- **`.gif`** only where a video does not play. `--crisp` keeps its text sharp, in a file several times larger.
- **A sheet of frames is a sample.** Privacy comes from the recording: fake data, never a real account.
