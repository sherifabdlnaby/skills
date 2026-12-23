async () => {
  const pause = (ms) => new Promise((done) => setTimeout(done, ms))
  const inside = (e) => e.shadowRoot || (e.tagName === 'IFRAME' && e.contentDocument && e.contentDocument.body && e.contentDocument)
  const every = (root) => [...root.querySelectorAll('*')].flatMap((e) => (inside(e) ? [e, ...every(inside(e))] : [e]))
  const above = (e) => e.parentElement || e.getRootNode().host || e.ownerDocument.defaultView?.frameElement
  const shown = (e) => {
    const r = e.getBoundingClientRect()
    return (r.width || r.height) && getComputedStyle(e).visibility !== 'hidden'
  }
  const words = (e) => (e.innerText || e.value || e.getAttribute('aria-label') || '').trim()

  const BUSY = '[aria-busy=true], [role=progressbar]:not([aria-valuenow]), [class*=skeleton i], [class*=shimmer i], [class*=spinner i], [class*=placeholder i]'
  const endless = (e) => e.getAnimations({ subtree: true }).some((a) => a.effect?.getComputedTiming().endTime === Infinity)
  const WORKING = /^\w+ing( \w+)?\s*(\u2026|\.\.\.)$/i
  const loading = () =>
    document.readyState !== 'complete' ||
    every(document).some((e) => !e.children.length && WORKING.test(words(e)) && shown(e)) ||
    every(document).some((e) => e.matches(BUSY) && shown(e) && (e.matches('[aria-busy=true], [role=progressbar]') || endless(e) || !words(e))) ||
    [...document.images].some((i) => !i.complete && i.loading !== 'lazy')
  const quiet = async () => {
    let last = performance.now()
    const watch = new MutationObserver(() => (last = performance.now()))
    watch.observe(document, { subtree: true, childList: true, characterData: true, attributes: true })
    const start = performance.now()
    while (performance.now() - start < 6000) {
      await pause(40)
      const still = performance.now() - last
      if (loading() ? false : still > 180 || performance.now() - start > 1500) break
    }
    watch.disconnect()
  }
  await quiet()
  await document.fonts.ready
  const ends = document
    .getAnimations()
    .filter((a) => a.playState === 'running' && Number.isFinite(a.effect?.getComputedTiming().endTime))
    .map((a) => a.finished.catch(() => {}))
  await Promise.race([Promise.all(ends), pause(1000)])

  const ASKS = /\b(cookies?|consent|gdpr)\b/i
  const ANSWER = /\b(accept|agree|allow|reject|decline|deny|necessary|needed|essential|got it|ok|okay|understood)\b/i
  const banners = every(document).filter(
    (e) =>
      /fixed|sticky/.test(getComputedStyle(e).position) &&
      shown(e) &&
      words(e).length < 2000 &&
      ASKS.test(words(e)) &&
      every(e).some((b) => b.matches('button, a, [role=button], input[type=button], input[type=submit]') && ANSWER.test(words(b))),
  )
  for (const e of banners) {
    e.style.setProperty('opacity', '0', 'important')
    e.style.setProperty('pointer-events', 'none', 'important')
  }

  const covered = (e, r) => {
    const [x, y] = [r.left + r.width / 2, r.top + r.height / 2],
      view = e.ownerDocument.defaultView
    if (x < 0 || y < 0 || x >= view.innerWidth || y >= view.innerHeight) return false
    const top = e.getRootNode().elementFromPoint(x, y)
    if (!top || top.contains(e) || e.contains(top)) return false
    for (let up = top; up; up = above(up)) {
      if (up.contains(e)) return false
      if (/fixed|absolute/.test(getComputedStyle(up).position)) return !banners.includes(up)
    }
    return false
  }
  const KEPT = /^(id|class|role|type|name|placeholder|alt|title|href|for|checked|disabled|open|aria-.*|data-.*)$/
  const LEFT_OUT = /^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|HEAD)$/
  const tidy = (text) => text.replace(/\s+/g, ' ')
  const whole = (v) => Math.round(v * 10) / 10

  function node(e, left, top, clip) {
    const style = e.ownerDocument.defaultView.getComputedStyle(e)
    if (LEFT_OUT.test(e.tagName) || style.display === 'none' || banners.includes(e)) return null
    let r = e.getBoundingClientRect()
    const full = r
    if (/^T[DH]$/.test(e.tagName) && e.innerText.trim()) {
      const text = document.createRange()
      text.selectNodeContents(e)
      r = text.getBoundingClientRect()
    }
    const attrs = {}
    for (const { name, value } of e.attributes) if (KEPT.test(name)) attrs[name] = value.slice(0, 200)
    if (/^(INPUT|TEXTAREA)$/.test(e.tagName) && e.type !== 'password') attrs.value = e.value.slice(0, 200)
    if (e.tagName === 'SELECT') attrs.value = e.selectedOptions[0]?.text || ''
    const made = {
      tag: e.tagName.toLowerCase(),
      attrs,
      box: [r.left + left, r.top + top, r.width, r.height].map(whole),
      look: [style.color, style.backgroundColor, style.borderRadius, style.fontSize, style.fontWeight, style.borderColor].join() + '|' + style.textAlign,
    }
    if (r !== full) made.cell = [full.left + left, full.top + top, full.width, full.height].map(whole)
    if (style.visibility === 'hidden') made.hidden = 1
    if (covered(e, full)) made.covered = 1
    const middle = [r.top + top + r.height / 2, r.left + left + r.width / 2]
    if (clip && (middle[0] < clip[1] - 1 || middle[0] > clip[3] + 1 || middle[1] < clip[0] - 1 || middle[1] > clip[2] + 1)) made.clipped = 1
    if (/auto|scroll|hidden/.test(style.overflow) && e !== document.body && e !== document.documentElement) {
      const own = [full.left + left, full.top + top, full.right + left, full.bottom + top]
      clip = clip ? [Math.max(own[0], clip[0]), Math.max(own[1], clip[1]), Math.min(own[2], clip[2]), Math.min(own[3], clip[3])] : own
    }
    if (e.tagName === 'svg') return made
    const frame = e.tagName === 'IFRAME',
      deeper = inside(e)
    if (frame) {
      if (!deeper) return { ...made, foreign: 1 }
      ;[left, top] = [left + full.left + e.clientLeft, top + full.top + e.clientTop]
      clip = [left, top, left + e.clientWidth, top + e.clientHeight]
    }
    const parts = frame ? [deeper.body] : [...(e.shadowRoot || e).childNodes]
    const kids = parts.flatMap((c) =>
      c.nodeType === 3 ? (c.data.trim() ? [tidy(c.data)] : []) : c.nodeType === 1 ? [node(c, left, top, clip)].filter(Boolean) : [],
    )
    if (e.shadowRoot) kids.push(...[...e.children].map((c) => node(c, left, top, clip)).filter(Boolean))
    return kids.length ? { ...made, kids } : made
  }

  const link = document.querySelector('link[rel~="icon"]')
  let icon = null
  if (link)
    try {
      const image = Object.assign(new Image(), { src: link.href, crossOrigin: 'anonymous' })
      await Promise.race([image.decode(), pause(800).then(() => Promise.reject())])
      const board = Object.assign(document.createElement('canvas'), { width: 56, height: 56 })
      board.getContext('2d').drawImage(image, 0, 0, 56, 56)
      icon = board.toDataURL()
    } catch {}
  const root = document.scrollingElement || document.documentElement
  return {
    capture: 1,
    href: location.href,
    title: document.title,
    icon,
    theme: document.querySelector('meta[name="theme-color"]')?.content || null,
    ratio: devicePixelRatio,
    view: [innerWidth, innerHeight],
    scroll: [scrollX, scrollY].map(whole),
    whole: [root.scrollWidth, root.scrollHeight],
    banner: banners.length > 0,
    root: node(document.body, 0, 0, null),
  }
}
