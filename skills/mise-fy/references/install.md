# Installing mise

Use this as a guide on how to install mise.
Prefer a package manager. Always Latest instructions: [installing-mise](https://mise.jdx.dev/installing-mise.html).

## 1. Install

Install with the OS package manager, then add `mise activate` to the interactive shell rc.

## 2. Shims for non-interactive shells

Non-interactive shells (scripts, IDEs, CI-like) need the shims dir on `PATH`. Add this to `~/.zshenv`
(bash: `~/.bash_profile` or `BASH_ENV`):

```sh
eval "$(mise activate zsh --shims)"
```

Coding agents run each command in a non-interactive shell too. [Coding agents](https://mise.jdx.dev/agents.html) has a per-agent setup, e.g. a Claude Code `SessionStart` hook that runs
`mise hook-env` before each command, which gives `[env]` and follows `cd`, unlike shims.


## 3. Install Completions

Read [completion](https://mise.jdx.dev/cli/completion.html).


## 4. Confirm

Run `mise doctor` in new subshell to ensure config got reloaded. Validate the two activation methods. Validate completions are loaded and working.

## Docs:

- [installing mise](https://mise.jdx.dev/installing-mise.html)
- [activate](https://mise.jdx.dev/cli/activate.html)
- [shims](https://mise.jdx.dev/dev-tools/shims.html)
- [completions](https://mise.jdx.dev/cli/completion.html)
- [coding agents](https://mise.jdx.dev/agents.html)
