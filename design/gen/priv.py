"""Privacidad · Carta náutica: a game's policy page. The board is p1() with Don Néstor's real policy."""
import sys, re, math
import numpy as np
import world as W
from world import lin, rad, f
import pg
import logo as L
import gsite as G
import lang as LG

GAME = 'G3-Vitrina.dc.html'
RAW = (pg.HERE / 'priv_text.html').read_text(encoding='utf-8')
SECS = [(int(n), t.strip(), b.strip()) for n, t, b in re.findall(r'<h2>(\d+)\. (.*?)</h2>(.*?)(?=<h2>|\Z)', RAW, re.S)]
assert len(SECS) == 15
TITLE = 'Política de privacidad'
SUB = 'El Kiosco de Don Néstor, juego para Android de Tero Games.'
DATE = 'Última actualización: 27 de noviembre de 2026.'
RESUMEN = ['El juego no te pide cuenta, nombre, correo ni teléfono. Tu progreso se guarda en tu teléfono.',
           'Si lo dejas encendido, el juego envía estadísticas anónimas de cómo se juega a nuestro propio servidor en Alemania. No llevan ningún identificador tuyo. Puedes apagarlas en Ajustes, en "Ayudar a mejorar el juego".',
           'El juego muestra anuncios de Google. Google recibe el ID de publicidad de tu teléfono y tu dirección IP, y los trata en Estados Unidos. Le pedimos anuncios no personalizados.',
           'El juego es para personas adultas.']
IC = ['M9 3H19A2 2 0 0 1 21 5V23A2 2 0 0 1 19 25H9A2 2 0 0 1 7 23V5A2 2 0 0 1 9 3ZM12 21H16',
      'M5 23V15M11.5 23V8M18 23V12M24.5 23V5M3 25H26',
      'M5 11V17H9L18 22V6L9 11ZM21.500 10.500Q24.500 14 21.500 17.500M9 17L10.500 24',
      'M4 9H6.500V19M4 19H9.500M14.500 13.500A3 2.700 0 1 1 14.510 13.500A3.400 3 0 1 0 14.510 13.500ZM21 14H27M24 11V17']


TXT = {
    'es': {'kick': 'Privacidad', 'title': TITLE, 'short': 'En pocas palabras', 'index': 'Índice', 'back': 'Volver al juego',
           'all': 'Todos los juegos', 'west': 'O'},
    'en': {'kick': 'Privacy', 'title': 'Privacy policy', 'short': 'In a nutshell', 'index': 'Contents', 'back': 'Back to the game',
           'all': 'All games', 'west': 'W'},
}
# The other language's link under the title; an English policy is a translation and says which text rules.
OTHER = {'es': ('en', 'Read in English', ''), 'en': ('es', 'Spanish version', 'Translated from the {link}, which prevails if the two differ.')}


def header(back=GAME, lang='es', alt=None):
    lang = LG.pick(lang)
    home, main, games = G.HEAD[lang][:3]
    return f'''<header class="hd">
<a class="hlogo" href="{G.HOME}" aria-label="{home}">{L.mark("hdl", height=92)}{L.word("2rem")}</a>
<nav class="nav" aria-label="{main}"><a href="{G.HOME}">{games}</a><a class="hcta" href="{back}">{TXT[lang]['back']}</a>{LG.switch(lang, alt)}</nav>
</header>'''


def foot(col, cls='', back=GAME, lang='es'):
    t = TXT[LG.pick(lang)]
    return f'''<div class="pfoot {cls}" style="position: relative; z-index: 3; width: 100%; max-width: 1280px; margin: 0 auto; box-sizing: border-box; padding: 0 clamp(20px, 4vw, 40px) 24px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px 32px; font-size: 0.98rem">
<span style="color: {col}">{pg.copyright(pg.YEAR, lang)}</span>
<span style="display: flex; flex-wrap: wrap; gap: 26px"><a href="{G.HOME}">{t['all']}</a><a href="{back}">{t['back']}</a>{pg.helm_link(lang)}</span>
</div>'''


ICONS = dict(zip(('phone', 'stats', 'ads'), IC))
CHECK = 'M7 14.500L12.500 20L23 8.500'
SAMPLE = {'subtitle': SUB, 'updated': DATE, 'english_url': '#', 'summary': list(zip(('phone', 'stats', 'ads', 'adult'), RESUMEN)), 'sections': SECS}


def ic(k, col, size=30):
    if k == 'adult':
        return f'<svg viewBox="0 0 30 28" width="{size}" height="{size}" aria-hidden="true"><text x="15" y="19.500" text-anchor="middle" style="fill: {col}; font-family: \'Outfit\', sans-serif; font-weight: 800; font-size: 13.5px">+18</text></svg>'
    return f'<svg viewBox="0 0 30 28" width="{size}" height="{size}" aria-hidden="true"><path d="{ICONS.get(k, CHECK)}" style="fill: none; stroke: {col}; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round"></path></svg>'


def index(secs, cls='idx', label='Índice'):
    return f'<nav class="{cls}" aria-label="{label}"><ol>' + ''.join(f'<li><a href="#s{n}">{t}</a></li>' for n, t, _ in secs) + '</ol></nav>'


def sections(secs, head):
    return ''.join(f'<section id="s{n}" class="sec">{head(n, t)}{b}</section>' for n, t, b in secs)


def pv_css(ink, body, link, linkh, rule, mark):
    return f'''.pv{{color:{body};font-size:1.12rem;line-height:1.7}}
.pv p{{margin:0 0 1.05em}}.pv ul{{margin:0 0 1.2em;padding-left:1.3em}}.pv li{{margin:0 0 .55em;padding-left:.2em}}.pv li::marker{{color:{mark}}}
.pv strong{{color:{ink};font-weight:700}}
.pv a{{color:{link};font-weight:600;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:3px;overflow-wrap:anywhere}}.pv a:hover{{color:{linkh}}}
.sec{{scroll-margin-top:24px;padding-top:34px;margin-top:10px;border-top:1.5px solid {rule}}}.sec:first-of-type{{border-top:none;padding-top:0;margin-top:0}}
.sec h2{{margin:0 0 16px;font-family:'Outfit',sans-serif;font-weight:800;letter-spacing:-.015em;font-size:1.7rem;line-height:1.15;color:{ink};display:flex;align-items:center;gap:14px}}
@media (max-width:720px){{.nav a.hcta{{display:inline-block;margin-left:4px}}}}
.idx ol{{list-style:none;margin:0;padding:0;counter-reset:ix;display:flex;flex-direction:column;gap:2px}}
.idx li{{counter-increment:ix}}.idx a{{display:flex;gap:10px;padding:7px 10px;border-radius:12px;text-decoration:none;font-weight:600;font-size:.98rem;line-height:1.3;color:{body}}}
.idx a::before{{content:counter(ix);flex:0 0 1.5em;text-align:right;font-weight:800;color:{mark}}}.idx a:hover{{color:{linkh}}}
'''


# =================================================================== P1 · Carta náutica
def chart_bg(H=7600):
    rng = np.random.default_rng(11)
    o = []
    grid = ''.join(f'M0 {y}H1440' for y in range(180, H, 340)) + ''.join(f'M{x} 0V{H}' for x in range(150, 1440, 285))
    o.append(f'<path d="{grid}" style="fill: none; stroke: #B9AC88; stroke-width: 1; opacity: 0.4"></path>')
    rings = ''; fills = ''; nums = ''
    for i, y0 in enumerate(range(160, H, 470)):
        cx = (rng.uniform(40, 420) if i % 2 == 0 else rng.uniform(1020, 1400)); cy = y0 + rng.uniform(-90, 90)
        ph = rng.uniform(0, 6.28, 3); ex = rng.uniform(1.1, 1.7); rot = rng.uniform(0, math.pi)
        nr = int(rng.integers(4, 7)); r0 = rng.uniform(34, 60)
        for k in range(nr):
            r = r0 + k * rng.uniform(38, 52)
            pts = []
            for j in range(40):
                a = j / 40 * 2 * math.pi
                rr = r * (1 + .16 * math.sin(2 * a + ph[0]) + .09 * math.sin(3 * a + ph[1]) + .05 * math.sin(5 * a + ph[2]))
                x = math.cos(a) * rr * ex; yy = math.sin(a) * rr
                pts.append((cx + x * math.cos(rot) - yy * math.sin(rot), cy + x * math.sin(rot) + yy * math.cos(rot)))
            d = f'M{f(pts[0][0])} {f(pts[0][1])}'
            n = len(pts)
            for j in range(n):
                p0 = pts[(j - 1) % n]; p1 = pts[j]; p2 = pts[(j + 1) % n]; p3 = pts[(j + 2) % n]
                d += f'C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} {f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {f(p2[0])} {f(p2[1])}'
            d += 'Z'
            if k == 0:
                fills += d
            rings += d
        for _ in range(5):
            a = rng.uniform(0, 6.28); rr = rng.uniform(20, r0 + nr * 40)
            nums += f'<text x="{f(cx + math.cos(a) * rr * ex)}" y="{f(cy + math.sin(a) * rr)}">{int(rng.integers(4, 96))}</text>'
    o.append(f'<path d="{fills}" style="fill: #7FB6CE; opacity: 0.16"></path><path d="{rings}" style="fill: none; stroke: #6BA6C2; stroke-width: 1.3; opacity: 0.5"></path>')
    o.append(f'<g style="fill: #4F87A2; font-family: \'Outfit\', sans-serif; font-size: 13px; font-style: italic; opacity: 0.7">{nums}</g>')
    ticks = ''.join(f'M22 {y}h{14 if y % 200 == 0 else 7}M1418 {y}h{-14 if y % 200 == 0 else -7}' for y in range(40, H, 40))
    o.append(f'<path d="M22 0V{H}M1418 0V{H}{ticks}" style="fill: none; stroke: #123A56; stroke-width: 1.2; opacity: 0.45"></path>')
    return f'<svg class="bgsvg" viewBox="0 0 1440 {H}" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{"".join(o)}</svg>'


def rose(size=250, west='O'):
    o = ['<circle cx="0" cy="0" r="112" style="fill: #FFFBF0; opacity: 0.7"></circle><circle cx="0" cy="0" r="112" style="fill: none; stroke: #123A56; stroke-width: 2"></circle><circle cx="0" cy="0" r="98" style="fill: none; stroke: #123A56; stroke-width: 1"></circle>']
    tk = ''
    for k in range(72):
        a = math.radians(k * 5); r1 = 98; r2 = 106 if k % 2 else 110
        tk += f'M{f(math.cos(a) * r1)} {f(math.sin(a) * r1)}L{f(math.cos(a) * r2)} {f(math.sin(a) * r2)}'
    o.append(f'<path d="{tk}" style="fill: none; stroke: #123A56; stroke-width: 1"></path>')
    for k, (L_, w) in enumerate([(62, 13)] * 4):
        a = 45 + k * 90
        o.append(f'<g transform="rotate({a})"><path d="M0 -{L_}L{w} 0L0 0Z" style="fill: #6BA6C2"></path><path d="M0 -{L_}L-{w} 0L0 0Z" style="fill: #FFFBF0; stroke: #123A56; stroke-width: 1"></path></g>')
    for k in range(4):
        a = k * 90
        o.append(f'<g transform="rotate({a})"><path d="M0 -92L17 0L0 0Z" style="fill: #123A56"></path><path d="M0 -92L-17 0L0 0Z" style="fill: #FFFBF0; stroke: #123A56; stroke-width: 1.2"></path></g>')
    o.append('<circle cx="0" cy="0" r="7" style="fill: #E2573F; stroke: #123A56; stroke-width: 1.5"></circle>')
    o.append(f'<g style="fill: #123A56; font-family: \'Outfit\', sans-serif; font-weight: 800; font-size: 22px" text-anchor="middle"><text x="0" y="-120">N</text><text x="0" y="138">S</text><text x="130" y="8">E</text><text x="-130" y="8">{west}</text></g>')
    return f'<svg class="rose" viewBox="-150 -150 300 300" width="{size}" height="{size}" aria-hidden="true"><g class="rosew">{"".join(o)}</g></svg>'


def p1(policy=None, back=GAME, lang='es', alt=None):
    """Starts from a clean world so the same policy gives the same bytes. alt holds this page in each language."""
    policy = policy or SAMPLE
    lang = LG.pick(lang)
    t = TXT[lang]
    W.reset()
    INK = '#123A56'
    head = lambda n, t: f'<h2><span class="snd">{n}</span><span>{t}</span></h2>'
    res = ''.join(f'<li><span class="ric">{ic(k, INK)}</span><span>{t}</span></li>' for k, t in policy['summary'])
    summary = f'''<div class="sheet" style="margin-top: 52px; padding: clamp(22px, 3.4vw, 40px)">
<h2 class="disp" style="margin: 0 0 22px; font-size: 1.9rem; line-height: 1.1; color: {INK}">{t['short']}</h2>
<ul class="resm">{res}</ul>
</div>''' if policy['summary'] else ''
    date = (f'<span style="display: inline-flex; align-items: center; min-height: 38px; padding: 0 18px; border-radius: 999px; background: {INK}; color: #FFFBF0; font-weight: 600; font-size: 1rem">{policy["updated"]}</span>'
            if policy['updated'] else '')
    other, text, note = OTHER[lang]
    href = (alt or {}).get(other) or ('' if alt else policy.get('english_url', ''))
    link = f'<a class="lnk" href="{href}" lang="{other}" hreflang="{other}">{text}</a>' if href else ''
    english = f'<span>{note.format(link=link) if note else link}</span>' if link else ''
    meta = f'\n<p style="margin: 14px 0 0; display: flex; flex-wrap: wrap; align-items: center; gap: 12px 22px">{date}{english}</p>' if date or english else ''
    waves = ''.join(f'<path d="M-20 {y}' + 'q30 -16 60 0t60 0' * 13 + f'" style="fill: none; stroke: {INK}; stroke-width: 2; stroke-linecap: round; opacity: {op}"></path>' for y, op in [(30, .7), (56, .45), (82, .25)])
    css = pv_css(INK, '#24323D', '#0E5C86', '#B8472F', 'rgba(18,58,86,.2)', '#B8472F') + f'''
.p1{{position:relative;isolation:isolate;background:#F1EAD8;overflow:clip;display:flow-root}}
.bgsvg{{position:absolute;inset:0;width:100%;height:100%;z-index:-1;pointer-events:none}}
.p1 .hd{{background:rgba(14,40,60,.94)}}
.p1 .wrap{{position:relative;width:100%;max-width:1220px;margin:0 auto;box-sizing:border-box;padding:0 clamp(20px,4vw,40px)}}
.rose{{position:absolute;right:clamp(20px,5vw,70px);top:58px}}.rosew{{animation:rosew 9s ease-in-out infinite alternate}}@keyframes rosew{{from{{transform:rotate(-5deg)}}to{{transform:rotate(6deg)}}}}
@media (max-width:980px){{.rose{{display:none}}}}
.sheet{{background:rgba(255,251,240,.9);border-radius:26px;box-shadow:0 1px 0 rgba(255,255,255,.9) inset,0 18px 40px rgba(60,48,20,.12),0 0 0 1.5px rgba(18,58,86,.14)}}
.resm{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:18px 34px}}
.resm li{{display:flex;gap:14px;align-items:center;font-size:1.08rem;line-height:1.55;color:#24323D}}
.ric{{flex:0 0 52px;height:52px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#FFFFFF;box-shadow:inset 0 0 0 2px {INK}}}
.snd{{flex:0 0 46px;height:46px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:1.15rem;color:{INK};background:#FFFFFF;box-shadow:inset 0 0 0 2px {INK},0 0 0 5px rgba(107,166,194,.3)}}
.cols{{display:flex;flex-wrap:wrap;gap:34px 48px;align-items:flex-start}}
.side{{flex:1 1 260px;max-width:330px;position:sticky;top:20px;padding:22px 16px 18px}}
.main{{flex:999 1 560px;min-width:0;padding:clamp(24px,4vw,48px)}}
@media (max-width:900px){{.side{{position:static;max-width:none}}}}
.lnk{{color:#0E5C86;font-weight:700;text-underline-offset:3px}}.lnk:hover{{color:#B8472F}}
.pfoot a{{color:{INK};font-weight:600;text-decoration:none}}.pfoot a:hover{{color:#B8472F}}'''
    body = f'''<div class="{{{{ rootCls }}}}" style="position: relative; background: #F1EAD8; color: #24323D; font-family: 'Outfit', 'Trebuchet MS', sans-serif; font-size: 18px; line-height: 1.5">
<div class="p1">
{chart_bg()}
{header(back, lang, alt)}
<div class="wrap" style="padding-top: 64px">
{rose(west=t['west'])}
<div style="max-width: 760px">
<p class="kick" style="color: #B8472F">{t['kick']}</p>
<h1 class="disp" style="margin: 10px 0 0; font-size: clamp(2.8rem, 6vw, 5rem); line-height: 0.98; color: {INK}">{t['title']}</h1>
<p style="margin: 20px 0 0; font-size: 1.3rem; font-weight: 500; color: #24323D">{policy['subtitle']}</p>{meta}
</div>
{summary}
<div class="cols" style="margin-top: 40px">
<aside class="side sheet"><p class="kick" style="padding: 0 10px 10px; color: #B8472F">{t['index']}</p>{index(policy['sections'], label=t['index'])}</aside>
<div class="main sheet pv"{' lang="es"' if policy.get('fallback') else ''}>{sections(policy['sections'], head)}</div>
</div>
</div>
<svg viewBox="0 0 1440 100" preserveAspectRatio="none" aria-hidden="true" style="display: block; width: 100%; height: 100px; margin-top: 70px">{waves}</svg>
<div style="padding-top: 6px">{foot("#4A5A66", back=back, lang=lang)}</div>
</div>
</div>'''
    return css, body


if __name__ == '__main__':
    css, body = p1()
    G.write('P1-Carta.dc.html', 'Privacidad · Carta náutica', css, body, sys.argv[1] if len(sys.argv) > 1 else 7720)
