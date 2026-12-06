"""The two languages of the site: their addresses and the ES · EN switch of the header (MADR 0011)."""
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


def switch(lang, alt=None):
    """Plain links, so it works on the script-free policy pages; the boards pass no alt and get '#'."""
    lang = pick(lang)
    alt = alt if isinstance(alt, dict) else {}
    links = []
    for k in LANGS:
        cur = ' aria-current="page"' if k == lang else ''
        links.append(f'<a href="{alt.get(k) or "#"}" hreflang="{k}" lang="{k}" aria-label="{NAME[k]}"{cur}>{LABEL[k]}</a>')
    return f'<span class="lsw" role="group" aria-label="{GROUP[lang]}">' + '<span aria-hidden="true">·</span>'.join(links) + '</span>'


CSS = ('.lsw{display:inline-flex;align-items:center;margin-left:8px;padding:0 3px;border-radius:999px;color:rgba(255,244,224,.5);font-weight:600;font-size:.86rem;box-shadow:inset 0 0 0 1.5px rgba(255,244,224,.28)}'
       '.nav .lsw a{padding:7px 8px;font-size:.86rem;letter-spacing:.06em;color:rgba(255,244,224,.8)}'
       '.nav .lsw a[aria-current]{color:#F2B84B;font-weight:800}'
       '.nav a:focus-visible{outline:3px solid #FFD66B;outline-offset:2px}'
       '@media (max-width:720px){.nav{justify-content:center}.lsw{margin-left:2px}}')
