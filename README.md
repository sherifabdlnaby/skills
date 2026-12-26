<p align="center">
  <img src="assets/logo.svg" alt="A gold sheriff star" width="160" />
</p>

<h1 align="center">Skills</h1>

<p align="center"><em>Agent skills and hooks for Claude Code, Cursor, Codex, and Antigravity: coding and UI standards, diff reviews, annotated PR captures, AI disclosure, and session commands.</em></p>

<p align="center">
  <a href="https://skills.sh/sherifabdlnaby/skills"><img src="https://skills.sh/b/sherifabdlnaby/skills" alt="skills.sh" /></a>
  <a href="https://github.com/sherifabdlnaby/skills/actions/workflows/check.yml"><img src="https://img.shields.io/github/actions/workflow/status/sherifabdlnaby/skills/check.yml?branch=main&label=checks" alt="checks" /></a>
</p>

## Install

Install the `sheriff` plugin for every skill and hook below. Install `ai-disclosure` instead for only [ai-disclosure](skills/ai-disclosure/README.md) and its GitHub post hook.

### <img src="https://cdn.simpleicons.org/claude" alt="" width="18" /> Claude Code

```bash
/plugin marketplace add sherifabdlnaby/skills
/plugin install sheriff@sherif-plugins   # or ai-disclosure@sherif-plugins
```

<details>
<summary><img src="https://cdn.simpleicons.org/cursor/black/white" alt="" width="16" /> Cursor</summary>

```bash
/plugin marketplace add sherifabdlnaby/skills
/plugin install sheriff
```

</details>

<details>
<summary><img src="https://unpkg.com/@lobehub/icons-static-svg@1.106.0/icons/codex-color.svg" alt="" width="16" height="16" /> Codex</summary>

```bash
codex plugin marketplace add sherifabdlnaby/skills
```

Then install `sheriff` from the plugin list in Codex.

</details>

<details>
<summary><img src="https://unpkg.com/@lobehub/icons-static-svg@1.106.0/icons/antigravity-color.svg" alt="" width="16" height="16" /> Antigravity</summary>

```bash
agy plugin install https://github.com/sherifabdlnaby/skills
```

</details>

<details>
<summary>One skill at a time, in any agent</summary>

```bash
npx skills add sherifabdlnaby/skills --skill git
```

</details>

---

## Skills

Open any skill for its full README (or `SKILL.md` for vendored skills). The `SKILL.md` column shows entry prompt tokens; see [skills/](skills/README.md) for full counts across every file.

<sup>†</sup> Forked and modified (see [Credits](#credits)). <sup>*</sup> Vendored from upstream (see [skills/vendor/](skills/vendor/README.md)).

### Engineering Taste, Craft, and AI/DevEx

| Skill                                   | When to use it                                                                                                            | `SKILL.md` |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ---------: |
| [`coding`](skills/coding/README.md)     | Automatic during code, test, comment, and doc edits. Keeps diffs small, tests behavior, and cuts comment noise.           |    `2,675` |
| [`ui`](skills/ui/README.md)             | Automatic for frontend work, or run `/ui finish` or `/ui audit`. Enforces keyboard, state, data, copy, and layout checks. |    `2,035` |
| [`git`](skills/git/README.md)           | Automatic for git and GitHub work. Keeps commits clean, opens draft PRs, rebases safely, and handles review threads.      |    `2,090` |
| [`mise-fy`](skills/mise-fy/README.md)   | Say "mise-fy this project" to set up or audit pinned tools, tasks, git hooks, `.env` layers, and local services.          |    `2,371` |
| [`cicd-fy`](skills/cicd-fy/README.md)   | Say "cicd-fy this repo" to build or audit locked-down CI checks, label-driven releases, and signed artifacts.             |    `1,875` |
| [`skill-fy`](skills/skill-fy/README.md) | Automatic when editing a skill, or say "skill-fy this skill" to write, audit, and evaluate one.                           |    `2,276` |

### Review and Anti-Slop

| Skill                                         | When to use it                                                                                                               | `SKILL.md` |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ---------: |
| [`review`](skills/review/README.md)           | Run `/review` on your branch or `/review #123` on a PR. Fixes your work, drafts reviews for others, and answers PR comments. |    `2,567` |
| [`no-comments`](skills/no-comments/README.md) | Automatic when writing comments, or run `/no-comments` to strip needless comments from a diff.                               |      `798` |
| [`no-docs`](skills/no-docs/README.md)         | Automatic when writing docs, or run `/no-docs` to trim fluff, history, and stale text from a diff.                           |    `1,078` |
| [`no-tests`](skills/no-tests/README.md)       | Automatic when writing tests, or run `/no-tests` to remove tests that do not catch real breaks.                              |    `1,391` |
| [`no-ui-slop`](skills/no-ui-slop/README.md)   | Run `/no-ui-slop` to clean common AI UI mistakes, copy tells, and generated-looking layouts from a diff.                     |      `396` |

### Presenting Changes for Review

| Skill                                             | When to use it                                                                                                  | `SKILL.md` |
| ------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ---------: |
| [`capture`](skills/capture/README.md)             | Ask for a screenshot or clip, or run `/capture`. Makes annotated before/after images, callouts, and flow clips. |    `3,600` |
| [`ai-disclosure`](skills/ai-disclosure/README.md) | Automatic on GitHub posts. Adds one line to every PR, issue, and comment stating how much was human vs. AI.     |    `1,543` |

### Commands and Interactions

| Skill                                                       | When to use it                                                                                                | `SKILL.md` |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- | ---------: |
| [`afk`](skills/afk/README.md)                               | Run `/afk` before stepping away. Keeps the agent working within safe bounds and summarizes what waits on you. |      `527` |
| [`ask-me`](skills/ask-me/README.md)<sup>†</sup>             | Automatic when the agent has questions, or say "grill me" to pressure-test a plan in structured rounds.       |      `655` |
| [`fast-feedback-mode`](skills/fast-feedback-mode/README.md) | Run `/fast-feedback-mode` to try each change right away while tests, docs, and commits wait for `finalize`.   |      `433` |
| [`recap`](skills/recap/README.md)<sup>†</sup>               | Run `/recap` after returning to a busy chat to see what changed and which decisions wait on you.              |      `490` |
| [`stop-asking`](skills/stop-asking/README.md)               | Run `/stop-asking` to pause all questions and grilling until you say `resume`.                                |      `223` |
| [`wait-what`](skills/wait-what/README.md)<sup>†</sup>       | Run `/wait-what` when a reply is unclear to get the same point shorter and plainer.                           |      `186` |

#### Vendored

| Skill                                                   | `SKILL.md` |
| ------------------------------------------------------- | ---------: |
| [`show-me`](skills/vendor/show-me/SKILL.md)<sup>*</sup> |      `764` |

### Utilities and Miscellaneous

| Skill                                   | When to use it                                                                                                           | `SKILL.md` |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ---------: |
| [`watch-pr`](skills/watch-pr/README.md) | Run `/watch-pr` to monitor a PR in the background, fix failing CI, and answer routine review comments until it is green. |      `454` |

#### Vendored

| Skill                                                                     | `SKILL.md` |
| ------------------------------------------------------------------------- | ---------: |
| [`ast-grep`](skills/vendor/ast-grep/SKILL.md)<sup>*</sup>                 |    `3,994` |
| [`ast-grep-outline`](skills/vendor/ast-grep-outline/SKILL.md)<sup>*</sup> |      `968` |
| [`domain-modeling`](skills/vendor/domain-modeling/SKILL.md)<sup>*</sup>   |      `867` |
| [`gh-pr-artifact`](skills/vendor/gh-pr-artifact/SKILL.md)<sup>*</sup>     |    `3,485` |
| [`gh-stack`](skills/vendor/gh-stack/SKILL.md)<sup>*</sup>                 |    `2,282` |
| [`humanizer`](skills/vendor/humanizer/SKILL.md)<sup>*</sup>               |    `4,736` |

## Credits

Each skill's README names its upstream sources.

- **Distilled**: written from scratch around ideas from other projects ([coding](skills/coding/README.md), [no-comments](skills/no-comments/README.md), [no-docs](skills/no-docs/README.md),
  [no-tests](skills/no-tests/README.md), [ui](skills/ui/README.md)).
- **Forked and modified (<sup>†</sup>)**: adapted from upstream skills ([ask-me](skills/ask-me/README.md) from [mattpocock/skills](https://github.com/mattpocock/skills),
  [recap](skills/recap/README.md) from [cursor/plugins](https://github.com/cursor/plugins), [wait-what](skills/wait-what/README.md) from both).
- **Vendored (<sup>*</sup>)**: upstream skills bundled as is; see [skills/vendor/](skills/vendor/README.md) for sources and any loading changes.

## Contributing

See [CONTRIBUTING.md](.github/CONTRIBUTING.md).
