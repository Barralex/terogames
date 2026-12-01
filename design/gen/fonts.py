"""Copies the fonts the boards load from Google Fonts into assets/fonts/, so the site serves them itself.

    python design/gen/fonts.py

The boards ask Google for Caveat, Fredoka and Outfit (gsite.FONTS). This asks for the same families
and weights, keeps the latin and latin-ext files (the copy is Spanish), saves them under stable names
and writes assets/fonts/fonts.css with the same @font-face rules pointing at them. It also saves each
family's licence (SIL Open Font License 1.1). Run it again only to refresh the files. See
docs/decisions/0004-serve-the-fonts-from-the-site.md.
"""
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
OUT = ROOT / 'assets' / 'fonts'
CSS_URL = ('https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&family=Fredoka:wght@600;700'
           '&family=Outfit:wght@400;500;600;700;800&display=swap')
# A browser user agent, or Google answers with TTF instead of WOFF2.
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
SUBSETS = ('latin', 'latin-ext')
LICENCES = {'caveat': 'https://raw.githubusercontent.com/google/fonts/main/ofl/caveat/OFL.txt',
            'fredoka': 'https://raw.githubusercontent.com/google/fonts/main/ofl/fredoka/OFL.txt',
            'outfit': 'https://raw.githubusercontent.com/google/fonts/main/ofl/outfit/OFL.txt'}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30) as r:
        return r.read()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    css = get(CSS_URL).decode('utf-8')
    blocks = re.findall(r'/\* ([\w-]+) \*/\s*(@font-face\s*\{.*?\})', css, re.S)
    names = {}       # remote url -> local file name; the variable fonts share one file across weights
    out = []
    for subset, block in blocks:
        if subset not in SUBSETS:
            continue
        family = re.search(r"font-family: '([^']+)'", block).group(1).lower()
        weight = re.search(r'font-weight: (\d+)', block).group(1)
        url = re.search(r'src: url\((https://[^)]+\.woff2)\)', block).group(1)
        if url not in names:
            name = f'{family}-{subset}.woff2'
            if name in names.values():
                name = f'{family}-{subset}-{weight}.woff2'
            names[url] = name
            (OUT / name).write_bytes(get(url))
        out.append(f'/* {subset} */\n' + block.replace(url, names[url]))
    (OUT / 'fonts.css').write_text('/* Caveat, Fredoka and Outfit, from Google Fonts, served by the site. Written by design/gen/fonts.py. */\n'
                                   + '\n'.join(out) + '\n', encoding='utf-8', newline='\n')
    for family, url in LICENCES.items():
        (OUT / f'{family}-OFL.txt').write_bytes(get(url))
    print('ok', len(out), 'faces,', len(names), 'files')


main()
