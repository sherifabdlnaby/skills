# Skills

The words the skills in this repo use for how an agent writes, checks, and hands over work, and for the skills themselves.

## Language

**Owner**:
The person who runs the agent and reviews its work.
_Avoid_: user (when the reviewer is meant), human

**Human-review-ready**:
The moment the **Owner** gets work to review: a PR opens (a draft too), a draft goes ready, or the agent says the work is finished. The **coding** skill's `H1` cleans the diff right before it.
_Avoid_: handoff, done, code-ready

**Dev loop**: The steps from the first edit to **Human-review-ready**: edit, run the tests of the changed code and its callers, commit (the repo's commit hook runs the linters), push once the step
passes (the push hook runs the tests), then the **coding** skill's `H1`. Its `H2` limits tests between edits to the changed code, and its `H3` runs the full suite once before a reviewer sees the work.
_Avoid_: inner loop, workflow

**Slop**:
Comments, docs, tests, and code that break the **coding** skill's rules.
_Avoid_: AI slop, cruft

**Yolo run**: A run where the **Owner** started the `afk` skill in `yolo` mode, or told the agent in this task to decide everything itself. An afk run in another mode, a cron run, and a run told only
"get it done" are not yolo runs. _Avoid_: autonomous run, unattended run (those include runs that are not yolo)

**Handoff**:
A document for a reader who was not in the session, e.g. a PR body.
_Avoid_: using it for **Human-review-ready**

## Capture

The words of the `capture` skill, for the pictures and clips it makes.

**Screenshot**:
A picture of a real UI, as a browser, a simulator or the **Owner** took it, before anything is drawn on it.
_Avoid_: shot, image, mock

**Mark**:
What points at one part of a **Screenshot** and says in a few words what to see there: an arrow, a brace, brackets or an underline with its text.
_Avoid_: annotation, callout

**Style**:
The look of the **Marks** and the texts of a picture, chosen by what the picture is for.
_Avoid_: theme (a **Screenshot** has a light or a dark one)

**Backdrop**:
The ground behind a **Screenshot** and its **Frame**, chosen by what the picture is for. It is a choice of its own, beside the **Style**.
_Avoid_: background (that is a part of the UI), wallpaper

**Frame**:
What is drawn around a **Screenshot** to show where it lives: a browser window, or hardware such as a phone or a laptop. What it shows is always a real **Screenshot**.
_Avoid_: device (leaves out the browser), mockup (reads as a UI that does not exist), frame for one picture of a recording (say moment)

**Block**:
An HTML file that a reader can click through, such as a before and after slider. It opens on its own, and joins with other HTML.
_Avoid_: widget, component, page (that is the UI in a **Screenshot**, or what the blocks are joined into)

**Bare**:
A picture with no **Backdrop** and no **Frame**.
_Avoid_: plain, transparent

## Skill groups

Every skill belongs to one group in the root `README.md`.

**Engineering Taste, Craft, and AI/DevEx**:
Skills that encode how the **Owner** builds code, UI, git history, local dev environments, CI/CD pipelines, and other skills, e.g. `coding`, `ui`, `mise-fy`.

**Presenting Changes for Review**:
Skills for packaging, visualizing, and disclosing work handed to a human reviewer, e.g. `capture`, `ai-disclosure`.

**Commands and Interactions**:
Short skills the **Owner** starts by name or plain words to steer how the agent asks, works, or explains things in chat, e.g. `afk`, `ask-me`, `recap`.

**Review and Anti-Slop**:
Skills that audit diffs and remove **Slop** from code, comments, docs, tests, and UI, e.g. `review`, `no-comments`, `no-ui-slop`.

**Utilities and Miscellaneous**:
Focused tools, watchers, and standalone helpers that do one job, e.g. `watch-pr`, `ast-grep`, `humanizer`.
