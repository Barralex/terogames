"""The games of the site, read from data/games/<slug>.json. One file is one game.

load() returns the games in the order the landing shows them, every field checked and filled in.
It is defensive on purpose: an unknown key is ignored, a missing or wrong-typed field falls back to
its default with a warning, and a file that cannot be read is skipped with a warning. It never
raises on bad data, so one broken file cannot take the other games down with it.

The text fields come back HTML-escaped and ready to be placed in a page. `title` and `desc` are the
raw ones, for site_page.emit(), which escapes them itself. See data/README.md for the fields and
docs/decisions/0008-one-json-file-per-game.md for the why.
"""
import datetime
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DATA = ROOT / 'data' / 'games'
ASSETS = ROOT / 'assets' / 'games'

SLUG = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
IMAGE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]*\.(png|jpe?g|webp)$', re.I)
FOCUS = re.compile(r'^\d{1,3}% \d{1,3}%$')
YT_ID = re.compile(r'^[A-Za-z0-9_-]{11}$')
YT_URL = re.compile(r'^https?://(?:www\.|m\.)?(?:youtu\.be/|youtube(?:-nocookie)?\.com/(?:watch\?(?:[^#\s]*&)?v=|embed/|shorts/))'
                    r'([A-Za-z0-9_-]{11})(?:[?&#/].*)?$')
MONTHS = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']

# The limits of board G0-Campos. A suggestion so nothing overflows: going over only warns.
LIMITS = {'name': 24, 'tagline': 80, 'description': 300, 'scene title': 32, 'scene text': 140, 'closing': 48}
MAX_SCENES = 6
DEFAULT_ORDER = 1000
DEFAULT_STATUS = 'Próximamente'
DEFAULT_FOCUS = '50% 30%'
FICHA = [('genero', 'Género'), ('plataforma', 'Plataforma'), ('idioma', 'Idioma'), ('precio', 'Precio'), ('edad', 'Edad')]
ICONS = ('phone', 'stats', 'ads', 'adult')
SCENES = ('dia', 'tarde', 'noche')   # the stand-in worlds a bottle can hold, as on board W3-Mar


def _say(msg):
    print('warning:', msg)


def _clean(s, where, warn):
    """A string of copy: trimmed, and with no em dash (the site never carries one)."""
    s = s.strip()
    if '\u2014' in s:
        warn(f'{where}: em dash replaced by a comma')
        s = re.sub(r'\s*\u2014\s*', ', ', s)
    return s


def _text(raw, key, where, warn, default='', limit=None):
    """The raw, cleaned text of a field. Not a string, or absent: the default."""
    v = raw.get(key) if isinstance(raw, dict) else None
    if v is None:
        return default
    if not isinstance(v, str):
        warn(f'{where}: "{key}" is not text, ignored')
        return default
    v = _clean(v, f'{where}: "{key}"', warn)
    if not v:
        return default
    if limit and len(v) > limit:
        warn(f'{where}: "{key}" has {len(v)} characters, the board suggests {limit} at most')
    return v


def _image(v, slug, assets, where, warn):
    """The address of a capture under assets/games/<slug>/, or '' for the stand-in art."""
    if v is None or v == '':
        return ''
    if not isinstance(v, str) or not IMAGE.match(v):
        warn(f'{where}: {v!r} is not an image file name, the stand-in art is used')
        return ''
    if not (pathlib.Path(assets) / slug / v).is_file():
        warn(f'{where}: assets/games/{slug}/{v} is not on disk, the stand-in art is used')
        return ''
    return f'/assets/games/{slug}/{v}'


def youtube_id(v):
    """The 11-character id of a YouTube link or id. Anything else: ''."""
    if not isinstance(v, str):
        return ''
    v = v.strip()
    if YT_ID.match(v):
        return v
    m = YT_URL.match(v)
    return m.group(1) if m else ''


def spanish_date(v):
    """'2026-11-27' to '27 de noviembre de 2026'. Anything else: ''."""
    if not isinstance(v, str):
        return ''
    try:
        d = datetime.date.fromisoformat(v.strip())
    except ValueError:
        return ''
    return f'{d.day} de {MONTHS[d.month - 1]} de {d.year}'


def policy_sections(items, where, warn):
    """The sections of a policy, from "privacy.sections": [{"title": ..., "html": ...}, ...].
    Numbered by position. The title is text and is escaped; the html is the game's own markup and
    goes in as it is, either one string or a list of them (a paragraph or a list each)."""
    if items is None:
        return []
    if not isinstance(items, list):
        warn(f'{where}: privacy "sections" is not a list, ignored')
        return []
    out = []
    for k, it in enumerate(items):
        here = f'{where} privacy section {k + 1}'
        if not isinstance(it, dict):
            warn(f'{here}: not an object, skipped')
            continue
        title = _text(it, 'title', here, warn)
        if not title:
            warn(f'{here}: no "title", skipped')
            continue
        body = it.get('html')
        if isinstance(body, list):
            body = '\n'.join(x for x in body if isinstance(x, str))
        if body is None:
            body = ''
        if not isinstance(body, str):
            warn(f'{here}: "html" is not text, left empty')
            body = ''
        out.append((len(out) + 1, html.escape(title), _clean(body, here, warn)))
    return out


def _privacy(raw, name, where, warn):
    """The policy of a game, or None. It exists only when "privacy" brings at least one section."""
    p = raw.get('privacy')
    if p is None:
        return None
    if not isinstance(p, dict):
        warn(f'{where}: "privacy" is not an object, ignored')
        return None
    sections = policy_sections(p.get('sections'), where, warn)
    if not sections:
        warn(f'{where}: "privacy" has no section, no privacy page is built')
        return None
    sub = _text(p, 'subtitle', where + ' privacy', warn, default=f'{name}, juego para Android de Tero Games.')
    updated = ''
    if p.get('updated') is not None:
        day = spanish_date(p.get('updated'))
        if day:
            updated = f'Última actualización: {day}.'
        else:
            warn(f'{where}: privacy "updated" is not a date like 2026-11-27, left out')
    english = p.get('english_url')
    if english in (None, ''):
        english = ''
    elif not isinstance(english, str) or not re.match(r'^(https://|/)[^\s"<>]*$', english):
        warn(f'{where}: privacy "english_url" is not an https or site address, left out')
        english = ''
    summary = []
    items = p.get('summary')
    if items is not None and not isinstance(items, list):
        warn(f'{where}: privacy "summary" is not a list, ignored')
        items = None
    for k, it in enumerate(items or []):
        if isinstance(it, str):
            it = {'text': it}
        if not isinstance(it, dict):
            warn(f'{where}: privacy summary item {k + 1} is not an object, skipped')
            continue
        t = _text(it, 'text', f'{where} privacy summary {k + 1}', warn)
        if not t:
            continue
        icon = it.get('icon')
        summary.append((icon if icon in ICONS else '', html.escape(t)))
    return {'subtitle': html.escape(sub), 'desc': sub, 'updated': updated, 'english_url': html.escape(english),
            'summary': summary, 'sections': sections}


def normalize(slug, raw, assets=ASSETS, warn=_say):
    """One game, checked. raw is what the JSON file holds: everything about the game is in it."""
    where = slug
    if not isinstance(raw, dict):
        warn(f'{where}: the file does not hold an object, defaults are used')
        raw = {}

    order = raw.get('order')
    if order is None:
        order = DEFAULT_ORDER
    elif isinstance(order, bool) or not isinstance(order, int):
        warn(f'{where}: "order" is not a whole number, the game goes last')
        order = DEFAULT_ORDER
    page = raw.get('page')
    if page is None:
        page = True
    elif not isinstance(page, bool):
        warn(f'{where}: "page" is not true or false, taken as true')
        page = True

    name = _text(raw, 'name', where, warn, default=slug, limit=LIMITS['name'])
    status = _text(raw, 'status', where, warn, default=DEFAULT_STATUS)
    genre = _text(raw, 'genre', where, warn)
    tagline = _text(raw, 'tagline', where, warn, limit=LIMITS['tagline'])
    bottle_line = _text(raw, 'bottle_line', where, warn, default=genre)
    closing = _text(raw, 'closing', where, warn, default=name, limit=LIMITS['closing'])

    play = raw.get('play_url')
    if play in (None, ''):
        play = ''
    elif not isinstance(play, str) or not re.match(r'^https://play\.google\.com/[^\s"<>]+$', play.strip()):
        warn(f'{where}: "play_url" is not a Google Play address, ignored')
        play = ''
    else:
        play = play.strip()

    b = raw.get('bottle')
    if b is not None and not isinstance(b, dict):
        warn(f'{where}: "bottle" is not an object, ignored')
    if not isinstance(b, dict):
        b = {}
    focus = b.get('focus')
    if focus is None:
        focus = DEFAULT_FOCUS
    elif not isinstance(focus, str) or not FOCUS.match(focus):
        warn(f'{where}: bottle "focus" is not like "50% 30%", the default is used')
        focus = DEFAULT_FOCUS
    scene = b.get('scene')
    if scene in (None, ''):
        scene = ''
    elif not isinstance(scene, str) or scene.strip().lower() not in SCENES:
        warn(f'{where}: bottle "scene" is not one of {", ".join(SCENES)}, the landing picks one')
        scene = ''
    else:
        scene = scene.strip().lower()
    bottle = {'img': _image(b.get('capture'), slug, assets, f'{where} bottle', warn), 'focus': focus, 'scene': scene}

    caps = raw.get('captures')
    if caps is not None and not isinstance(caps, list):
        warn(f'{where}: "captures" is not a list, ignored')
        caps = None
    caps = list(caps or [])[:3]
    captures = [_image(caps[k] if k < len(caps) else '', slug, assets, f'{where} capture {k + 1}', warn) for k in range(3)]

    paras = raw.get('description')
    if isinstance(paras, str):
        paras = [paras]
    if paras is not None and not isinstance(paras, list):
        warn(f'{where}: "description" is not a list of paragraphs, ignored')
        paras = None
    description = []
    for k, p in enumerate(paras or []):
        t = _text({'p': p}, 'p', f'{where} description {k + 1}', warn, limit=LIMITS['description'])
        if t:
            description.append(html.escape(t))

    fic = raw.get('ficha')
    if fic is not None and not isinstance(fic, dict):
        warn(f'{where}: "ficha" is not an object, ignored')
    if not isinstance(fic, dict):
        fic = {}
    ficha = []
    for key, label in FICHA:
        v = _text(fic, key, f'{where} ficha', warn, default=genre if key == 'genero' else '')
        if v:
            ficha.append((label, html.escape(v)))

    items = raw.get('scenes')
    if items is not None and not isinstance(items, list):
        warn(f'{where}: "scenes" is not a list, ignored')
        items = None
    scenes = []
    for k, it in enumerate(items or []):
        if not isinstance(it, dict):
            warn(f'{where}: scene {k + 1} is not an object, skipped')
            continue
        t = _text(it, 'title', f'{where} scene {k + 1}', warn, limit=LIMITS['scene title'])
        x = _text(it, 'text', f'{where} scene {k + 1}', warn, limit=LIMITS['scene text'])
        img = _image(it.get('capture'), slug, assets, f'{where} scene {k + 1}', warn)
        if not (t or x or img):
            continue
        scenes.append({'title': html.escape(t), 'text': html.escape(x), 'img': img})
    if len(scenes) > MAX_SCENES:
        warn(f'{where}: {len(scenes)} scenes, only the first {MAX_SCENES} are shown')
        scenes = scenes[:MAX_SCENES]

    tr = raw.get('trailer')
    if isinstance(tr, str):
        tr = {'youtube': tr}
    if tr is not None and not isinstance(tr, dict):
        warn(f'{where}: "trailer" is not an object, ignored')
    trailer = None
    if isinstance(tr, dict) and tr.get('youtube') not in (None, ''):
        yid = youtube_id(tr.get('youtube'))
        if yid:
            trailer = {'id': yid, 'img': _image(tr.get('cover'), slug, assets, f'{where} trailer cover', warn)}
        else:
            warn(f'{where}: trailer "youtube" is not a YouTube link or id, no trailer is shown')

    return {
        'slug': slug, 'order': order, 'page': page,
        'name': html.escape(name), 'status': html.escape(status), 'genre': html.escape(genre),
        'tagline': html.escape(tagline), 'bottle_line': html.escape(bottle_line), 'closing': html.escape(closing),
        'title': name, 'desc': tagline,
        'play_url': html.escape(play), 'bottle': bottle, 'captures': captures, 'description': description,
        'ficha': ficha, 'scenes': scenes, 'trailer': trailer,
        'privacy': _privacy(raw, name, where, warn) if page else None,
    }


def load(data=DATA, assets=ASSETS, warn=_say):
    """Every game under data, sorted by "order" and then by slug."""
    data = pathlib.Path(data)
    games = []
    if not data.is_dir():
        return games
    for path in sorted(data.glob('*.json')):
        slug = path.stem
        if not SLUG.match(slug):
            warn(f'{path.name}: the file name is not a slug (lowercase letters, digits and hyphens), skipped')
            continue
        try:
            raw = json.loads(path.read_text(encoding='utf-8-sig'))
        except (OSError, ValueError) as e:
            warn(f'{path.name}: cannot be read as JSON ({e}), skipped')
            continue
        games.append(normalize(slug, raw, assets, warn))
    games.sort(key=lambda g: (g['order'], g['slug']))
    return games


def route(game):
    return f'/juegos/{game["slug"]}/'


def privacy_route(game):
    return f'/juegos/{game["slug"]}/privacidad/'
