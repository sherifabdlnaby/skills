# ui

*Interfaces that work from the keyboard, hold up with real data, and say only what the person needs.*

[All skills](../) | [SKILL.md](SKILL.md)

Agents over-build UI: a subtitle under every heading, a toast after every click, a hand-built menu that traps focus. This skill sets the rules before UI work starts and checks the result after.

## What you get

- **Your design system first.** The project's tokens and components, then native elements, then its accessible primitive library, before a hand-built widget.
- **Every state designed**: loading, empty, error, partial, and long content, not only the happy path.
- **Waiting that does not flicker.** No spinner flash, no blank table on a refresh, buttons that keep their width while they work.
- **Data shown for people**: money in its own currency, dates that do not shift by a day, unknown values that are not zero, tables that keep their sort.
- **Full keyboard support**: tab order, focus that goes to a named place after a close or a delete, Escape, shortcuts, selection.
- **Accessibility built in**: names, contrast, reduced motion, and target sizes.
- **Less text and less motion.** Each word, element, and animation must earn its place.
- **An audit with checklists.** The same pass finishes your own change or audits a whole screen: a code sweep, a checklist per topic, a look at the running UI, then a report by `file:line`.

## Use it

It loads itself before and after UI work. To run one pass:

| Command                 | Pass                                                                              |
| ----------------------- | --------------------------------------------------------------------------------- |
| `/ui finish`            | The audit on your UI changes: code, states, data, keyboard, text, and the render. |
| `/ui audit <target>`    | The same audit on a screen, a flow, or the app.                                   |
| `/ui states <target>`   | Loading, waiting, errors, toasts, and edge cases.                                 |
| `/ui data <target>`     | Numbers, money, dates, truncation, and tables.                                    |
| `/ui keyboard <target>` | Keyboard support, focus, selection, and shortcuts.                                |
| `/ui copy <target>`     | UI text.                                                                          |
| `/ui visual <target>`   | Layout, type, color, and responsive design.                                       |
| `/ui motion <target>`   | Animation, hover, tooltips, and gestures.                                         |
| `/ui widgets <target>`  | Charts, splitters, editors, canvases, players, and streamed AI output.            |
| `/ui a11y <target>`     | Accessibility.                                                                    |
| `/ui frontend <target>` | URL state, images, performance, and hydration.                                    |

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
- [Skills](https://github.com/batuhankarasakal/Skills) by Batuhan Karasakal (MIT): wait timing, data and dates, focus destinations, responsive rules, motion, and specialized widgets.
