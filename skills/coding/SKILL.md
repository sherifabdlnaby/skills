---
name: coding
description: >
  Load before the first line of code, test, comment or doc you write or change, also for a one-line fix or a rename.
  The user's rules for fixes, comments, tests and docs differ from your defaults, and work done without them is sent back.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.12.2"
---


# coding

The rules below hold for all code you write or change.

**UI work also loads the ui skill**, when it is installed, before the first edit to anything a person sees or clicks: a component, a style, a string on screen. This page has no UI rules.

## How rules work

- **Rule IDs (`M1`, `V3`, `C0`, …):** Stable codes shared by this skill and its companions (**no-comments**, **no-docs**, **no-tests**, **review**) so findings stay unambiguous. **IDs stay inside
  the skills:** never write a rule ID in commits, PR bodies or comments, code, code comments, docs, or ordinary chat replies (not even in parentheses like `(M2)` or `(C0)`). Always state what the
  rule asks in plain words, also in a **review** report. A retired ID is never reused.
- **Levels and skips:** Breaking a rule on purpose is a **skip**, and an agent never approves its own. Rules marked `(firm)` protect against costly post-merge bugs and need the owner's (or a human
  reviewer's) explicit OK to skip, and so does any one-way door (stored data, a released API, flag, key or event). Rules marked `(loose)` are cheap to fix later: skip one when you say what the skip
  costs, and do not ask. Unmarked rules need the owner's OK unless the user started the **afk** skill in `yolo` mode or left every decision to you.
- **Human-review-ready:** The moment the owner gets work to review: opening a PR (a draft too), marking a draft ready, or saying the work is finished ([Human-review-ready](#human-review-ready)).

## Taste

What the rules below serve:

- **A design so simple that the right behavior falls out of it**, with few conditions, flags and special cases.
- **When the logic gets complicated, add no branch.** Step back, find the real constraint, and look for the design where the special cases disappear.
- **Aim high on the result and low on the machinery.** Build what the task needs today.
- **A simpler design than the one that is there?** Propose it. Do not refactor beyond the task unless the user says so.
- **Before you push, read the whole diff against what the user asked for.** Cut what does not serve it, and look once more for a simpler way. When the change has outgrown the task, stop and ask.

## Making changes

- `M1` **Guard at the boundary, trust inside** (firm): parse raw data into domain types where it enters; inside, no second validation and no nil check. Trimming, defaults or coercion that the spec
  does not ask for is new behavior, not a guard.
- `M2` **Fix the type, don't silence it** (firm): no cast, `any`, or type-ignore suppression to hide a type error.
- `M3` **Migrate callers, then delete the old API** (firm): in the same change, its settings, docs and helpers too, when no external user depends on it. No shim kept "just in case".
- `M4` **Converge, don't replay** (firm): an operation is safe to run twice, or after a crash at any point. Write a file to a temp path, then rename it into place.
- `M5` **Separate before you serialize** (firm): concurrent writers get their own file, key or branch; add a lock only when one shared target is a real invariant.
- `M17` **Derive state, don't sync it** (firm): compute a value from its source, no second copy kept up to date by hand.
- `M6` **Simple and idiomatic**: fit the existing system, and use the helper that exists.
- `M7` **Subtract before you add**: the smallest diff that solves it, and remove what the change makes dead, a layer that now only forwards too.
- `M8` **Do not overfit** a new system to the cases in this chat.
- `M9` **Speculative edge cases need buy-in** (firm): for an unlikely race, collision or security case, write no code. Tell the user the concrete failure, how likely it is, and what the code costs.
- `M10` **One home per fact**: a string, a threshold or a list of supported values is written once, and help texts, error messages and other callers derive from it. When your change would retype
  the value in one of them, make it read the home instead, also when it was typed out before your change.
- `M11` **Separation of concerns**: split where parts change for different reasons.
- `M12` **Duplication over the wrong abstraction**: one home is for facts, not for code that only looks alike. Two similar blocks may stay two, and a helper that needs a `mode` flag for its callers is
  the wrong one.
- `M13` **Extend along the promised axis**: at the third case of a variant the code switches on (a format, a provider), shape the code so the fourth is one more row.
- `M14` **Don't name a general structure after its first occupant** (loose).
- `M15` **Minimize reader load** (loose): inline a wrapper with one caller and a layer that only forwards; early returns over nesting.
- `M16` **A refactor is its own commit** (loose), apart from the feature.

## Debugging and verifying

- `V1` **Fix the root cause**, in the layer that owns the behavior, not in the caller that noticed it. **Look for other instances of the pattern**, list them in the reply, and ask before you fix them.
- `V2` **Attack the premise** (loose): when two fixes that share an assumption fail the same check, test the assumption before a third.
- `V3` **Prove it on the real artifact** (firm): run the feature or the command and read the value. When a check passes too easily, suspect the check.
- `V6` **Explain the number**: name what limits a measured number and rule out errors, skipped or cached work, and noise. Report run count and spread.
- `V7` **Wait on the event, not on a clock**: use a command that blocks until the thing happens (`--wait`, `--watch`, a readiness check), or a background run that wakes you when it ends. No
  `sleep 120` and another look: it wakes too late or too early. Only when nothing signals the event, poll in one loop that ends on the condition or at a time limit.
- `V5` **Suggest an automated check on a repeated correction** (loose): a type, lint or check whose error names the fix; build it on the user's go.

## Tests

- `T1` **Test behavior, not implementation** (firm): through the public interface, with the expected value written out from the requirement, never computed by the code under test or echoed from a
  mock.
- `T2` **Cover the behavior change, and only that**: no test for a copy or config tweak, or for an input variant with no path of its own.
  **Prove every bug fix: see it fail without the fix, then pass**, with a test or the real command. Keep that test only when it catches a realistic break that the types, the linters and the
  existing tests miss.
- `T3` **Deterministic** (firm): the test sets every input, the clock too.
- `T4` **Lowest layer that shows it, few mocks**: mock only what is slow or not yours, shaped like the real thing.
- `T5` **No change detectors**: no constant asserted to its value, exact copy, source grep, or check that deleted code stays deleted. When your change would make you update one, delete it instead.
  Exact output is tested when it is the contract.
- `T6` **One owner per contract**: add a row to the existing table in place of a near duplicate.
- `T7` **No test-only seams** in production code.

## Comments

- `C0` **Write no comment and no docstring**, unless it is one of these (firm). Not sure? Leave it out.
  - an external cause we cannot change (a vendor, platform or protocol, the spec behind a formula), with a link
  - the contract of a public API of a package others import, or a doc comment the language requires (Go's exported names)
  - a coupling, a lock or an ownership rule the code cannot express: `// guarded by mu`
  - a warning against a "fix" that names what breaks: `// not HTTP/2: the proxy drops long-lived streams`
  - a link to the past bug on its regression test, a `TODO` with the ticket, date or limit that ends it, a short hint beside a line of a config file
- A comment you keep says how things are now, in at most 4 lines (loose): no history, no "now", no words for a person. It sits
  where the detail lives, not at the call sites.

## Text people and agents read

Docs, `README.md`, CLI help, errors, UI text. Every rule here is loose:

- `W1` **Write for the stranger**, who has the file and the project, not this session and not the version before. Present tense; history belongs in the commit message, and history is every word
  about the old state: "moved", "now", "no longer", "still", the old name or value, the steps to move off it. The user's feedback is history too: write
  what is true, and deny only what the stranger would assume. Told "too much about wedding cakes", write "Sourdough, baked daily", not "More than just wedding cakes" or "No wedding cakes".
- `D2` **Write what the reader would get wrong without it**: a limit, a side effect, an irreversible step. Not how it works below.
- `D5` **Rewrite, don't append**: find every sentence that states the old fact, and rewrite or remove it. The new fact takes the old one's place, so a changed fact leaves the text no longer than it
  was.
- `D11` **Nothing that rots**: no count of files or tests, no file list, no version that each release changes. When your change would make you update one of these, remove it and name the set in
  its place. Keep every number the reader acts on: a limit, a default, a timeout, the oldest version that works.
- `D6` **Link the source, don't copy it**: a list or a table that repeats what another file defines is a copy, also when it matches today and adds a note to each row. (why: the next row is added in
  the source only)
- `W3` **Name the set, not its members**: "PII fields", not "email, phone, SSN".
- `U2` **An error says what happened and what the person does next**, in the product's words: "Can't save: that name is taken. Pick another name."
- `W4` **No dashes**: no em dash, en dash, or hyphen used as one.

## Human-review-ready

Work is **human-review-ready** when its owner gets it to review: a PR opens (a draft too), or you say the work is finished.

- `H2` **Between edits, run only the tests for the code you changed** and for its callers (loose). When a test fails, run only that test until it passes, then the tests for the changed code once more.
  Do not run the full suite between commits. The commit hook runs the linters: read its output.
- `H3` **Run the full suite before a reviewer sees the work**: all tests and checks pass before you open a PR (a draft too), mark a PR ready, or push to an open PR (bot reviewers start on each push).
  A push hook that runs them counts. In a repo with no hooks, run them yourself and suggest the **mise-fy** skill to add hooks. A passing run stays valid until a file it tests changes: after a change
  to docs, comments or a commit message, or a clean rebase, do not run them again. (why: a second run on the same code costs minutes and shows nothing new.)
- `H1` **Right before**, clean the whole diff once (firm): the **review** skill on your own work. It checks the comments and the docs against this page, so load no other
  cleanup skill, except **no-ui-slop** when the diff changes UI. Say that you did. A later diff that adds a function, a file or a command runs it again; a one-line nit or a rebase does not.
