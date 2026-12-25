---
name: no-docs
description: What not to write in docs and user-facing text. Load before you write or change them, also one README line beside a code change, when the user says "no docs", or when another skill names it.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.5.0"
---

# no-docs

The rules live in the **coding** skill, under Text people and agents read. Load it first. This skill enforces them, plus the rules in the steps below.

- **You are writing docs or text:** hold your own text to steps 1 to 4, and skip the report.
- **You are cleaning them up** (the user says "no docs", or a skill asks for the pass): follow all the steps.

Scope of a cleanup: the docs and human-facing text you were given, else those in the current diff against the base branch, working tree included. Human-facing text includes strings in code that a user
reads: CLI help, flag descriptions, and error and warning messages.

When the caller asks for a report only (e.g. a non-author): make no edits, and return each cut and rewrite as a finding.

1. Read each changed line as its layer's reader. Name that reader: a user, an API caller, a maintainer, an agent that loads the skill.
2. Cut what that reader takes for granted, what belongs to another layer, what repeats the code, and history. Keep a limit, a side effect, or an irreversible step, and the command that recovers from
   it. Rewrite text that a change made stale, instead of adding to it: find every place that states the old fact (headings, option lists, code examples) and fix each one.
   Give today's change its real size in the whole system, and keep each doc to one mode (tutorial, how-to, reference, or explanation).
3. Fix words and names, then the changed prose:
   - **Literal words**: no figurative verb, metaphor noun or stock AI word, e.g. `lands`, `surfaces`, `wires up`, `bakes in`, `plumbs`, `substrate`, `north star`, `additionally`, `crucial`, `delve`,
     `leverage`, `robust`, `seamless`.
   - **Real names**: the real symbol, file, flag or command. In human-facing text, the name the product shows, not a code symbol.
   - **No counts that rot.**
   - **Whole sentences, actor named**: every sentence and every bullet has a subject and an active verb. Rewrite a passive built with "is", "are", or "gets" plus a past participle so it names who
     acts, and a noun phrase that stands as a bullet into a sentence.
   - **Errors and help text**: an error says what happened and what the person does next, also when it already says what happened in plain words. A help string says what the option sets, in the
     product's words: no code symbols, and no internal mechanism that the user does not set.
   - **Skill files keep skill-fy's shape**: in a `SKILL.md` or its reference pages (not a README beside it), router arrows (`->`), bold lead-ins, leading words (one strong concept in place of a
     restated triad), and steps mixed with reference stay.
   - **No dashes.**
   - **The voice the doc has**, with headings in sentence case.
   - **Say it plainly**: "is" or "has", not "serves as" or "boasts"; the plain word; one idea per sentence; no arrows or abbreviations other than "e.g.".
   - **Say the fact**: name the mechanism or the number. Cut a sentence that is true of any project and gives this reader nothing to act on, and the adverb a number can replace.
   - **Cut the tells**: a trailing "-ing" phrase that adds no fact, "not just X, but Y", "from X to Y" when X and Y are not two ends of one scale, a forced triad, a vague attribution ("experts say"),
     filler ("in order to"), more than one hedge in a sentence, a generic closing line, a chatbot phrase, a praise opener.
   - **One name per thing**: repeat it, do not vary it.
   - **Light formatting**: bold only what the reader must not miss, never a label that restates its line or every proper noun. An emoji only on the one or two things the reader must not miss,
     none when most lines would get one, never in human-facing text. Straight quotes.
4. Check: read each changed file again from top to bottom. Search it for em and en dashes, and check every heading, every bullet, and every code example against step 3, also on the lines you did not
   edit.
5. Report: lines cut, lines rewritten, and anything left that needs a human decision.
