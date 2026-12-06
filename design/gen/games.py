"""Reads data/games/<slug>.json. Never raises on bad data, so one broken file cannot take the others down."""
import datetime
import html
import json
import pathlib
import re

import lang as LG

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
DATA = ROOT / 'data' / 'games'
ASSETS = ROOT / 'assets' / 'games'

SLUG = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
IMAGE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]*\.(png|jpe?g|webp)$', re.I)
FOCUS = re.compile(r'^\d{1,3}% \d{1,3}%$')
YT_ID = re.compile(r'^[A-Za-z0-9_-]{11}$')
YT_URL = re.compile(r'^https?://(?:www\.|m\.)?(?:youtu\.be/|youtube(?:-nocookie)?\.com/(?:watch\?(?:[^#\s]*&)?v=|embed/|shorts/))'
                    r'([A-Za-z0-9_-]{11})(?:[?&#/].*)?$')
MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
MONTHS = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']

# From board G0-Campos. Going over only warns.
LIMITS = {'name': 24, 'tagline': 80, 'description': 300, 'scene title': 32, 'scene text': 140, 'closing': 48,
          'seo_title': 60, 'seo_description': 160}
MAX_SCENES = 6
DEFAULT_ORDER = 1000
DEFAULT_STATUS = 'Próximamente'
DEFAULT_STATUS_EN = 'Coming soon'
# The statuses data/README.md suggests read the same in English without an "en" line.
STATUS_EN = {'Publicado': 'Out now', 'Próximamente': 'Coming soon', 'En desarrollo': 'In development', 'En el taller': 'In the workshop'}
DEFAULT_FOCUS = '50% 30%'
FICHA = [('genero', 'Género'), ('plataforma', 'Plataforma'), ('idioma', 'Idioma'), ('precio', 'Precio'), ('edad', 'Edad')]
FICHA_EN = dict(zip([k for k, _ in FICHA], ('Genre', 'Platform', 'Language', 'Price', 'Age')))
TRANSLATED = ('name', 'status', 'genre', 'bottle_line', 'tagline', 'closing', 'seo_title', 'seo_description')
ICONS = ('phone', 'stats', 'ads', 'adult')
SCENES = ('dia', 'tarde', 'noche')
PUBLISHED = 'publicado'
FREE = re.compile(r'^\s*(gratis|gratuito|gratuita|free)\b', re.I)
# The language names a ficha may use, read from its Spanish line.
LANG_CODES = {'español': 'es', 'castellano': 'es', 'spanish': 'es', 'inglés': 'en', 'ingles': 'en', 'english': 'en',
              'portugués': 'pt', 'portugues': 'pt', 'portuguese': 'pt'}
MAX_NAMES = 5


def _say(msg):
    print('warning:', msg)


def _clean(s, where, warn):
    s = s.strip()
    if '\u2014' in s:
        warn(f'{where}: em dash replaced by a comma')
        s = re.sub(r'\s*\u2014\s*', ', ', s)
    return s


def _text(raw, key, where, warn, default='', limit=None):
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
    """'' means the stand-in art."""
    if v is None or v == '':
        return ''
    if not isinstance(v, str) or not IMAGE.match(v):
        warn(f'{where}: {v!r} is not an image file name, the stand-in art is used')
        return ''
    if not (pathlib.Path(assets) / slug / v).is_file():
        warn(f'{where}: assets/games/{slug}/{v} is not on disk, the stand-in art is used')
        return ''
    return f'/assets/games/{slug}/{v}'


def _compare(v, slug, assets, where, warn):
    """Both pictures or none: half a comparison falls back to the scene's capture."""
    if v is None:
        return None
    if not isinstance(v, dict):
        warn(f'{where}: "compare" is not an object, ignored')
        return None
    pair = {side: _image(v.get(side), slug, assets, f'{where} compare {side}', warn) for side in ('before', 'after')}
    if not (pair['before'] and pair['after']):
        warn(f'{where}: "compare" needs a "before" and an "after" capture, the scene shows its capture instead')
        return None
    return pair


def youtube_id(v):
    if not isinstance(v, str):
        return ''
    v = v.strip()
    if YT_ID.match(v):
        return v
    m = YT_URL.match(v)
    return m.group(1) if m else ''


def spanish_date(v, lang='es'):
    if not isinstance(v, str):
        return ''
    try:
        d = datetime.date.fromisoformat(v.strip())
    except ValueError:
        return ''
    if lang == 'en':
        return f'{MONTHS_EN[d.month - 1]} {d.day}, {d.year}'
    return f'{d.day} de {MONTHS[d.month - 1]} de {d.year}'


def _filled(v):
    return isinstance(v, str) and bool(v.strip())


def _pick(es, other, where, key, warn):
    """The translation when it is text; else the Spanish, with a warning when there was Spanish to show."""
    if _filled(other):
        return other
    if other is not None and not isinstance(other, str):
        warn(f'{where}: "{key}" is not text, the Spanish one is used')
    elif _filled(es):
        warn(f'{where}: no "{key}", the Spanish one is used')
    return es


def translated(raw, lang, slug, warn=_say):
    """raw seen in lang: its block over the Spanish, field by field, never adding or dropping a part of the page."""
    if lang == LG.DEFAULT or not isinstance(raw, dict):
        return raw
    where = f'{slug} [{lang}]'
    block = raw.get(lang)
    if not isinstance(block, dict):
        warn(f'{slug}: {"no" if block is None else "a broken"} "{lang}" block, the {lang} pages use the Spanish copy')
        block = None
    say = warn if block is not None else (lambda m: None)
    block = block or {}
    out = {k: v for k, v in raw.items() if k not in LG.LANGS}
    if block.get('alternate_names') is not None:
        out['alternate_names'] = block['alternate_names']   # names rarely change with the language, so no warning

    for key in TRANSLATED:
        es, other = raw.get(key), block.get(key)
        if key == 'status' and other is None and (es is None or (isinstance(es, str) and es.strip() in STATUS_EN)):
            out[key] = STATUS_EN[es.strip()] if es is not None else DEFAULT_STATUS_EN
        elif _filled(es):
            out[key] = _pick(es, other, where, key, say)
        elif other is not None and key in ('name', 'status', 'closing'):
            out[key] = other   # always on the page, so the translation adds nothing
        elif other is not None:
            say(f'{where}: "{key}" has no Spanish to go with it, left out')

    es, en = raw.get('description'), block.get('description')
    es = [es] if isinstance(es, str) else es
    en = [en] if isinstance(en, str) else en
    if isinstance(es, list):
        en = en if isinstance(en, list) else ([] if en is None else say(f'{where}: "description" is not a list, the Spanish one is used') or [])
        out['description'] = [_pick(p, en[k] if k < len(en) else None, where, f'description {k + 1}', say) if _filled(p) else p
                              for k, p in enumerate(es)]
        if len(en) > len(es):
            say(f'{where}: {len(en) - len(es)} description paragraph(s) more than the Spanish, left out')

    es, en = raw.get('ficha'), block.get('ficha')
    if isinstance(es, dict):
        en = en if isinstance(en, dict) else {}
        out['ficha'] = {k: (_pick(v, en.get(k), where, f'ficha {k}', say) if _filled(v) else v) for k, v in es.items()}

    es, en = raw.get('scenes'), block.get('scenes')
    if isinstance(es, list):
        en = en if isinstance(en, list) else []
        scenes = []
        for k, sc in enumerate(es):
            if not isinstance(sc, dict):
                scenes.append(sc)
                continue
            other = en[k] if k < len(en) and isinstance(en[k], dict) else {}
            sc = dict(sc)
            for key in ('title', 'text'):
                if _filled(sc.get(key)):
                    sc[key] = _pick(sc[key], other.get(key), where, f'scene {k + 1} {key}', say)
            scenes.append(sc)
        out['scenes'] = scenes
        if len(en) > len(es):
            say(f'{where}: {len(en) - len(es)} scene(s) more than the Spanish, left out')

    es, en = raw.get('privacy'), block.get('privacy')
    if isinstance(es, dict):
        en = en if isinstance(en, dict) else {}
        pv = {'updated': es.get('updated')}
        if en.get('subtitle') is not None:
            pv['subtitle'] = en.get('subtitle')
        items, others = es.get('summary'), en.get('summary')
        if isinstance(items, list):
            others = others if isinstance(others, list) else []
            pv['summary'] = []
            for k, it in enumerate(items):
                it = {'text': it} if isinstance(it, str) else it
                if not isinstance(it, dict):
                    pv['summary'].append(it)
                    continue
                o = others[k] if k < len(others) else None
                o = o.get('text') if isinstance(o, dict) else o
                pv['summary'].append(dict(it, text=_pick(it.get('text'), o, where, f'privacy summary {k + 1}', say) if _filled(it.get('text')) else it.get('text')))
        else:
            pv['summary'] = items
        secs = en.get('sections')
        if isinstance(secs, list) and secs:
            pv['sections'] = secs
            if isinstance(es.get('sections'), list) and len(secs) != len(es['sections']):
                say(f'{where}: the policy has {len(secs)} section(s) and the Spanish {len(es["sections"])}')
        else:
            if es.get('sections'):
                say(f'{where}: no privacy "sections", the Spanish policy is shown')
            pv['sections'] = es.get('sections')
            pv['_fallback'] = True
        out['privacy'] = pv
    return out


def policy_sections(items, where, warn):
    """The html is the game's own markup and goes in unescaped."""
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


def _privacy(raw, name, where, warn, lang='es'):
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
    en = lang == 'en'
    sub = _text(p, 'subtitle', where + ' privacy', warn, default=f'{name}, an Android game by Tero Games.' if en else f'{name}, juego para Android de Tero Games.')
    updated = ''
    if p.get('updated') is not None:
        day = spanish_date(p.get('updated'), lang)
        if day:
            updated = f'Last updated: {day}.' if en else f'Última actualización: {day}.'
        else:
            warn(f'{where}: privacy "updated" is not a date like 2026-11-27, left out')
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
    return {'subtitle': html.escape(sub), 'desc': sub, 'updated': updated, 'summary': summary, 'sections': sections,
            'fallback': p.get('_fallback') is True}


def _flat(s):
    """The page keeps its non-breaking spaces; structured data wants plain ones."""
    return re.sub(r'\s+', ' ', s).strip()


def alternate_names(v, name, where, warn):
    if v is None:
        return []
    if isinstance(v, str):
        v = [v]
    if not isinstance(v, list):
        warn(f'{where}: "alternate_names" is not a list, ignored')
        return []
    out = []
    for k, it in enumerate(v):
        if not isinstance(it, str):
            warn(f'{where}: alternate name {k + 1} is not text, skipped')
            continue
        it = _flat(_clean(it, f'{where}: alternate name {k + 1}', warn))
        if it and it != name and it not in out:
            out.append(it)
    if len(out) > MAX_NAMES:
        warn(f'{where}: {len(out)} alternate names, only the first {MAX_NAMES} are used')
    return out[:MAX_NAMES]


def iso_date(v, where, warn):
    if v is None or v == '':
        return ''
    try:
        return datetime.date.fromisoformat(v.strip()).isoformat()
    except (AttributeError, ValueError):
        warn(f'{where}: not a date like 2026-11-27, left out')
        return ''


def languages(v):
    if not isinstance(v, str):
        return []
    out = []
    for word in re.findall(r'[^\W\d_]+', v.lower()):
        code = LANG_CODES.get(word)
        if code and code not in out:
            out.append(code)
    return out


def _seo(raw, key, where, warn, default):
    """Search wording, kept apart from the visible copy; an empty one is a mistake worth a warning."""
    v = raw.get(key)
    if isinstance(v, str) and not v.strip():
        warn(f'{where}: "{key}" is empty, the default is used')
    return _text(raw, key, where, warn, default=default, limit=LIMITS[key])


def normalize(slug, raw, assets=ASSETS, warn=_say, lang='es'):
    """Text comes back escaped, except 'title' and 'desc', which site_page.emit() escapes."""
    lang = LG.pick(lang)
    where = slug if lang == LG.DEFAULT else f'{slug} [{lang}]'
    if not isinstance(raw, dict):
        warn(f'{slug}: the file does not hold an object, defaults are used')
        raw = {}
    es = raw
    raw = translated(raw, lang, slug, warn)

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
    status = _text(raw, 'status', where, warn, default=DEFAULT_STATUS_EN if lang == 'en' else DEFAULT_STATUS)
    genre = _text(raw, 'genre', where, warn)
    tagline = _text(raw, 'tagline', where, warn, limit=LIMITS['tagline'])
    bottle_line = _text(raw, 'bottle_line', where, warn, default=genre)
    closing = _text(raw, 'closing', where, warn, default=name, limit=LIMITS['closing'])
    page_title = _seo(raw, 'seo_title', where, warn, f'{name} · Tero Games')
    seo_desc = _seo(raw, 'seo_description', where, warn, '')
    page_desc = seo_desc or tagline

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
    ficha, plain = [], {}
    for key, label in FICHA:
        v = _text(fic, key, f'{where} ficha', warn, default=genre if key == 'genero' else '')
        if v:
            plain[key] = v
            ficha.append((FICHA_EN[key] if lang == 'en' else label, html.escape(v)))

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
        ba = _compare(it.get('compare'), slug, assets, f'{where} scene {k + 1}', warn)
        if not (t or x or img or ba):
            continue
        scenes.append({'title': html.escape(t), 'text': html.escape(x), 'img': img, 'compare': ba})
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
            trailer = {'id': yid, 'img': _image(tr.get('cover'), slug, assets, f'{where} trailer cover', warn),
                       'uploaded': iso_date(tr.get('uploaded'), f'{where} trailer "uploaded"', warn)}
        else:
            warn(f'{where}: trailer "youtube" is not a YouTube link or id, no trailer is shown')

    # Decided on the Spanish data, so both languages say the same about the game.
    es_ficha = es.get('ficha') if isinstance(es.get('ficha'), dict) else {}
    es_status = es.get('status')
    published = isinstance(es_status, str) and es_status.strip().lower() == PUBLISHED
    paras_plain = [_clean(p, where, lambda m: None) for p in (paras or []) if isinstance(p, str) and p.strip()]
    facts = {
        'name': _flat(name), 'alternate_names': alternate_names(raw.get('alternate_names'), _flat(name), where, warn),
        'title': _flat(page_title), 'tagline': _flat(tagline),
        'description': _flat(seo_desc or (paras_plain[0] if paras_plain else tagline)), 'genre': _flat(genre),
        'platform': _flat(plain.get('plataforma', '')),
        'android': bool(play) or 'android' in plain.get('plataforma', '').lower(),
        'languages': languages(es_ficha.get('idioma')),
        'free': isinstance(es_ficha.get('precio'), str) and bool(FREE.match(es_ficha['precio'])),
        'published': published,
        'play_url': play, 'image': captures[0], 'trailer': trailer,
    } if page else None

    return {
        'slug': slug, 'lang': lang, 'order': order, 'page': page, 'facts': facts, 'published': published,
        'name': html.escape(name), 'status': html.escape(status), 'genre': html.escape(genre),
        'tagline': html.escape(tagline), 'bottle_line': html.escape(bottle_line), 'closing': html.escape(closing),
        'title': name, 'page_title': page_title, 'desc': page_desc,
        'play_url': html.escape(play), 'bottle': bottle, 'captures': captures, 'description': description,
        'ficha': ficha, 'scenes': scenes, 'trailer': trailer,
        'privacy': _privacy(raw, name, where, warn, lang) if page else None,
    }


def load(data=DATA, assets=ASSETS, warn=_say, lang='es'):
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
        games.append(normalize(slug, raw, assets, warn, lang))
    games.sort(key=lambda g: (g['order'], g['slug']))
    return games


def route(game, lang=None):
    return LG.game_route(game['slug'], lang or game.get('lang'))


def privacy_route(game, lang=None):
    return LG.privacy_route(game['slug'], lang or game.get('lang'))
