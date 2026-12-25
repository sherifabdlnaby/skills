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

**Knowledge skill**:
A skill that says how the **Owner** wants a kind of work done, e.g. `git`, `coding`, `no-comments`. The work or another skill calls for it, so the agent loads it itself. The **Owner** can start
it by name too.
_Avoid_: reference skill, core skill

**Command skill**:
A short skill that the **Owner** starts by name or in plain words, e.g. `afk`, `recap`, `watch-pr`. It changes how the agent works until it ends (a mode), or does one job (an action).
_Avoid_: helper skill, utility skill

**Handoff**:
A document for a reader who was not in the session, e.g. a PR body.
_Avoid_: using it for **Human-review-ready**
