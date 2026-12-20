# Vendored skills

Skills other people wrote, copied in by `mise run skills:sync` from the sources pinned in
[`skills-lock.json`](../../skills-lock.json). Nothing here is edited or written up by us — each
skill's own `SKILL.md` is its documentation. A skill marked *(overrides)* has frontmatter changed by
[`skills-overrides.json`](../../skills-overrides.json); its text is upstream's.

<p>
  <img src="https://img.shields.io/badge/All%20SKILL.md-14%2C712%20tokens-2f80ed?style=flat-square" alt="All SKILL.md: 14,712 tokens" />
  <img src="https://img.shields.io/badge/All%20Markdown-36%2C804%20tokens-2ea44f?style=flat-square" alt="All Markdown: 36,804 tokens" />
</p>

Token estimates use tiktoken's `o200k_base` encoding. `SKILL.md` is the entry prompt; the total adds every
other Markdown file an agent can go on to read. Scripts, assets and config ship with a skill but are run rather
than read, so they are left out.

| Skill                                   | Upstream                                                        | SKILL.md |    Total |
| --------------------------------------- | --------------------------------------------------------------- | -------: | -------: |
| [`ast-grep`](ast-grep/)                 | [ast-grep/agent-skill](https://github.com/ast-grep/agent-skill) |  `3,994` |  `6,748` |
| [`ast-grep-outline`](ast-grep-outline/) | [ast-grep/agent-skill](https://github.com/ast-grep/agent-skill) |    `968` |    `968` |
| [`correct`](correct/) *(overrides)*     | [cursor/plugins](https://github.com/cursor/plugins)             |    `499` |    `499` |
| [`domain-modeling`](domain-modeling/)   | [mattpocock/skills](https://github.com/mattpocock/skills)       |    `803` |  `2,069` |
| [`gh-stack`](gh-stack/)                 | [github/gh-stack](https://github.com/github/gh-stack)           |  `2,282` |  `8,014` |
| [`humanizer`](humanizer/) *(overrides)* | [blader/humanizer](https://github.com/blader/humanizer)         |  `4,736` | `14,172` |
| [`prototype`](prototype/)               | [mattpocock/skills](https://github.com/mattpocock/skills)       |    `577` |  `3,481` |
| [`show-me`](show-me/) *(overrides)*     | [humanlayer/skills](https://github.com/humanlayer/skills)       |    `764` |    `764` |
| [`why`](why/) *(overrides)*             | [cursor/plugins](https://github.com/cursor/plugins)             |     `89` |     `89` |

### Files

| Skill              | File                                                                      |  Tokens |
| ------------------ | ------------------------------------------------------------------------- | ------: |
| `ast-grep`         | [`SKILL.md`](ast-grep/SKILL.md)                                           | `3,994` |
| `ast-grep`         | [`references/rule_reference.md`](ast-grep/references/rule_reference.md)   | `2,754` |
| `ast-grep-outline` | [`SKILL.md`](ast-grep-outline/SKILL.md)                                   |   `968` |
| `correct`          | [`SKILL.md`](correct/SKILL.md)                                            |   `499` |
| `domain-modeling`  | [`ADR-FORMAT.md`](domain-modeling/ADR-FORMAT.md)                          |   `678` |
| `domain-modeling`  | [`GLOSSARY-FORMAT.md`](domain-modeling/GLOSSARY-FORMAT.md)                |   `588` |
| `domain-modeling`  | [`SKILL.md`](domain-modeling/SKILL.md)                                    |   `803` |
| `gh-stack`         | [`SKILL.md`](gh-stack/SKILL.md)                                           | `2,282` |
| `gh-stack`         | [`references/commands.md`](gh-stack/references/commands.md)               | `2,699` |
| `gh-stack`         | [`references/stack-design.md`](gh-stack/references/stack-design.md)       |   `946` |
| `gh-stack`         | [`references/troubleshooting.md`](gh-stack/references/troubleshooting.md) | `2,087` |
| `humanizer`        | [`AGENTS.md`](humanizer/AGENTS.md)                                        |   `863` |
| `humanizer`        | [`CHANGELOG.md`](humanizer/CHANGELOG.md)                                  | `2,592` |
| `humanizer`        | [`SKILL.md`](humanizer/SKILL.md)                                          | `4,736` |
| `humanizer`        | [`skills/humanizer/SKILL.md`](humanizer/skills/humanizer/SKILL.md)        | `4,788` |
| `humanizer`        | [`tests/edits.md`](humanizer/tests/edits.md)                              | `1,193` |
| `prototype`        | [`LOGIC.md`](prototype/LOGIC.md)                                          | `1,329` |
| `prototype`        | [`SKILL.md`](prototype/SKILL.md)                                          |   `577` |
| `prototype`        | [`UI.md`](prototype/UI.md)                                                | `1,575` |
| `show-me`          | [`SKILL.md`](show-me/SKILL.md)                                            |   `764` |
| `why`              | [`SKILL.md`](why/SKILL.md)                                                |    `89` |
