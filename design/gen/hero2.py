"""Hero of Mar adentro, v3: a coast drawn with more craft and a full day > dusk > night > dawn loop.
Sky = three stacked CSS layers (day, dusk, night). Scene = one SVG anchored to the bottom, every object
drawn three times (one palette per phase) and cross-faded. Lights (lamp, beam, windows, stars) only at night."""
import math
import numpy as np
import world as W
from world import lin, rad, f, circ, ell, pill, poly
import bottle as B

T = 60            # seconds per full day
VW, VH = 1440, 800
HZ = 652          # horizon
WL = 744          # the cut: where the surface meets the underwater section
U0 = {'d': '#22A3B4', 'k': '#1F5A8E', 'n': '#0B2C5A'}

SKY = {
    'd': 'radial-gradient(90% 120% at 0% 10%, rgba(6, 46, 110, 0.5), rgba(6, 46, 110, 0) 70%), linear-gradient(180deg, #0E579C 0%, #1873B6 42%, #2B90C8 68%, #74C1DA 90%, #A9DDE0 100%)',
    'k': 'linear-gradient(180deg, #14164E 0%, #2E2672 30%, #7A3888 56%, #D85C7C 76%, #FF9A62 91%, #FFCB86 100%)',
    'n': 'radial-gradient(1.2px 1.2px at 40px 60px, #FFFFFF 50%, transparent 51%), radial-gradient(1px 1px at 150px 130px, #DCE8FF 50%, transparent 51%), radial-gradient(1.4px 1.4px at 250px 40px, #FFFFFF 50%, transparent 51%), radial-gradient(1px 1px at 90px 200px, #BFD2FF 50%, transparent 51%), radial-gradient(1px 1px at 300px 180px, #FFFFFF 50%, transparent 51%), linear-gradient(180deg, #040A2A 0%, #091644 40%, #102767 72%, #1B3C86 92%, #28508F 100%)',
}

PAL = {
    'd': dict(haze='#FFF1CF', hazeo=.62, cir='#FFFFFF', ciro=.5, cumT='#FFFFFF', cumM='#F1F8FC', cumS='#A9D2EA', cumo=.96,
              isl1='#6FB2D4', isl2='#4E99C2', sea0='#17689C', sea1='#1C88AA', hzl='#CFF3F2', b1='#1E93AF', b2='#219CB3', foam='#E9FFFB', foamo=.9, glint='#FFFFFF',
              rkL='#EBD6B0', rkM='#C6A888', rkS='#96797A', rkD='#5F4E60', wet='#3B4A66', grL='#B5CF68', grM='#7FA54C', grS='#52803F', plume='#F6EBC8',
              twL='#FFFEF8', twS='#CFCBD4', twS2='#B4B1C2', red='#DB5840', redS='#A63C37', dark='#243240', glass='#BCE6F2', glassS='#8CC3DA', lamp='#F3E7BC',
              wall='#FFF8EA', wallS='#D3C8C6', roof='#CB5A40', roofS='#96403A', win='#3F5A6E', door='#2F4C5C', stone='#B9AAA0',
              hull='#F7F2E8', hullS='#C7C0BC', stripe='#DB5840', sail='#FFFFFF', sailS='#D6E2EA', mast='#3A2E2A', tree='#5E8C46', treeS='#3F6C3E', trunk='#5A4638',
              refl='#0E5F8C', bird='#0C3550'),
    'k': dict(haze='#FFC078', hazeo=.85, cir='#FFB7A0', ciro=.6, cumT='#8D6AA6', cumM='#F08E78', cumS='#5B3F86', cumo=.92,
              isl1='#8A4F8E', isl2='#63397C', sea0='#E48A72', sea1='#5A5092', hzl='#FFE2A8', b1='#454A90', b2='#31508F', foam='#FFD9C4', foamo=.75, glint='#FFE0B0',
              rkL='#D98C72', rkM='#7E4E6E', rkS='#4C3460', rkD='#30224A', wet='#231C44', grL='#C08A5A', grM='#5A466A', grS='#3A3058', plume='#FFC89A',
              twL='#FFD2A8', twS='#8C6C98', twS2='#6C5488', red='#C2473F', redS='#6C2E4E', dark='#221A38', glass='#FFD79A', glassS='#C98A7A', lamp='#FFF2B8',
              wall='#FFCDA6', wallS='#84658E', roof='#A8453F', roofS='#5C2C4C', win='#FFD27A', door='#2C2040', stone='#7A5A78',
              hull='#F2B49A', hullS='#7A5A88', stripe='#B4443E', sail='#FFD9B8', sailS='#B07A96', mast='#2A1E30', tree='#4C3E62', treeS='#352A50', trunk='#2A2038',
              refl='#2A2A66', bird='#2A1E40'),
    'n': dict(haze='#3C68B4', hazeo=.42, cir='#8FA6DA', ciro=.22, cumT='#3A4E8E', cumM='#22336C', cumS='#131F50', cumo=.8,
              isl1='#10204E', isl2='#0B173E', sea0='#17366F', sea1='#0C2A58', hzl='#5F86C8', b1='#0E2E60', b2='#0F3568', foam='#9DBCEA', foamo=.55, glint='#BCD2F6',
              rkL='#3A5290', rkM='#1E2E5E', rkS='#131E46', rkD='#0B1332', wet='#070D26', grL='#35558A', grM='#1D3458', grS='#13254A', plume='#7C96C8',
              twL='#A9BCE6', twS='#4A5C94', twS2='#39497E', red='#6A3A60', redS='#3E2650', dark='#0C1228', glass='#FFF2B0', glassS='#FFD978', lamp='#FFFBE0',
              wall='#6E82B8', wallS='#3A4A80', roof='#3C2E56', roofS='#261E42', win='#FFD27A', door='#141A36', stone='#2E3C6C',
              hull='#6E82B8', hullS='#33427A', stripe='#5A3458', sail='#9CB0DE', sailS='#5568A0', mast='#0C1228', tree='#16284A', treeS='#0F1C3A', trunk='#0C1228',
              refl='#081A40', bird='#0C1228'),
}


def P(pts, close=True):
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts) + ('Z' if close else '')


def tri(fn):
    """Opaque object in its three palettes: day below, dusk and night fade in on top."""
    return fn('d') + f'<g class="pk">{fn("k")}</g><g class="pn">{fn("n")}</g>'


def trix(fn):
    """Translucent object: the three versions cross-fade so density stays constant."""
    return f'<g class="xd">{fn("d")}</g><g class="xk">{fn("k")}</g><g class="pn">{fn("n")}</g>'


# ------------------------------------------------------------------ swell
LOOP = 480   # every band repeats each 480 units, so translating by 480 loops seamlessly
SW = {'F': dict(y=WL, comps=[(6.2, 2, 0.0), (3.0, 3, 1.3), (1.3, 5, 0.6)], dur=20),
      'B': dict(y=723, comps=[(4.0, 2, 2.1), (2.2, 3, 0.4), (0.9, 7, 1.0)], dur=30),
      'A': dict(y=705, comps=[(2.4, 3, 0.9), (1.4, 4, 2.2), (0.7, 7, 0.0)], dur=44)}


def surf(key, x):
    w = SW[key]
    return w['y'] - sum(a_ * math.sin(2 * math.pi * k * x / LOOP + ph) for a_, k, ph in w['comps'])


def swell(key, x0=-480, x1=2400, step=16):
    pts = [(x, surf(key, x)) for x in range(x0, x1 + 1, step)]
    d = f'M{pts[0][0]} {f(pts[0][1])}'
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        d += f'C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} {f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {p2[0]} {f(p2[1])}'
    return d


def ride(name, key, x, n=24, tilt=1.25):
    """Keyframes for something floating at x on band `key`: it follows the height and the slope of the water."""
    w = SW[key]
    kf = ''
    for i in range(n + 1):
        xx = x + LOOP * i / n          # the band moves left, so the water under x is the profile further right
        dy = surf(key, xx) - w['y']
        slope = (surf(key, xx + 2) - surf(key, xx - 2)) / 4
        kf += f'{f(100 * i / n)}%{{transform:translateY({f(dy)}px) rotate({f(math.degrees(math.atan(slope)) * tilt)}deg)}}'
    return f'@keyframes {name}{{{kf}}}'


# ------------------------------------------------------------------ clouds
def cumulus_d(cx, base, w, h, rng):
    n = max(6, int(w / (h * 0.5)))
    d = pill(cx - w * 0.5, base - h * 0.55, w, h * 0.55)
    for i in range(n):
        t = (i + .5) / n
        env = math.sin(math.pi * t) ** .75 * (0.7 + 0.55 * math.sin(math.pi * (t * 0.85 + 0.05)))
        r = h * (0.22 + 0.5 * env) * rng.uniform(.72, 1.22)
        x = cx - w * .46 + w * .92 * t + rng.normal(0, w * .02)
        y = base - h * .3 - r * .5 - h * .2 * env * rng.uniform(0, 1)
        d += ell(x, y, r * 1.28, r)
    return d


def cumulus(cid, cx, base, w, h, seed):
    r1 = np.random.default_rng(seed); r2 = np.random.default_rng(seed + 100)
    back = cumulus_d(cx + w * .03, base + h * .26, w * .94, h * .78, r2)
    front = cumulus_d(cx, base, w, h, r1)

    def one(ph):
        p = PAL[ph]
        return (f'<defs>{lin(cid + ph + "a", [(0, p["cumS"], p["cumo"] * .8), (.5, p["cumS"], p["cumo"] * .5), (1, p["cumS"], 0)])}'
                f'{lin(cid + ph + "b", [(0, p["cumT"], p["cumo"]), (.42, p["cumM"], p["cumo"] * .9), (.78, p["cumM"], p["cumo"] * .25), (1, p["cumM"], 0)])}</defs>'
                f'<path d="{back}" fill="url(#{cid}{ph}a)"></path><path d="{front}" fill="url(#{cid}{ph}b)"></path>')
    return trix(one)


def wisps(seed, cx, cy, w, n=7, rot=-5):
    rng = np.random.default_rng(seed)
    d = []
    for i in range(n):
        L = w * rng.uniform(.35, 1); x = cx - w / 2 + rng.uniform(0, w - L); y = cy + rng.normal(0, 14)
        th = rng.uniform(2.2, 5.5); bend = rng.uniform(4, 16)
        d.append(f'M{f(x)} {f(y)}Q{f(x + L * .5)} {f(y - bend - th)} {f(x + L)} {f(y - bend * .3)}Q{f(x + L * .55)} {f(y - bend + th * .6)} {f(x)} {f(y)}Z')

    def one(ph):
        p = PAL[ph]
        return f'<g transform="rotate({rot} {cx} {cy})" style="opacity: {p["ciro"]}">' + ''.join(f'<path d="{x}" style="fill: {p["cir"]}"></path>' for x in d) + '</g>'
    return trix(one)


# ------------------------------------------------------------------ the headland
TOP = [(1112, 474), (1150, 466), (1200, 462), (1260, 460), (1320, 454), (1372, 444), (1410, 431), (1440, 421), (1490, 406)]
LEFT = [(990, 682), (1002, 664), (1016, 644), (1034, 632), (1040, 604), (1056, 588), (1060, 556), (1078, 540), (1086, 510), (1104, 496), (1112, 474)]
BASE = [(990, 682), (1100, 694), (1200, 706), (1320, 718), (1490, 728)]


def interp(pts, x):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return float(np.interp(x, xs, ys))


def topy(x):
    return interp(TOP, x)


def basey(x):
    return interp(BASE, x)


def headland_geo():
    rng = np.random.default_rng(41)
    g = {}
    g['sil'] = P(LEFT + TOP[1:] + [(1490, 760), (990, 760)])
    # the face as slanted strips with shared zigzag edges
    xt = [1112, 1136, 1170, 1198, 1246, 1272, 1326, 1350, 1402, 1436, 1490]
    lean = [-58, -40, -30, -26, -10, -6, 6, 10, 16, 20, 22]
    edges = []
    for i, x in enumerate(xt):
        yt = topy(x); xb = x + lean[i]; yb = 760
        pts = [(x, yt)]
        for k in range(1, 5):
            t = k / 5
            pts.append((x + (xb - x) * t + rng.normal(0, 7), yt + (yb - yt) * t))
        pts.append((xb, yb))
        edges.append(pts)
    tones = ['L', 'M', 'S', 'L', 'M', 'S', 'M', 'L', 'S', 'M']
    strips = {'L': '', 'M': '', 'S': ''}
    for i in range(len(xt) - 1):
        strips[tones[i]] += poly(edges[i] + edges[i + 1][::-1])
    g['strips'] = strips
    # the sunlit seaward face (left of the first edge)
    g['lit'] = poly(LEFT + edges[0][1:-1][::-1] + [(1040, 760), (990, 760)])
    g['lit2'] = poly([LEFT[2], LEFT[3], LEFT[4], (1058, 620), (1040, 660), (1014, 676)]) + poly([LEFT[6], LEFT[7], LEFT[8], (1100, 530), (1086, 566), (1064, 580)])
    # overhang shadow under the grass
    ov = [(x, topy(x) + 2) for x in range(1100, 1491, 26)]
    un = [(x + rng.normal(0, 4), topy(x) + rng.uniform(16, 34)) for x in range(1490, 1099, -22)]
    g['over'] = poly(ov + un)
    # cracks: thin tapered wedges
    cr = ''
    for x in [1152, 1186, 1226, 1262, 1300, 1342, 1380, 1420, 1462]:
        yt = topy(x) + rng.uniform(20, 60); h = rng.uniform(70, 170); w = rng.uniform(2.5, 5.5); dx = rng.normal(0, 10)
        cr += poly([(x - w, yt), (x + w, yt), (x + dx * .5 + w * .5, yt + h * .5), (x + dx, yt + h), (x + dx * .5 - w * .6, yt + h * .5)])
    g['cracks'] = cr
    # strata: broken horizontal lines
    st = ''
    for y0 in [520, 566, 610, 650]:
        x = 1120 + rng.uniform(0, 30)
        while x < 1480:
            L = rng.uniform(26, 90)
            st += f'M{f(x)} {f(y0 + (x - 1120) * .03 + rng.normal(0, 3))}l{f(L)} {f(rng.normal(0, 3))}'
            x += L + rng.uniform(20, 70)
    g['strata'] = st
    # grass cap with tufts hanging over the edge
    capt = [(1098, 484)] + [(x, topy(x) - 3) for x in range(1112, 1491, 14)]
    capb = []
    for x in range(1490, 1105, -11):
        capb.append((x, topy(x) + rng.uniform(6, 13) + (9 if rng.random() < .22 else 0)))
    capb += [(1104, 500), (1096, 496)]
    g['cap'] = poly(capt + capb)
    g['capline'] = P([(x, topy(x) - 3) for x in range(1112, 1491, 14)], close=False)
    blades = ''
    for x in np.arange(1104, 1488, 4.2):
        hh = rng.uniform(4, 11); lean_ = rng.uniform(1.5, 5)
        y = topy(x) - 2
        blades += poly([(x - 1.6, y + 2), (x + lean_, y - hh), (x + 1.8, y + 2)])
    g['blades'] = blades
    # pampas plumes in three clumps
    pl = []
    for (cx, n) in [(1138, 5), (1178, 4), (1352, 6), (1466, 5)]:
        stems = ''; heads = ''
        for i in range(n):
            x0 = cx + rng.normal(0, 7); y0 = topy(x0) - 2
            hh = rng.uniform(20, 36); ln = rng.uniform(4, 14)
            x1 = x0 + ln; y1 = y0 - hh
            stems += f'M{f(x0)} {f(y0)}Q{f(x0 + ln * .2)} {f(y0 - hh * .6)} {f(x1)} {f(y1)}'
            heads += f'<ellipse cx="{f(x1 + 2.5)}" cy="{f(y1 - 3)}" rx="2.6" ry="7.5" transform="rotate({f(24 + ln * 2)} {f(x1)} {f(y1)})"></ellipse>'
        tuft = ''
        for i in range(9):
            a = -math.pi / 2 + (i - 4) * .26 + rng.normal(0, .05); L = rng.uniform(9, 17)
            tuft += poly([(cx - 2, topy(cx)), (cx + math.cos(a) * L + 4, topy(cx) + math.sin(a) * L), (cx + 2, topy(cx))])
        pl.append((stems, heads, tuft))
    g['plumes'] = pl
    # boulders at the foot
    bl = []
    for (x, y, s) in [(1010, 690, 18), (1052, 698, 26), (1118, 704, 20), (1180, 712, 30), (1260, 720, 22), (1350, 726, 34), (1436, 732, 26)]:
        body = poly([(x - s, y + s * .5), (x - s * .8, y - s * .15), (x - s * .25, y - s * .62), (x + s * .4, y - s * .5), (x + s, y + s * .05), (x + s * 1.05, y + s * .5)])
        top = poly([(x - s * .8, y - s * .15), (x - s * .25, y - s * .62), (x + s * .4, y - s * .5), (x + s * .1, y - s * .12), (x - s * .5, y + s * .02)])
        bl.append((body, top))
    g['boulders'] = bl
    # sea stacks off the tip
    sk = []
    for (x, y, s, hgt) in [(948, 684, 13, 1.5), (918, 688, 8, 1.0), (972, 690, 9, .8)]:
        body = poly([(x - s, y + 4), (x - s * .7, y - s * hgt * .6), (x - s * .1, y - s * hgt), (x + s * .5, y - s * hgt * .7), (x + s, y + 4)])
        lit = poly([(x - s, y + 4), (x - s * .7, y - s * hgt * .6), (x - s * .1, y - s * hgt), (x - s * .2, y - s * hgt * .3), (x - s * .5, y + 4)])
        sk.append((body, lit, x, y, s))
    g['stacks'] = sk
    return g


GEO = headland_geo()
LX, LY = 1228, 273      # the lamp


def lighthouse(ph):
    p = PAL[ph]
    x = LX
    tb, tt = 446, 292            # tower bottom / top (under the gallery)
    wb, wt = 20, 12.5
    tower = P([(x - wb, tb), (x - wt, tt), (x + wt, tt), (x + wb, tb)])

    def tx(y, side):
        t = (y - tt) / (tb - tt)
        return x + side * (wt + (wb - wt) * t)
    o = [f'<defs>{lin("lhT" + ph, [(0, p["twL"]), (.52, p["twL"]), (.68, p["twS"]), (1, p["twS2"])], 0, 0, 1, 0)}{lin("lhR" + ph, [(0, p["red"]), (.52, p["red"]), (.68, p["redS"]), (1, p["redS"])], 0, 0, 1, 0)}'
         f'{lin("lhG" + ph, [(0, p["glass"]), (1, p["glassS"])], 0, 0, 1, 0)}<clipPath id="lhC{ph}"><path d="{tower}"></path></clipPath></defs>']
    # cast shadow on the grass
    o.append(f'<path d="{P([(x - 8, 462), (x + 22, 458), (x + 110, 452), (x + 96, 460)])}" style="fill: {p["grS"]}; opacity: 0.7"></path>')
    # plinth
    o.append(f'<path d="{P([(x - 27, 463), (x - 24, 446), (x + 24, 446), (x + 27, 462)])}" style="fill: {p["stone"]}"></path><path d="{P([(x + 6, 446), (x + 24, 446), (x + 27, 462), (x + 8, 463)])}" style="fill: {p["twS2"]}; opacity: 0.55"></path>')
    o.append(f'<rect x="{x - 25}" y="443" width="50" height="5" rx="1.5" style="fill: {p["twL"]}"></rect><rect x="{x + 5}" y="443" width="20" height="5" rx="1.5" style="fill: {p["twS"]}"></rect>')
    # tower
    o.append(f'<path d="{tower}" fill="url(#lhT{ph})"></path>')
    o.append(f'<g clip-path="url(#lhC{ph})"><rect x="{x - 30}" y="336" width="60" height="30" fill="url(#lhR{ph})"></rect>'
             f'<rect x="{x - 30}" y="292" width="60" height="9" style="fill: {p["twS2"]}; opacity: 0.6"></rect></g>')
    # windows and door
    for (wy, dx) in [(316, -2), (384, 3), (418, -5)]:
        o.append(f'<rect x="{x + dx - 2.5}" y="{wy}" width="5" height="10" rx="2.5" style="fill: {p["dark"] if ph != "n" else p["win"]}"></rect><rect x="{x + dx - 4}" y="{wy + 10}" width="8" height="1.8" style="fill: {p["twS"]}"></rect>')
    o.append(f'<path d="M{x - 6} 446V432a6 6 0 0 1 12 0V446Z" style="fill: {p["door"]}"></path><rect x="{x - 9}" y="446" width="18" height="3" style="fill: {p["twS"]}"></rect>')
    # gallery: corbel, deck, railing
    o.append(f'<path d="{P([(x - wt, 300), (x - 21, 289), (x + 21, 289), (x + wt, 300)])}" style="fill: {p["twS"]}"></path>'
             f'<rect x="{x - 23}" y="285" width="46" height="5" rx="1.5" style="fill: {p["dark"]}"></rect>')
    rail = ''.join(f'M{x + dx} 285V273' for dx in range(-21, 22, 6))
    o.append(f'<path d="{rail}M{x - 22} 273H{x + 22}M{x - 22} 279H{x + 22}" style="fill: none; stroke: {p["dark"]}; stroke-width: 1.3"></path>')
    # lantern room
    o.append(f'<rect x="{x - 10.5}" y="259" width="21" height="26" fill="url(#lhG{ph})"></rect>'
             f'<path d="M{x - 10.5} 259V285M{x - 3.5} 259V285M{x + 3.5} 259V285M{x + 10.5} 259V285M{x - 10.5} 272H{x + 10.5}" style="fill: none; stroke: {p["dark"]}; stroke-width: 1.5"></path>')
    if ph == 'd':
        o.append(f'<path d="M{x - 8} 283L{x - 2} 261H{x + 1}L{x - 5} 283Z" style="fill: #FFFFFF; opacity: 0.55"></path>')
    # roof, ball and rod
    o.append(f'<path d="M{x - 14} 259Q{x - 11} 247 {x} 240Q{x + 11} 247 {x + 14} 259Z" fill="url(#lhR{ph})"></path><rect x="{x - 15}" y="257" width="30" height="3.5" rx="1.5" style="fill: {p["dark"]}"></rect>'
             f'<circle cx="{x}" cy="238" r="3" style="fill: {p["dark"]}"></circle><path d="M{x} 236V222" style="fill: none; stroke: {p["dark"]}; stroke-width: 1.6; stroke-linecap: round"></path>')
    return ''.join(o)


def cottage(ph):
    p = PAL[ph]
    o = []
    # low stone wall with posts, seaward
    posts = ''.join(f'M{xx} {f(topy(xx) - 2)}v-9' for xx in range(1126, 1198, 12))
    o.append(f'<path d="{posts}" style="fill: none; stroke: {p["trunk"]}; stroke-width: 2; stroke-linecap: round"></path><path d="M1126 {f(topy(1126) - 8)}L1186 {f(topy(1186) - 8)}" style="fill: none; stroke: {p["trunk"]}; stroke-width: 1; opacity: 0.7"></path>')
    # house
    o.append(f'<path d="{P([(1262, 458), (1262, 430), (1330, 428), (1330, 456)])}" style="fill: {p["wall"]}"></path><path d="{P([(1306, 429), (1330, 428), (1330, 456), (1306, 457)])}" style="fill: {p["wallS"]}"></path>')
    o.append(f'<path d="{P([(1255, 432), (1268, 410), (1322, 408), (1337, 430)])}" style="fill: {p["roof"]}"></path><path d="{P([(1300, 409), (1322, 408), (1337, 430), (1304, 431)])}" style="fill: {p["roofS"]}"></path>'
             f'<path d="M1255 432L1337 430" style="fill: none; stroke: {p["roofS"]}; stroke-width: 2"></path>'
             f'<rect x="1308" y="398" width="8" height="14" style="fill: {p["wallS"]}"></rect><rect x="1306" y="396" width="12" height="3.5" style="fill: {p["roofS"]}"></rect>')
    o.append(f'<rect x="1270" y="437" width="10" height="11" rx="1" style="fill: {p["win"]}"></rect><rect x="1312" y="436" width="10" height="11" rx="1" style="fill: {p["win"]}"></rect>'
             f'<path d="M1275 437v11M1270 442.500h10M1317 436v11M1312 441.500h10" style="fill: none; stroke: {p["wallS"]}; stroke-width: 1"></path>'
             f'<path d="M1288 458V442a5 5 0 0 1 10 0V458Z" style="fill: {p["door"]}"></path>')
    # shed
    o.append(f'<path d="{P([(1336, 456), (1336, 440), (1358, 437), (1358, 454)])}" style="fill: {p["wallS"]}"></path><path d="{P([(1332, 441), (1360, 434), (1362, 438), (1334, 445)])}" style="fill: {p["roofS"]}"></path>')
    return ''.join(o)


def tree(x, y, s, ph, seed):
    """Wind-bent coastal tree: the crown leans away from the sea."""
    p = PAL[ph]
    rng = np.random.default_rng(seed)
    trunk = f'M{f(x - s * .05)} {f(y)}Q{f(x + s * .02)} {f(y - s * .45)} {f(x + s * .28)} {f(y - s * .7)}L{f(x + s * .36)} {f(y - s * .66)}Q{f(x + s * .1)} {f(y - s * .4)} {f(x + s * .07)} {f(y)}Z'
    crown = ''; lite = ''
    for i in range(7):
        t = i / 6
        cx = x + s * (.1 + .78 * t) + rng.normal(0, s * .03); cy = y - s * (.78 + .16 * math.sin(math.pi * t)) + rng.normal(0, s * .02)
        r = s * (.16 + .1 * math.sin(math.pi * (t * .8 + .1)))
        crown += ell(cx, cy, r * 1.25, r)
        if i < 5:
            lite += ell(cx - r * .3, cy - r * .35, r * .8, r * .5)
    return (f'<path d="{trunk}" style="fill: {p["trunk"]}"></path><path d="{crown}" style="fill: {p["treeS"]}"></path><path d="{lite}" style="fill: {p["tree"]}"></path>')


def headland(ph):
    p = PAL[ph]; g = GEO
    o = [f'<defs>{lin("hlW" + ph, [(0, p["wet"], 0), (.72, p["wet"], 0), (1, p["wet"], .78)])}<clipPath id="hlC{ph}"><path d="{g["sil"]}"></path></clipPath></defs>']
    o.append(f'<path d="{g["sil"]}" style="fill: {p["rkM"]}"></path>')
    o.append(f'<g clip-path="url(#hlC{ph})"><path d="{g["strips"]["L"]}" style="fill: {p["rkL"]}; opacity: 0.55"></path><path d="{g["strips"]["S"]}" style="fill: {p["rkS"]}; opacity: 0.8"></path>'
             f'<path d="{g["lit"]}" style="fill: {p["rkL"]}"></path><path d="{g["lit2"]}" style="fill: #FFFFFF; opacity: {0.22 if ph != "n" else 0.08}"></path>'
             f'<path d="{g["over"]}" style="fill: {p["rkD"]}; opacity: 0.6"></path><path d="{g["cracks"]}" style="fill: {p["rkD"]}; opacity: 0.75"></path>'
             f'<path d="{g["strata"]}" style="fill: none; stroke: {p["rkD"]}; stroke-width: 1.6; stroke-linecap: round; opacity: 0.32"></path>'
             f'<rect x="980" y="470" width="520" height="290" fill="url(#hlW{ph})"></rect></g>')
    for body, top in g['boulders']:
        o.append(f'<path d="{body}" style="fill: {p["rkS"]}"></path><path d="{top}" style="fill: {p["rkL"]}; opacity: 0.8"></path>')
    o.append(f'<path d="{g["cap"]}" style="fill: {p["grM"]}"></path><path d="{g["blades"]}" style="fill: {p["grM"]}"></path>'
             f'<path d="{g["capline"]}" style="fill: none; stroke: {p["grL"]}; stroke-width: 2.4; stroke-linecap: round; opacity: 0.9"></path>')
    for k, (stems, heads, tuft) in enumerate(g['plumes']):
        o.append(f'<path d="{tuft}" style="fill: {p["grS"]}"></path><g class="sway s{k % 3}"><path d="{stems}" style="fill: none; stroke: {p["grL"]}; stroke-width: 1.2; stroke-linecap: round"></path><g style="fill: {p["plume"]}">{heads}</g></g>')
    o.append(tree(1388, topy(1400) + 2, 62, ph, 5) + tree(1442, topy(1450) + 2, 44, ph, 6))
    o.append(cottage(ph))
    o.append(lighthouse(ph))
    return ''.join(o)


def stacks(ph):
    p = PAL[ph]
    o = ''
    for body, lit, x, y, s in GEO['stacks']:
        o += f'<path d="{body}" style="fill: {p["rkS"]}"></path><path d="{lit}" style="fill: {p["rkL"]}"></path><ellipse class="foamp" cx="{x}" cy="{y + 4}" rx="{f(s * 1.5)}" ry="2.2" style="fill: {p["foam"]}; opacity: {p["foamo"] * .8}"></ellipse>'
    return o


# ------------------------------------------------------------------ boat
def boat(ph):
    p = PAL[ph]
    o = (f'<path d="M-30 0C-22 2 22 2 34 -2L27 9H-22Z" style="fill: {p["hull"]}"></path><path d="M-27 4H30L27 9H-22Z" style="fill: {p["stripe"]}"></path>'
         f'<path d="M0 -58V0" style="fill: none; stroke: {p["mast"]}; stroke-width: 1.8"></path>'
         f'<path d="M3 -55C14 -38 22 -20 26 -4H3Z" style="fill: {p["sail"]}"></path><path d="M3 -55C10 -38 13 -20 13 -4H3Z" style="fill: {p["sailS"]}; opacity: 0.6"></path>'
         f'<path d="M-3 -46C-10 -30 -16 -16 -22 -4H-3Z" style="fill: {p["sailS"]}"></path><path d="M0 -58l9 3l-9 3Z" style="fill: {p["stripe"]}"></path>')
    if ph == 'n':
        o += '<circle cx="-8" cy="-6" r="2.4" style="fill: #FFE7A0"></circle><circle cx="-8" cy="-6" r="9" style="fill: #FFD27A; opacity: 0.28"></circle>'
    return o


# ------------------------------------------------------------------ the scene
def scene():
    rng = np.random.default_rng(12)
    o = ['<defs>'
         + rad('hSunG', [(0, '#FFF8D8', .95), (.18, '#FFF3C4', .55), (.5, '#FFF0C0', .16), (1, '#FFF0C0', 0)])
         + rad('hRayG', [(0, '#FFF8DC', 0), (.2, '#FFF8DC', .5), (1, '#FFF8DC', 0)])
         + '<clipPath id="hTailC"><rect x="-60" y="-90" width="120" height="92"></rect></clipPath>'
         + rad('hSunC', [(0, '#FFFFFF'), (.7, '#FFFBE6'), (1, '#FFF0B8')])
         + rad('hSunGk', [(0, '#FFD08A', .95), (.2, '#FF9A5C', .6), (.55, '#FF6A5C', .2), (1, '#FF6A5C', 0)])
         + rad('hSunCk', [(0, '#FFF2C0'), (.6, '#FFC46A'), (1, '#FF8A4A')])
         + rad('hMoonG', [(0, '#DCE8FF', .5), (.35, '#9DB8F0', .2), (1, '#9DB8F0', 0)])
         + rad('hLampG', [(0, '#FFF6C8', .95), (.25, '#FFE28A', .5), (1, '#FFD060', 0)])
         + lin('hBeamL', [(0, '#FFF3C0', 0), (.75, '#FFF3C0', .2), (1, '#FFF6D0', .7)], 0, 0, 1, 0)
         + lin('hBeamR', [(0, '#FFF6D0', .7), (.25, '#FFF3C0', .2), (1, '#FFF3C0', 0)], 0, 0, 1, 0)
         + '<filter id="hSoft" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="2.2"></feGaussianBlur></filter>'
         + '<filter id="hCl" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="1.1"></feGaussianBlur></filter>'
         + '<filter id="hBlur" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="5"></feGaussianBlur></filter></defs>']

    # 1 · horizon haze (the warm band that glues sky and sea)
    def haze(ph):
        p = PAL[ph]
        return f'<defs>{lin("hHz" + ph, [(0, p["haze"], 0), (.55, p["haze"], p["hazeo"] * .35), (1, p["haze"], p["hazeo"])])}</defs><rect x="-400" y="330" width="2240" height="{HZ - 330}" fill="url(#hHz{ph})"></rect>'
    o.append(trix(haze))

    # 2 · stars (night only)
    st = W.stars(VW, HZ - 40, 150, rng, sizes=(0.8, 1.0, 1.2, 1.5, 2.0))
    o.append('<g class="pstars">' + ''.join(f'<path class="tw{i}" d="{d}" style="fill: #FFFFFF"></path>' for i, d in enumerate(st))
             + '<g class="shoot"><path d="M0 0L-70 -22" style="fill: none; stroke: #FFFFFF; stroke-width: 1.6; stroke-linecap: round"></path></g></g>')

    # 3 · sun and moon
    o.append('<g class="sunx"><g class="suny"><g class="sunf"><circle class="pulse" r="300" fill="url(#hSunG)"></circle><circle r="42" fill="url(#hSunC)"></circle>'
             '<g class="pk"><circle r="330" fill="url(#hSunGk)"></circle><circle r="42" fill="url(#hSunCk)"></circle></g></g></g></g>')
    o.append('<g class="moonx"><g class="moony"><g class="moonf"><circle r="150" fill="url(#hMoonG)"></circle><circle r="27" style="fill: #F4F1E4"></circle>'
             '<circle cx="-8" cy="-7" r="5" style="fill: #D9D6CC"></circle><circle cx="7" cy="5" r="6.5" style="fill: #DEDBD0"></circle><circle cx="9" cy="-11" r="3" style="fill: #D9D6CC"></circle><circle cx="-10" cy="10" r="3.4" style="fill: #DEDBD0"></circle>'
             '<path d="M0 -27a27 27 0 0 1 0 54a34 34 0 0 0 0 -54Z" style="fill: #7C8CB8; opacity: 0.35"></path></g></g></g>')

    # 4 · high wisps and cumulus
    o.append(f'<g class="dr2"><g filter="url(#hSoft)">{wisps(3, 600, 138, 520, 8, -6)}{wisps(4, 1180, 110, 420, 6, -4)}</g></g>')
    o.append(f'<g class="dr1">{cumulus("cA", 1040, 396, 400, 50, 21)}</g>'
             f'<g class="dr0">{cumulus("cB", 800, 300, 250, 30, 22)}</g>'
             f'<g class="dr2">{cumulus("cC", 250, 634, 440, 46, 23)}{cumulus("cD", 720, 642, 320, 30, 24)}{cumulus("cE", 1000, 644, 190, 20, 25)}</g>')

    # birds, by day
    o.append(f'<g class="xd"><g class="fly1"><path class="flap" d="{W.flock(7, rng, spread=110, size=6)}" style="fill: none; stroke: {PAL["d"]["bird"]}; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; opacity: 0.7"></path></g></g>')

    # 5 · far coast
    def isles(ph):
        p = PAL[ph]
        return (f'<path d="M-60 {HZ + 2}V628C0 616 70 608 140 618C200 626 240 606 300 612C380 620 440 640 540 {HZ + 2}Z" style="fill: {p["isl1"]}"></path>'
                f'<path d="M-60 {HZ + 2}V640C20 632 90 628 150 636C210 642 260 648 330 {HZ + 2}Z" style="fill: {p["isl2"]}"></path>')
    o.append(tri(isles))

    # 6 · the sea in perspective
    def sea(ph):
        p = PAL[ph]
        return (f'<defs>{lin("hSea" + ph, [(0, p["sea0"]), (.6, p["sea1"]), (1, p["sea1"])])}</defs><rect x="-400" y="{HZ}" width="2240" height="{VH - HZ + 6}" fill="url(#hSea{ph})"></rect>'
                f'<rect x="-400" y="{HZ - .6}" width="2240" height="1.6" style="fill: {p["hzl"]}; opacity: 0.75"></rect>')
    o.append(tri(sea))
    gl = ['', '', '']
    for _ in range(64):
        y = HZ + 4 + rng.uniform(0, 1) ** 1.6 * 62
        wdt = 10 + (y - HZ) * rng.uniform(.5, 1.6)
        gl[int(rng.integers(0, 3))] += pill(rng.uniform(-20, VW), y, wdt, 1.2 + (y - HZ) * .012)
    o.append(trix(lambda ph: ''.join(f'<path class="tw{i}" d="{d}" style="fill: {PAL[ph]["glint"]}; opacity: {0.5 if ph != "n" else 0.3}"></path>' for i, d in enumerate(gl))))

    def glitter(seed, col):
        r = np.random.default_rng(seed)
        g3 = ['', '', '']
        y = HZ + 3.0
        while y < WL - 16:
            k = (y - HZ)
            for _ in range(2):
                wdt = (5 + k * .75) * r.uniform(.5, 1.25)
                g3[int(r.integers(0, 3))] += pill(r.normal(0, 3 + k * .22) - wdt / 2, y, wdt, 1.4 + k * .022)
            y += 2.6 + k * .05
        return ''.join(f'<path class="tw{i}" d="{d}" style="fill: {col}"></path>' for i, d in enumerate(g3))
    o.append(f'<g class="sunx"><g class="gsun">{glitter(5, "#FFF6D2")}<g class="pk">{glitter(5, "#FFB66E")}</g></g></g>')
    o.append(f'<g class="moonx"><g class="gmoon">{glitter(6, "#DCE8FF")}</g></g>')

    # a whale far away: a spout, then the flukes
    o.append(f'<g transform="translate(372 {HZ + 16})"><g class="fdim"><g class="spout"><path d="M0 0Q-3 -16 -10 -24M0 0Q0 -19 0 -30M0 0Q3 -16 10 -24" style="fill: none; stroke: #F4FFFC; stroke-width: 2.2; stroke-linecap: round"></path></g></g>'
             + '<g clip-path="url(#hTailC)"><g class="ftail">' + tri(lambda ph: f'<path d="M-5 8C-6 -8 -8 -16 -25 -31C-12 -31 -4 -27 0 -18C4 -27 12 -31 25 -31C8 -16 6 -8 5 8Z" style="fill: {dict(d="#1B5584", k="#3A2A5C", n="#0A1C44")[ph]}"></path>') + '</g></g>'
             + '<g class="fdim"><ellipse class="tring" cx="0" cy="0" rx="26" ry="3" style="fill: none; stroke: #F4FFFC; stroke-width: 1.6"></ellipse></g></g>')
    # 7 · sailboat
    o.append(f'<g class="sail"><g class="bob">{tri(boat)}</g></g>')

    # 8 · sea stacks, far wave band
    o.append(tri(stacks))

    def band(key, colkey, stroke, dash, op):
        d = swell(key)
        fills = tri(lambda ph: f'<rect x="-480" y="{SW[key]["y"] - 20}" width="2880" height="{VH - SW[key]["y"] + 30}" style="fill: {PAL[ph][colkey] if colkey else U0[ph]}"></rect>')
        da = f'; stroke-dasharray: {dash}' if dash else ''
        return (f'<defs><clipPath id="hW{key}"><path d="{d}V{VH + 10}H-480Z"></path></clipPath></defs>'
                f'<g class="wv{key}"><g clip-path="url(#hW{key})">{fills}</g>'
                f'<g class="fdim"><path d="{d}" style="fill: none; stroke: #EFFFFB; stroke-width: {stroke}; stroke-linecap: round; opacity: {op}{da}"></path></g></g>')

    # 9 · headland, lights
    o.append(tri(headland))
    # lamp, beam, lit windows: only when it is dark
    cone_l = P([(LX, LY), (LX - 900, LY - 150), (LX - 900, LY + 150)])
    cone_r = P([(LX, LY), (LX + 900, LY - 150), (LX + 900, LY + 150)])
    o.append(f'<g class="plight"><g class="sweep"><path d="{cone_l}" fill="url(#hBeamL)"></path><path d="{cone_r}" fill="url(#hBeamR)"></path></g>'
             f'<circle class="flash" cx="{LX}" cy="{LY}" r="74" fill="url(#hLampG)"></circle><circle cx="{LX}" cy="{LY}" r="6" style="fill: #FFFDF0"></circle>'
             '<circle cx="1275" cy="442" r="20" fill="url(#hLampG)" style="opacity: 0.55"></circle><circle cx="1317" cy="441" r="20" fill="url(#hLampG)" style="opacity: 0.55"></circle></g>')

    # chimney smoke, gulls around the lantern, foam where the swell meets the rock
    o.append('<g class="bdim"><g transform="translate(1312 394)">' + ''.join(f'<circle class="smoke sm{i}" r="5" style="fill: #FFFFFF"></circle>' for i in range(4)) + '</g></g>')

    def gull(x, y, s_, k):
        return (f'<g transform="translate({x} {y})"><g class="gx g{k}"><g class="gy g{k}"><g transform="scale({s_})"><path class="gflap" d="M-13 -3Q-6 -9 0 0Q6 -9 13 -3" '
                f'style="fill: none; stroke-width: 2.4; stroke-linecap: round; stroke-linejoin: round"></path></g></g></g></g>')
    gulls = gull(1118, 250, 1.0, 0) + gull(1168, 214, .8, 1) + gull(1300, 196, .7, 2)
    o.append(trix(lambda ph: f'<g style="stroke: {dict(d="#F4FBFF", k="#3A2850", n="#93A8DA")[ph]}">{gulls}</g>'))
    fo = ''.join(f'<ellipse class="foamp" cx="{x}" cy="{y}" rx="{rx}" ry="2.6" style="fill: #F4FFFC; opacity: 0.8"></ellipse>' for x, y, rx in
                 [(1004, 694, 20), (1050, 702, 26), (1118, 707, 22), (1182, 716, 30), (1262, 722, 24), (1352, 729, 34), (1436, 735, 26)])
    o.append(f'<g class="fdim">{fo}</g>')
    o.append(band('A', 'b1', 1.5, '46 30 14 52 80 40', .5))
    o.append(band('B', 'b2', 2.2, '120 22 50 34 200 28', .7))
    # 10 · the cut: opaque front band, bottles adrift on it, then the same water tinting what is submerged
    o.append(band('F', None, 0, None, 0))

    def bottle(name, x, sc, rot):
        body = (f'<g transform="rotate({rot}) scale({sc}) translate(-130 -214)"><path d="{B.BOT}" style="fill: rgba(214, 250, 246, 0.6); stroke: #F4FFFC; stroke-width: 13"></path>'
                '<rect x="98" y="150" width="64" height="150" rx="10" style="fill: #FFF6DE"></rect><path d="M98 196H162" style="fill: none; stroke: #DB5840; stroke-width: 13"></path>'
                '<rect x="104" y="-4" width="52" height="38" rx="8" style="fill: #C99A63"></rect><path d="M60 180V300" style="fill: none; stroke: #FFFFFF; stroke-width: 12; stroke-linecap: round; opacity: 0.7"></path></g>')
        return f'<g transform="translate({x} {WL - 5})"><g class="{name}"><g class="bdim">{body}</g></g></g>'
    o.append(bottle('rideA', 716, .2, 66))
    o.append(bottle('rideB', 1108, .16, -60))
    o.append(bottle('rideC', 420, .13, 74))
    tintf = tri(lambda ph: f'<rect x="-480" y="{WL - 20}" width="2880" height="{VH - WL + 30}" style="fill: {U0[ph]}"></rect>')
    dF = swell('F')
    o.append(f'<g class="wvF"><g clip-path="url(#hWF)" style="opacity: 0.6">{tintf}</g><g class="fdim"><path d="{dF}" style="fill: none; stroke: #EFFFFB; stroke-width: 3.4; stroke-linecap: round; opacity: 0.92"></path></g></g>')
    # a fish that jumps now and then
    o.append(f'<g transform="translate(540 {WL - 2})"><g class="bdim"><ellipse class="jring j1" cx="0" cy="2" rx="16" ry="3" style="fill: none; stroke: #F4FFFC; stroke-width: 1.8"></ellipse>'
             '<ellipse class="jring j2" cx="96" cy="2" rx="16" ry="3" style="fill: none; stroke: #F4FFFC; stroke-width: 1.8"></ellipse>'
             '<g class="jx"><g class="jy"><g class="jr"><path d="M-13 0C-6 -7 6 -7 12 0C6 7 -6 7 -13 0ZM-12 0L-21 -7V7Z" style="fill: #FFC46B"></path><path d="M-6 -4C0 -6 6 -5 10 -1" style="fill: none; stroke: #FFF2C8; stroke-width: 1.6; stroke-linecap: round"></path><circle cx="7" cy="-1" r="1.4" style="fill: #5A3A1A"></circle></g></g></g></g></g>')
    return f'<svg class="hscene" viewBox="0 0 {VW} {VH}" preserveAspectRatio="xMaxYMax meet" aria-hidden="true">{"".join(o)}</svg>'


def sky():
    return (f'<div class="hsky" style="background: {SKY["d"]}"></div><div class="hsky pk" style="background: {SKY["k"]}"></div>'
            f'<div class="hsky pn" style="background: {SKY["n"]}; background-size: 340px 260px, 410px 330px, 290px 370px, 230px 290px, 370px 410px, 100% 100%"></div>')


def css():
    return f'''.hero{{position:relative;z-index:1;display:flex;flex-direction:column;overflow:hidden;min-height:max(800px,54vw)}}
.hsky{{position:absolute;inset:0}}
.hscene{{position:absolute;right:0;bottom:0;width:max(100%,1040px);aspect-ratio:{VW} / {VH};overflow:visible;pointer-events:none}}
.pk{{opacity:0;animation:pk {T}s linear infinite}}.pn{{opacity:0;animation:pn {T}s linear infinite}}
.xd{{animation:xd {T}s linear infinite}}.xk{{opacity:0;animation:xk {T}s linear infinite}}
@keyframes pk{{0%,20%{{opacity:0}}28%,74%{{opacity:1}}82%,100%{{opacity:0}}}}
@keyframes pn{{0%,27%{{opacity:0}}35%,66%{{opacity:1}}73%,100%{{opacity:0}}}}
@keyframes xd{{0%,20%{{opacity:1}}28%,74%{{opacity:0}}82%,100%{{opacity:1}}}}
@keyframes xk{{0%,20%{{opacity:0}}27.5%{{opacity:1}}35%,66%{{opacity:0}}73%,74%{{opacity:1}}82%,100%{{opacity:0}}}}
.pstars{{opacity:0;animation:pstars {T}s linear infinite}}@keyframes pstars{{0%,30%{{opacity:0}}37%,64%{{opacity:1}}70%,100%{{opacity:0}}}}
.plight{{opacity:0;animation:plight {T}s linear infinite}}@keyframes plight{{0%,26%{{opacity:0}}29%,71%{{opacity:1}}74%,100%{{opacity:0}}}}
.sunx{{transform:translateX(870px);animation:sunx {T}s linear infinite}}
@keyframes sunx{{0%{{transform:translateX(870px)}}32%{{transform:translateX(960px)}}68%{{transform:translateX(780px)}}100%{{transform:translateX(870px)}}}}
.suny{{transform:translateY(204px);animation:suny {T}s infinite}}
@keyframes suny{{0%{{transform:translateY(204px);animation-timing-function:cubic-bezier(.45,0,.9,.62)}}29%{{transform:translateY(668px);animation-timing-function:linear}}32%,68%{{transform:translateY(760px);animation-timing-function:cubic-bezier(.1,.42,.5,1)}}100%{{transform:translateY(204px)}}}}
.moonx{{transform:translateX(900px);animation:moonx {T}s linear infinite}}
@keyframes moonx{{0%,31%{{transform:translateX(900px)}}69%,100%{{transform:translateX(1090px)}}}}
.moony{{transform:translateY(760px);animation:moony {T}s infinite}}
@keyframes moony{{0%,31%{{transform:translateY(760px);animation-timing-function:cubic-bezier(.1,.5,.5,1)}}50%{{transform:translateY(168px);animation-timing-function:cubic-bezier(.5,0,.9,.5)}}69%,100%{{transform:translateY(760px)}}}}
.sunf{{animation:sunf {T}s linear infinite}}@keyframes sunf{{0%,29%{{opacity:1}}34%,66%{{opacity:0}}70%,100%{{opacity:1}}}}
.moonf{{opacity:0;animation:moonf {T}s linear infinite}}@keyframes moonf{{0%,31%{{opacity:0}}34%,66%{{opacity:1}}69%,100%{{opacity:0}}}}
.gsun{{animation:gsun {T}s linear infinite}}@keyframes gsun{{0%{{opacity:.5}}20%{{opacity:.75}}27%{{opacity:1}}30.5%,69.5%{{opacity:0}}73%{{opacity:1}}82%{{opacity:.75}}100%{{opacity:.5}}}}
.gmoon{{opacity:0;animation:gmoon {T}s linear infinite}}@keyframes gmoon{{0%,36%{{opacity:0}}42%,60%{{opacity:.8}}66%,100%{{opacity:0}}}}
.sweep{{transform-origin:{LX}px {LY}px;animation:sweep 9s cubic-bezier(.37,0,.63,1) infinite alternate}}@keyframes sweep{{from{{transform:scaleX(1)}}to{{transform:scaleX(-1)}}}}
.flash{{transform-origin:{LX}px {LY}px;animation:flash 9s ease-in-out infinite}}@keyframes flash{{0%,100%{{opacity:.45;transform:scale(.8)}}50%{{opacity:1;transform:scale(1.25)}}}}
.shoot{{opacity:0;animation:shoot {T}s linear infinite}}@keyframes shoot{{0%,47%{{opacity:0;transform:translate(700px,90px)}}47.3%{{opacity:1}}48.6%{{opacity:0;transform:translate(470px,170px)}}100%{{opacity:0;transform:translate(470px,170px)}}}}
.tw0{{animation:tw 4.2s ease-in-out infinite}}.tw1{{animation:tw 5.6s ease-in-out -1.1s infinite}}.tw2{{animation:tw 3.4s ease-in-out -.5s infinite}}
@keyframes tw{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.pulse{{animation:pulse 8s ease-in-out infinite}}@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.82}}}}
.dr0{{animation:drift 44s ease-in-out -10s infinite alternate}}.dr1{{animation:drift 62s ease-in-out -30s infinite alternate}}.dr2{{animation:drift 90s ease-in-out -50s infinite alternate-reverse}}
@keyframes drift{{from{{transform:translateX(-90px)}}to{{transform:translateX(100px)}}}}
.fly1{{transform:translate(1060px,356px);animation:fly 46s linear -8s infinite}}@keyframes fly{{0%{{transform:translate(1560px,300px);opacity:0}}8%{{opacity:1}}86%{{opacity:1}}100%{{transform:translate(690px,400px);opacity:0}}}}
.flap{{transform-box:fill-box;transform-origin:50% 50%;animation:flap .9s ease-in-out infinite alternate}}@keyframes flap{{from{{transform:scaleY(1)}}to{{transform:scaleY(.55)}}}}
.sail{{transform:translate(640px,{HZ + 24}px);animation:sail 84s ease-in-out -22s infinite alternate}}@keyframes sail{{from{{transform:translate(430px,{HZ + 22}px)}}to{{transform:translate(940px,{HZ + 26}px)}}}}
.bob{{animation:bob 5s ease-in-out infinite alternate}}@keyframes bob{{from{{transform:translateY(-1px) rotate(-1.6deg)}}to{{transform:translateY(1.5px) rotate(1.8deg)}}}}
.sway{{transform-box:fill-box;transform-origin:30% 100%;animation:sway 5.5s ease-in-out infinite alternate}}.s1{{animation-duration:6.6s;animation-delay:-2s}}.s2{{animation-duration:4.8s;animation-delay:-3.4s}}
@keyframes sway{{from{{transform:rotate(-3deg)}}to{{transform:rotate(5deg)}}}}
.foamp{{transform-box:fill-box;transform-origin:50% 50%;animation:foamp 3.5s ease-in-out infinite alternate}}@keyframes foamp{{from{{transform:scaleX(.8);opacity:.5}}to{{transform:scaleX(1.15);opacity:.95}}}}
.wvA{{animation:wvL {SW["A"]["dur"]}s linear infinite}}.wvB{{animation:wvL {SW["B"]["dur"]}s linear infinite}}.wvF{{animation:wvL {SW["F"]["dur"]}s linear infinite}}
@keyframes wvL{{to{{transform:translateX(-{LOOP}px)}}}}
.rideA{{animation:rideA {SW["F"]["dur"]}s linear infinite}}.rideB{{animation:rideB {SW["F"]["dur"]}s linear infinite}}.rideC{{animation:rideC {SW["F"]["dur"]}s linear infinite}}
{ride("rideA", "F", 716)}
{ride("rideB", "F", 1108)}
{ride("rideC", "F", 420)}
.fdim{{animation:fdim {T}s linear infinite}}@keyframes fdim{{0%,27%{{opacity:1}}35%,66%{{opacity:.5}}73%,100%{{opacity:1}}}}
.bdim{{animation:bdim {T}s linear infinite}}@keyframes bdim{{0%,27%{{opacity:1}}35%,66%{{opacity:.62}}73%,100%{{opacity:1}}}}
.srays{{animation:srays 150s linear infinite}}@keyframes srays{{to{{transform:rotate(360deg)}}}}
.smoke{{opacity:0;animation:smoke 7s ease-out infinite}}.sm1{{animation-delay:-1.75s}}.sm2{{animation-delay:-3.5s}}.sm3{{animation-delay:-5.25s}}
@keyframes smoke{{0%{{opacity:0;transform:translate(0,0) scale(.5)}}14%{{opacity:.42}}100%{{opacity:0;transform:translate(30px,-62px) scale(2)}}}}
.gx{{animation:gx 8s ease-in-out infinite alternate}}.gy{{animation:gy 8s ease-in-out -4s infinite alternate}}
.gx.g1{{animation-duration:10s;animation-delay:-3s}}.gy.g1{{animation-duration:10s;animation-delay:-8s}}.gx.g2{{animation-duration:12s;animation-delay:-7s}}.gy.g2{{animation-duration:12s;animation-delay:-1s}}
@keyframes gx{{from{{transform:translateX(-64px)}}to{{transform:translateX(64px)}}}}@keyframes gy{{from{{transform:translateY(-20px)}}to{{transform:translateY(20px)}}}}
.gflap{{transform-box:fill-box;transform-origin:50% 100%;animation:gflap 3.4s ease-in-out infinite}}@keyframes gflap{{0%,55%,100%{{transform:scaleY(1)}}66%{{transform:scaleY(.35)}}77%{{transform:scaleY(1)}}88%{{transform:scaleY(.35)}}}}
.ftail{{transform:translateY(46px);animation:ftail 24s ease-in-out -6s infinite}}
@keyframes ftail{{0%,50%{{transform:translateY(46px) rotate(0)}}57%{{transform:translateY(0) rotate(-7deg)}}63%{{transform:translateY(-3px) rotate(5deg)}}71%,100%{{transform:translateY(46px) rotate(9deg)}}}}
.spout{{opacity:0;transform-origin:0 0;animation:spout 24s ease-out -6s infinite}}@keyframes spout{{0%,36%{{opacity:0;transform:scale(.4,.2)}}40%{{opacity:.95;transform:scale(1,1)}}46%{{opacity:0;transform:scale(1.25,1.15)}}100%{{opacity:0}}}}
.tring{{opacity:0;animation:tring 24s ease-out -6s infinite}}@keyframes tring{{0%,55%{{opacity:0;transform:scale(.3,1)}}60%{{opacity:.8}}80%{{opacity:0;transform:scale(1.9,1)}}100%{{opacity:0}}}}
.jx{{animation:jx 11s linear -3s infinite}}@keyframes jx{{0%{{transform:translateX(0)}}12%,100%{{transform:translateX(96px)}}}}
.jy{{opacity:0;animation:jy 11s -3s infinite}}@keyframes jy{{0%{{opacity:0;transform:translateY(8px);animation-timing-function:cubic-bezier(.2,.6,.4,1)}}1%{{opacity:1}}6%{{transform:translateY(-52px);animation-timing-function:cubic-bezier(.6,0,.8,.4)}}11%{{opacity:1}}12%,100%{{opacity:0;transform:translateY(8px)}}}}
.jr{{animation:jr 11s linear -3s infinite}}@keyframes jr{{0%{{transform:rotate(-52deg)}}12%,100%{{transform:rotate(52deg)}}}}
.jring{{opacity:0;transform-box:fill-box;transform-origin:50% 50%;animation:jring 11s ease-out -3s infinite}}.jring.j2{{animation-delay:-1.7s}}
@keyframes jring{{0%{{opacity:.9;transform:scale(.3,1)}}9%{{opacity:0;transform:scale(1.7,1)}}100%{{opacity:0}}}}
.odusk,.onight{{position:absolute;left:0;top:0;width:100%;height:100%;z-index:2;pointer-events:none}}
.odusk{{background:linear-gradient(180deg,{U0["k"]} 0,rgba(31,84,138,.72) 260px,rgba(26,56,116,.42) 1100px,rgba(14,34,84,0) 2300px)}}
.onight{{background:linear-gradient(180deg,{U0["n"]} 0,rgba(10,42,88,.86) 260px,rgba(7,34,72,.62) 1300px,rgba(5,26,56,.3) 2400px,rgba(4,26,54,0) 100%)}}
'''


ANIMS = '.srays,.smoke,.gx,.gy,.gflap,.ftail,.spout,.tring,.jx,.jy,.jr,.jring,.sunf,.moonf,.pk,.pn,.xd,.xk,.pstars,.plight,.sunx,.suny,.moonx,.moony,.gsun,.gmoon,.sweep,.flash,.shoot,.sail,.sway,.foamp,.wvA,.wvB,.wvF,.rideA,.rideB,.rideC,.fdim,.bdim,.hscene g'
