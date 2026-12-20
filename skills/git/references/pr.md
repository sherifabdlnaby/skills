# Pull requests

## Open

1. **Clean the diff first:** the **coding** skill's `H1`, unless it already ran on this diff. The same goes before `gh stack submit` and `gh pr ready`.
2. **Look for a PR template** (`pull_request_template*` under `.github/`, `docs/` or the root, any case). It changes the shape of the body.
3. `gh pr create --draft --assignee @me --body-file <file>`, with `--base <branch below>` in a stack. Not a draft only when the user says so.
4. **Give the PR as one rendered link** in the reply, its title as the text: `[<PR_Title>](<PR_URL>)`, with the repo's name in front when there are several.

## Title

`<TICKET>: <Title>`, or `<Title>` with no ticket: `XYZ-1234: Add autoscale zone 1`. One line, first letter capitalized, no period, no `feat:` prefix. Join several changes with `+`.

**In a stack**, `[n/N]` marks the position: `XYZ-1234 [1/N]: Add autoscale zone 1`, or `[1/N] Add autoscale zone 1` with no ticket. `N` stays the letter until the user states a count, e.g. `[1/3]`; a
count you worked out yourself is not stated. A stated count goes into every title of the stack, the ones already open too.

## Update

- **Read the current body first.** `gh pr edit --body-file` replaces all of it.
- **Review feedback goes in new commits**, never an amend or a force-push.

## Attach a picture or a video

`--attach <file>` on `gh pr create`, `gh pr edit` and `gh pr comment` uploads a local file
(`gh pr create --draft --assignee @me --body-file /tmp/pr-body.md --attach ./before.png --attach ./after.png`). Do not commit the file. Write `![alt text](./shot.png)` in the body file where you want
it, attach the same path, and `gh` swaps in the URL. A failed upload still creates the PR: read the URL before you run create again. Leave a margin of the page around the subject of a screenshot.

## Description

Key terms used below:

- **Cold reader:** a reviewer deciding the merge or an engineer picking up the work later, with no access to this chat and no deep familiarity with the area.
- **Skeleton markers (`<!-- pr:summary -->`, `<!-- pr:visuals -->`, `<!-- pr:changes -->`, `<!-- pr:decisions -->`):** HTML comments checked deterministically by the companion PR-structure hook.
  Replace `<!-- pr:visuals -->` with `<!-- pr:no-visuals: <reason> -->` on a small text-only change, or replace all four with `<!-- pr:skeleton-off: <reason> -->` when a repo template or another
  author owns the body.
- **Human Note:** a short block containing the user's own words verbatim, included only when the user hands you one.

Load the **ai-disclosure** skill first; its line opens the body.

- **Open what needs the reader, fold what informs the reader.** The open part fits one screen, about 300 words. A gap, an extra or a thing left out is a *Decide* line when it waits on the reader's
  answer; else it stays in its fold.
- **Every PR has the four marked parts**, a chore too. Drop an optional part only when it has nothing to say: a PR with more than a few changed files names the ones to read.
- **Orient once:** what this part of the project does, and each project term the reader needs, in a few plain words with a link to its code, doc or ticket.
- **Claim only what has a source.** With no source for a motive, write no motive. Report only runs that happened.

### Repo template

A `pull_request_template*` file, or body rules in the repo's agent instructions, win over the skeleton: theirs is the shape, ours is the content.

- Keep every heading and checkbox of theirs, in their order, and add no heading of ours. Our parts go inside the section they fit, as bold labels or folds. Tick a box only for what happened.
- The disclosure comes first, and `<!-- pr:skeleton-off: <reason> -->` replaces the four markers. Use that marker too for a body you did not shape (another author's PR).

### Skeleton

No repo template? Fill this. Replace every `<...>` placeholder and instruction comment, or remove it with its part. Only the
four `<!-- pr:x -->` markers survive into the body.

```markdown
<!-- AI disclosure: the right-aligned line from the ai-disclosure skill, first -->

> [!NOTE]
>
> ### 🧍🏻 Human Note
>
> xxxx yyy zz <!-- verbatim, only if user gave one -->

### Summary

<!-- pr:summary -->

<What this part of the project does, each term linked, the ticket too.> <What used to happen.> <What changed>, so **<the result>**.

> [!WARNING]
> **Breaking:** <what breaks, and what the reader must do about it>. <!-- only when something breaks -->

<!-- pr:visuals -->

<One line that says what the visual shows:>

<one or two visuals, wide, not tall>

<details><summary>More visuals</summary>

<the rest, and anything tall>

</details>

---

### Changes

<!-- pr:changes -->

**<Product area, never a code layer>**

- <What a person notices>.
  - <The mechanism, when it helps.>

### Review guide <!-- optional -->

- **Decide:** <a question that waits on the reader's answer>
- **Read:** [`<path>`](https://github.com/<OWNER/REPO>/blob/<this branch>/<path>) (<what to look at>) | [`<path>`](<url>) (<what to look at>). The rest is <tests, renames, generated code>. <!-- only the few files that carry the real change; one line, split by | while it stays short -->

---

<details><summary>Decisions</summary> <!-- pr:decisions -->

**Decided by a human**

- **Asked for:** <the request, or "not on record">.
- <A choice a person said or picked>: <reason>.

**Decided by the agent**

- <X>, not <Y>: <reason>.

**Left out**

- <Not done, or left for later>: <reason> (<human or agent>).

</details>

<details><summary>Verification</summary> <!-- optional -->

- **Verified:** <the scenario, then what it proves. No count of tests, packages or files.>
- **Not verified:** <what the reader must not assume was checked>.
- **Try it:** `<command>`, then <the result to expect>. <Setup the reader would not guess.>

</details>

### Links <!-- optional -->

- [<ticket, epic, doc or related PR>](<url>): <what it is, in a few words>
```

### Parts

- **Human Note:** the user's own words, verbatim, only when they hand you one.
- **Decisions:** only what a reviewer could question or undo, about five lines a group; an empty group reads `None.` A human decision is one a person said or picked from options; a plain "ok" leaves
  the choice with the agent. No names, no quotes, no link to the session.
- **Verified** says what a run proves, not how many tests passed.

### Visuals

- Add one only when it makes a point clearer than prose; a small text-only change gets `<!-- pr:no-visuals: <reason> -->` in place of the part.
- The smallest view that makes the point: a cropped screenshot, pasted output, a small table, a call tree, a short `diff`, Mermaid.
- **Wide, not tall:** at most two on the landing (a `Before | After` pair is one), each under about 10 lines. Anything taller goes in *More visuals*.
- Take a screenshot only when the app starts without trouble.

### Linking

A related PR is `#<num>`, or `org/repo#<num>` in another repo. Link a ticket when a URL is in the chat, repo config, or an earlier PR; with no known URL, plain `TICKET-123`. In a stack made by hand,
link the previous and the next PR, and come back for the next one's URL.
