"""W3 · Mar adentro: the landing. One continuous sea, so nothing gets a per-section background."""
import sys, math, re
import numpy as np
import world as W
from world import Ridge, lin, rad, f, circ, ell, rect, pill, poly
from pg import page
import pg
import bottle as B
import hero2 as H2
import logo as L
import whale2 as WH
import icons as IC
import lang as LG

W.reset()
GRAINL = '/_blob/9d471dd2493bf8aef5cc5e16e3563016'
EMAIL = 'hello@terogames.dev'
COPY = {
    'es': {'lead': 'Juegos de ingenio con historias, hechos a mano para mantener la mente despierta.',
           'seo_title': 'Tero Games · Juegos de ingenio hechos en Uruguay',
           'seo_desc': 'Tero Games es un estudio independiente de Uruguay. Hacemos juegos de ingenio con historias, hechos a mano para mantener la mente despierta.',
           'home': 'Tero Games, inicio', 'main': 'Principal', 'games': 'Juegos', 'contact': 'Contacto', 'see': 'Ver juegos',
           'h1': ('Sumérgete', 'un rato.'), 'ours': 'Nuestros juegos', 'ours_line': 'Historias grandes que entran en la palma de la mano.',
           'studio': ('Juegos hechos a mano,', 'con cariño.'),
           'studio_p': 'Somos Tero Games, un estudio independiente de Uruguay. Hacemos juegos de ingenio con historias: sopas de letras, misterios por resolver y lo que venga. Diseñamos, probamos y pulimos cada uno con calma, hasta que se siente bien en la mano. Pocos juegos, bien hechos.',
           'values': 'Lo que vas a encontrar en cada juego', 'carousel': 'carrusel', 'prev': 'Anterior', 'next': 'Siguiente', 'show': 'Ver {t}', 'go': 'Ir a {t}',
           'bottle': '¿Nos envías un mensaje en una botella?', 'bottle_line': 'Ideas, saludos o lo que quieras contarnos. Leemos todo.', 'write': 'Escríbenos'},
    'en': {'lead': 'Handcrafted puzzle games with stories, made to keep your mind awake.',
           'seo_title': 'Tero Games · Puzzle games made in Uruguay',
           'seo_desc': 'Tero Games is an independent studio from Uruguay. We make handcrafted puzzle games with stories, made to keep your mind awake.',
           'home': 'Tero Games, home', 'main': 'Main', 'games': 'Games', 'contact': 'Contact', 'see': 'See our games',
           'h1': ('Dive in', 'for a while.'), 'ours': 'Our games', 'ours_line': 'Big stories that fit in the palm of your hand.',
           'studio': ('Games made by hand,', 'with care.'),
           'studio_p': 'We are Tero Games, an independent studio from Uruguay. We make puzzle games with stories: word searches, mysteries to solve and whatever comes next. We design, test and polish each one patiently, until it feels right in your hand. Few games, made well.',
           'values': 'What you will find in every game', 'carousel': 'carousel', 'prev': 'Previous', 'next': 'Next', 'show': 'Show {t}', 'go': 'Go to {t}',
           'bottle': 'Send us a message in a bottle?', 'bottle_line': 'Ideas, a hello or anything you want to tell us. We read it all.', 'write': 'Write to us'},
}
LEAD = COPY['es']['lead']
CAR_MS = 3800
INK = '#073B4C'; FOAM = '#F3FFFB'; CORAL = '#FF7E67'; SUNY = '#FFD66B'
DEPTH = [(0, '#22A3B4'), (.07, '#1795AB'), (.28, '#0F6F96'), (.52, '#0A4874'), (.76, '#072B50'), (1, '#041A36')]
U0 = DEPTH[0][1]


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, t):
    A, Bc = _rgb(a), _rgb(b)
    return '#%02X%02X%02X' % tuple(round(A[i] + (Bc[i] - A[i]) * t) for i in range(3))


def water(t):
    for (t0, c0), (t1, c1) in zip(DEPTH, DEPTH[1:]):
        if t <= t1:
            return mix(c0, c1, (t - t0) / (t1 - t0))
    return DEPTH[-1][1]


def depth_stops(to, amt, op=1):
    return [(t, mix(c, to, amt), op) for t, c in DEPTH]


def bubbles(n, w, y0, y1, rng):
    o = ''
    for i in range(n):
        x = rng.uniform(20, w - 20); y = rng.uniform(y0, y1); r = rng.uniform(2.5, 8)
        o += f'<g class="bub bu{i % 4}"><circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" style="fill: rgba(255,255,255,0.08); stroke: #E9FFFB; stroke-width: 1.3; opacity: 0.7"></circle><circle cx="{f(x - r*0.3)}" cy="{f(y - r*0.3)}" r="{f(r*0.22)}" style="fill: #FFFFFF; opacity: 0.8"></circle></g>'
    return o


# ------------------------------------------------------------------ sky + coast (ends at the waterline)
def hero():
    Wd, Hd = 1440, 640
    rng = np.random.default_rng(8)
    WL = 596
    o = [f'<defs>{lin("sSky", [(0, "#58C2DC"), (.45, "#A6E4EA"), (.8, "#E4F6E8"), (1, "#FFF2D2")])}{rad("sGlow", [(0, "#FFFBE0", .95), (.3, "#FFF3C4", .45), (1, "#FFF3C4", 0)])}'
         f'{lin("sFar", [(0, "#63CDD0"), (1, "#33ACB8")])}{lin("sBeam", [(0, "#FFF6C8", 0), (1, "#FFF6C8", .75)], 0, 0, 1, 0)}'
         f'{lin("sRock1", [(0, "#6E9C98"), (1, "#3E6A72")])}{lin("sRock2", [(0, "#4A7A7E"), (1, "#2C5560")])}'
         '<clipPath id="sTow"><path d="M1223 420L1229 316H1247L1253 420Z"></path></clipPath>'
         '<filter id="sSoft" x="-20%" y="-40%" width="140%" height="220%"><feDropShadow class="sds" dx="0" dy="8" stdDeviation="8"></feDropShadow></filter></defs>']
    o.append(f'<rect width="{Wd}" height="{WL}" fill="url(#sSky)"></rect>')
    o.append('<circle class="pulse" cx="1010" cy="150" r="260" fill="url(#sGlow)"></circle><circle cx="1010" cy="150" r="50" style="fill: #FFFBE4"></circle>')
    for i, (cx, b, w, h) in enumerate([(1120, 224, 250, 84), (650, 116, 170, 56), (880, 420, 190, 62)]):
        o.append(f'<clipPath id="scl{i}"><rect x="{cx - w}" y="{b - h*2}" width="{w*2}" height="{h*2}"></rect></clipPath><g class="dr{i % 3}"><g filter="url(#sSoft)"><path clip-path="url(#scl{i})" d="{W.puffy(cx, b, w, h, rng)}" style="fill: #FFFFFF"></path></g></g>')
    for i, (cx, cy, w) in enumerate([(830, 290, 220), (1330, 96, 200)]):
        o.append(f'<path class="dr{(i + 1) % 3}" d="{W.streak_cloud(cx, cy, w, rng, rows=3, h=10 + w / 44)}" style="fill: #FFFFFF; opacity: 0.85"></path>')
    o.append(f'<g class="fly1"><path class="flap" d="{W.flock(7, rng, spread=120, size=8)}" style="fill: none; stroke: {INK}; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; opacity: 0.75"></path></g>')
    o.append('<g transform="translate(0 30)">')
    o.append(f'<rect y="500" width="{Wd}" height="80" fill="url(#sFar)"></rect>')
    st = ''
    for _ in range(26):
        st += pill(rng.uniform(0, Wd), rng.uniform(506, 552), rng.uniform(30, 120), 1.8)
    o.append(f'<path d="{st}" style="fill: #FFFFFF; opacity: 0.4"></path>')
    o.append('<path d="M-40 504C60 474 200 470 320 486C420 498 520 500 640 504Z" style="fill: #9FD9D3"></path><path d="M-40 506C40 488 130 486 220 496C290 502 340 504 420 506Z" style="fill: #7CC6C2"></path>')
    o.append(f'<g class="bob"><path d="M704 520h56l-9 10h-38Z" style="fill: {INK}"></path><path d="M731 458V520" style="fill: none; stroke: {INK}; stroke-width: 2"></path><path d="M734 462L734 514L762 514Z" style="fill: #FFFDF4"></path><path d="M728 470L728 514L708 514Z" style="fill: #FFD9CC"></path><path d="{pill(696, 533, 72, 3)}" style="fill: #0B5F74; opacity: 0.3"></path></g>')
    o.append('<path d="M990 566C1040 524 1090 470 1160 442C1210 422 1262 416 1322 426C1380 436 1420 424 1470 410V566Z" fill="url(#sRock1)"></path>'
             '<path d="M1160 442C1210 422 1262 416 1322 426C1380 436 1420 424 1470 410" style="fill: none; stroke: #B6DFC0; stroke-width: 5; stroke-linecap: round"></path>'
             '<path d="M1070 566C1110 530 1170 506 1240 500C1320 494 1400 474 1470 464V566Z" fill="url(#sRock2)"></path>'
             '<path d="M1040 566C1090 556 1200 552 1470 556V566Z" style="fill: #0B5F74; opacity: 0.35"></path>')
    o.append('<g transform="translate(1238 420) scale(1.55) translate(-1238 -420)"><g class="beam"><path d="M1238 304L880 252V350Z" fill="url(#sBeam)" style="opacity: 0.6"></path></g>')
    o.append('<ellipse cx="1262" cy="421" rx="52" ry="4" style="fill: #1F4A52; opacity: 0.35"></ellipse><path d="M1223 420L1229 316H1247L1253 420Z" style="fill: #FFFBF0"></path><g clip-path="url(#sTow)"><rect x="1238" y="310" width="20" height="114" style="fill: #E6DFCF"></rect>'
             f'<rect x="1220" y="342" width="36" height="16" style="fill: {CORAL}"></rect><rect x="1220" y="384" width="36" height="16" style="fill: {CORAL}"></rect><rect x="1238" y="342" width="20" height="16" style="fill: #E2573F"></rect><rect x="1238" y="384" width="20" height="16" style="fill: #E2573F"></rect></g>'
             f'<rect x="1222" y="310" width="32" height="7" rx="2" style="fill: {INK}"></rect><rect x="1230" y="292" width="16" height="18" style="fill: #FFE48A"></rect>'
             f'<path d="M1227 292a11 11 0 0 1 22 0Z" style="fill: #E2573F"></path><rect x="1237" y="274" width="2" height="9" style="fill: {INK}"></rect>'
             f'<rect x="1264" y="398" width="38" height="24" style="fill: #FFFBF0"></rect><rect x="1284" y="398" width="18" height="24" style="fill: #E6DFCF"></rect><path d="M1259 399L1283 382L1307 399Z" style="fill: #E2573F"></path><rect x="1278" y="408" width="8" height="14" style="fill: {INK}"></rect></g>')
    o.append('</g>')
    # surface: two wave bands; the front one is the exact colour the sea starts with
    o.append(f'<g class="wv2"><path d="{W.wave(WL - 7, 9, 220)}V{Hd + 4}H-480Z" style="fill: #4CC3CB"></path></g>')
    o.append(f'<g class="wv1"><path d="{W.wave(WL, 11, 160)}V{Hd + 4}H-480Z" style="fill: {U0}"></path><path d="{W.wave(WL, 11, 160)}" style="fill: none; stroke: #E9FFFB; stroke-width: 3.5; stroke-linecap: round; opacity: 0.85"></path></g>')
    return f'<svg viewBox="0 0 {Wd} {Hd}" preserveAspectRatio="xMidYMax slice" aria-hidden="true" style="position: absolute; inset: 0; width: 100%; height: 100%">{"".join(o)}</svg>'


# ------------------------------------------------------------------ the sea: light, haze, walls (shared by every section)
SEA_H = 3300


def sea_light():
    rng = np.random.default_rng(17)
    o = ['<defs><filter id="lBlur" x="-30%" y="-5%" width="160%" height="110%"><feGaussianBlur stdDeviation="16 6"></feGaussianBlur></filter>'
         f'{lin("lEdgeL", [(0, "#021426", .55), (1, "#021426", 0)], 0, 0, 1, 0)}{lin("lEdgeR", [(0, "#021426", 0), (1, "#021426", .55)], 0, 0, 1, 0)}'
         f'{lin("lFade", [(0, "#FFFFFF", 0), (.25, "#FFFFFF", .5), (1, "#FFFFFF", 1)])}{lin("lCaus", [(0, "#BFF7F0", 0), (.3, "#BFF7F0", .3), (1, "#BFF7F0", 0)])}{lin("lTopF", [(0, "#FFFFFF", 0), (.05, "#FFFFFF", 1), (1, "#FFFFFF", 1)])}<mask id="lTopM"><rect x="-200" y="0" width="1840" height="{SEA_H + 40}" fill="url(#lTopF)"></rect></mask>'
         f'{rad("lFog", [(0, "#8FE0EA", .16), (1, "#8FE0EA", 0)])}<mask id="lEdgeM"><rect width="1440" height="{SEA_H}" fill="url(#lFade)"></rect></mask></defs>']
    o.append(f'<rect width="1440" height="230" fill="url(#lCaus)"></rect>')
    rays = ''
    for i, x in enumerate([-60, 110, 300, 470, 690, 860, 1040, 1230, 1400]):
        w0 = rng.uniform(26, 78); L = rng.uniform(1000, 2100); slant = L * 0.2 * rng.uniform(0.85, 1.15); w1 = w0 * rng.uniform(2.6, 3.8)
        gid = f'lR{i}'
        o.append(f'<defs>{lin(gid, [(0, "#EFFFFB", rng.uniform(.2, .32)), (.55, "#EFFFFB", .07), (1, "#EFFFFB", 0)])}</defs>')
        rays += f'<path class="ray r{i % 3}" d="M{f(x)} -20L{f(x + w0)} -20L{f(x + slant + w1)} {f(L)}L{f(x + slant)} {f(L)}Z" fill="url(#{gid})"></path>'
    o.append(f'<g mask="url(#lTopM)"><g filter="url(#lBlur)">{rays}</g></g>')
    for (cx, cy, rx, ry) in [(420, 760, 620, 260), (1040, 1500, 700, 300), (520, 2250, 640, 260)]:
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#lFog)"></ellipse>')
    o.append(f'<g mask="url(#lEdgeM)"><rect width="300" height="{SEA_H}" fill="url(#lEdgeL)"></rect><rect x="1140" width="300" height="{SEA_H}" fill="url(#lEdgeR)"></rect></g>')
    return f'<svg class="light" viewBox="0 0 1440 {SEA_H}" preserveAspectRatio="none" aria-hidden="true">{"".join(o)}</svg>'


def wall(side, seed):
    H = SEA_H
    o = [f'<defs>{lin(side + "Far", depth_stops("#03182E", .2))}{lin(side + "Near", depth_stops("#020F20", .52))}{lin(side + "Rim", depth_stops("#BFF1F4", .5))}'
         f'<filter id="{side}B" x="-30%" y="-2%" width="160%" height="104%"><feGaussianBlur stdDeviation="3.5"></feGaussianBlur></filter></defs>']

    def prof(seed2, start, base, amp, step):
        rng = np.random.default_rng(seed2)
        ph = rng.uniform(0, 6.28, 6)
        pts = []
        for y in np.arange(start - 260, H + 1, step):
            g = min(1, max(0, (y - start + 260) / 620)); g = g * g * (3 - 2 * g)
            n = math.sin(y / 230 + ph[0]) * .5 + math.sin(y / 97 + ph[1]) * .3 + math.sin(y / 43 + ph[2]) * .16 + math.sin(y / 560 + ph[3]) * .55
            n += .22 * (1 if math.sin(y / 71 + ph[4]) > 0 else -1)
            pts.append((max(0, g * (base + n * amp)), float(y)))
        return pts

    far = prof(seed, 240, 150, 46, 26)
    near = prof(seed + 1, 520, 66, 26, 20)
    dfar = f'M0 {f(far[0][1])}' + ''.join(f'L{f(x)} {f(y)}' for x, y in far) + f'L0 {H}Z'
    dnear = f'M0 {f(near[0][1])}' + ''.join(f'L{f(x)} {f(y)}' for x, y in near) + f'L0 {H}Z'
    rng = np.random.default_rng(seed + 9)
    # far plane: hazy, slightly out of focus, with small kelp
    kf = ''
    for (x, y) in far[14::9]:
        t = y / H
        col = mix(water(t), '#03182E', .26)
        stm, lv = W.kelp(x - 8, y, rng.uniform(110, 170), rng, w=.7)
        kf += f'<g transform="rotate(20 {f(x)} {f(y)})"><g class="kp k{int(y) % 3}"><path d="{stm}" style="fill: none; stroke: {col}; stroke-width: 4; stroke-linecap: round"></path>' + ''.join(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" transform="rotate({f(rot)} {f(cx)} {f(cy)})" style="fill: {col}"></ellipse>' for cx, cy, rx, ry, rot in lv) + '</g></g>'
    o.append(f'<g filter="url(#{side}B)"><path d="{dfar}" fill="url(#{side}Far)"></path>{kf}</g>')
    # near plane: dark, crisp, rim-lit, with bigger kelp
    kn = ''
    for (x, y) in near[22::11]:
        t = y / H
        col = mix(mix(water(t), '#1FB39A', .38), '#020F20', .25)
        stm, lv = W.kelp(x - 10, y, rng.uniform(120, 190), rng, w=.9)
        kn += f'<g transform="rotate(16 {f(x)} {f(y)})"><g class="kp k{int(y) % 3}"><path d="{stm}" style="fill: none; stroke: {col}; stroke-width: 6; stroke-linecap: round"></path>' + ''.join(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" transform="rotate({f(rot)} {f(cx)} {f(cy)})" style="fill: {col}"></ellipse>' for cx, cy, rx, ry, rot in lv) + '</g></g>'
    rim = 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in near)
    o.append(f'{kn}<path d="{dnear}" fill="url(#{side}Near)"></path><path d="{rim}" style="fill: none; stroke-width: 2; opacity: 0.22" stroke="url(#{side}Rim)"></path>')
    inner = ''.join(o)
    if side == 'wr':
        inner = f'<g transform="translate(280 0) scale(-1 1)">{inner}</g>'
    par = 'xMinYMin' if side == 'wl' else 'xMaxYMin'
    return f'<svg class="wall {side}" viewBox="0 0 280 {H}" preserveAspectRatio="{par} slice" aria-hidden="true">{inner}</svg>'


def jelly(jid, x, y, sc, col, k):
    tent = ''.join(f'<path d="M{tx} 4q{6 * (1 if i % 2 else -1)} 13 0 26t0 26t0 {16 + 5 * (i % 3)}" style="fill: none; stroke: {col}; stroke-width: 2; stroke-linecap: round; opacity: 0.65"></path>' for i, tx in enumerate([-20, -10, 0, 10, 20]))
    return (f'<g transform="translate({x} {y}) scale({sc})"><g class="jfl j{k}"><defs>{rad(jid, [(0, col, .34), (1, col, 0)])}</defs><circle cx="0" cy="-6" r="78" fill="url(#{jid})"></circle>'
            f'<g class="jtn">{tent}<path d="M-8 4q-9 16 -2 30t-3 26M8 4q9 16 2 30t3 26" style="fill: none; stroke: #FFFFFF; stroke-width: 4; stroke-linecap: round; opacity: 0.4"></path></g>'
            f'<g class="jbl"><path d="M-30 2C-32 -40 32 -40 30 2C23 8 15 3 10 8C5 3 -5 3 -10 8C-15 3 -23 8 -30 2Z" style="fill: {col}; opacity: 0.62"></path>'
            f'<path d="M-30 2C-32 -40 32 -40 30 2" style="fill: none; stroke: #FFFFFF; stroke-width: 2; opacity: 0.7"></path>'
            '<path d="M-17 -6C-15 -24 15 -24 17 -6" style="fill: none; stroke: #FFFFFF; stroke-width: 1.6; stroke-linecap: round; opacity: 0.5"></path><ellipse cx="-12" cy="-18" rx="5" ry="8" transform="rotate(34 -12 -18)" style="fill: #FFFFFF; opacity: 0.45"></ellipse></g></g></g>')


def shallows():
    rng = np.random.default_rng(29)
    o = ['<defs><filter id="shB" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.2"></feGaussianBlur></filter></defs>']
    o.append(f'<g class="swim3" filter="url(#shB)"><path transform="scale(-1 1)" d="{W.fish_school(40, rng, spread=(520, 120), size=9)}" style="fill: #0C7C96; opacity: 0.6"></path></g>')
    o.append(f'<g class="swim1"><g style="fill: #D7FBF7; opacity: 0.85">{W.fish_swim(20, rng, spread=(300, 86), size=20)}</g></g>')
    o.append(f'<g class="swim2"><g style="fill: {SUNY}">{W.fish_swim(11, rng, spread=(190, 56), size=28)}</g></g>')
    o.append(jelly('jA', 212, 470, 1.0, '#FFA6D2', 0) + jelly('jB', 1262, 600, .8, '#C9B6FF', 1) + jelly('jC', 1150, 300, .52, '#A6F2E8', 2))
    o.append(bubbles(22, 1440, 60, 640, rng))
    return f'<svg class="shal" viewBox="0 0 1440 700" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{"".join(o)}</svg>'


S1 = W.mini_scene('q1', [(0, '#8FDCE0'), (.6, '#D8F4E6'), (1, '#FFF4D2')], '#FFFBE0', ['#8FD3BD', '#5DB7A2', '#33918A', '#1E6C72'], '#FFFFFF', 51, sunpos=(176, 176), rim='#EFFFF4', vb=(260, 384), inner=True)
S2 = W.mini_scene('q2', [(0, '#5B4BB0'), (.55, '#E07AA0'), (1, '#FFD0A0')], '#FFEDC8', ['#D86E9E', '#A84F96', '#743A86', '#4A2A68'], '#FFC0B0', 52, sunpos=(98, 196), rim='#FFC8D4', vb=(260, 384), inner=True)
S3 = W.mini_scene('q3', [(0, '#0B1548'), (.6, '#274A9C'), (1, '#74AEE0')], '#F4F8FF', ['#3066B2', '#234E96', '#183876', '#0F2556'], '#3F66B8', 53, sunpos=(170, 170), moon=True, nstars=40, rim='#A4C8F6', vb=(260, 384), inner=True)


NAME0 = '[Nombre del juego]'
LINE0 = '[Género] · [una línea que cuenta de qué va]'
TAGS0 = ['Próximamente', 'En desarrollo', 'En el taller']   # the three placeholder bottles of the canvas
BOARD_LINKS = ('G3-Vitrina.dc.html',)   # the board's bottles point at the game board
SITE_HREF = re.compile(r'^/(?:[a-z0-9-]+/)*$')   # a page of the site, as games.route() gives it


def game(svg, tag, cls, href, name=NAME0, line=LINE0):
    """One bottle card; an href that is not a site address makes it a teaser with no link."""
    line = f'\n<span style="color: #CFF1F2; max-width: 26ch">{line}</span>' if line else ''
    inner = f'''{svg}
<span class="gtag">{tag}</span>
<span class="disp" style="font-size: 1.8rem; line-height: 1.1; color: {FOAM}">{name}</span>{line}'''
    if not (isinstance(href, str) and (SITE_HREF.match(href) or href in BOARD_LINKS)):
        return f'''<div class="gm rv {cls}">
{inner}
</div>'''
    return f'''<a class="gm rv {cls}" href="{href}">
{inner}
</a>'''


def board_cards():
    """The board's placeholder bottles; landing() puts the real games in their place."""
    return '\n'.join(game(B.bottle(f'bt{k + 1}', scene=s, shadow=False), TAGS0[k], f'g{k + 1}', 'G3-Vitrina.dc.html')
                     for k, s in enumerate((S1, S2, S3)))


def deep():
    rng = np.random.default_rng(64)
    o = ['<defs><filter id="dB" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur stdDeviation="4"></feGaussianBlur></filter></defs>']
    o.append(f'<g transform="translate(1010 130)" filter="url(#dB)" style="opacity: 0.55">{WH.whale("w0", 0.32, "wh3", far=True, col="#0A4A78")}</g>')
    o.append(f'<g class="swim1"><g style="fill: #BFEFF4; opacity: 0.5">{W.fish_swim(22, rng, spread=(320, 90), size=13)}</g></g>')
    o.append(f'<g transform="translate(612 396)">{WH.whale("w1", 0.9)}</g><g transform="translate(196 566)">{WH.whale("w2", 0.38, "wh2")}</g>')
    o.append(bubbles(16, 1440, 160, 860, rng))
    return f'<svg class="deepart" viewBox="0 0 1440 900" aria-hidden="true">{"".join(o)}</svg>'


def seabed():
    Wd, Hd = 1440, 820
    rng = np.random.default_rng(73)
    o = [f'<defs>{lin("bS0", [(0, "#0D426C"), (1, "#0A3458")])}{lin("bS1", [(0, "#12507C"), (1, "#0A3056")])}{lin("bS2", [(0, "#1A5C88"), (.25, "#11426A"), (1, "#082744")])}{lin("bS3", [(0, "#20648E"), (.2, "#123F66"), (1, "#051A32")])}'
         f'{rad("bGlow", [(0, SUNY, .6), (1, SUNY, 0)])}{rad("bPool", [(0, "#8FD8F0", .3), (1, "#8FD8F0", 0)])}{rad("bSh", [(0, "#020D1C", .6), (1, "#020D1C", 0)])}'
         '<filter id="bB1" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="3"></feGaussianBlur></filter>'
         '<filter id="bB2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"></feGaussianBlur></filter></defs>']
    pk = ''
    for i in range(46):
        pk += f'<circle class="tw{i % 3}" cx="{f(rng.uniform(0, Wd))}" cy="{f(rng.uniform(40, 600))}" r="{f(rng.uniform(1, 2.4))}" style="fill: #BFF7F0; opacity: 0.7"></circle>'
    o.append(pk)
    o.append(f'<g class="swim2"><g style="fill: {CORAL}; opacity: 0.95">{W.fish_swim(12, rng, spread=(200, 60), size=14)}</g></g>')

    def kelps(xs, ridge, hr, col, sw, w, dy=10):
        s = ''
        for x in xs:
            stm, lv = W.kelp(x, ridge.y(x) + dy, rng.uniform(*hr), rng, w=w)
            s += f'<g class="kp k{int(x) % 3}"><path d="{stm}" style="fill: none; stroke: {col}; stroke-width: {sw}; stroke-linecap: round"></path>' + ''.join(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" transform="rotate({f(rot)} {f(cx)} {f(cy)})" style="fill: {col}"></ellipse>' for cx, cy, rx, ry, rot in lv) + '</g>'
        return s

    # plane 0: far dunes and stacks, hazy
    r0 = Ridge(80, Wd, 470, 20, freqs=(0.7, 1.6, 2.9))
    stacks = W.bush(240, r0.y(240) + 10, 70, rng) + W.bush(1180, r0.y(1180) + 12, 90, rng) + W.bush(760, r0.y(760) + 8, 46, rng)
    o.append(f'<g filter="url(#bB1)" style="opacity: 0.8">{kelps([420, 470, 980, 1040, 1330], r0, (90, 150), "#0E4A72", 3.5, .6)}<path d="{r0.path(Hd)}{stacks}" fill="url(#bS0)"></path></g>')
    # plane 1
    r1 = Ridge(81, Wd, 540, 18, freqs=(0.8, 1.7, 3.3))
    rocks = W.bush(560, r1.y(560) + 12, 60, rng) + W.bush(1280, r1.y(1280) + 12, 56, rng)
    o.append(f'{kelps([150, 200, 640, 1120, 1170], r1, (130, 210), "#0F5870", 5, .8)}<path d="{r1.path(Hd)}{rocks}" fill="url(#bS1)"></path><path d="{r1.line()}" style="fill: none; stroke: #6FB6D6; stroke-width: 1.6; opacity: 0.3"></path>')
    # plane 2
    r2 = Ridge(82, Wd, 612, 16, freqs=(0.8, 1.7, 3.3))
    o.append(kelps([70, 130, 1230, 1300, 1390, 520], r2, (200, 320), '#12707A', 6, 1.0))
    o.append(f'<path d="{r2.path(Hd)}" fill="url(#bS2)"></path><path d="{r2.line()}" style="fill: none; stroke: #8CCBE6; stroke-width: 2; opacity: 0.35"></path>')
    for (x, s) in [(330, 60), (1100, 76)]:
        yy = r2.y(x) + 14
        o.append(f'<ellipse cx="{x + 18}" cy="{f(yy + 6)}" rx="{s * 1.3}" ry="{s * 0.26}" fill="url(#bSh)"></ellipse><path d="{W.bush(x, yy, s, rng)}" style="fill: #0B3558"></path><path d="{ell(x - s*0.2, yy - s*0.62, s*0.42, s*0.14)}" style="fill: #5FA6CC; opacity: 0.35"></path>')
    # plane 3: the sand we stand on
    r3 = Ridge(83, Wd, 682, 12, freqs=(0.7, 1.9, 3.1))
    o.append(kelps([30, 110, 230, 1160, 1250, 1340, 1420], r3, (190, 300), '#17897E', 7, 1.15))
    o.append(f'<path d="{r3.path(Hd)}" fill="url(#bS3)"></path><path d="{r3.line()}" style="fill: none; stroke: #A9DDF2; stroke-width: 2.2; opacity: 0.4"></path>')
    o.append('<ellipse cx="742" cy="742" rx="420" ry="54" fill="url(#bPool)"></ellipse><ellipse cx="330" cy="760" rx="220" ry="30" fill="url(#bPool)"></ellipse>')
    rip = ''
    for _ in range(26):
        x = rng.uniform(0, Wd); y = rng.uniform(716, 800); w = rng.uniform(40, 130)
        rip += f'M{f(x)} {f(y)}q{f(w/2)} {f(-rng.uniform(4, 9))} {f(w)} 0'
    o.append(f'<path d="{rip}" style="fill: none; stroke: #7FC2E2; stroke-width: 1.6; stroke-linecap: round; opacity: 0.28"></path>')
    for (x, s) in [(430, 54), (980, 66)]:
        yy = r3.y(x) + 18
        o.append(f'<ellipse cx="{x + 22}" cy="{f(yy + 8)}" rx="{s * 1.4}" ry="{s * 0.26}" fill="url(#bSh)"></ellipse><path d="{W.bush(x, yy, s, rng)}" style="fill: #072543"></path><path d="{ell(x - s*0.18, yy - s*0.62, s*0.44, s*0.15)}" style="fill: #4E96C0; opacity: 0.45"></path>')
    for (x, r, rot, c) in [(560, 22, 12, CORAL), (900, 15, -20, '#FFB199')]:
        yy = r3.y(x) + 30
        o.append(f'<ellipse cx="{x + 5}" cy="{f(yy + 9)}" rx="{r * 1.5}" ry="{r * 0.42}" fill="url(#bSh)"></ellipse><path d="{W.starfish(x, yy, r, rot)}" style="fill: {c}; stroke: {c}; stroke-width: {f(r * 0.32)}; stroke-linejoin: round"></path><circle cx="{x - 3}" cy="{f(yy - 3)}" r="{f(r * 0.18)}" style="fill: #FFFFFF; opacity: 0.4"></circle>')
    for sx_, sc in [(660, 1.0), (840, .8), (350, .9)]:
        sy_ = r3.y(sx_) + 34
        o.append(f'<ellipse cx="{sx_ + 4}" cy="{f(sy_ + 6)}" rx="{22 * sc}" ry="{5 * sc}" fill="url(#bSh)"></ellipse><g transform="translate({sx_} {f(sy_)}) scale({sc})"><path d="M-16 4a16 16 0 0 1 32 0q-16 7 -32 0Z" style="fill: #F6E3C8"></path><path d="M0 -11V4M-7 -9L-4 4M7 -9L4 4M-12 -4L-8 4M12 -4L8 4" style="fill: none; stroke: #C9A77E; stroke-width: 1.5; stroke-linecap: round"></path></g>')
    bx, by = 742, r3.y(742) + 26
    o.append(f'<circle cx="{bx}" cy="{f(by - 14)}" r="110" fill="url(#bGlow)"></circle><ellipse cx="{bx + 6}" cy="{f(by + 16)}" rx="70" ry="10" fill="url(#bSh)"></ellipse>'
             f'<g transform="translate({bx} {f(by)}) rotate(-62)"><path d="M-9 -64h18v14c0 9 20 11 20 27v46a11 11 0 0 1 -11 11h-36a11 11 0 0 1 -11 -11v-46c0 -16 20 -18 20 -27Z" style="fill: rgba(191,247,240,0.3); stroke: #E9FFFB; stroke-width: 2.4"></path>'
             f'<rect x="-11" y="-20" width="22" height="46" rx="4" style="fill: #FFF6DE"></rect><path d="M-11 -6H11" style="fill: none; stroke: {CORAL}; stroke-width: 3"></path><rect x="-7" y="-76" width="14" height="13" rx="3" style="fill: #C99A63"></rect><path d="M-22 -22V20" style="fill: none; stroke: #FFFFFF; stroke-width: 3; stroke-linecap: round; opacity: 0.5"></path></g>')
    cy_ = r3.y(1040) + 40
    legs = ''.join(f'<path class="cleg c{i % 2}" d="M{sx * 9} 2l{sx * 9} {4 + j * 3}l{sx * 3} 6" style="fill: none; stroke: #E2523B; stroke-width: 2.4; stroke-linecap: round; stroke-linejoin: round"></path>' for i, (sx, j) in enumerate([(-1, 0), (1, 0), (-1, 1), (1, 1), (-1, 2), (1, 2)]))
    o.append(f'<g transform="translate(1010 {f(cy_)})"><g class="crab"><ellipse cx="0" cy="14" rx="22" ry="4" fill="url(#bSh)"></ellipse>{legs}'
             f'<path d="M-15 -4q-12 -8 -8 -18M15 -4q12 -8 8 -18" style="fill: none; stroke: #E2523B; stroke-width: 3; stroke-linecap: round"></path><circle cx="-23" cy="-23" r="5" style="fill: {CORAL}"></circle><circle cx="23" cy="-23" r="5" style="fill: {CORAL}"></circle>'
             f'<ellipse cx="0" cy="0" rx="15" ry="10" style="fill: {CORAL}"></ellipse><path d="M-9 -5q9 -6 18 0" style="fill: none; stroke: #FFC3B5; stroke-width: 2; stroke-linecap: round; opacity: 0.8"></path>'
             '<path d="M-5 -9v-6M5 -9v-6" style="fill: none; stroke: #E2523B; stroke-width: 2; stroke-linecap: round"></path><circle cx="-5" cy="-16" r="2.4" style="fill: #FFFFFF"></circle><circle cx="5" cy="-16" r="2.4" style="fill: #FFFFFF"></circle><circle cx="-5" cy="-16" r="1" style="fill: #2A1E22"></circle><circle cx="5" cy="-16" r="1" style="fill: #2A1E22"></circle></g></g>')
    # out-of-focus foreground blades
    for grp in ([(-10, 330, 60), (60, 240, 40)], [(1450, 350, -70), (1380, 250, -36)]):
        fg = ''
        for (x, h, lean) in grp:
            fg += f'<path d="M{x - 26} {Hd}Q{x + lean * 0.3} {Hd - h * 0.6} {x + lean} {Hd - h}Q{x + lean * 0.9 + 30} {Hd - h * 0.5} {x + 30} {Hd}Z" style="fill: #020F20"></path>'
        o.append(f'<g filter="url(#bB2)" style="opacity: 0.92"><g class="kp">{fg}</g></g>')
    o.append(bubbles(14, Wd, 120, 600, rng))
    return f'<svg viewBox="0 0 {Wd} {Hd}" preserveAspectRatio="xMidYMax slice" aria-hidden="true" style="position: absolute; inset: 0; width: 100%; height: 100%">{"".join(o)}</svg>'


def citem(key, t, d, glow, k, c=None):
    c = c or COPY['es']
    return f'''<div class="psi q{k} {{{{ c{k} }}}}" role="listitem">
<button class="cb" type="button" onClick="{{{{ go{k} }}}}" aria-label="{c['show'].format(t=t)}" style="box-shadow: 0 0 56px {glow}, 0 22px 30px rgba(2, 16, 34, 0.5)">{BADGE_SVG[key]}</button>
<h4 class="disp" style="margin: 0; font-size: 1.55rem; line-height: 1.1; color: {FOAM}">{t}</h4>
<p class="psd" style="margin: 0; color: #DDF6F6">{d}</p>
</div>'''


VALUES = {
    'es': [('mano', 'Hecho a mano', 'Diseñado, dibujado y probado por nosotros.'),
           ('historias', 'Historias', 'Personajes y lugares que dan ganas de conocer.'),
           ('atencion', 'Atención', 'Mirar bien, buscar y encontrar.'),
           ('agilidad', 'Agilidad mental', 'Desafíos que mantienen la mente despierta.'),
           ('memoria', 'Memoria', 'Un poco cada día, casi sin darte cuenta.'),
           ('uruguay', 'Hecho en Uruguay', 'Con cariño, desde el sur.')],
    'en': [('mano', 'Handmade', 'Designed, drawn and tested by us.'),
           ('historias', 'Stories', 'Characters and places worth getting to know.'),
           ('atencion', 'Attention', 'Look closely, search and find.'),
           ('agilidad', 'Mental agility', 'Challenges that keep your mind awake.'),
           ('memoria', 'Memory', 'A little every day, almost without noticing.'),
           ('uruguay', 'Made in Uruguay', 'With care, from the south.')],
}
GLOW = {'mano': 'rgba(255, 126, 103, 0.6)', 'historias': 'rgba(63, 211, 190, 0.6)', 'atencion': 'rgba(255, 214, 107, 0.6)',
        'agilidad': 'rgba(169, 139, 255, 0.65)', 'memoria': 'rgba(255, 143, 192, 0.6)', 'uruguay': 'rgba(92, 200, 255, 0.6)'}
BADGE_SVG = {key: IC.badge(key, "ic" + key) for key, _, _ in VALUES['es']}   # drawn once, shared by both languages
ITEMS = [(key, t, d, GLOW[key]) for key, t, d in VALUES['es']]


def car(lang='es'):
    c = COPY[lang]
    items = [(key, t, d, GLOW[key]) for key, t, d in VALUES[lang]]
    return (''.join(citem(*it, k, c) for k, it in enumerate(items)),
            ''.join(f'<button class="cdot {{{{ d{k} }}}}" type="button" onClick="{{{{ go{k} }}}}" aria-label="{c['go'].format(t=it[1])}"></button>' for k, it in enumerate(items)))


MOTION = pg.MOTION_BTN; SCENE = H2.scene(); LIGHT = sea_light(); WL_ = wall('wl', 301); WR_ = wall('wr', 407); SHAL = shallows(); DEEP = deep(); BED = seabed()
LOGO = f'''<svg viewBox="0 0 48 48" width="42" height="42" aria-hidden="true"><circle cx="24" cy="24" r="23" style="fill: {FOAM}"></circle><path d="M1.500 28q7.500 -7 15 0t15 0t15 0a23 23 0 0 1 -45 0Z" style="fill: #1795AB"></path><path d="M10 17q7 -9 14 -1q7 -8 14 1q-7 -3 -14 4q-7 -7 -14 -4Z" style="fill: {INK}"></path></svg>'''
SEA_BG = ', '.join(f'{c} {round(t * 100)}%' for t, c in DEPTH)

CSSX = f'''body{{margin:0;background:{DEPTH[-1][1]}}}
a{{color:{SUNY}}}a:hover{{color:#FFE7A0}}
.mw{{fill:#fff}}.mb{{fill:#000}}.sds{{flood-color:#0A5870;flood-opacity:.14}}
.disp{{font-family:'Outfit','Trebuchet MS',sans-serif;font-weight:800;letter-spacing:-0.02em}}
.sea{{position:relative;isolation:isolate;margin-top:-2px;background:linear-gradient(180deg,{SEA_BG});overflow:clip}}
.z3{{position:relative;z-index:3}}
.light{{position:absolute;top:0;left:50%;width:max(100%,1440px);height:100%;transform:translateX(-50%);pointer-events:none}}
.snow{{position:absolute;inset:0;pointer-events:none;opacity:.55;background-image:radial-gradient(rgba(233,255,251,.6) 1px,transparent 1.7px),radial-gradient(rgba(233,255,251,.3) 1.5px,transparent 2.2px);background-size:190px 230px,310px 270px;background-position:0 0,80px 120px;animation:snow 70s linear infinite}}
@keyframes snow{{to{{background-position:40px 230px,50px 390px}}}}
.wall{{position:absolute;top:0;width:280px;height:100%;pointer-events:none}}.wl{{left:0}}.wr{{right:0}}
.shal{{position:absolute;top:0;left:0;width:100%;height:700px;overflow:visible;pointer-events:none}}
.deepart{{position:absolute;top:0;left:50%;width:clamp(1100px,100%,1440px);aspect-ratio:1440 / 900;transform:translateX(-50%);overflow:visible;pointer-events:none}}
@media (max-width:1000px){{.wall{{display:none}}}}
.ray{{animation:ray 8s ease-in-out infinite}}.r1{{animation-delay:-2.6s}}.r2{{animation-delay:-5.2s}}@keyframes ray{{0%,100%{{opacity:1}}50%{{opacity:.55}}}}
.swim1{{transform:translate(880px,180px);animation:sw1 80s linear -44s infinite}}.swim2{{transform:translate(420px,276px);animation:sw2 60s linear -14s infinite}}.swim3{{transform:translate(1050px,150px);animation:sw3 120s linear -40s infinite}}
@keyframes sw1{{from{{transform:translate(1700px,150px)}}to{{transform:translate(-300px,210px)}}}}
@keyframes sw2{{from{{transform:translate(1600px,300px)}}to{{transform:translate(-200px,250px)}}}}
@keyframes sw3{{from{{transform:translate(-300px,120px)}}to{{transform:translate(1740px,170px)}}}}
{W.FISH_CSS}
.bub{{animation:bub 9s ease-in infinite}}.bu1{{animation-delay:-2.2s;animation-duration:11s}}.bu2{{animation-delay:-4.4s;animation-duration:7.6s}}.bu3{{animation-delay:-6.6s;animation-duration:12.4s}}
@keyframes bub{{0%{{transform:translateY(40px);opacity:0}}15%{{opacity:1}}100%{{transform:translateY(-150px);opacity:0}}}}
.kp{{transform-box:fill-box;transform-origin:50% 100%;animation:kp 7s ease-in-out infinite alternate}}.k1{{animation-duration:8.6s;animation-delay:-2s}}.k2{{animation-duration:6.2s;animation-delay:-4s}}@keyframes kp{{from{{transform:rotate(-3.5deg)}}to{{transform:rotate(3.5deg)}}}}
.grainl{{position:absolute;inset:0;z-index:2;pointer-events:none;background-image:url({GRAINL});background-size:320px 320px;opacity:.18;mix-blend-mode:overlay}}
.hd{{position:relative;z-index:2;width:calc(100% - 2 * clamp(14px,3vw,40px));max-width:1280px;margin:26px auto 0;box-sizing:border-box;padding:9px 10px 9px 20px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 18px;border-radius:44px;background:rgba(5,26,44,.64);-webkit-backdrop-filter:blur(12px) saturate(1.3);backdrop-filter:blur(12px) saturate(1.3);box-shadow:0 18px 38px rgba(3,20,38,.34),inset 0 1px 0 rgba(255,255,255,.18),inset 0 0 0 1px rgba(255,255,255,.06)}}
.hlogo{{display:flex;align-items:center;gap:12px;text-decoration:none;margin:-16px 0}}.hlogo .lgm{{filter:drop-shadow(0 8px 10px rgba(3,20,38,.4))}}
.nav{{display:flex;flex-wrap:wrap;align-items:center;gap:2px}}
.nav a{{color:#FFF4E0;text-decoration:none;font-weight:600;font-size:1.04rem;padding:11px 16px;border-radius:999px;transition:background .2s ease}}.nav a:hover{{background:rgba(255,255,255,.14);color:#FFFFFF}}
.nav a.hcta{{margin-left:10px;background:#F2B84B;color:#2A1E22;font-weight:700;padding:11px 22px;box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 3px 0 #BD8320}}.nav a.hcta:hover{{background:#FFC95E;color:#2A1E22}}
@media (max-width:720px){{.hd{{border-radius:30px;justify-content:center;padding-bottom:12px;row-gap:14px}}.nav a{{padding:9px 12px;font-size:.98rem}}.nav a.hcta{{display:none}}}}
.btn{{display:inline-flex;align-items:center;gap:10px;min-height:60px;padding:0 32px;border-radius:999px;background:#F2B84B;color:#2A1E22;font-family:'Outfit',sans-serif;font-weight:700;font-size:1.15rem;text-decoration:none;border:none;box-shadow:0 2px 0 rgba(255,255,255,.55) inset,0 5px 0 #BD8320,0 16px 28px rgba(3,28,50,.34);transition:transform .12s ease,box-shadow .12s ease,background .2s ease;cursor:pointer}}
.btn:hover{{color:#2A1E22;background:#FFC95E;transform:translateY(3px);box-shadow:0 2px 0 rgba(255,255,255,.55) inset,0 2px 0 #BD8320,0 10px 18px rgba(3,28,50,.34)}}
.btn2{{display:inline-flex;align-items:center;min-height:60px;padding:0 28px;border-radius:999px;background:rgba(255,255,255,.14);color:#FFFFFF;font-family:'Outfit',sans-serif;font-weight:700;font-size:1.15rem;text-decoration:none;box-shadow:inset 0 0 0 2px rgba(255,255,255,.75),0 12px 24px rgba(3,28,50,.2);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);transition:background .2s ease}}.btn2:hover{{background:rgba(255,255,255,.28);color:#FFFFFF}}
.htext{{position:relative;z-index:1;width:100%;max-width:1280px;margin:0 auto;box-sizing:border-box;padding:64px clamp(20px,4vw,40px) 210px}}
@media (max-width:900px){{.htext{{padding-top:40px;padding-bottom:400px}}}}
.gms{{display:flex;flex-wrap:wrap;justify-content:center;gap:64px 32px}}
.gm{{flex:0 1 372px;min-width:min(300px,100%);display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px;text-decoration:none;color:inherit}}a.gm{{cursor:pointer}}
.bot{{animation:float 7s ease-in-out infinite alternate;transition:translate .4s cubic-bezier(.2,.9,.3,1.3),scale .4s cubic-bezier(.2,.9,.3,1.3),rotate .4s cubic-bezier(.2,.9,.3,1.3);filter:drop-shadow(0 30px 26px rgba(2,20,40,.5)) drop-shadow(0 0 46px rgba(191,247,240,.3))}}
.g2 .bot{{animation-duration:8.4s;animation-delay:-3s}}.g3 .bot{{animation-duration:6.2s;animation-delay:-5s}}
@keyframes float{{from{{transform:translateY(-8px) rotate(-2.4deg)}}to{{transform:translateY(8px) rotate(2.4deg)}}}}
.gm:hover .bot,.gm:focus-visible .bot{{translate:0 -14px;scale:1.07;rotate:3deg}}.g2:hover .bot,.g2:focus-visible .bot{{rotate:-3deg}}
.gtag{{margin-top:26px;display:inline-flex;padding:5px 16px;border-radius:999px;background:rgba(4,26,54,.55);color:{FOAM};font-weight:600;font-size:.9rem}}
.ps{{--u:clamp(104px,21vw,300px);position:relative;height:486px;margin-top:8px}}
.psi{{position:absolute;left:50%;top:92px;width:236px;margin-left:-118px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:12px;transform-origin:50% 96px;transition:transform .85s cubic-bezier(.3,.85,.3,1),opacity .6s ease}}
.ps:not(.live) .q0,.ps.live .p0{{transform:translateX(0px) translateY(0px) scale(1.2);opacity:1;z-index:3}}.ps:not(.live) .q1,.ps.live .p1{{transform:translateX(var(--u)) translateY(-16px) scale(.8);opacity:.92;z-index:2}}.ps:not(.live) .q2,.ps.live .p2{{transform:translateX(calc(var(--u) * 1.74)) translateY(-44px) scale(.54);opacity:.5;z-index:1}}.ps:not(.live) .q3,.ps.live .p3{{transform:translateX(0px) translateY(-64px) scale(.3);opacity:0;z-index:0}}.ps:not(.live) .q4,.ps.live .p4{{transform:translateX(calc(var(--u) * -1.74)) translateY(-44px) scale(.54);opacity:.5;z-index:1}}.ps:not(.live) .q5,.ps.live .p5{{transform:translateX(calc(var(--u) * -1)) translateY(-16px) scale(.8);opacity:.92;z-index:2}}
.psd{{opacity:0;transition:opacity .45s ease}}.ps:not(.live) .q0 .psd,.ps.live .p0 .psd{{opacity:1}}
.ps.live .p3{{pointer-events:none}}
.ps .carb{{top:143px}}.ps .carb-l{{left:max(6px,calc(50% - var(--u) * 2.1 - 34px))}}.ps .carb-r{{right:max(6px,calc(50% - var(--u) * 2.1 - 34px))}}
@media (max-width:760px){{.psi h4{{opacity:0;transition:opacity .45s ease}}.ps:not(.live) .q0 h4,.ps.live .p0 h4{{opacity:1}}}}
.cb{{width:158px;height:158px;border-radius:50%;display:block;margin-bottom:20px;padding:0;border:none;background:none;cursor:pointer;animation:float 6s ease-in-out infinite alternate}}.cb svg{{display:block;width:100%;height:100%}}
.q1 .cb,.q4 .cb{{animation-duration:7.2s;animation-delay:-2s}}.q2 .cb,.q5 .cb{{animation-duration:5.4s;animation-delay:-3.5s}}
.jfl{{animation:jfl 11s ease-in-out infinite alternate}}.jfl.j1{{animation-duration:14s;animation-delay:-5s}}.jfl.j2{{animation-duration:9s;animation-delay:-2s}}@keyframes jfl{{from{{transform:translate(-8px,26px)}}to{{transform:translate(10px,-34px)}}}}
.jbl{{transform-origin:0 2px;animation:jbl 2.4s ease-in-out infinite alternate}}@keyframes jbl{{from{{transform:scale(1.06,.94)}}to{{transform:scale(.86,1.1)}}}}
.jtn{{transform-origin:0 4px;animation:jtn 2.4s ease-in-out -1.2s infinite alternate}}@keyframes jtn{{from{{transform:scale(1.08,.88)}}to{{transform:scale(.9,1.08)}}}}
.crab{{animation:crab 13s ease-in-out infinite alternate}}@keyframes crab{{from{{transform:translateX(-70px)}}to{{transform:translateX(90px)}}}}
.cleg{{transform-box:fill-box;transform-origin:50% 0;animation:cleg .5s ease-in-out infinite alternate}}.cleg.c1{{animation-delay:-.25s}}@keyframes cleg{{from{{transform:rotate(-9deg)}}to{{transform:rotate(9deg)}}}}
@supports (animation-timeline:view()){{.rv{{animation:rv linear both;animation-timeline:view();animation-range:entry 0% entry 80%}}}}
@keyframes rv{{from{{opacity:0;transform:translateY(54px)}}to{{opacity:1;transform:none}}}}
.field{{flex:1 1 240px;min-height:60px;padding:0 24px;border-radius:999px;border:2px solid rgba(233,255,251,.8);background:rgba(4,26,54,.5);color:{FOAM};font:inherit;font-size:1.05rem;backdrop-filter:blur(6px)}}
.field::placeholder{{color:#BFE6EA}}
.foot a{{color:{FOAM};text-decoration:none;font-weight:600}}.foot a:hover{{color:{SUNY}}}
'''

def body(lang='es', cards=None, alt=None):
    """The landing in one language; the board is body() with its placeholder bottles."""
    lang = LG.pick(lang)
    c = COPY[lang]
    items, dots = car(lang)
    return f'''<div class="{{{{ rootCls }}}}" style="position: relative; background: {DEPTH[-1][1]}; color: {FOAM}; font-family: 'Outfit', 'Trebuchet MS', sans-serif; font-size: 18px; line-height: 1.5; overflow: clip; display: flow-root">

<section class="hero">
{SKY}
{SCENE}
<header class="hd">
<a class="hlogo" href="#" aria-label="{c['home']}">{MARK}{WORD}</a>
<nav class="nav" aria-label="{c['main']}"><a href="#juegos">{c['games']}</a><a href="#contacto">{c['contact']}</a><a class="hcta" href="#juegos">{c['see']}</a>{LG.switch(lang, alt)}</nav>
</header>
<div class="htext">
<div style="max-width: 720px">
<h1 class="disp" style="margin: 0; font-size: clamp(3.4rem, 7.4vw, 7rem); line-height: 0.92; color: #FFFFFF; text-shadow: 0 8px 30px rgba(4, 30, 70, 0.3)">{c['h1'][0]} <span style="display: block; color: {SUNY}">{c['h1'][1]}</span></h1>
<p style="margin: 24px 0 0; font-size: 1.32rem; font-weight: 500; max-width: 33ch; color: #F1FBFB; text-shadow: 0 2px 14px rgba(4, 30, 70, 0.35)">{c['lead']}</p>
<div style="display: flex; flex-wrap: wrap; gap: 16px; margin-top: 30px"><a class="btn" href="#juegos">{c['see']}</a></div>
</div>
</div>
</section>

<div class="sea">
<div class="odusk pk" aria-hidden="true"></div><div class="onight pn" aria-hidden="true"></div>
{LIGHT}
<div class="snow" aria-hidden="true"></div>
{WL_}
{WR_}
{SHAL}

<section id="juegos" style="position: relative; z-index: 3; padding: 330px clamp(20px, 4vw, 40px) 150px">
<div style="position: relative; max-width: 1180px; margin: 0 auto">
<div class="rv" style="text-align: center; margin-bottom: 72px">
<h2 class="disp" style="margin: 0; font-size: clamp(2.6rem, 5vw, 4.4rem); line-height: 1; text-shadow: 0 6px 24px rgba(4, 40, 70, 0.45)">{c['ours']}</h2>
<p style="margin: 12px 0 0; font-size: 1.22rem; color: #DDF6F6">{c['ours_line']}</p>
</div>
<div class="gms">
{CARDS0 if cards is None else cards}
</div>
</div>
</section>

<section id="estudio" style="position: relative; padding: 60px 0 150px">
{DEEP}
<div style="position: relative; z-index: 3; max-width: 1180px; margin: 0 auto; box-sizing: border-box; padding: 0 clamp(20px, 4vw, 40px); min-height: 720px">
<div class="rv" style="max-width: 860px">
<h2 class="disp" style="margin: 0; font-size: clamp(2.6rem, 5vw, 4.4rem); line-height: 0.98; text-shadow: 0 6px 24px rgba(3, 26, 52, 0.5)">{c['studio'][0]} <span style="display: block; color: {SUNY}">{c['studio'][1]}</span></h2>
<p style="margin: 22px 0 0; max-width: 560px; font-size: 1.22rem; color: #DDF6F6">{c['studio_p']}</p>
</div>
</div>
<div style="position: relative; z-index: 3">
<h3 class="disp rv" style="margin: 0; padding: 0 20px; text-align: center; font-size: clamp(1.9rem, 3.4vw, 2.8rem); line-height: 1.05; text-shadow: 0 6px 24px rgba(3, 26, 52, 0.5)">{c['values']}</h3>
<div class="ps {{{{ live }}}}" role="group" aria-roledescription="{c['carousel']}" aria-label="{c['values']}" onMouseEnter="{{{{ hold }}}}" onMouseLeave="{{{{ release }}}}" onTouchStart="{{{{ ts }}}}" onTouchEnd="{{{{ te }}}}">
<button class="carb carb-l" type="button" onClick="{{{{ prev }}}}" aria-label="{c['prev']}">{pg.ARROW_L}</button>
<div role="list">
{items}
</div>
<button class="carb carb-r" type="button" onClick="{{{{ next }}}}" aria-label="{c['next']}">{pg.ARROW_R}</button>
<div class="cdots">{dots}</div>
</div>
</div>
</section>

<footer id="contacto" class="foot" style="position: relative; min-height: 860px; display: flex; flex-direction: column; justify-content: space-between">
{BED}
<div style="position: relative; z-index: 3; max-width: 760px; margin: 0 auto; padding: 40px clamp(20px, 4vw, 40px) 0; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 14px">
<h2 class="disp" style="margin: 0; font-size: clamp(2.4rem, 4.6vw, 4rem); line-height: 1; text-shadow: 0 6px 24px rgba(2, 16, 34, 0.6)">{c['bottle']}</h2>
<p style="margin: 0; font-size: 1.18rem; color: #CFF1F2">{c['bottle_line']}</p>
<a class="btn" href="mailto:{EMAIL}" style="margin-top: 14px"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M3.500 6.500H20.500V17.500H3.500ZM3.500 7L12 13L20.500 7" style="fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round"></path></svg><span>{c['write']}</span></a>
<a href="mailto:{EMAIL}" style="font-weight: 600; font-size: 1.05rem; color: #CFF1F2">{EMAIL}</a>
</div>
<div style="position: relative; z-index: 3; width: 100%; max-width: 1360px; margin: 0 auto; box-sizing: border-box; padding: 0 clamp(20px, 4vw, 40px) 22px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px 32px; font-size: 0.98rem">
<span style="color: #BFE6EA">{pg.copyright(pg.YEAR, lang)}</span>
<span style="display: flex; flex-wrap: wrap; gap: 26px"><a href="mailto:{EMAIL}">{EMAIL}</a>{pg.helm_link(lang)}</span>
</div>
</footer>
</div>
<div class="grainl" aria-hidden="true"></div>
</div>'''


SKY = H2.sky(); MARK = L.mark("hdl", height=92); WORD = L.word("2rem"); CARDS0 = board_cards()   # in the board's drawing order
BODY = body()

# landing() restarts from here so its gradient ids do not depend on what was drawn before.
SNAP = (list(W.CSS), W._n[0])


def css():
    return CSSX + '\n' + pg.MOTION_CSS + '\n' + LG.CSS + '\n' + pg.HELM_CSS + '\n' + pg.CAR_CSS + '\n' + H2.css() + WH.CSS + '\n' + IC.CSS + '\n' + L.CSS + '\n' + B.CSS + '\n' + ''.join(W.CSS)


SCENES = {'dia': 'day', 'tarde': 'dusk', 'noche': 'night'}   # bottle.scene in data/games/ to gsite.PALS
DEFAULT_SCENES = ('dia', 'tarde', 'noche')                        # the order of the board: day, dusk, night


def cards(games):
    import gsite as G
    o = []
    for k, g in enumerate(g for g in games if isinstance(g, dict)):
        cls = f'g{k % 3 + 1}'
        bid = f'bt{k + 1}'
        b = g.get('bottle') if isinstance(g.get('bottle'), dict) else {}
        if b.get('img'):
            bot = B.bottle(bid, img=b['img'], focus=b.get('focus') or '50% 30%', shadow=False)
        else:
            name = b.get('scene') if b.get('scene') in SCENES else DEFAULT_SCENES[k % 3]
            if k < 3 and name == DEFAULT_SCENES[k]:
                scene = (S1, S2, S3)[k]          # same bytes as the board
            else:
                scene = G.art(f'q{k + 1}', SCENES[name], (260, 384), 51 + k)
            bot = B.bottle(bid, scene=scene, shadow=False)
        o.append(game(bot, g.get('status', ''), cls, g.get('href'), g.get('name', ''), g.get('bottle_line', '')))
    return '\n'.join(o)


def landing(games=(), lang='es', alt=None):
    W.CSS[:] = SNAP[0]
    W._n[0] = SNAP[1]
    page = body(lang, cards(list(games)), alt)   # before css(): the bottles add their gradients
    return css(), page


if __name__ == '__main__':
    h = sys.argv[1] if len(sys.argv) > 1 else '4370'
    html = page('Tero Games · Mar adentro', 'family=Fredoka:wght@600;700&amp;family=Outfit:wght@400;500;600;700;800', css(), BODY, h, pg.logic_carousel(6, CAR_MS))
    pg.save('W3-Mar.dc.html', html)
    print('ok', len(html))
