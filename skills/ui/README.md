# ui

*Interfaces that work from the keyboard, hold up with real data, and say only what the person needs.*

[All skills](../) | [SKILL.md](SKILL.md)

Agents over-build UI: a subtitle under every heading, a toast after every click, a hand-built menu that traps focus. This skill sets the rules before UI work starts and checks the result after.

## What you get

- **Your design system first.** The project's tokens and components, then native elements, then its accessible primitive library, before a hand-built widget.
- **Every state designed**: loading, empty, error, partial, and long content, not only the happy path.
- **Full keyboard support**: tab order, focus, Escape, shortcuts, and widgets that move focus as people expect.
- **Accessibility built in**: names, contrast, reduced motion, and touch targets.
- **Less text.** Each word and element must earn its place; labels name the action and the object.
- **A look at the running UI.** The finishing pass opens the UI at the sizes it ships, then reports by `file:line`.

## Use it

It loads itself before and after UI work. To run one pass:

| Command                 | Pass                                                                                 |
| ----------------------- | ------------------------------------------------------------------------------------ |
| `/ui finish`            | The finishing pass on your UI changes: code, keyboard, states, text, and the render. |
| `/ui copy <target>`     | UI text.                                                                             |
| `/ui keyboard <target>` | Keyboard support and shortcuts.                                                      |
| `/ui a11y <target>`     | Accessibility.                                                                       |
| `/ui states <target>`   | Real data, errors, and edge cases.                                                   |
| `/ui visual <target>`   | Layout, type, color, and responsive design.                                          |
| `/ui frontend <target>` | Implementation in code.                                                              |

## Install

```bash
npx skills add sherifabdlnaby/skills --skill ui
```

The render check needs a dev server and the agent's browser or device tools; without them it reviews the code only. UI text also follows the [`coding`](../coding/README.md) skill, when it is
installed.

## Credits

**Distilled**: our own condensed rules, with ideas from these projects. We copied no text.

- [Impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus (Apache-2.0): UI text, states, visual design, and the defaults to refuse.
- [ui-craft](https://github.com/educlopez/ui-craft) by Eduardo Calvo (MIT): accessibility.
- [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines) by Vercel (MIT): frontend implementation and forms.
