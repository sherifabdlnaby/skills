# AGENTS.md

Agent skills written by hand (`skills/`), other people's skills (`skills/vendor/`), hooks (`hooks/`), and the plugin manifests that ship them. [**mise**](https://mise.jdx.dev) pins the tools,
exposes the tasks, and wires the git hooks; `mise.toml` is the source of truth.
The terms the skills share (e.g. human-review-ready, slop) are in [`GLOSSARY.md`](GLOSSARY.md).

## Every change

- **Set up** once, and again in each new worktree: `mise run setup`. `mise run dev` and the shell hook say when the setup is out of date.
- **Work through mise.** `mise tasks` lists every task, `mise run <task> --help` its flags. A missing tool or script becomes a mise tool or task, so local runs, hooks, and CI stay in sync.
- **Finish** with `mise run check --fix`, then `mise run check`. A failure names its fix. `mise run test` runs the tests.
- **Leave the versions and the token tables out of your change.** The release workflow writes both on `main` ([Plugins and releases](#plugins-and-releases)).
- **Hooks** ([hk](https://hk.jdx.dev)): a commit runs the commit gates on staged files, a push runs every gate on the whole branch (`mise run check --pr`, as CI does) and `mise run test --pr`, which
  skips the slow capture tests when the branch changed nothing they read. `main` and the daily sweep run every test. Fix a failing step; `git commit --no-verify` is for a WIP commit the user asked
  for. The hooks live in git config (`hook.<name>.command`), so an empty `.git/hooks/` is normal.
- **Machine-owned files** change through their command, also when they conflict in a rebase:

  | Files                                                                                                                   | Command                                                                                  |
  | ----------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
  | `skills/README.md`, `skills/vendor/README.md`, and the `SKILL.md` token shields in `README.md` and `skills/*/README.md` | the release workflow; `mise run tokens --fix` and `mise run skills:sync` also write them |
  | `skills/vendor/`, `skills-lock.json`                                                                                    | the `skills:*` tasks, see [Vendored skills](#vendored-skills)                            |
  | `mise.lock`                                                                                                             | `mise lock`, after any `[tools]` change                                                  |

## Skills of ours

A skill is a folder with a `SKILL.md` that the `skills` list of a plugin manifest ships; one under a `vendor/` folder is not ours. Add a new skills folder in the manifests only:
`mise run skills:check` and `mise run tokens` follow them, and the check names what is missing when you add, remove, or rename a skill.

- **Plugins stand alone, skills may depend on each other.** A plugin ships everything its skills need and depends on no other plugin. Skills inside a plugin may depend on each other
  (e.g. `watch-pr` runs on top of `git`). Users can also install one skill on its own, so a skill that needs another names it where the agent reads it, and its README says so too.
- **Skills reach each other by name, never by file path.** A file the agent reads (`SKILL.md`, `references/`) links only to files inside its own skill folder; a path into another skill
  breaks when that skill is installed alone. To use another skill, name it so the agent loads it, which means the target must be model-invocable. To name a section too, write
  ``the **<skill>** skill, under <Heading>.`` with one exact heading of its `SKILL.md`: `mise run skills:check` finds only that wording. A README is for humans and may link anywhere.
- **Five skill groups**, defined in [`GLOSSARY.md`](GLOSSARY.md). Every skill belongs to one group in the root `README.md`.
- **Pick how hard a skill tries to load**, and write its description for that:
  - **By itself**, when the work goes wrong without it (`git`, `coding`): the description names the work, small cases too.
  - **On the user's words**, so that "review this skill" works as well as the slash command: what it does in a few words, plus `Load when the user says "<phrase>"` with the short ways they say it.
    It does not push to load at other times. This fits most **Commands and Interactions** skills, and any skill that is only needed on request or when another skill loads it (`no-ui-slop`).
  - **Typed only** (`disable-model-invocation: true`): one neutral line. Only for a command that no skill loads and that must not start from plain words.
- **`README.md` beside each `SKILL.md`**, for humans who decide whether and how to use the skill: trigger and `SKILL.md` token shields right under the title, how to use it (the command, or
  when it loads itself), what you get, and what it needs, in a few lines. Detail stays in `SKILL.md`; no prompt text, and `mise run tokens --fix` keeps the token shield current. It links to
  `SKILL.md` (the canonical agent instructions) and up to the nearest folder above it that holds a `README.md`.
- **The root `README.md`** lists each skill by hand in its group, linking to each skill's `README.md` (or `SKILL.md` for vendored skills), while `mise run tokens --fix` keeps its `SKILL.md` token
  column current.
- **Versions line.** A skill that teaches third-party tools (e.g. mise-fy) says in `SKILL.md` which release of each tool it was checked against, and when. Update the line only when a
  change comes from reading newer release notes.

## Evals

`evals/` holds one folder per case for `claude plugin eval`: `prompt.md` (what a user types, never the skill's name), `setup.sh` (builds the small workspace), and one grader per behavior in
`graders/`. The method is in the **skill-fy** skill.

- **Before you try to raise a skill's score, measure the skill on `main`.** At 0.90 or above, the cases are too easy to show a gain, so run no candidate against them. Make the eval harder until
  the score falls below 0.90: add corner cases, and cases where two rules of the skill contradict each other. When the score stays at 0.90 or above on harder cases, report the skill as saturated
  and stop. This does not hold for a trim, which needs passing cases to prove that a cut is safe.
- **Run:** `claude plugin eval . --scaffold --allow-tools Write Edit --trust-plugin --no-publish`, with `--case <glob>`, `--tag <tag>`, `--runs <n>` or `--model <model>` to narrow it. Each
  run is a real model call: say what a large run costs before you start it, and cap it with `--max-cost-usd`.
- **`--ablation none`** runs only the arm with the plugin and scores every grader. Use it to measure whether a skill loads (`tool_used` on `Skill`) and which page it opens (`tool_used` on
  `Read`).
- Results go to `evals/results/`, which git ignores.
- **The cases that make a picture** (`capture`) run with `evals/capture-use/run.py --model <model> -o <runs.jsonl>`, because the eval sandbox has no browser and no uv cache. It runs agents on your
  machine without that sandbox, gives Claude models Chrome DevTools MCP as their browser, and reports time, turns, picture tokens and custom drawing code. `--hard` runs the requests on an app behind a
  dev server, and a second model judges each finished picture. `--arm with --arm without` compares agents with and without the skill, `--browser playwright` gives them another browser, and
  `--model cursor:auto` runs Cursor in its sandbox. It reuses the runs whose skill, case and model did not change (`--fresh` does not).
- **After a change to the `capture` script**, run `evals/capture-use/replay.py` first. It repeats the commands that agents wrote in earlier runs, on the screenshots that they took, without a model and
  without a browser, and names each one that worked before and fails now. It needs earlier runs on your machine.
- **`evals/capture-use/look.py`** plants mistakes in pictures, and checks that agents find them in the small `look` picture as in the full one.
- **`evals/capture-use/locate.py`** checks that agents read the place of a thing as well from the small `look` picture as from the screenshot itself.

## Vendored skills

| Intent                  | Command                                                                                         |
| ----------------------- | ----------------------------------------------------------------------------------------------- |
| see what a repo carries | `npx skills add <owner>/<repo> -l`                                                              |
| add                     | `npx skills add <owner>/<repo> -s <skill> -y` (one `-s` per skill), then `mise run skills:sync` |
| update one, or all      | `mise run skills:update [skill…]`                                                               |
| remove                  | `mise run skills:remove <skill>…`                                                               |
| rebuild from the lock   | `mise run skills:sync`                                                                          |

- **Remove through the task only.** A bare `npx skills remove` also deletes a skill of ours that has the same name.
- **A sync replaces `skills/vendor/` wholesale**, so a hand edit does not survive. A skill you want to own moves to `skills/` as ours.
- **Frontmatter overrides** go in `skills-overrides.json` (e.g. make a manual-only skill loadable, or give it a neutral description); `mise run skills:sync` applies them after
  every fetch, and a commit gate checks them. A `null` value removes a key. Only frontmatter changes this way: the skill text stays upstream's.
- **Every sync is an upgrade.** The lock names a source, not a version, so a sync fetches upstream's default branch: read `git diff skills/vendor` before you commit.
- Linters skip `**/vendor/**`. Vendored skills get no README from us; `skills/vendor/README.md` is a generated index.

## Plugins and releases

| Plugin          | Root      | Ships                                        | Manifests                                                                                                          |
| --------------- | --------- | -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `sheriff`       | `./`      | every skill, vendored included, and `hooks/` | `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`, `.antigravity-plugin/plugin.json`                      |
| `ai-disclosure` | `skills/` | `skills/ai-disclosure/` only                 | `skills/.claude-plugin/plugin.json`, `skills/.cursor-plugin/plugin.json`, `skills/.antigravity-plugin/plugin.json` |

- **Every plugin has the same version**, in each of its manifests. Harnesses install from `main` and refresh an installed plugin when that string changes. Do not edit a `version` by hand:
  the next release overwrites it.
- **A release cuts itself.** A merge to `main` that changes anything a plugin ships makes the release workflow commit the next version and the token tables to `main`, tag the commit, and
  publish one release for every plugin. The PR's label picks the size: none is a patch, `release:minor` or `release:major` raises it, `release:skip` holds the change back for the next release. The
  header of `.github/workflows/release.yml` is the contract.
- **The release workflow holds a key that can push to `main`.** Its job `release` installs nothing and runs no third-party tool. Keep it so: work that needs a tool goes in the job `prepare`.
- **Marketplaces** (`.claude-plugin/`, `.cursor-plugin/`, Codex's `.agents/plugins/`) list every plugin. A plugin carries only what sits inside its own folder, and Cursor and Antigravity need a
  plugin's `skills` as a list. Antigravity loads native plugin hooks from `hooks.json` at the plugin root (`hooks.json`, `skills/hooks.json`).

What enforces each rule. When a correction repeats, move its rule from "nothing" to a check in the same change:

| Rule                                                                                         | Enforced by                                                                                     |
| -------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| every manifest of every plugin holds the same version                                        | the release workflow, which writes all of them                                                  |
| a change to shipped content raises the version                                               | the release workflow, after the merge                                                           |
| every marketplace lists the same plugins, each with its manifests                            | `mise run skills:check` (commit gate, CI)                                                       |
| every shipped skill (own and vendored) is listed in `README.md`, and removed skills are gone | `mise run skills:check` (commit gate, CI)                                                       |
| a relative link and its `#anchor` resolve, in every file of ours                             | `lychee` step, on the whole tree and `.github/`, no other dot folder (commit and push gate, CI) |
| a section of another skill named in prose exists                                             | `mise run skills:check` (commit and push gate, CI)                                              |

## Tooling

Edit the config, then run `mise run check`.

| What                                                    | Where                                                                                                             |
| ------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| tools, tasks, env, settings, hooks                      | `mise.toml`; file tasks in `.config/mise/tasks/`, with `shared.toml`, the tasks every repo shares: do not edit it |
| lint and format steps (commit, push, `check` pipelines) | `.config/hk.pkl`                                                                                                  |
| a linter's own config                                   | `.config/`, wired from `.config/hk.pkl` when the tool does not find it there                                      |

Configured in the repo settings, outside the tree, so scaffold no replacement: CodeQL default setup, Dependabot alerts and security updates, secret scanning with push protection, and a
`main` ruleset that requires the `check` job.
