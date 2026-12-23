import { css, h } from '../lib.js'
import { Button, Card, Field } from '../ui.js'

const stack = css`
  display: grid;
  gap: 18px;
  max-width: 640px;
`
const row = css`
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 10px 0;
`
const hint = css`
  position: absolute;
  left: 0;
  top: 26px;
  width: 230px;
  background: #0f172a;
  color: #fff;
  padding: 9px 12px;
  border-radius: 8px;
  font-size: 12px;
  z-index: 2;
`

const Switch = ({ label, note, on }) => {
  const help = h(
    'span',
    {
      style:
        'position:relative;cursor:help;border:1px solid var(--line);border-radius:50%;width:18px;height:18px;text-align:center;font-size:11px;line-height:16px',
      'aria-label': `About ${label}`,
      onmouseenter: () => help.append(h('span', { class: hint, role: 'tooltip' }, note)),
      onmouseleave: () => help.lastChild.remove(),
    },
    '?',
  )
  return h(
    'div',
    { class: row },
    h('span', null, label),
    help,
    h('span', { style: 'flex:1' }),
    h('input', { type: 'checkbox', role: 'switch', checked: on, 'aria-label': label }),
  )
}

export default function Settings() {
  return h(
    'div',
    null,
    h('h1', { style: 'margin-bottom:16px' }, 'Settings'),
    h(
      'div',
      { class: stack },
      h(
        Card,
        null,
        h('h2', null, 'Shop'),
        h(Field, { label: 'Name', value: 'Harbor Supplies' }),
        h(Field, { label: 'Support email', value: 'help@harbor.test' }),
        h(Field, { label: 'Currency', value: 'EUR' }),
      ),
      h(
        Card,
        null,
        h('h2', null, 'Notifications'),
        h(Switch, { label: 'Stuck orders', note: 'We tell you when a carrier has not moved an order for 24 hours.', on: true }),
        h(Switch, { label: 'Low stock', note: 'We tell you when fewer than 5 are left.', on: true }),
        h(Switch, { label: 'Weekly summary', note: 'Sales and refunds, each Monday.' }),
      ),
      h(
        Card,
        null,
        h('h2', null, 'Shipping'),
        h(Field, { label: 'Default carrier', value: 'DHL' }),
        h(Field, { label: 'Free shipping from', value: '80' }),
        h(Field, { label: 'Return address', value: '4 Kaistrasse, 20457 Hamburg' }),
      ),
      h(
        Card,
        { style: 'border-color:#fca5a5' },
        h('h2', { style: 'color:#b91c1c' }, 'Danger zone'),
        h(
          'div',
          { class: row },
          h('span', { style: 'flex:1' }, 'Close the shop for good. Open orders are cancelled.'),
          h(Button, { kind: 'danger' }, 'Close shop'),
        ),
      ),
    ),
  )
}
