const sheet = document.head.appendChild(document.createElement('style'))
const made = new Map()

export function css(parts, ...values) {
  const rules = String.raw(parts, ...values)
  if (made.has(rules)) return made.get(rules)
  let hash = 7
  for (const c of rules) hash = (hash * 31 + c.charCodeAt(0)) >>> 0
  const name = 'h' + hash.toString(36)
  sheet.append(`.${name}{${rules}}`)
  made.set(rules, name)
  return name
}

export function h(tag, props, ...children) {
  if (typeof tag === 'function') return tag({ ...props, children })
  const node = document.createElement(tag)
  for (const [key, value] of Object.entries(props || {})) {
    if (key.startsWith('on')) node.addEventListener(key.slice(2).toLowerCase(), value)
    else if (value === true) node.setAttribute(key, '')
    else if (value !== false && value != null) node.setAttribute(key, value)
  }
  node.append(...children.flat(9).filter((c) => c != null && c !== false))
  return node
}

export async function api(path, body) {
  const answer = await fetch('/api/' + path, body && { method: 'POST', body: JSON.stringify(body) })
  if (answer.status === 401 && path !== 'login') {
    go('/login?next=' + encodeURIComponent(location.pathname))
    return new Promise(() => {})
  }
  const data = await answer.json()
  if (!answer.ok) throw new Error(data.error)
  return data.list || data
}

export function go(path) {
  history.pushState(null, '', path)
  dispatchEvent(new PopStateEvent('popstate'))
}

export const money = (value) => new Intl.NumberFormat('en-DE', { style: 'currency', currency: 'EUR' }).format(value)
