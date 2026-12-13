# UI text

Covers: reading the flow, actions, destructive actions, forms, errors, loading, empty and success states, tone, translation, check.

The product's existing voice and terms win over every default here. Ask before you change a factual claim, a legal meaning, or a domain term.

## Read the flow, not the string

- **Read the whole path** the person walks (trigger, dialog, result, error), then rewrite. A string fixed alone repeats or contradicts its neighbors.
- **Per state, one fact and one action.** Decide the one thing the person must know now and the next action available; supporting text stays only when it changes their decision.
- **Say it once.** A heading that already explains the state needs no intro line that repeats it. Title, body, badge, and button never say the same thing.
- **One word per concept**, the same noun and verb everywhere in the product. Interface text never varies words for style.

## Actions

- **Verb and object**: "Send invite", "Delete project". Never "OK", "Submit", "Yes", or "Click here". The label says what happens, not the gesture.
- **Destructive actions** name the object and the consequence: "Delete 'Q3 report'? This removes it for everyone." The confirm button repeats the action ("Delete report"). Prefer an undo window
  over a confirmation when recovery is safe.
- **"Cancel" only while the person can still cancel the operation.** Closing a dialog does not undo a saved record; an optional follow-up says "Skip".
- **Links make sense out of context**; icon-only controls get an accessible name that matches the visible outcome.

## Forms

- **Persistent labels.** A placeholder is an example (`name@example.com`), never the label.
- **Requirements before submit**: format, length, and eligibility next to the field, not only as an error after.
- **Validation says what to fix**, beside the field, without blame: "Use 8 or more characters", not "Invalid password".

## Errors

An error answers three questions: what failed, why (when known and useful), and what the person does now. "Can't upload: the file is over 10 MB. Choose a smaller file."

- **No internal codes as the message.** A code may follow for support.
- **Promise only what the system knows.** No guessed cause, no "we will fix this soon".
- **Serious moments stay serious.** Payment, deletion, lost access, and blocked work get plain words; warmth is fine, jokes are not.
- **Permission asks lead with the benefit**: "Get notified when your order ships. Turn on notifications."

## Loading, empty, success

- **Loading names the real operation** ("Saving draft…") and ends with `…`. Show real progress when it exists; never invent it.
- **Empty states differ by cause**: first use (what goes here, why it helps, the action to start), cleared by the person (light, easy to refill), no results (change the query, clear filters), no
  permission (why, and how to get access), failed to load (what happened, retry).
- **Success confirms the outcome** in past tense ("Project deleted"), not the interface action. Routine success stays short; mention the next step only when it changes what the person does.

## Tone

Voice stays constant; tone follows the stakes. Routine: short and direct ("Saved"). Confused or first use: patient, one step at a time. High stakes: serious, consequences first. Success:
proportional to the achievement.

## Translation and accessibility

- **Whole sentences, not concatenated fragments**; variables and numbers as placeholders a translator can reorder; plurals through the i18n library's plural rules, never `count !== 1 ? 's' : ''`.
- **Leave room**: translations run 30 to 40% longer. Never abbreviate to fit a fixed width.
- **Meaning never rides on color, icon, or punctuation alone.** Alt text carries the image's information; decorative images get `alt=""`.
- **Typography**: `…` not `...`, non-breaking spaces in `10 MB` and `⌘ K`, numerals for counts ("8 files").

## Check

Read the flow as someone without product knowledge: they can tell what happened and what to do at every error, empty state, and decision point. The copy is as short as it can be without losing
meaning or the way to recover.
