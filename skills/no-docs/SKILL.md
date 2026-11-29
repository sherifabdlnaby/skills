---
name: no-docs
description: Apply the coding skill's docs rules to changed docs and human-facing text.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.3.1"
---

# no-docs

The rules live in the **coding** skill, under Writing for the stranger, Docs, and Human-facing text. Load it first. This skill enforces them, plus the prose rules in step 3.

Scope: the docs and human-facing text you were given, else those in the current diff against the base branch, working tree included.

When the caller asks for a report only (e.g. a non-author): make no edits, and return each cut and rewrite as a finding.

1. Read each changed line as its layer's reader. Name that reader: a user, an API caller, a maintainer, an agent that loads the skill.
2. Cut what that reader takes for granted, what belongs to another layer, what repeats the code, and history. Rewrite text that a change made stale, instead of adding to it.
3. Fix words and names: no `C13` words, real names (`D9`, or `U1` in human-facing text), no counts that rot. Then fix the changed prose:
   - **Skill files keep skill-fy's shape**: router arrows (`->`), bold lead-ins, leading words (one strong concept in place of a restated triad), and steps mixed with reference stay.
   - **No dashes** (`W4`).
   - **Headings in sentence case** (`D10`). In a doc whose other headings are not, write the new heading in sentence case, and convert the rest in a separate PR stacked on top.
   - **Say it plainly**: "is" or "has", not "serves as" or "boasts"; the plain word; active voice with the actor named; one idea per sentence; whole sentences; no arrows or abbreviations other than
     "e.g.".
   - **Say the fact**: name the mechanism or the number. Cut a sentence that is true of any project and gives this reader nothing to act on, and the adverb a number can replace.
   - **Cut the tells**: a trailing "-ing" phrase that adds no fact, "not just X, but Y", "from X to Y" when X and Y are not two ends of one scale, a forced triad, a vague attribution ("experts say"),
     filler ("in order to"), more than one hedge in a sentence, a generic closing line, a chatbot phrase, a praise opener.
   - **One name per thing**: repeat it, do not vary it.
   - **Light formatting**: bold only what the reader must not miss, never a label that restates its line or every proper noun. No decorative emoji. Straight quotes.
4. Report: lines cut, lines rewritten, and anything left that needs a human decision.
