import { api, go, h } from '../lib.js'
import { Card, Skeleton } from '../ui.js'

export default function Customers() {
  const body = h('div', null, h(Skeleton, { rows: 8 }))
  api('customers').then((list) =>
    body.replaceChildren(
      h(
        'table',
        null,
        h(
          'tr',
          null,
          ['Name', 'Email', 'Phone', 'Orders'].map((t) => h('th', null, t)),
        ),
        list.map((c) =>
          h(
            'tr',
            { style: 'cursor:pointer', onclick: () => go(`/customers/${c.id}`) },
            h('td', null, h('b', null, c.name)),
            h('td', null, c.email),
            h('td', null, c.phone),
            h('td', null, String(c.orders)),
          ),
        ),
      ),
    ),
  )
  return h('div', null, h('h1', { style: 'margin-bottom:16px' }, 'Customers'), h(Card, null, body))
}
