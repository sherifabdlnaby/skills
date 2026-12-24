import { api, css, go, h, money } from '../lib.js'
import { Button, Card, Skeleton, State, say } from '../ui.js'
import { refund } from './refund.js'

const head = css`
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
`
const chip = css`
  font: 500 13px system-ui;
  padding: 5px 12px;
  border-radius: 99px;
  border: 1px solid var(--line);
  background: var(--card);
  color: var(--ink);
  cursor: pointer;
`
const on = css`
  background: #0f172a;
  color: #fff;
  border-color: #0f172a;
`
const menu = css`
  position: absolute;
  right: 0;
  top: 34px;
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 10px;
  padding: 6px;
  box-shadow: 0 12px 30px rgb(0 0 0/0.18);
  z-index: 3;
  width: 170px;
`
const item = css`
  display: block;
  width: 100%;
  text-align: left;
  border: 0;
  background: none;
  padding: 8px 10px;
  border-radius: 6px;
  font: 500 13px system-ui;
  color: var(--ink);
  cursor: pointer;
`
const late = css`
  color: #b45309;
  font-weight: 600;
`

export default function Orders() {
  const live = h('span', { style: 'color:var(--dim);font-size:12px' }, 'Updated just now')
  const started = Date.now()
  setInterval(() => (live.textContent = `Updated ${Math.round((Date.now() - started) / 1000)} s ago`), 1000)
  const body = h('div', null, h(Skeleton, { rows: 9 }))
  let shown = 'All'
  const chips = h('div', { class: head, role: 'group', 'aria-label': 'Filter' })
  let list = []
  const draw = () => {
    chips.replaceChildren(
      ...['All', 'Stuck', 'Paid', 'Shipped', 'Refunded'].map((name) =>
        h(
          'button',
          { class: `${chip} ${name === shown ? on : ''}`, 'aria-pressed': String(name === shown), onclick: () => ((shown = name), draw()) },
          name === 'Stuck' ? `Stuck ${list.filter((o) => o.state === 'Stuck').length}` : name,
        ),
      ),
    )
    body.replaceChildren(
      h(
        'table',
        null,
        h(
          'tr',
          null,
          ['Order', 'Customer', 'Status', 'Carrier', 'Waiting', 'Total', ''].map((t) => h('th', null, t)),
        ),
        list.filter((o) => shown === 'All' || o.state === shown).map(row),
      ),
    )
  }
  const row = (o) => {
    const cell = h('td', { style: 'position:relative;text-align:right' })
    const open = () => {
      const old = document.querySelector(`.${menu}`)
      old?.remove()
      if (old?.parentNode === cell) return
      cell.append(
        h(
          'div',
          { class: menu, role: 'menu' },
          [
            ['Open', () => go(`/orders/${o.id}`)],
            ['Change carrier', () => {}],
            ['Refund', () => refund(o)],
          ].map(([t, act]) => h('button', { class: item, role: 'menuitem', onclick: () => (cell.lastChild.remove(), act()) }, t)),
        ),
      )
    }
    cell.append(h(Button, { 'aria-label': `Actions for order ${o.id}`, onclick: open }, '⋯'))
    return h(
      'tr',
      null,
      h('td', null, h('b', null, `#${o.id}`)),
      h('td', null, o.customer),
      h('td', null, h(State, { value: o.state })),
      h('td', null, o.carrier),
      h('td', { class: o.state === 'Stuck' ? late : '' }, `${o.hours} h`),
      h('td', null, money(o.total)),
      cell,
    )
  }
  api('orders').then((answer) => ((list = answer), draw()))
  return h(
    'div',
    null,
    h(
      'div',
      { class: head },
      h('h1', null, 'Orders'),
      live,
      h('span', { style: 'flex:1' }),
      h(Button, { onclick: () => say('Export started. We email you the file.', 2000) }, 'Export'),
      h(Button, { kind: 'strong' }, 'New order'),
    ),
    chips,
    h(Card, null, body),
  )
}
