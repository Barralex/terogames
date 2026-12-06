"""Tests of games.py and of the pages built from it. Builds go to a temporary folder, never the repo."""
import datetime
import json
import pathlib
import re
import tempfile
import unittest
from html.parser import HTMLParser

import games as GM
import g3
import gsite
import icons
import lang as LG
import pg
import priv
import sitegen as S
import site_page
import w3

POLICY = [{'title': 'Quiénes somos', 'html': '<p>Tero Games.</p>'}, {'title': 'Contacto', 'html': ['<p>Escríbenos.</p>']}]


class Tree:

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)
        self.data = self.root / 'data' / 'games'
        self.assets = self.root / 'assets' / 'games'
        self.data.mkdir(parents=True)
        self.assets.mkdir(parents=True)
        self.warnings = []

    def game(self, slug, obj=None, policy=None, text=None):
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
        """Old saves had the policy in <slug>.privacy.html."""
        (self.t.data / 'uno.privacy.html').write_text('<h2>1. Vieja</h2><p>x</p>', encoding='utf-8')
        self.assertIsNone(self.one({})['privacy'])
        self.assertEqual([g['slug'] for g in self.t.load()], ['uno'])

    def test_policy(self):
        p = self.one({'name': 'Uno', 'privacy': {'updated': '2026-11-27',
                                                  'summary': [{'icon': 'phone', 'text': 'A'}, {'icon': 'rocket', 'text': 'B'}, 'C', {'icon': 'ads'}, 5]}},
                     [{'title': 'Primera', 'html': '<p>a</p>'}, {'title': 'Segunda', 'html': '<p>b</p>'}])['privacy']
        self.assertEqual(p['updated'], 'Última actualización: 27 de noviembre de 2026.')
        self.assertEqual(p['subtitle'], 'Uno, juego para Android de Tero Games.')
        self.assertFalse(p['fallback'])
        self.assertEqual(p['summary'], [('phone', 'A'), ('', 'B'), ('', 'C')])
        self.assertEqual(p['sections'], [(1, 'Primera', '<p>a</p>'), (2, 'Segunda', '<p>b</p>')])

    def test_bad_date(self):
        for bad in ('27/11/2026', '2026-13-01', 20261127, ''):
            self.assertEqual(self.one({'privacy': {'updated': bad}}, POLICY)['privacy']['updated'], '', bad)
        self.assertTrue(self.warned('"updated"'))

    def test_english_url_of_old_files_is_ignored(self):
        """The English policy is built now, so the link goes to it, never to an address in the data."""
        p = self.one({'privacy': {'english_url': 'javascript:x'}}, POLICY)['privacy']
        self.assertNotIn('english_url', p)
        body = priv.p1(p, back='/juegos/uno/', alt={'es': '/juegos/uno/privacidad/', 'en': '/en/games/uno/privacy/'})[1]
        self.assertNotIn('javascript:', body)
        self.assertIn('<a class="lnk" href="/en/games/uno/privacy/" lang="en" hreflang="en">Read in English</a>', body)

    def test_scene_counts(self):
        def scenes(n):
            return [{'title': f'E{k}'} for k in range(n)]
        for n, want in ((0, 0), (1, 1), (2, 2), (3, 3), (6, 6), (9, GM.MAX_SCENES)):
            self.assertEqual(len(self.one({'scenes': scenes(n)})['scenes']), want)
        self.assertTrue(self.warned('only the first'))
        g = self.one({'scenes': ['x', {}, {'title': ''}, {'text': 'solo texto'}, None]})
        self.assertEqual([s['text'] for s in g['scenes']], ['solo texto'])

    def test_compare_pair(self):
        for n in ('a.png', 'b.png', 'c.png'):
            self.t.image('uno', n)
        g = self.one({'scenes': [{'title': 'Arregla', 'capture': 'c.png', 'compare': {'before': 'a.png', 'after': 'b.png', 'extra': 1}}]})
        self.assertEqual(g['scenes'][0]['compare'], {'before': '/assets/games/uno/a.png', 'after': '/assets/games/uno/b.png'})
        self.assertEqual(g['scenes'][0]['img'], '/assets/games/uno/c.png')
        self.assertEqual(self.t.warnings, [])

    def test_compare_is_defensive(self):
        self.t.image('uno', 'a.png')
        for bad in ('a.png', ['a.png', 'a.png'], 7, {'before': 'a.png'}, {'after': 'a.png'},
                    {'before': 'a.png', 'after': 'falta.png'}, {'before': '../x.png', 'after': 'a.png'}, {'before': 3, 'after': 'a.png'}):
            self.t.warnings.clear()
            g = self.one({'scenes': [{'title': 'Uno', 'capture': 'a.png', 'compare': bad}]})
            self.assertIsNone(g['scenes'][0]['compare'], bad)
            self.assertEqual(g['scenes'][0]['img'], '/assets/games/uno/a.png', bad)
            self.assertTrue(self.t.warnings, bad)
        self.assertIsNone(self.one({'scenes': [{'title': 'Uno'}]})['scenes'][0]['compare'])
        self.assertIsNone(self.one({'scenes': [{'title': 'Uno', 'compare': None}]})['scenes'][0]['compare'])

    def test_a_scene_can_be_only_a_comparison(self):
        for n in ('a.png', 'b.png'):
            self.t.image('uno', n)
        g = self.one({'scenes': [{'compare': {'before': 'a.png', 'after': 'b.png'}}, {}]})
        self.assertEqual(len(g['scenes']), 1)
        self.assertEqual(g['scenes'][0]['img'], '')

    def test_limits_only_warn(self):
        g = self.one({'name': 'N' * 40, 'closing': 'C' * 60})
        self.assertEqual(g['name'], 'N' * 40)
        self.assertTrue(self.warned('the board suggests 24'))
        self.assertTrue(self.warned('the board suggests 48'))


def html_of(game, privacy=None, more=()):
    css, body = g3.page(game, privacy=privacy, more=more)
    return site_page.unhole(site_page.links(body), g3.carousel(game)), css


class GamePage(Case):
    def test_the_board_is_the_template(self):
        css, body = g3.page()
        self.assertIn('[Nombre del juego]', body)
        self.assertIn('href="P1-Carta.dc.html">Ver política', body)
        self.assertIn('lugar para el tráiler', body)
        self.assertEqual(body.count('class="sl s'), 5)
        self.assertEqual(body.count('data-ba'), 1)
        self.assertNotIn('Escena', body)
        self.assertIn('Ir al paso 5', body)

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

    def test_steps_are_named_by_their_verb(self):
        g = self.one({'scenes': [{'title': 'Juega', 'text': 'a'}, {'title': 'Gana', 'text': 'b'}]})
        body, _ = html_of(g)
        self.assertNotIn('Escena', body)
        self.assertIn('<h3 class="disp sltt">Juega</h3>', body)
        self.assertIn('<p class="stepn">2<span class="vh"> de 2</span></p>', body)
        self.assertIn('aria-label="Ver el paso 1: Juega"', body)
        self.assertIn('Dos pasos', body)
        body, _ = html_of(self.one({'scenes': [{'title': 'Solo'}]}))
        self.assertNotIn('class="stepn"', body)

    def test_compare_slide(self):
        for n in ('a.png', 'b.png', 'c.png'):
            self.t.image('uno', n)
        g = self.one({'scenes': [{'title': 'Juega', 'capture': 'c.png'},
                                 {'title': 'Arregla', 'capture': 'c.png', 'compare': {'before': 'a.png', 'after': 'b.png'}}]})
        body, css = html_of(g)
        self.assertEqual(body.count('data-ba'), 1)
        self.assertIn('<div class="slb ba" data-ba="1" data-go="1">', body)
        self.assertIn('<img src="/assets/games/uno/a.png" alt=""', body)
        self.assertIn('<image href="/assets/games/uno/b.png"', body)
        self.assertIn('type="range" min="0" max="100" step="1" value="50" aria-label="Arregla: mueve la cortina entre el antes y el después"', body)
        # An input inside a button is invalid HTML, and the drag would click the slide.
        self.assertIsNone(re.search(r'<button[^>]*>(?:(?!</button>).)*<input', body, re.S))
        self.assertIn('.ba{--x:50%;', css)
        self.assertIn('.ba:not(.live) .barange{display:none}', css)

    def test_no_compare_no_slider(self):
        body, css = html_of(self.one({'scenes': [{'title': 'a'}, {'title': 'b'}]}))
        self.assertNotIn('data-ba', body)
        self.assertNotIn('type="range"', body)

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

    def test_play_badge(self):
        body, css = html_of(self.one({'play_url': 'https://play.google.com/store/apps/details?id=a.b'}))
        self.assertEqual(body.count('<a class="gp" href="https://play.google.com/store/apps/details?id=a.b"><img src="/assets/img/google-play-badge-es.png"'), 2)
        self.assertEqual(body.count('alt="Descargar en Google Play"'), 2)
        self.assertNotIn('class="btn"', body)
        self.assertEqual(body.count(gsite.TRADEMARK), 1)
        self.assertIn('.gp img{', css)

    def test_no_play_url_no_badge_no_trademark(self):
        for obj in ({}, {'play_url': 'https://example.com/x'}, {'play_url': 7}):
            body, css = html_of(self.one(obj))
            self.assertNotIn('class="gp"', body, obj)
            self.assertNotIn('class="btn"', body, obj)
            self.assertNotIn(gsite.TRADEMARK, body, obj)
            self.assertNotIn('.gp img{', css, obj)
            self.assertIn('Todos los juegos', body, obj)

    def test_stores_is_defensive(self):
        for href in (None, '', 5, 'javascript:alert(1)', 'http://play.google.com/x'):
            self.assertEqual(gsite.stores(href=href), '', href)

    def test_the_board_keeps_its_stand_in_button(self):
        _, body = g3.page()
        self.assertEqual(body.count('class="btn" href="#"'), 2)
        self.assertNotIn('class="gp"', body)
        self.assertNotIn(gsite.TRADEMARK, body)

    def test_badge_file_is_googles_png(self):
        png = (pg.HERE.parent.parent / gsite.BADGE.lstrip('/')).read_bytes()
        self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n')
        self.assertEqual(png[16:24], (646).to_bytes(4, 'big') + (250).to_bytes(4, 'big'))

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
        body = self.page({'privacy': {'updated': '2026-01-02', 'summary': ['A']}})
        self.assertNotIn('Read in English', body)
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
            self.assertNotIn('Escríbenos', section)
            self.assertIn('Juegos hechos a mano, <span style="display: block; color: #FFD66B">con cariño.</span>', section)
            self.assertIn('Somos Tero Games, un estudio independiente de Uruguay. Hacemos juegos de ingenio con historias: '
                          'sopas de letras, misterios por resolver y lo que venga. Diseñamos, probamos y pulimos cada uno '
                          'con calma, hasta que se siente bien en la mano. Pocos juegos, bien hechos.', section)


class Build(Case):
    def test_one_game_all_its_pages(self):
        self.t.game('uno', {'name': 'Uno', 'tagline': 'Una línea.'}, POLICY)
        self.assertEqual(self.t.build(), ['/', '/juegos/uno/', '/juegos/uno/privacidad/', '/en/', '/en/games/uno/', '/en/games/uno/privacy/'])
        self.assertIn('<title>Uno · Tero Games</title>', self.t.read('juegos/uno/index.html'))
        self.assertIn('<link rel="canonical" href="https://terogames.dev/juegos/uno/privacidad/">', self.t.read('juegos/uno/privacidad/index.html'))
        self.assertNotIn('<script', self.t.read('juegos/uno/privacidad/index.html'))
        site = self.t.read('sitemap.xml')
        for url in ('https://terogames.dev/', 'https://terogames.dev/juegos/uno/', 'https://terogames.dev/juegos/uno/privacidad/',
                    'https://terogames.dev/en/', 'https://terogames.dev/en/games/uno/', 'https://terogames.dev/en/games/uno/privacy/'):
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

    def test_a_lone_comparison_loads_the_script(self):
        for n in ('a.png', 'b.png'):
            self.t.image('cmp', n)
        self.t.game('cmp', {'scenes': [{'title': 'a', 'compare': {'before': 'a.png', 'after': 'b.png'}}]})
        self.t.build()
        page = self.t.read('juegos/cmp/index.html')
        self.assertIn('carousel.js', page)
        self.assertNotIn('data-car=', page)
        self.assertIn('data-ba', page)

    def test_the_scroll_is_the_browsers(self):
        """Screen-by-screen scroll was rejected by the owner (MADR 0009)."""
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
        self.assertEqual(self.t.build(), ['/', '/juegos/uno/', '/juegos/dos/', '/en/', '/en/games/uno/', '/en/games/dos/'])
        uno = self.t.read('juegos/uno/index.html')
        self.assertIn('<a class="mg" href="/juegos/dos/">', uno)
        self.assertNotIn('class="mg" href="/juegos/uno/"', uno)
        self.assertNotIn('Idea', uno)
        self.assertIn('Idea', self.t.read('index.html'))
        self.assertFalse((self.t.root / 'juegos' / 'idea').exists())
        self.assertIn('<a class="mg" href="/en/games/dos/">', self.t.read('en/games/uno/index.html'))

    def test_prune(self):
        self.t.game('uno', {}, POLICY)
        self.t.game('dos', {}, POLICY)
        self.t.build()
        (self.t.root / 'juegos' / 'dos' / 'notes.txt').write_text('mine', encoding='utf-8')
        (self.t.data / 'uno.json').unlink()
        (self.t.data / 'dos.json').unlink()
        self.t.game('tres', {})
        self.assertEqual(self.t.build(), ['/', '/juegos/tres/', '/en/', '/en/games/tres/'])
        self.assertFalse((self.t.root / 'juegos' / 'uno').exists())
        self.assertFalse((self.t.root / 'en' / 'games' / 'uno').exists())
        self.assertFalse((self.t.root / 'en' / 'games' / 'dos').exists())
        self.assertFalse((self.t.root / 'juegos' / 'dos' / 'index.html').exists())
        self.assertTrue((self.t.root / 'juegos' / 'dos' / 'notes.txt').exists())
        self.assertNotIn('/juegos/uno/', self.t.read('sitemap.xml'))

    def test_policy_removed_prunes_only_the_policy(self):
        self.t.game('uno', {}, POLICY)
        self.t.build()
        self.t.game('uno', {})
        self.assertEqual(self.t.build(), ['/', '/juegos/uno/', '/en/', '/en/games/uno/'])
        self.assertTrue((self.t.root / 'juegos' / 'uno' / 'index.html').exists())
        self.assertFalse((self.t.root / 'juegos' / 'uno' / 'privacidad').exists())
        self.assertFalse((self.t.root / 'en' / 'games' / 'uno' / 'privacy').exists())
        self.assertNotIn('Ver política', self.t.read('juegos/uno/index.html'))

    def test_lastmod_moves_only_when_the_page_changes(self):
        self.t.game('uno', {'name': 'Uno', 'order': 1})
        self.t.game('dos', {'name': 'Dos', 'order': 2, 'page': False})
        self.t.build('2026-12-01')
        first = self.t.read('sitemap.xml')
        self.assertEqual(first.count('<lastmod>2026-12-01</lastmod>'), 4)
        self.t.build('2026-12-05')
        self.assertEqual(self.t.read('sitemap.xml'), first)
        self.t.game('dos', {'name': 'Dos nuevo', 'order': 2, 'page': False})
        self.t.build('2026-12-09')
        self.assertEqual(S.lastmods(self.t.root), {'https://terogames.dev/': '2026-12-09', 'https://terogames.dev/juegos/uno/': '2026-12-01',
                                                   'https://terogames.dev/en/': '2026-12-09', 'https://terogames.dev/en/games/uno/': '2026-12-01'})

    def test_broken_sitemap_is_rewritten(self):
        self.t.game('uno', {})
        (self.t.root / 'sitemap.xml').write_bytes(b'\xff\xfe not xml')
        self.t.build('2026-12-01')
        self.assertEqual(len(S.lastmods(self.t.root)), 4)

    def test_bad_files_do_not_stop_the_build(self):
        self.t.game('roto', text='{{{')
        self.t.game('Mal Nombre', {})
        self.t.game('raro', {'scenes': 'x', 'ficha': 3, 'trailer': [], 'captures': {'a': 1}}, '<h2></h2>')
        self.t.game('sano', {'name': 'Sano'})
        self.assertEqual(self.t.build(), ['/', '/juegos/raro/', '/juegos/sano/', '/en/', '/en/games/raro/', '/en/games/sano/'])

    def test_no_games_at_all(self):
        self.assertEqual(self.t.build(), ['/', '/en/'])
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
    PAGES = ('index.html', 'juegos/uno/index.html', 'juegos/uno/privacidad/index.html')

    def year(self, env, now=datetime.datetime(2031, 6, 1, tzinfo=datetime.timezone.utc)):
        return site_page.site_year(env, now, self.t.warnings.append)

    def test_clock_in_utc_without_override(self):
        self.assertEqual(self.year({}), 2031)
        self.assertEqual(self.year({'SITE_YEAR': '  '}), 2031)
        # Already January 1 in UTC.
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


class Skeleton(HTMLParser):
    """What check.py compares between two languages: tag, class and id, in order."""

    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a.get('class', ''), a.get('id', '')))


FULL = {'name': 'Uno', 'status': 'Publicado', 'genre': 'Sopa', 'tagline': 'Una línea.', 'closing': 'Pasa.',
        'description': ['Uno.', 'Dos.'], 'ficha': {'plataforma': 'Android', 'idioma': 'Español'},
        'scenes': [{'title': 'Juega', 'text': 'Así.'}, {'title': 'Gana', 'text': 'Más.'}],
        'privacy': {'updated': '2026-11-27', 'summary': [{'icon': 'phone', 'text': 'Nada.'}]},
        'en': {'name': 'Uno', 'genre': 'Word search', 'tagline': 'One line.', 'closing': 'Come in.', 'description': ['One.', 'Two.'],
               'ficha': {'plataforma': 'Android', 'idioma': 'Spanish'},
               'scenes': [{'title': 'Play', 'text': 'Like so.'}, {'title': 'Win', 'text': 'More.'}],
               'privacy': {'summary': [{'text': 'Nothing.'}],
                           'sections': [{'title': 'Who we are', 'html': '<p>Tero Games.</p>'}, {'title': 'Contact', 'html': ['<p>Write to us.</p>']}]}}}


class Languages(Case):
    def en(self, obj, policy=POLICY):
        self.t.game('uno', obj, policy)
        return next(g for g in GM.load(self.t.data, self.t.assets, self.t.warnings.append, 'en') if g['slug'] == 'uno')

    def test_routes(self):
        g = {'slug': 'uno'}
        self.assertEqual((GM.route(g), GM.privacy_route(g)), ('/juegos/uno/', '/juegos/uno/privacidad/'))
        self.assertEqual((GM.route(g, 'en'), GM.privacy_route(g, 'en')), ('/en/games/uno/', '/en/games/uno/privacy/'))
        self.assertEqual(GM.route({'slug': 'uno', 'lang': 'en'}), '/en/games/uno/')
        self.assertEqual(GM.route(g, 'fr'), '/juegos/uno/')
        self.assertEqual((LG.home('es'), LG.home('en'), LG.home(None)), ('/', '/en/', '/'))

    def test_the_english_block_is_read(self):
        g = self.en(FULL)
        self.assertEqual((g['lang'], g['name'], g['genre'], g['tagline'], g['closing']), ('en', 'Uno', 'Word search', 'One line.', 'Come in.'))
        self.assertEqual(g['status'], 'Out now')
        self.assertEqual(g['description'], ['One.', 'Two.'])
        self.assertEqual(g['ficha'], [('Genre', 'Word search'), ('Platform', 'Android'), ('Language', 'Spanish')])
        self.assertEqual([(s['title'], s['text']) for s in g['scenes']], [('Play', 'Like so.'), ('Win', 'More.')])
        p = g['privacy']
        self.assertEqual(p['updated'], 'Last updated: November 27, 2026.')
        self.assertEqual(p['subtitle'], 'Uno, an Android game by Tero Games.')
        self.assertEqual(p['summary'], [('phone', 'Nothing.')])
        self.assertEqual([t for _, t, _ in p['sections']], ['Who we are', 'Contact'])
        self.assertFalse(p['fallback'])
        self.assertEqual(self.t.warnings, [])

    def test_the_spanish_reads_no_english(self):
        self.t.game('uno', FULL, POLICY)
        g = self.t.load()[0]
        self.assertEqual((g['lang'], g['genre'], g['status']), ('es', 'Sopa', 'Publicado'))
        self.assertEqual(g['ficha'][0], ('Género', 'Sopa'))

    def test_no_english_block_is_the_spanish_with_one_warning(self):
        g = self.en({'name': 'Uno', 'genre': 'Sopa', 'tagline': 'Una línea.', 'description': ['Uno.']})
        self.assertEqual((g['genre'], g['tagline'], g['description']), ('Sopa', 'Una línea.', ['Uno.']))
        self.assertEqual(len(self.t.warnings), 1)
        self.assertTrue(self.warned('no "en" block'))
        self.assertTrue(g['privacy']['fallback'])
        self.assertEqual(g['status'], 'Coming soon')

    def test_a_broken_english_block(self):
        for bad in ('x', 3, [], True):
            self.t.warnings.clear()
            g = self.en({'genre': 'Sopa', 'en': bad})
            self.assertEqual(g['genre'], 'Sopa', bad)
            self.assertTrue(self.warned('a broken "en" block'), bad)

    def test_missing_or_wrong_fields_fall_back_with_a_warning(self):
        g = self.en({'genre': 'Sopa', 'tagline': 'Una.', 'en': {'genre': 7}})
        self.assertEqual((g['genre'], g['tagline']), ('Sopa', 'Una.'))
        self.assertTrue(self.warned('uno [en]: "genre" is not text'))
        self.assertTrue(self.warned('uno [en]: no "tagline", the Spanish one is used'))

    def test_statuses_translate_themselves(self):
        for es, en in GM.STATUS_EN.items():
            self.assertEqual(self.en({'status': es, 'en': {}})['status'], en)
        self.assertEqual(self.en({'status': 'Casi listo', 'en': {}})['status'], 'Casi listo')
        self.assertTrue(self.warned('no "status"'))
        self.assertEqual(self.en({'status': 'Casi listo', 'en': {'status': 'Nearly there'}})['status'], 'Nearly there')

    def test_english_never_adds_a_part_the_spanish_lacks(self):
        """Both languages share their markup, element for element (check.py)."""
        g = self.en({'en': {'tagline': 'Only in English.', 'description': ['One.'], 'scenes': [{'title': 'Play'}], 'ficha': {'edad': '12+'}}})
        self.assertEqual((g['tagline'], g['description'], g['scenes'], g['ficha']), ('', [], [], []))
        self.assertTrue(self.warned('"tagline" has no Spanish'))

    def test_counts_follow_the_spanish(self):
        g = self.en({'description': ['Uno.', 'Dos.'], 'scenes': [{'title': 'A', 'capture': 'a.png'}, {'title': 'B'}],
                     'en': {'description': ['One.', 'Two.', 'Three.'], 'scenes': [{'title': 'X'}, 'bad', {'title': 'Z'}]}})
        self.assertEqual(g['description'], ['One.', 'Two.'])
        self.assertTrue(self.warned('1 description paragraph(s) more'))
        self.assertEqual([s['title'] for s in g['scenes']], ['X', 'B'])
        self.assertTrue(self.warned('scene 2 title'))
        self.assertTrue(self.warned('1 scene(s) more'))
        g = self.en({'description': ['Uno.', 'Dos.'], 'en': {'description': 'One.'}})
        self.assertEqual(g['description'], ['One.', 'Dos.'])

    def test_captures_are_shared(self):
        for n in ('a.png', 'b.png', 'c.png'):
            self.t.image('uno', n)
        g = self.en({'captures': ['a.png'], 'scenes': [{'title': 'A', 'capture': 'b.png', 'compare': {'before': 'b.png', 'after': 'c.png'}}],
                     'en': {'captures': [], 'scenes': [{'title': 'X', 'capture': 'zzz.png'}]}})
        self.assertEqual(g['captures'][0], '/assets/games/uno/a.png')
        self.assertEqual(g['scenes'][0]['img'], '/assets/games/uno/b.png')
        self.assertEqual(g['scenes'][0]['compare']['after'], '/assets/games/uno/c.png')

    def test_policy_falls_back_to_the_spanish_marked_as_spanish(self):
        g = self.en({'en': {'privacy': {'subtitle': 'Custom.'}}})
        p = g['privacy']
        self.assertEqual([t for _, t, _ in p['sections']], ['Quiénes somos', 'Contacto'])
        self.assertTrue(p['fallback'])
        self.assertEqual(p['subtitle'], 'Custom.')
        self.assertTrue(self.warned('no privacy "sections"'))
        body = priv.p1(p, back='/en/games/uno/', lang='en')[1]
        self.assertIn('<div class="main sheet pv" lang="es">', body)
        self.assertNotIn('lang="es">', priv.p1(self.en(FULL)['privacy'], lang='en')[1].replace('hreflang="es" lang="es"', ''))

    def test_policy_section_count_mismatch_warns(self):
        self.en({'en': {'privacy': {'sections': [{'title': 'Only', 'html': '<p>x</p>'}]}}})
        self.assertTrue(self.warned('the policy has 1 section(s) and the Spanish 2'))

    def test_english_policy_page_says_the_spanish_prevails(self):
        g = self.en(FULL)
        alt = {'es': '/juegos/uno/privacidad/', 'en': '/en/games/uno/privacy/'}
        body = priv.p1(g['privacy'], back='/en/games/uno/', lang='en', alt=alt)[1]
        self.assertIn('Translated from the <a class="lnk" href="/juegos/uno/privacidad/" lang="es" hreflang="es">Spanish version</a>, which prevails if the two differ.', body)
        for part in ('Privacy policy', 'In a nutshell', 'Contents', 'Back to the game', 'All games', '>W</text>'):
            self.assertIn(part, body)
        es = priv.p1(self.one(FULL, POLICY)['privacy'], back='/juegos/uno/', alt=alt)[1]
        self.assertIn('>O</text>', es)

    def test_switch(self):
        sw = LG.switch('en', {'es': '/juegos/uno/', 'en': '/en/games/uno/'})
        self.assertIn('<a href="/juegos/uno/" hreflang="es" lang="es" aria-label="Español">ES</a>', sw)
        self.assertIn('<a href="/en/games/uno/" hreflang="en" lang="en" aria-label="English" aria-current="page">EN</a>', sw)
        self.assertEqual(sw.count('aria-current'), 1)
        self.assertIn('aria-label="Language"', sw)
        for bad in (None, 'x', {'es': None}, {'fr': '/fr/'}):
            out = LG.switch('es', bad)
            self.assertEqual(out.count('href="#"'), 2, bad)
            self.assertIn('lang="es" aria-label="Español" aria-current="page"', out)
        self.assertIn('aria-current="page">ES', LG.switch('klingon'))
        self.assertIn('.lsw', LG.CSS)
        self.assertIn(':focus-visible', LG.CSS)

    def test_the_boards_draw_the_switch(self):
        for body in (w3.BODY, g3.page()[1], priv.p1()[1]):
            self.assertIn('class="lsw"', body)
            self.assertIn('aria-current="page">ES</a>', body)

    def test_built_pages_in_both_languages(self):
        self.t.game('uno', FULL, POLICY)
        self.t.build()
        pages = {'index.html': 'en/index.html', 'juegos/uno/index.html': 'en/games/uno/index.html',
                 'juegos/uno/privacidad/index.html': 'en/games/uno/privacy/index.html'}
        for es, en in pages.items():
            a, b = self.t.read(es), self.t.read(en)
            self.assertIn('<html lang="es">', a)
            self.assertIn('<html lang="en">', b)
            self.assertIn('<meta property="og:locale" content="en_US">', b)
            for page in (a, b):
                self.assertIn(f'<link rel="alternate" hreflang="es" href="https://terogames.dev/{es[:-10]}">', page)
                self.assertIn(f'<link rel="alternate" hreflang="en" href="https://terogames.dev/{en[:-10]}">', page)
                self.assertIn(f'<link rel="alternate" hreflang="x-default" href="https://terogames.dev/{es[:-10]}">', page)
                self.assertIn(f'<a href="/{es[:-10]}" hreflang="es" lang="es"', page)
                self.assertIn(f'<a href="/{en[:-10]}" hreflang="en" lang="en"', page)
            self.assertIn('aria-label="Español" aria-current="page"', a)
            self.assertIn('aria-label="English" aria-current="page"', b)
            self.assertEqual(Skeleton(a).tags, Skeleton(b).tags, en)
        self.assertNotIn('<script', self.t.read('en/games/uno/privacy/index.html'))
        landing = self.t.read('en/index.html')
        self.assertIn('Dive in', landing)
        self.assertIn('href="/en/games/uno/"', landing)
        self.assertNotIn('Sumérgete', landing)
        self.assertIn('Made in Uruguay', landing)
        game = self.t.read('en/games/uno/index.html')
        self.assertIn('href="/en/games/uno/privacy/">Read the policy', game)
        self.assertIn('<a href="/en/">All games</a>', game)
        self.assertIn('Read in English', self.t.read('juegos/uno/privacidad/index.html'))

    def test_a_partial_translation_keeps_the_markup_the_same(self):
        self.t.game('uno', dict(FULL, en={'genre': 'Word search'}), POLICY)
        self.t.build()
        for es, en in (('juegos/uno/index.html', 'en/games/uno/index.html'), ('juegos/uno/privacidad/index.html', 'en/games/uno/privacy/index.html')):
            self.assertEqual(Skeleton(self.t.read(es)).tags, Skeleton(self.t.read(en)).tags, en)

    def test_a_shared_warning_is_said_once(self):
        self.t.game('uno', {'captures': ['missing.png'], 'en': {}})
        self.t.build()
        self.assertEqual(sum('missing.png' in w for w in self.t.warnings), 1)

    def test_english_badge(self):
        self.t.game('uno', {'play_url': 'https://play.google.com/store/apps/details?id=x'})
        self.t.build()
        es, en = self.t.read('juegos/uno/index.html'), self.t.read('en/games/uno/index.html')
        self.assertIn('<img src="/assets/img/google-play-badge-en.png" width="230" height="89" alt="Get it on Google Play">', en)
        self.assertIn('Google Play and the Google Play logo are trademarks of Google LLC.', en)
        self.assertNotIn('badge-es', en)
        self.assertIn('google-play-badge-es.png', es)
        self.assertIn('.gp img{position:relative;display:block;width:auto;height:89px}', en)
        png = (pg.HERE.parent.parent / gsite.BADGES['en'].lstrip('/')).read_bytes()
        self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n')
        self.assertEqual(png[16:24], (646).to_bytes(4, 'big') + (250).to_bytes(4, 'big'))


class Copy(Case):
    VOSEO = ('Sumergite', 'Escribinos', 'mandás', 'podés', 'querés', 'tenés', 'Jugás', 'hacés', 'Pasá', 'pasá', ' sos ', 'creés', 'dirigite', ' acá')

    def test_no_voseo_on_the_boards_or_the_pages(self):
        self.t.game('uno', FULL, POLICY)
        self.t.build()
        texts = [w3.BODY, g3.page()[1], priv.p1()[1], self.t.read('index.html'), self.t.read('juegos/uno/index.html'),
                 self.t.read('juegos/uno/privacidad/index.html')]
        data = (pg.HERE.parent.parent / 'data' / 'games' / 'don-nestor.json')
        if data.is_file():
            texts.append(data.read_text(encoding='utf-8'))
        for text in texts:
            for word in self.VOSEO:
                self.assertNotIn(word, text)

    def test_six_values_with_the_new_two(self):
        self.assertEqual([k for k, *_ in w3.ITEMS], ['mano', 'historias', 'atencion', 'agilidad', 'memoria', 'uruguay'])
        self.assertEqual(set(icons.BADGES), {k for k, *_ in w3.ITEMS})
        for body in (w3.BODY, w3.body('en')):
            self.assertEqual(body.count('class="psi q'), 6)
            self.assertNotIn('Cozy', body)
            self.assertNotIn('Relax', body)
        self.assertIn('>Hecho a mano</h4>', w3.BODY)
        self.assertIn('>Historias</h4>', w3.BODY)
        self.assertIn('>Handmade</h4>', w3.body('en'))
        self.assertIn('>Stories</h4>', w3.body('en'))

    def test_badges_have_a_still_pose(self):
        """Animations are paused under reduced motion, so the first frame must show the whole drawing."""
        self.assertIn('@keyframes icdr{0%,62%{stroke-dashoffset:0;opacity:1}', icons.CSS)
        self.assertIn('@keyframes icpg{0%,35%{transform:scaleX(1)}', icons.CSS)


if __name__ == '__main__':
    unittest.main()
