import { api, css, h, money } from '../lib.js'
import { Button, Card, Skeleton, State } from '../ui.js'
import { refund } from './refund.js'

const line = css`
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 0;
  border-bottom: 1px solid var(--line);
`
const sum = css`
  display: flex;
  justify-content: space-between;
  padding-top: 14px;
  font: 700 16px system-ui;
`

export default function Order({ id }) {
  const page = h('div', null, h('h1', null, `Order #${id}`), h(Skeleton, { rows: 5 }))
  api(`orders/${id}`).then((o) =>
    page.replaceChildren(
      h(
        'div',
        { style: 'display:flex;gap:12px;align-items:center;margin-bottom:16px;flex-wrap:wrap' },
        h('h1', null, `Order #${o.id}`),
        h(State, { value: o.state }),
        h('span', { style: 'flex:1' }),
        h(Button, { onclick: () => refund(o) }, 'Refund'),
      ),
      h(
        Card,
        null,
        h('h2', null, 'Items'),
        o.lines.map((l, i) =>
          h(
            'div',
            { class: line },
            h('span', { style: 'flex:1' }, l.name),
            h('stock-badge', { left: [40, 3, 12][i] }),
            h('span', { style: 'color:var(--dim)' }, `${l.count} × ${money(l.price)}`),
            h('b', { style: 'width:74px;text-align:right' }, money(l.count * l.price)),
          ),
        ),
        h('div', { class: sum }, h('span', null, 'Total'), h('span', null, money(o.total))),
      ),
    ),
  )
  return page
}
