import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { extname, join, normalize } from 'node:path'

const [folder = 'src', port = 5173] = process.argv.slice(2)
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.svg': 'image/svg+xml' }
const later = (ms) => new Promise((done) => setTimeout(done, ms))
const NAMES = ['Ada Park', 'Ben Ortiz', 'Chloe Wu', 'Dev Rao', 'Ella Kim', 'Finn Moss', 'Gus Hale', 'Hana Sato', 'Ivo Lind', 'June Abe']
const customers = NAMES.map((name, i) => ({
  id: 11 + i,
  name,
  email: name.toLowerCase().replace(' ', '.') + '@mail.test',
  phone: `+49 30 5550 ${1000 + i * 137}`,
  card: `4242 •••• •••• ${4100 + i * 77}`,
  address: `${12 + i} Hafenstrasse, 20457 Hamburg`,
  orders: 2 + ((i * 7) % 9),
}))
const STATES = ['Paid', 'Shipped', 'Shipped', 'Paid', 'Stuck', 'Refunded', 'Shipped', 'Paid', 'Shipped', 'Stuck']
const orders = Array.from({ length: 24 }, (_, i) => ({
  id: 10490 - i,
  customer: NAMES[(i * 3) % 10],
  state: STATES[(i * 7 + 1) % 10],
  carrier: ['DHL', 'UPS', 'Hermes'][i % 3],
  hours: [2, 5, 31, 8, 52, 12][i % 6],
  lines: [
    { name: 'Rope, 20 m', count: 1 + (i % 2), price: 24 },
    { name: 'Brass cleat', count: 2, price: 18 },
    { name: 'Deck shoes', count: 1, price: 36 },
  ],
}))
for (const o of orders) o.total = o.lines.reduce((sum, l) => sum + l.count * l.price, 0)
orders.find((o) => o.id === 10477).total = 69
const refunds = new Map()

async function api(path, request) {
  if (path === '/api/login') {
    await later(300)
    let body = ''
    for await (const part of request) body += part
    const { email, password } = JSON.parse(body)
    return email === 'demo@harbor.test' && password === 'harbor-demo' ? { ok: true } : { status: 401, error: 'Wrong email or password' }
  }
  if (path.startsWith('/api/customers') && !/sid=demo/.test(request.headers.cookie || '')) return { status: 401, error: 'Sign in' }
  await later(path === '/api/orders' ? 900 : 500)
  if (path === '/api/orders') return orders.map((o) => ({ ...o, state: refunds.get(o.id) || o.state }))
  if (path === '/api/customers') return customers
  if (path === '/api/refund') {
    let body = ''
    for await (const part of request) body += part
    await later(900)
    return { ok: true, ...JSON.parse(body) }
  }
  const [, kind, id] = path.match(/^\/api\/(\w+)\/(\d+)$/) || []
  const found = { orders, customers }[kind]?.find((x) => x.id === +id)
  return found || { status: 404, error: 'Not found' }
}

createServer(async (request, response) => {
  const path = new URL(request.url, 'http://x').pathname
  if (path.startsWith('/api/')) {
    const { status = 200, ...rest } = await api(path, request).then((r) => (Array.isArray(r) ? { list: r } : r))
    const headers = { 'content-type': 'application/json' }
    if (path === '/api/login' && status === 200) headers['set-cookie'] = 'sid=demo; Path=/'
    return response.writeHead(status, headers).end(JSON.stringify(rest))
  }
  const file = extname(path) ? path : '/index.html'
  const root = new URL('.', import.meta.url).pathname
  for (const from of [folder, 'src'])
    try {
      const body = await readFile(join(root, from, normalize(file)))
      return response.writeHead(200, { 'content-type': TYPES[extname(file)] || 'text/plain', 'cache-control': 'no-store' }).end(body)
    } catch {}
  response.writeHead(404).end('Not found')
}).listen(+port, '127.0.0.1')
