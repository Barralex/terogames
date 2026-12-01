"""Tests for the games data: games.py (reading and checking), and what g3, w3, priv and sitegen make of it.

    python -m unittest discover design/gen

Every defensive case has one: bad data must never stop the build nor reach a page as it came.
Nothing here writes inside the repository; the builds go to a temporary folder.
"""
import datetime
import json
import pathlib
import re
import tempfile
import unittest

import games as GM
import g3
import pg
import priv
import sitegen as S
import site_page
import w3

POLICY = [{'title': 'Quiénes somos', 'html': '<p>Tero Games.</p>'}, {'title': 'Contacto', 'html': ['<p>Escribinos.</p>']}]


class Tree:
    """A temporary site: data/games, assets/games and the folder the pages are written to."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.data = self.root / 'data' / 'games'
        self.assets = self.root / 'assets' / 'games'
        self.data.mkdir(parents=True)
        self.assets.mkdir(parents=True)
        self.warnings = []

    def game(self, slug, obj=None, policy=None, text=None):
        """Writes data/games/<slug>.json. policy: the "sections" to put in its "privacy"."""
        obj = dict(obj or {})
        if policy is not None:
            obj['privacy'] = dict(obj.get('privacy') or {}, sections=policy)
        (self.data / f'{slug}.json').write_text(text if text is not None else json.dumps(obj), encoding='utf-8')

    def image(self, slug, name):
        (self.assets / slug).mkdir(exist_ok=True)
        (self.assets / slug / name).write_bytes(b'\x89PNG')

    def load(self):
        return GM.load(self.data, self.assets, self.warnings.append)

    def build(self, today='2026-12-01'):
        return S.build(self.data, self.assets, self.root, today, self.warnings.append)

    def read(self, rel):
        return (self.root / rel).read_text(encoding='utf-8')

    def close(self):
        self.tmp.cleanup()


class Case(unittest.TestCase):
    def setUp(self):
        self.t = Tree()
        self.addCleanup(self.t.close)

    def one(self, obj=None, policy=None, slug='uno'):
        self.t.game(slug, obj, policy)
        return next(g for g in self.t.load() if g['slug'] == slug)

    def warned(self, part):
        return any(part in w for w in self.t.warnings)


class Loading(Case):
    def test_unknown_key_is_ignored(self):
        g = self.one({'name': 'Uno', 'future_field': {'x': 1}, 'ficha': {'motor': 'Godot'}})
        self.assertEqual(g['name'], 'Uno')
        self.assertNotIn('future_field', g)
        self.assertEqual(g['ficha'], [])
        self.assertEqual(self.t.warnings, [])

    def test_missing_fields_get_defaults(self):
        g = self.one({})
        self.assertEqual((g['name'], g['status'], g['order'], g['page']), ('uno', 'Próximamente', GM.DEFAULT_ORDER, True))
        self.assertEqual((g['genre'], g['tagline'], g['play_url']), ('', '', ''))
        self.assertEqual(g['captures'], ['', '', ''])
        self.assertEqual((g['description'], g['ficha'], g['scenes']), ([], [], []))
        self.assertIsNone(g['trailer'])
        self.assertIsNone(g['privacy'])
        self.assertEqual(g['closing'], 'uno')
        self.assertEqual(g['bottle'], {'img': '', 'focus': GM.DEFAULT_FOCUS, 'scene': ''})

    def test_wrong_types_fall_back_with_a_warning(self):
        g = self.one({'name': 7, 'order': 'first', 'page': 'yes', 'bottle': [], 'captures': 'a.png', 'description': 3,
                      'ficha': 'x', 'scenes': {}, 'trailer': 9, 'privacy': [], 'status': None, 'play_url': 5})
        self.assertEqual((g['name'], g['order'], g['page'], g['status']), ('uno', GM.DEFAULT_ORDER, True, 'Próximamente'))
        self.assertEqual((g['captures'], g['description'], g['ficha'], g['scenes']), (['', '', ''], [], [], []))
        self.assertIsNone(g['trailer'])
        self.assertIsNone(g['privacy'])
        for key in ('"name"', '"order"', '"page"', '"bottle"', '"captures"', '"description"', '"ficha"', '"scenes"', '"trailer"', '"privacy"', '"play_url"'):
            self.assertTrue(self.warned(key), key)

    def test_order_true_is_not_a_number(self):
        self.assertEqual(self.one({'order': True})['order'], GM.DEFAULT_ORDER)

    def test_a_file_that_is_not_an_object(self):
        self.t.game('lista', text='[1, 2]')
        g = self.t.load()[0]
        self.assertEqual(g['name'], 'lista')
        self.assertTrue(self.warned('does not hold an object'))

    def test_bad_slug_is_skipped(self):
        self.t.game('Mi Juego', {'name': 'x'})
        self.t.game('otro_juego', {'name': 'x'})
        self.t.game('bueno-2', {'name': 'x'})
        self.assertEqual([g['slug'] for g in self.t.load()], ['bueno-2'])
        self.assertTrue(self.warned('not a slug'))

    def test_broken_json_is_skipped_and_the_rest_load(self):
        self.t.game('roto', text='{"name": "x",')
        self.t.game('sano', {'name': 'Sano'})
        self.assertEqual([g['slug'] for g in self.t.load()], ['sano'])
        self.assertTrue(self.warned('roto.json'))

    def test_no_data_folder(self):
        self.assertEqual(GM.load(self.t.root / 'nothing', self.t.assets, self.t.warnings.append), [])

    def test_em_dash_becomes_a_comma(self):
        g = self.one({'tagline': 'Un kiosco \u2014 y sus vecinos', 'scenes': [{'title': 'A\u2014B'}]})
        self.assertEqual(g['tagline'], 'Un kiosco, y sus vecinos')
        self.assertEqual(g['scenes'][0]['title'], 'A, B')
        self.assertTrue(self.warned('em dash'))

    def test_text_is_escaped(self):
        g = self.one({'name': '<b>"A" & B</b>', 'ficha': {'precio': '<i>'}, 'description': ['a < b']})
        self.assertEqual(g['name'], '&lt;b&gt;&quot;A&quot; &amp; B&lt;/b&gt;')
        self.assertEqual(g['title'], '<b>"A" & B</b>')
        self.assertEqual(g['ficha'], [('Precio', '&lt;i&gt;')])
        self.assertEqual(g['description'], ['a &lt; b'])

    def test_play_url(self):
        ok = 'https://play.google.com/store/apps/details?id=dev.terogames.kiosco'
        self.assertEqual(self.one({'play_url': ok})['play_url'], 'https://play.google.com/store/apps/details?id=dev.terogames.kiosco')
        for bad in ('http://play.google.com/store', 'https://evil.example/play.google.com/', 'javascript:alert(1)', 'https://play.google.com/x" onclick="y'):
            self.assertEqual(self.one({'play_url': bad})['play_url'], '', bad)
        self.assertTrue(self.warned('"play_url"'))

    def test_youtube_forms(self):
        for v in ('dQw4w9WgXcQ', 'https://youtu.be/dQw4w9WgXcQ', 'https://youtu.be/dQw4w9WgXcQ?t=4', 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
                  'https://www.youtube.com/watch?feature=share&v=dQw4w9WgXcQ&t=1', 'https://youtube.com/embed/dQw4w9WgXcQ',
                  'https://www.youtube.com/shorts/dQw4w9WgXcQ', 'https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ', ' dQw4w9WgXcQ '):
            self.assertEqual(GM.youtube_id(v), 'dQw4w9WgXcQ', v)
        for v in ('', 'short', 'https://vimeo.com/123456789', 'https://youtu.be/', 'https://example.com/watch?v=dQw4w9WgXcQ', None, 12, 'dQw4w9WgXcQ"><script>'):
            self.assertEqual(GM.youtube_id(v), '', v)

    def test_trailer(self):
        self.assertEqual(self.one({'trailer': {'youtube': 'https://youtu.be/dQw4w9WgXcQ'}})['trailer'], {'id': 'dQw4w9WgXcQ', 'img': ''})
        self.assertEqual(self.one({'trailer': 'dQw4w9WgXcQ'})['trailer']['id'], 'dQw4w9WgXcQ')
        self.assertIsNone(self.one({'trailer': {'youtube': ''}})['trailer'])
        self.assertIsNone(self.one({'trailer': None})['trailer'])
        self.assertEqual(self.t.warnings, [])
        self.assertIsNone(self.one({'trailer': {'youtube': 'https://vimeo.com/1'}})['trailer'])
        self.assertTrue(self.warned('trailer "youtube"'))

    def test_captures(self):
        self.t.image('uno', 'hero.png')
        g = self.one({'bottle': {'capture': 'hero.png', 'focus': '40% 10%'}, 'captures': ['hero.png', 'missing.png', '../secret.png', 'extra.png'],
                      'scenes': [{'title': 'A', 'capture': 'hero.png'}, {'title': 'B', 'capture': 7}]})
        self.assertEqual(g['bottle'], {'img': '/assets/games/uno/hero.png', 'focus': '40% 10%', 'scene': ''})
        self.assertEqual(g['captures'], ['/assets/games/uno/hero.png', '', ''])
        self.assertEqual([s['img'] for s in g['scenes']], ['/assets/games/uno/hero.png', ''])
        self.assertTrue(self.warned('missing.png is not on disk'))
        self.assertTrue(self.warned('not an image file name'))

    def test_bottle_scene(self):
        self.assertEqual(self.one({'bottle': {'scene': 'noche'}})['bottle']['scene'], 'noche')
        self.assertEqual(self.one({'bottle': {'scene': ' Tarde '}})['bottle']['scene'], 'tarde')
        self.assertEqual(self.one({'bottle': {'scene': ''}})['bottle']['scene'], '')
        self.assertEqual(self.t.warnings, [])
        for bad in ('luna', 3, ['dia'], {'x': 1}, True):
            self.assertEqual(self.one({'bottle': {'scene': bad}})['bottle']['scene'], '', bad)
        self.assertTrue(self.warned('bottle "scene"'))

    def test_bad_focus(self):
        self.assertEqual(self.one({'bottle': {'focus': 'center; background: url(x)'}})['bottle']['focus'], GM.DEFAULT_FOCUS)
        self.assertTrue(self.warned('"focus"'))

    def test_order_and_ties(self):
        self.t.game('zeta', {'order': 1})
        self.t.game('beta', {'order': 2})
        self.t.game('alfa', {'order': 2})
        self.t.game('sin-orden', {})
        self.t.game('primero', {'order': -5})
        self.assertEqual([g['slug'] for g in self.t.load()], ['primero', 'zeta', 'alfa', 'beta', 'sin-orden'])

    def test_page_false_has_no_policy(self):
        g = self.one({'page': False}, POLICY)
        self.assertFalse(g['page'])
        self.assertIsNone(g['privacy'])

    def test_policy_needs_a_section(self):
        self.assertIsNone(self.one({'privacy': {'subtitle': 'x', 'summary': ['a']}})['privacy'])
        self.assertIsNone(self.one({}, '<p>Not a list.</p>', slug='dos')['privacy'])
        self.assertIsNone(self.one({}, [], slug='tres')['privacy'])
        self.assertIsNone(self.one({}, [7, {'html': '<p>No title.</p>'}, {'title': '  '}], slug='cuatro')['privacy'])
        self.assertTrue(self.warned('"sections" is not a list'))
        self.assertTrue(self.warned('no "title"'))

    def test_policy_sections_are_read_from_the_json(self):
        """One file is one game: the policy text is in the JSON, numbered by position. A title is
        text and is escaped; the html is markup, one string or a list of them; a bad one is left empty."""
        g = self.one({}, [{'title': 'A & B <b>', 'html': ['<p>Uno.</p>', 5, '<ul><li>Dos</li></ul>']},
                          'nope',
                          {'title': 'Sin texto', 'html': 9},
                          {'title': 'Raya', 'html': '<p>Uno \u2014 dos.</p>', 'extra': True}])
        self.assertEqual(g['privacy']['sections'], [(1, 'A &amp; B &lt;b&gt;', '<p>Uno.</p>\n<ul><li>Dos</li></ul>'),
                                                    (2, 'Sin texto', ''),
                                                    (3, 'Raya', '<p>Uno, dos.</p>')])
        self.assertTrue(self.warned('section 2: not an object'))
        self.assertTrue(self.warned('"html" is not text'))
        self.assertTrue(self.warned('em dash'))

    def test_a_policy_file_beside_the_json_is_not_read(self):
        """The policy used to live in <slug>.privacy.html. A leftover one is ignored, not an error."""
        (self.t.data / 'uno.privacy.html').write_text('<h2>1. Vieja</h2><p>x</p>', encoding='utf-8')
        self.assertIsNone(self.one({})['privacy'])
        self.assertEqual([g['slug'] for g in self.t.load()], ['uno'])

    def test_policy(self):
        p = self.one({'name': 'Uno', 'privacy': {'updated': '2026-11-27', 'english_url': '/juegos/uno/privacy/',
                                                  'summary': [{'icon': 'phone', 'text': 'A'}, {'icon': 'rocket', 'text': 'B'}, 'C', {'icon': 'ads'}, 5]}},
                     [{'title': 'Primera', 'html': '<p>a</p>'}, {'title': 'Segunda', 'html': '<p>b</p>'}])['privacy']
        self.assertEqual(p['updated'], 'Última actualización: 27 de noviembre de 2026.')
        self.assertEqual(p['subtitle'], 'Uno, juego para Android de Tero Games.')
        self.assertEqual(p['english_url'], '/juegos/uno/privacy/')
        self.assertEqual(p['summary'], [('phone', 'A'), ('', 'B'), ('', 'C')])
        self.assertEqual(p['sections'], [(1, 'Primera', '<p>a</p>'), (2, 'Segunda', '<p>b</p>')])

    def test_bad_date_and_english_url(self):
        for bad in ('27/11/2026', '2026-13-01', 20261127, ''):
            self.assertEqual(self.one({'privacy': {'updated': bad}}, POLICY)['privacy']['updated'], '', bad)
        self.assertTrue(self.warned('"updated"'))
        self.assertEqual(self.one({'privacy': {'english_url': 'javascript:x'}}, POLICY)['privacy']['english_url'], '')
        self.assertEqual(self.one({'privacy': {'english_url': '#'}}, POLICY)['privacy']['english_url'], '')

    def test_scene_counts(self):
        def scenes(n):
            return [{'title': f'E{k}'} for k in range(n)]
        for n, want in ((0, 0), (1, 1), (2, 2), (3, 3), (6, 6), (9, GM.MAX_SCENES)):
            self.assertEqual(len(self.one({'scenes': scenes(n)})['scenes']), want)
        self.assertTrue(self.warned('only the first'))
        g = self.one({'scenes': ['x', {}, {'title': ''}, {'text': 'solo texto'}, None]})
        self.assertEqual([s['text'] for s in g['scenes']], ['solo texto'])

    def test_limits_only_warn(self):
        g = self.one({'name': 'N' * 40, 'closing': 'C' * 60})
        self.assertEqual(g['name'], 'N' * 40)
        self.assertTrue(self.warned('the board suggests 24'))
        self.assertTrue(self.warned('the board suggests 48'))


def html_of(game, privacy=None, more=()):
    """The body of a game page as the site gets it, holes resolved (unhole fails on any left)."""
    css, body = g3.page(game, privacy=privacy, more=more)
    return site_page.unhole(site_page.links(body), g3.carousel(game)), css


class GamePage(Case):
    def test_the_board_is_the_template(self):
        css, body = g3.page()
        self.assertIn('[Nombre del juego]', body)
        self.assertIn('href="P1-Carta.dc.html">Ver política', body)
        self.assertIn('lugar para el tráiler', body)
        self.assertEqual(body.count('class="sl s'), 3)

    def test_scene_counts(self):
        for n in (0, 1, 2, 3, 6):
            g = self.one({'scenes': [{'title': f'Escena {k}', 'text': 't'} for k in range(n)]})
            body, css = html_of(g)
            self.assertEqual(body.count('class="sl s'), n, n)
            self.assertEqual('Así se juega' in body, n > 0, n)
            self.assertEqual('data-car=' in body, n >= 2, n)
            self.assertEqual(body.count('data-dot='), n if n >= 2 else 0, n)
            self.assertEqual(body.count('data-step='), 2 if n >= 2 else 0, n)
            for k in range(n):
                self.assertIn(f'.cf.live .p{k}{{', css)
            self.assertNotIn(f'.cf.live .p{n}{{', css)

    def test_six_scenes_show_three_and_hide_the_rest(self):
        pos = g3.positions(6)
        self.assertEqual((pos[0], pos[1], pos[5]), (g3.C0, g3.R1, g3.L1))
        self.assertEqual(pos[2:5], [g3.HID] * 3)
        self.assertEqual(g3.positions(2), [g3.C0, g3.R1])
        self.assertEqual(g3.positions(1), [g3.C0])
        self.assertEqual(g3.positions(0), [])

    def test_markup_in_the_copy_does_not_reach_the_page(self):
        g = self.one({'name': '<script>alert(1)</script>', 'tagline': '"><img src=x>', 'closing': '<b>', 'genre': '<i>',
                      'description': ['<script>x</script>'], 'scenes': [{'title': '<u>', 'text': '<s>'}, {'title': 'b'}]})
        body, _ = html_of(g)
        for bad in ('<script>', '<img src=x>', '<b>', '<i>', '<u>', '<s>'):
            self.assertNotIn(bad, body, bad)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', body)

    def test_no_policy_no_privacy_row(self):
        g = self.one({'ficha': {'precio': 'Gratis'}})
        body, css = html_of(g)
        self.assertNotIn('Ver política', body)
        self.assertIn('repeat(1,minmax(0,1fr))', css)
        body, css = html_of(g, privacy='/juegos/uno/privacidad/')
        self.assertIn('<a href="/juegos/uno/privacidad/">Ver política</a>', body)
        self.assertIn('repeat(2,minmax(0,1fr))', css)

    def test_empty_game_still_makes_a_page(self):
        body, _ = html_of(self.one({}))
        self.assertIn('<h1', body)
        self.assertNotIn('De qué va', body)
        self.assertNotIn('ficrow"', body)
        self.assertNotIn('Tráiler', body)

    def test_trailer_only_with_a_video(self):
        body, _ = html_of(self.one({}))
        self.assertNotIn('data-yt', body)
        self.assertNotIn('class="wide', body)
        body, _ = html_of(self.one({'trailer': 'https://youtu.be/dQw4w9WgXcQ'}))
        self.assertIn('data-yt="dQw4w9WgXcQ"', body)
        self.assertIn('href="https://www.youtube.com/watch?v=dQw4w9WgXcQ"', body)
        self.assertNotIn('lugar para el tráiler', body)

    def test_captures_replace_the_stand_in(self):
        self.t.image('uno', 'a.png')
        body, _ = html_of(self.one({'name': 'Uno', 'captures': ['a.png'], 'scenes': [{'title': 'Abrir', 'capture': 'a.png'}]}))
        self.assertEqual(body.count('<image href="/assets/games/uno/a.png"'), 2)
        self.assertIn('aria-label="Captura principal de Uno"', body)
        self.assertIn('aria-label="Abrir"', body)

    def test_play_button(self):
        body, _ = html_of(self.one({'play_url': 'https://play.google.com/store/apps/details?id=a.b'}))
        self.assertEqual(body.count('class="btn" href="https://play.google.com/store/apps/details?id=a.b"'), 2)
        body, _ = html_of(self.one({}))
        self.assertEqual(body.count('class="btn" href="#"'), 2)

    def test_more_games(self):
        g = self.one({})
        body, _ = html_of(g)
        self.assertNotIn('Más juegos', body)
        body, _ = html_of(g, more=[{'href': '/juegos/dos/', 'name': 'Dos', 'img': '', 'focus': '50% 30%'},
                                   {'href': '/juegos/tres/', 'name': 'Tres', 'img': '/assets/games/tres/b.png', 'focus': '10% 20%'}])
        self.assertIn('Más juegos', body)
        self.assertIn('<a class="mg" href="/juegos/dos/">', body)
        self.assertIn('<img src="/assets/games/tres/b.png"', body)
        self.assertEqual(body.count('class="mg"'), 2)


class Policy(Case):
    def page(self, obj=None):
        g = self.one(obj or {}, POLICY)
        css, body = priv.p1(g['privacy'], back='/juegos/uno/')
        return site_page.unhole(site_page.links(body), None)

    def test_sections_and_back_link(self):
        body = self.page()
        self.assertEqual(body.count('<section id="s'), 2)
        self.assertEqual(body.count('href="/juegos/uno/"'), 2)
        self.assertNotIn('Don Néstor', body)

    def test_unknown_icon_gets_a_check_mark(self):
        body = self.page({'privacy': {'summary': [{'icon': 'rocket', 'text': 'A'}, {'icon': 'adult', 'text': 'B'}]}})
        self.assertIn(priv.CHECK, body)
        self.assertIn('+18', body)

    def test_optional_parts(self):
        body = self.page()
        for part in ('Read in English', 'En pocas palabras', 'Última actualización'):
            self.assertNotIn(part, body)
        body = self.page({'privacy': {'updated': '2026-01-02', 'english_url': 'https://terogames.dev/en/', 'summary': ['A']}})
        self.assertIn('href="https://terogames.dev/en/"', body)
        self.assertIn('En pocas palabras', body)
        self.assertIn('2 de enero de 2026', body)

    def test_the_board_keeps_its_sample(self):
        css, body = priv.p1()
        self.assertEqual(body.count('<section id="s'), 15)
        self.assertIn('Read in English', body)


class Landing(Case):
    def cards(self, n, **extra):
        for k in range(n):
            self.t.game(f'juego-{k + 1}', dict({'order': k, 'name': f'Juego {k + 1}'}, **extra))
        games = self.t.load()
        for g in games:
            g['href'] = GM.route(g) if g['page'] else None
        css, body = w3.landing(games)
        return site_page.unhole(site_page.links(body), w3.CAR_MS), css

    def test_one_bottle_per_game_and_no_placeholders(self):
        for n in (0, 1, 2, 3, 4):
            body, _ = self.cards(n)
            self.assertEqual(body.count('class="gm rv'), n, n)
            self.assertEqual(body.count('<a class="gm rv'), n, n)
            self.assertNotIn('[Nombre del juego]', body, n)

    def test_every_bottle_with_a_page_links_to_it(self):
        """The whole card is the link: bottle, label, name and line inside one <a>."""
        body, _ = self.cards(3)
        cards = re.findall(r'<a class="gm rv g\d" href="([^"]+)">(.*?)</a>', body, re.S)
        self.assertEqual([h for h, _ in cards], ['/juegos/juego-1/', '/juegos/juego-2/', '/juegos/juego-3/'])
        for k, (_, inner) in enumerate(cards):
            self.assertIn('class="bot"', inner)
            self.assertIn('class="gtag"', inner)
            self.assertIn(f'Juego {k + 1}</span>', inner)

    def test_no_ver_juego_link(self):
        body, css = self.cards(2)
        self.assertNotIn('Ver juego ', body)
        self.assertNotIn('ggo', body + css)
        self.assertNotIn('Ver juego ', w3.BODY)

    def test_cards_are_centred_and_clickable(self):
        _, css = self.cards(1)
        self.assertIn('.gms{display:flex;flex-wrap:wrap;justify-content:center', css)
        self.assertIn('a.gm{cursor:pointer}', css)

    def test_odd_hrefs_make_a_teaser(self):
        for bad in (None, '', '#', 'javascript:x', '//evil.example/', 'https://x.example/', 7, ['/a/'], '/juegos/a b/'):
            out = w3.game('<svg></svg>', 'T', 'g1', bad, 'N', 'L')
            self.assertTrue(out.startswith('<div class="gm rv g1">'), bad)
            self.assertNotIn('href', out, bad)
        self.assertTrue(w3.game('', 'T', 'g1', '/juegos/uno/').startswith('<a class="gm rv g1" href="/juegos/uno/">'))

    def test_bad_game_entries_are_skipped(self):
        body = w3.cards([None, 'x', {'name': 'Solo', 'href': '/juegos/solo/'}, {}])
        self.assertEqual(body.count('class="gm rv'), 2)
        self.assertEqual(body.count('<a class="gm rv'), 1)

    def test_bottle_scenes(self):
        body, _ = self.cards(3)
        for scene in (w3.S1, w3.S2, w3.S3):
            self.assertIn(scene, body)
        self.t.game('juego-1', {'order': 0, 'name': 'Juego 1', 'bottle': {'scene': 'noche'}})
        games = self.t.load()
        for g in games:
            g['href'] = GM.route(g)
        _, b = w3.landing(games)
        self.assertNotIn(w3.S1, b)
        self.assertIn(w3.S3, b)
        self.assertIn('id="q1s"', b)

    def test_more_than_three(self):
        body, css = self.cards(5)
        self.assertEqual(body.count('<a class="gm rv'), 5)
        self.assertIn('href="/juegos/juego-5/"', body)
        self.assertNotIn('[Nombre del juego]', body)
        used = set(re.findall(r'class="(gs\d+)"', body))
        self.assertTrue(all(f'.{c}{{' in css for c in used))
        ids = re.findall(r' id="([^"]+)"', body)
        self.assertEqual(len(ids), len(set(ids)))

    def test_page_false_is_a_bottle_without_a_link(self):
        body, _ = self.cards(1, page=False)
        self.assertEqual(body.count('class="gm rv'), 1)
        self.assertEqual(body.count('<a class="gm rv'), 0)
        self.assertIn('<div class="gm rv g1">', body)
        self.assertIn('Juego 1', body)

    def test_same_games_same_bytes(self):
        a = self.cards(2)
        g3.page()
        self.assertEqual(a, self.cards(2))

    def test_bottle_with_a_capture(self):
        self.t.image('juego-1', 'b.png')
        body, _ = self.cards(1, bottle={'capture': 'b.png', 'focus': '30% 40%'})
        self.assertIn('<img src="/assets/games/juego-1/b.png" alt="" style="object-position: 30% 40%', body)

    def test_estudio_has_no_call_to_action(self):
        """#estudio is the title, the paragraph and the carousel: no button, no mailto."""
        body, _ = self.cards(1)
        for page in (body, w3.BODY):
            self.assertNotIn('Press kit', page)
            self.assertNotIn('id="prensa"', page)
            self.assertEqual(page.count('id="contacto"'), 1)
            estudio = re.search(r'<section id="estudio".*?</section>', page, re.S)
            self.assertIsNotNone(estudio)
            section = estudio.group(0)
            self.assertNotIn('class="btn"', section)
            self.assertNotIn('mailto:', section)
            self.assertNotIn('Escribinos', section)
            self.assertIn('Somos Tero Games, de Uruguay. Hacemos pocos juegos y sin apuro: los probamos, '
                          'los pulimos y los seguimos cuidando después de que salen. Queremos que cada uno '
                          'sea un lugar al que siempre puedas volver, cinco minutos o una tarde entera.', section)


class Build(Case):
    def test_one_game_all_its_pages(self):
        self.t.game('uno', {'name': 'Uno', 'tagline': 'Una línea.'}, POLICY)
        self.assertEqual(self.t.build(), ['/', '/juegos/uno/', '/juegos/uno/privacidad/'])
        self.assertIn('<title>Uno · Tero Games</title>', self.t.read('juegos/uno/index.html'))
        self.assertIn('<link rel="canonical" href="https://terogames.dev/juegos/uno/privacidad/">', self.t.read('juegos/uno/privacidad/index.html'))
        self.assertNotIn('<script', self.t.read('juegos/uno/privacidad/index.html'))
        site = self.t.read('sitemap.xml')
        for url in ('https://terogames.dev/', 'https://terogames.dev/juegos/uno/', 'https://terogames.dev/juegos/uno/privacidad/'):
            self.assertIn(f'<loc>{url}</loc>', site)

    def test_script_only_when_needed(self):
        self.t.game('quieto', {}, POLICY)
        self.t.game('video', {'trailer': 'dQw4w9WgXcQ'})
        self.t.game('escenas', {'scenes': [{'title': 'a'}, {'title': 'b'}]})
        self.t.build()
        self.assertNotIn('<script', self.t.read('juegos/quieto/index.html'))
        self.assertNotIn('<script', self.t.read('juegos/quieto/privacidad/index.html'))
        self.assertIn('carousel.js', self.t.read('juegos/video/index.html'))
        self.assertIn('carousel.js', self.t.read('juegos/escenas/index.html'))

    def test_the_scroll_is_the_browsers(self):
        """Screen-by-screen scroll was tried and dropped (MADR 0009): no page snaps."""
        self.t.game('uno', {'scenes': [{'title': 'a'}, {'title': 'b'}]}, POLICY)
        self.t.build()
        for rel in ('index.html', 'juegos/uno/index.html', 'juegos/uno/privacidad/index.html'):
            self.assertNotIn('scroll-snap', self.t.read(rel), rel)

    def test_links_glide_on_every_page_unless_reduced_motion(self):
        self.t.game('uno', {}, POLICY)
        self.t.build()
        for rel in ('index.html', 'juegos/uno/index.html', 'juegos/uno/privacidad/index.html'):
            page = self.t.read(rel)
            self.assertIn('@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}', page, rel)
            self.assertEqual(page.count('scroll-behavior'), 1, rel)

    def test_two_games_link_each_other(self):
        self.t.game('uno', {'name': 'Uno', 'order': 1})
        self.t.game('dos', {'name': 'Dos', 'order': 2})
        self.t.game('idea', {'name': 'Idea', 'order': 3, 'page': False})
        self.assertEqual(self.t.build(), ['/', '/juegos/uno/', '/juegos/dos/'])
        uno = self.t.read('juegos/uno/index.html')
        self.assertIn('<a class="mg" href="/juegos/dos/">', uno)
        self.assertNotIn('class="mg" href="/juegos/uno/"', uno)
        self.assertNotIn('Idea', uno)
        self.assertIn('Idea', self.t.read('index.html'))
        self.assertFalse((self.t.root / 'juegos' / 'idea').exists())

    def test_prune(self):
        self.t.game('uno', {}, POLICY)
        self.t.game('dos', {}, POLICY)
        self.t.build()
        (self.t.root / 'juegos' / 'dos' / 'notes.txt').write_text('mine', encoding='utf-8')
        (self.t.data / 'uno.json').unlink()
        (self.t.data / 'dos.json').unlink()
        self.t.game('tres', {})
        self.assertEqual(self.t.build(), ['/', '/juegos/tres/'])
        self.assertFalse((self.t.root / 'juegos' / 'uno').exists())
        self.assertFalse((self.t.root / 'juegos' / 'dos' / 'index.html').exists())
        self.assertTrue((self.t.root / 'juegos' / 'dos' / 'notes.txt').exists())
        self.assertNotIn('/juegos/uno/', self.t.read('sitemap.xml'))

    def test_policy_removed_prunes_only_the_policy(self):
        self.t.game('uno', {}, POLICY)
        self.t.build()
        self.t.game('uno', {})
        self.assertEqual(self.t.build(), ['/', '/juegos/uno/'])
        self.assertTrue((self.t.root / 'juegos' / 'uno' / 'index.html').exists())
        self.assertFalse((self.t.root / 'juegos' / 'uno' / 'privacidad').exists())
        self.assertNotIn('Ver política', self.t.read('juegos/uno/index.html'))

    def test_lastmod_moves_only_when_the_page_changes(self):
        self.t.game('uno', {'name': 'Uno', 'order': 1})
        self.t.game('dos', {'name': 'Dos', 'order': 2, 'page': False})
        self.t.build('2026-12-01')
        first = self.t.read('sitemap.xml')
        self.assertEqual(first.count('<lastmod>2026-12-01</lastmod>'), 2)
        self.t.build('2026-12-05')
        self.assertEqual(self.t.read('sitemap.xml'), first)
        self.t.game('dos', {'name': 'Dos nuevo', 'order': 2, 'page': False})
        self.t.build('2026-12-09')
        self.assertEqual(S.lastmods(self.t.root), {'https://terogames.dev/': '2026-12-09', 'https://terogames.dev/juegos/uno/': '2026-12-01'})

    def test_broken_sitemap_is_rewritten(self):
        self.t.game('uno', {})
        (self.t.root / 'sitemap.xml').write_bytes(b'\xff\xfe not xml')
        self.t.build('2026-12-01')
        self.assertEqual(len(S.lastmods(self.t.root)), 2)

    def test_bad_files_do_not_stop_the_build(self):
        self.t.game('roto', text='{{{')
        self.t.game('Mal Nombre', {})
        self.t.game('raro', {'scenes': 'x', 'ficha': 3, 'trailer': [], 'captures': {'a': 1}}, '<h2></h2>')
        self.t.game('sano', {'name': 'Sano'})
        self.assertEqual(self.t.build(), ['/', '/juegos/raro/', '/juegos/sano/'])

    def test_no_games_at_all(self):
        self.assertEqual(self.t.build(), ['/'])
        page = self.t.read('index.html')
        self.assertNotIn('[Nombre del juego]', page)
        self.assertNotIn('class="gm rv', page)
        self.assertIn('Nuestros juegos', page)

    def test_the_built_landing_links_every_paged_game(self):
        self.t.game('uno', {'name': 'Uno', 'order': 1})
        self.t.game('idea', {'name': 'Idea', 'order': 2, 'page': False})
        self.t.game('dos', {'name': 'Dos', 'order': 3})
        self.t.build()
        page = self.t.read('index.html')
        self.assertIn('<a class="gm rv g1" href="/juegos/uno/">', page)
        self.assertIn('<div class="gm rv g2">', page)
        self.assertIn('<a class="gm rv g3" href="/juegos/dos/">', page)
        self.assertEqual(page.count('class="gm rv'), 3)


class Footer(Case):
    """The footer line: the year of the build (never the visitor's clock) and the flag after "Hecho en Uruguay"."""
    PAGES = ('index.html', 'juegos/uno/index.html', 'juegos/uno/privacidad/index.html')

    def year(self, env, now=datetime.datetime(2031, 6, 1, tzinfo=datetime.timezone.utc)):
        return site_page.site_year(env, now, self.t.warnings.append)

    def test_clock_in_utc_without_override(self):
        self.assertEqual(self.year({}), 2031)
        self.assertEqual(self.year({'SITE_YEAR': '  '}), 2031)
        # 23:30 on December 31 in Montevideo is already January 1 in UTC: the build takes UTC.
        late = datetime.datetime(2031, 12, 31, 23, 30, tzinfo=datetime.timezone(datetime.timedelta(hours=-3)))
        self.assertEqual(self.year({}, late.astimezone(datetime.timezone.utc)), 2032)
        self.assertEqual(site_page.site_year({}), datetime.datetime.now(datetime.timezone.utc).year)
        self.assertEqual(self.t.warnings, [])

    def test_override(self):
        self.assertEqual(self.year({'SITE_YEAR': '2040'}), 2040)
        self.assertEqual(self.year({'SITE_YEAR': ' 2027\n'}), 2027)
        self.assertEqual(self.t.warnings, [])

    def test_bad_override_falls_back_to_the_clock(self):
        for bad in ('20x7', '27', '2025', '2101', '-2030', '2030.0', '٢٠٣٠', 'abcd', 2030.5):
            self.t.warnings.clear()
            self.assertEqual(self.year({'SITE_YEAR': bad}), 2031, bad)
            self.assertTrue(self.warned('SITE_YEAR'), bad)

    def test_clock_behind_the_boards_gives_the_boards_year(self):
        self.assertEqual(self.year({}, datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)), pg.YEAR)

    def test_built_pages_carry_the_build_year_and_the_flag(self):
        self.t.game('uno', {}, POLICY)
        S.build(self.t.data, self.t.assets, self.t.root, '2026-12-01', self.t.warnings.append, year=2031)
        for rel in self.PAGES:
            page = self.t.read(rel)
            self.assertIn('© 2031 Tero Games · <span class="uy">Hecho en Uruguay<svg class="uyf"', page, rel)
            self.assertNotIn('© 2026', page, rel)
            self.assertEqual(page.count(pg.FLAG_UY), 1, rel)
            self.assertIn('.uyf{', page, rel)
        self.assertNotIn('<script', self.t.read('juegos/uno/privacidad/index.html'))

    def test_default_build_uses_the_current_year(self):
        self.t.game('uno', {}, POLICY)
        self.t.build()
        now = site_page.site_year(warn=self.t.warnings.append)
        for rel in self.PAGES:
            self.assertIn(f'© {now} Tero Games', self.t.read(rel), rel)

    def test_boards_keep_their_fixed_year(self):
        _, body = w3.landing([])
        self.assertIn(pg.copyright(2026), body)
        self.assertIn(pg.copyright(2026), priv.p1(priv.SAMPLE)[1])

    def test_flag(self):
        f = pg.FLAG_UY
        self.assertIn('aria-hidden="true"', f)
        self.assertIn('viewBox="0 0 27 18"', f)                 # 2:3
        self.assertEqual(f.count('style="fill: #0038A8"'), 4)    # four blue stripes between five white
        self.assertIn('#FCD116', f)                              # the Sol de Mayo
        self.assertNotIn('id=', f)                               # no id to clash on a page
        self.assertNotIn('animation', pg.FLAG_CSS)

    def test_body_without_the_line_is_untouched(self):
        self.assertEqual(site_page.stamp_year('<p>x</p>', 2031), '<p>x</p>')

if __name__ == '__main__':
    unittest.main()
