"""schema.org JSON-LD for the site pages, so a search for the studio or its games lands here (MADR 0012). Never on the boards."""
import json

import lang as LG

BASE = 'https://terogames.dev'
ORG_ID = BASE + '/#org'
LOGO = '/assets/img/logo.png'
LOGO_SIZE = 512
EMAIL = 'hello@terogames.dev'
NAMES = ['terogames', 'Tero Games Uruguay']
ORG_DESC = {'es': 'Estudio independiente de Uruguay que hace a mano juegos de ingenio con historias para Android.',
            'en': 'An independent studio from Uruguay that handcrafts puzzle games with stories for Android.'}
TRAILER = {'es': '{name}: tráiler', 'en': '{name}: trailer'}


def website_id(lang):
    return BASE + LG.home(lang) + '#website'


def org(lang):
    uy = {'@type': 'PostalAddress', 'addressCountry': 'UY'}
    return {'@type': 'Organization', '@id': ORG_ID, 'name': 'Tero Games', 'alternateName': NAMES, 'url': BASE + '/',
            'logo': {'@type': 'ImageObject', 'url': BASE + LOGO, 'width': LOGO_SIZE, 'height': LOGO_SIZE},
            'email': EMAIL, 'description': ORG_DESC[LG.pick(lang)], 'address': uy,
            'foundingLocation': {'@type': 'Place', 'name': 'Uruguay', 'address': uy}}


def landing(lang):
    lang = LG.pick(lang)
    site = {'@type': 'WebSite', '@id': website_id(lang), 'name': 'Tero Games', 'alternateName': NAMES,
            'url': BASE + LG.home(lang), 'inLanguage': LG.HTML_LANG[lang], 'publisher': {'@id': ORG_ID}}
    return {'@context': 'https://schema.org', '@graph': [site, org(lang)]}


def _abs(path):
    return BASE + path if isinstance(path, str) and path.startswith('/') else ''


def video(facts, lang):
    """Google needs an upload date for a VideoObject; without one the trailer is left out, never guessed."""
    tr = facts.get('trailer')
    if not tr or not tr.get('id') or not tr.get('uploaded'):
        return None
    yid = tr['id']
    return {'@type': 'VideoObject', 'name': TRAILER[lang].format(name=facts['name']),
            'description': facts.get('tagline') or facts.get('description') or facts['name'],
            'thumbnailUrl': _abs(tr.get('img')) or f'https://i.ytimg.com/vi/{yid}/hqdefault.jpg',
            'uploadDate': tr['uploaded'], 'embedUrl': f'https://www.youtube-nocookie.com/embed/{yid}',
            'url': f'https://www.youtube.com/watch?v={yid}'}


def game(facts, route, lang):
    """facts is games.normalize()['facts']: plain text, not escaped."""
    lang = LG.pick(lang)
    url = BASE + route
    g = {'@type': ['VideoGame', 'MobileApplication'], '@id': url + '#game', 'name': facts['name']}
    if facts.get('alternate_names'):
        g['alternateName'] = facts['alternate_names']
    g['url'] = url
    if facts.get('description'):
        g['description'] = facts['description']
    if facts.get('genre'):
        g['genre'] = facts['genre']
    if facts.get('platform'):
        g['gamePlatform'] = facts['platform']
    if facts.get('android'):
        g['operatingSystem'] = 'Android'
    g['applicationCategory'] = 'GameApplication'
    if facts.get('languages'):
        g['inLanguage'] = facts['languages']
    if _abs(facts.get('image')):
        g['image'] = _abs(facts['image'])
    g['author'] = g['publisher'] = {'@id': ORG_ID}
    if facts.get('free'):
        g['offers'] = {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}
    if facts.get('published') and facts.get('play_url'):
        g['installUrl'] = facts['play_url']
        g['sameAs'] = [facts['play_url']]
    v = video(facts, lang)
    if v:
        g['trailer'] = v
    page = {'@type': 'WebPage', '@id': url, 'url': url, 'name': facts.get('title') or f'{facts["name"]} · Tero Games', 'inLanguage': LG.HTML_LANG[lang],
            'isPartOf': {'@id': website_id(lang)}, 'mainEntity': {'@id': g['@id']}}
    return {'@context': 'https://schema.org', '@graph': [page, g, org(lang)]}


def dumps(data):
    """Escaped so no value can close the script tag or open a comment."""
    s = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    return s.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')


def script(data):
    return f'\n<script type="application/ld+json">{dumps(data)}</script>' if data else ''
