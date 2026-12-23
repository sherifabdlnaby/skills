import { css, h } from './lib.js'

const button = css`
  font: 600 13px system-ui;
  padding: 7px 13px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: var(--card);
  color: var(--ink);
  cursor: pointer;
`
const strong = css`
  background: #1d4ed8;
  border-color: #1d4ed8;
  color: #fff;
`
const danger = css`
  background: #b91c1c;
  border-color: #b91c1c;
  color: #fff;
`
export const Button = ({ kind, children, ...rest }) => h('button', { class: `${button} ${{ strong, danger }[kind] || ''}`, ...rest }, children)

const card = css`
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 18px 20px;
`
export const Card = ({ children, ...rest }) => h('section', { class: card, ...rest }, children)

const bone = css`
  height: 14px;
  border-radius: 7px;
  margin: 21px 0;
  background: linear-gradient(90deg, var(--line), var(--page), var(--line)) 0 0/200% 100%;
  animation: shine 1.2s linear infinite;
`
export const Skeleton = ({ rows }) =>
  h(
    'div',
    { 'aria-busy': 'true' },
    Array.from({ length: rows }, () => h('div', { class: bone })),
  )

const TONES = { Paid: '#1d4ed8', Shipped: '#15803d', Stuck: '#b45309', Refunded: '#6b7280' }
const pill = css`
  display: inline-block;
  padding: 2px 9px;
  border-radius: 99px;
  font: 600 12px/18px system-ui;
`
export const State = ({ value }) => h('span', { class: pill, style: `color:${TONES[value]};background:${TONES[value]}1c` }, value)

const field = css`
  display: block;
  font: 500 13px system-ui;
  margin: 12px 0;
`
const input = css`
  display: block;
  width: 100%;
  margin-top: 5px;
  padding: 9px 11px;
  border: 1px solid var(--line);
  border-radius: 8px;
  font: 14px system-ui;
  background: var(--card);
  color: var(--ink);
`
export const Field = ({ label, as = 'input', children, ...rest }) =>
  h('label', { class: field }, label, h(as, { class: input, ...rest }, children || []))

const veil = css`
  position: fixed;
  inset: 0;
  background: rgb(10 15 30/0.5);
  display: grid;
  place-items: center;
  z-index: 9;
`
const box = css`
  width: 420px;
  max-width: 92vw;
  background: var(--card);
  border-radius: 14px;
  padding: 22px 24px;
  box-shadow: 0 20px 60px rgb(0 0 0/0.35);
`
export function dialog(title, ...children) {
  const node = h('div', { class: veil }, h('div', { class: box, role: 'dialog', 'aria-label': title }, h('h2', null, title), children))
  document.body.append(node)
  return node
}

const toast = css`
  position: fixed;
  right: 20px;
  bottom: 20px;
  background: #0f172a;
  color: #fff;
  padding: 12px 16px;
  border-radius: 10px;
  font: 500 13px system-ui;
  z-index: 10;
`
export function say(text, ms) {
  const node = h('div', { class: toast, role: 'status' }, text)
  document.body.append(node)
  if (ms) setTimeout(() => node.remove(), ms)
}

customElements.define(
  'stock-badge',
  class extends HTMLElement {
    connectedCallback() {
      const root = this.attachShadow({ mode: 'open' })
      const left = +this.getAttribute('left')
      root.innerHTML = `<style>b{font:600 12px/20px system-ui;padding:0 8px;border-radius:6px;background:${left < 5 ? '#fee2e2;color:#991b1b' : '#dcfce7;color:#166534'}}</style><b>${left < 5 ? `Only ${left} left` : 'In stock'}</b>`
    }
  },
)
