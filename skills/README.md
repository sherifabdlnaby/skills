# Skills

What each skill costs an agent's context window. The [project README](../README.md) says what each one does.

<p>
  <img src="https://img.shields.io/badge/All%20SKILL.md-45%2C930%20tokens-2f80ed?style=flat-square" alt="All SKILL.md: 45,930 tokens" />
  <img src="https://img.shields.io/badge/All%20Markdown-149%2C417%20tokens-2ea44f?style=flat-square" alt="All Markdown: 149,417 tokens" />
</p>

Token estimates use tiktoken's `o200k_base` encoding. `SKILL.md` is the entry prompt; the total adds every
other Markdown file an agent can go on to read. Scripts, assets and config ship with a skill but are run rather
than read, so they are left out.

| Skill                                                       | SKILL.md |    Total |
| ----------------------------------------------------------- | -------: | -------: |
| [`afk`](afk/)                                               |    `313` |    `313` |
| [`ai-disclosure`](ai-disclosure/)                           |  `1,543` |  `1,543` |
| [`ask-me`](ask-me/)                                         |    `437` |    `437` |
| [`capture`](capture/)                                       |  `3,427` |  `6,253` |
| [`cicd-fy`](cicd-fy/)                                       |  `1,824` | `17,113` |
| [`coding`](coding/)                                         |  `2,494` |  `2,494` |
| [`fast-feedback-mode`](fast-feedback-mode/)                 |    `433` |    `433` |
| [`git`](git/)                                               |  `2,090` |  `7,127` |
| [`grill-me`](grill-me/)                                     |    `678` |    `678` |
| [`mise-fy`](mise-fy/)                                       |  `2,205` | `39,617` |
| [`no-comments`](no-comments/)                               |    `707` |    `707` |
| [`no-docs`](no-docs/)                                       |    `992` |    `992` |
| [`no-tests`](no-tests/)                                     |  `1,312` |  `1,312` |
| [`no-ui-slop`](no-ui-slop/)                                 |    `363` |    `363` |
| [`recap`](recap/)                                           |    `490` |    `490` |
| [`review`](review/)                                         |  `2,567` |  `4,531` |
| [`skill-fy`](skill-fy/)                                     |  `2,276` |  `5,108` |
| [`stop-asking`](stop-asking/)                               |    `229` |    `229` |
| [`ui`](ui/)                                                 |  `1,626` | `17,661` |
| [`variants/afk-careful`](variants/afk-careful/)             |     `97` |     `97` |
| [`variants/afk-soon`](variants/afk-soon/)                   |    `222` |    `222` |
| [`variants/afk-yolo`](variants/afk-yolo/)                   |    `110` |    `110` |
| [`variants/watch-pr`](variants/watch-pr/)                   |    `616` |    `616` |
| [`variants/watch-pr-ci`](variants/watch-pr-ci/)             |    `250` |    `250` |
| [`variants/watch-pr-comments`](variants/watch-pr-comments/) |    `246` |    `246` |
| [`wait-what`](wait-what/)                                   |    `186` |    `186` |
| [`vendor/`](vendor/README.md) (10 skills)                   | `18,197` | `40,289` |

### Files

| Skill                        | File                                                                                               |  Tokens |
| ---------------------------- | -------------------------------------------------------------------------------------------------- | ------: |
| `afk`                        | [`SKILL.md`](afk/SKILL.md)                                                                         |   `313` |
| `ai-disclosure`              | [`SKILL.md`](ai-disclosure/SKILL.md)                                                               | `1,543` |
| `ask-me`                     | [`SKILL.md`](ask-me/SKILL.md)                                                                      |   `437` |
| `capture`                    | [`SKILL.md`](capture/SKILL.md)                                                                     | `3,427` |
| `capture`                    | [`references/compare.md`](capture/references/compare.md)                                           |   `404` |
| `capture`                    | [`references/custom.md`](capture/references/custom.md)                                             |   `612` |
| `capture`                    | [`references/film.md`](capture/references/film.md)                                                 | `1,286` |
| `capture`                    | [`references/shell.md`](capture/references/shell.md)                                               |   `524` |
| `cicd-fy`                    | [`SKILL.md`](cicd-fy/SKILL.md)                                                                     | `1,824` |
| `cicd-fy`                    | [`assets/CONTRIBUTING.md`](cicd-fy/assets/CONTRIBUTING.md)                                         |   `393` |
| `cicd-fy`                    | [`references/artifacts/docker.md`](cicd-fy/references/artifacts/docker.md)                         | `1,142` |
| `cicd-fy`                    | [`references/artifacts/go.md`](cicd-fy/references/artifacts/go.md)                                 |   `962` |
| `cicd-fy`                    | [`references/artifacts/packaged.md`](cicd-fy/references/artifacts/packaged.md)                     |   `619` |
| `cicd-fy`                    | [`references/checks.md`](cicd-fy/references/checks.md)                                             |   `788` |
| `cicd-fy`                    | [`references/cicd-fy.md`](cicd-fy/references/cicd-fy.md)                                           | `2,392` |
| `cicd-fy`                    | [`references/community.md`](cicd-fy/references/community.md)                                       | `1,077` |
| `cicd-fy`                    | [`references/docs.md`](cicd-fy/references/docs.md)                                                 |   `828` |
| `cicd-fy`                    | [`references/hygiene.md`](cicd-fy/references/hygiene.md)                                           | `1,836` |
| `cicd-fy`                    | [`references/platforms/github.md`](cicd-fy/references/platforms/github.md)                         | `1,909` |
| `cicd-fy`                    | [`references/publish.md`](cicd-fy/references/publish.md)                                           |   `660` |
| `cicd-fy`                    | [`references/releases.md`](cicd-fy/references/releases.md)                                         | `1,299` |
| `cicd-fy`                    | [`references/security.md`](cicd-fy/references/security.md)                                         | `1,384` |
| `coding`                     | [`SKILL.md`](coding/SKILL.md)                                                                      | `2,494` |
| `fast-feedback-mode`         | [`SKILL.md`](fast-feedback-mode/SKILL.md)                                                          |   `433` |
| `git`                        | [`SKILL.md`](git/SKILL.md)                                                                         | `2,090` |
| `git`                        | [`references/pr.md`](git/references/pr.md)                                                         | `2,834` |
| `git`                        | [`references/review-responses.md`](git/references/review-responses.md)                             |   `283` |
| `git`                        | [`references/stacks.md`](git/references/stacks.md)                                                 |   `566` |
| `git`                        | [`references/watch-flags.md`](git/references/watch-flags.md)                                       |   `576` |
| `git`                        | [`references/watch.md`](git/references/watch.md)                                                   |   `778` |
| `grill-me`                   | [`SKILL.md`](grill-me/SKILL.md)                                                                    |   `678` |
| `mise-fy`                    | [`SKILL.md`](mise-fy/SKILL.md)                                                                     | `2,205` |
| `mise-fy`                    | [`assets/AGENTS.md`](mise-fy/assets/AGENTS.md)                                                     | `1,400` |
| `mise-fy`                    | [`assets/README.md`](mise-fy/assets/README.md)                                                     | `1,621` |
| `mise-fy`                    | [`references/ci/github.md`](mise-fy/references/ci/github.md)                                       | `1,026` |
| `mise-fy`                    | [`references/ci.md`](mise-fy/references/ci.md)                                                     | `1,210` |
| `mise-fy`                    | [`references/dev/compose.md`](mise-fy/references/dev/compose.md)                                   | `1,617` |
| `mise-fy`                    | [`references/dev/connect-containers.md`](mise-fy/references/dev/connect-containers.md)             | `1,958` |
| `mise-fy`                    | [`references/dev/connect.md`](mise-fy/references/dev/connect.md)                                   | `2,659` |
| `mise-fy`                    | [`references/dev/trouble.md`](mise-fy/references/dev/trouble.md)                                   | `1,330` |
| `mise-fy`                    | [`references/dev/upstream.md`](mise-fy/references/dev/upstream.md)                                 |   `567` |
| `mise-fy`                    | [`references/dev.md`](mise-fy/references/dev.md)                                                   | `5,014` |
| `mise-fy`                    | [`references/docs.md`](mise-fy/references/docs.md)                                                 | `1,285` |
| `mise-fy`                    | [`references/env-and-secrets.md`](mise-fy/references/env-and-secrets.md)                           | `3,911` |
| `mise-fy`                    | [`references/env.md`](mise-fy/references/env.md)                                                   |   `478` |
| `mise-fy`                    | [`references/hk.md`](mise-fy/references/hk.md)                                                     | `3,356` |
| `mise-fy`                    | [`references/hooks.md`](mise-fy/references/hooks.md)                                               |   `265` |
| `mise-fy`                    | [`references/install.md`](mise-fy/references/install.md)                                           |   `205` |
| `mise-fy`                    | [`references/mise-fy.md`](mise-fy/references/mise-fy.md)                                           | `2,363` |
| `mise-fy`                    | [`references/reference-setup-and-patterns.md`](mise-fy/references/reference-setup-and-patterns.md) | `3,508` |
| `mise-fy`                    | [`references/runtimes/node.md`](mise-fy/references/runtimes/node.md)                               |   `312` |
| `mise-fy`                    | [`references/tasks.md`](mise-fy/references/tasks.md)                                               | `1,378` |
| `mise-fy`                    | [`references/tools.md`](mise-fy/references/tools.md)                                               | `1,949` |
| `no-comments`                | [`SKILL.md`](no-comments/SKILL.md)                                                                 |   `707` |
| `no-docs`                    | [`SKILL.md`](no-docs/SKILL.md)                                                                     |   `992` |
| `no-tests`                   | [`SKILL.md`](no-tests/SKILL.md)                                                                    | `1,312` |
| `no-ui-slop`                 | [`SKILL.md`](no-ui-slop/SKILL.md)                                                                  |   `363` |
| `recap`                      | [`SKILL.md`](recap/SKILL.md)                                                                       |   `490` |
| `review`                     | [`SKILL.md`](review/SKILL.md)                                                                      | `2,567` |
| `review`                     | [`references/others-pr.md`](review/references/others-pr.md)                                        |   `851` |
| `review`                     | [`references/own-work.md`](review/references/own-work.md)                                          |   `525` |
| `review`                     | [`references/replies.md`](review/references/replies.md)                                            |   `588` |
| `skill-fy`                   | [`SKILL.md`](skill-fy/SKILL.md)                                                                    | `2,276` |
| `skill-fy`                   | [`assets/SKILL-skeleton.md`](skill-fy/assets/SKILL-skeleton.md)                                    |   `348` |
| `skill-fy`                   | [`references/evals.md`](skill-fy/references/evals.md)                                              | `1,132` |
| `skill-fy`                   | [`references/scaffold.md`](skill-fy/references/scaffold.md)                                        |   `742` |
| `skill-fy`                   | [`references/skill-fy.md`](skill-fy/references/skill-fy.md)                                        |   `610` |
| `stop-asking`                | [`SKILL.md`](stop-asking/SKILL.md)                                                                 |   `229` |
| `ui`                         | [`SKILL.md`](ui/SKILL.md)                                                                          | `1,626` |
| `ui`                         | [`references/accessibility.md`](ui/references/accessibility.md)                                    | `1,037` |
| `ui`                         | [`references/audit.md`](ui/references/audit.md)                                                    | `1,211` |
| `ui`                         | [`references/copy.md`](ui/references/copy.md)                                                      | `2,526` |
| `ui`                         | [`references/data.md`](ui/references/data.md)                                                      | `2,005` |
| `ui`                         | [`references/frontend.md`](ui/references/frontend.md)                                              |   `778` |
| `ui`                         | [`references/keyboard.md`](ui/references/keyboard.md)                                              | `1,500` |
| `ui`                         | [`references/motion.md`](ui/references/motion.md)                                                  | `1,760` |
| `ui`                         | [`references/states.md`](ui/references/states.md)                                                  | `1,889` |
| `ui`                         | [`references/visual.md`](ui/references/visual.md)                                                  | `1,957` |
| `ui`                         | [`references/widgets.md`](ui/references/widgets.md)                                                | `1,372` |
| `variants/afk-careful`       | [`SKILL.md`](variants/afk-careful/SKILL.md)                                                        |    `97` |
| `variants/afk-soon`          | [`SKILL.md`](variants/afk-soon/SKILL.md)                                                           |   `222` |
| `variants/afk-yolo`          | [`SKILL.md`](variants/afk-yolo/SKILL.md)                                                           |   `110` |
| `variants/watch-pr`          | [`SKILL.md`](variants/watch-pr/SKILL.md)                                                           |   `616` |
| `variants/watch-pr-ci`       | [`SKILL.md`](variants/watch-pr-ci/SKILL.md)                                                        |   `250` |
| `variants/watch-pr-comments` | [`SKILL.md`](variants/watch-pr-comments/SKILL.md)                                                  |   `246` |
| `wait-what`                  | [`SKILL.md`](wait-what/SKILL.md)                                                                   |   `186` |
