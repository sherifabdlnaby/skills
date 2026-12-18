<p align="center">
  <img src="assets/logo.svg" alt="A gold sheriff star" width="160" />
</p>

<h1 align="center">Skills</h1>

<p align="center"><em>Sherif's stack: the agent skills and hooks I use every day.</em></p>

<p align="center">
  <a href="https://skills.sh/sherifabdlnaby/skills"><img src="https://skills.sh/b/sherifabdlnaby/skills" alt="skills.sh" /></a>
  <a href="https://github.com/sherifabdlnaby/skills/actions/workflows/check.yml"><img src="https://img.shields.io/github/actions/workflow/status/sherifabdlnaby/skills/check.yml?branch=main&label=checks" alt="checks" /></a>
</p>

## Install

Install the skills combined as a plugin, or one at a time.

### <img src="https://cdn.simpleicons.org/claude" alt="" width="18" /> Claude Code

```bash
/plugin marketplace add sherifabdlnaby/skills
/plugin install sheriff@sherif-plugins   # or another plugin, see Plugins below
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

## Plugins

| Plugin          | You get                                                         |
| --------------- | --------------------------------------------------------------- |
| `sheriff`       | every skill below, and the hooks                                |
| `ai-disclosure` | only the [disclosure](skills/ai-disclosure/) skill and its hook |

## Skills

| Skill                                                                                                                                               | What it does                                                                                                                                                                                                                                                                                                                                                                            |
| --------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [coding](skills/coding/)                                                                                                                            | My rules for code, tests, comments, and docs. Loads itself before the agent writes any.                                                                                                                                                                                                                                                                                                 |
| [review](skills/review/)                                                                                                                            | Reviews a diff against `coding`, and runs `no-comments`, `no-docs`, `no-tests`, and `no-ui-slop` on it. `/review` on your work before a PR, `/review #123` on someone else's.                                                                                                                                                                                                           |
| [no-comments](skills/no-comments/), [no-docs](skills/no-docs/), [no-tests](skills/no-tests/), [no-ui-slop](skills/no-ui-slop/)                      | Cuts the comments, docs, or tests in a diff down to what earns its place, and clears its UI of common agent mistakes. `/no-comments`, `/no-docs`, `/no-tests`, `/no-ui-slop`.                                                                                                                                                                                                           |
| [git](skills/git/)                                                                                                                                  | My git and GitHub conventions: commits, branches, PRs, rebases, review replies. Loads itself.                                                                                                                                                                                                                                                                                           |
| [watch-pr](skills/variants/watch-pr/)<br>[watch-pr-ci](skills/variants/watch-pr-ci/) \| [watch-pr-comments](skills/variants/watch-pr-comments/)     | Watches a PR, fixes red CI, and answers review comments until it is green and quiet. `/watch-pr 123 1h`; the variants watch only CI or only reviews.                                                                                                                                                                                                                                    |
| [mise-fy](skills/mise-fy/)                                                                                                                          | Sets up a project's tools, tasks, and git hooks with mise. Loads itself on mise config changes; "mise-fy this project" converts a whole repo.                                                                                                                                                                                                                                           |
| [cicd-fy](skills/cicd-fy/)                                                                                                                          | Builds or audits CI/CD: checks, label-driven releases, signed artifacts. "cicd-fy this repo".                                                                                                                                                                                                                                                                                           |
| [skill-fy](skills/skill-fy/)                                                                                                                        | Writes and audits skills in my shape. Loads itself when the agent edits a skill; "skill-fy this skill" audits one.                                                                                                                                                                                                                                                                      |
| [afk](skills/afk/)<br>[afk-careful](skills/variants/afk-careful/) \| [afk-yolo](skills/variants/afk-yolo/) \| [afk-soon](skills/variants/afk-soon/) | Keeps the agent working while you are away, then sums up what it did and what waits on you. `/afk`; `careful` decides less, `yolo` more, `soon` asks first.                                                                                                                                                                                                                             |
| [ask-me](skills/ask-me/)                                                                                                                            | Makes the agent ask in rounds, through the question tool, with a recommended answer. Loads itself.                                                                                                                                                                                                                                                                                      |
| [stop-asking](skills/stop-asking/)                                                                                                                  | Pauses all questions, a grilling session too, until you say `resume`. `/stop-asking`.                                                                                                                                                                                                                                                                                                   |
| [fast-feedback-mode](skills/fast-feedback-mode/)                                                                                                    | Builds just enough of each change for you to try it; tests, docs, and commits wait. `/fast-feedback-mode`, then `finalize`.                                                                                                                                                                                                                                                             |
| [ui](skills/ui/)                                                                                                                                    | Design and frontend rules before and after UI work: text, keyboard and shortcuts, accessibility, states, layout. Loads itself; `/ui finish` reviews your UI changes. Draws on [Impeccable](https://github.com/pbakaus/impeccable), [ui-craft](https://github.com/educlopez/ui-craft), and Vercel's [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines). |
| [ai-disclosure](skills/ai-disclosure/)                                                                                                              | Adds a line to every GitHub post the agent makes as you, saying how much of it was you. Loads itself.                                                                                                                                                                                                                                                                                   |
| **Forked**                                                                                                                                          |                                                                                                                                                                                                                                                                                                                                                                                         |
| [grilling](skills/grilling/)<br>[grill-me](skills/grill-me/)                                                                                        | Interviews you until every decision in a plan is made. `/grill-me <plan>`. From [mattpocock/skills](https://github.com/mattpocock/skills).                                                                                                                                                                                                                                              |
| [recap](skills/recap/)                                                                                                                              | Catches you up on what changed since your last message, and what waits on you. `/recap`. From `ketchup` in [cursor/plugins](https://github.com/cursor/plugins).                                                                                                                                                                                                                         |
| [wait-what](skills/wait-what/)                                                                                                                      | Says the agent's last message again, plainer. `/wait-what`. From [mattpocock/skills](https://github.com/mattpocock/skills) and [cursor/plugins](https://github.com/cursor/plugins).                                                                                                                                                                                                     |
| **Vendored**                                                                                                                                        |                                                                                                                                                                                                                                                                                                                                                                                         |
| [all of them](skills/vendor/README.md)                                                                                                              | e.g. gh-stack, humanizer, domain-modeling, show-me, and the [comment-sicko](agents/vendor/comment-sicko.md) subagent                                                                                                                                                                                                                                                                    |

## Dependencies

Skills depend on each other: `review` runs `no-comments`, `no-docs`, and `no-tests`, and `watch-pr-ci` builds on `watch-pr`. Plugins are standalone and include all their dependencies.

## Contributing

See [CONTRIBUTING.md](.github/CONTRIBUTING.md).
