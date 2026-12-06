"""Wraps the boards' css and body as plain site pages (MADR 0002): only the canvas holes change."""
import datetime
import os
import pathlib
import re
import struct
import subprocess
import pg
import lang as LG
import ld as LD

ROOT = pg.HERE.parent.parent
BASE = LD.BASE
HOME = {'W3-Mar.dc.html': LG.HOME}   # the board's link home, per language; game addresses come from games.route()
BLOBS = {'9d471dd2493bf8aef5cc5e16e3563016': '/assets/img/grain.png'}
OG_IMAGE = '/assets/img/og.png'
FAVICON = '/assets/img/favicon.svg'
FONTS = '/assets/fonts/fonts.css'
CAROUSEL = '/assets/js/carousel.js'

CHROMES = [os.environ.get('CHROME', ''),
           r'C:\Program Files\Google\Chrome\Application\chrome.exe',
           r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
           '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
           '/usr/bin/google-chrome', '/usr/bin/chromium']

# The canvas .paused class, driven by the system setting.
STILL = ('@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-play-state:paused !important}'
         '.rv{animation:none !important}}')
# CSS only, so the policy pages get it with no script.
GLIDE = '@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}@view-transition{navigation:auto}}'
YEARS = range(pg.YEAR, 2101)


def site_year(env=None, now=None, warn=lambda m: print('warning:', m)):
    """The build clock in UTC, never the visitor's; SITE_YEAR overrides it for reproducible builds."""
    env = os.environ if env is None else env
    clock = max((now or datetime.datetime.now(datetime.timezone.utc)).year, pg.YEAR)
    raw = env.get('SITE_YEAR')
    if raw is None or not str(raw).strip():
        return clock
    raw = str(raw).strip()
    if re.fullmatch(r'[0-9]{4}', raw) and int(raw) in YEARS:
        return int(raw)
    warn(f'SITE_YEAR={raw!r} is not a year from {YEARS.start} to {YEARS.stop - 1}, ignored: the clock says {clock}')
    return clock


def stamp_year(body, year, lang='es'):
    return body.replace(pg.copyright(pg.YEAR, lang), pg.copyright(year, lang))



def file_of(route):
    return route.strip('/') + '/index.html' if route != '/' else 'index.html'


def links(html, lang='es'):
    for board, route in HOME.items():
        html = html.replace(f'href="{board}"', f'href="{route[LG.pick(lang)]}"')
    for blob, path in BLOBS.items():
        html = html.replace(f'/_blob/{blob}', path)
    return html


def unhole(body, carousel):
    body = re.sub(r'\s*class="\{\{ rootCls \}\}"', '', body)
    if carousel:
        body = re.sub(r'class="(\w+) \{\{ live \}\}"', rf'class="\1" data-car="{carousel}"', body)
        body = re.sub(r' on(?:MouseEnter|MouseLeave|TouchStart|TouchEnd)="\{\{ \w+ \}\}"', '', body)
        body = re.sub(r'class="cdot \{\{ d0 \}\}"', 'class="cdot on" data-dot="0"', body)
        body = re.sub(r'class="cdot \{\{ d(\d+) \}\}"', r'class="cdot" data-dot="\1"', body)
        body = re.sub(r'class="([^"{]+) \{\{ c(\d+) \}\}"', r'class="\1" data-ci="\2"', body)
        body = re.sub(r'onClick="\{\{ go(\d+) \}\}"', r'data-go="\1"', body)
        body = body.replace('onClick="{{ prev }}"', 'data-step="-1"').replace('onClick="{{ next }}"', 'data-step="1"')
    for left in ('{{', 'onClick', 'onMouse', 'onTouch', '<sc-if', '/_blob/', '.dc.html'):
        assert left not in body, f'unresolved {left!r} in the page body'
    return body


def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


def emit(route, title, desc, css, body, carousel=None, script=False, root=ROOT, year=None, lang='es', alt=None, data=None):
    """Returns True when the file on disk changed. alt maps every language to this page in it, for hreflang; data is the JSON-LD."""
    lang = LG.pick(lang)
    url = BASE + route
    alt = {k: v for k, v in (alt or {}).items() if k in LG.LANGS and v} or {lang: route}
    alt[lang] = route
    body = stamp_year(body, site_year() if year is None else year, lang)
    t, d = esc(title), esc(desc)
    hreflang = ''.join(f'\n<link rel="alternate" hreflang="{k}" href="{BASE + alt[k]}">' for k in LG.LANGS if k in alt)
    xdefault = BASE + alt.get(LG.DEFAULT, route)
    locales = ''.join(f'\n<meta property="og:locale:alternate" content="{LG.OG_LOCALE[k]}">' for k in LG.LANGS if k in alt and k != lang)
    script = f'\n<script src="{CAROUSEL}" defer></script>' if carousel or script else ''
    html = f'''<!doctype html>
<html lang="{LG.HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="icon" href="{FAVICON}" type="image/svg+xml">
<link rel="canonical" href="{url}">{hreflang}
<link rel="alternate" hreflang="x-default" href="{xdefault}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{LG.OG_LOCALE[lang]}">{locales}
<meta property="og:site_name" content="Tero Games">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{BASE}{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{BASE}{OG_IMAGE}">{LD.script(data)}
<link rel="stylesheet" href="{FONTS}">{script}
<style>
{links(css, lang)}
{STILL}
{GLIDE}
</style>
</head>
<body>
{unhole(links(body, lang), carousel)}
</body>
</html>
'''
    assert '/>' not in html, 'self-closing tag'
    assert '\u2014' not in html, 'em dash'
    out = pathlib.Path(root) / file_of(route)
    data = html.encode('utf-8')
    changed = not out.is_file() or out.read_bytes() != data
    if changed:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    print('ok', file_of(route), len(html))
    return changed


def png_without_provenance(src, dst):
    """Drops the caBX chunk the canvas upload adds."""
    data = src.read_bytes()
    out, i = bytearray(data[:8]), 8
    while i < len(data):
        n, kind = struct.unpack('>I4s', data[i:i + 8])
        if kind != b'caBX':
            out += data[i:i + 12 + n]
        i += 12 + n
    dst.write_bytes(bytes(out))


SPLASH = 'radial-gradient(circle at 50% 44%, #3A2A34 0%, #231A26 55%, #17111A 100%)'


def splash(dst, w, h, glow, mark_w, word, gap):
    """The C0-Logo splash lockup, shot by headless Chrome or Edge with the site's own fonts."""
    import logo as L
    browser = next((c for c in CHROMES if c and os.path.exists(c)), None)
    if not browser:
        raise RuntimeError(f'Chrome or Edge is needed to render {dst.name}')
    fonts_uri = (ROOT / FONTS.lstrip('/')).as_uri()
    shots = pg.HERE.parent / 'canvas' / 'shots'
    shots.mkdir(exist_ok=True)
    tmp = shots / '_splash.html'
    tmp.write_text(f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<link rel="stylesheet" href="{fonts_uri}">
<style>
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden}}
{L.CSS}
.lgeye,.lgch{{animation:none}}
</style></head>
<body>
<div style="position:relative;width:{w}px;height:{h}px;background:{SPLASH};display:flex;align-items:center;justify-content:center">
<span style="position:absolute;left:50%;top:43%;width:{glow}px;height:{glow}px;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(closest-side,rgba(242,184,75,0.3),transparent)"></span>
<span style="position:relative;display:inline-flex;flex-direction:column;align-items:center;gap:{gap}px">{L.mark("og", width=mark_w)}{L.word(word)}</span>
</div>
</body></html>
''', encoding='utf-8', newline='\n')
    try:
        subprocess.run([browser, '--headless', '--hide-scrollbars', '--no-sandbox', '--force-device-scale-factor=1',
                        f'--window-size={w},{h}', '--virtual-time-budget=2000',
                        '--screenshot=' + str(dst), tmp.as_uri()], check=True, capture_output=True)
    finally:
        tmp.unlink(missing_ok=True)


def render_og(dst):
    splash(dst, 1200, 630, 480, 310, '68px', 28)


def render_logo(dst):
    """Square, for the Organization logo of the JSON-LD (Google asks for 112 px or more)."""
    splash(dst, LD.LOGO_SIZE, LD.LOGO_SIZE, 440, 270, '60px', 24)


def assets():
    import logo as L
    img = ROOT / 'assets' / 'img'
    img.mkdir(parents=True, exist_ok=True)
    for blob, path in BLOBS.items():
        png_without_provenance(next((pg.HERE.parent / 'canvas' / '_blob').glob(blob + '.*')), ROOT / path.lstrip('/'))
    svg = L.head('fav', size=64).replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    (ROOT / FAVICON.lstrip('/')).write_text(svg + '\n', encoding='utf-8', newline='\n')
    og = ROOT / OG_IMAGE.lstrip('/')
    if not og.exists():
        render_og(og)
    logo = ROOT / LD.LOGO.lstrip('/')
    if not logo.exists():
        render_logo(logo)
    print('ok assets/img')


if __name__ == '__main__':
    assets()
