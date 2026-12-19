---
name: my-skill
description: >
  Load when <the actions that should fire this skill, concrete verbs first>.
  <One sentence: what it carries that the agent would get wrong without it.>
# disable-model-invocation: true   # manual-only: then one neutral line above
---

# my-skill

<One line on how to read this skill: read the matching reference before planning (local eager, online docs lazy); `--help` and current docs win. Assume <tool> is installed and logged in; do not probe
for it.>

<!-- Keep each part below only when this skill has the problem it solves. -->

**Versions.** Checked against `<tool>` `<version>` on `<YYYY-MM-DD>`.

## Concepts

- **<Term or meta-rule>:** <One-sentence definition before any rule cites it.>

## Router

- **<A task the agent is about to do>** -> `references/<page>.md`

## Always applies

<The everyday rules every task needs.>

## Unattended

With nobody there: where a step says ask, <take the reversible option | do nothing>, and put the open call in the final report.

## Compatibility

Needs: <e.g. `gh` (authenticated), a Docker runtime, network>.
Hosts: <e.g. Claude Code yes. A sandbox without network no.>
