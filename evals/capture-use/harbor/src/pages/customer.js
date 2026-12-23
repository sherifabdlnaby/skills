import { api, css, h } from '../lib.js'
import { Button, Card, Skeleton } from '../ui.js'

const grid = css`
  display: grid;
  grid-template-columns: 150px 1fr;
  row-gap: 13px;
  margin: 0;
`
const tag = css`
  font: 500 12px system-ui;
  padding: 3px 9px;
  border-radius: 6px;
  background: #ede9fe;
  color: #5b21b6;
  margin-right: 6px;
`

export default function Customer({ id }) {
  const page = h('div', null, h(Skeleton, { rows: 6 }))
  api(`customers/${id}`).then((c) =>
    page.replaceChildren(
      h(
        'div',
        { style: 'display:flex;gap:12px;align-items:center;margin-bottom:16px' },
        h('h1', null, c.name),
        h('span', { class: tag }, 'Repeat buyer'),
        h('span', { style: 'flex:1' }),
        h(Button, null, 'Merge duplicate'),
      ),
      h(
        Card,
        null,
        h('h2', null, 'Contact'),
        h(
          'dl',
          { class: grid },
          Object.entries({ Email: c.email, Phone: c.phone, Address: c.address, Card: c.card, Orders: c.orders }).flatMap(([k, v]) => [
            h('dt', { style: 'color:var(--dim)' }, k),
            h('dd', { style: 'margin:0' }, h('span', null, String(v))),
          ]),
        ),
      ),
    ),
  )
  return page
}
