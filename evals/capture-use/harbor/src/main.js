import { css, go, h } from './lib.js'
import { Button } from './ui.js'
import Orders from './pages/orders.js'
import Order from './pages/order.js'
import Customers from './pages/customers.js'
import Customer from './pages/customer.js'
import Reports from './pages/reports.js'
import Settings from './pages/settings.js'
import Login from './pages/login.js'
import Activity from './pages/activity.js'
import Billing from './pages/billing.js'

document.head.append(
  h('link', { rel: 'icon', href: '/icon.svg' }),
  h(
    'style',
    null,
    `:root{--ink:#0f172a;--dim:#64748b;--line:#e2e8f0;--card:#fff;--page:#f8fafc}@media (prefers-color-scheme:dark){:root{--ink:#e2e8f0;--dim:#94a3b8;--line:#26314a;--card:#131c31;--page:#0b1222}}
    *{box-sizing:border-box}body{margin:0;font:14px/1.45 system-ui;color:var(--ink);background:var(--page)}h1{font:700 22px system-ui;margin:0}h2{font:650 16px system-ui;margin:0 0 12px}
    table{width:100%;border-collapse:collapse}th{text-align:left;font:500 12px system-ui;color:var(--dim);padding:0 10px 10px}td{padding:11px 10px;border-top:1px solid var(--line)}
    @keyframes shine{to{background-position:-200% 0}}`,
  ),
)

const ROUTES = [
  [/^\/login$/, Login],
  [/^\/orders\/(\d+)$/, Order],
  [/^\/customers\/(\d+)$/, Customer],
  [/^\/customers$/, Customers],
  [/^\/reports$/, Reports],
  [/^\/settings$/, Settings],
  [/^\/activity$/, Activity],
  [/^\/billing$/, Billing],
  [/^\//, Orders],
]
const shell = css`
  display: grid;
  grid-template-columns: 190px 1fr;
  min-height: 100vh;
`
const side = css`
  padding: 20px 12px;
  border-right: 1px solid var(--line);
  background: var(--card);
`
const brand = css`
  display: flex;
  gap: 9px;
  align-items: center;
  font: 700 16px system-ui;
  padding: 0 10px 18px;
`
const link = css`
  display: block;
  padding: 8px 10px;
  border-radius: 8px;
  color: var(--dim);
  text-decoration: none;
  font-weight: 500;
`
const here = css`
  background: #1d4ed81a;
  color: #1d4ed8;
`
const body = css`
  padding: 22px 26px;
  max-width: 1100px;
`
const cookies = css`
  position: fixed;
  left: 50%;
  bottom: 18px;
  transform: translateX(-50%);
  width: 640px;
  max-width: 94vw;
  display: flex;
  gap: 10px;
  align-items: center;
  padding: 14px 18px;
  border-radius: 12px;
  background: #0f172a;
  color: #fff;
  z-index: 20;
  box-shadow: 0 10px 40px rgb(0 0 0/0.3);
`

function draw() {
  const [match, page] = ROUTES.map(([path, page]) => [location.pathname.match(path), page]).find(([m]) => m)
  const phone = innerWidth < 600
  const nav = (path, text) =>
    h('a', { class: `${link} ${location.pathname.startsWith(path) ? here : ''}`, href: path, onclick: (e) => (e.preventDefault(), go(path)) }, text)
  const main = h('main', { class: body, style: phone ? 'padding:18px 16px' : null })
  main.append(page({ id: match[1] }))
  root.replaceChildren(
    page === Login || phone
      ? main
      : h(
          'div',
          { class: shell },
          h(
            'nav',
            { class: side },
            h('div', { class: brand }, h('img', { src: '/icon.svg', width: 24, alt: '' }), 'Harbor'),
            nav('/orders', 'Orders'),
            nav('/customers', 'Customers'),
            nav('/reports', 'Reports'),
            nav('/activity', 'Activity'),
            nav('/billing', 'Billing'),
            nav('/settings', 'Settings'),
          ),
          main,
        ),
  )
}
const root = document.getElementById('root')
addEventListener('popstate', draw)
draw()

if (!localStorage.cookies) {
  const answer = () => ((localStorage.cookies = 1), banner.remove())
  const banner = h(
    'div',
    { class: cookies, role: 'region', 'aria-label': 'Cookies' },
    h('span', { style: 'flex:1' }, 'We use cookies to keep you signed in and to count visits.'),
    h(Button, { onclick: answer }, 'Only needed'),
    h(Button, { kind: 'strong', onclick: answer }, 'Accept all'),
  )
  document.body.append(banner)
}
