# Prove a skill with an eval

Covers: what to test, the suite, running it, reading the result, gotchas, on failure.

An eval runs the same prompts with the skill and without it, and scores both. It answers the two questions an audit of files cannot: does the skill load, and does a rule change what the
model does. Commands are the usual call; `claude plugin eval --help` and the [eval docs](https://code.claude.com/docs/en/plugin-evals.md) are authoritative.

## What to test

- **Test the delta.** One case per behavior the model does not do on its own: a pin policy, a body skeleton, a tier rule. A case the baseline passes proves nothing about the skill.
- **Test the load.** A model answers a small task without loading anything. Give each model-invoked skill a small, plain-worded case, and count how often the skill fires.
- **Few cases, few runs.** A handful of cases at two runs each shows a broken rule. Raise the runs only for a rate you want to compare (a load rate before and after a description change).
- **Test on the weakest model that will run the skill.** A rule a strong model follows from one line, a cheaper one skips.

## The suite

A case is a folder under the plugin's `evals/`: a `prompt.md` and one grader file per check.

```
evals/<case>/prompt.md            # frontmatter: runs, max_turns, allowed_tools, tags; then the user prompt
evals/<case>/graders/<check>.md   # frontmatter: type (regex | llm | tool_used | file_exists | ...); an llm grader's body is the criteria
```

```sh
claude plugin eval init --bare <case>                            # blank case
claude plugin eval . --model <model> --no-publish [--tag <t>]    # both arms, report in evals/results/
claude plugin eval . --ablation none --runs 4 --case '<glob>'    # with-skill arm only, for a rate
```

- **The prompt is what a user types.** Paste the input (a diff, a config file) into the prompt body and ask for the result in the reply.
- **A `regex` grader for a literal the skill demands** (a marker, a flag, a key). An `llm` grader for a judgment, written as `PASS if ... FAIL if ...`.
- **A `tool_used` grader on `Skill`** with `input_match: <skill name>` reports the load. It is an indicator, outside the score.
- **A manual-only skill** gets a prompt that names it ("Use the wait-what skill: ..."). The baseline arm reads the same words and has no skill to load.

## Reading the result

Read the transcript of a failed run before you change the skill.

- **The skill arm fails and the skill did not fire**: a description problem. Fix the description ([Descriptions](../SKILL.md#descriptions)), then measure the load rate again.
- **The skill fired and the run still fails**: the rule is weak, buried, or on a page the run did not open. Check which references the run read.
- **Both arms pass**: the rule is a no-op for this model, or the case is too easy. A no-op is a cut candidate; put it to the owner.
- **The skill arm scores below the baseline**: suspect the grader first.
- **Cost per run** (turns, dollars) is the price of the skill's reading. Compare it before and after a cut.

## Gotchas

- **A report quotes what it removed.** The run deletes a comment, then lists the deleted comment in its report, and a `not_contains` regex on the whole reply fails a correct run. Discriminator:
  the skill arm scores below the baseline. Fix: an `llm` grader told to judge only the code block, or a `file` target.
- **The run starts in an empty folder with read-only tools.** `Bash`, `Write`, `Edit` and web access need `--allow-tools`; fixture files need a scaffold script and `--scaffold`. Without
  them, a prompt that says "you cannot run commands here, reply with ..." keeps the model from stalling.
- **No ask-the-user tool in a run.** A skill that asks through one takes its no-tool fallback; grade the fallback.
- **The user's `AGENTS.md` and other plugins are absent.** A skill that loads in daily use only because `AGENTS.md` names it will not load here. That is a finding about the description.

## On failure

- **`is not a plugin or skill folder`** -> run from the plugin root, or pass `--eval-dir`.
- **A run is refused for lack of a sandbox** -> the docs list what each OS needs; an eval is skipped on a host without it, and the audit says so.
