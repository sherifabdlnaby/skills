---
name: my-skill
description: >
  Load when <the actions that should fire this skill, concrete verbs first>.
  <One sentence: what it carries that the agent would get wrong without it.>
# disable-model-invocation: true   # manual-only: then one neutral line above
---

# my-skill

<The rules every task needs.>

<!-- Keep each part below only when this skill has the problem it solves. -->

Commands here are the usual call, not the full surface: `--help` and the current docs win. Assume <tool> is installed and logged in, and do not probe for it.

## Router

Read the page for your task before you plan or act.

- **<A task the agent is about to do>** -> `references/<page>.md`

## Unattended

With nobody there: where a step says ask, <take the reversible option | do nothing>, and put the open call in the final report.

## Compatibility

Needs: <e.g. `gh` (authenticated), a Docker runtime, network>.
Hosts: <e.g. Claude Code yes. A sandbox without network no.>
