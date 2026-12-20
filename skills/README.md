# Skills

What each skill costs an agent's context window. The [project README](../README.md) says what each one does.

<p>
  <img src="https://img.shields.io/badge/All%20SKILL.md-39%2C934%20tokens-2f80ed?style=flat-square" alt="All SKILL.md: 39,934 tokens" />
  <img src="https://img.shields.io/badge/All%20Markdown-126%2C479%20tokens-2ea44f?style=flat-square" alt="All Markdown: 126,479 tokens" />
</p>

Token estimates use tiktoken's `o200k_base` encoding. `SKILL.md` is the entry prompt; the total adds every
other Markdown file an agent can go on to read. Scripts, assets and config ship with a skill but are run rather
than read, so they are left out.

| Skill                                                       | SKILL.md |    Total |
| ----------------------------------------------------------- | -------: | -------: |
| [`afk`](afk/)                                               |    `313` |    `313` |
| [`ai-disclosure`](ai-disclosure/)                           |  `1,156` |  `1,156` |
| [`ask-me`](ask-me/)                                         |    `437` |    `437` |
| [`cicd-fy`](cicd-fy/)                                       |  `1,800` | `16,157` |
| [`coding`](coding/)                                         |  `2,067` |  `3,604` |
| [`fast-feedback-mode`](fast-feedback-mode/)                 |    `433` |    `433` |
| [`git`](git/)                                               |  `2,017` |  `6,081` |
| [`grill-me`](grill-me/)                                     |     `61` |     `61` |
| [`grilling`](grilling/)                                     |    `677` |    `677` |
| [`mise-fy`](mise-fy/)                                       |  `1,559` | `32,510` |
| [`no-comments`](no-comments/)                               |    `530` |    `530` |
| [`no-docs`](no-docs/)                                       |    `910` |    `910` |
| [`no-tests`](no-tests/)                                     |  `1,289` |  `1,289` |
| [`no-ui-slop`](no-ui-slop/)                                 |    `355` |    `355` |
| [`recap`](recap/)                                           |  `1,093` |  `1,093` |
| [`review`](review/)                                         |  `2,193` |  `3,888` |
| [`skill-fy`](skill-fy/)                                     |  `2,276` |  `5,108` |
| [`stop-asking`](stop-asking/)                               |    `228` |    `228` |
| [`ui`](ui/)                                                 |  `1,178` |  `7,453` |
| [`variants/afk-careful`](variants/afk-careful/)             |     `97` |     `97` |
| [`variants/afk-soon`](variants/afk-soon/)                   |    `152` |    `152` |
| [`variants/afk-yolo`](variants/afk-yolo/)                   |    `110` |    `110` |
| [`variants/watch-pr`](variants/watch-pr/)                   |    `610` |    `610` |
| [`variants/watch-pr-ci`](variants/watch-pr-ci/)             |    `256` |    `256` |
| [`variants/watch-pr-comments`](variants/watch-pr-comments/) |    `251` |    `251` |
| [`wait-what`](wait-what/)                                   |    `185` |    `185` |
| [`vendor/`](vendor/README.md) (13 skills)                   | `17,701` | `42,535` |

### Files

| Skill                        | File                                                                                               |  Tokens |
| ---------------------------- | -------------------------------------------------------------------------------------------------- | ------: |
| `afk`                        | [`SKILL.md`](afk/SKILL.md)                                                                         |   `313` |
| `ai-disclosure`              | [`SKILL.md`](ai-disclosure/SKILL.md)                                                               | `1,156` |
| `ask-me`                     | [`SKILL.md`](ask-me/SKILL.md)                                                                      |   `437` |
| `cicd-fy`                    | [`SKILL.md`](cicd-fy/SKILL.md)                                                                     | `1,800` |
| `cicd-fy`                    | [`assets/CONTRIBUTING.md`](cicd-fy/assets/CONTRIBUTING.md)                                         |   `393` |
| `cicd-fy`                    | [`references/artifacts/docker.md`](cicd-fy/references/artifacts/docker.md)                         | `1,097` |
| `cicd-fy`                    | [`references/artifacts/go.md`](cicd-fy/references/artifacts/go.md)                                 |   `926` |
| `cicd-fy`                    | [`references/artifacts/packaged.md`](cicd-fy/references/artifacts/packaged.md)                     |   `619` |
| `cicd-fy`                    | [`references/checks.md`](cicd-fy/references/checks.md)                                             |   `788` |
| `cicd-fy`                    | [`references/cicd-fy.md`](cicd-fy/references/cicd-fy.md)                                           | `2,367` |
| `cicd-fy`                    | [`references/community.md`](cicd-fy/references/community.md)                                       | `1,077` |
| `cicd-fy`                    | [`references/docs.md`](cicd-fy/references/docs.md)                                                 |   `828` |
| `cicd-fy`                    | [`references/hygiene.md`](cicd-fy/references/hygiene.md)                                           | `1,827` |
| `cicd-fy`                    | [`references/platforms/github.md`](cicd-fy/references/platforms/github.md)                         | `1,695` |
| `cicd-fy`                    | [`references/publish.md`](cicd-fy/references/publish.md)                                           |   `630` |
| `cicd-fy`                    | [`references/releases.md`](cicd-fy/references/releases.md)                                         | `1,299` |
| `cicd-fy`                    | [`references/security.md`](cicd-fy/references/security.md)                                         |   `811` |
| `coding`                     | [`SKILL.md`](coding/SKILL.md)                                                                      | `2,067` |
| `coding`                     | [`references/rulebook.md`](coding/references/rulebook.md)                                          | `1,537` |
| `fast-feedback-mode`         | [`SKILL.md`](fast-feedback-mode/SKILL.md)                                                          |   `433` |
| `git`                        | [`SKILL.md`](git/SKILL.md)                                                                         | `2,017` |
| `git`                        | [`references/pr.md`](git/references/pr.md)                                                         | `1,861` |
| `git`                        | [`references/review-responses.md`](git/references/review-responses.md)                             |   `283` |
| `git`                        | [`references/stacks.md`](git/references/stacks.md)                                                 |   `566` |
| `git`                        | [`references/watch-flags.md`](git/references/watch-flags.md)                                       |   `576` |
| `git`                        | [`references/watch.md`](git/references/watch.md)                                                   |   `778` |
| `grill-me`                   | [`SKILL.md`](grill-me/SKILL.md)                                                                    |    `61` |
| `grilling`                   | [`SKILL.md`](grilling/SKILL.md)                                                                    |   `677` |
| `mise-fy`                    | [`SKILL.md`](mise-fy/SKILL.md)                                                                     | `1,559` |
| `mise-fy`                    | [`assets/AGENTS.md`](mise-fy/assets/AGENTS.md)                                                     | `1,156` |
| `mise-fy`                    | [`assets/README.md`](mise-fy/assets/README.md)                                                     | `1,463` |
| `mise-fy`                    | [`references/ci/github.md`](mise-fy/references/ci/github.md)                                       |   `949` |
| `mise-fy`                    | [`references/ci.md`](mise-fy/references/ci.md)                                                     |   `738` |
| `mise-fy`                    | [`references/dev/compose.md`](mise-fy/references/dev/compose.md)                                   | `1,528` |
| `mise-fy`                    | [`references/dev/connect-containers.md`](mise-fy/references/dev/connect-containers.md)             | `1,873` |
| `mise-fy`                    | [`references/dev/connect.md`](mise-fy/references/dev/connect.md)                                   | `2,568` |
| `mise-fy`                    | [`references/dev/trouble.md`](mise-fy/references/dev/trouble.md)                                   | `1,222` |
| `mise-fy`                    | [`references/dev/upstream.md`](mise-fy/references/dev/upstream.md)                                 |   `413` |
| `mise-fy`                    | [`references/dev.md`](mise-fy/references/dev.md)                                                   | `4,398` |
| `mise-fy`                    | [`references/docs.md`](mise-fy/references/docs.md)                                                 |   `951` |
| `mise-fy`                    | [`references/env-and-secrets.md`](mise-fy/references/env-and-secrets.md)                           | `3,243` |
| `mise-fy`                    | [`references/env.md`](mise-fy/references/env.md)                                                   |   `478` |
| `mise-fy`                    | [`references/hk.md`](mise-fy/references/hk.md)                                                     | `2,760` |
| `mise-fy`                    | [`references/hooks.md`](mise-fy/references/hooks.md)                                               |   `261` |
| `mise-fy`                    | [`references/install.md`](mise-fy/references/install.md)                                           |   `205` |
| `mise-fy`                    | [`references/mise-fy.md`](mise-fy/references/mise-fy.md)                                           | `1,756` |
| `mise-fy`                    | [`references/reference-setup-and-patterns.md`](mise-fy/references/reference-setup-and-patterns.md) | `1,503` |
| `mise-fy`                    | [`references/runtimes/node.md`](mise-fy/references/runtimes/node.md)                               |   `312` |
| `mise-fy`                    | [`references/tasks.md`](mise-fy/references/tasks.md)                                               | `1,336` |
| `mise-fy`                    | [`references/tools.md`](mise-fy/references/tools.md)                                               | `1,838` |
| `no-comments`                | [`SKILL.md`](no-comments/SKILL.md)                                                                 |   `530` |
| `no-docs`                    | [`SKILL.md`](no-docs/SKILL.md)                                                                     |   `910` |
| `no-tests`                   | [`SKILL.md`](no-tests/SKILL.md)                                                                    | `1,289` |
| `no-ui-slop`                 | [`SKILL.md`](no-ui-slop/SKILL.md)                                                                  |   `355` |
| `recap`                      | [`SKILL.md`](recap/SKILL.md)                                                                       | `1,093` |
| `review`                     | [`SKILL.md`](review/SKILL.md)                                                                      | `2,193` |
| `review`                     | [`references/others-pr.md`](review/references/others-pr.md)                                        |   `434` |
| `review`                     | [`references/report.md`](review/references/report.md)                                              | `1,261` |
| `skill-fy`                   | [`SKILL.md`](skill-fy/SKILL.md)                                                                    | `2,276` |
| `skill-fy`                   | [`assets/SKILL-skeleton.md`](skill-fy/assets/SKILL-skeleton.md)                                    |   `348` |
| `skill-fy`                   | [`references/evals.md`](skill-fy/references/evals.md)                                              | `1,132` |
| `skill-fy`                   | [`references/scaffold.md`](skill-fy/references/scaffold.md)                                        |   `742` |
| `skill-fy`                   | [`references/skill-fy.md`](skill-fy/references/skill-fy.md)                                        |   `610` |
| `stop-asking`                | [`SKILL.md`](stop-asking/SKILL.md)                                                                 |   `228` |
| `ui`                         | [`SKILL.md`](ui/SKILL.md)                                                                          | `1,178` |
| `ui`                         | [`references/accessibility.md`](ui/references/accessibility.md)                                    |   `646` |
| `ui`                         | [`references/copy.md`](ui/references/copy.md)                                                      | `1,960` |
| `ui`                         | [`references/finish.md`](ui/references/finish.md)                                                  |   `331` |
| `ui`                         | [`references/frontend.md`](ui/references/frontend.md)                                              |   `755` |
| `ui`                         | [`references/keyboard.md`](ui/references/keyboard.md)                                              |   `802` |
| `ui`                         | [`references/states.md`](ui/references/states.md)                                                  |   `723` |
| `ui`                         | [`references/visual.md`](ui/references/visual.md)                                                  | `1,058` |
| `variants/afk-careful`       | [`SKILL.md`](variants/afk-careful/SKILL.md)                                                        |    `97` |
| `variants/afk-soon`          | [`SKILL.md`](variants/afk-soon/SKILL.md)                                                           |   `152` |
| `variants/afk-yolo`          | [`SKILL.md`](variants/afk-yolo/SKILL.md)                                                           |   `110` |
| `variants/watch-pr`          | [`SKILL.md`](variants/watch-pr/SKILL.md)                                                           |   `610` |
| `variants/watch-pr-ci`       | [`SKILL.md`](variants/watch-pr-ci/SKILL.md)                                                        |   `256` |
| `variants/watch-pr-comments` | [`SKILL.md`](variants/watch-pr-comments/SKILL.md)                                                  |   `251` |
| `wait-what`                  | [`SKILL.md`](wait-what/SKILL.md)                                                                   |   `185` |
