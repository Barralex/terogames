"""Builds the site from data/games/: the landing, a page per game, its policy, and sitemap.xml.

    python design/gen/sitegen.py

One JSON file is one game (data/README.md). Nothing here names a game: add a file and its bottle,
its pages and its sitemap entries appear; remove it and they go. build.py runs this after the boards.
See docs/decisions/0008-one-json-file-per-game.md.
"""
import datetime
import pathlib
import re

import games as GM
import gsite as G
import site_page
import w3
import g3
import priv

PRIORITY = {'landing': '1.0', 'game': '0.8', 'privacy': '0.4'}


def lastmods(root):
    """The lastmod of every address the sitemap on disk lists. No sitemap, or a broken one: none."""
    try:
        text = (pathlib.Path(root) / 'sitemap.xml').read_text(encoding='utf-8')
    except (OSError, ValueError):
        return {}
    return dict(re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>(\d{4}-\d{2}-\d{2})</lastmod>', text))


def write_sitemap(root, entries, today):
    """entries: (route, priority, changed). A page that did not change keeps the date it had."""
    old = lastmods(root)
    o = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for route, priority, changed in entries:
        url = site_page.BASE + route
        day = today if changed or url not in old else old[url]
        o += ['  <url>', f'    <loc>{url}</loc>', f'    <lastmod>{day}</lastmod>', f'    <priority>{priority}</priority>', '  </url>']
    o.append('</urlset>')
    (pathlib.Path(root) / 'sitemap.xml').write_text('\n'.join(o) + '\n', encoding='utf-8', newline='\n')


def prune(root, keep):
    """Removes the pages of games that are gone. keep: the files, relative to root, this build wrote.
    Only index.html files under juegos/ are touched, and a folder only once it is empty."""
    base = pathlib.Path(root) / 'juegos'
    gone = []
    if not base.is_dir():
        return gone
    for f in sorted(base.glob('*/index.html')) + sorted(base.glob('*/privacidad/index.html')):
        rel = f.relative_to(root).as_posix()
        if rel in keep:
            continue
        f.unlink()
        gone.append(rel)
        for d in (f.parent, f.parent.parent):
            if d != base and d.is_dir() and not any(d.iterdir()):
                d.rmdir()
    return gone


def build(data=GM.DATA, assets=GM.ASSETS, root=site_page.ROOT, today=None, warn=GM._say, year=None):
    """Writes every page. Returns the routes it wrote, in sitemap order.
    year: the one of the footer line; by default the build clock in UTC or SITE_YEAR (site_page.site_year)."""
    today = today or datetime.date.today().isoformat()
    year = site_page.site_year(warn=warn) if year is None else year
    games = GM.load(data, assets, warn)
    paged = [g for g in games if g['page']]
    for g in games:
        g['href'] = GM.route(g) if g['page'] else None

    entries = []
    css, body = w3.landing(games)
    entries.append(('/', PRIORITY['landing'], site_page.emit('/', 'Tero Games', w3.LEAD, css, body, carousel=w3.CAR_MS, root=root, year=year)))

    for g in paged:
        policy = g['privacy']
        more = [{'href': o['href'], 'name': o['name'], 'img': o['bottle']['img'], 'focus': o['bottle']['focus']} for o in paged if o is not g]
        css, body = g3.page(g, privacy=GM.privacy_route(g) if policy else None, more=more)
        ms = g3.carousel(g)
        changed = site_page.emit(GM.route(g), f'{g["title"]} · Tero Games', g['desc'] or w3.LEAD, G.all_css(css), body,
                                 carousel=ms, script=bool(g['trailer']), root=root, year=year)
        entries.append((GM.route(g), PRIORITY['game'], changed))
        if policy:
            css, body = priv.p1(policy, back=GM.route(g))
            changed = site_page.emit(GM.privacy_route(g), f'{priv.TITLE} · Tero Games', policy['desc'], G.all_css(css), body, root=root, year=year)
            entries.append((GM.privacy_route(g), PRIORITY['privacy'], changed))

    for rel in prune(root, {site_page.file_of(r) for r, _, _ in entries}):
        print('removed', rel)
    write_sitemap(root, entries, today)
    print('ok sitemap.xml', len(entries))
    return [r for r, _, _ in entries]


if __name__ == '__main__':
    build()
