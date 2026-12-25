# UI text

Covers: noise and the deletion test, the tells, headings, actions, destructive actions, forms, errors, loading, empty and success states, casing, tone, pages that sell, translation, checklist.

The product's existing voice and terms win over every default here. Ask before you change a factual claim, a legal meaning, or a domain term.

## Noise first

- `CP1` **The deletion test.** Delete the line. When the person loses nothing they need to act, it stays deleted.
- `CP2` **Utility language**: where am I, what is true now, what can I do. No mood, brand, or aspiration.
- `CP3` **Instructions over one sentence mean the design failed.** Fix the interaction, then cut them.
- `CP4` **Add text only to answer a question the person has here**: a format, a consequence, a reason, a limit.

## The tells

- `CP5` **No tell from this table.** Check it row by row:

| Tell                                                                                                                                                                               | Instead                                                                                                                    |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| A subtitle that restates its heading: "Notifications" / "Manage how you receive notifications"                                                                                     | "Notifications" alone                                                                                                      |
| A section or page intro: "Here you can manage your team"                                                                                                                           | Delete it; the heading and controls say it                                                                                 |
| Helper text that repeats the label: Email / "Enter your email address"                                                                                                             | No helper; or the requirement the label cannot carry: "8 or more characters"                                               |
| A placeholder that repeats the label                                                                                                                                               | An example value, or nothing                                                                                               |
| A description under every card or settings row                                                                                                                                     | A description only where the label is ambiguous                                                                            |
| A tooltip that repeats the visible label                                                                                                                                           | No tooltip; tooltips name icon-only controls or add a fact                                                                 |
| Happy talk: "Welcome back, Sam! 👋", "Let's get started!", "You're all set!"                                                                                                       | The content itself; greet in onboarding only                                                                               |
| Marketing voice in the app: "Unlock the power of…", "Seamlessly manage…"                                                                                                           | The plain verb: "Manage billing"                                                                                           |
| Filler and virtue words: "easily", "simply", "just", "quickly", "powerful", "seamless", "calm", "honest", "thoughtful"                                                             | Delete them                                                                                                                |
| "Click the button below to save your changes"                                                                                                                                      | A button labelled "Save changes"                                                                                           |
| Restating the click: "You have successfully updated your profile."                                                                                                                 | "Profile saved", or no message when the change is visible                                                                  |
| A toast for every success                                                                                                                                                          | A toast only when the result is out of view or delayed                                                                     |
| Three signals for one state: a spinner, a skeleton, and "Loading…"                                                                                                                 | One indicator                                                                                                              |
| A dialog that says it four times: title, "Are you sure…", a "Warning" badge, "This cannot be undone"                                                                               | Title "Delete 'Q3 report'?", one line of consequence, button "Delete"                                                      |
| A label that repeats its column: "Status: Active" under a "Status" header                                                                                                          | "Active"                                                                                                                   |
| Badges and chips on everything: "New", "Beta", "AI-powered", counts                                                                                                                | Only a badge for an exception to act on ("Past due"); the default case ("Active") is plain text or nothing                 |
| "Oops!", exclamation marks, emoji                                                                                                                                                  | Plain words, a period                                                                                                      |
| Facts joined by a separator character: "Admin · Active · Mar 4", "3 files \| 2 MB"                                                                                                 | Columns, lines, or space between them; what `Intl` prints stays                                                            |
| A contrast or a paired line, in any wording: "Built for teams, not tickets", "Less noise. More signal.", "See the error. See the commit.", "No setup. No fees.", "X rather than Y" | Say what it does                                                                                                           |
| A tail after the fact: "Kept for 30 days, so you can go back to any version", ", ensuring your data is safe"                                                                       | "Kept for 30 days"                                                                                                         |
| "Sorry, it seems something may have gone wrong"                                                                                                                                    | "Couldn't save. Check your connection and try again."                                                                      |
| Long button labels: "Click here to continue to the next step"                                                                                                                      | "Continue"                                                                                                                 |
| An empty state with a paragraph and an illustration for a filter that matched nothing                                                                                              | "No results for 'xyz'" and "Clear filters"                                                                                 |
| Invented content: fake stats, testimonials, lorem ipsum; the names models reach for (Sarah Chen, Priya, Okafor, Acme, Northwind)                                                   | Real data, or a designed empty state. A demo or a docs page may show made-up figures under one visible "Sample data" label |
| Title Case Or ALL CAPS on headings, labels, and buttons                                                                                                                            | Sentence case, unless the product already uses another case. No new uppercase through CSS either                           |

## Headings

- `CP6` **A title or a label names the thing or the action**, on a menu, a tab, a card, a dialog, and an empty state too: "Members", "Connect a domain". Never a slogan, a contrast, or a two-part line
  ("What lands, and what waits").
- `CP7` **No subtitle by default**, only for a fact the heading cannot carry ("3 of 5 seats used").

## Read the flow, not the string

- `CP8` **Read the whole path** (trigger, dialog, result, error), then rewrite. A string fixed alone repeats or contradicts its neighbors.
- `CP9` **Per state, one fact and one action.** Supporting text stays only when it changes the decision.
- `CP10` **Say it once** across title, body, badge, and button, and show a fact in one place on the page.
- `CP11` **One word per concept** in the whole product, never varied for style.

## Actions

- `CP12` **Verb and object**: "Send invite". Never "OK", "Submit", "Yes", or "Click here". One to four words.
- `CP13` **Delete, remove, and archive differ.** Delete is gone for good; remove takes a thing out of a group that stays; archive hides it and can be undone.
- `CP14` **Destructive actions** name the object and the consequence once. What can be undone gets Undo and no confirmation ([`states.md`](states.md#toasts-and-undo)). What is permanent gets a dialog
  whose title names the thing ("Delete 'Q3 report'?") and whose button repeats the verb.
- `CP15` **"Cancel" only while the operation can still be cancelled.** An optional follow-up says "Skip".
- `CP16` **Links make sense out of context**; an icon-only control has a name that matches its outcome.

## Forms

- `CP17` **Persistent labels.** A placeholder is an example (`name@example.com`), never the label.
- `CP18` **Requirements show before submit**: format, length, and eligibility next to the field, never only in a tooltip.
- `CP19` **Background goes in a tooltip** on an info button beside the label: what the person can fill the field without.
- `CP20` **Validation says what to fix**, beside the field, without blame: "Use 8 or more characters".
- `CP21` **Mark the minority**: the optional fields when most are required, and the reverse.

## Errors

- `CP22` **An error says what failed, why when that helps, and what to do now**, in two sentences at most: "Can't upload: the file is over 10 MB. Choose a smaller file."

- `CP23` **Never show server text**: no `error.message`, status code, or stack trace. Map known failures to copy, use a plain message for the rest, and put the code on a second, quiet line for
  support.
- `CP25` **Promise only what the system knows.** No guessed cause, no "we will fix this soon", and "so" or "because" only where the source gives the cause.
- `CP26` **Payment, deletion, lost access, and blocked work get plain words**, no jokes.
- `CP27` **Permission asks lead with the benefit**: "Get notified when your order ships. Turn on notifications."

## Loading, empty, success

- `CP28` **Loading names the real operation** ("Saving draft…") in a status line or a region; a button keeps its label ([`states.md`](states.md#controls-while-they-work)). Never invent progress. A
  wait under about a second needs no text.
- `CP29` **Empty states differ by cause**: first use (one line, the action, and a second way in where there is one: "Import"), cleared (light), no results (change the query, clear filters), no
  permission (why, and how to get access), failed (what happened, retry).
- `CP30` **An empty section the person cannot fill keeps its heading and one plain line** ("No incidents yet"), with no image and no button.
- `CP31` **A first-use empty state may carry a quiet image**, best behind the line and the action. Never one drawn from shapes.
- `CP32` **Success confirms the outcome** in past tense with the button's verb ("Publish", then "Published"), and only what the system reached: a request is "sent", not "confirmed". Say nothing when
  the screen shows it. A toast leads with the thing: "Ada Lin removed from Design".

## Casing

- `CP33` **Casing is set per role** (button, title, tab, label, badge). Match three or four nearby strings; a written product rule wins. Where they disagree, say so.
- `CP34` **Never add uppercase**, as a string or in CSS. Where the product has it, write sentence case and leave it to `text-transform: uppercase`. Never `capitalize`.
- `CP35` **In locale files, fix the source language only.**

## Tone

- `CP36` **Voice stays constant; tone follows the stakes.** Routine: short. First use: patient. High stakes: consequences first. Success: quieter each time it repeats.

## Pages that sell

A landing or pricing page. The rest of this page holds here too.

- `CP37` **What it is and what to do come first**, then a section only where there is true material for it.
- `CP38` **The claim passes the swap test**: true with a competitor's name in it means rewrite it from a fact about this product.
- `CP39` **Proof can be checked**: a named person, or a figure with its source, beside the claim.
- `CP40` **Show the real product**, never a fake window of styled boxes.

## Translation and accessibility

- `CP41` **Whole sentences, not fragments**, with placeholders a translator can reorder and the i18n library's plurals.
- `CP42` **Leave room**: translations run 30 to 40% longer. Never abbreviate to fit.
- `CP43` **Meaning never rides on color, icon, or punctuation alone.** Alt text carries the image's information; decorative images get `alt=""`.
- `CP44` **Typography**: `…`, non-breaking spaces in `10 MB` and `⌘ K`, numerals for counts. App text keeps plain quotes and what `Intl` prints ([`data.md`](data.md)); typographic quotes and primes
  are for editorial pages, on request.

## Checklist

- [ ] The words on each changed screen are counted before and after, and the deletion test ran on every line that is not a label, a value, or an action. (CP1)
- [ ] Someone without product knowledge can tell, at every error, empty state, and decision point, what happened and what to do. (CP9, CP22)
- [ ] No tell from the table survives. (CP5)
- [ ] No server text reaches the screen; one word names each concept; the casing matches the role. (CP23, CP11, CP33)
