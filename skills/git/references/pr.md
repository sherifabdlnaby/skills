# Pull requests

## Open

1. **Clean the diff first:** the **coding** skill's `H1`, unless it already ran on this diff. The same goes before `gh stack submit` and `gh pr ready`.
2. **Look for a PR template** (`pull_request_template*` under `.github/`, `docs/` or the root, any case). It changes the shape of the body.
3. `gh pr create --draft --assignee @me --body-file <file>`, with `--base <branch below>` in a stack. Not a draft only when the user says so.
4. **Give the PR as one rendered link** in the reply, its title as the text: `[<PR_Title>](<PR_URL>)`, with the repo's name in front when there are several.

## Title

`<TICKET>: <Title>`, or `<Title>` with no ticket. One line, first letter capitalized, no period, no `feat:` prefix. Join several changes with `+`.

State the present-tense outcome in plain words rather than a vague fix verb:
`XYZ-1234: Forks no longer inherit source rewind state` (not `XYZ-1234: Fix fork state inheritance`).

**In a stack**, `[n/N]` marks the position: `XYZ-1234 [1/N]: Add autoscale zone 1`, or `[1/N] Add autoscale zone 1` with no ticket. `N` stays the letter until the user states a count, e.g. `[1/3]`; a
count you worked out yourself is not stated. A stated count goes into every title of the stack, the ones already open too.

## Update

- **Read the current body first.** `gh pr edit --body-file` replaces all of it.
- **After the diff changes, read the title and the body against the whole diff** (`gh pr diff`), and rewrite what is no longer true: a dropped approach, an old name, a claim that the last run no
  longer proves.
- **Review feedback goes in new commits**, never an amend or a force-push.

## Attach a picture or a video

`--attach <file>` on `gh pr create`, `gh pr edit` and `gh pr comment` uploads a local file
(`gh pr create --draft --assignee @me --body-file /tmp/pr-body.md --attach ./before.png --attach ./after.png`). Do not commit the file. Write `![alt text](./shot.png)` in the body file where you want
it, attach the same path, and `gh` swaps in the URL. A failed upload still creates the PR: read the URL before you run create again. Load the **capture** skill before you
take a screenshot or a recording: it makes the file.

## Description

Key terms used below:

- **Cold reader:** a reviewer deciding the merge or an engineer picking up the work later, with no access to this chat and no deep familiarity with the area.
- **Skeleton markers (`<!-- pr:problem -->`, `<!-- pr:visuals -->`, `<!-- pr:changes -->`, `<!-- pr:surfaces -->`, `<!-- pr:verification -->`, `<!-- pr:human-decisions -->`,
  `<!-- pr:agent-decisions -->`):** HTML comments checked deterministically by the companion PR-structure hook. Replace `<!-- pr:surfaces -->` with `<!-- pr:no-surfaces: <reason> -->` on a
  single-surface repo or change, replace `<!-- pr:visuals -->` with `<!-- pr:no-visuals: <reason> -->` on a small text-only change, or replace all seven with `<!-- pr:skeleton-off: <reason> -->`
  when a repo template or another author owns the body. Every opt-out requires a non-empty reason.
- **Human Message:** a top section above a `---` divider containing the user's own words verbatim, included only when the user hands you one.

Load the **ai-disclosure** skill first; its line opens the body.

- **Open what needs the reader, fold what informs the reader.** The Human Message, problem, visuals, changes, and `Links` stay open; every other part folds.
- **Mark the part the reader must not skip**, open or folded, with one level emoji at the end of its heading or summary: `<summary>✅ Verification ⚠️</summary>`. 🚨: the reader must act before the
  merge (something breaks, a manual step). ⚠️: a risk or a gap the reader must know. Most parts carry none (why: a mark on every part draws the eye to nothing).
- **Every PR has the seven marked parts**, a chore too. Drop an optional part (`Human Message`, `Breaking`, `Not in this change`, `Try it`, `More visuals`, `Links`) only when it has nothing to say.
- **Orient once:** what this part of the project does, and each project term the reader needs, in a few plain words with a link to its code, doc or ticket.
- **Claim only what has a source.** A motive, a problem, an impact, and a statement of what people or agents do today each need a source you can name: the user's words in the session, a ticket, a
  measurement, a run, the code. With no source, say what the change does and stop, or open the sentence with "Agent's reading:" (why: the PR goes out in the user's name). Report only runs that
  happened. When verification was not possible, say so in `Verification` and explain why.

### Repo template

A `pull_request_template*` file, or body rules in the repo's agent instructions, win over the skeleton: theirs is the shape, ours is the content.

- Keep every heading and checkbox of theirs, in their order, and add no heading of ours. Our parts go inside the section they fit, as bold labels or folds. Tick a box only for what happened.
- The disclosure comes first, and `<!-- pr:skeleton-off: <reason> -->` replaces the seven markers. Use that marker too for a body you did not shape (another author's PR).

### Skeleton

No repo template? Fill this. Replace every `<...>` placeholder and instruction comment, or remove it with its part. Only the
seven `<!-- pr:x -->` markers (or a reasoned `pr:no-*` opt-out for `surfaces` / `visuals`) survive into the body.

```markdown
<!-- AI disclosure: the right-aligned line from the ai-disclosure skill, first, with no `<br>` under it: a heading follows -->

### 🧍🏻 Human Message

<the user's own words, verbatim; omit this whole section and its divider unless the user gave one>

---

### Problem <!-- pr:problem -->

<What this part of the project does, each project term linked, the ticket too.> <What is broken or missing, its impact, and why it happens (root cause), each from a source. A change the user asked for: what they asked for, and no impact without a source.>

<!-- pr:visuals -->

<One line that says what the visual shows:>

<one or two visuals, wide, not tall>

<details><summary>🖼️ More visuals</summary> <!-- optional: extra or tall visuals -->

<the rest, and anything tall>

</details>

### Changes <!-- pr:changes -->

<What changed in one sentence>, so **<the result>**. Fixes #<num>.

> [!WARNING]
> **Breaking:** <what breaks, and what the reader must do about it>. <!-- only when something breaks -->

**<Product area, never a code layer>**

- <What a person notices>.
  - <The mechanism, when it helps.>

---

<details><summary>🧩 Surfaces</summary> <!-- pr:surfaces -->

- **<Surface A>:** done (<brief>)
- **<Surface B>:** <concrete reason untouched, never bare "N/A" or "follow-up">

</details>

<details><summary>🚧 Not in this change</summary> <!-- optional: 1 to 3 bullets when scope boundaries matter -->

- <Adjacent thing intentionally left alone>: <reason>.

</details>

<details><summary>✅ Verification</summary> <!-- pr:verification -->

<Environment and fixture used, or state clearly upfront when verification was not possible and why.>

| Case | Before (`<base sha>`) | After (`<head sha>`) |
| --- | --- | --- |
| <scenario, metric, or capture> | <failed, old value, or before image> | <passed, new value, or after image> |

- **Checks:** `<command>`: <what it proved, including whether a new regression test failed before the fix. No bare test counts.>
- **Tests kept:** <permanent tests added or updated, or `none (<why>)`.>
- **Not verified:** <what the reader must not assume was checked, or why verification could not run.>
- **Try it:** `<command>`, then <the result to expect>. <Setup the reader would not guess.> <!-- optional -->

</details>

<details><summary>🧍🏻 Decided by a human</summary> <!-- pr:human-decisions -->

- **Asked for:** <the request, or "not on record">.
- <A choice a person said or picked>: <reason>.

</details>

<details><summary>🤖 Decided by the agent</summary> <!-- pr:agent-decisions -->

- <X>, not <Y>: <reason>.

</details>

### Links <!-- optional -->

- [<ticket, epic, doc or related PR>](<url>): <what it is, in a few words>
```

### Parts

- **Human Message:** a top section above `---` carrying the user's own words verbatim, included only when they hand you one.
- **Problem:** orient once in 2 to 3 short sentences: what this area does, what is broken or missing, its impact, and root cause when non-obvious. Each needs its source. A change the user asked for
  states the request, and its reason only when they gave one.
- **Changes:** open with one sentence naming what changed and the outcome, then group bullets by product area (never a code layer). Each is a change from the base branch, not a step on the way: no
  dropped attempt, no fix to a bug this PR introduced. End with `---`.
- **Surfaces:** folded under `🧩 Surfaces`. For multi-surface repos (clients, adapters, platforms, entry points), list each surface as `done` or give the real reason it was untouched (never bare
  `N/A` or `follow-up`). On a single-surface repo or change, omit the fold and write `<!-- pr:no-surfaces: <reason> -->`.
- **Not in this change:** 1 to 3 bullets, folded under `🚧 Not in this change`, fencing off adjacent bugs, follow-ups, or deliberate omissions so reviewers do not ask why they were skipped.
- **Verification:** required, folded under `✅ Verification`. Show observed before-vs-after proof pinned to `<base sha>` and `<head sha>` (screenshots, recordings, metrics, query plans, or a
  regression test that failed before the fix). Report what each run proves, not bare counts of tests, packages, or files. Declare `Tests kept:` (`none (<why>)` is fine when ephemeral proof is
  enough). Always state `Not verified:`, and if verification could not run at all, say so upfront and explain why.
- **Decisions:** two separate folds, `🧍🏻 Decided by a human` and `🤖 Decided by the agent`. Include only what a reviewer could question or undo, about five lines each; an empty fold reads
  `None.` A human decision is one a person said or picked from options; a plain "ok" leaves the choice with the agent. No names, no quotes, no link to the session.

### Visuals

- Add one only when it makes a point clearer than prose; a small text-only change gets `<!-- pr:no-visuals: <reason> -->` in place of the visuals marker.
- The smallest view that makes the point: a cropped screenshot, pasted output, a small table, a call tree, a short `diff`, Mermaid.
- **Wide, not tall:** at most two on the open page (a `Before | After` pair is one), each under about 10 lines. Anything taller or extra goes in `<details><summary>🖼️ More visuals</summary>`
  directly below the visuals.
- Take a screenshot only when the app starts without trouble. Load the **capture** skill for it: it picks the kind of picture and makes it.
- More than the body takes (every pair, a slider page, a long clip) goes in a pull request artifact, with the **gh-pr-artifact** skill. The picture that carries the point stays in the body.

### Linking

A related PR is `#<num>`, or `org/repo#<num>` in another repo. Link a ticket when a URL is in the chat, repo config, or an earlier PR; with no known URL, plain `TICKET-123`. In a stack made by hand,
link the previous and the next PR, and come back for the next one's URL.
