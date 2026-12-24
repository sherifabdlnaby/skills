---
name: skill-fy
description: >
  Load before you write or edit a SKILL.md, a skill description or a skill reference page, also for a small skill you could write unaided,
  and to audit or restyle an existing skill. The user's skills have a set shape (router, cache line, Compatibility, voice); one written without it is redone.
license: MIT
argument-hint: "Skill-fy this skill | Audit this skill | Scaffold a skill <name>"
metadata:
  author: sherifabdlnaby
  version: "0.2.3"
---

# skill-fy

A skill carries what the model would not reliably do on its own: the owner's preferences, house conventions, gotchas, and tool knowledge that is niche, internal, or newer than its training.
Everything else costs tokens on every load.

The rules below are defaults with an intent. Deviate when you can say why it is better. The owner decides: give them a draft, put every shaping call to them, and expect them to cut it down to what
they mean.

Read the matching reference below before you plan or act (local references are eager; online links are lazy and `--help` or current docs win when reality disagrees).

**Versions.** Checked against Claude Code 2.1.332 on 2026-11-28.

## Router

- **Write a new skill, or add a page to one** -> [`scaffold.md`](references/scaffold.md)
- **Audit a skill, and transform it on approval** -> [`skill-fy.md`](references/skill-fy.md)
- **Trim a skill empirically, or prove a rule or description** (probes, agent runs, load rate) -> [`evals.md`](references/evals.md)

## Doctrine

### Define your concepts

A skill is read by agents mid-task and edited by humans. Never weave important concepts, patterns, or meta-rules into scattered prose without defining them first.

- **Name and define the model upfront.** Give the skill's core concepts (e.g. rule levels, "skip", "fast path", "Human Message") their own named section or an explicit definition line before rules
  cite them.
- **Make meta-rules explicit.** If a skill uses internal rule IDs, markers, or conventions that must never leak into chat, commits, or PRs, define what they are and state the boundary in one visible
  place, not buried in an unrelated bullet.
- **No human intro in `SKILL.md`.** Background and onboarding for humans belong in `README.md`; `SKILL.md` stays operational while remaining scannable for a human reviewing it.

### Encode the delta

- **Write what the model would miss.** Owner conventions, project choices, gotchas, and concrete clauses ("write to a temp path, then rename" changes code; "be crash-safe" alone does not).
- **Do not assume every tool is known or current.** Ubiquitous, stable tools (`git`, `gh`, standard POSIX) are well represented in training weights and need little syntax caching. Fast-moving,
  experimental, internal, or niche tools (`mise`, `hk`, `pitchfork`, custom CLIs) are thin or stale in training and need compact command caches, config shapes, and version-pinned gotchas.
- **Keep counterweights together.** When one rule pushes the model away from a good default (e.g. "no speculative edge cases" suppressing crash safety), state the counterweight beside it.
- **Examples earn their place** when output must match one exact shape across runs (a PR skeleton, a CI workflow, a config template: ship it in `assets/` and copy it verbatim) or when the model
  reliably gets a syntax wrong. One verified example is enough.
- **Evals are for proving and trimming, not every edit.** Use closed-book probes and behavioral runs when auditing or trimming a skill empirically ([`evals.md`](references/evals.md)), not as a
  prerequisite for ordinary skill edits.

### Fast path vs slow path

**Fast path** is work the skill runs many times a day. **Slow path** is one-time setup, installation, login, and error diagnosis.

- **Assume, then act.** Never put prerequisite checks on the fast path (`which <tool>`, `<tool> --version`, `auth status`, or `--help` before a cached call). The first real command *is* the check.
  State this near the top of `SKILL.md` ("assume `<tool>` is installed and logged in; do not probe for it"), not buried in `## Compatibility` at the bottom, because agents probe by default.
- **Slow path lives behind a failure.** Setup (`setup.md`) and diagnosis (`troubleshooting.md`) sit on their own pages, reached only from an `## On failure` section at the bottom of `SKILL.md`
  or a reference page (never duplicated in the top `## Router`, where agents eagerly open them on fast-path runs).
- **Cadence rules dependencies.** A fast-path step never depends on or waits for a slow-path step; nag instead.

### Commands as a cache

Command blocks in a skill are cached fast-path calls, not a manual.

- **Declare the cache once in `SKILL.md`.** State that commands shown are the usual call, not the tool's full surface, and that `--help` and current docs win.
- **Cache selectively.** Keep a command block for niche/fast-moving tools, the skill's own scripts (link a compact flags reference and forbid reading the script source right in the `SKILL.md` router
  line so agents do not open the script in parallel with the workflow page), or a wide one-shot query saved to a temp file and queried with `jq`. Skip caching routine calls for ubiquitous tools
  (`git`, `gh`) unless a specific flag or GraphQL batch saves multiple round trips.
- **Synopsis over prose.** One compact synopsis teaches the shape faster than a paragraph and anchors less to a single call.

### Progressive disclosure, linking, and versions

- **Everyday and task-time rules live in `SKILL.md`.** Each extra file read costs a round trip, and hiding coding- or task-time rules inside a bottom-linked reference drops adherence when agents
  keep that file closed. Reserve bottom-linked rulebooks for audit-, review-, or cleanup-only checks, put larger task-specific workflows in `references/`, and place every rule on the page its task
  actually reads.
- **Router entries** name fast-path tasks the agent is about to do: `**<Task>** -> [page.md](references/page.md)`. Add a short cue only when the filename alone is ambiguous. Keep slow-path or
  secondary/audit-only pages (`setup.md`, `troubleshooting.md`, `rulebook.md`) out of top-of-file links; link them at the bottom under `## On failure` or the specific trigger that needs them so
  everyday runs do not eagerly open them.
- **Sideways links** connect reference pages wherever their rules touch. Link to the exact `#section` and say what lives there (e.g.
  `[lane map](reference-setup-and-patterns.md#fast-path-vs-slow-path)`) so an agent landing on any page knows whether to hop.
- **Online docs are lazy.** Local references are eager (read before planning); upstream doc links are lazy escape hatches for keys, flags, or fast-moving surfaces the page does not enumerate. Link
  authoritative docs directly where a surface goes deeper (see `mise-fy` for the pattern).
- **Cross-skill links use bold names**, never file paths into another skill's folder (`the **git** skill`, not `../git/SKILL.md`), because paths break when a skill is installed alone.
- **Versions line.** Every skill that teaches an external or fast-moving tool carries a top-level `**Versions.** Checked against <tool> <version>[, ...] on <YYYY-MM-DD>.` line in `SKILL.md`
  (updated only when actually verified against newer releases).

### Interactive vs unattended

A skill runs **interactive** (a human can answer in chat) or **unattended** (a cron, a trigger, an `/afk` run, or the user handed over the whole task).

- **Every ask needs an unattended answer.** Any skill with a step that asks or confirms includes a dedicated `## Unattended` section right before `## Compatibility`: what an unattended run does in
  place of the ask (take the reversible option, or skip), and that open calls go in the final report.
- **Omit `## Unattended`** if the skill never asks.

### Compatibility

A skill runs across hosts and environments (network/sandbox boundaries, system CLIs, Docker, VPN, local services, host quirks).

- **Declare external needs in `## Compatibility`** at the end of `SKILL.md` using a `Needs:` line and a `Hosts:` line (verdict and reason per host).
- **Assume declared tools are present**, and bail early on a listed unsupported host so agents do not loop trying to work around a sandbox.
- **Omit `## Compatibility`** if the skill needs only the model and local filesystem.

### Voice

Direct instructions for an agent mid-task, with no access to the conversation that wrote them.

- One rule per bullet with a **bold lead-in**. Add `(why: ...)` only where the reason prevents a wrong move.
- Concise against your instincts: strip narration ("engineers often..."), session residue ("as discussed"), and filler.
- Nothing that rots: name the set instead of enumerating members, and version-stamp only claims actually checked.

### Descriptions

Written last, once the tasks are real. Every turn pays for a model-invoked description.

- **The action leads, the identity follows.** "Load when asked to review a diff..." loads; "Review code against..." reads as a label and is skipped.
- **A small task skips skills.** A skill that must load on small edits names the small case and what goes wrong without it ("also for a one-line fix"; "work done without it is sent back").
- **Say when not to load** only for a common misfire.
- **Manual-only** (`disable-model-invocation: true`): one neutral line, no trigger words (some harnesses ignore the flag). A skill loaded by another skill stays model-invocable, with the same short
  neutral line.

## Unattended

When nobody can answer or the user said "just do it": apply structural and factual fixes directly, preserve the owner's explicit rules, and list every shaping call or disagreement in the final
report.
