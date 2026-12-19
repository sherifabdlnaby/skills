# Installing mise

1. Install with the OS package manager ([installing mise](https://mise.jdx.dev/installing-mise.html)) and add `mise activate` to the interactive shell rc.
2. Non-interactive shells (scripts, IDEs) need the shims: `eval "$(mise activate zsh --shims)"` in `~/.zshenv` (bash: `~/.bash_profile` or `BASH_ENV`). Coding agents run non-interactive shells
   too; [coding agents](https://mise.jdx.dev/agents.html) has per-agent setups, e.g. a Claude Code `SessionStart` hook that runs `mise hook-env` before each command, which gives `[env]` and follows
   `cd`, unlike shims.
3. Install [completions](https://mise.jdx.dev/cli/completion.html).
4. In a new shell, run `mise doctor` and confirm both activation methods and the completions work.
