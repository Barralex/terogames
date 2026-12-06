"""The two languages of the site: their addresses and the ES · EN switch of the header (MADR 0011)."""
import math

LANGS = ('es', 'en')
DEFAULT = 'es'
HTML_LANG = {'es': 'es', 'en': 'en'}
OG_LOCALE = {'es': 'es_LA', 'en': 'en_US'}
HOME = {'es': '/', 'en': '/en/'}
GAMES = {'es': 'juegos', 'en': 'games'}
PRIVACY = {'es': 'privacidad', 'en': 'privacy'}
LABEL = {'es': 'ES', 'en': 'EN'}
NAME = {'es': 'Español', 'en': 'English'}
GROUP = {'es': 'Idioma', 'en': 'Language'}


def pick(lang):
    return lang if lang in LANGS else DEFAULT


def home(lang):
    return HOME[pick(lang)]


def game_route(slug, lang):
    lang = pick(lang)
    return f'{HOME[lang]}{GAMES[lang]}/{slug}/'


def privacy_route(slug, lang):
    lang = pick(lang)
    return f'{game_route(slug, lang)}{PRIVACY[lang]}/'


FLAG_H = 18   # 18 px keeps the nine Uruguayan stripes on whole pixels at 1x and 2x
FLAG_W = {'es': 27, 'en': 27}   # both 2:3, so the two flags are the same size


def _star(cx, cy, r):
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36)
        rr = r if k % 2 == 0 else r * 0.382
        pts.append(f'{cx + rr * math.cos(a):.2f} {cy + rr * math.sin(a):.2f}')
    return 'M' + 'L'.join(pts) + 'Z'


def _flag_uy():
    """Units of 10 per stripe height: 270 x 180, the canton 100 x 100, the sun at its centre."""
    blue = ''.join(f'M{x} {y}H270V{y + 20}H{x}Z' for x, y in ((100, 20), (100, 60), (0, 100), (0, 140)))
    straight, wavy = '', ''
    for k in range(16):
        a = math.radians(k * 22.5 - 90)
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa, ca
        if k % 2 == 0:
            r0, r1, hw = 17, 41, 4.6
            straight += (f'M{50 + r0 * ca + hw * nx:.2f} {50 + r0 * sa + hw * ny:.2f}L{50 + r1 * ca:.2f} {50 + r1 * sa:.2f}'
                         f'L{50 + r0 * ca - hw * nx:.2f} {50 + r0 * sa - hw * ny:.2f}Z')
        else:
            # A flame: the two edges bend the same way, so the ray reads as wavy even when small.
            r0, r1, hw, b = 17, 37, 4.2, 3.2
            p = lambda r, o: (50 + r * ca + o * nx, 50 + r * sa + o * ny)
            a0, a1, t, c0, c1 = p(r0, hw), p(r0, -hw), p(r1, 0), p((r0 + r1) / 2, hw * .55 + b), p((r0 + r1) / 2, -hw * .55 + b)
            wavy += (f'M{a0[0]:.2f} {a0[1]:.2f}Q{c0[0]:.2f} {c0[1]:.2f} {t[0]:.2f} {t[1]:.2f}'
                     f'Q{c1[0]:.2f} {c1[1]:.2f} {a1[0]:.2f} {a1[1]:.2f}Z')
    return ('<svg class="lsf" viewBox="0 0 270 180" width="27" height="18" aria-hidden="true">'
            '<rect width="270" height="180" style="fill: #FFFFFF"></rect>'
            f'<path d="{blue}" style="fill: #0038A8"></path>'
            f'<path d="{straight}{wavy}" style="fill: #FCD116; stroke: #8C6400; stroke-width: 1.6; stroke-linejoin: round"></path>'
            '<circle cx="50" cy="50" r="17.5" style="fill: #FCD116; stroke: #8C6400; stroke-width: 2"></circle>'
            '<circle cx="50" cy="50" r="12" style="fill: none; stroke: #E0A800; stroke-width: 1.6; opacity: 0.8"></circle>'
            '<rect width="270" height="180" rx="25" style="fill: none; stroke: currentColor; stroke-width: 10"></rect></svg>')


def _flag_us():
    """Drawn at 2:3 like the Uruguay flag: 270 x 180, the canton 7 of 13 stripes tall and 2/5 wide."""
    sh = 180 / 13
    red = ''.join(f'M0 {2 * k * sh:.2f}H270V{(2 * k + 1) * sh:.2f}H0Z' for k in range(7))
    ch = 7 * sh
    stars = ''
    for row in range(9):
        for col in range(6 if row % 2 == 0 else 5):
            stars += _star(9 * (2 * col + 1 + row % 2), ch / 10 * (row + 1), 4.6)
    return ('<svg class="lsf" viewBox="0 0 270 180" width="27" height="18" aria-hidden="true">'
            '<rect width="270" height="180" style="fill: #FFFFFF"></rect>'
            f'<path d="{red}" style="fill: #B22234"></path>'
            f'<rect width="108" height="{ch:.2f}" style="fill: #3C3B6E"></rect>'
            f'<path d="{stars}" style="fill: #FFFFFF"></path>'
            '<rect width="270" height="180" rx="25" style="fill: none; stroke: currentColor; stroke-width: 10"></rect></svg>')


FLAGS = {'es': _flag_uy(), 'en': _flag_us()}


def switch(lang, alt=None):
    """Plain links, so it works on the script-free policy pages; the boards pass no alt and get '#'."""
    lang = pick(lang)
    alt = alt if isinstance(alt, dict) else {}
    links = []
    for k in LANGS:
        cur = ' aria-current="page"' if k == lang else ''
        links.append(f'<a href="{alt.get(k) or "#"}" hreflang="{k}" lang="{k}" aria-label="{NAME[k]}"{cur}>{FLAGS[k]}<span>{LABEL[k]}</span></a>')
    return f'<span class="lsw" role="group" aria-label="{GROUP[lang]}">' + '<span class="lsd" aria-hidden="true"></span>'.join(links) + '</span>'


CSS = ('.lsw{display:inline-flex;align-items:center;margin-left:8px;padding:0 4px;border-radius:999px;font-weight:600;font-size:.86rem;box-shadow:inset 0 0 0 1.5px rgba(255,244,224,.28)}'
       '.nav .lsw a{display:inline-flex;align-items:center;gap:7px;padding:7px 9px;font-size:.86rem;line-height:1;letter-spacing:.06em;color:rgba(255,244,224,.72);transition:color .2s ease,background .2s ease}'
       '.lsf{display:block;flex:none;height:18px;border-radius:2.5px;clip-path:inset(0 round 2.5px);color:rgba(4,20,40,.38);'
       'opacity:.72;filter:saturate(.8);transition:opacity .2s ease,filter .2s ease}'
       '.lsw a:hover .lsf,.lsw a:focus-visible .lsf,.lsw a[aria-current] .lsf{opacity:1;filter:none}'
       '.nav .lsw a[aria-current]{color:#F2B84B;font-weight:800}'
       '.lsd{width:1px;height:16px;background:rgba(255,244,224,.22)}'
       '.nav a:focus-visible{outline:3px solid #FFD66B;outline-offset:2px}'
       '@media (max-width:720px){.nav{justify-content:center;row-gap:8px}.lsw{margin-left:2px}}')
