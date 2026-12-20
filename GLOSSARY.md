# Skills

The words the skills in this repo use for how an agent writes, checks, and hands over work.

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

**Yolo run**: A run where the **Owner** started the `afk-yolo` skill, or told the agent in this task to decide everything itself. An afk or afk-careful run, a cron run, and a run told only "get it
done" are not yolo runs. _Avoid_: autonomous run, unattended run (those include runs that are not yolo)

**Handoff**:
A document for a reader who was not in the session, e.g. a PR body.
_Avoid_: using it for **Human-review-ready**
