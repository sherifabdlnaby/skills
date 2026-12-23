import { css, h, money } from '../lib.js'
import { Card } from '../ui.js'

const DAYS = [310, 342, 298, 365, 402, 388, 420, 455, 431, 470, 118, 92, 405, 498]
const legend = css`
  display: flex;
  gap: 18px;
  color: var(--dim);
  font-size: 12px;
  margin-top: 8px;
`

export default function Reports() {
  const canvas = h('canvas', { width: 1560, height: 520, style: 'width:100%;display:block', 'aria-label': 'Sales per day, December 1 to 14' })
  const ink = canvas.getContext('2d')
  const top = Math.max(...DAYS)
  DAYS.forEach((value, i) => {
    const tall = (value / top) * 420
    ink.fillStyle = '#3b82f6'
    ink.beginPath()
    ink.roundRect(20 + i * 110, 460 - tall, 74, tall, 10)
    ink.fill()
    ink.fillStyle = '#64748b'
    ink.font = '24px system-ui'
    ink.textAlign = 'center'
    ink.fillText(`Dec ${i + 1}`, 57 + i * 110, 500)
  })
  return h(
    'div',
    null,
    h('h1', { style: 'margin-bottom:16px' }, 'Reports'),
    h(
      Card,
      null,
      h('h2', null, 'Sales per day'),
      canvas,
      h('div', { class: legend }, h('span', null, `Best day ${money(4980)}`), h('span', null, `Total ${money(DAYS.reduce((a, b) => a + b) * 10)}`)),
    ),
  )
}
