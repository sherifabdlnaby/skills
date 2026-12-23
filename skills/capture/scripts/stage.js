const stage = (() => {
  const WIDTH = 900,
    PAD = 34,
    CELL = 6,
    GAP = 8,
    DENSE = 0.24
  const n = (v) => v.toFixed(2)
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
  const mix = (color, share, on) => `color-mix(in oklab,${color} ${share}%,${on})`
  const clamp = (v, low, high) => Math.max(low, Math.min(high, v))

  const HARD = 'box-shadow:0 0 0 .5px rgb(0 0 0/.35),0 1px 1px rgb(0 0 0/.24),0 3px 3px -1px rgb(0 0 0/.24),0 9px 9px -5px rgb(0 0 0/.3)'
  const WINDOW = '0 1px 1px rgb(0 0 0/.14),0 4px 4px -2px rgb(0 0 0/.18),0 13px 13px -8px rgb(0 0 0/.26),0 30px 26px -20px rgb(0 0 0/.36)'
  const solid = (back, ink, radius = '.5em', weight = 580) =>
    `background:${back};color:${ink};font-weight:${weight};border-radius:${radius};padding:.42em .78em;${HARD}`
  const frosted = (back) =>
    `background:${back};color:#14161b;font-weight:620;border-radius:99px;padding:.48em 1em;box-shadow:inset 0 1px 0 #fff,0 0 0 .5px rgb(0 0 0/.35),0 1px 1px rgb(0 0 0/.24),0 6px 7px -3px rgb(0 0 0/.34)`
  const grid = (line, back) =>
    [100, 20]
      .map((s, i) => [
        `linear-gradient(${i ? mix(line, 45, 'transparent') : line} 1px,transparent 1px) 0 0/${s}px ${s}px`,
        `linear-gradient(90deg,${i ? mix(line, 45, 'transparent') : line} 1px,transparent 1px) 0 0/${s}px ${s}px`,
      ])
      .flat()
      .join(',') + `,${back}`
  const BACKDROPS = {
    tint: (page) => (page.dark ? mix(page.brand, 26, '#e9e4dd') : mix(page.brand, 17, '#eeece7')),
    dots: (page) =>
      page.dark
        ? 'radial-gradient(#4a4d53 1.1px,transparent 1.4px) 0 0/15px 15px #2b2d31'
        : 'radial-gradient(#c3bfb5 1.1px,transparent 1.4px) 0 0/15px 15px #efece6',
    grid: (page) => (page.dark ? grid('#9db8ff2b', '#1c3170') : grid('#ffffff59', '#7096e6')),
    night: () => 'radial-gradient(130% 130% at 50% 0%,#3b3f47,#1b1d21 70%)',
  }
  const STYLES = {
    ink: {
      arrow: 'line',
      font: 'Inter',
      backdrop: 'tint',
      light: {
        accent: '#17191e',
        label: solid('#17191e', '#fff'),
        number: 'background:#fff;color:#17191e',
        pin: `background:#17191e;color:#fff;${HARD}`,
      },
      dark: {
        accent: '#ffffff',
        label: solid('#fff', '#17191e'),
        number: 'background:#17191e;color:#fff',
        pin: `background:#fff;color:#17191e;${HARD}`,
      },
    },
    paper: {
      arrow: 'dot',
      font: 'Inter',
      backdrop: 'dots',
      light: {
        accent: '#2459d6',
        label: solid('#fff', '#1b1e24', '.65em', 600),
        number: 'background:#2459d6;color:#fff',
        pin: `background:#fff;color:#2459d6;${HARD}`,
      },
      dark: {
        accent: '#8fb2ff',
        label: solid('#fff', '#1b1e24', '.65em', 600),
        number: 'background:#2459d6;color:#fff',
        pin: `background:#fff;color:#2459d6;${HARD}`,
      },
    },
    blueprint: {
      arrow: 'plot',
      font: 'Plex Mono',
      backdrop: 'grid',
      light: {
        accent: '#1f49c9',
        label: solid('#1f49c9', '#fff', '3px', 500),
        number: 'background:#fff;color:#1f49c9;border-radius:2px',
        pin: `background:#1f49c9;color:#fff;border-radius:3px;${HARD}`,
      },
      dark: {
        accent: '#a9c0ff',
        label: solid('#d9e4ff', '#14224a', '3px', 500),
        number: 'background:#14224a;color:#d9e4ff;border-radius:2px',
        pin: `background:#d9e4ff;color:#14224a;border-radius:3px;${HARD}`,
      },
    },
    frost: {
      arrow: 'beam',
      font: 'Inter',
      backdrop: 'blur',
      light: {
        accent: '#14161b',
        label: frosted('rgb(255 255 255/.92)'),
        number: 'background:#14161b;color:#fff',
        pin: `background:#fff;color:#14161b;${HARD}`,
      },
      dark: {
        accent: '#ffffff',
        label: frosted('rgb(255 255 255/.9)'),
        number: 'background:#14161b;color:#fff',
        pin: `background:#fff;color:#14161b;${HARD}`,
      },
    },
  }
  const look = (style, page) => {
    const s = STYLES[style]
    return { ...s, ...(page.dark ? s.dark : s.light) }
  }

  const light = (hex) => {
    const v = parseInt(hex.slice(1, 7), 16)
    return (0.3 * (v >> 16) + 0.59 * ((v >> 8) & 255) + 0.11 * (v & 255)) / 255 > 0.6
  }
  const crisp = (k, pale) =>
    pale
      ? `filter:drop-shadow(0 ${n(0.8 * k)}px ${n(0.4 * k)}px rgb(0 0 0/.75)) drop-shadow(0 ${n(2.4 * k)}px ${n(1.6 * k)}px rgb(0 0 0/.5))`
      : `filter:drop-shadow(0 ${n(k)}px ${n(0.5 * k)}px rgb(0 0 0/.22)) drop-shadow(0 ${n(3 * k)}px ${n(1.8 * k)}px rgb(0 0 0/.2))`
  const bow = (a, b, bend) => {
    const c = { x: (a.x + b.x) / 2 - (b.y - a.y) * bend, y: (a.y + b.y) / 2 + (b.x - a.x) * bend }
    return {
      c,
      at: (t) => ({ x: (1 - t) ** 2 * a.x + 2 * t * (1 - t) * c.x + t * t * b.x, y: (1 - t) ** 2 * a.y + 2 * t * (1 - t) * c.y + t * t * b.y }),
    }
  }
  function tapered(a, b, bend, k) {
    const { at } = bow(a, b, bend),
      N = 40,
      pts = Array.from({ length: N + 1 }, (_, i) => at(i / N)),
      head = Math.min(21 * k, Math.hypot(b.x - a.x, b.y - a.y) * 0.6)
    let cut = N,
      length = 0
    while (cut > 0 && length < head) {
      length += Math.hypot(pts[cut].x - pts[cut - 1].x, pts[cut].y - pts[cut - 1].y)
      cut--
    }
    const neck = pts[cut],
      angle = Math.atan2(b.y - neck.y, b.x - neck.x),
      left = [],
      right = []
    for (let i = 0; i <= cut; i++) {
      const p = pts[i],
        q = pts[Math.min(i + 1, N)],
        o = pts[Math.max(i - 1, 0)],
        turn = Math.atan2(q.y - o.y, q.x - o.x),
        half = ((3 + 4.5 * (i / Math.max(cut, 1))) * k) / 2
      left.push([p.x - Math.sin(turn) * half, p.y + Math.cos(turn) * half])
      right.push([p.x + Math.sin(turn) * half, p.y - Math.cos(turn) * half])
    }
    const wing = (side) => [
      neck.x - Math.cos(angle) * 6 * k - side * Math.sin(angle) * 11.5 * k,
      neck.y - Math.sin(angle) * 6 * k + side * Math.cos(angle) * 11.5 * k,
    ]
    return 'M' + [...left, wing(1), [b.x, b.y], wing(-1), ...right.reverse()].map((p) => p.map(n).join(' ')).join('L') + 'Z'
  }
  let ids = 0
  function arrow(kind, a, b, bend, k, color) {
    const { c } = bow(a, b, bend),
      end = Math.atan2(b.y - c.y, b.x - c.x),
      back = (length, spread) => `${n(b.x - Math.cos(end + spread) * length)} ${n(b.y - Math.sin(end + spread) * length)}`
    const curve = (short = 0) => `M${n(a.x)} ${n(a.y)}Q${n(c.x)} ${n(c.y)} ${n(b.x - Math.cos(end) * short)} ${n(b.y - Math.sin(end) * short)}`
    const line = (d, w) => `<path d="${d}" fill="none" stroke="${color}" stroke-width="${n(w * k)}" stroke-linecap="round" stroke-linejoin="round"/>`,
      tip = `${n(b.x)} ${n(b.y)}`,
      dot = (p, r, fill) => `<circle cx="${n(p.x)}" cy="${n(p.y)}" r="${n(r * k)}" fill="${fill}"/>`
    let defs = '',
      body
    if (kind === 'line') body = line(`${curve()}M${back(15 * k, -0.52)}L${tip}L${back(15 * k, 0.52)}`, 3.6)
    if (kind === 'dot') body = line(curve(), 2.6) + dot(b, 6, color) + dot(b, 2.4, '#fff')
    if (kind === 'plot')
      body =
        line(curve(8 * k), 2.8) +
        dot(a, 4, color) +
        `<path d="M${tip}L${back(17 * k, -0.4)}L${back(17 * k, 0.4)}Z" fill="${color}" stroke="${color}" stroke-width="${n(1.5 * k)}" stroke-linejoin="round"/>`
    if (kind === 'beam') {
      const id = `beam${++ids}`
      defs = `<defs><linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${n(a.x)}" y1="${n(a.y)}" x2="${n(b.x)}" y2="${n(b.y)}"><stop offset="0" stop-color="${color}" stop-opacity="0"/><stop offset=".5" stop-color="${color}" stop-opacity=".92"/><stop offset="1" stop-color="${color}"/></linearGradient></defs>`
      body = `<path d="${tapered(a, b, bend, k)}" fill="url(#${id})" stroke="url(#${id})" stroke-width="${n(2 * k)}" stroke-linejoin="round"/>`
    }
    return { path: curve(), svg: `${defs}<g style="${crisp(k, light(color))}">${body}</g>` }
  }
  const stroke = (d, color, k, w = 3) =>
    `<g style="${crisp(k, light(color))}"><path d="${d}" fill="none" stroke="${color}" stroke-width="${n(w * k)}" stroke-linecap="round" stroke-linejoin="round"/></g>`
  function brackets(r, color, k) {
    const s = Math.min(16 * k, r.w / 3.4, r.h / 3),
      q = Math.min(6 * k, s / 2),
      R = r.x + r.w,
      B = r.y + r.h
    return stroke(
      `M${n(r.x)} ${n(r.y + s)}V${n(r.y + q)}Q${n(r.x)} ${n(r.y)} ${n(r.x + q)} ${n(r.y)}H${n(r.x + s)}M${n(R - s)} ${n(r.y)}H${n(R - q)}Q${n(R)} ${n(r.y)} ${n(R)} ${n(r.y + q)}V${n(r.y + s)}M${n(R)} ${n(B - s)}V${n(B - q)}Q${n(R)} ${n(B)} ${n(R - q)} ${n(B)}H${n(R - s)}M${n(r.x + s)} ${n(B)}H${n(r.x + q)}Q${n(r.x)} ${n(B)} ${n(r.x)} ${n(B - q)}V${n(B - s)}`,
      color,
      k,
    )
  }
  function brace(r, color, k, side) {
    const x = side === 'l' ? r.x - 14 * k : r.x + r.w + 14 * k,
      o = (side === 'l' ? 9 : -9) * k,
      top = r.y - 4,
      end = r.y + r.h + 4,
      mid = (top + end) / 2,
      q = Math.min(9 * k, (end - top) / 4)
    return {
      tip: { x: x - o, y: mid },
      svg: stroke(
        `M${n(x + o)} ${n(top)}Q${n(x)} ${n(top)} ${n(x)} ${n(top + q)}V${n(mid - q)}Q${n(x)} ${n(mid)} ${n(x - o)} ${n(mid)}Q${n(x)} ${n(mid)} ${n(x)} ${n(mid + q)}V${n(end - q)}Q${n(x)} ${n(end)} ${n(x + o)} ${n(end)}`,
        color,
        k,
      ),
    }
  }
  const underline = (r, color, k) => stroke(`M${n(r.x)} ${n(r.y + r.h + 4 * k)}H${n(r.x + r.w)}`, color, k, 3.2)
  const outline = (r, color, radius = 8) =>
    `<rect x="${n(r.x)}" y="${n(r.y)}" width="${n(r.w)}" height="${n(r.h)}" rx="${radius}" fill="none" stroke="${color}" stroke-width="2.4" style="${crisp(0.8, light(color))}"/>`
  const label = (L, x, y, text, size, number) =>
    `<div class="label" style="left:${n(x)}px;top:${n(y)}px;font:${n(size)}px/1.25 ${L.font};${L.label}">${number ? `<b style="${L.number}">${number}</b>` : ''}${esc(text)}</div>`
  const pin = (L, x, y, number, size = 13.5) =>
    `<div class="pin" style="left:${n(x)}px;top:${n(y)}px;font:700 ${n(size)}px/1 ${L.font};${L.pin}">${number}</div>`
  const words = (x, y, w, text, { size = 16, weight = 560, color = '#17191e', align = 'left', font = 'Inter' } = {}) =>
    `<div class="words" style="left:${n(x)}px;top:${n(y)}px;width:${n(w)}px;text-align:${align};color:${color};font:${weight} ${size}px/1.3 ${font}">${esc(text)}</div>`
  const chip = (x, y, text, after, size = 14) =>
    `<div class="label" style="left:${n(x)}px;top:${n(y)}px;font:${size}px/1.25 Inter;${after ? 'background:#17191e;color:#fff' : 'background:#fff;color:#4a4f58'};font-weight:620;border-radius:.5em;padding:.34em .7em;box-shadow:0 0 0 .5px rgb(0 0 0/.35),0 1px 1px rgb(0 0 0/.2),0 4px 4px -2px rgb(0 0 0/.25)">${esc(text)}</div>`
  const layer = (W, H, inner) => `<svg class="layer" width="${W}" height="${H}">${inner}</svg>`

  function soften(W, H, paths, k, page, box) {
    if (!paths.length) return ''
    const mask = `<svg xmlns='http://www.w3.org/2000/svg' width='${W}' height='${H}'><defs><clipPath id='c'><rect x='${box.x}' y='${box.y}' width='${box.w}' height='${box.h}'/></clipPath><filter id='b' filterUnits='userSpaceOnUse' x='0' y='0' width='${W}' height='${H}'><feGaussianBlur stdDeviation='4'/></filter></defs><g clip-path='url(#c)'><g filter='url(#b)' fill='none' stroke='#fff' stroke-linecap='round' stroke-width='${17 * k}'>${paths.map((d) => `<path d='${d}'/>`).join('')}</g></g></svg>`
    return `<div class="layer" style="width:${W}px;height:${H}px;backdrop-filter:blur(2.5px);background:${page.dark ? 'rgb(14 16 19/.66)' : 'rgb(255 255 255/.72)'};-webkit-mask-image:url(&quot;data:image/svg+xml,${encodeURIComponent(mask)}&quot;)"></div>`
  }

  const icon = (d, color, size = 15) =>
    `<svg width="${size}" height="${size}" viewBox="0 0 16 16" fill="none" stroke="${color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="flex:none">${d}</svg>`
  const BAR = 46
  function bar(page) {
    const quiet = page.dark ? '#9aa1ab' : '#666d78',
      mark = page.icon
        ? `<img src="${page.icon}" style="width:14px;height:14px;border-radius:3px;flex:none">`
        : `<i style="flex:none;width:14px;height:14px;border-radius:4px;background:${page.brand};color:#fff;font:750 9px/14px Inter;text-align:center">${esc((page.title || page.address || '?').trim()[0].toUpperCase())}</i>`
    return `<div class="bar" style="background:${page.dark ? '#26292e' : '#f6f6f7'};border-color:${page.dark ? '#000' : '#dfe1e4'};color:${page.dark ? '#e6e8eb' : '#23262b'}"><span>${['#ff5f57', '#febc2e', '#28c840'].map((c) => `<i class="light" style="background:${c}"></i>`).join('')}<u></u>${icon('<rect x="2" y="3" width="12" height="10" rx="2"/><path d="M6.5 3v10"/>', quiet)}<u></u>${icon('<path d="M13 8H3m4-4L3 8l4 4"/>', quiet, 14)}</span><span class="address" style="background:${page.dark ? '#1a1c20' : '#e7e8eb'}">${mark}<em>${esc(page.address)}</em></span><span style="justify-content:end">${icon('<path d="M8 10V2m-3 3l3-3 3 3M4 8v5.5h8V8"/>', quiet)}<u></u><u></u>${icon('<path d="M8 3v10M3 8h10"/>', quiet)}</span></div>`
  }
  function view(page, { x, y, w, crop = [0, 0, page.w, page.h], bar: framed = false, radius = 11, edge = 'rgb(0 0 0/.34)', flat = false }) {
    const snap = (v) => Math.round(v * stage.density) / stage.density
    x = snap(x)
    y = snap(y)
    w = snap(w)
    const s = w / crop[2],
      h = snap(crop[3] * s),
      top = framed ? BAR : 0,
      near = (page.details || []).find(
        ({ region: r }) =>
          r[0] <= crop[0] + 0.5 && r[1] <= crop[1] + 0.5 && r[0] + r[2] >= crop[0] + crop[2] - 0.5 && r[1] + r[3] >= crop[1] + crop[3] - 0.5,
      )
    const [rx, ry, rw, rh] = near ? near.region : [0, 0, page.w, page.h]
    const html = `<div class="view" style="left:${x}px;top:${y}px;width:${w}px;height:${h + top}px;border-radius:${radius}px;${flat ? '' : `box-shadow:0 0 0 ${edge === 'gray' ? '1px rgb(125 130 140/.42)' : `.5px ${edge}`},${WINDOW}`}"><div style="border-radius:${radius}px;background:${page.dark ? '#0e1013' : '#fff'}">${framed ? bar(page) : ''}<div style="width:${w}px;height:${h}px"><img src="${near ? near.src : page.src}" style="left:${(rx - crop[0]) * s}px;top:${(ry - crop[1]) * s}px;width:${rw * s}px;height:${rh * s}px"></div></div></div>`
    const at = (r, pad = 0) => ({
      x: x + (r[0] - crop[0]) * s - pad,
      y: y + top + (r[1] - crop[1]) * s - pad,
      w: r[2] * s + 2 * pad,
      h: r[3] * s + 2 * pad,
    })
    return { html, at, s, x, y, w, h: h + top, top, bottom: y + h + top, crop, page, near, inside: { x, y: y + top, w, h } }
  }
  function device(page, x, y, w, edge) {
    const rim = w * 0.03,
      v = view(page, { x: x + rim, y: y + rim, w: w - 2 * rim, radius: w * 0.125, flat: true }),
      h = v.h + 2 * rim
    return {
      ...v,
      handheld: true,
      bottom: y + h,
      html: `<div class="view" style="left:${n(x)}px;top:${n(y)}px;width:${n(w)}px;height:${n(h)}px;border-radius:${n(w * 0.153)}px;background:#141517;box-shadow:inset 0 0 0 1.5px #5d6066,${WINDOW}"></div>${v.html}`,
    }
  }
  function backdrop(name, page) {
    if (name === 'bare') return ''
    if (name !== 'blur') return `<div class="back" style="background:${BACKDROPS[name](page)}"></div>`
    const wash = (share) => mix(page.brand, share, '#fff')
    return `<div class="back" style="background:#fff"><img src="${page.src}" style="left:-15%;top:-15%;width:130%;height:130%;filter:blur(40px) saturate(2)"><div style="position:absolute;inset:0;background:radial-gradient(75% 95% at 0% 100%,${wash(45)},transparent),radial-gradient(70% 90% at 100% 0%,${wash(28)},transparent)"></div></div>`
  }

  const images = new Map()
  const load = (src) => {
    if (!images.has(src))
      images.set(
        src,
        (async () => {
          const i = new Image()
          i.src = src
          await i.decode()
          return i
        })(),
      )
    return images.get(src)
  }
  async function busy(W, H, views) {
    const cols = Math.ceil(W / CELL),
      rows = Math.ceil(H / CELL),
      cells = new Float32Array(cols * rows)
    for (const v of views) {
      const [rx, ry, rw, rh] = v.near ? v.near.region : [0, 0, v.page.w, v.page.h],
        image = await load(v.near ? v.near.src : v.page.src),
        box = v.inside,
        fine = 2
      const c = new OffscreenCanvas(Math.ceil(box.w * fine), Math.ceil(box.h * fine)),
        g = c.getContext('2d', { willReadFrequently: true })
      g.drawImage(image, (rx - v.crop[0]) * v.s * fine, (ry - v.crop[1]) * v.s * fine, rw * v.s * fine, rh * v.s * fine)
      const { data } = g.getImageData(0, 0, c.width, c.height),
        low = new Float32Array(cols * rows).fill(999),
        high = new Float32Array(cols * rows).fill(-1)
      for (let y = 0; y < c.height; y++)
        for (let x = 0; x < c.width; x++) {
          const i = (y * c.width + x) * 4,
            l = 0.3 * data[i] + 0.59 * data[i + 1] + 0.11 * data[i + 2],
            cell = Math.min(rows - 1, Math.floor((box.y + y / fine) / CELL)) * cols + Math.min(cols - 1, Math.floor((box.x + x / fine) / CELL))
          if (l < low[cell]) low[cell] = l
          if (l > high[cell]) high[cell] = l
        }
      for (let i = 0; i < cells.length; i++) if (high[i] >= 0) cells[i] = high[i] - low[i] > 46 ? 1 : high[i] - low[i] > 14 ? 0.12 : 0
      if (v.top)
        for (let y = Math.floor(v.y / CELL); y < (v.y + v.top) / CELL; y++)
          for (let x = Math.floor(v.x / CELL); x < (v.x + v.w) / CELL; x++) {
            const at = x * CELL - v.x
            cells[y * cols + x] = at < 130 || at > v.w - 84 || Math.abs(at - v.w / 2) < 180 ? 1 : 0.14
          }
    }
    const sums = new Float64Array((cols + 1) * (rows + 1))
    for (let y = 0; y < rows; y++)
      for (let x = 0; x < cols; x++)
        sums[(y + 1) * (cols + 1) + x + 1] =
          cells[y * cols + x] + sums[y * (cols + 1) + x + 1] + sums[(y + 1) * (cols + 1) + x] - sums[y * (cols + 1) + x]
    const shown = views.reduce((a, v) => a + v.inside.w * v.inside.h, 0) / CELL / CELL
    stage.share = cells.reduce((a, b) => a + (b === 1), 0) / shown
    return {
      share: stage.share,
      under: (r) => {
        const x0 = clamp(Math.floor(r.x / CELL), 0, cols),
          y0 = clamp(Math.floor(r.y / CELL), 0, rows),
          x1 = clamp(Math.ceil((r.x + r.w) / CELL), 0, cols),
          y1 = clamp(Math.ceil((r.y + r.h) / CELL), 0, rows),
          at = (x, y) => sums[y * (cols + 1) + x]
        return at(x1, y1) - at(x0, y1) - at(x1, y0) + at(x0, y0)
      },
      at: (p) => cells[clamp(Math.floor(p.y / CELL), 0, rows - 1) * cols + clamp(Math.floor(p.x / CELL), 0, cols - 1)],
    }
  }
  const grown = (r, by) => ({ x: r.x - by, y: r.y - by, w: r.w + 2 * by, h: r.h + 2 * by })
  const inset = (r, box) => {
    const x = Math.max(r.x, box.x + 3),
      y = Math.max(r.y, box.y + 3)
    return { x, y, w: Math.min(r.x + r.w, box.x + box.w - 3) - x, h: Math.min(r.y + r.h, box.y + box.h - 3) - y }
  }
  const around = (a, b) => {
    const x = Math.min(a.x, b.x),
      y = Math.min(a.y, b.y)
    return { x, y, w: Math.max(a.x + a.w, b.x + b.w) - x, h: Math.max(a.y + a.h, b.y + b.h) - y }
  }
  const meet = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h
  const within = (p, r) => p.x > r.x && p.x < r.x + r.w && p.y > r.y && p.y < r.y + r.h
  const roomy = (r) => r.w > 170 && r.h > 80
  const row = (r) => r.w > 240 && r.w > r.h * 4
  const center = (r) => ({ x: r.x + r.w / 2, y: r.y + r.h / 2 })

  function measure(L, text, size, number) {
    const box = document.createElement('div')
    box.innerHTML = label(L, 0, 0, text, size, number)
    document.body.append(box)
    const { width: w, height: h } = box.firstChild.getBoundingClientRect()
    box.remove()
    return { w, h }
  }
  function place(marks, map, bounds, views, taken = []) {
    const put = [],
      ends = (r, from) => {
        const c = center(r),
          sides = [],
          gap = roomy(r) ? -20 : GAP,
          side = row(r) ? -8 : gap,
          far = (v, low, size) => clamp(v, low + Math.min(12, size / 2), low + size - Math.min(12, size / 2))
        sides.push(
          { x: far(from.x, r.x, r.w), y: r.y - gap, up: 1, out: from.y < r.y },
          { x: far(from.x, r.x, r.w), y: r.y + r.h + gap, up: 1, out: from.y > r.y + r.h },
          { x: r.x - side, y: far(from.y, r.y, r.h), out: from.x < r.x },
          { x: r.x + r.w + side, out: from.x > r.x + r.w, y: far(from.y, r.y, r.h) },
        )
        return sides.filter((p) => p.out)
      }
    const edges = views.map((v) => v.inside),
      phones = views.filter((v) => v.handheld).map((v) => v.inside)
    const best = (mark, others) => {
      const { w, h, target } = mark,
        blocked = [
          ...marks.filter((o) => o !== mark && !roomy(o.target)).map((o) => grown(o.target, 6)),
          ...others.map((o) => grown(o.box, 8)),
          ...taken.map((r) => grown(r, 6)),
        ],
        own = grown(target, 5),
        lines = others.flatMap((o) => o.points || [])
      let top = null
      const reach = 250 * mark.k,
        step = 10,
        c = center(target)
      for (let y = Math.max(bounds.y, target.y - reach); y <= Math.min(bounds.y + bounds.h - h, target.y + target.h + reach); y += step)
        for (let x = Math.max(bounds.x, target.x - reach - w); x <= Math.min(bounds.x + bounds.w - w, target.x + target.w + reach); x += step) {
          const box = { x, y, w, h }
          if (meet(box, own) || blocked.some((r) => meet(box, r)) || lines.some((p) => within(p, grown(box, 5)))) continue
          let cost = map.under(grown(box, 3)) * 0.9
          for (const e of edges) if (meet(box, e) && !(x >= e.x && x + w <= e.x + e.w && y >= e.y && y + h <= e.y + e.h)) cost += 2.5
          if (phones.some((e) => meet(box, e))) cost += 9
          if (top && cost >= top.cost) continue
          const from = center(box)
          for (const end of ends(target, from)) {
            const start =
              Math.abs(end.y - from.y) > Math.abs(end.x - from.x) * 0.9 || (x < end.x && x + w > end.x)
                ? { x: clamp(end.x, x + w * 0.3, x + w * 0.7), y: end.y < y ? y - 5 : y + h + 5 }
                : { x: end.x < x ? x - 8 : x + w + 8, y: from.y }
            const length = Math.hypot(end.x - start.x, end.y - start.y)
            if (length < 34 * mark.k || within(end, grown(box, 18 * mark.k))) continue
            for (const bend of [0.2, -0.2]) {
              const { at } = bow(start, end, bend),
                points = Array.from({ length: 19 }, (_, i) => at((i + 1) / 20))
              let crossing = 0,
                bad = 0
              if (points.slice(8).some((p) => within(p, grown(box, 6)))) continue
              for (const p of points) {
                crossing += map.at(p) === 1 ? 1 : 0
                if (
                  blocked.some((r) => within(p, r)) ||
                  within(p, grown(target, -24)) ||
                  (!roomy(target) && !row(target) && within(p, target)) ||
                  within(p, box) ||
                  lines.some((q) => Math.hypot(p.x - q.x, p.y - q.y) < 14)
                )
                  bad++
                if (p.x < 4 || p.y < 4 || p.x > bounds.x + bounds.w || p.y > bounds.y + bounds.h) bad++
              }
              if (bad) continue
              const landing = end.up
                ? Math.abs(points[18].x - points[14].x) - Math.abs(points[18].y - points[14].y)
                : Math.abs(points[18].y - points[14].y) - Math.abs(points[18].x - points[14].x)
              const total =
                cost +
                crossing * 0.85 +
                (roomy(target) || row(target) ? map.under({ x: end.x - 9, y: end.y - 9, w: 18, h: 18 }) * 0.9 : map.at(end) === 1 ? 5 : 0) +
                (end.up && row(target) ? 4 : 0) +
                Math.abs(length - 78 * mark.k) * 0.022 +
                Math.max(0, length - 130 * mark.k) * 0.16 +
                Math.max(0, landing) * 0.4 +
                Math.hypot(from.x - c.x, from.y - c.y) * 0.004
              if (!top || total < top.cost) top = { mark, box, start, end, bend, points, crossing, cost: total, covers: map.under(grown(box, 1)) }
            }
          }
        }
      return top
    }
    marks.forEach((mark, i) => {
      put[i] = mark.kind === 'arrow' ? best(mark, put.filter(Boolean)) : null
    })
    for (let round = 0; round < 2; round++)
      marks.forEach((mark, i) => {
        if (mark.kind === 'arrow')
          put[i] = best(
            mark,
            put.filter((p, j) => p && j !== i),
          )
      })
    return put
  }
  function beside(mark, map, bounds, blocked, anchor) {
    const { w, h } = mark,
      t = anchor || grown(mark.target, 9),
      c = center(t),
      g = 9
    const spots = [
      { x: t.x + t.w + g, y: c.y - h / 2 },
      { x: t.x - g - w, y: c.y - h / 2 },
      { x: c.x - w / 2, y: t.y - g - h },
      { x: c.x - w / 2, y: t.y + t.h + g },
      { x: t.x, y: t.y - g - h },
      { x: t.x, y: t.y + t.h + g },
      { x: t.x + t.w - w, y: t.y - g - h },
      { x: t.x + t.w - w, y: t.y + t.h + g },
    ]
    return spots
      .map((p) => ({ box: { ...p, w, h } }))
      .filter(
        ({ box: b }) =>
          b.x >= bounds.x && b.y >= bounds.y && b.x + w <= bounds.x + bounds.w && b.y + h <= bounds.y + bounds.h && !blocked.some((r) => meet(b, r)),
      )
      .map((p) => ({ ...p, covers: map.under(p.box) }))
      .sort((a, b) => a.covers - b.covers)[0]
  }

  async function annotate(W, H, L, page, marks, views, scale, bounds, taken = []) {
    const map = await busy(W, H, views),
      many = marks.length > 1,
      notes = [],
      under = [],
      svg = [],
      html = []
    if (map.share > DENSE && !L.fixed && L.arrow === 'line') {
      const accent = spare(page)
      L = { ...L, accent, label: `${L.label};background:${accent};color:#fff`, number: `background:#fff;color:${accent}` }
    }
    marks = marks.map((m, i) => {
      const k = (m.view === views[0] ? clamp(Math.sqrt(m.view.s / 0.8), 0.9, 1.4) : 1.1) * scale,
        first = i === 0,
        size = Math.max(13, (first ? 18 : 14.5) * k),
        number = many ? i + 1 : 0
      return { ...m, k: k * (first ? 1.12 : 0.92), size, number, target: m.view.at(m.region), ...measure(L, m.text, size, number) }
    })
    const put = [],
      room = (m) => [...marks.filter((o) => o !== m).map((o) => grown(o.target, 4)), ...taken, ...put.filter(Boolean).map((p) => grown(p.box, 6))]
    const hugging = (m) => {
      const t = m.target,
        right = t.x - bounds.x < bounds.x + bounds.w - t.x - t.w
      return (right ? ['r', 'l'] : ['l', 'r'])
        .map((side) => {
          const b = brace(t, L.accent, m.k, side),
            box = { x: side === 'l' ? b.tip.x - 6 - m.w : b.tip.x + 6, y: b.tip.y - m.h / 2, w: m.w, h: m.h },
            beyond = box.x < bounds.x || box.x + box.w > bounds.x + bounds.w,
            lost = room(m).some((r) => meet(box, r))
          return { ...b, box, covers: map.under(box), cost: map.under(box) + (lost ? 999 : beyond ? 6 : 0) }
        })
        .filter((p) => p.cost < 999)
        .sort((p, q) => p.cost - q.cost)[0]
    }
    marks.forEach((m, i) => {
      if (m.kind === 'brace') put[i] = hugging(m)
      else if (m.kind !== 'arrow') put[i] = beside(m, map, bounds, room(m))
    })
    const arrows = marks.filter((m) => m.kind === 'arrow'),
      held = put.filter(Boolean).map((p) => p.box)
    place(arrows, map, bounds, views, [...taken, ...held, ...marks.filter((m) => m.kind !== 'arrow').map((m) => m.target)]).forEach((p, j) => {
      put[marks.indexOf(arrows[j])] = p
    })
    marks.forEach((m, i) => {
      const color = L.accent
      let p = put[i],
        kind = m.kind
      if (kind === 'brace' && !p) {
        put[i] = p = beside(m, map, bounds, room(m))
        kind = 'brackets'
      }
      if (kind === 'arrow' && (!p || p.covers > 14)) {
        put[i] = null
        const near = beside(m, map, bounds, room(m))
        if (near && (!p || near.covers < p.covers * 0.6)) {
          p = near
          kind = 'brackets'
        }
        put[i] = p
      }
      if (!p) {
        notes.push({ text: m.text, problem: 'has no room' })
        return
      }
      if (kind === 'brace') svg.push(p.svg)
      if (kind === 'underline') svg.push(underline(m.target, color, m.k))
      if (kind === 'brackets') svg.push(brackets(grown(m.target, 8), color, m.k))
      if (kind === 'arrow') {
        const a = arrow(L.arrow, p.start, p.end, p.bend, m.k, color)
        svg.push(a.svg)
        if (p.crossing > 0) under.push(a.path)
      }
      html.push(label(L, p.box.x, p.box.y, m.text, m.size, m.number))
      notes.push({ text: m.text, kind, covers: Math.round(p.covers), crosses: p.crossing || 0, box: p.box, target: m.target })
    })
    for (const a of notes) if (a.box) a.overlaps = notes.some((b) => b !== a && b.box && meet(a.box, b.box))
    return { notes, html: soften(W, H, under, scale, page, views[0].inside) + layer(W, H, svg.join('')) + html.join('') }
  }

  const SPARE = [
    ['#c8154b', 345],
    ['#1f49c9', 226],
    ['#0f766e', 175],
    ['#b45309', 26],
  ]
  const spare = (page) =>
    SPARE.map(([hex, hue]) => [
      hex,
      Math.min(
        ...[0, ...(page.hues || [])].slice(page.hues && page.hues.length ? 1 : 0).map((h) => Math.min(Math.abs(h - hue), 360 - Math.abs(h - hue))),
      ),
    ]).sort((a, b) => b[1] - a[1])[0][0]

  function own({ html, at }, v, L) {
    const holder = document.createElement('div')
    holder.innerHTML = html
    for (const e of holder.querySelectorAll('[data-at]')) {
      const pad = +e.dataset.pad || 0,
        [x, y, w, h] = at[e.dataset.at]
      Object.assign(e.style, {
        position: 'absolute',
        left: `${x - pad}px`,
        top: `${y - pad}px`,
        width: `${w + 2 * pad}px`,
        height: `${h + 2 * pad}px`,
      })
    }
    return `<div class="own" style="left:${n(v.inside.x)}px;top:${n(v.inside.y)}px;width:${v.page.w}px;height:${v.page.h}px;transform:scale(${v.s});--accent:${L.accent};--font:${L.font};--shadow:${crisp(1, light(L.accent)).slice(7)}">${holder.innerHTML}</div>`
  }

  const area = (W, H) => ({ x: 8, y: 8, w: W - 16, h: H - 16 })
  const rows = (items, at) =>
    [...items].sort((a, b) => {
      const p = at(a),
        q = at(b)
      return Math.abs(p.y - q.y) > 24 ? p.y - q.y : p.x - q.x
    })

  const LAYOUTS = {
    async page({ page, marks, zoom, title, subtitle, bare, scale, draw }, L) {
      const W = WIDTH,
        side = bare ? 18 : PAD,
        head = title ? (subtitle ? 78 : 50) : 0,
        y = (bare ? 6 : PAD) + head,
        v = view(page, { x: side, y, w: W - 2 * side, bar: !!page.address, edge: bare ? 'gray' : undefined })
      const legend = marks.length > 3 ? 34 + Math.ceil(marks.length / 3) * 38 : 0,
        H = v.bottom + (bare ? 34 : PAD) + (legend ? legend - 14 : 0),
        parts = [v.html],
        dark = bare ? false : page.dark && L.backdrop !== 'tint'
      const ink = dark ? '#f3f4f6' : '#17191e'
      if (title)
        parts.push(
          words(side, PAD - 8, W - 2 * side, title, { size: 32, weight: 650, align: 'center', color: ink }),
          subtitle
            ? words(side, PAD + 38, W - 2 * side, subtitle, { size: 18, weight: 450, align: 'center', color: mix(ink, 78, 'transparent') })
            : '',
        )
      if (legend) {
        const list = rows(marks, (m) => v.at(m.region)),
          map = await busy(W, H, [v]),
          w = (W - 2 * side) / 3,
          notes = [],
          used = []
        list.forEach((m, i) => {
          const spot = pinAt(
            v.at(m.region),
            map,
            used,
            list.map((o) => v.at(o.region)),
            v.inside,
          )
          used.push(spot.box)
          notes.push({ text: m.text, kind: 'number', covers: Math.round(spot.covers), box: spot.box, target: v.at(m.region) })
          const x = side + (i % 3) * w,
            ly = v.bottom + 42 + Math.floor(i / 3) * 38
          parts.push(pin(L, spot.x, spot.y, i + 1), pin(L, x + 13, ly, i + 1, 12.5), words(x + 34, ly - 11, w - 38, m.text, { color: ink }))
        })
        return { W, H, parts, notes }
      }
      if (draw) parts.push(own(draw, v, L))
      const taken = [],
        views = [v]
      if (zoom) {
        const z = await closeup(W, H, v, zoom, L, marks)
        parts.push(z.html)
        taken.push(z.box, z.source)
        views.push(z.view)
        if (zoom.text) marks = [{ kind: z.round ? 'plate' : 'arrow', region: zoom.focus, text: zoom.text, view: z.view, plate: z.box }, ...marks]
      }
      const plates = marks.filter((m) => m.kind === 'plate'),
        pointed = marks.filter((m) => m.kind !== 'plate').map((m) => ({ view: v, ...m }))
      const drawn = pointed.length
        ? await annotate(
            W,
            H,
            L,
            page,
            pointed[0].view === v ? rows(pointed, (m) => m.view.at(m.region)) : pointed,
            views,
            scale,
            area(W, H),
            zoom && !plates.length ? [taken[1]] : taken,
          )
        : { html: '', notes: [] }
      for (const m of plates) {
        const size = 18 * scale,
          s = measure(L, m.text, size)
        parts.push(label(L, clamp(m.plate.x + m.plate.w / 2 - s.w / 2, 8, W - s.w - 8), m.plate.y + m.plate.h - 6, m.text, size))
        drawn.notes.unshift({
          text: m.text,
          kind: 'plate',
          covers: 0,
          box: m.plate,
          target: { x: m.plate.x, y: m.plate.y + m.plate.h, w: m.plate.w, h: s.h },
        })
      }
      return { W, H, parts: [...parts, drawn.html], notes: drawn.notes }
    },
    async pair({ before, after, crop, marks, stacked, phone, scale }, L) {
      const W = WIDTH,
        gap = 22,
        views = [],
        parts = [],
        taken = []
      if (phone) {
        const w = 290,
          x = marks.length ? [34, 340] : [128, 482],
          a = device(before, x[0], 78, w),
          b = device(after, x[1], 78, w)
        parts.push(a.html, b.html, chip(x[0] + w / 2 - 34, 30, names[0], 0, 17), chip(x[1] + w / 2 - 28, 30, names[1], 1, 17))
        views.push(b)
        var H = Math.max(a.bottom, b.bottom) + 40
      } else if (stacked) {
        const w = W - 2 * PAD,
          a = view(before, { x: PAD, y: PAD, w, crop }),
          b = view(after, { x: PAD, y: a.bottom + 30, w, crop })
        parts.push(a.html, b.html, chip(PAD + 14, a.y - 13, names[0], 0), chip(PAD + 14, b.y - 13, names[1], 1))
        views.push(b)
        taken.push({ x: a.x, y: a.y - 13, w: a.w, h: a.h + 13 }, { x: PAD + 14, y: b.y - 13, w: 70, h: 28 })
        H = b.bottom + PAD
      } else {
        const w = (W - 2 * PAD - gap) / 2,
          y = PAD + 30,
          a = view(before, { x: PAD, y, w, crop }),
          b = view(after, { x: PAD + w + gap, y, w, crop })
        parts.push(a.html, b.html, chip(PAD, PAD - 10, names[0], 0, 15), chip(b.x, PAD - 10, names[1], 1, 15))
        views.push(b)
        H = b.bottom + PAD
      }
      const drawn = marks.length
        ? await annotate(
            W,
            H,
            L,
            after,
            rows(
              marks.map((m) => ({ ...m, view: views[0] })),
              (m) => views[0].at(m.region),
            ),
            views,
            scale,
            stacked ? area(W, H) : { x: phone ? 346 : views[0].x - 6, y: 8, w: W - 8 - (phone ? 346 : views[0].x - 6), h: H - 16 },
            taken,
          )
        : { html: '', notes: [] }
      return { W, H, parts: [...parts, drawn.html], notes: drawn.notes }
    },
    async zoompair({ before, after, crop, context }, L) {
      const W = WIDTH,
        gap = 22,
        v = view(after, { x: PAD, y: PAD, w: W - 2 * PAD, bar: !!after.address, crop: context }),
        w = (W - 2 * PAD - gap) / 2,
        y = v.bottom + 50,
        a = view(before, { x: PAD, y, w, crop }),
        b = view(after, { x: PAD + w + gap, y, w, crop })
      return {
        W,
        H: b.bottom + PAD,
        parts: [
          v.html,
          layer(W, v.bottom, outline(inset(v.at(crop, 3), v.inside), L.accent)),
          a.html,
          b.html,
          chip(PAD + 12, y - 13, names[0], 0, 15),
          chip(b.x + 12, y - 13, names[1], 1, 15),
        ],
        notes: [],
      }
    },
    async grid({ before, after, changes }, L) {
      const W = WIDTH,
        gap = 14,
        v = view(after, { x: PAD, y: PAD, w: W - 2 * PAD, bar: !!after.address }),
        list = rows(changes, (c) => v.at(c.region)),
        map = await busy(W, v.bottom + PAD, [v]),
        parts = [v.html],
        notes = [],
        used = [],
        cards = []
      const across = Math.min(3, list.length),
        w = (W - 2 * PAD - (across - 1) * gap) / across
      let y = v.bottom + 26,
        tall = 0
      list.forEach((c, i) => {
        const spot = pinAt(
          v.at(c.region),
          map,
          used,
          list.map((o) => v.at(o.region)),
          v.inside,
        )
        used.push(spot.box)
        parts.push(pin(L, spot.x, spot.y, i + 1))
        notes.push({ text: c.text, kind: 'number', covers: Math.round(spot.covers) })
        if (i && i % across === 0) {
          y += tall + gap
          tall = 0
        }
        const x = PAD + (i % across) * (w + gap),
          inner = { x: x + 62, w: w - 72, radius: 6 },
          a = view(before, { ...inner, y: y + 44, crop: c.crop }),
          b = view(after, { ...inner, y: a.bottom + 9, crop: c.crop }),
          h = b.bottom + 11 - y,
          side = (cell, text, now) =>
            words(x + 12, cell.y + cell.h / 2 - 9, 48, text, { size: 13, weight: now ? 650 : 500, color: now ? '#17191e' : '#6a707a' })
        tall = Math.max(tall, h)
        cards.push({ x, y, w, h })
        parts.push(
          `<div class="card" style="left:${n(x)}px;top:${n(y)}px;width:${n(w)}px;height:${n(h)}px"></div>`,
          pin(look('ink', { dark: false }), x + 23, y + 23, i + 1, 12),
          words(x + 42, y + 13, w - 50, c.text, { size: 15, weight: 620 }),
          a.html,
          b.html,
          side(a, names[0], 0),
          side(b, names[1], 1),
        )
      })
      return { W, H: y + tall + PAD, parts, notes, cards }
    },
    async phone({ page, marks, zoom, scale, draw }, L) {
      const W = WIDTH,
        d = device(page, zoom ? 70 : 285, PAD, zoom ? 290 : 330),
        H = d.bottom + 40,
        parts = [d.html, draw ? own(draw, d, L) : ''],
        views = [d]
      if (zoom) {
        const w = 440,
          h = (zoom.region[3] / zoom.region[2]) * w,
          from = d.at(zoom.region),
          z = view(page, { x: 420, y: clamp(from.y + from.h / 2 - h / 2, 60, H - h - 120), w, crop: zoom.region, radius: 16 })
        parts.push(
          layer(
            W,
            H,
            `<path d="M${n(from.x + from.w)} ${n(from.y)}L${n(z.x)} ${n(z.y + 14)}V${n(z.bottom - 14)}L${n(from.x + from.w)} ${n(from.y + from.h)}Z" fill="#fff" opacity=".5"/>` +
              outline(from, L.accent, 13),
          ),
          z.html,
        )
        views.push(z)
        if (zoom.text) marks = [{ kind: 'arrow', region: zoom.focus, text: zoom.text, view: z }, ...marks]
      }
      const drawn = marks.length
        ? await annotate(
            W,
            H,
            L,
            page,
            rows(
              marks.map((m) => ({ view: d, ...m })),
              (m) => m.view.at(m.region),
            ),
            views,
            scale,
            area(W, H),
          )
        : { html: '', notes: [] }
      return { W, H, parts: [...parts, drawn.html], notes: drawn.notes }
    },
  }
  function pinAt(r, map, used, targets, bounds) {
    const s = 24,
      c = center(r),
      far = 5 + s / 2,
      spots = [
        { x: r.x - far, y: c.y },
        { x: r.x + r.w + far, y: c.y },
        { x: c.x, y: r.y - far },
        { x: c.x, y: r.y + r.h + far },
        { x: r.x - 4, y: r.y - 4 },
        { x: r.x + r.w + 4, y: r.y - 4 },
      ]
    return spots
      .map((p, i) => {
        const box = { x: p.x - s / 2, y: p.y - s / 2, w: s, h: s }
        return {
          ...p,
          box,
          covers: map.under(box),
          cost:
            map.under(box) +
            i * 0.4 +
            (i > 3 ? 4 : 0) +
            (used.some((u) => meet(u, box)) ? 90 : 0) +
            (targets.some((t) => meet(t, box)) && i < 4 ? 30 : 0) +
            (box.x < bounds.x - 8 || box.x + s > bounds.x + bounds.w + 8 ? 60 : 0),
        }
      })
      .sort((a, b) => a.cost - b.cost)[0]
  }
  async function closeup(W, H, v, zoom, L, marks) {
    const source = v.at(zoom.region),
      map = await busy(W, H, [v]),
      round = zoom.round,
      keep = marks.map((m) => grown(v.at(m.region), 10)),
      ratio = zoom.region[3] / zoom.region[2],
      w = round ? 250 : clamp(source.w * 2.6, 300, 460),
      h = round ? 250 : w * ratio
    let top = null
    for (let y = v.inside.y + 10; y + h < v.bottom + 6; y += 14)
      for (let x = v.x + 12; x + w < v.x + v.w - 12; x += 14) {
        const box = { x, y, w, h },
          room = { x: x - 26, y: y - 26, w: w + 52, h: h + (zoom.text ? 92 : 46) }
        if (meet(room, source) || keep.some((k) => meet(room, k))) continue
        const a = center(box),
          b = center(source),
          cost = map.under(box) * 0.05 + Math.hypot(a.x - b.x, a.y - b.y) * 0.03 + (y + h + (zoom.text ? 60 : 0) > H ? 40 : 0)
        if (!top || cost < top.cost) top = { ...box, cost }
      }
    top ||= { x: v.x + (source.x > v.x + v.w / 2 ? 20 : v.w - w - 20), y: clamp(v.bottom - h - 40, v.inside.y, H), w, h }
    const z = view(v.page, { x: top.x, y: top.y, w, crop: zoom.region, radius: round ? 125 : 12, flat: true }),
      color = look('ink', v.page).accent,
      plate = `<div class="view" style="left:${n(top.x - 3)}px;top:${n(top.y - 3)}px;width:${n(w + 6)}px;height:${n(h + 6)}px;border-radius:${round ? '50%' : '15px'};background:#fff;box-shadow:0 0 0 .5px rgb(0 0 0/.4),0 2px 2px rgb(0 0 0/.2),0 12px 12px -6px rgb(0 0 0/.34),0 28px 24px -16px rgb(0 0 0/.4)"></div>`,
      fill = v.page.dark ? '#fff' : '#17191e'
    let link
    if (round) {
      const a = center(source),
        b = center(top),
        r = source.w / 2,
        turn = Math.atan2(b.y - a.y, b.x - a.x),
        edge = (c, q, s) => `${n(c.x + Math.cos(turn + (s * Math.PI) / 2) * q)} ${n(c.y + Math.sin(turn + (s * Math.PI) / 2) * q)}`
      link = `<path d="M${edge(a, r, 1)}L${edge(b, 125, 1)}L${edge(b, 125, -1)}L${edge(a, r, -1)}Z" fill="${fill}" opacity=".08"/><circle cx="${n(a.x)}" cy="${n(a.y)}" r="${n(r)}" fill="none" stroke="${color}" stroke-width="2.2"/>`
    } else link = `<path d="${hull([source, top])}" fill="${fill}" opacity=".1"/>${outline(source, color, 7)}`
    return { html: layer(W, H, link) + plate + z.html, box: top, source, view: z, round }
  }
  function hull(boxes) {
    const pts = boxes
        .flatMap((r) => [
          [r.x, r.y],
          [r.x + r.w, r.y],
          [r.x + r.w, r.y + r.h],
          [r.x, r.y + r.h],
        ])
        .sort((a, b) => a[0] - b[0] || a[1] - b[1]),
      turn = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]),
      half = (list) =>
        list.reduce((h, p) => {
          while (h.length > 1 && turn(h.at(-2), h.at(-1), p) <= 0) h.pop()
          h.push(p)
          return h
        }, [])
    return 'M' + [...half(pts).slice(0, -1), ...half([...pts].reverse()).slice(0, -1)].map((p) => p.map(n).join(' ')).join('L') + 'Z'
  }

  async function read(src) {
    const image = await load(src),
      c = new OffscreenCanvas(160, 100),
      g = c.getContext('2d'),
      bins = Array.from({ length: 24 }, () => [0, 0, 0, 0])
    g.drawImage(image, 0, 0, 160, 100)
    const { data } = g.getImageData(0, 0, 160, 100)
    let sum = 0
    for (let i = 0; i < data.length; i += 4) {
      const [r, g2, b] = [data[i], data[i + 1], data[i + 2]],
        hi = Math.max(r, g2, b),
        lo = Math.min(r, g2, b),
        d = hi - lo
      sum += 0.3 * r + 0.59 * g2 + 0.11 * b
      if (d < 60 || hi < 70) continue
      const hue = (hi === r ? (g2 - b) / d + 6 : hi === g2 ? (b - r) / d + 2 : (r - g2) / d + 4) % 6,
        bin = bins[Math.floor(hue * 4) % 24],
        w = d / 255
      bin[0] += w
      bin[1] += r * w
      bin[2] += g2 * w
      bin[3] += b * w
    }
    const hues = bins.flatMap((bin, i) => (bin[0] > 3 ? [i * 15 + 7] : [])),
      top = bins.sort((a, b) => b[0] - a[0])[0]
    return {
      hues,
      dark: sum / 16000 < 110,
      brand:
        top[0] > 4
          ? '#' +
            top
              .slice(1)
              .map((v) =>
                Math.round(v / top[0])
                  .toString(16)
                  .padStart(2, '0'),
              )
              .join('')
          : '#64748b',
    }
  }

  const DRAWN = '.view, .label, .pin, .words, .card, .own *, .layer path, .layer circle, .layer rect'
  async function show(back, html, [left, top, right, bottom]) {
    const board = document.getElementById('stage')
    board.innerHTML = `${back}<div class="all">${html}</div>`
    await Promise.all([...board.querySelectorAll('img')].map((i) => i.decode()))
    await document.fonts.ready
    const boxes = [...board.querySelectorAll('.all')].flatMap((all) =>
      [...all.querySelectorAll(DRAWN)]
        .filter((e) => !e.closest('defs'))
        .map((e) => {
          if (!e.matches('.words')) return e.getBoundingClientRect()
          const text = document.createRange()
          text.selectNodeContents(e)
          return text.getBoundingClientRect()
        }),
    )
    const snap = (v) => Math.floor(v * stage.density) / stage.density,
      x = snap(Math.min(...boxes.map((r) => r.left)) - left),
      y = snap(Math.min(...boxes.map((r) => r.top)) - top),
      width = Math.ceil(Math.max(...boxes.map((r) => r.right)) + right - x),
      height = Math.ceil(Math.max(...boxes.map((r) => r.bottom)) + bottom - y)
    board.style.width = `${width + 1}px`
    board.style.height = `${height + 1}px`
    board.querySelector('.all').style.cssText = `position:absolute;left:${-x}px;top:${-y}px`
    return { x, y, width, height }
  }

  let names = ['Before', 'After']
  let reel = null
  const ease = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t < 0.5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2)
  function along(keys, t) {
    for (let i = 1; i < keys.length; i++)
      if (t <= keys[i][0]) {
        const [t0, a] = keys[i - 1],
          [t1, b] = keys[i],
          k = ease((t - t0) / Math.max(0.001, t1 - t0))
        return a.map((v, j) => v + (b[j] - v) * k)
      }
    return keys.at(-1)[1]
  }
  const POINTER = `<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 24 24"><path d="M4 2.5v17l4.6-4.2 2.9 6.5 3-1.3-2.9-6.4 6.3-.4Z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>`
  const STEP = { gap: 14, badge: 1.24, space: 9 }
  function pointed(g, image, x, y, k, press) {
    const size = 30 * k,
      by = 1 - 0.14 * press
    g.save()
    g.translate(x + 0.5 * k, y)
    g.scale(by, by)
    g.shadowColor = 'rgb(0 0 0/.35)'
    g.shadowBlur = 1.5 * reel.density
    g.shadowOffsetY = reel.density
    g.drawImage(image, -4.5 * k, -3 * k, size, size)
    g.restore()
  }
  function ringed(g, x, y, k, t) {
    if (t < 0 || t > 0.6) return
    const by = 0.25 + 0.75 * ease(t / 0.6),
      wide = 3.4 * k * by
    g.save()
    g.globalAlpha = 1 - t / 0.6
    for (const [radius, width, color] of [
      [28 * k * by - wide / 2, wide, '#17191e'],
      [28 * k * by + 0.75 * by, 1.5 * by, '#fff'],
    ]) {
      g.beginPath()
      g.arc(x, y, radius, 0, 2 * Math.PI)
      g.lineWidth = width
      g.strokeStyle = color
      g.stroke()
    }
    g.restore()
  }
  async function film(spec) {
    stage.density = spec.density
    await Promise.all(['16px Inter', '16px "Plex Mono"'].map((font) => document.fonts.load(font)))
    const W = 960,
      side = 36,
      w = W - 2 * side,
      page = spec.page,
      L = look(spec.style, page),
      s = w / page.w,
      tall = page.h * s,
      top = 34,
      bar = page.address ? BAR : 0,
      across = spec.steps.length,
      size = across > 3 ? 15 : 18,
      wide = (w - (across - 1) * STEP.gap) / across,
      lines = spec.steps.map((step) => written(step.text, `650 ${size}px Inter`, wide - STEP.badge * size - STEP.space)),
      foot = !across ? 34 : Math.max(...lines) > 1 ? 78 + size : 78,
      H = Math.ceil((top + bar + tall + foot) / 4) * 4
    const states = await Promise.all(spec.states.map(load)),
      cut = spec.steps.filter((_, i) => lines[i] > 2).map((step) => step.text),
      shell = view(page, { x: side, y: top, w, bar: !!bar }),
      notes = [],
      overlays = []
    for (const o of spec.callouts) {
      const v = { ...view({ ...page, src: spec.states[o.state] }, { x: side, y: top, w, bar: !!bar }) },
        drawn = await annotate(W, H, L, page, [{ kind: 'arrow', region: o.region, text: o.text, view: v }], [v], 1.1, area(W, H))
      overlays.push({ ...o, html: drawn.html })
      notes.push(...drawn.notes)
    }
    document.getElementById('stage').style.cssText = `width:${W}px;height:${H}px`
    document.getElementById('stage').innerHTML =
      `<div>${backdrop(spec.backdrop || L.backdrop, page)}${shell.html}</div>` +
      [1, 0, 2]
        .map((state) => `<div>${steps(spec.steps, state, { x: side, y: top + bar + tall + 20, wide, size, ...inks(page, L) })}</div>`)
        .join('') +
      overlays.map((o) => `<div>${o.html}</div>`).join('')
    await Promise.all([...document.querySelectorAll('#stage img')].map((i) => i.decode()))
    reel = {
      ...spec,
      path: spec.pointer,
      W,
      H,
      w,
      tall,
      s,
      side,
      top: top + bar,
      foot,
      wide,
      round: bar ? [0, 0, 11, 11] : 11,
      states,
      overlays,
      ...inks(page, L),
      pointer: await load('data:image/svg+xml,' + encodeURIComponent(POINTER)),
    }
    return { width: W, height: H, notes, cut, plates: 4 + overlays.length }
  }
  function inks(page, L) {
    const dark = page.dark && L.backdrop !== 'tint' && L.backdrop !== 'blur'
    return { ink: dark ? '#f3f4f6' : '#17191e', paper: dark ? '#17191e' : '#ffffff' }
  }
  function written(text, font, room) {
    const g = new OffscreenCanvas(1, 1).getContext('2d')
    g.font = font
    let lines = 1,
      line = ''
    for (const word of text.split(' ')) {
      const longer = line ? `${line} ${word}` : word
      if (line && g.measureText(longer).width > room) {
        lines++
        line = word
      } else line = longer
    }
    return lines
  }
  const steps = (list, state, { x, y, wide, size, ink, paper }) =>
    list
      .map(
        (step, i) =>
          `<div style="position:absolute;left:${n(x + i * (wide + STEP.gap))}px;top:${n(y)}px;width:${n(wide)}px;opacity:${[0.45, 1, 0.75][state]};color:${ink}"><div style="height:4px;border-radius:9px;background:${mix(ink, 18, 'transparent')}"></div><div style="margin-top:11px;display:flex;gap:${STEP.space}px;align-items:flex-start;font:${state === 1 ? 650 : 560} ${size}px/1.2 Inter;letter-spacing:-.01em"><b style="flex:none;display:grid;place-items:center;width:1.45em;height:1.45em;border-radius:50%;font-weight:700;font-size:.84em;${state === 1 ? `background:${ink};color:${paper}` : `border:1.5px solid ${ink}`}">${i + 1}</b><span style="overflow:hidden;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2">${esc(step.text)}</span></div></div>`,
      )
      .join('')
  function plate(index) {
    ;[...document.getElementById('stage').children].forEach((part, i) => (part.style.display = i === index ? '' : 'none'))
  }
  async function plates(shots) {
    reel.plates = await Promise.all(shots.map(load))
  }

  function paint(g, t) {
    const r = reel,
      d = r.density,
      [cx, cy, z] = along(r.camera, t),
      scale = r.s * z,
      ox = clamp(r.w / 2 - cx * scale, r.w - r.page.w * scale, 0),
      oy = clamp(r.tall / 2 - cy * scale, r.tall - r.page.h * scale, 0),
      at = ([x, y]) => [ox + x * scale, oy + y * scale],
      whole = (image) => g.drawImage(image, 0, 0, r.W, r.H)
    let shown = 0
    for (const [from, state] of r.shows) if (t >= from) shown = state
    const image = r.states[shown],
      grown = image.width / r.page.w / scale
    g.setTransform(d, 0, 0, d, 0, 0)
    whole(r.plates[0])
    g.save()
    g.beginPath()
    g.roundRect(r.side, r.top, r.w, r.tall, r.round)
    g.clip()
    g.translate(r.side, r.top)
    g.drawImage(image, -ox * grown, -oy * grown, r.w * grown, r.tall * grown, 0, 0, r.w, r.tall)
    const k = Math.sqrt(z),
      press = Math.max(0, ...r.clicks.map((c) => 1 - Math.abs(t - c[0]) / 0.12))
    for (const c of r.clicks) ringed(g, ...at([c[1], c[2]]), k, t - c[0])
    pointed(g, r.pointer, ...at(along(r.path, t)), 0.95 * k, press)
    g.restore()
    r.overlays.forEach((o, i) => {
      g.globalAlpha = clamp(Math.min((t - o.from) / 0.25, (o.to - t) / 0.25), 0, 1)
      if (g.globalAlpha) whole(r.plates[4 + i])
    })
    r.steps.forEach((step, i) => {
      const state = t >= step.to ? 2 : t >= step.from ? 1 : 0,
        x = r.side + i * (r.wide + STEP.gap),
        y = r.top + r.tall + 20,
        part = [x - STEP.gap / 2, y - 4, r.wide + STEP.gap, r.foot - 20]
      g.globalAlpha = 1
      g.drawImage(r.plates[[2, 1, 3][state]], ...part.map((v) => v * d), ...part)
      if (!state) return
      g.globalAlpha = state === 1 ? 1 : 0.75
      g.fillStyle = r.ink
      g.beginPath()
      g.roundRect(x, y, r.wide * clamp((t - step.from) / (step.to - step.from), 0, 1), 4, 2)
      g.fill()
    })
    g.globalAlpha = 1
  }
  let board = null
  function frames(times) {
    if (!board) {
      const canvas = Object.assign(document.createElement('canvas'), {
        width: Math.round(reel.W * reel.density),
        height: Math.round(reel.H * reel.density),
      })
      board = canvas.getContext('2d', { alpha: false, willReadFrequently: true })
      board.imageSmoothingQuality = 'high'
    }
    return times.map((t) => {
      paint(board, t)
      return board.canvas.toDataURL('image/jpeg', 0.94).split(',')[1]
    })
  }
  return {
    density: 2,
    read,
    film,
    plate,
    plates,
    frames,
    async draw(spec) {
      names = spec.names || names
      stage.density = spec.density
      await Promise.all(['16px Inter', '16px "Plex Mono"'].map((font) => document.fonts.load(font)))
      const page = spec.page || spec.after,
        L = {
          ...look(spec.style, page),
          ...(spec.accent ? { accent: spec.accent, fixed: true, label: `${look(spec.style, page).label};background:${spec.accent};color:#fff` } : {}),
        }
      const { parts, notes, cards = [] } = await LAYOUTS[spec.layout](spec, L)
      const space = spec.bare ? [18, 6, 18, 34] : [PAD, PAD, PAD, PAD]
      const { x, y, width, height } = await show(backdrop(spec.bare ? 'bare' : spec.backdrop || L.backdrop, page), parts.join(''), space)
      const spots = [...cards, ...notes.map((o) => o.box && (o.target ? around(o.box, o.target) : o.box)).filter(Boolean)].map((r) => {
        const left = Math.max(0, r.x - x - 12),
          top = Math.max(0, r.y - y - 12)
        return [
          left / width,
          top / height,
          (Math.min(width, r.x - x + r.w + 12) - left) / width,
          (Math.min(height, r.y - y + r.h + 12) - top) / height,
        ]
      })
      return { spots, width, height, notes }
    },
  }
})()
