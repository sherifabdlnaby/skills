# no-tests

![Auto][trigger-auto] ![1,391 tokens][tokens-skill]

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself when the agent writes tests, so that it does not write the bad ones. Say "no tests" or `/no-tests` to cut the tests in a diff down to the ones that catch a real break.

The cleanup:

- It deletes each test that passes for broken code too, tests the internals, repeats another test, or only fails on a deliberate change (a constant, a source grep, "deleted code stays deleted"), per
  [`coding`](../coding/README.md)'s test rules.
- It repairs a test that proves less than it claims, keeps the only proof of a contract, and reports a flaky test in place of deleting it.
- It adds no test. When the caller asks for a report only, it edits nothing and returns each cut as a finding.

**Install:** `npx skills add sherifabdlnaby/skills --skill no-tests --skill coding`

## Credits

**Distilled**: the checklist takes ideas from these projects, in our own words. We copied no text.

- OpenClaw's [`test-audit`](https://github.com/openclaw/openclaw/tree/main/.agents/skills/test-audit) (MIT) gave the junk patterns, the keep list, and the evidence before a cut.
- gstack's [`test-audit`](https://github.com/garrytan/gstack/tree/main/test-audit) (MIT), by Garry Tan, gave the break check as a filter.
- Matt Pocock's [`tdd`](https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd) (MIT) gave tautological tests and mock drift.
- obra's superpowers [`writing-good-tests`](https://github.com/obra/superpowers/blob/main/skills/test-driven-development/writing-good-tests.md) (MIT) gave change detectors and assertions on mocks.
- pstack's [`principle-test-behavior-not-implementation`](https://github.com/cursor/plugins/tree/main/harness/pstack/claude-code/skills/principle-test-behavior-not-implementation) gave negative tests
  and error types.

[trigger-auto]: https://img.shields.io/badge/auto-2ea44f?style=flat-square&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTMgMiAzIDE0aDlsLTEgOCAxMC0xMmgtOXoiLz48L3N2Zz4%3D
[tokens-skill]: https://img.shields.io/badge/tokens-1%2C391-57606a?style=flat-square&labelColor=24292f&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSIjZmZmIiBzdHJva2Utd2lkdGg9IjIuMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSI4IiBjeT0iOCIgcj0iNiIvPjxwYXRoIGQ9Ik0xOC4wOSAxMC4zN0E2IDYgMCAxIDEgMTAuMzQgMTgiLz48cGF0aCBkPSJNNyA2aDF2NCIvPjwvc3ZnPg%3D%3D
