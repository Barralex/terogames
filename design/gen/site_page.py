"""The second emitter: writes the real site pages from the same CSS and body the boards are made of.

pg.page() wraps a board for the canvas runtime; emit() wraps the very same css and body as a plain
page for GitHub Pages. Nothing is redrawn and nothing is added: the holes the canvas runtime fills
are resolved here, and that is the whole difference. See
docs/decisions/0002-build-the-site-from-the-design-generators.md.

  {{ rootCls }}              dropped. Reduced motion pauses the motion through a media query instead
  {{ live }}, {{ cK }}, ...  the carousel: data attributes that assets/js/carousel.js reads
  onClick="{{ x }}" ...      the same, the script adds the listeners
  W3-Mar.dc.html             "/" (HOME). The other addresses are passed to the generators as they are
  /_blob/<id>                files under assets/ (BLOBS)
  Google Fonts               assets/fonts/fonts.css (docs/decisions/0004-serve-the-fonts-from-the-site.md)

sitegen.py calls emit() once per page: the landing, and a page and a policy for every game under
data/games/. `python design/gen/build.py` rebuilds the canvas mirror and the site together.
"""
import datetime
import os
import pathlib
import re
import struct
import subprocess
import pg

ROOT = pg.HERE.parent.parent
BASE = 'https://terogames.dev'
HOME = {'W3-Mar.dc.html': '/'}   # the addresses of the games come from data/games/ (games.route)
BLOBS = {'9d471dd2493bf8aef5cc5e16e3563016': '/assets/img/grain.png'}
OG_IMAGE = '/assets/img/og.png'      # docs/decisions/0006-link-preview-and-favicon.md
FAVICON = '/assets/img/favicon.svg'
FONTS = '/assets/fonts/fonts.css'
CAROUSEL = '/assets/js/carousel.js'

CHROMES = [os.environ.get('CHROME', ''),
           r'C:\Program Files\Google\Chrome\Application\chrome.exe',
           r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
           '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
           '/usr/bin/google-chrome', '/usr/bin/chromium']

# What .paused does on the canvas (pg.MOTION_CSS), driven by the system setting instead of a class.
STILL = ('@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-play-state:paused !important}'
         '.rv{animation:none !important}}')
# A link never jumps: one to a section glides there, one to another page cross-fades where the
# browser can. Neither under reduced motion. CSS only, so the policy pages get it with no script.
GLIDE = '@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}@view-transition{navigation:auto}}'
# The years SITE_YEAR may ask for. The line never says a year before the boards' one.
YEARS = range(pg.YEAR, 2101)


def site_year(env=None, now=None, warn=lambda m: print('warning:', m)):
    """The year of the footer line: the build machine's clock in UTC, never the visitor's, so the
    site carries the year it was built in (the deploy also rebuilds it every January 1). SITE_YEAR
    fixes it, for tests and reproducible builds: four ASCII digits in YEARS, otherwise ignored with
    a warning. A clock behind the boards' year gives the boards' year."""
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


def stamp_year(body, year):
    """The board's footer line with the year of the build. A body without that line is left as it is."""
    return body.replace(pg.COPYRIGHT, pg.copyright(year))



def file_of(route):
    return route.strip('/') + '/index.html' if route != '/' else 'index.html'


def links(html):
    for board, route in HOME.items():
        html = html.replace(f'href="{board}"', f'href="{route}"')
    for blob, path in BLOBS.items():
        html = html.replace(f'/_blob/{blob}', path)
    return html


def unhole(body, carousel):
    """Resolves every {{ hole }} of the board. Fails on a hole it does not know."""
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


def emit(route, title, desc, css, body, carousel=None, script=False, root=ROOT, year=None):
    """Writes the page that lives at route ("/", "/juegos/<slug>/", ...) under root.

    carousel: the milliseconds between steps, if the page has one. script: load assets/js/carousel.js
    even without a carousel (a trailer needs it). year: the one the footer line says (site_year() if
    not given). Returns True when the file on disk changed."""
    url = BASE + route
    body = stamp_year(body, site_year() if year is None else year)
    t, d = esc(title), esc(desc)
    script = f'\n<script src="{CAROUSEL}" defer></script>' if carousel or script else ''
    html = f'''<!doctype html>
<html lang="es-UY">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="icon" href="{FAVICON}" type="image/svg+xml">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="es" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_UY">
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
<meta name="twitter:image" content="{BASE}{OG_IMAGE}">
<link rel="stylesheet" href="{FONTS}">{script}
<style>
{links(css)}
{STILL}
{GLIDE}
</style>
</head>
<body>
{unhole(links(body), carousel)}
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
    """Copies a PNG dropping the caBX chunk the file transfer added (design/README.md). Pixels untouched."""
    data = src.read_bytes()
    out, i = bytearray(data[:8]), 8
    while i < len(data):
        n, kind = struct.unpack('>I4s', data[i:i + 8])
        if kind != b'caBX':
            out += data[i:i + 12 + n]
        i += 12 + n
    dst.write_bytes(bytes(out))


def render_og(dst):
    """Draws the 1200 x 630 link preview from C0-Logo's vertical splash lockup."""
    import logo as L
    browser = next((c for c in CHROMES if c and os.path.exists(c)), None)
    if not browser:
        raise RuntimeError('Chrome or Edge is needed to render og.png')
    splash = 'radial-gradient(circle at 50% 44%, #3A2A34 0%, #231A26 55%, #17111A 100%)'
    fonts_uri = (ROOT / FONTS.lstrip('/')).as_uri()
    shots = pg.HERE.parent / 'canvas' / 'shots'
    shots.mkdir(exist_ok=True)
    tmp = shots / '_og.html'
    tmp.write_text(f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<link rel="stylesheet" href="{fonts_uri}">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
{L.CSS}
.lgeye,.lgch{{animation:none}}
</style></head>
<body>
<div style="position:relative;width:1200px;height:630px;background:{splash};display:flex;align-items:center;justify-content:center">
<span style="position:absolute;left:50%;top:43%;width:480px;height:480px;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(closest-side,rgba(242,184,75,0.3),transparent)"></span>
<span style="position:relative;display:inline-flex;flex-direction:column;align-items:center;gap:28px">{L.mark("og", width=310)}{L.word("68px")}</span>
</div>
</body></html>
''', encoding='utf-8', newline='\n')
    try:
        subprocess.run([browser, '--headless', '--hide-scrollbars', '--no-sandbox', '--force-device-scale-factor=1',
                        '--window-size=1200,630', '--virtual-time-budget=2000',
                        '--screenshot=' + str(dst), tmp.as_uri()], check=True, capture_output=True)
    finally:
        tmp.unlink(missing_ok=True)


def assets():
    """Writes the files under assets/img/ derived from the canvas: grain, favicon and link preview."""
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
    print('ok assets/img')


if __name__ == '__main__':
    assets()
