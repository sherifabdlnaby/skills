# ui

[All skills](../) | [SKILL.md](SKILL.md)

**Use:** it loads itself before and after UI work. `/ui finish` runs the finishing pass on your UI changes. `/ui <mode> <target>` runs one focused pass, e.g. `/ui copy
src/settings`, `/ui keyboard src/editor`.

- Before work: the project's design system first, native elements, then the project's accessible primitive library before a hand-built widget.
- Focused passes: UI text, keyboard support and shortcuts, accessibility, states and real data, visual design, frontend implementation.
- The finishing pass: code, keyboard, states, text, and a look at the running UI, then a `file:line` report.

Needs a dev server and the agent's browser or device tools for the render check; without them it reviews the code only. UI text also follows the [`coding`](../coding/README.md) skill.

## Credits

We wrote the pages as our own condensed rules, with ideas from these projects. We copied no text:

- [Impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus (Apache-2.0): UI text, states, visual design, and the defaults to refuse.
- [ui-craft](https://github.com/educlopez/ui-craft) by Eduardo Calvo (MIT): accessibility.
- [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines) by Vercel (MIT): frontend implementation and forms.
