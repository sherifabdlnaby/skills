# Installing mise

1. Install with the OS package manager ([installing mise](https://mise.jdx.dev/installing-mise.html)) and add `mise activate` to the interactive shell rc.
2. Non-interactive shells (scripts, IDEs) need the shims: `eval "$(mise activate zsh --shims)"` in `~/.zshenv` (bash: `~/.bash_profile` or `BASH_ENV`).
3. For a coding agent, install [its mise plugin](https://mise.jdx.dev/agents/shells.html). In Claude Code (2026.12.18+), OpenCode and Pi (2026.12.20+) it gives each command the tools and `[env]`
   of the directory the command starts in; in Codex, Copilot CLI and Cursor it only tells the agent to use `mise exec` and `mise run`. For Claude Code, remove a hand-written `mise hook-env` hook
   from `settings.json`: the plugin has it.
4. Install [completions](https://mise.jdx.dev/cli/completion.html).
5. In a new shell, run `mise doctor` and confirm both activation methods and the completions work.
