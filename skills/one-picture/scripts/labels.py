#!/usr/bin/env python3
"""labels.py PAGE.html [...]  -  lettering problems on a 1540 x 950 page. Exit 1 if there are any.

overlap  text written over other text
page     text that leaves the page or is cut off by a box
merge    two separate labels on one line so close that they read as one string
contrast text, or part of it, that the background or a shape on top makes unreadable
small    lettering too small to read in print

Needs a Python with playwright, numpy and Pillow, and Google Chrome on a Mac.
"""
import io
import os
import re
import sys
import numpy as np
from PIL import Image

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
W, H = 1540, 950
S = 2
# A 1540 px wide spread printed across two A4 pages is 420 mm, so 1 px = 0.77 pt.
# Magazine footnotes and map labels stop at about 6 pt: 7.8 px. Limit: 7.8 px.
MIN_PX = 7.8
# A word space shows as about 0.35 em of clear paper between letters. Two separate labels that
# are no further apart than that read as one string.
GAP_EM = 0.36
# Two bare numbers ("1980 1981", "-0.96 -1.06") stay two numbers across a word space; only when
# they nearly touch do they read as one.
GAP_NUMBERS_EM = 0.2
NUMBER = re.compile(r'^[$€£≈~+\-−±]?\s?\d[\d.,]*\s?(%|°C|°|x|×)?$')
# Contrast ratios (1 = invisible, 21 = black on white).
PART_RATIO, PART_SHARE = 1.8, 0.5    # a stretch half an em wide, mostly below this ratio
WHOLE_RATIO = 2.0                     # the typical letter pixel below this: too faint
UNIT = re.compile(r'^\s*(%|‰|°|×|x\b|times\b|pp\b|points?\b|ft\b|m\b|km\b|bn\b|billion\b|million\b|thousand\b|k\b|SEK\b|years?\b)', re.I)
PREFIX = re.compile(r'(?:[$€£≈~+\-−±]|\bSEK|\bUS\$)\s*$')
JOINER = re.compile(r'(?:^\s*[·,;:.)\]/–—→|])|(?:[·(\[/–—→|]\s*$)')

COLLECT = r'''() => {
const out = [], units = new Map(), ticks = new Map();
const key = (m, e) => { if (!m.has(e)) m.set(e, m.size); return m.get(e); };
const shown = e => { for (let a = e; a && a.nodeType === 1; a = a.parentElement) {
    const s = getComputedStyle(a); if (s.display === 'none' || +s.opacity === 0) return false; }
  const s = getComputedStyle(e);
  if (s.visibility !== 'visible') return false;
  const paint = e instanceof SVGElement ? s.fill : s.webkitTextFillColor;
  return !(paint === 'rgba(0, 0, 0, 0)' && !(e instanceof SVGElement && s.stroke !== 'none')); };
const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
let n, id = 0;
while ((n = walk.nextNode())) {
  const el = n.parentElement, text = n.textContent.replace(/\s+/g, ' ');
  if (!text.trim() || !el || el.closest('script,style,noscript,title,desc,template') || !shown(el)) continue;
  const range = document.createRange(); range.selectNodeContents(n);
  let polys = [...range.getClientRects()].filter(r => r.width > 0.5 && r.height > 0.5)
    .map(r => { const i = r.height * 0.18;
      return [[r.left+1,r.top+i],[r.right-1,r.top+i],[r.right-1,r.bottom-i],[r.left+1,r.bottom-i]]; });
  let size = parseFloat(getComputedStyle(el).fontSize), rotated = false, unit = el;
  if (el instanceof SVGElement && el.getScreenCTM && el.getNumberOfChars) {
    const m = el.getScreenCTM();
    size *= Math.sqrt(Math.abs(m.a*m.d - m.b*m.c));
    if (Math.abs(m.b) > 1e-3 || Math.abs(m.c) > 1e-3) {
      rotated = true;
      let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
      for (let i = 0; i < el.getNumberOfChars(); i++) { const b = el.getExtentOfChar(i);
        x0=Math.min(x0,b.x); y0=Math.min(y0,b.y); x1=Math.max(x1,b.x+b.width); y1=Math.max(y1,b.y+b.height); }
      const i = (y1-y0)*0.18;
      polys = [[[x0,y0+i],[x1,y0+i],[x1,y1-i],[x0,y1-i]].map(([x,y]) => [m.a*x+m.c*y+m.e, m.b*x+m.d*y+m.f])];
    }
    // one phrase = one <text>, except where a part is placed at its own x
    while (unit.tagName !== 'text' && !unit.hasAttribute('x') && unit.parentElement) unit = unit.parentElement;
  } else {
    const r = el.getBoundingClientRect();
    if (el.offsetWidth) size *= r.width / el.offsetWidth > 0 ? Math.min(3, Math.max(0.2, r.height / (el.offsetHeight || r.height))) : 1;
    while (unit.parentElement && ['inline','contents'].includes(getComputedStyle(unit).display)) unit = unit.parentElement;
  }
  if (!polys.length) continue;
  let clipped = false;
  for (let a = el; a && a !== document.body && a !== document.documentElement; a = a.parentElement) {
    if (a instanceof SVGElement && a.tagName !== 'svg') continue;
    const s = getComputedStyle(a);
    if (s.overflow === 'visible' && !(a instanceof SVGElement)) continue;
    const c = a.getBoundingClientRect();
    if (polys.some(p => p.some(([x,y]) => x < c.left-2 || x > c.right+2 || y < c.top-2 || y > c.bottom+2))) clipped = true;
  }
  el.setAttribute('data-lbl', el instanceof SVGElement ? 'svg' : 'html');
  const t = el.closest('[data-tick]'), g = el.closest('[data-group]');
  const whole = el.closest('text') || el;
  const next = (whole.textContent.endsWith(n.textContent) && whole.nextSibling) ? whole.nextSibling.textContent : '';
  out.push({id: id++, text, next: (next || '').slice(0, 14), polys, clipped, size, rotated, unit: key(units, unit),
    tick: t ? key(ticks, t) : null, group: g ? g.getAttribute('data-group') : null});
}
const plates = [];
for (const e of document.querySelectorAll('rect, body *:not(svg *)')) {
  const s = getComputedStyle(e), paint = e instanceof SVGElement ? s.fill : s.backgroundColor;
  if (paint === 'none' || paint === 'rgba(0, 0, 0, 0)' || s.display === 'none' || s.visibility !== 'visible') continue;
  const r = e.getBoundingClientRect();
  if (r.width > 1 && r.height > 1 && r.height < 90) plates.push([r.left, r.top, r.right, r.bottom]);
}
const banned = [...document.querySelectorAll('img,canvas,video,iframe,object,embed,image,picture')].map(e => e.tagName.toLowerCase());
let pseudo = [];
for (const e of document.querySelectorAll('*')) for (const p of ['::before','::after']) {
  const c = getComputedStyle(e, p).content;
  if (c && c !== 'none' && /\d|counter/.test(c)) pseudo.push(c);
  if (/url\("?data:image/.test(getComputedStyle(e).backgroundImage)) banned.push('data-image');
}
return {items: out, plates, banned, pseudo, w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight};
}'''

PAINT = '''c => { let s = document.getElementById('lbl-paint');
  if (!s) { s = document.createElement('style'); s.id = 'lbl-paint'; document.documentElement.appendChild(s); }
  s.textContent = '*{transition:none!important;animation:none!important}' + (c ?
    `[data-lbl=html][data-lbl]{-webkit-text-fill-color:${c}!important}[data-lbl=svg][data-lbl]{fill:${c}!important}` : ''); }'''


def area(p):
    x, y = np.array(p).T
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def intersection(p, q):
    """Area shared by two convex quads."""
    p, q = [list(map(float, v)) for v in p], [list(map(float, v)) for v in q]
    if area(q) < 0:
        q = q[::-1]
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]

        def side(v, a=a, b=b):
            return (b[0] - a[0]) * (v[1] - a[1]) - (b[1] - a[1]) * (v[0] - a[0])

        out = []
        for j in range(len(p)):
            u, v = p[j], p[(j + 1) % len(p)]
            su, sv = side(u), side(v)
            if su >= 0:
                out.append(u)
            if (su >= 0) != (sv >= 0):
                t = su / (su - sv)
                out.append([u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1])])
        p = out
        if not p:
            return 0.0
    return abs(area(p))


def short(s):
    return s.strip()[:34]


def place(p):
    x, y = np.mean(p, 0)
    return f'at {x:.0f},{y:.0f}'


def overlap_and_page(items):
    bad = []
    for it in items:
        if it['clipped'] or any(x < -1 or x > W + 1 or y < -1 or y > H + 1 for p in it['polys'] for x, y in p):
            bad.append(f'page: {short(it["text"])!r} {place(it["polys"][0])}')
    boxes = [(it, p, abs(area(p)), np.min(p, 0), np.max(p, 0)) for it in items for p in it['polys']]
    boxes.sort(key=lambda b: b[3][0])
    for i, (a, p, ap, lo, hi) in enumerate(boxes):
        for b, q, aq, lo2, hi2 in boxes[i + 1:]:
            if lo2[0] >= hi[0]:
                break
            if b['id'] == a['id'] or lo2[1] >= hi[1] or hi2[1] <= lo[1]:
                continue
            s = intersection(p, q)
            if s > 4 and s > 0.08 * min(ap, aq):
                if a['text'] == b['text'] and s > 0.7 * max(ap, aq):
                    continue  # the same string drawn twice as a halo
                bad.append(f'overlap: {short(a["text"])!r} / {short(b["text"])!r} {place(p)}')
    return bad


def ink_box(poly, cover):
    """Where the letters of one line really are (px), or the line box if none can be seen."""
    lo, hi = np.min(poly, 0), np.max(poly, 0)
    x0, y0 = max(0, int(lo[0] * S) - 2), max(0, int(lo[1] * S) - 1)
    c = cover[y0:int(hi[1] * S) + 2, x0:int(hi[0] * S) + 3]
    ys, xs = np.nonzero(c > 0.35) if c.size else ([], [])
    if not len(xs):
        return lo, hi
    return np.array([(x0 + xs.min()) / S, lo[1]]), np.array([(x0 + xs.max() + 1) / S, hi[1]])


def set_apart(box_a, box_b, none):
    """Drawn things that keep two labels apart: a different ground under each, or a rule between."""
    def ground(x0, y0, x1, y1):
        a = none[max(0, int(y0 * S)):int(y1 * S) + 1, max(0, int(x0 * S)):int(x1 * S) + 1]
        return a.reshape(-1, 3) if a.size else np.zeros((1, 3))
    (lo, hi), (lo2, hi2) = box_a, box_b
    left = np.median(ground(lo[0], lo[1], hi[0], hi[1]), 0)
    right = np.median(ground(lo2[0], lo2[1], hi2[0], hi2[1]), 0)
    if np.linalg.norm(left - right) > 60:
        return True
    top, bottom = max(lo[1], lo2[1]), min(hi[1], hi2[1])
    x0, x1 = int(hi[0] * S) + 1, int(lo2[0] * S)
    if x1 <= x0:
        return False
    strip = none[int(top * S):int(bottom * S) + 1, x0:x1]
    far = np.linalg.norm(strip - (left + right) / 2, axis=2) > 60
    return bool(strip.size and (far.mean(0) > 0.8).any())


def neighbours(items, cover):
    """(gap in em, left item, right item, box) for separate labels side by side."""
    boxes = [(it, *ink_box(p, cover), p) for it in items if not it['rotated'] for p in it['polys']]
    found = []
    for a, lo, hi, p in boxes:
        best = None
        for b, lo2, hi2, _ in boxes:
            if a['id'] == b['id'] or lo2[0] <= lo[0]:
                continue
            tall = min(hi[1] - lo[1], hi2[1] - lo2[1])
            if min(hi[1], hi2[1]) - max(lo[1], lo2[1]) < 0.5 * tall:
                continue
            gap = lo2[0] - hi[0]  # between the letters themselves
            if gap > -0.3 * min(a['size'], b['size']) and (best is None or gap < best[0]):
                best = (gap, b, lo2, hi2)
        if best and best[1]['unit'] != a['unit']:
            found.append((best[0] / min(a['size'], best[1]['size']), a, best[1], p, (lo, hi), best[2:]))
    return found


def merged(items, cover, none):
    bad = []
    for gap, a, b, p, box_a, box_b in neighbours(items, cover):
        if gap >= GAP_EM:
            continue
        left, right = a['text'].strip(), b['text'].strip()
        if NUMBER.match(left) and NUMBER.match(right) and gap >= GAP_NUMBERS_EM:
            continue
        # a number with its caption: "24 airports", or a large figure beside lines of small type
        if NUMBER.match(left) and not right[:1].isdigit() and (right[:1].islower() or a['size'] >= 1.6 * b['size']):
            continue
        if UNIT.match(right) or PREFIX.search(left) or JOINER.search(right[:1]) or JOINER.search(left[-1:]):
            continue
        if a['text'] == b['text'] and gap < 0:
            continue
        if set_apart(box_a, box_b, none):
            continue
        bad.append(f'merge: {short(left)!r} runs into {short(right)!r} (gap {gap:.2f} em) {place(p)}')
    return bad


def luminance(a):
    a = a / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return a @ np.array([0.2126, 0.7152, 0.0722])


def ink(page):
    """Screenshots as painted, with the lettering black, white, and left out."""
    def shot():
        return np.asarray(Image.open(io.BytesIO(page.screenshot())).convert('RGB'), float)
    page.evaluate(PAINT, None)
    normal = shot()
    pictures = []
    for c in ('#000000', '#ffffff', 'transparent'):
        page.evaluate(PAINT, c)
        pictures.append(shot())
    page.evaluate(PAINT, None)
    black, white, none = pictures
    cover = np.abs(white - black).max(-1) / 255.0
    ln, lb = luminance(normal), luminance(none)
    ratio = (np.maximum(ln, lb) + 0.05) / (np.minimum(ln, lb) + 0.05)
    return cover, ratio, none


def legibility(items, cover, ratio):
    """Per line of lettering: (item, box, typical contrast or None, worst stretch share)."""
    out = []
    for it in items:
        for p in it['polys']:
            lo, hi = np.min(p, 0), np.max(p, 0)
            x0, y0 = max(0, int(lo[0] * S) - 2), max(0, int(lo[1] * S) - 2)
            x1, y1 = min(W * S, int(hi[0] * S) + 3), min(H * S, int(hi[1] * S) + 3)
            if x1 - x0 < 3 or y1 - y0 < 3:
                continue
            c, r = cover[y0:y1, x0:x1], ratio[y0:y1, x0:x1]
            core = c > max(0.25, 0.7 * c.max())
            if core.sum() < 4:
                out.append((it, p, None, 1.0))  # nothing of it is painted: covered
                continue
            typical, worst = float(np.median(r[core])), 0.0
            step = max(6, int(0.5 * it['size'] * S))
            if not it['rotated']:
                need = max(6, 0.04 * step * step)
                for x in range(0, max(1, core.shape[1] - step + 1), max(1, step // 3)):
                    m = core[:, x:x + step]
                    if m.sum() >= need:
                        worst = max(worst, float((r[:, x:x + step][m] < PART_RATIO).mean()))
            out.append((it, p, typical, worst))
    return out


def contrast_and_size(items, cover, ratio):
    bad, seen = [], set()
    for it, p, typical, worst in legibility(items, cover, ratio):
        if typical is None:
            bad.append(f'contrast: {short(it["text"])!r} is covered or invisible {place(p)}')
        elif typical < WHOLE_RATIO:
            bad.append(f'contrast: {short(it["text"])!r} is too faint ({typical:.1f}:1) {place(p)}')
        elif worst > PART_SHARE:
            bad.append(f'contrast: part of {short(it["text"])!r} is lost against what is behind or over it {place(p)}')
    for it in items:
        if it['size'] < MIN_PX - 0.05 and it['id'] not in seen:
            seen.add(it['id'])
            bad.append(f'small: {short(it["text"])!r} is {it["size"]:.1f} px, under {MIN_PX} {place(it["polys"][0])}')
    return bad


def spills(items, plates, cover, ratio):
    """Lettering that sets out on a box drawn behind it and runs past the box's edge onto
    ground where it cannot be seen."""
    bad = []
    for it in items:
        if it['rotated']:
            continue
        for p in it['polys']:
            lo, hi = np.min(p, 0), np.max(p, 0)
            cx, cy = (lo + hi) / 2
            near = [b for b in plates if b[0] <= cx <= b[2] and b[1] <= cy <= b[3]
                    and b[3] - b[1] <= 3 * it['size'] and b[2] - b[0] <= 500]
            if not near:
                continue
            box = min(near, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
            x0, x1 = max(0, int(lo[0] * S) - 4), min(W * S, int(hi[0] * S) + 5)
            y0, y1 = max(0, int(lo[1] * S)), min(H * S, int(hi[1] * S) + 1)
            if x1 <= x0 or y1 <= y0:
                continue
            ys, xs = np.nonzero(cover[y0:y1, x0:x1] > 0.6)
            xs, ys = xs + x0, ys + y0
            outside = (xs + 0.5 < box[0] * S) | (xs + 0.5 > box[2] * S)
            if outside.sum() and (ratio[ys[outside], xs[outside]] < PART_RATIO).sum() >= 4:
                bad.append(f'contrast: {short(it["text"])!r} spills out of the box behind it {place(p)}')
                break
    return bad


def open_page(browser, html):
    page = browser.new_page(viewport={'width': W, 'height': H}, device_scale_factor=S)
    page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('data:', 'blob:', 'about:', 'file:')) else r.abort())
    page.goto('file://' + os.path.abspath(html), wait_until='load')
    page.evaluate('document.fonts.ready')
    page.wait_for_timeout(1500)
    return page


def problems_on(page, info=None):
    info = info or page.evaluate(COLLECT)
    items = info['items']
    if not items:
        return ['page: no real text found']
    cover, ratio, none = ink(page)
    faint = contrast_and_size(items, cover, ratio)
    spilt = [s for s in spills(items, info['plates'], cover, ratio)]
    return overlap_and_page(items) + merged(items, cover, none) + faint + spilt


def problems(paths):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME)
        out = {}
        for path in paths:
            page = open_page(browser, path)
            out[path] = problems_on(page)
            page.close()
        browser.close()
    return out


def main():
    paths = sys.argv[1:]
    if not paths or not all(os.path.isfile(p) for p in paths):
        print('usage: labels.py PAGE.html [...]', file=sys.stderr)
        sys.exit(2)
    out = problems(paths)
    for path, bad in out.items():
        print(f'{path}: {len(bad)} problem(s)' + (' (page is 1540 x 950; positions in px)' if bad else ''))
        for line in bad:
            print('  ' + line)
    sys.exit(1 if any(out.values()) else 0)


if __name__ == '__main__':
    main()
