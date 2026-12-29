# Skills

What each skill costs an agent's context window. The [project README](../README.md) says what each one does.

<p>
  <img src="https://img.shields.io/badge/All%20SKILL.md-49%2C216%20tokens-2f80ed?style=flat-square" alt="All SKILL.md: 49,216 tokens" />
  <img src="https://img.shields.io/badge/All%20Markdown-162%2C044%20tokens-2ea44f?style=flat-square" alt="All Markdown: 162,044 tokens" />
</p>

Token estimates use tiktoken's `o200k_base` encoding. `SKILL.md` is the entry prompt; the total adds every
other Markdown file an agent can go on to read. Scripts, assets and config ship with a skill but are run rather
than read, so they are left out.

| Skill                                       | SKILL.md |    Total |
| ------------------------------------------- | -------: | -------: |
| [`afk`](afk/)                               |    `527` |    `665` |
| [`ai-disclosure`](ai-disclosure/)           |  `1,543` |  `1,543` |
| [`ask-me`](ask-me/)                         |    `827` |    `827` |
| [`baseline`](baseline/)                     |    `824` |    `824` |
| [`capture`](capture/)                       |  `4,533` |  `8,091` |
| [`cicd-fy`](cicd-fy/)                       |  `1,875` | `17,476` |
| [`coding`](coding/)                         |  `2,892` |  `2,892` |
| [`fast-feedback-mode`](fast-feedback-mode/) |    `433` |    `433` |
| [`git`](git/)                               |  `2,090` |  `7,133` |
| [`interactive-picker`](interactive-picker/) |    `766` |    `766` |
| [`mise-fy`](mise-fy/)                       |  `2,398` | `47,501` |
| [`no-comments`](no-comments/)               |    `798` |    `798` |
| [`no-docs`](no-docs/)                       |  `1,078` |  `1,078` |
| [`no-tests`](no-tests/)                     |  `1,391` |  `1,391` |
| [`no-ui-slop`](no-ui-slop/)                 |    `396` |    `396` |
| [`pack-it`](pack-it/)                       |    `547` |    `547` |
| [`recap`](recap/)                           |    `673` |    `673` |
| [`review`](review/)                         |  `2,567` |  `4,655` |
| [`ship-it`](ship-it/)                       |    `323` |    `323` |
| [`skill-fy`](skill-fy/)                     |  `2,276` |  `5,108` |
| [`so-far`](so-far/)                         |    `368` |    `368` |
| [`stop-asking`](stop-asking/)               |    `223` |    `223` |
| [`ui`](ui/)                                 |  `2,035` | `21,263` |
| [`wait-what`](wait-what/)                   |    `186` |    `186` |
| [`watch-pr`](watch-pr/)                     |    `454` |    `454` |
| [`vendor/`](vendor/README.md) (8 skills)    | `17,193` | `36,430` |

### Files

| Skill                | File                                                                                               |  Tokens |
| -------------------- | -------------------------------------------------------------------------------------------------- | ------: |
| `afk`                | [`SKILL.md`](afk/SKILL.md)                                                                         |   `527` |
| `afk`                | [`references/soon.md`](afk/references/soon.md)                                                     |   `138` |
| `ai-disclosure`      | [`SKILL.md`](ai-disclosure/SKILL.md)                                                               | `1,543` |
| `ask-me`             | [`SKILL.md`](ask-me/SKILL.md)                                                                      |   `827` |
| `baseline`           | [`SKILL.md`](baseline/SKILL.md)                                                                    |   `824` |
| `capture`            | [`SKILL.md`](capture/SKILL.md)                                                                     | `4,533` |
| `capture`            | [`references/blocks.md`](capture/references/blocks.md)                                             | `1,133` |
| `capture`            | [`references/custom.md`](capture/references/custom.md)                                             |   `615` |
| `capture`            | [`references/film.md`](capture/references/film.md)                                                 | `1,286` |
| `capture`            | [`references/shell.md`](capture/references/shell.md)                                               |   `524` |
| `cicd-fy`            | [`SKILL.md`](cicd-fy/SKILL.md)                                                                     | `1,875` |
| `cicd-fy`            | [`assets/CONTRIBUTING.md`](cicd-fy/assets/CONTRIBUTING.md)                                         |   `393` |
| `cicd-fy`            | [`references/artifacts/docker.md`](cicd-fy/references/artifacts/docker.md)                         | `1,192` |
| `cicd-fy`            | [`references/artifacts/go.md`](cicd-fy/references/artifacts/go.md)                                 |   `987` |
| `cicd-fy`            | [`references/artifacts/packaged.md`](cicd-fy/references/artifacts/packaged.md)                     |   `619` |
| `cicd-fy`            | [`references/checks.md`](cicd-fy/references/checks.md)                                             |   `795` |
| `cicd-fy`            | [`references/cicd-fy.md`](cicd-fy/references/cicd-fy.md)                                           | `2,503` |
| `cicd-fy`            | [`references/community.md`](cicd-fy/references/community.md)                                       | `1,077` |
| `cicd-fy`            | [`references/docs.md`](cicd-fy/references/docs.md)                                                 |   `828` |
| `cicd-fy`            | [`references/hygiene.md`](cicd-fy/references/hygiene.md)                                           | `1,836` |
| `cicd-fy`            | [`references/platforms/github.md`](cicd-fy/references/platforms/github.md)                         | `2,028` |
| `cicd-fy`            | [`references/publish.md`](cicd-fy/references/publish.md)                                           |   `660` |
| `cicd-fy`            | [`references/releases.md`](cicd-fy/references/releases.md)                                         | `1,299` |
| `cicd-fy`            | [`references/security.md`](cicd-fy/references/security.md)                                         | `1,384` |
| `coding`             | [`SKILL.md`](coding/SKILL.md)                                                                      | `2,892` |
| `fast-feedback-mode` | [`SKILL.md`](fast-feedback-mode/SKILL.md)                                                          |   `433` |
| `git`                | [`SKILL.md`](git/SKILL.md)                                                                         | `2,090` |
| `git`                | [`references/pr.md`](git/references/pr.md)                                                         | `2,865` |
| `git`                | [`references/review-responses.md`](git/references/review-responses.md)                             |   `283` |
| `git`                | [`references/stacks.md`](git/references/stacks.md)                                                 |   `566` |
| `git`                | [`references/watch-flags.md`](git/references/watch-flags.md)                                       |   `624` |
| `git`                | [`references/watch.md`](git/references/watch.md)                                                   |   `705` |
| `interactive-picker` | [`SKILL.md`](interactive-picker/SKILL.md)                                                          |   `766` |
| `mise-fy`            | [`SKILL.md`](mise-fy/SKILL.md)                                                                     | `2,398` |
| `mise-fy`            | [`assets/AGENTS.md`](mise-fy/assets/AGENTS.md)                                                     | `1,484` |
| `mise-fy`            | [`assets/README.md`](mise-fy/assets/README.md)                                                     | `1,674` |
| `mise-fy`            | [`references/ci/github.md`](mise-fy/references/ci/github.md)                                       | `1,636` |
| `mise-fy`            | [`references/ci.md`](mise-fy/references/ci.md)                                                     | `1,791` |
| `mise-fy`            | [`references/dev/compose.md`](mise-fy/references/dev/compose.md)                                   | `1,617` |
| `mise-fy`            | [`references/dev/connect-containers.md`](mise-fy/references/dev/connect-containers.md)             | `1,964` |
| `mise-fy`            | [`references/dev/connect.md`](mise-fy/references/dev/connect.md)                                   | `2,710` |
| `mise-fy`            | [`references/dev/trouble.md`](mise-fy/references/dev/trouble.md)                                   | `1,410` |
| `mise-fy`            | [`references/dev/upstream.md`](mise-fy/references/dev/upstream.md)                                 |   `317` |
| `mise-fy`            | [`references/dev.md`](mise-fy/references/dev.md)                                                   | `5,602` |
| `mise-fy`            | [`references/docs.md`](mise-fy/references/docs.md)                                                 | `1,292` |
| `mise-fy`            | [`references/env-and-secrets.md`](mise-fy/references/env-and-secrets.md)                           | `3,960` |
| `mise-fy`            | [`references/env.md`](mise-fy/references/env.md)                                                   |   `478` |
| `mise-fy`            | [`references/hk.md`](mise-fy/references/hk.md)                                                     | `2,395` |
| `mise-fy`            | [`references/hooks.md`](mise-fy/references/hooks.md)                                               |   `265` |
| `mise-fy`            | [`references/install.md`](mise-fy/references/install.md)                                           |   `258` |
| `mise-fy`            | [`references/linters.md`](mise-fy/references/linters.md)                                           | `3,086` |
| `mise-fy`            | [`references/mise-fy.md`](mise-fy/references/mise-fy.md)                                           | `2,751` |
| `mise-fy`            | [`references/reference-setup-and-patterns.md`](mise-fy/references/reference-setup-and-patterns.md) | `3,719` |
| `mise-fy`            | [`references/runtimes/node.md`](mise-fy/references/runtimes/node.md)                               |   `334` |
| `mise-fy`            | [`references/tasks.md`](mise-fy/references/tasks.md)                                               | `1,708` |
| `mise-fy`            | [`references/tests.md`](mise-fy/references/tests.md)                                               | `2,703` |
| `mise-fy`            | [`references/tools.md`](mise-fy/references/tools.md)                                               | `1,949` |
| `no-comments`        | [`SKILL.md`](no-comments/SKILL.md)                                                                 |   `798` |
| `no-docs`            | [`SKILL.md`](no-docs/SKILL.md)                                                                     | `1,078` |
| `no-tests`           | [`SKILL.md`](no-tests/SKILL.md)                                                                    | `1,391` |
| `no-ui-slop`         | [`SKILL.md`](no-ui-slop/SKILL.md)                                                                  |   `396` |
| `pack-it`            | [`SKILL.md`](pack-it/SKILL.md)                                                                     |   `547` |
| `recap`              | [`SKILL.md`](recap/SKILL.md)                                                                       |   `673` |
| `review`             | [`SKILL.md`](review/SKILL.md)                                                                      | `2,567` |
| `review`             | [`references/others-pr.md`](review/references/others-pr.md)                                        |   `851` |
| `review`             | [`references/own-work.md`](review/references/own-work.md)                                          |   `649` |
| `review`             | [`references/replies.md`](review/references/replies.md)                                            |   `588` |
| `ship-it`            | [`SKILL.md`](ship-it/SKILL.md)                                                                     |   `323` |
| `skill-fy`           | [`SKILL.md`](skill-fy/SKILL.md)                                                                    | `2,276` |
| `skill-fy`           | [`assets/SKILL-skeleton.md`](skill-fy/assets/SKILL-skeleton.md)                                    |   `348` |
| `skill-fy`           | [`references/evals.md`](skill-fy/references/evals.md)                                              | `1,132` |
| `skill-fy`           | [`references/scaffold.md`](skill-fy/references/scaffold.md)                                        |   `742` |
| `skill-fy`           | [`references/skill-fy.md`](skill-fy/references/skill-fy.md)                                        |   `610` |
| `so-far`             | [`SKILL.md`](so-far/SKILL.md)                                                                      |   `368` |
| `stop-asking`        | [`SKILL.md`](stop-asking/SKILL.md)                                                                 |   `223` |
| `ui`                 | [`SKILL.md`](ui/SKILL.md)                                                                          | `2,035` |
| `ui`                 | [`references/accessibility.md`](ui/references/accessibility.md)                                    | `1,219` |
| `ui`                 | [`references/audit.md`](ui/references/audit.md)                                                    | `1,688` |
| `ui`                 | [`references/copy.md`](ui/references/copy.md)                                                      | `2,676` |
| `ui`                 | [`references/data.md`](ui/references/data.md)                                                      | `2,312` |
| `ui`                 | [`references/frontend.md`](ui/references/frontend.md)                                              |   `797` |
| `ui`                 | [`references/keyboard.md`](ui/references/keyboard.md)                                              | `1,668` |
| `ui`                 | [`references/motion.md`](ui/references/motion.md)                                                  | `2,255` |
| `ui`                 | [`references/states.md`](ui/references/states.md)                                                  | `2,348` |
| `ui`                 | [`references/visual.md`](ui/references/visual.md)                                                  | `2,413` |
| `ui`                 | [`references/widgets.md`](ui/references/widgets.md)                                                | `1,852` |
| `wait-what`          | [`SKILL.md`](wait-what/SKILL.md)                                                                   |   `186` |
| `watch-pr`           | [`SKILL.md`](watch-pr/SKILL.md)                                                                    |   `454` |
