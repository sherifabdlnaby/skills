---
name: no-tests
description: What not to do in tests. Load before you write or change a test, also one test beside a fix, when the user says "no tests", or when another skill names it.
license: MIT
metadata:
  author: sherifabdlnaby
  version: "0.4.0"
---

# no-tests

The rules live in the **coding** skill, under Tests. Load it first.

- **You are writing tests:** write none that matches [Junk](#junk), and skip the steps.
- **You are cleaning tests up** (the user says "no tests", or a skill asks for the pass): follow the [steps](#steps). They cut and repair, and add no test.

Scope of a cleanup: the tests you were given, else those in the current diff against the base branch, working tree included.

When the caller asks for a report only (e.g. a non-author): make no edits, and return each cut and repair as a finding.

## Junk

Each row is a test that catches no bug, or proves less than it claims. Judge a test by its assertions, not its name.

| Junk                                                    | Wrong                                                                                     | Do                                                                               |
| ------------------------------------------------------- | ----------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| **Checksum**: the expected value comes from the code    | `expect(total(items)).toBe(items.reduce((s, i) => s + i.price, 0))`                       | repair: a literal from the requirement, `toBe(15)`                               |
| **Mirror**: one helper builds both sides                | `expect(buildQuery(q)).toBe(buildQuery(q))`, or `expected = render(fixture)`              | repair with a literal, or cut                                                    |
| **Mock echo**: asserts what the mock was told to return | `api.get.mockResolvedValue(user)` then `expect(await load()).toBe(user)` and nothing more | cut, or assert what the code does with `user`                                    |
| **Mock as subject**                                     | `expect(getByTestId('sidebar-mock')).toBeVisible()`, `expect(fake).toHaveBeenCalled()`    | cut, or assert the real component                                                |
| **Mock drift**: a shape the real dependency never sends | a mock that returns `{ id }` where the API returns `{ data: { id } }`                     | repair the mock from a recorded response or the types                            |
| **No assertion**                                        | `it('renders', () => render(<Page />))`, `toBeDefined()`, `not.toThrow()` alone           | cut, or assert the outcome                                                       |
| **Change detector**                                     | `expect(MAX_RETRIES).toBe(5)`, `expect(msg).toBe('Oops, try again')`                      | cut; test the behavior: 5 retries, no 6th                                        |
| **Source grep**                                         | `expect(readFileSync('cli.ts', 'utf8')).toContain('--force')`                             | cut; run the CLI with `--force`                                                  |
| **Stays deleted**                                       | `expect(mod.legacyFn).toBeUndefined()`, `expect(src).not.toContain('oldFlag')`            | cut. Callers see the removal: test what they get now (`oldFlag` errors)          |
| **Copied list**                                         | `expect(Object.keys(exports)).toEqual(['a', 'b', 'c'])`, a copied file or route list      | cut, unless the list is the published contract                                   |
| **Internals**                                           | `expect(spy).toHaveBeenCalledTimes(2)`, a test of a private helper, internal call order   | cut when a behavior test covers the case; else rewrite it at the public boundary |
| **Duplicate proof**                                     | one case at unit, integration, and e2e; a caller that replays its helper's tests          | keep the owner (`T6`), cut the rest                                              |
| **Same-path rows**                                      | a table of 6 inputs that all take one branch                                              | keep one row per code path                                                       |
| **Vacuous negative**: passes for another reason         | "rejects guests" passes because a different guard rejects everyone                        | repair: add the case that is allowed                                             |
| **Name promises more**                                  | "kills the child process" asserts only that the child did not finish                      | repair: assert the kill, or rename it                                            |
| **Not our code**                                        | "router calls the registered handler"; a runtime check of what the type already says      | cut                                                                              |
| **Test-only seam**                                      | `export function _resetForTest()`, a `destroy()` that only tests call                     | cut the test and the seam (`T7`)                                                 |
| **Spent fix proof**                                     | a test from a past fix, for a break that a type, a linter or another test now catches     | cut                                                                              |
| **Tweak or unnamed variant**                            | a test for a renamed label, a config value, an input the spec and code do not single out  | cut                                                                              |

## Keep

- **The only proof of a contract** stays, also when it looks like a row above: a public API, a protocol or wire format, a config key, a migration, stored data, security, a default, a golden
  file, ordering callers can see. Slow is no reason to cut: make it cheaper.
- **A kept test that fails** may be a product bug: report it, do not cut it.

## Steps

1. For each test, read it whole and the code it covers, and name the break it catches. Match it against [Junk](#junk) and [Keep](#keep).
2. Before a cut, name the stronger test that still covers the contract, or why the contract needs none. For a seam, find its non-test callers (`git grep`). When the reason a test exists is not
   obvious, read its `git log`. A cut you cannot back this way is reported, not made.
3. Before a cut that is not obvious, and for each test the diff adds when it is cheap, break the code it covers (flip a condition, return a constant), run the test, and revert at once. A test that now
   fails stays; a new test that still passes is a checksum.
4. A flaky or time-dependent test is a bug, not a cut: report it.
5. Report: each cut with its reason and the test that still covers it, each repair, the tests kept after the break check, and the tests left open.
