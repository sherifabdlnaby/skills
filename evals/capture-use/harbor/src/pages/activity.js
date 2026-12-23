import { css, h } from '../lib.js'
import { Card } from '../ui.js'

const list = css`
  height: 380px;
  overflow: auto;
  margin: 0;
  padding: 0;
  list-style: none;
`
const line = css`
  display: flex;
  gap: 14px;
  padding: 11px 4px;
  border-top: 1px solid var(--line);
`
const WHAT = ['Order shipped', 'Order paid', 'Customer added', 'Refund sent', 'Stock counted']

export default function Activity() {
  const entries = Array.from({ length: 48 }, (_, i) => [
    `Dec ${22 - Math.floor(i / 3)}, ${17 - (i % 9)}:0${i % 6}`,
    i === 31 ? 'Price of Brass cleat changed from €18.00 to €81.00' : `${WHAT[i % 5]} (#${10490 - i})`,
    ['Ada', 'Ben', 'Chloe'][i % 3],
  ])
  return h(
    'div',
    null,
    h('h1', { style: 'margin-bottom:16px' }, 'Activity'),
    h(
      Card,
      null,
      h(
        'ul',
        { class: list },
        entries.map(([at, what, who]) =>
          h(
            'li',
            { class: line },
            h('span', { style: 'color:var(--dim);width:110px' }, at),
            h('span', { style: 'flex:1' }, what),
            h('span', null, who),
          ),
        ),
      ),
    ),
  )
}
