---
name: no-docs
description: Apply the coding skill's docs rules to changed docs and human-facing text.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.3.1"
---

# no-docs

The rules live in the **coding** skill, under Writing for the stranger, Docs, and Human-facing text. Load it first, and read its `rulebook.md` page. This skill enforces them, plus the prose rules in
step 3.

Scope: the docs and human-facing text you were given, else those in the current diff against the base branch, working tree included. Human-facing text includes strings in code that a user reads: CLI
help, flag descriptions, and error and warning messages.

When the caller asks for a report only (e.g. a non-author): make no edits, and return each cut and rewrite as a finding.

1. Read each changed line as its layer's reader. Name that reader: a user, an API caller, a maintainer, an agent that loads the skill.
2. Cut what that reader takes for granted, what belongs to another layer, what repeats the code, and history. Keep a limit, a side effect, or an irreversible step, and the command that recovers from
   it. Rewrite text that a change made stale, instead of adding to it: find every place that states the old fact (headings, option lists, code examples) and fix each one.
3. Fix words and names: no `C13` words, real names (`D9`, or `U1` in human-facing text), no counts that rot. Then fix the changed prose:
   - **Whole sentences, actor named**: every sentence and every bullet has a subject and an active verb. Rewrite a passive built with "is", "are", or "gets" plus a past participle so it names who
     acts, and a noun phrase that stands as a bullet into a sentence.
   - **Errors and help text**: an error says what happened and what the person does next, also when it already says what happened in plain words (`U2`). A help string says what the option sets, in the
     product's words: no code symbols, and no internal mechanism that the user does not set (`U1`, `U3`).
   - **Skill files keep skill-fy's shape**: in a `SKILL.md` or its reference pages (not a README beside it), router arrows (`->`), bold lead-ins, leading words (one strong concept in place of a
     restated triad), and steps mixed with reference stay.
   - **No dashes** (`W4`).
   - **Headings in sentence case** (`D10`).
   - **Say it plainly**: "is" or "has", not "serves as" or "boasts"; the plain word; one idea per sentence; no arrows or abbreviations other than "e.g.".
   - **Say the fact**: name the mechanism or the number. Cut a sentence that is true of any project and gives this reader nothing to act on, and the adverb a number can replace.
   - **Cut the tells**: a trailing "-ing" phrase that adds no fact, "not just X, but Y", "from X to Y" when X and Y are not two ends of one scale, a forced triad, a vague attribution ("experts say"),
     filler ("in order to"), more than one hedge in a sentence, a generic closing line, a chatbot phrase, a praise opener.
   - **One name per thing**: repeat it, do not vary it.
   - **Light formatting**: bold only what the reader must not miss, never a label that restates its line or every proper noun. An emoji only on the one or two things the reader must not miss (`D12`),
     none when most lines would get one, never in human-facing text (`U4`). Straight quotes.
4. Check: read each changed file again from top to bottom. Search it for em and en dashes, and check every heading, every bullet, and every code example against step 3, also on the lines you did not
   edit.
5. Report: lines cut, lines rewritten, and anything left that needs a human decision.
