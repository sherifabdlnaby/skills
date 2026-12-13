# mise-fy

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself when you change mise, hk, or their CI setup. Ask to "mise-fy this project" to move a whole dev setup to [mise](https://mise.jdx.dev).

- A fresh clone sets up with one command, and the same task names run locally, in the git hooks, and in CI.
- It pins and locks tools, gives each worktree its own local services, and sets the trust and security defaults you would otherwise skip.
- Example asks: "pin Node and pnpm", "set up pre-commit checks", "run Postgres and our API locally", "layer our `.env` files by mode and keep secrets out of git", "audit this mise config".

Works with [`cicd-fy`](../cicd-fy/README.md) for the pipeline side.
