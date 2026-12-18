# Rulebook

For a review or a cleanup of a diff. It adds to the rules in [SKILL.md](../SKILL.md): the levels, the rest of the rules, and the checks for comments and docs. A finding cites the rule's ID; a retired
ID is never reused.

## Levels

**How firm a rule is** follows what a breach costs after merge. A breach you keep on purpose is a **skip**, and an agent never approves its own.

| Level       | Rules                                                                                                                        | A skip needs                                                               | **review** `loose`       | `balanced`                        | `strict`                   |
| ----------- | ---------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- | ------------------------ | --------------------------------- | -------------------------- |
| **Firm**    | `M1`-`M5`, `M17`, `M9`, `V3`, `H1`, `T1`, `T3`, `C0`, and any one-way door (stored data, a released API, flag, key or event) | the owner's or a human reviewer's explicit OK                              | raised; blocks           | raised; blocks                    | raised; blocks             |
| **Default** | Design, Tests, `V1`, `V6`                                                                                                    | the owner's OK, or a yolo run (**afk-yolo**, or "your call on everything") | raised; own code: fix it | raised; blocks in own code        | raised; blocks in own code |
| **Loose**   | Readability, `V2`, `V5`, `H2`, `M16`, comments, docs, human-facing text                                                      | a stated cost                                                              | not raised               | raised when it costs every reader | raised; blocks in own code |

On someone else's PR, a `C0` breach is raised at every level and never blocks.

## More rules for code

- `M2` **Fix the type, don't silence it** with a cast or an ignore.
- `M5` **Separate before you serialize**: concurrent writers get their own file, key or branch; a lock only when one shared target is a real invariant.
- `M6` **Simple and idiomatic**: fit the existing system, and use the helper that exists.
- `M8` **Do not overfit** a new system to the cases in this chat.
- `M11` **Separation of concerns**: split where parts change for different reasons.
- `M14` **Don't name a general structure after its first occupant.**
- `M15` **Minimize reader load**: inline a wrapper with one caller and a layer that only forwards; early returns over nesting.
- `V2` **Attack the premise**: when two fixes that share an assumption fail the same check, test the assumption before a third.
- `V5` **Suggest a check for a repeated correction**: a type, a lint or a check whose error names the fix. Build it on the user's go.
- `V6` **Explain the number**: name what limits a measured number and rule out errors, cached work and noise. Report run count and spread.
- `T4` **Lowest layer that shows it, few mocks**: mock only what is slow or not yours, shaped like the real thing.
- `T5` **No change detectors**: a constant asserted to its value, exact copy, a grep of source, a check that deleted code stays deleted. Exact output is tested when it is the contract.
- `T7` **No test-only seams** in production code.

`T1` in detail: a test is a checksum when it asserts what a mock was told to return, computes the expected value with the code under test, snapshots what the code just wrote, or only checks that
nothing throws. Pair a "never happens" test with a case where it does.

## Comments

**Keep list:**

- **External cause**: a vendor, platform or protocol behavior, or the spec a formula comes from, with a link: `// workaround: SDK drops keepalive on h2, see github.com/x/y#456`.
- **Published API contract**, for a package others import, and a **doc comment the language or a linter requires** (Go's exported names). An exported function inside an app gets none.
- **Coupling nothing else connects**: `# change TIMEOUT in worker.py if you change this`.
- **Concurrency or ownership rule the types cannot express**: `// guarded by mu`.
- **Warning against a "fix"** that names what breaks: `// not HTTP/2: the proxy drops long-lived streams`. When the cause is our own code, write a test instead.
- **Regression link** on a test for a past bug: `// regression: github.com/x/y#456`.
- **TODO with what ends it**, a ticket, date, event or limit: `// TODO(PROJ-123): drop fallback after v2 ships`.
- **Config hint**: in a config file or template, a short hint beside a line, or a commented-out option a user will turn on.
- A **section banner** in a long file, a one-line **file header** when the name does not say it, license headers, tool directives, generated-code markers.

A surprise in our own code is not on the list: rename, extract or type it.

- `C15` **Verify "do not remove"**: such a comment is a claim. True: on the user's go, encode it as a type, test or lint. False: delete it.
- `C16` **Explain a detail where it lives**, not at its call sites.

**Checkable rules.** A comment fails when it has:

- `C1` change narration: `Added`, `Now`, `previously`, `moved to`, `for now`.
- `C2` only the words of the name below it.
- `C3` a step label (`// Step 1:`, `// Arrange`).
- `C4` more than 4 lines, except a license.
- `C5` `TODO`, `FIXME`, `HACK` or `XXX` with no ticket or link.
- `C6` a bare `#123` for our own PR or issue. Keep the reason.
- `C7` commented-out code (not in a config template).
- `C8` a placeholder for code (`// ... rest of the code`).
- `C9` words for a person: `you`, `Replace this with your`, `Note:`.
- `C10` a lint or type suppression with no reason.
- `C11` an empty `@param` or `@returns`, or a JSDoc `{type}` in typed code.
- `C12` an emoji.
- `C13` a figurative verb, metaphor noun or stock AI word, e.g. `lands`, `surfaces`, `wires up`, `bakes in`, `plumbs`, `substrate`, `north star`, `additionally`, `crucial`, `delve`, `leverage`,
  `robust`, `seamless`. Use the literal word.

## Docs

Module and API docs, `AGENTS.md`, developer guides. Skill files keep the **skill-fy** skill's shape. To enforce these on changed text, use the **no-docs** skill.

- `D1` **Document at the reader's level of abstraction**: what the reader of this layer needs to use it, and nothing about how it works below.
- `D2` **Write what the reader would get wrong without it**: a limit, a side effect, an irreversible step, a default that differs from the norm.
- `D4` **Give today's change its real size** in the whole system.
- `D5` **Rewrite, don't append**: find every sentence that states the old fact, and rewrite or remove it.
- `D6` **Link the source, don't copy it.**
- `D7` **One doc, one mode** (Diátaxis).
- `D8` **Plain words**: no `C13` words.
- `D9` **Real names**: the real symbol, file, flag or command.
- `D10` **Match the voice** the doc has; headings are in sentence case.
- `D11` **Nothing that rots**: no hard-coded counts, versions or file lists.
- `D12` **An emoji draws the eye** to the one or two things the reader must not miss. None when most lines would get one.

## Human-facing text

UI, `README.md`, CLI help and output, release notes, user guides. The `W` and `D` rules apply, plus:

- `U1` **The product's words**: name things as the product shows them, not by code symbols (replaces `D9`).
- `U2` **Errors say what to do**: what happened, and what the person does next: "Can't save: that name is taken. Pick another name."
- `U3` **Hide what the layer hides.** CLI help says what an option sets, not how the code uses it.
- `U4` **No emoji** (replaces `D12`).

## For comments, docs, and human-facing text alike

- `W2` **Describe it as it is now.** History belongs in the commit message.
- `W3` **Name the set, not its members**: `// sanitize PII fields`, not `// sanitize email, phone, SSN`.
