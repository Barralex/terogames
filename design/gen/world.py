"""Procedural vector scenery: ridgelines, trees, clouds, props. Everything returns SVG strings.
All compound paths are wound clockwise so nonzero fill unions them."""
import math
import numpy as np

CSS = []
_n = [0]


def reset():
    CSS.clear()
    _n[0] = 0


def _stops(stops):
    s = ''
    for st in stops:
        off, col = st[0], st[1]
        op = st[2] if len(st) > 2 else 1
        _n[0] += 1
        c = f'gs{_n[0]}'
        CSS.append(f'.{c}{{stop-color:{col};stop-opacity:{op}}}')
        s += f'<stop offset="{off}" class="{c}"></stop>'
    return s


def lin(id, stops, x1=0, y1=0, x2=0, y2=1):
    return f'<linearGradient id="{id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{_stops(stops)}</linearGradient>'


def rad(id, stops, cx=0.5, cy=0.5, r=0.5):
    return f'<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}">{_stops(stops)}</radialGradient>'


def f(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def circ(cx, cy, r):
    return f'M{f(cx-r)} {f(cy)}a{f(r)} {f(r)} 0 1 1 {f(2*r)} 0a{f(r)} {f(r)} 0 1 1 {f(-2*r)} 0Z'


def ell(cx, cy, rx, ry):
    return f'M{f(cx-rx)} {f(cy)}a{f(rx)} {f(ry)} 0 1 1 {f(2*rx)} 0a{f(rx)} {f(ry)} 0 1 1 {f(-2*rx)} 0Z'


def rect(x, y, w, h):
    return f'M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}Z'


def pill(x, y, w, h):
    r = h / 2
    return f'M{f(x+r)} {f(y)}h{f(w-2*r)}a{f(r)} {f(r)} 0 0 1 0 {f(h)}h{f(-(w-2*r))}a{f(r)} {f(r)} 0 0 1 0 {f(-h)}Z'


class Ridge:
    def __init__(self, seed, w, base, amp, freqs=(0.9, 1.7, 3.1, 5.3), decay=0.55, n=96, pad=80, tilt=0.0):
        rng = np.random.default_rng(seed)
        self.xs = np.linspace(-pad, w + pad, n)
        y = np.zeros(n)
        for k, fr in enumerate(freqs):
            y += amp * (decay ** k) * np.sin(self.xs / w * 2 * np.pi * fr + rng.uniform(0, 2 * np.pi))
        self.ys = base + y + tilt * (self.xs - w / 2) / w
        self.w = w

    def y(self, x):
        return float(np.interp(x, self.xs, self.ys))

    def _curve(self, pts):
        d = ''
        for i in range(len(pts) - 1):
            p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            d += f'C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}'
        return d

    def path(self, bottom):
        pts = list(zip(self.xs, self.ys))
        return f'M{f(pts[0][0])} {f(bottom)}L{f(pts[0][0])} {f(pts[0][1])}' + self._curve(pts) + f'L{f(pts[-1][0])} {f(bottom)}Z'

    def line(self, xa=None, xb=None, dy=0, step=18):
        xa = self.xs[0] if xa is None else xa
        xb = self.xs[-1] if xb is None else xb
        xs = np.arange(xa, xb + 0.1, step)
        pts = [(x, self.y(x) + dy) for x in xs]
        return f'M{f(pts[0][0])} {f(pts[0][1])}' + self._curve(pts)


# ---------- vegetation (compound, clockwise) ----------
def poly(pts):
    """Closed polygon, forced clockwise (screen coords) so it unions with the rest."""
    A = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if A < 0:
        pts = pts[::-1]
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts) + 'Z'


def euc(x, y, s, rng):
    """Eucalyptus: slim tapered trunk, airy canopy of many small clumps, side branches."""
    d = poly([(x - s * 0.036, y + 4), (x - s * 0.014, y - s * 0.78), (x + s * 0.014, y - s * 0.78), (x + s * 0.036, y + 4)])
    n = int(rng.integers(15, 20))
    for i in range(n):
        ang = rng.uniform(0, 2 * math.pi); rr = math.sqrt(rng.uniform(0, 1))
        cx = x + math.cos(ang) * rr * s * 0.2
        cy = y - s * 0.7 + math.sin(ang) * rr * s * 0.29
        r = s * rng.uniform(0.075, 0.135)
        d += ell(cx, cy, r, r * rng.uniform(0.78, 1.0))
    for side in (-1, 1):
        if rng.random() < 0.85:
            bx = x + side * s * rng.uniform(0.2, 0.3); by = y - s * rng.uniform(0.36, 0.5)
            d += poly([(x, by + s * 0.13), (x, by + s * 0.1), (bx, by - s * 0.005), (bx, by + s * 0.018)])
            for _ in range(4):
                r = s * rng.uniform(0.055, 0.09)
                d += ell(bx + rng.normal(0, s * 0.05), by - s * 0.03 + rng.normal(0, s * 0.035), r, r * 0.85)
    return d


def ombu(x, y, s, rng):
    """Ombú: thick short trunk, very wide canopy."""
    d = f'M{f(x-s*0.2)} {f(y+3)}Q{f(x-s*0.08)} {f(y-s*0.15)} {f(x-s*0.07)} {f(y-s*0.42)}L{f(x+s*0.07)} {f(y-s*0.42)}Q{f(x+s*0.08)} {f(y-s*0.15)} {f(x+s*0.2)} {f(y+3)}Z'
    n = int(rng.integers(9, 13))
    for i in range(n):
        t = i / (n - 1)
        cx = x + (t - 0.5) * s * 1.5 + rng.normal(0, s * 0.03)
        arch = math.sin(math.pi * t)
        cy = y - s * (0.42 + 0.34 * arch) + rng.normal(0, s * 0.02)
        r = s * (0.2 + 0.16 * arch) * rng.uniform(0.85, 1.1)
        d += ell(cx, cy, r, r * 0.82)
    return d


def bush(x, y, s, rng):
    d = ''
    for i in range(int(rng.integers(3, 6))):
        r = s * rng.uniform(0.35, 0.6)
        d += ell(x + rng.normal(0, s * 0.45), y - r * 0.55, r, r * 0.8)
    return d


def palm(x, y, s, rng, lean=0.0):
    """Palm as strokes: returns (trunk_d, fronds_d). Stroke with round caps."""
    tx = x + lean * s
    ty = y - s
    trunk = f'M{f(x)} {f(y+3)}Q{f(x+lean*s*0.2)} {f(y-s*0.55)} {f(tx)} {f(ty)}'
    fr = ''
    n = 9
    for i in range(n):
        a = math.pi * (0.04 + 0.92 * i / (n - 1)) + rng.normal(0, 0.05)
        L = s * rng.uniform(0.42, 0.56)
        ex = tx + math.cos(a) * L
        ey = ty - math.sin(a) * L * 0.55 + L * 0.34 * (abs(math.cos(a)) ** 1.5)
        mx = tx + math.cos(a) * L * 0.5
        my = ty - math.sin(a) * L * 0.75 - L * 0.12
        fr += f'M{f(tx)} {f(ty)}Q{f(mx)} {f(my)} {f(ex)} {f(ey)}'
    return trunk, fr


def grove(ridge, x0, x1, n, smin, smax, rng, kind='euc', sink=2):
    d = ''
    for _ in range(n):
        x = rng.uniform(x0, x1)
        s = rng.uniform(smin, smax)
        y = ridge.y(x) + sink
        d += (euc if kind == 'euc' else ombu if kind == 'ombu' else bush)(x, y, s, rng)
    return d


def grass(x0, x1, ridge, rng, n=200, hmin=10, hmax=34, dy=2):
    """Blades as stroke path."""
    d = ''
    for _ in range(n):
        x = rng.uniform(x0, x1)
        y = ridge.y(x) + dy
        h = rng.uniform(hmin, hmax)
        lean = rng.normal(0, h * 0.35)
        d += f'M{f(x)} {f(y)}q{f(lean*0.2)} {f(-h*0.6)} {f(lean)} {f(-h)}'
    return d


def plumes(x0, x1, ridge, rng, n=10, hmin=50, hmax=110, dy=2):
    """Pampas grass: returns (stalks_d, list of (cx,cy,rx,ry,rot))."""
    st = ''
    pl = []
    for _ in range(n):
        x = rng.uniform(x0, x1)
        y = ridge.y(x) + dy
        k = int(rng.integers(3, 6))
        for j in range(k):
            h = rng.uniform(hmin, hmax)
            lean = rng.normal(0, h * 0.22)
            ex, ey = x + lean, y - h
            st += f'M{f(x + rng.normal(0, 3))} {f(y)}Q{f(x + lean*0.3)} {f(y - h*0.6)} {f(ex)} {f(ey)}'
            rot = math.degrees(math.atan2(lean, h)) * 1.4
            pl.append((ex + lean * 0.06, ey - h * 0.1, h * 0.05 + 2.2, h * 0.17 + 5, rot))
    return st, pl


# ---------- props ----------
def windmill(x, y, h=80, cls='spin'):
    """Molino de campo. Returns svg group (uses currentColor)."""
    hx, hy = x, y - h
    r = h * 0.27
    legs = (f'<path d="M{f(x-h*0.14)} {f(y+2)}L{f(x-h*0.03)} {f(hy)}M{f(x+h*0.14)} {f(y+2)}L{f(x+h*0.03)} {f(hy)}'
            f'M{f(x-h*0.115)} {f(y-h*0.2)}L{f(x+h*0.09)} {f(y-h*0.45)}M{f(x+h*0.115)} {f(y-h*0.2)}L{f(x-h*0.09)} {f(y-h*0.45)}'
            f'M{f(x-h*0.085)} {f(y-h*0.45)}L{f(x+h*0.06)} {f(y-h*0.7)}M{f(x+h*0.085)} {f(y-h*0.45)}L{f(x-h*0.06)} {f(y-h*0.7)}'
            f'M{f(x-h*0.115)} {f(y-h*0.2)}H{f(x+h*0.115)}M{f(x-h*0.085)} {f(y-h*0.45)}H{f(x+h*0.085)}M{f(x-h*0.06)} {f(y-h*0.7)}H{f(x+h*0.06)}" '
            f'style="fill: none; stroke: currentColor; stroke-width: {f(max(1.2, h*0.022))}; stroke-linecap: round"></path>')
    blades = ''
    nb = 14
    for i in range(nb):
        a = 2 * math.pi * i / nb
        a2 = a + 2 * math.pi / nb * 0.62
        p1 = (hx + math.cos(a) * r * 0.22, hy + math.sin(a) * r * 0.22)
        p2 = (hx + math.cos(a) * r, hy + math.sin(a) * r)
        p3 = (hx + math.cos(a2) * r, hy + math.sin(a2) * r)
        p4 = (hx + math.cos(a2) * r * 0.22, hy + math.sin(a2) * r * 0.22)
        blades += f'M{f(p1[0])} {f(p1[1])}L{f(p2[0])} {f(p2[1])}L{f(p3[0])} {f(p3[1])}L{f(p4[0])} {f(p4[1])}Z'
    wheel = f'<g class="{cls}"><path d="{blades}{circ(hx, hy, r*0.16)}" style="fill: currentColor"></path><circle cx="{f(hx)}" cy="{f(hy)}" r="{f(r)}" style="fill: none; stroke: currentColor; stroke-width: {f(max(1, h*0.015))}"></circle></g>'
    tail = f'<path d="M{f(hx)} {f(hy)}L{f(hx+r*1.5)} {f(hy)}L{f(hx+r*2.1)} {f(hy-r*0.38)}L{f(hx+r*2.1)} {f(hy+r*0.38)}L{f(hx+r*1.5)} {f(hy)}Z" style="fill: currentColor; stroke: currentColor; stroke-width: {f(max(1.2, h*0.02))}; stroke-linejoin: round"></path>'
    return legs + tail + wheel


def house(x, y, s=1.0, win='#FFD37A'):
    """Rancho: returns (silhouette_svg using currentColor, lights_svg)."""
    w, h = 54 * s, 22 * s
    body = f'<path d="{rect(x - w/2, y - h, w, h + 3)}M{f(x - w/2 - 5*s)} {f(y - h)}L{f(x - w*0.3)} {f(y - h - 15*s)}L{f(x + w*0.3)} {f(y - h - 15*s)}L{f(x + w/2 + 5*s)} {f(y - h)}Z{rect(x + w*0.18, y - h - 23*s, 6*s, 12*s)}{rect(x - w/2 - 16*s, y - h + 5*s, 16*s, 2.2*s)}{rect(x - w/2 - 15*s, y - h + 5*s, 2*s, h - 2*s)}" style="fill: currentColor"></path>'
    lights = (f'<rect x="{f(x - w*0.3)}" y="{f(y - h + 6*s)}" width="{f(9*s)}" height="{f(9*s)}" rx="{f(1.2*s)}" style="fill: {win}"></rect>'
              f'<rect x="{f(x + w*0.12)}" y="{f(y - h + 6*s)}" width="{f(7*s)}" height="{f(14*s)}" rx="{f(1.2*s)}" style="fill: {win}; opacity: 0.85"></rect>')
    return body, lights


def cow(x, y, s=1.0, flip=False):
    sx = -1 if flip else 1
    return (f'<g transform="translate({f(x)} {f(y)}) scale({f(sx*s)} {f(s)})">'
            f'<path d="M-17 -25h26a6 6 0 0 1 6 6v6h-38v-6a6 6 0 0 1 6 -6ZM-16 -14h3.4v15h-3.4ZM-9.5 -14h3.4v15h-3.4ZM5.5 -14h3.4v15h-3.4ZM11 -14h3.4v15h-3.4ZM9 -25L17 -22L25 -9L28 -3.5L25 -1.5L20.5 -3.5L14 -12L9 -13ZM-22 -24h1.8v13h-1.8Z" style="fill: currentColor"></path></g>')


def fence(ridge, xa, xb, step=44, ph=15, dy=2):
    posts = ''
    x = xa
    while x <= xb:
        yy = ridge.y(x) + dy
        posts += rect(x - 1.4, yy - ph, 2.8, ph + 2)
        x += step
    wires = ridge.line(xa, xb, dy - ph * 0.82, step=22) + ridge.line(xa, xb, dy - ph * 0.45, step=22)
    return (f'<path d="{posts}" style="fill: currentColor"></path>'
            f'<path d="{wires}" style="fill: none; stroke: currentColor; stroke-width: 0.9"></path>')


def stars(w, h, n, rng, ymax=None, sizes=(0.7, 0.9, 1.1, 1.4, 1.8), avoid=None):
    ymax = h if ymax is None else ymax
    groups = ['', '', '']
    for _ in range(n):
        x = rng.uniform(0, w); y = rng.uniform(0, ymax) ** 1.0
        if avoid and avoid(x, y):
            continue
        r = float(rng.choice(sizes))
        groups[int(rng.integers(0, 3))] += circ(x, y, r)
    return groups


def flock(n, rng, spread=120, size=7):
    d = ''
    for i in range(n):
        side = -1 if i % 2 else 1
        k = (i + 1) // 2
        x = -k * spread / n * 1.6 + rng.normal(0, 3)
        y = side * k * spread / n * 0.9 + rng.normal(0, 3)
        s = size * rng.uniform(0.8, 1.15)
        d += f'M{f(x - s)} {f(y - s*0.15)}Q{f(x - s*0.45)} {f(y - s*0.75)} {f(x)} {f(y)}Q{f(x + s*0.45)} {f(y - s*0.75)} {f(x + s)} {f(y - s*0.15)}'
    return d


def streak_cloud(cx, cy, w, rng, rows=4, h=11):
    d = ''
    for i in range(rows):
        ww = w * rng.uniform(0.35, 1.0)
        xx = cx - ww / 2 + rng.normal(0, w * 0.14)
        yy = cy + (i - rows / 2) * h * 0.78
        d += pill(xx, yy, ww, h * rng.uniform(0.8, 1.15))
    return d


def puffy(cx, base, w, h, rng, n=7):
    """Flat-bottom cumulus as compound path: pill base + circles; clip the group below `base` externally."""
    d = pill(cx - w / 2, base - h * 0.42, w, h * 0.42)
    for i in range(n):
        t = (i + 0.5) / n
        arch = math.sin(math.pi * t) ** 0.8
        r = h * (0.22 + 0.34 * arch) * rng.uniform(0.9, 1.12)
        bx = cx - w * 0.42 + w * 0.84 * t + rng.normal(0, w * 0.015)
        d += circ(bx, base - h * 0.22 - r * 0.55 * arch - h * 0.05, r)
    return d


def leafy_branch(x0, y0, x1, y1, bend, n, ls, rng, droop=0.0):
    """Eucalyptus-like branch. Returns (stem_d for stroking, leaves_d compound clockwise)."""
    cx = (x0 + x1) / 2 + bend[0]; cy = (y0 + y1) / 2 + bend[1]
    stem = f'M{f(x0)} {f(y0)}Q{f(cx)} {f(cy)} {f(x1)} {f(y1)}'
    d = ''
    for i in range(n):
        t = (i + 0.6) / n
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        tx = 2 * (1 - t) * (cx - x0) + 2 * t * (x1 - cx); ty = 2 * (1 - t) * (cy - y0) + 2 * t * (y1 - cy)
        side = 1 if i % 2 == 0 else -1
        ang = math.atan2(ty, tx) + side * rng.uniform(0.55, 1.0)
        L = ls * (1 - 0.35 * t) * rng.uniform(0.85, 1.2)
        ex = px + math.cos(ang) * L; ey = py + math.sin(ang) * L + droop * L
        mx, my = (px + ex) / 2, (py + ey) / 2
        nx, ny = -(ey - py), (ex - px)
        ln = math.hypot(nx, ny) or 1
        nx, ny = nx / ln * L * 0.26, ny / ln * L * 0.26
        a = (mx + nx, my + ny); b = (mx - nx, my - ny)
        # orientation: clockwise on screen => positive shoelace
        if (px * a[1] - a[0] * py) + (a[0] * ey - ex * a[1]) + (ex * py - px * ey) < 0:
            a, b = b, a
        d += f'M{f(px)} {f(py)}Q{f(a[0])} {f(a[1])} {f(ex)} {f(ey)}Q{f(b[0])} {f(b[1])} {f(px)} {f(py)}Z'
    return stem, d


def mini_scene(pid, sky, sun, hills, cloud, seed, sunpos=(196, 176), moon=False, nstars=0, rim=None, vb=(300, 400), inner=False):
    rng = np.random.default_rng(seed)
    w, h = vb
    k = h / 400
    o = [f'<defs>{lin(pid + "s", sky)}{rad(pid + "g", [(0, sun, .8), (1, sun, 0)])}'
         f'<mask id="{pid}m"><rect class="mw" width="{w}" height="{h}"></rect><circle class="mb" cx="{sunpos[0] + 13}" cy="{sunpos[1] - 9}" r="27"></circle></mask></defs>',
         f'<rect width="{w}" height="{h}" fill="url(#{pid}s)"></rect>']
    if nstars:
        for i, d in enumerate(stars(w, h, nstars, rng, ymax=h * 0.55)):
            o.append(f'<path class="tw{i}" d="{d}" style="fill: #FFFFFF"></path>')
    o.append(f'<circle cx="{sunpos[0]}" cy="{sunpos[1]}" r="120" fill="url(#{pid}g)"></circle>')
    o.append(f'<circle cx="{sunpos[0]}" cy="{sunpos[1]}" r="32" style="fill: {sun}"' + (f' mask="url(#{pid}m)"' if moon else '') + '></circle>')
    o.append(f'<path d="{streak_cloud(w * 0.3, h * 0.3, 120, rng, rows=3, h=9)}{streak_cloud(w * 0.75, h * 0.58, 110, rng, rows=3, h=8)}" style="fill: {cloud}; opacity: 0.85"></path>')
    cfg = [(250, 9, 7, 12, 20), (286, 13, 4, 22, 34), (326, 15, 3, 36, 54), (372, 9, 0, 0, 0)]
    for i, (b, a, n, s0, s1) in enumerate(cfg):
        r = Ridge(seed * 10 + i, w, b * k, a, freqs=(0.8, 1.9, 3.3), n=36, pad=24)
        veg = grove(r, 0, w, n, s0, s1, rng) if n else ''
        o.append(f'<path d="{r.path(h + 2)}{veg}" style="fill: {hills[i]}"></path>')
        if rim and i < 3:
            o.append(f'<path d="{r.line(step=14)}" style="fill: none; stroke: {rim}; stroke-width: 1.4; opacity: 0.5"></path>')
    if inner:
        return ''.join(o)
    return f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" style="display: block; width: 100%; height: 100%">{"".join(o)}</svg>'


def wave(y, amp, period, x0=-480, x1=1920):
    half = period / 2
    n = int((x1 - x0) / half)
    return f'M{x0} {y}q{f(half/2)} {f(-amp)} {f(half)} 0' + f't{f(half)} 0' * (n - 1)


def school(n, rng, spread=(180, 70), size=14):
    """The fish of one school as (x, y, s): the snout at (x, y), facing left, s long.
    Three draws of rng per fish, always in this order: the rest of a board draws after them."""
    try:
        n = max(0, int(n))
    except (TypeError, ValueError):
        n = 0
    out = []
    for _ in range(n):
        x = rng.normal(0, spread[0] / 2); y = rng.normal(0, spread[1] / 2)
        s = size * rng.uniform(0.7, 1.25)
        out.append((float(x), float(y), float(s)))
    return out


def fish_school(n, rng, spread=(180, 70), size=14):
    """A whole school merged into one path: for a far, blurred school where nothing moves per fish."""
    return ''.join(f'M{f(x)} {f(y)}q{f(s*0.5)} {f(-s*0.34)} {f(s)} 0q{f(-s*0.5)} {f(s*0.34)} {f(-s)} 0ZM{f(x+s*0.86)} {f(y)}l{f(s*0.36)} {f(-s*0.26)}v{f(s*0.52)}Z'
                   for x, y, s in school(n, rng, spread, size) if s > 0)


# One fish of length 1, the snout at 0 0: the body and, apart, the tail so it can beat from its root.
FISH_BODY = 'M0 0q.5-.34 1 0q-.5.34-1 0Z'
FISH_TAIL = 'M.86 0l.36-.26v.52Z'
FISH_KINDS = 6     # gaits: fy0 to fy5 in FISH_CSS, handed out in turn so neighbours do not beat in step
FISH_CSS = ('.fy{transform-box:fill-box;transform-origin:50% 50%;animation:fy 3.4s ease-in-out infinite alternate}'
            '.fyt{transform-box:fill-box;transform-origin:0 50%;animation:fyt .9s ease-in-out infinite alternate}'
            '@keyframes fy{from{transform:translate(.07px,-.09px) rotate(-2deg)}to{transform:translate(-.09px,.09px) rotate(2deg)}}'
            '@keyframes fyt{from{transform:rotate(-17deg)}to{transform:rotate(17deg)}}'
            '.fy1{animation-duration:4.1s;animation-delay:-1.3s}.fy1 .fyt{animation-duration:1.05s;animation-delay:-.4s}'
            '.fy2{animation-duration:2.9s;animation-delay:-2.2s}.fy2 .fyt{animation-duration:.78s;animation-delay:-.2s}'
            '.fy3{animation-duration:3.7s;animation-delay:-.6s}.fy3 .fyt{animation-duration:.96s;animation-delay:-.7s}'
            '.fy4{animation-duration:4.6s;animation-delay:-3.1s}.fy4 .fyt{animation-duration:1.15s;animation-delay:-.9s}'
            '.fy5{animation-duration:3.1s;animation-delay:-1.8s}.fy5 .fyt{animation-duration:.85s;animation-delay:-.55s}')


def fish_swim(n, rng, spread=(180, 70), size=14):
    """A school where every fish is its own group: it bobs and yaws a little and its tail beats.
    Same draws of rng as fish_school(). At rest (no animation) every fish lies straight, as drawn."""
    o = []
    for i, (x, y, s) in enumerate(school(n, rng, spread, size)):
        if not s > 0:
            continue
        o.append(f'<g transform="translate({f(x)} {f(y)}) scale({s:.2f})"><g class="fy fy{i % FISH_KINDS}">'
                 f'<path d="{FISH_BODY}"></path><path class="fyt" d="{FISH_TAIL}"></path></g></g>')
    return ''.join(o)


def kelp(x, y, h, rng, w=1.0):
    """Returns (stem_d, list of leaf ellipses (cx,cy,rx,ry,rot))."""
    segs = max(4, int(h / 46))
    d = f'M{f(x)} {f(y)}'
    leaves = []
    cx_prev, cy_prev = x, y
    amp = rng.uniform(12, 22) * w
    for i in range(segs):
        side = 1 if i % 2 == 0 else -1
        ny = y - h * (i + 1) / segs
        nx = x + rng.normal(0, 5)
        mx = (cx_prev + nx) / 2 + side * amp; my = (cy_prev + ny) / 2
        d += f'Q{f(mx)} {f(my)} {f(nx)} {f(ny)}'
        L = (26 + 14 * (1 - i / segs)) * w
        leaves.append((mx + side * L * 0.55, my - 4, L, L * 0.3, -side * 28))
        cx_prev, cy_prev = nx, ny
    leaves.append((cx_prev, cy_prev - 12, 9 * w, 18 * w, 0))
    return d, leaves


def starfish(x, y, r, rot=0):
    pts = []
    for i in range(10):
        a = math.radians(rot) + math.pi * i / 5 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return poly(pts)
