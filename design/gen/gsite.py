"""Shared kit for the game-page templates: header, footer, phone with a stand-in capture, store buttons, CSS."""
import sys
import numpy as np
import world as W
from world import lin, rad, f
import pg
import logo as L
import bottle as B
import lang as LG

FOAM = '#F3FFFB'; SUNY = '#FFD66B'; AMBER = '#F2B84B'; INK = '#2A1E22'; CORAL = '#FF7E67'
FONTS = 'family=Caveat:wght@600;700&amp;family=Fredoka:wght@600;700&amp;family=Outfit:wght@400;500;600;700;800'
HOME = 'W3-Mar.dc.html'   # site_page.links() turns it into the home of the page's language

PALS = {
    'day': dict(sky=[(0, '#8FDCE0'), (.6, '#D8F4E6'), (1, '#FFF4D2')], sun='#FFFBE0', hills=['#8FD3BD', '#5DB7A2', '#33918A', '#1E6C72'], cloud='#FFFFFF', rim='#EFFFF4', sunpos=(.68, .34)),
    'dusk': dict(sky=[(0, '#5B4BB0'), (.55, '#E07AA0'), (1, '#FFD0A0')], sun='#FFEDC8', hills=['#D86E9E', '#A84F96', '#743A86', '#4A2A68'], cloud='#FFC0B0', rim='#FFC8D4', sunpos=(.36, .42)),
    'night': dict(sky=[(0, '#0B1548'), (.6, '#274A9C'), (1, '#74AEE0')], sun='#F4F8FF', hills=['#3066B2', '#234E96', '#183876', '#0F2556'], cloud='#3F66B8', rim='#A4C8F6', sunpos=(.66, .3), moon=True, nstars=40),
    'gold': dict(sky=[(0, '#F0A24E'), (.55, '#FFD488'), (1, '#FFF1CC')], sun='#FFFFFF', hills=['#EDA452', '#CB7F40', '#9C5A35', '#6C3E2B'], cloud='#FFF4DC', rim='#FFE6B0', sunpos=(.5, .4)),
}


def art(pid, pal, vb, seed=51):
    """A stand-in world where a real capture will go."""
    p = PALS[pal]
    return W.mini_scene(pid, p['sky'], p['sun'], p['hills'], p['cloud'], seed, sunpos=(vb[0] * p['sunpos'][0], vb[1] * p['sunpos'][1]),
                        moon=p.get('moon', False), nstars=p.get('nstars', 0), rim=p['rim'], vb=vb, inner=True)


def slot_tag(x, y, text, w=None):
    w = w or (len(text) * 8.2 + 30)
    return (f'<rect x="{f(x - w / 2)}" y="{y}" width="{f(w)}" height="30" rx="15" style="fill: #04203A; opacity: 0.72"></rect>'
            f'<text x="{x}" y="{y + 20}" text-anchor="middle" style="fill: #F3FFFB; font-family: \'Outfit\', sans-serif; font-size: 14px; font-weight: 600">{text}</text>')


SLOT = {'es': ': lugar para una captura vertical del juego', 'en': ': space for a portrait capture of the game'}


def phone(pid, pal, label, width='250px', cls='ph', seed=51, extra='', img=None, lang='es'):
    glass = lin(pid + "gl", [(0, "#FFFFFF", .34), (.5, "#FFFFFF", 0)], 0, 0, 1, 1)   # before the art: gradient order is part of the bytes
    if img:
        screen = f'<image href="{img}" x="11" y="11" width="242" height="538" preserveAspectRatio="xMidYMid slice"></image>'
        aria = label
    else:
        screen = f'<g transform="translate(11 11)">{art(pid, pal, (242, 538), seed)}</g>'
        aria = label + SLOT[LG.pick(lang)]
    tag = '' if img else slot_tag(132, 492, label)
    return (f'<span class="{cls}" style="width: {width}"><svg viewBox="0 0 264 560" role="img" aria-label="{aria}">'
            f'<defs><clipPath id="{pid}c"><rect x="11" y="11" width="242" height="538" rx="31"></rect></clipPath>{glass}</defs>'
            '<rect width="264" height="560" rx="42" style="fill: #0A1826"></rect><rect x="1.500" y="1.500" width="261" height="557" rx="40.500" style="fill: none; stroke: #5E7C96; stroke-width: 1.5"></rect>'
            f'<g clip-path="url(#{pid}c)">{screen}<path d="M11 11H190L60 549H11Z" fill="url(#{pid}gl)" style="opacity: 0.5"></path>{tag}</g>'
            f'<rect x="110" y="21" width="44" height="13" rx="6.500" style="fill: #0A1826"></rect>{extra}</svg></span>')


def photo(pid, pal, label, width='220px', rot=-2, seed=51):
    """Capture as a printed photo taped to paper."""
    return (f'<span class="foto" style="width: {width}; transform: rotate({rot}deg)"><svg viewBox="0 0 250 420" role="img" aria-label="{label}: lugar para una captura vertical del juego">'
            f'<defs><clipPath id="{pid}c"><rect x="14" y="14" width="222" height="360"></rect></clipPath></defs>'
            '<rect width="250" height="420" rx="4" style="fill: #FFFDF6"></rect>'
            f'<g clip-path="url(#{pid}c)"><g transform="translate(14 14)">{art(pid, pal, (222, 360), seed)}</g></g>'
            f'<text x="125" y="402" text-anchor="middle" style="fill: #6E5432; font-family: \'Caveat\', cursive; font-size: 24px; font-weight: 700">{label}</text></svg>'
            '<i class="tape" aria-hidden="true"></i></span>')


def wide(pid, pal, label, seed=51, img=None, yt_id=None, lang='es'):
    """With yt_id, a plain link that carousel.js swaps for the player on click, so nothing reaches YouTube first."""
    bg = f'<image href="{img}" width="640" height="360" preserveAspectRatio="xMidYMid slice"></image>' if img else art(pid, pal, (640, 360), seed)
    tag = '' if (img or yt_id) else slot_tag(320, 312, label)
    en = LG.pick(lang) == 'en'
    aria = (f'Play the {label.lower()}' if en else f'Reproducir {label.lower()}') if yt_id else (f'{label}: space for the trailer, 16:9' if en else f'{label}: lugar para el tráiler, 16:9')
    svg = (f'<svg viewBox="0 0 640 360" role="img" aria-label="{aria}"><defs><clipPath id="{pid}c"><rect width="640" height="360" rx="26"></rect></clipPath></defs>'
           f'<g clip-path="url(#{pid}c)">{bg}<rect width="640" height="360" style="fill: #04203A; opacity: 0.22"></rect></g>'
           '<circle cx="320" cy="180" r="46" style="fill: #F2B84B"></circle><path d="M306 158L344 180L306 202Z" style="fill: #2A1E22"></path>'
           f'{tag}</svg>')
    if yt_id:
        return f'<a class="wide yt-btn" href="https://www.youtube.com/watch?v={yt_id}" data-yt="{yt_id}" aria-label="{aria}">{svg}</a>'
    return f'<span class="wide">{svg}</span>'


# Google's files, unchanged, both 646 x 250. The Spanish one has 29 px of transparent rows above and
# below the badge; the English one 41 px on every side.
BADGES = {'es': '/assets/img/google-play-badge-es.png', 'en': '/assets/img/google-play-badge-en.png'}
BADGE = BADGES['es']
BADGE_ALT = {'es': 'Descargar en Google Play', 'en': 'Get it on Google Play'}
TRADEMARKS = {'es': 'Google Play y el logotipo de Google Play son marcas comerciales de Google LLC.',
              'en': 'Google Play and the Google Play logo are trademarks of Google LLC.'}
TRADEMARK = TRADEMARKS['es']
# Both show a visible badge 60 px tall, like the old button, with the clear space Google asks for (a
# quarter of 60 px) around it: es drawn 78 px tall plus padding, en drawn 89 px tall, its own margin enough.
BADGE_SIZE = {'es': (202, 78, '6px 15px'), 'en': (230, 89, '0')}


def badge_css(lang='es'):
    _, h, pad = BADGE_SIZE[LG.pick(lang)]
    return ('.gp{position:relative;display:inline-block;padding:' + pad + ';line-height:0;border-radius:14px;transition:transform .15s ease}'
            '.gp::before{content:"";position:absolute;left:50%;top:50%;width:340px;height:200px;transform:translate(-50%,-50%);border-radius:50%;'
            'background:radial-gradient(closest-side,rgba(170,215,255,.30),rgba(170,215,255,0));pointer-events:none}'
            '.gp img{position:relative;display:block;width:auto;height:' + str(h) + 'px}'
            '.gp:hover{transform:translateY(-3px)}.gp:focus-visible{outline:3px solid #FFD66B;outline-offset:2px}'
            '.tm{flex-basis:100%;margin:0;font-size:.8rem;color:#8FB0CC}')


BADGE_CSS = badge_css()


def is_store(href):
    return isinstance(href, str) and href.startswith('https://play.google.com/')


def stores(dark=False, center=False, href=None, lang='es'):
    """Google's badge, or nothing without a Play address."""
    box = f'<div style="display: flex; flex-wrap: wrap; gap: 14px; {"justify-content: center; " if center else ""}">'
    if not is_store(href):
        return ''
    lang = LG.pick(lang)
    w, h, _ = BADGE_SIZE[lang]
    return box + f'<a class="gp" href="{href}"><img src="{BADGES[lang]}" width="{w}" height="{h}" alt="{BADGE_ALT[lang]}"></a></div>'


def trademark(lang='es', logo=True):
    return f'<p class="tm">{(TRADEMARKS if logo else TRADEMARKS_NAME)[LG.pick(lang)]}</p>'


# Our own mark for a game not yet on Play: Google's badges may not be altered and promise a download.
SOON = {'es': ('Próximamente', 'en Google Play'), 'en': ('Coming soon', 'to Google Play')}
TRADEMARKS_NAME = {'es': 'Google Play es una marca comercial de Google LLC.', 'en': 'Google Play is a trademark of Google LLC.'}


def soon(center=False, lang='es'):
    kick, line = SOON[LG.pick(lang)]
    box = f'<div style="display: flex; flex-wrap: wrap; gap: 14px; {"justify-content: center; " if center else ""}">'
    return box + f'<p class="soon"><span class="soonk">{kick}</span> <span class="soonl">{line}</span></p></div>'


# An editorial lockup, not a box, so it never reads as a button. 90 px tall, the badge's footprint.
SOON_CSS = ('.soon{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;min-height:90px;margin:0;cursor:default}'
            '.soonk{display:flex;align-items:center;gap:16px;font-size:.84rem;font-weight:700;letter-spacing:.3em;text-transform:uppercase;color:#FFD66B}'
            '.soonk::before,.soonk::after{content:"";width:54px;height:1.5px;border-radius:1px;background:linear-gradient(90deg,rgba(255,214,107,0),rgba(255,214,107,.85))}'
            '.soonk::after{margin-left:-.3em;transform:scaleX(-1)}'
            '.soonl{font-weight:800;font-size:clamp(1.8rem,3.2vw,2.3rem);line-height:1;padding:.18em .06em .24em;margin:-.18em 0 -.24em;letter-spacing:-.02em;color:#F3FFFB;filter:drop-shadow(0 0 26px rgba(127,245,228,.32))}'
            '@supports ((-webkit-background-clip:text) or (background-clip:text)){.soonl{color:transparent;'
            'background:linear-gradient(100deg,#F3FFFB 0%,#F3FFFB 42%,#FFE29A 50%,#F3FFFB 58%,#F3FFFB 100%) 100% 0 / 260% 100% no-repeat;'
            '-webkit-background-clip:text;background-clip:text;animation:soonsh 8s ease-in-out 1s infinite}}'
            '@keyframes soonsh{0%,58%{background-position:100% 0}100%{background-position:0 0}}'
            '.tm{flex-basis:100%;margin:0;font-size:.8rem;color:#8FB0CC}')


# No status chip: the store line under the title already says whether the game is out.
def chips(dark=False, center=False, genre='[Género]'):
    if not isinstance(genre, str) or not genre.strip():
        return ''
    c = 'chip chipd' if dark else 'chip'
    return f'<div style="display: flex; flex-wrap: wrap; gap: 10px; {"justify-content: center; " if center else ""}"><span class="{c}">{genre}</span></div>'


HEAD = {'es': ('Tero Games, volver al inicio', 'Principal', 'Juegos', 'Contacto'),
        'en': ('Tero Games, back to home', 'Main', 'Games', 'Contact')}


def header(lang='es', alt=None):
    back, main, games, contact = HEAD[LG.pick(lang)]
    return f'''<header class="hd">
<a class="hlogo" href="{HOME}" aria-label="{back}">{L.mark("hdl", height=92)}{L.word("2rem")}</a>
<nav class="nav" aria-label="{main}"><a href="{HOME}">{games}</a><a href="#final">{contact}</a>{LG.switch(lang, alt)}</nav>
</header>'''


ALL_GAMES = {'es': 'Todos los juegos', 'en': 'All games'}


def footline(dark=False, col=None, legal='', lang='es'):
    col = col or ('#5A4A3E' if dark else '#BFE6EA')
    return f'''<div class="foot{" footd" if dark else ""}" style="position: relative; z-index: 3; width: 100%; max-width: 1280px; margin: 0 auto; box-sizing: border-box; padding: 0 clamp(20px, 4vw, 40px) 22px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px 32px; font-size: 0.98rem">
<span style="color: {col}">{pg.copyright(pg.YEAR, lang)}</span>
<span style="display: flex; flex-wrap: wrap; gap: 26px"><a href="{HOME}">{ALL_GAMES[LG.pick(lang)]}</a>{pg.helm_link(lang)}</span>{legal}
</div>'''


def ficha(dark=False):
    rows = [('Género', '[Género]'), ('Plataforma', '[Android]'), ('Idioma', '[Español · Inglés]'), ('Precio', '[Gratis · sin anuncios]'), ('Edad', '[Para todas las edades]')]
    c = 'fic ficd' if dark else 'fic'
    return f'<dl class="{c}">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows) + '</dl>'


def bubbles(n, w, y0, y1, rng):
    o = ''
    for i in range(n):
        x = rng.uniform(20, w - 20); y = rng.uniform(y0, y1); r = rng.uniform(2.5, 8)
        o += f'<g class="bub bu{i % 4}"><circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" style="fill: rgba(255,255,255,0.08); stroke: #E9FFFB; stroke-width: 1.3; opacity: 0.7"></circle><circle cx="{f(x - r*0.3)}" cy="{f(y - r*0.3)}" r="{f(r*0.22)}" style="fill: #FFFFFF; opacity: 0.8"></circle></g>'
    return o


def more_games(names=(('G3-Vitrina.dc.html', 'day'), ('G3-Vitrina.dc.html', 'dusk')), skip=None, dark=False, pid='mg'):
    """An entry is (href, palette) for a stand-in, or a dict with href, name, img and focus."""
    o = ''
    for i, it in enumerate(names):
        if not isinstance(it, dict):
            it = {'href': it[0], 'pal': it[1]}
        href = it['href']
        if href == skip:
            continue
        if it.get('img'):
            bot = B.bottle(f"{pid}{i}", img=it['img'], focus=it.get('focus', '50% 20%'), width="120px", cls="bot", shadow=False)
        else:
            pal = it.get('pal') or list(PALS)[i % len(PALS)]
            bot = B.bottle(f"{pid}{i}", scene=art(f"{pid}{i}s", pal, (260, 384), 60 + i), width="120px", cls="bot", shadow=False)
        o += (f'<a class="mg" href="{href}">{bot}'
              f'<span class="disp mgn{" dk" if dark else ""}" style="font-size: 1.15rem">{it.get("name", "[Otro juego]")}</span></a>')
    return f'<div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 30px 56px">{o}</div>'


CSS = f'''body{{margin:0}}
a{{color:{SUNY}}}a:hover{{color:#FFE7A0}}
.mw{{fill:#fff}}.mb{{fill:#000}}
.disp{{font-family:'Outfit','Trebuchet MS',sans-serif;font-weight:800;letter-spacing:-0.02em}}
.hand{{font-family:'Caveat','Outfit',cursive;font-weight:700}}
.hd{{position:relative;z-index:5;width:calc(100% - 2 * clamp(14px,3vw,40px));max-width:1280px;margin:26px auto 0;box-sizing:border-box;padding:9px 10px 9px 20px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 18px;border-radius:44px;background:rgba(5,26,44,.7);-webkit-backdrop-filter:blur(12px) saturate(1.3);backdrop-filter:blur(12px) saturate(1.3);box-shadow:0 18px 38px rgba(3,20,38,.34),inset 0 1px 0 rgba(255,255,255,.18),inset 0 0 0 1px rgba(255,255,255,.06)}}
.hlogo{{display:flex;align-items:center;gap:12px;text-decoration:none;margin:-16px 0}}.hlogo .lgm{{filter:drop-shadow(0 8px 10px rgba(3,20,38,.4))}}
.nav{{display:flex;flex-wrap:wrap;align-items:center;gap:2px}}
.nav a{{color:#FFF4E0;text-decoration:none;font-weight:600;font-size:1.04rem;padding:11px 16px;border-radius:999px;transition:background .2s ease}}.nav a:hover{{background:rgba(255,255,255,.14);color:#FFFFFF}}
.nav a.hcta{{margin-left:10px;background:{AMBER};color:{INK};font-weight:700;padding:11px 22px;box-shadow:inset 0 1px 0 rgba(255,255,255,.5),0 3px 0 #BD8320}}.nav a.hcta:hover{{background:#FFC95E;color:{INK}}}
@media (max-width:720px){{.hd{{border-radius:30px;justify-content:center;padding-bottom:12px;row-gap:14px}}.nav a{{padding:9px 12px;font-size:.98rem}}.nav a.hcta{{display:none}}}}
.btn{{display:inline-flex;align-items:center;gap:10px;min-height:60px;padding:0 30px;border-radius:999px;background:{AMBER};color:{INK};font-family:'Outfit',sans-serif;font-weight:700;font-size:1.15rem;text-decoration:none;border:none;box-shadow:0 2px 0 rgba(255,255,255,.55) inset,0 5px 0 #BD8320,0 16px 28px rgba(3,28,50,.3);transition:transform .12s ease,box-shadow .12s ease,background .2s ease;cursor:pointer}}
.btn:hover{{color:{INK};background:#FFC95E;transform:translateY(3px);box-shadow:0 2px 0 rgba(255,255,255,.55) inset,0 2px 0 #BD8320,0 10px 18px rgba(3,28,50,.3)}}
.btn2{{display:inline-flex;align-items:center;min-height:60px;padding:0 28px;border-radius:999px;background:rgba(255,255,255,.14);color:#FFFFFF;font-family:'Outfit',sans-serif;font-weight:700;font-size:1.15rem;text-decoration:none;box-shadow:inset 0 0 0 2px rgba(255,255,255,.75);transition:background .2s ease}}.btn2:hover{{background:rgba(255,255,255,.28);color:#FFFFFF}}
.btn2d{{background:rgba(42,30,34,.06);color:{INK};box-shadow:inset 0 0 0 2px {INK}}}.btn2d:hover{{background:rgba(42,30,34,.14);color:{INK}}}
.chip{{display:inline-flex;align-items:center;min-height:34px;padding:0 16px;border-radius:999px;background:rgba(4,26,54,.5);color:{FOAM};font-weight:600;font-size:.95rem;box-shadow:inset 0 0 0 1.5px rgba(233,255,251,.35)}}
.chipd{{background:rgba(42,30,34,.08);color:{INK};box-shadow:inset 0 0 0 1.5px rgba(42,30,34,.4)}}
.ph{{position:relative;display:block;aspect-ratio:264 / 560;filter:drop-shadow(0 30px 30px rgba(2,16,34,.5))}}.ph svg{{display:block;width:100%;height:100%}}
.wide{{display:block;width:100%;aspect-ratio:16 / 9;filter:drop-shadow(0 30px 34px rgba(2,16,34,.5))}}.wide svg{{display:block;width:100%;height:100%}}
.foto{{position:relative;display:block;aspect-ratio:250 / 420;box-shadow:0 14px 22px rgba(60,40,20,.28),0 2px 4px rgba(60,40,20,.2)}}.foto svg{{display:block;width:100%;height:100%}}
.tape{{position:absolute;left:50%;top:-14px;width:92px;height:30px;margin-left:-46px;background:rgba(242,184,75,.72);transform:rotate(-3deg);box-shadow:0 1px 2px rgba(60,40,20,.2)}}
.fic{{margin:0;display:flex;flex-direction:column}}.fic div{{display:flex;justify-content:space-between;gap:20px;padding:13px 0;border-top:1.5px dashed rgba(233,255,251,.3)}}.fic div:last-child{{border-bottom:1.5px dashed rgba(233,255,251,.3)}}
.fic dt{{font-weight:600;color:#BFE6EA}}.fic dd{{margin:0;font-weight:600;text-align:right;color:{FOAM}}}
.ficd div{{border-color:rgba(42,30,34,.3)}}.ficd div:last-child{{border-color:rgba(42,30,34,.3)}}.ficd dt{{color:#6E5432}}.ficd dd{{color:{INK}}}
.kick{{margin:0;font-weight:700;letter-spacing:.16em;text-transform:uppercase;font-size:.92rem}}
.mg{{display:flex;flex-direction:column;align-items:center;gap:26px;text-decoration:none}}.mg .bot{{animation:float 7s ease-in-out infinite alternate;transition:translate .4s cubic-bezier(.2,.9,.3,1.3),scale .4s cubic-bezier(.2,.9,.3,1.3),rotate .4s cubic-bezier(.2,.9,.3,1.3);filter:drop-shadow(0 18px 16px rgba(2,20,40,.4)) drop-shadow(0 0 30px rgba(191,247,240,.22))}}
.mg:nth-child(2) .bot{{animation-duration:8.4s;animation-delay:-3s}}.mg:nth-child(3) .bot{{animation-duration:6.2s;animation-delay:-5s}}
.mg:hover .bot,.mg:focus-visible .bot{{translate:0 -10px;scale:1.08;rotate:3deg}}.mg:nth-child(even):hover .bot,.mg:nth-child(even):focus-visible .bot{{rotate:-3deg}}
.mg .mgn{{color:#F3FFFB;transition:color .2s ease}}.mg .mgn.dk{{color:#2A1E22}}.mg:hover .mgn,.mg:focus-visible .mgn{{color:#FFD66B}}.mg:hover .mgn.dk,.mg:focus-visible .mgn.dk{{color:#8A5200}}
.foot a{{color:{FOAM};text-decoration:none;font-weight:600}}.foot a:hover{{color:{SUNY}}}.footd a{{color:{INK}}}.footd a:hover{{color:#8A5A12}}
.tw0{{animation:tw 4.2s ease-in-out infinite}}.tw1{{animation:tw 5.6s ease-in-out -1.1s infinite}}.tw2{{animation:tw 3.4s ease-in-out -.5s infinite}}@keyframes tw{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
@keyframes float{{from{{transform:translateY(-8px) rotate(-2.4deg)}}to{{transform:translateY(8px) rotate(2.4deg)}}}}
.fl{{animation:float 7s ease-in-out infinite alternate}}.fl2{{animation:float 8.6s ease-in-out -3s infinite alternate}}.fl3{{animation:float 6.2s ease-in-out -5s infinite alternate}}
.bub{{animation:bub 9s ease-in infinite}}.bu1{{animation-delay:-2.2s;animation-duration:11s}}.bu2{{animation-delay:-4.4s;animation-duration:7.6s}}.bu3{{animation-delay:-6.6s;animation-duration:12.4s}}
@keyframes bub{{0%{{transform:translateY(40px);opacity:0}}15%{{opacity:1}}100%{{transform:translateY(-150px);opacity:0}}}}
.swim1{{transform:translate(880px,180px);animation:sw1 80s linear -44s infinite}}.swim2{{transform:translate(420px,276px);animation:sw2 60s linear -14s infinite}}.swim3{{transform:translate(1050px,150px);animation:sw3 120s linear -40s infinite}}
@keyframes sw1{{from{{transform:translate(1700px,150px)}}to{{transform:translate(-300px,210px)}}}}@keyframes sw2{{from{{transform:translate(1600px,300px)}}to{{transform:translate(-200px,250px)}}}}@keyframes sw3{{from{{transform:translate(-300px,120px)}}to{{transform:translate(1740px,170px)}}}}
.kp{{transform-box:fill-box;transform-origin:50% 100%;animation:kp 7s ease-in-out infinite alternate}}.k1{{animation-duration:8.6s;animation-delay:-2s}}.k2{{animation-duration:6.2s;animation-delay:-4s}}@keyframes kp{{from{{transform:rotate(-3.5deg)}}to{{transform:rotate(3.5deg)}}}}
.ray{{animation:ray 8s ease-in-out infinite}}.r1{{animation-delay:-2.6s}}.r2{{animation-delay:-5.2s}}@keyframes ray{{0%,100%{{opacity:1}}50%{{opacity:.55}}}}
.jfl{{animation:jfl 11s ease-in-out infinite alternate}}.jfl.j1{{animation-duration:14s;animation-delay:-5s}}.jfl.j2{{animation-duration:9s;animation-delay:-2s}}@keyframes jfl{{from{{transform:translate(-8px,26px)}}to{{transform:translate(10px,-34px)}}}}
.jbl{{transform-origin:0 2px;animation:jbl 2.4s ease-in-out infinite alternate}}@keyframes jbl{{from{{transform:scale(1.06,.94)}}to{{transform:scale(.86,1.1)}}}}
.jtn{{transform-origin:0 4px;animation:jtn 2.4s ease-in-out -1.2s infinite alternate}}@keyframes jtn{{from{{transform:scale(1.08,.88)}}to{{transform:scale(.9,1.08)}}}}
.crab{{animation:crab 13s ease-in-out infinite alternate}}@keyframes crab{{from{{transform:translateX(-70px)}}to{{transform:translateX(90px)}}}}
.cleg{{transform-box:fill-box;transform-origin:50% 0;animation:cleg .5s ease-in-out infinite alternate}}.cleg.c1{{animation-delay:-.25s}}@keyframes cleg{{from{{transform:rotate(-9deg)}}to{{transform:rotate(9deg)}}}}
.snow{{position:absolute;inset:0;pointer-events:none;opacity:.55;background-image:radial-gradient(rgba(233,255,251,.6) 1px,transparent 1.7px),radial-gradient(rgba(233,255,251,.3) 1.5px,transparent 2.2px);background-size:190px 230px,310px 270px;background-position:0 0,80px 120px;animation:snow 70s linear infinite}}
@keyframes snow{{to{{background-position:40px 230px,50px 390px}}}}
@supports (animation-timeline:view()){{.rv{{animation:rv linear both;animation-timeline:view();animation-range:entry 0% entry 80%}}}}
@keyframes rv{{from{{opacity:0;transform:translateY(54px)}}to{{opacity:1;transform:none}}}}
''' + pg.MOTION_CSS + '\n' + LG.CSS + '\n' + pg.HELM_CSS + '\n' + L.CSS + '\n' + B.CSS


def all_css(css):
    """Call it right after the body is built, before anything resets world.CSS."""
    return CSS + '\n' + css + '\n' + ''.join(W.CSS)


def write(name, title, css, body, h, logic=None):
    html = pg.page(title, FONTS, all_css(css), body, h, logic or pg.LOGIC_MOTION)
    assert '/>' not in html, 'self-closing tag'
    pg.save(name, html)
    print('ok', name, len(html))
