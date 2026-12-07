# no-tests

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** `/no-tests` to cut the tests in a diff down to the ones that catch a real break.

- It deletes each test that passes for broken code too, tests the internals, or repeats another test, per [`coding`](../coding/README.md)'s test rules.
- It does not add tests, and it reports a flaky test in place of deleting it.
- When the caller asks for a report only, it edits nothing and returns each cut as a finding.

Needs: `coding`.
