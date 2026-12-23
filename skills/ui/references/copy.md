# UI text

Covers: noise and the deletion test, the tells, headings, actions, destructive actions, forms, errors, loading, empty and success states, casing, tone, translation, checklist.

People scan a screen; they do not read it. Every word competes with the one they need. The product's existing voice and terms win over every default here. Ask before you change a factual
claim, a legal meaning, or a domain term.

## Noise first

Agents over-write UI: a subtitle under every heading, an intro above every section, helper text under every field, a toast after every click. Each line looks helpful alone; together they bury
the one line that matters.

- **The deletion test.** Delete the line. If the person loses nothing they need to act, it stays deleted. If deleting 30% of the text improves the screen, keep deleting.
- **Utility language**: orientation (where am I), status (what is true now), action (what can I do). Not mood, brand, or aspiration.
- **Instructions longer than one sentence mean the design failed.** Fix the interaction, then cut the instructions.
- **Add text only to answer a question the person would ask here**: a format, a consequence, a reason, a limit. A label that answers it alone needs nothing more.

## The tells

Find and fix these on sight:

| Tell                                                                                                                                                              | Instead                                                                                                    |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| A subtitle that restates its heading: "Notifications" / "Manage how you receive notifications"                                                                    | "Notifications" alone                                                                                      |
| A section or page intro: "Here you can manage your team", "This page lets you…"                                                                                   | Delete it; the heading and controls say it                                                                 |
| Helper text that repeats the label: Email / "Enter your email address"                                                                                            | No helper; or the requirement the label cannot carry: "8 or more characters"                               |
| A placeholder that repeats the label                                                                                                                              | An example value, or nothing                                                                               |
| A description under every card or settings row                                                                                                                    | A description only where the label is ambiguous                                                            |
| A tooltip that repeats the visible label                                                                                                                          | No tooltip; tooltips name icon-only controls or add a fact                                                 |
| Happy talk: "Welcome back, Sam! 👋", "Let's get started!", "You're all set!"                                                                                      | The content itself; greet in onboarding only                                                               |
| Marketing voice in the app: "Unlock the power of…", "Seamlessly manage…"                                                                                          | The plain verb: "Manage billing"                                                                           |
| Filler words: "easily", "simply", "just", "quickly", "powerful", "seamless"                                                                                       | Delete them                                                                                                |
| Explaining the obvious: "Click the button below to save your changes"                                                                                             | A button labelled "Save changes"                                                                           |
| Restating what the person just did: "You have successfully updated your profile settings."                                                                        | "Profile saved", or no message when the change is visible                                                  |
| A toast for every success                                                                                                                                         | A toast only when the result is out of view or delayed                                                     |
| Three signals for one state: a spinner, a skeleton, and "Loading…"                                                                                                | One indicator                                                                                              |
| A dialog that says it four times: title "Delete project", body "Are you sure you want to delete this project?", a "Warning" badge, "This action cannot be undone" | Title "Delete 'Q3 report'?", one line of consequence, button "Delete"                                      |
| A label that repeats its column: "Status: Active" under a "Status" header                                                                                         | "Active"                                                                                                   |
| Badges and chips on everything: "New", "Beta", "AI-powered", counts                                                                                               | Only a badge for an exception to act on ("Past due"); the default case ("Active") is plain text or nothing |
| "Oops!", "Uh oh", exclamation marks, emoji                                                                                                                        | Plain words, a period                                                                                      |
| Facts joined by a separator character: "Admin · Active · Mar 4", "3 files \| 2 MB"                                                                                | Columns, lines, or space between them; what `Intl` prints stays                                            |
| "X, not Y" copy: "Built for teams, not tickets"                                                                                                                   | Say what it does                                                                                           |
| Hedging and apology: "Sorry, it seems something may have gone wrong"                                                                                              | "Couldn't save. Check your connection and try again."                                                      |
| Long button labels: "Click here to continue to the next step"                                                                                                     | "Continue"                                                                                                 |
| An empty state with a paragraph and an illustration for a filter that matched nothing                                                                             | "No results for 'xyz'" and "Clear filters"                                                                 |
| Invented content: fake stats, testimonials, sample names left in, lorem ipsum                                                                                     | Real data, or a designed empty state                                                                       |
| Title Case Or ALL CAPS on headings, labels, and buttons                                                                                                           | Sentence case, unless the product already uses another case. No new uppercase through CSS either           |

## Headings

- **A heading names the area or the task**: "Plan status", "Members", "Connect a domain". Not a slogan ("Your team, supercharged").
- **No subtitle by default.** Add one only when it carries a fact the heading cannot (a limit, a state: "3 of 5 seats used").

## Read the flow, not the string

- **Read the whole path** the person walks (trigger, dialog, result, error), then rewrite. A string fixed alone repeats or contradicts its neighbors.
- **Per state, one fact and one action.** Decide the one thing the person must know now and the next action available; supporting text stays only when it changes their decision.
- **Say it once.** Title, body, badge, and button never say the same thing, and a fact shows in one place on the page.
- **One word per concept**, the same noun and verb everywhere in the product. Interface text never varies words for style.

## Actions

- **Verb and object**: "Send invite", "Delete project". Never "OK", "Submit", "Yes", or "Click here". The label says what happens, not the gesture. A button is one to four words.
- **Delete, remove, and archive are different words.** Delete is gone for good; remove takes a thing out of a group that stays; archive hides it and can be undone.
- **Destructive actions** name the object and the consequence once. An action that can be undone gets Undo and no confirmation ([`states.md`](states.md#toasts-and-undo)). A permanent one gets
  a dialog whose title names the thing ("Delete 'Q3 report'?", never "Are you sure?") and whose button repeats the verb ("Delete").
- **"Cancel" only while the person can still cancel the operation.** Closing a dialog does not undo a saved record; an optional follow-up says "Skip".
- **Links make sense out of context**; icon-only controls get an accessible name that matches the visible outcome.

## Forms

- **Persistent labels.** A placeholder is an example (`name@example.com`), never the label.
- **Requirements before submit**: format, length, and eligibility stay visible next to the field, not only as an error after, and never only in a tooltip.
- **Background goes in a tooltip** on an info button beside the label: a reason or a side effect the person can fill the field without ("We send receipts here").
- **Validation says what to fix**, beside the field, without blame: "Use 8 or more characters", not "Invalid password".
- **Mark the minority**: when most fields are required, mark the optional ones, and the reverse.

## Errors

An error answers three questions: what failed, why (when known and useful), and what the person does now. "Can't upload: the file is over 10 MB. Choose a smaller file."

- **Never show server text.** No `error.message`, status code, or stack trace on screen. Map known failures to copy, fall back to a plain message for the rest, and put the code on a second,
  quiet line for support.
- **Two sentences at most**: what happened, then the fix.
- **Promise only what the system knows.** No guessed cause, no "we will fix this soon".
- **Serious moments stay serious.** Payment, deletion, lost access, and blocked work get plain words; warmth is fine, jokes are not.
- **Permission asks lead with the benefit**: "Get notified when your order ships. Turn on notifications."

## Loading, empty, success

- **Loading names the real operation** ("Saving draft…") and ends with `…`, in a status line or a region; a button keeps its own label ([`states.md`](states.md#controls-while-they-work)). Show real
  progress when it exists; never invent it. A wait under about a second needs no text.
- **Empty states differ by cause**: first use (what goes here and the action to start, in one or two lines), cleared by the person (light, easy to refill), no results (change the query, clear
  filters), no permission (why, and how to get access), failed to load (what happened, retry).
- **An empty section the person cannot fill keeps its heading and one plain line** ("No incidents yet"), with no illustration and no button.
- **Success confirms the outcome** in past tense ("Project deleted"), not the interface action. When the screen already shows the result, say nothing. A toast leads with the thing: "Ada Lin
  removed from Design".

## Casing

- **Casing is set per role** (button, title, tab, label, badge). Match three or four nearby strings of the same role; a written product rule wins over the code's current mix. Where the
  nearby strings disagree, say so and do not pick in silence.
- **Never add uppercase**, as a string or through CSS. Where the product already has it, write the string in sentence case and leave the case to `text-transform: uppercase`. Never
  `text-transform: capitalize`, which capitalizes every word.
- **In locale files, fix the source language only.** Other languages follow their own grammar.

## Tone

Voice stays constant; tone follows the stakes. Routine: short and direct ("Saved"). Confused or first use: patient, one step at a time. High stakes: serious, consequences first. Success:
proportional to the achievement, and quieter each time it repeats.

## Translation and accessibility

- **Whole sentences, not concatenated fragments**; variables and numbers as placeholders a translator can reorder; plurals through the i18n library's plural rules, never `count !== 1 ? 's' : ''`.
- **Leave room**: translations run 30 to 40% longer. Never abbreviate to fit a fixed width.
- **Meaning never rides on color, icon, or punctuation alone.** Alt text carries the image's information; decorative images get `alt=""`.
- **Typography**: `…` not `...`, non-breaking spaces in `10 MB` and `⌘ K`, numerals for counts ("8 files"). Typographic quotes, a true minus sign, and primes are for editorial pages, on
  request; app text keeps plain quotes and what `Intl` prints ([`data.md`](data.md)).

## Checklist

- [ ] The words on each changed screen are counted before and after, and the deletion test ran on every line that is not a label, a value, or an action.
- [ ] Someone without product knowledge can tell, at every error, empty state, and decision point, what happened and what to do.
- [ ] No tell from the table survives.
- [ ] No server text reaches the screen; one word names each concept; the casing matches the role.
