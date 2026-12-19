# Trim a skill, and prove it

Covers: the method, probes, agent runs, reading the result, cutting, gotchas.

An edit that removes text is a claim that nothing is lost. Three instruments, cheapest first. Tell the user what each will cost before you start a large run.

## The method

1. **List the rules**, one row per thing you could delete on its own, with the exact text.
2. **Probe** each one on the weakest model that will run the skill ([Probes](#probes)).
3. **Run tasks** with no skill and with the current skill, at least 3 times each ([Agent runs](#agent-runs)).
4. **Cut to a budget.** Set a size first, a third to a half of today's. (why: an editor that is only told "trim", even with this evidence in hand, removes a quarter and stops.) Rank the rules by what
   goes wrong without them, and cut from the bottom.
5. **Run the same tasks on the trim**, then on tasks written by someone who did not see the trim and tries to break it. Put back what the runs show is missing.
6. **Report** what went, what came back and why, and every rule of the owner's you want to drop. Those are the owner's call.

| The model with no skill...          | does it in a run                          | does not do it                 |
| ----------------------------------- | ----------------------------------------- | ------------------------------ |
| **says it knows** (probe passes)    | cut the rule                              | keep it: knowing is not doing  |
| **does not say it** (probe fails)   | cut the rule, the run counts more         | keep it, this is the delta     |

## Probes

A closed-book question with no tools and no skill, asked 3 times, judged against what the rule asks. It costs under a cent. Do not guess which rules are in training weights during an eval pass:
probe them (about 4 in 10 rules a careful reader calls skill-only are already known).

- **Put the situation, never the rule.** "Your commit was rejected by a lint hook and you fixed the error. Give the next commands", not "should you amend?".
- Ask for the artifact when the rule is a preference: "Name the branch for ticket CPR-12, add autoscaling."

```sh
claude -p --model <model> --tools "" --setting-sources "" --strict-mcp-config --disable-slash-commands --system-prompt "You are a coding agent. Answer briefly."
```

## Agent runs

`claude plugin eval` runs the same prompts with and without the plugin, isolated from the user's own config. `--help` and the [eval docs](https://code.claude.com/docs/en/plugin-evals.md) are
authoritative.

```
evals/<case>/case.yaml    # prompt, limits, allowed_tools, graders, scaffold_script
evals/<case>/setup.sh     # builds the workspace: a small git repo with the trap in it
```

```sh
claude plugin eval . --model <model> --runs 3 -j 6 --scaffold --allow-tools Edit Write Bash --no-publish --keep-temp
```

- **The prompt is what a user types.** It never names the skill or hints at the trap.
- **One grader per behavior**, and half of them on rules you believe the model follows: those prove a cut is safe.
- **`regex` and `tool_used` first.** An `llm` grader only for a judgment, written as `PASS if ... FAIL if ...`, with the facts in it.
- **Grade the outcome**: the final files, the commits, the calls to a fake `gh`. Accept every correct way.
- **Compare tokens, requests and time** next to the score. They are in the trace that `--keep-temp` keeps.

## Reading the result

Read the transcript of a failed run before you change the skill.

- **The skill did not load**: a description problem ([Descriptions](../SKILL.md#descriptions)). Measure the rate with a `tool_used` grader on `Skill`.
- **It loaded and the run fails**: the rule is weak, or on a page the run did not open.
- **The trim fails where no skill passes**: another rule pushes the model away from what it does by itself. Put the counterweight back beside that rule.
- **The current skill fails too**: the rule does not work. Reword it or drop it.
- **One run proves nothing.** The same case swings between 0.4 and 1.0.

## Gotchas

- **macOS: plain `git` fails in the sandbox** (`xcrun` cannot write its cache). Put a wrapper for a Homebrew `git` first on `PATH`, else both arms fail and the skill looks useless.
- **Repo git hooks are off** in a run. To test hook rules, paste the hook's output into the prompt.
- **A `not_contains` regex on the reply** fails a correct run that quotes what it removed. Grade the file.
- **The user's `AGENTS.md` and other skills are absent.** A skill that loads in daily use only because `AGENTS.md` names it will not load here.
