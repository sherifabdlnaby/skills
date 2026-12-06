---
name: no-tests
description: Apply the coding skill's test rules to a diff: cut low-value tests.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.1.0"
---

# no-tests

The rules live in the **coding** skill, under Tests. Load it first. This skill only cuts: it adds no test.

Scope: the tests you were given, else those in the current diff against the base branch, working tree included.

When the caller asks for a report only (e.g. a non-author): make no edits, and return each cut as a finding.

1. For each test, name the break it catches. Cut it when it catches none: it asserts what a mock was told to return, computes the expected value with the code under test, snapshots what the
   code just wrote, or only checks that nothing throws.
2. Cut a test that breaks when only the internals change (private calls, call counts, the order of internal steps) when a behavior test covers the same case. With no such test, report it.
3. Cut a test for a copy or config tweak, and a variant the spec does not name and the code does not handle on its own path.
4. Before a cut that is not obvious, break the code the test covers (flip a condition, return a constant), run the test, and revert at once. A test that now fails stays.
5. A flaky or time-dependent test is a bug, not a cut: report it.
6. Report: tests cut and the reason for each, tests kept after the break check, and tests left open.
