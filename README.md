<p align="center">
  <img src=".github/assets/logo.svg" alt="A gold sheriff star" width="160" />
</p>

<h1 align="center">Skills</h1>

<p align="center"><em>Sherif's stack: the agent skills and hooks I use every day.</em></p>

<p align="center">
  <a href="https://skills.sh/sherifabdlnaby/skills"><img src="https://skills.sh/b/sherifabdlnaby/skills" alt="skills.sh" /></a>
  <a href="https://github.com/sherifabdlnaby/skills/actions/workflows/check.yml"><img src="https://github.com/sherifabdlnaby/skills/actions/workflows/check.yml/badge.svg" alt="Checks" /></a>
</p>

## Install

### <img src="https://cdn.simpleicons.org/claude" alt="" width="18" /> Claude Code

```bash
/plugin marketplace add sherifabdlnaby/skills
/plugin install sheriff@sherif-plugins
```

<details>
<summary><img src="https://cdn.simpleicons.org/cursor/black/white" alt="" width="16" /> Cursor</summary>

```bash
/plugin marketplace add sherifabdlnaby/skills
/plugin install sheriff
```

</details>

| Plugin          | You get                                                         |
| --------------- | --------------------------------------------------------------- |
| `sheriff`       | every skill below, and the hooks                                |
| `ai-disclosure` | only the [disclosure](skills/ai-disclosure/) skill and its hook |

Skills only, in any agent: `npx skills add sherifabdlnaby/skills`.

## Skills

| Skill                                                                                                                                         | Use                                                                                                                                   |
| --------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| [coding](skills/coding/)                                                                                                                      | Loads itself before any code or doc. My rules.                                                                                        |
| [review](skills/review/)                                                                                                                      | `/review` before a PR, `/review #123` on someone else's                                                                               |
| [no-comments](skills/no-comments/), [no-docs](skills/no-docs/)                                                                                | `/no-comments`, `/no-docs` on a diff                                                                                                  |
| [git](skills/git/)                                                                                                                            | Loads itself for git and GitHub work.                                                                                                 |
| [watch-pr](skills/variants/watch-pr/), [watch-pr-ci](skills/variants/watch-pr-ci/), [watch-pr-comments](skills/variants/watch-pr-comments/)   | `/watch-pr 123 1h` until CI is green and reviews are answered                                                                         |
| [mise-fy](skills/mise-fy/)                                                                                                                    | "mise-fy this project"                                                                                                                |
| [cicd-fy](skills/cicd-fy/)                                                                                                                    | "cicd-fy this repo", "audit our CI/CD"                                                                                                |
| [skill-fy](skills/skill-fy/)                                                                                                                  | "skill-fy this skill"                                                                                                                 |
| [afk](skills/afk/), [afk-careful](skills/variants/afk-careful/), [afk-yolo](skills/variants/afk-yolo/), [afk-soon](skills/variants/afk-soon/) | `/afk` before you leave                                                                                                               |
| [ask-me](skills/ask-me/)                                                                                                                      | Loads itself before the agent asks you something.                                                                                     |
| [fast-feedback-mode](skills/fast-feedback-mode/)                                                                                              | `/fast-feedback-mode`, then `finalize`                                                                                                |
| [ai-disclosure](skills/ai-disclosure/)                                                                                                        | Loads itself before the agent posts on GitHub as you.                                                                                 |
| **Forked**                                                                                                                                    |                                                                                                                                       |
| [grilling](skills/grilling/), [grill-me](skills/grill-me/)                                                                                    | `/grill-me <plan>`. From [mattpocock/skills](https://github.com/mattpocock/skills).                                                   |
| [what-happened](skills/what-happened/)                                                                                                        | `/what-happened`. From `ketchup` in [cursor/plugins](https://github.com/cursor/plugins).                                              |
| [wait-what](skills/wait-what/)                                                                                                                | `/wait-what`. From [mattpocock/skills](https://github.com/mattpocock/skills) and [cursor/plugins](https://github.com/cursor/plugins). |
| **Vendored**                                                                                                                                  |                                                                                                                                       |
| [all of them](skills/vendor/README.md)                                                                                                        | e.g. gh-stack, humanizer, domain-modeling, show-me, and the [comment-sicko](agents/vendor/comment-sicko.md) subagent                  |

## Dependencies

The plugin has them all. Installing one skill alone, add what it needs:

- `coding` runs `no-comments`, `no-docs`, then `review` before a PR.
- `review` needs `coding`, `no-comments`, `no-docs`, and `git`.
- `no-comments` and `no-docs` need `coding`.
- `watch-pr` needs `git` and `review`; its variants need `watch-pr`.
- The `afk` variants need `afk`. `grill-me` needs `grilling`.

## Contributing

See [CONTRIBUTING.md](.github/CONTRIBUTING.md).
