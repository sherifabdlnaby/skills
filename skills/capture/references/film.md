# Clips

`film` opens the page, does each step like a person, and records it. The camera moves to each action and the steps stand below. `capture` stands for `uv run <capture-skill-dir>/scripts/capture.py`,
written in full in each call.

```sh
capture film <page> -o invite.mp4 --style ink \
  --do "click text=Invite:Click Invite" --do "type text=Work email=gus@acme.test:Type an email" --do "click text=Send:They show up at once"
```

| Step                        | Does                                                        |
| --------------------------- | ----------------------------------------------------------- |
| `click SELECTOR[:TEXT]`     | Moves the pointer there and clicks                          |
| `type SELECTOR=TEXT[:TEXT]` | Clicks the field and types                                  |
| `press KEY[:TEXT]`          | Enter, Escape, Tab, an arrow                                |
| `hover SELECTOR[:TEXT]`     | Moves the pointer there                                     |
| `scroll SELECTOR[:TEXT]`    | Brings it to the middle of the window                       |
| `wait SELECTOR`, `wait 1.5` | Holds until an element is there, or for seconds             |

- **The text after the last colon is the step** that stands below. Say what the person does, and in the last step what they get. A step with no text joins the next one, so give a text to two to four
  steps.
- **`--result REGION:TEXT`** points at what the flow leads to. With one step that has a text, the camera stays still and both texts are labels: for one action with a result that is easy to miss.
- **Each step waits for its element**, and for the data that the last step loads. A step that finds nothing stops the film before it is made, and lists what is on the page.
- **`type` on a select** picks the option with that text.
- **One flow in one clip, 15 seconds or less.** Longer: film fewer steps, or one clip for each part.
- **`film` starts with a new browser profile**, not signed in. Sign in with the first steps, without a text. Where steps can't sign in (SSO, a passkey), record with your own tool and use `clip`.

## A recording from another tool

```sh
capture clip recording.mp4 -o out.mp4 --caption "0-2.5:Click Upgrade" --caption "2.5-6:The plan changes"
```

- **It cuts every moment where nothing moves** to a short pause and holds the last frame. `--keep-pauses` keeps them, for a clip that shows a wait.
- **Caption times are seconds in the recording.** Note them while you record. A guessed time shows the text before the screen changes.
- **`.gif`** only where a video does not play. `--crisp` keeps its text sharp, in a file several times larger.
- **A sheet of frames is a sample.** Privacy comes from the recording: fake data, never a real account.
