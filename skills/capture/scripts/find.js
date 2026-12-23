window.capture ||= (() => {
  const inside = (e) => e.shadowRoot || (e.tagName === 'IFRAME' && e.contentDocument)
  const every = (root) => [...root.querySelectorAll('*')].flatMap((e) => (inside(e) ? [e, ...every(inside(e))] : [e]))
  const tidy = (text) => (text || '').replace(/\s+/g, ' ').trim()
  const says = (e) => tidy(e.shadowRoot ? e.shadowRoot.textContent.replace(e.shadowRoot.querySelector('style')?.textContent, '') : e.textContent)
  const named = (e) =>
    tidy(e.getAttribute('aria-label') || e.placeholder || e.alt || (/^(submit|button)$/.test(e.type) && e.tagName === 'INPUT' ? e.value : ''))
  const seen = (e) => {
    const r = e.getBoundingClientRect()
    return (r.width || r.height) && getComputedStyle(e).visibility !== 'hidden' && !/^(SCRIPT|STYLE|OPTION)$/.test(e.tagName)
  }
  const unquoted = (text) => text.trim().replace(/^(["'])(.*)\1$/s, '$2')
  const holds = (e, text) => [says(e), named(e)].some((s) => s.toLowerCase().includes(text))

  function byText(root, wanted) {
    const text = tidy(unquoted(wanted)).toLowerCase()
    if (!text) return []
    const hits = every(root).filter((e) => holds(e, text) && seen(e))
    const inner = hits.filter((e) => !hits.some((o) => o !== e && (e.contains(o) || e.shadowRoot?.contains(o))))
    const whole = (e) => says(e).toLowerCase() === text || named(e).toLowerCase() === text
    const exact = inner.filter(whole)
    return exact.length ? exact : inner
  }

  const within = (root, css) => [root, ...every(root).flatMap((e) => inside(e) || [])].flatMap((r) => [...r.querySelectorAll(css)])

  function after(e, css) {
    e.setAttribute('data-from-here', '')
    const found = within(e.getRootNode(), `[data-from-here]${css}`)
    e.removeAttribute('data-from-here')
    return found
  }

  function byCss(root, css) {
    const [first, ...parts] = css.split(/:(?:has-text|contains)\(\s*(["'])(.*?)\1\s*\)/s)
    let found = first.trim() ? (root === document ? within(root, first) : after(root, ' ' + first)) : every(root)
    for (let i = 0; i < parts.length; i += 3) {
      const text = tidy(parts[i + 1]).toLowerCase()
      found = found.filter((e) => holds(e, text))
      if (!i && !first.trim()) found = found.filter((e) => !found.some((o) => o !== e && e.contains(o)))
      if (parts[i + 2].trim()) found = found.flatMap((e) => after(e, parts[i + 2]))
    }
    return found.length || !/^(tr|li)$/.test(first.trim()) || parts.length < 3 ? [...new Set(found)] : rowsWith(root, parts[1])
  }

  function rowsWith(root, text) {
    const like = (a, b) => a !== b && a.tagName === b.tagName && a.className === b.className
    const row = (e) => {
      for (let up = e; up && up.parentElement; up = up.parentElement)
        if ([...up.parentElement.children].some((o) => like(o, up)) && up.children.length > 1) return up
      return null
    }
    return [...new Set(byText(root, text).map(row).filter(Boolean))]
  }

  const FIELD = 'input:not([type=hidden]), textarea, select, [contenteditable]:not([contenteditable=false])'
  const field = (e) => (e.matches(FIELD) ? e : e.control || near(e, FIELD)[0])

  const PSEUDO = /^(:|[a-z-]+\()/

  const AND = / & (?=text=|[#.[]|[a-z]+[:.#[])/
  const find = (root, part) => (/^text=/.test(part) ? byText(root, part.slice(5)) : byCss(root, part)).filter(seen)
  const near = (e, part) => {
    let found = find(e, part)
    for (let up = above(e), far = 0; !found.length && up && up !== document.body && far < 4; up = above(up), far++) found = find(up, part)
    return found
  }
  const one = (spec) => {
    const [first, ...rest] = spec.split(/\s*>>\s*/)
    const found = rest.reduce(
      (from, part) => (/^nth=-?\d+$/.test(part) ? [from.at(+part.slice(4))].filter(Boolean) : [...new Set(from.flatMap((e) => near(e, part)))]),
      find(document, first),
    )
    const free = found.filter((e) => !covered(e))
    return free.length ? free : found
  }

  function covered(e) {
    const r = e.getBoundingClientRect(),
      [x, y] = [r.left + r.width / 2, r.top + r.height / 2],
      root = e.getRootNode()
    if (x < 0 || y < 0 || x >= e.ownerDocument.defaultView.innerWidth || y >= e.ownerDocument.defaultView.innerHeight) return false
    const top = root.elementFromPoint(x, y)
    return !!top && !top.contains(e) && !e.contains(top) && floating(top, e)
  }

  function floating(top, e) {
    for (let up = top; up; up = above(up)) {
      if (up.contains(e)) return false
      if (/fixed|absolute/.test(getComputedStyle(up).position)) return !banner(up)
    }
    return false
  }

  const BANNER = /\b(cookies?|consent|gdpr)\b/i
  const floats = (e) => /fixed|sticky/.test(getComputedStyle(e).position)
  const ANSWER = /\b(accept|agree|allow|reject|decline|deny|necessary|needed|essential|got it|ok|okay|understood)\b/i
  const answers = (e) =>
    every(e).some((b) => b.matches('button, a, [role=button], input[type=button], input[type=submit]') && ANSWER.test(says(b) || named(b)))
  const banner = (e) => floats(e) && seen(e) && says(e).length < 2000 && BANNER.test(says(e)) && answers(e)
  const banners = () => every(document).filter(banner)
  const gone = new Set()

  const above = (e) => e.parentElement || e.getRootNode().host || e.ownerDocument.defaultView.frameElement

  function box(e) {
    let r = e.getBoundingClientRect()
    if (/^T[DH]$/.test(e.tagName) && e.innerText.trim()) {
      const range = document.createRange()
      range.selectNodeContents(e)
      r = range.getBoundingClientRect()
    }
    let [left, top] = [r.left, r.top]
    for (let frame = e.ownerDocument.defaultView.frameElement; frame; frame = frame.ownerDocument.defaultView.frameElement) {
      const at = frame.getBoundingClientRect()
      left += at.left + frame.clientLeft
      top += at.top + frame.clientTop
    }
    return { left, top, right: left + r.width, bottom: top + r.height }
  }

  function row(e) {
    const up = e.closest('tr, li, [role=row], [role=listitem]')
    if (!up) return null
    const r = box(up)
    return r.bottom - r.top <= 120 ? [r.left, r.top, r.right - r.left, r.bottom - r.top] : null
  }

  function reveal(e) {
    for (let up = above(e); up && up !== document.body && up !== document.documentElement; up = above(up)) {
      const scrolls = /auto|scroll|hidden/.test(getComputedStyle(up).overflow) || up === up.ownerDocument.scrollingElement
      if (!scrolls) continue
      const [r, view] = [box(e), up === up.ownerDocument.documentElement ? box(up.ownerDocument.defaultView.frameElement) : box(up)]
      const off = (low, high, start, end) => (low >= start - 1 && high <= end + 1 ? 0 : (low + high - start - end) / 2)
      if (up.scrollHeight > up.clientHeight + 1) up.scrollTop += off(r.top, r.bottom, view.top, view.bottom)
      if (up.scrollWidth > up.clientWidth + 1) up.scrollLeft += off(r.left, r.right, view.left, view.right)
    }
  }

  return {
    covered,
    region(spec, labelled, group, typing) {
      for (let cut = spec.length; cut > 0; cut = labelled ? spec.lastIndexOf(':', cut - 1) : -1) {
        if (labelled && PSEUDO.test(spec.slice(cut + 1))) continue
        let parts
        try {
          parts = spec.slice(0, cut).split(AND).map(one)
          if (typing) parts = parts.map((part) => part.map(field).filter(Boolean))
        } catch {
          continue
        }
        if (parts.some((part) => !part.length)) continue
        const found = parts.flat()
        reveal(found[0])
        const boxes = (group ? found : parts.map((part) => part[0])).map(box)
        const x = Math.min(...boxes.map((r) => r.left)),
          y = Math.min(...boxes.map((r) => r.top))
        return {
          box: [x, y, Math.max(...boxes.map((r) => r.right)) - x, Math.max(...boxes.map((r) => r.bottom)) - y],
          text: spec.slice(cut + 1),
          count: found.length,
          banner: [...gone].some((b) => b.contains(found[0])) ? 'gone' : banners().some((b) => b.contains(found[0])) ? 'here' : '',
          options: found[0].tagName === 'SELECT',
          row: row(found[0]),
        }
      }
      return null
    },
    choose(spec, wanted) {
      const list = field(one(spec)[0]),
        text = tidy(wanted).toLowerCase()
      const option =
        [...list.options].find((o) => tidy(o.text).toLowerCase() === text) || [...list.options].find((o) => tidy(o.text).toLowerCase().includes(text))
      if (!option) return [...list.options].map((o) => tidy(o.text))
      list.value = option.value
      for (const kind of ['input', 'change']) list.dispatchEvent(new Event(kind, { bubbles: true }))
      return null
    },
    restore() {
      for (const e of gone) for (const name of ['opacity', 'pointer-events']) e.style.removeProperty(name)
      gone.clear()
    },
    clear() {
      const found = banners()
      for (const e of found) {
        gone.add(e)
        e.style.setProperty('opacity', '0', 'important')
        e.style.setProperty('pointer-events', 'none', 'important')
      }
      return found.length
    },
    dialog() {
      const open = every(document).filter(
        (e) => e.matches('[role=dialog], [role=alertdialog], dialog[open], [aria-modal=true]') && seen(e) && !covered(e),
      )
      const last = open.at(-1)
      if (!last) return null
      const r = box(last)
      const [w, h] = [r.right - r.left, r.bottom - r.top]
      return w * h < innerWidth * innerHeight * 0.8 ? [r.left, r.top, w, h] : null
    },
    frames: () => every(document).filter((e) => e.tagName === 'IFRAME' && seen(e) && !e.contentDocument).length,
    offers() {
      const kinds = 'button, a, input, select, textarea, summary, label, h1, h2, h3, th, [role]:not([role=presentation])'
      const list = every(document).filter(
        (e) => (!e.children.length || e.matches(kinds)) && !/^(SCRIPT|STYLE)$/.test(e.tagName) && seen(e) && !covered(e),
      )
      const texts = (some) => [...new Set(some.map((e) => says(e) || named(e)).filter((t) => t && t.length <= 40))]
      return { controls: texts(list.filter((e) => e.matches(kinds))).slice(0, 200), all: texts(list).slice(0, 1500) }
    },
  }
})()
