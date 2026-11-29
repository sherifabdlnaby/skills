<p align="center">
  <img src=".github/assets/logo.svg" alt="A gold sheriff star" width="160" />
</p>

<h1 align="center">Skills</h1>

<p align="center"><em>The agent skills, hooks, and subagent I use every day.</em></p>

<p align="center">
  <a href="https://skills.sh/sherifabdlnaby/skills"><img src="https://skills.sh/b/sherifabdlnaby/skills" alt="skills.sh" /></a>
  <a href="https://github.com/sherifabdlnaby/skills/actions/workflows/check.yml"><img src="https://github.com/sherifabdlnaby/skills/actions/workflows/check.yml/badge.svg" alt="Checks" /></a>
</p>

## Install

**The `sheriff` plugin gives the full experience** (its skills show as `sheriff:<name>`): every skill with the skills it calls, the hooks (the AI disclosure guard, the PR-body check, the `H1`
reminder, `--force` made safe, a backup before a rebase), and the comment-sicko subagent.

**Claude Code**

```bash
/plugin marketplace add sherifabdlnaby/skills
/plugin install sheriff@sherif-plugins
/plugin install ai-disclosure@sherif-plugins   # or only this one
```

**Cursor**

```bash
/plugin marketplace add sherifabdlnaby/skills
/plugin install sheriff
```

**Any agent that reads `SKILL.md`** gets the skills alone, with no hooks or subagent:

```bash
npx skills add sherifabdlnaby/skills              # all skills
npx skills add sherifabdlnaby/skills --skill git  # one skill
```

## Skills

Each line is a skill (then its variants) and how you use it.

1. [coding](skills/coding/) | Loads itself before any code, test, comment, or doc. My rules, each one firm, default, or loose.
2. [review](skills/review/) | `/review`, `/review strict`, `/review #123`: review your work before a PR, someone else's PR, or the comments on yours.
3. [no-comments](skills/no-comments/) | [no-docs](skills/no-docs/) | `/no-comments`, `/no-docs`: cut the comments or the docs in a diff down to what a reader needs.
4. [git](skills/git/) | [watch-pr](skills/variants/watch-pr/) | [watch-pr-ci](skills/variants/watch-pr-ci/) | [watch-pr-comments](skills/variants/watch-pr-comments/) | `git` loads itself for
   git and GitHub work. `/watch-pr 123 1h` keeps a PR moving until CI is green and the reviews are answered; the variants watch only CI or only reviews.
5. [mise-fy](skills/mise-fy/) | Loads itself when you change mise or hk config. "mise-fy this project" moves the dev setup to mise.
6. [cicd-fy](skills/cicd-fy/) | "Audit our CI/CD", "add a release pipeline": checks, label-driven releases, signed artifacts.
7. [skill-fy](skills/skill-fy/) | Loads itself when you write a skill. "Skill-fy this skill" audits one.
8. [afk](skills/afk/) | [afk-careful](skills/variants/afk-careful/) | [afk-yolo](skills/variants/afk-yolo/) | [afk-soon](skills/variants/afk-soon/) | `/afk` before you leave: the agent keeps
   going and leaves a summary. `careful` parks more, `yolo` decides more, `soon` asks its questions first.
9. [grilling](skills/grilling/) | [grill-me](skills/grill-me/) | `/grill-me <plan>`: an interview until every decision is made.
10. [ask-me](skills/ask-me/) | Loads itself before the agent asks you something: rounds of questions, in the harness's question tool.
11. [what-happened](skills/what-happened/) | `/what-happened`: what changed since your last message, and what waits on you.
12. [wait-what](skills/wait-what/) | `/wait-what`: the last message again, plainer.
13. [fast-feedback-mode](skills/fast-feedback-mode/) | `/fast-feedback-mode`: build and try fast; tests, docs, and commits wait until you say `finalize`.
14. [ai-disclosure](skills/ai-disclosure/) | Loads itself before the agent posts on GitHub as you: one line that says how much of the post was you.
15. [Vendored](skills/vendor/README.md) | Other people's skills I use daily (e.g. gh-stack, humanizer), and the [comment-sicko](agents/vendor/comment-sicko.md) subagent. Thanks to their authors.

[`skills/`](skills/README.md) lists what each skill costs in tokens.

## Some skills call others

Install the ones they need too, or install the plugin, which has them all.

- `review` uses `coding`, `no-comments`, `no-docs`, and `git` (for PRs). `coding` runs `no-comments`, `no-docs`, then `review` before a PR.
- `no-comments` and `no-docs` use `coding`.
- `watch-pr` uses `git` and `review`; `watch-pr-ci` and `watch-pr-comments` use `watch-pr`.
- `afk-careful`, `afk-yolo`, and `afk-soon` use `afk`. `grill-me` uses `grilling`.
- `git` uses `ai-disclosure`, and the vendored `gh-stack` for stacked PRs.

The `ai-disclosure` plugin ships only the disclosure skill and its hook.

## Contributing

Setup, commands, and releases are in [CONTRIBUTING.md](.github/CONTRIBUTING.md).
