import { api, css, h, money } from '../lib.js'
import { Button, Field, dialog, say } from '../ui.js'

const foot = css`
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 18px;
`

export function refund(order) {
  const reason = h(
    Field,
    { label: 'Reason', as: 'select' },
    ['Arrived damaged', 'Never arrived', 'Wrong item', 'Changed their mind'].map((r) => h('option', null, r)),
  )
  const send = h(
    Button,
    {
      kind: 'danger',
      onclick: async () => {
        send.textContent = 'Refunding…'
        send.disabled = true
        await api('refund', { id: order.id, reason: reason.querySelector('select').value })
        box.remove()
        say(`Refunded ${money(order.total)} to ${order.customer}`)
      },
    },
    `Refund ${money(order.total)}`,
  )
  const box = dialog(
    `Refund order #${order.id}`,
    h('p', null, `${order.customer} gets the money back in 3 to 5 days.`),
    reason,
    h(Field, { label: 'Note for the customer', placeholder: 'Optional' }),
    h('div', { class: foot }, h(Button, { onclick: () => box.remove() }, 'Cancel'), send),
  )
}
