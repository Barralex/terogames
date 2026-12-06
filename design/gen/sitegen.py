"""Builds the site pages and sitemap.xml from data/games/ (MADR 0008)."""
import datetime
import pathlib
import re

import games as GM
import lang as LG
import gsite as G
import ld as LD
import site_page
import w3
import g3
import priv

PRIORITY = {'landing': '1.0', 'game': '0.8', 'privacy': '0.4'}


def lastmods(root):
    try:
        text = (pathlib.Path(root) / 'sitemap.xml').read_text(encoding='utf-8')
    except (OSError, ValueError):
        return {}
    return dict(re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>(\d{4}-\d{2}-\d{2})</lastmod>', text))


def write_sitemap(root, entries, today):
    """A page that did not change keeps its old lastmod."""
    old = lastmods(root)
    o = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for route, priority, changed in entries:
        url = site_page.BASE + route
        day = today if changed or url not in old else old[url]
        o += ['  <url>', f'    <loc>{url}</loc>', f'    <lastmod>{day}</lastmod>', f'    <priority>{priority}</priority>', '  </url>']
    o.append('</urlset>')
    (pathlib.Path(root) / 'sitemap.xml').write_text('\n'.join(o) + '\n', encoding='utf-8', newline='\n')


def prune(root, keep):
    """Removes the pages of games that are gone; touches nothing but the index.html files of game pages."""
    gone = []
    for lang in LG.LANGS:
        base = pathlib.Path(root) / LG.home(lang).strip('/') / LG.GAMES[lang]
        if not base.is_dir():
            continue
        for f in sorted(base.glob('*/index.html')) + sorted(base.glob(f'*/{LG.PRIVACY[lang]}/index.html')):
            rel = f.relative_to(root).as_posix()
            if rel in keep:
                continue
            f.unlink()
            gone.append(rel)
            for d in (f.parent, f.parent.parent):
                if d != base and d.is_dir() and not any(d.iterdir()):
                    d.rmdir()
    return gone


def quiet_twice(warn):
    """Both languages read the same files: a warning about a shared field is said once."""
    seen = set()

    def say(m):
        plain = re.sub(r'^(\S+) \[[a-z]{2}\]', lambda x: x.group(1), m)
        if m in seen or plain in seen:
            return
        seen.add(m)
        warn(m)
    return say


def build(data=GM.DATA, assets=GM.ASSETS, root=site_page.ROOT, today=None, warn=GM._say, year=None):
    today = today or datetime.date.today().isoformat()
    year = site_page.site_year(warn=warn) if year is None else year
    say = quiet_twice(warn)
    entries = []
    for lang in LG.LANGS:
        games = GM.load(data, assets, say, lang)
        paged = [g for g in games if g['page']]
        for g in games:
            g['href'] = GM.route(g) if g['page'] else None
        home = {k: LG.home(k) for k in LG.LANGS}

        css, body = w3.landing(games, lang, home)
        entries.append((home[lang], PRIORITY['landing'], site_page.emit(home[lang], w3.COPY[lang]['seo_title'], w3.COPY[lang]['seo_desc'], css, body, carousel=w3.CAR_MS,
                                                                       root=root, year=year, lang=lang, alt=home, data=LD.landing(lang))))
        for g in paged:
            policy = g['privacy']
            here = {k: GM.route(g, k) for k in LG.LANGS}
            more = [{'href': o['href'], 'name': o['name'], 'img': o['bottle']['img'], 'focus': o['bottle']['focus']} for o in paged if o is not g]
            css, body = g3.page(g, privacy=GM.privacy_route(g) if policy else None, more=more, lang=lang, alt=here)
            ms = g3.carousel(g)
            changed = site_page.emit(here[lang], g['page_title'], g['desc'] or w3.COPY[lang]['lead'], G.all_css(css), body,
                                     carousel=ms, script=bool(g['trailer']) or any(s.get('compare') for s in g['scenes']),
                                     root=root, year=year, lang=lang, alt=here, data=LD.game(g['facts'], here[lang], lang))
            entries.append((here[lang], PRIORITY['game'], changed))
            if policy:
                there = {k: GM.privacy_route(g, k) for k in LG.LANGS}
                css, body = priv.p1(policy, back=here[lang], lang=lang, alt=there)
                changed = site_page.emit(there[lang], f'{priv.TXT[lang]["title"]} · Tero Games', policy['desc'], G.all_css(css), body,
                                         root=root, year=year, lang=lang, alt=there)
                entries.append((there[lang], PRIORITY['privacy'], changed))

    for rel in prune(root, {site_page.file_of(r) for r, _, _ in entries}):
        print('removed', rel)
    write_sitemap(root, entries, today)
    print('ok sitemap.xml', len(entries))
    return [r for r, _, _ in entries]


if __name__ == '__main__':
    build()
