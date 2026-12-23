import { h } from '../lib.js'
import { Button, Card } from '../ui.js'

export default function Billing() {
  return h(
    'div',
    null,
    h('h1', { style: 'margin-bottom:16px' }, 'Billing'),
    h(
      Card,
      { style: 'max-width:560px' },
      h('h2', null, 'Pay for the Pro plan'),
      h('p', null, '€29.00 per month. Cancel any time.'),
      h('iframe', { src: '/card.html', title: 'Card details', style: 'width:100%;height:190px;border:1px solid var(--line);border-radius:10px' }),
      h('div', { style: 'margin-top:16px' }, h(Button, { kind: 'strong' }, 'Pay €29.00')),
    ),
  )
}
