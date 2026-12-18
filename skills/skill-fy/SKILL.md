---
name: skill-fy
description: >
  Load before you write or edit a SKILL.md, a skill description or a skill reference page, also for a small skill you could write unaided,
  and to audit or restyle an existing skill. The user's skills have a set shape (router, cache line, Compatibility, voice); one written without it is redone.
license: MIT
argument-hint: "Skill-fy this skill | Audit this skill | Scaffold a skill <name>"
metadata:
  author: sherifabdlnaby
  version: "0.2.2"
---


# skill-fy

A skill carries what the model would not do on its own: the owner's preferences, the house facts, and what is newer than its training. Everything else costs tokens on every load.

The rules below are defaults with an intent. Deviate when you can say why it is better. The owner decides: give them a draft, put every shaping call to them, and expect them to cut it down to what
they mean.

**Versions.** Checked against Claude Code 2.1.332 on 2026-11-28.

## Router

Read the page for your task before you plan or act.

- **Write a new skill, or add a page to one** -> [`scaffold.md`](references/scaffold.md)
- **Audit a skill, and transform it on approval** -> [`skill-fy.md`](references/skill-fy.md)
- **Trim a skill, or settle whether a rule earns its place** (probes, agent runs, load rate) -> [`evals.md`](references/evals.md)

## What goes in

- **Encode the delta.** A convention, a gotcha, a choice the model would not make. Not what a tool is, not its usual commands, not "write clear code".
- **Do not guess the delta, ask for it.** Put the question to the model with no skill loaded. (why: of the rules a careful reader called "only the skill says this", 4 in 10 were already known.)
  Method: [`evals.md`](references/evals.md).
- **A rule the model knows still stays when** it knows it and does not do it in a run, or when it holds another rule back ("write no speculative code" also stops crash safety, until "safe to run
  twice" stands next to it).
- **Keep the concrete clause, cut the prose around it.** "Write to a temp path, then rename" changes the code; "be safe after a crash" alone does not.
- **An example** earns its place when the output must have the same shape every time (a PR body, a config template: ship it as an asset and copy it), or when the model gets a syntax wrong. One is
  enough.
- **A command** earns its place when the model cannot produce it: the skill's own script, a tool newer than its training, an exact query that saves several calls. A cached `git` or `gh` call changes
  nothing, and one the task does not need gets run anyway. One line in SKILL.md says that commands shown are the usual call, and that `--help` and the docs win.

## Where it goes

- **Everyday rules sit in SKILL.md.** Each page costs a round trip, so a small task must not need one. A page is for a larger task that not every run does.
- **A rule goes on the page its task reads.** "Never commit to the trunk" on the branches page is never seen by an agent that only commits.
- **A router entry names the task and the page.** A list of the page's contents adds nothing.
- **A page links sideways** where its rule leans on another page, to the exact `#section`.
- **No intro for humans in SKILL.md.** It goes in `README.md`.
- **Skills reach each other by name**, never by a path into another skill's folder: that path breaks when the skill is installed alone.

## How it runs

- **Assume, then act.** No check for a tool, a version or a login before the work: the first real command is the check. Say it in one line ("assume `gh` is logged in, do not probe for it"), because
  agents do probe.
- **The slow path sits behind a failure.** One-time setup and diagnosis go on their own page, reached from an `On failure` line. A step that runs many times a day never waits on one that runs once.
- **Every ask has an unattended answer.** A skill that asks says what a run with nobody there does (the reversible option, or nothing) and that the open call goes in the final report.
- **Declare what it needs**, when it needs more than the model and the filesystem: a `## Compatibility` section with a `Needs:` and a `Hosts:` line.
- **A small skill gets none of these sections** unless it has the problem they solve.

## Voice

Direct instructions for an agent in the middle of a task, with no access to the conversation that wrote them.

- One rule per bullet with a **bold lead-in**. Add `(why: ...)` only where the reason stops a wrong move.
- Concise against your instincts: a draft runs long. Strip narration ("engineers often..."), session residue ("as discussed"), and rules any model follows.
- Nothing that rots: name the set and not its members, and stamp a version only on a claim you checked.

## Descriptions

Written last, once the tasks are real. Every turn pays for it.

- **The action leads, the identity follows.** "Load when asked to review a diff..." loads; "Review code against..." reads as a label and is skipped.
- **A small task skips skills.** A skill that must load there names the small case and what goes wrong without it ("also for a one-line fix"; "work done without it is sent back").
- **Say when not to load** only for a common misfire.
- **Manual-only** (`disable-model-invocation: true`): one neutral line, no trigger words, because some harnesses ignore the flag. A skill that another skill loads stays model-invocable, with the same
  short neutral line.
