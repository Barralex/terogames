#!/usr/bin/env python3
"""Pre-deploy checks. A failure blocks the deploy, so a broken build never replaces the live site."""

import glob
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

# The first one is x-default. A language lives under its prefix, with its own words for the game
# folders: juegos/<slug>/privacidad/ in Spanish is en/games/<slug>/privacy/ in English (MADR 0011).
LANGS = {
    "": {"lang": "es", "hreflang": "es", "games": "juegos", "privacy": "privacidad"},
    "en/": {"lang": "en", "hreflang": "en", "games": "games", "privacy": "privacy"},
}
GAMES_DATA = "data/games"
GAMES_DIR = "juegos"
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Pages kept out of search, such as a 404.
UTILITY_PAGES = []
# Inline SVG is heavy as text but gzips well (landing 540 KB, 102 KB gzipped).
MAX_PAGE_BYTES = 600 * 1024
# Search results cut a title near 60 characters and a description near 160 (CLAUDE.md, "SEO").
TITLE_SOFT, TITLE_HARD = 60, 70
DESC_SOFT = 160

# Pages ignores CNAME on an artifact deploy, but it still wins here.
SITE_BASE = "https://terogames.dev/"

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

problems = []
notes = []
warnings = []


def fail(msg):
    problems.append(msg)


def note(msg):
    notes.append(msg)


def warn(msg):
    warnings.append(msg)


class Doc(HTMLParser):
    """Collects tag nesting, local references and meta tags."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.refs = []
        self.meta = {}
        self.unbalanced = []
        self.lang = ""
        self.canonical = ""
        self.alternates = {}
        self.skeleton = []
        self.ld = []
        self.in_ld = False
        self.title = None

    def handle_startendtag(self, tag, attrs):
        self.collect(tag, attrs)

    def handle_starttag(self, tag, attrs):
        self.collect(tag, attrs)
        if tag == "title" and self.title is None:
            self.title = ""
        if tag == "script" and dict(attrs).get("type") == "application/ld+json":
            self.in_ld = True
            self.ld.append(("", self.getpos()[0]))
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_data(self, data):
        if self.stack and self.stack[-1][0] == "title":
            self.title += data
        if self.in_ld:
            text, line = self.ld[-1]
            self.ld[-1] = (text + data, line)

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_ld = False
        if tag in VOID:
            return
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
        elif any(t == tag for t, _ in self.stack):
            while self.stack and self.stack[-1][0] != tag:
                orphan, line = self.stack.pop()
                self.unbalanced.append("<%s> opened on line %d is never closed" % (orphan, line))
            if self.stack:
                self.stack.pop()
        else:
            self.unbalanced.append("</%s> on line %d closes nothing" % (tag, self.getpos()[0]))

    def collect(self, tag, attrs):
        a = dict(attrs)
        self.skeleton.append((tag, a.get("class", ""), a.get("id", ""), self.getpos()[0]))
        if tag == "html":
            self.lang = a.get("lang", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        if tag == "link" and a.get("rel") == "alternate" and a.get("hreflang"):
            self.alternates[a["hreflang"]] = a.get("href", "")
        if tag == "meta":
            key = a.get("property") or a.get("name")
            if key:
                self.meta[key] = a.get("content", "")
        for attr in ("src", "href"):
            if a.get(attr):
                self.refs.append((tag, attr, a[attr], self.getpos()[0]))


def expected_base():
    if os.path.exists("CNAME"):
        host = open("CNAME", encoding="utf-8").read().strip()
        if host:
            return "https://%s/" % host
    if SITE_BASE:
        return SITE_BASE
    slug = os.environ.get("GITHUB_REPOSITORY", "")
    if "/" in slug:
        owner, repo = slug.split("/", 1)
        return "https://%s.github.io/%s/" % (owner.lower(), repo)
    return ""


def local_path(url, base):
    if url.startswith(base) and base:
        return url[len(base):].split("?")[0].split("#")[0]
    path = urlparse(url).path.lstrip("/")
    parts = [p for p in path.split("/") if p]
    slug = os.environ.get("GITHUB_REPOSITORY", "")
    repo = slug.split("/")[-1] if slug else os.path.basename(os.getcwd())
    if parts and repo and parts[0] == repo:
        parts = parts[1:]
    return "/".join(parts)


def games_dir(prefix):
    return prefix + LANGS[prefix]["games"]


def counterpart(kind, slug, prefix):
    """kind is "home", "game" or "privacy"."""
    lang = LANGS[prefix]
    if kind == "home":
        return prefix + "index.html"
    folder = "%s%s/%s/" % (prefix, lang["games"], slug)
    if kind == "privacy":
        folder += lang["privacy"] + "/"
    return folder + "index.html"


def discover_pages():
    """Pages are read from the tree because sitegen.py builds them from data/games/; each group is one page in every language."""
    found = [("home", "")]
    for slug in sorted(os.listdir(GAMES_DIR)) if os.path.isdir(GAMES_DIR) else []:
        for kind in ("game", "privacy"):
            if os.path.isfile(counterpart(kind, slug, "")):
                found.append((kind, slug))
    return [(kind, {counterpart(kind, slug, prefix): lang for prefix, lang in LANGS.items()}) for kind, slug in found]


def check_games():
    for prefix in LANGS:
        check_games_in(prefix)


def check_games_in(prefix):
    folder = games_dir(prefix)
    with_page = set()
    for path in sorted(glob.glob(GAMES_DATA + "/*.json")):
        slug = os.path.splitext(os.path.basename(path))[0]
        if not SLUG.match(slug):
            note("%s: not a slug, the build skips it" % path.replace("\\", "/"))
            continue
        try:
            with open(path, encoding="utf-8-sig") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            fail("%s: cannot be read as JSON (%s)" % (path.replace("\\", "/"), e))
            continue
        if isinstance(data, dict) and data.get("page") is False:
            continue
        with_page.add(slug)
        if prefix == "" and isinstance(data, dict):
            check_seo_fields(path.replace("\\", "/"), data)
        if not os.path.isfile("%s/%s/index.html" % (folder, slug)):
            fail("%s/%s.json has no built page in %s/: run python design/gen/build.py" % (GAMES_DATA, slug, folder))
    built = set(os.listdir(folder)) if os.path.isdir(folder) else set()
    for slug in sorted(built - with_page):
        fail("%s/%s/ has no %s/%s.json: run python design/gen/build.py" % (folder, slug, GAMES_DATA, slug))
    note("%s: %d game page(s) match %s" % (folder, len(with_page & built), GAMES_DATA))


def check_seo_fields(path, data):
    """Not fatal: the page falls back to its name and tagline, but search deserves the real wording."""
    en = data.get("en") if isinstance(data.get("en"), dict) else {}
    for key in ("seo_title", "seo_description"):
        for where, block in (("", data), ("en.", en)):
            v = block.get(key)
            if not isinstance(v, str) or not v.strip():
                warn("%s: no %s%s, the page falls back to its name or tagline" % (path, where, key))


def check_head(page, doc):
    title = (doc.title or "").strip()
    desc = doc.meta.get("description", "").strip()
    if not title:
        fail("%s: no <title>" % page)
    elif len(title) > TITLE_HARD:
        fail("%s: the title has %d characters, over %d: \"%s\"" % (page, len(title), TITLE_HARD, title))
    elif len(title) > TITLE_SOFT:
        warn("%s: the title has %d characters, search shows about %d" % (page, len(title), TITLE_SOFT))
    if not desc:
        fail("%s: no meta description" % page)
    elif len(desc) > DESC_SOFT:
        warn("%s: the description has %d characters, search shows about %d" % (page, len(desc), DESC_SOFT))
    if "\u2014" in title + desc:
        fail("%s: an em dash in the title or description" % page)


def main():
    check_games()
    for kind, group in discover_pages():
        docs = {}
        for page in group:
            doc = check_page(page)
            if doc:
                docs[page] = doc
                check_structured(page, doc, kind)
                check_head(page, doc)
        check_languages(docs, group)
        check_parity(docs, group)
    for page in UTILITY_PAGES:
        doc = check_page(page, social=False)
        if doc:
            check_utility(page, doc)
    report()


def check_utility(page, doc):
    if "noindex" not in doc.meta.get("robots", ""):
        fail("%s: needs <meta name=\"robots\" content=\"noindex\">" % page)
    if doc.canonical or doc.alternates:
        fail("%s: carries a canonical or hreflang, and it is not a page to index" % page)
    sitemap = open("sitemap.xml", encoding="utf-8").read() if os.path.exists("sitemap.xml") else ""
    if page in sitemap:
        fail("sitemap.xml lists %s, which is noindex" % page)
    for tag, attr, url, line in doc.refs:
        if not url.lower().startswith(("http://", "https://", "mailto:", "tel:", "data:", "#", "/")):
            fail("%s line %d: <%s %s=\"%s\"> is relative. This page is served at any address, "
                 "so it points from the root (\"/%s\")." % (page, line, tag, attr, url, url))
    note("%s stays out of search and points from the root" % page)


def page_url(page, base):
    folder = os.path.dirname(page).replace("\\", "/")
    return base + (folder + "/" if folder else "")


def check_languages(docs, group):
    """Google ignores hreflang unless every page lists the full set plus x-default."""
    base = expected_base()
    default = next(iter(group))
    expected = {group[page]["hreflang"]: page_url(page, base) for page in group}
    expected["x-default"] = page_url(default, base)

    sitemap = open("sitemap.xml", encoding="utf-8").read() if os.path.exists("sitemap.xml") else ""
    for page, doc in docs.items():
        url = page_url(page, base)
        if doc.lang != group[page]["lang"]:
            fail("%s: <html lang> is \"%s\", expected \"%s\"" % (page, doc.lang, group[page]["lang"]))
        if doc.canonical != url:
            fail("%s: canonical is \"%s\", expected %s" % (page, doc.canonical, url))
        if doc.meta.get("og:url") != url:
            fail("%s: og:url is \"%s\", expected %s" % (page, doc.meta.get("og:url", ""), url))
        if doc.alternates != expected:
            fail("%s: hreflang alternates are %s, expected %s"
                 % (page, sorted(doc.alternates.items()), sorted(expected.items())))
        if "<loc>%s</loc>" % url not in sitemap:
            fail("sitemap.xml does not list %s" % url)
    note("%s: %d language(s) verified (%s)" % (default, len(docs), ", ".join(sorted(expected))))


def ld_urls(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from ld_urls(v)
    elif isinstance(value, list):
        for v in value:
            yield from ld_urls(v)
    elif isinstance(value, str) and value.startswith("https://"):
        yield value


def check_structured(page, doc, kind):
    """JSON-LD (MADR 0012): the policy pages promise no scripts, the others describe themselves at their own address."""
    if kind == "privacy":
        if doc.ld:
            fail("%s: a policy page carries JSON-LD, and it promises no scripts" % page)
        return
    if not doc.ld:
        fail("%s: no JSON-LD. Run python design/gen/build.py" % page)
        return
    base = expected_base()
    for text, line in doc.ld:
        try:
            data = json.loads(text)
        except ValueError as e:
            fail("%s line %d: JSON-LD does not parse (%s)" % (page, line, e))
            continue
        nodes = data.get("@graph") if isinstance(data, dict) else None
        main = nodes[0] if isinstance(nodes, list) and nodes else data
        url = main.get("url") if isinstance(main, dict) else None
        if not isinstance(data, dict) or data.get("@context") != "https://schema.org":
            fail("%s line %d: JSON-LD has no https://schema.org @context" % (page, line))
        if url != doc.canonical:
            fail("%s line %d: the JSON-LD main url is \"%s\", the canonical is %s" % (page, line, url, doc.canonical))
        for u in ld_urls(data):
            rel = local_path(u, base) if base and u.startswith(base + "assets/") else ""
            if rel and not os.path.exists(rel):
                fail("%s line %d: JSON-LD points at %s, and %s is not in the repo" % (page, line, u, rel))
    note("%s: %d JSON-LD block(s) parse and match the canonical" % (page, len(doc.ld)))


def check_parity(docs, group):
    """Catches an edit made to one language only."""
    default = next(iter(group))
    if default not in docs:
        return
    reference = docs[default].skeleton
    for page, doc in docs.items():
        if page == default:
            continue
        for ours, theirs in zip(reference, doc.skeleton):
            if ours[:3] != theirs[:3]:
                fail("%s line %d has <%s class=\"%s\" id=\"%s\"> where %s line %d has "
                     "<%s class=\"%s\" id=\"%s\">. The two languages must share their markup."
                     % (page, theirs[3], theirs[0], theirs[1], theirs[2],
                        default, ours[3], ours[0], ours[1], ours[2]))
                break
        else:
            if len(reference) != len(doc.skeleton):
                fail("%s has %d elements and %s has %d. The two languages must share their markup."
                     % (page, len(doc.skeleton), default, len(reference)))
            else:
                note("%s matches %s element for element (%d)" % (page, default, len(reference)))


def check_page(page, social=True):
    if not os.path.exists(page):
        fail("%s is missing" % page)
        return None

    raw = open(page, "rb").read()
    size = len(raw)
    if size > MAX_PAGE_BYTES:
        fail("%s is %d KB, over the %d KB budget. An image pasted back in as "
             "base64 is the usual cause; move it to assets/ instead."
             % (page, size // 1024, MAX_PAGE_BYTES // 1024))
    else:
        note("%s is %d KB of the %d KB budget" % (page, size // 1024, MAX_PAGE_BYTES // 1024))

    html = raw.decode("utf-8")
    doc = Doc()
    doc.feed(html)
    doc.close()

    for msg in doc.unbalanced:
        fail("%s: malformed HTML: %s" % (page, msg))
    for tag, line in doc.stack:
        fail("%s: malformed HTML: <%s> opened on line %d is never closed" % (page, tag, line))

    base = expected_base()
    folder = os.path.dirname(page)

    checked = 0
    for tag, attr, url, line in doc.refs:
        low = url.lower()
        if low.startswith("data:image"):
            fail("%s line %d: <%s> carries an inline base64 image. Put the file in "
                 "assets/ and reference it by path." % (page, line, tag))
            continue
        if low.startswith(("http://", "https://", "mailto:", "tel:", "data:", "#", "//")):
            continue
        target = url.split("?")[0].split("#")[0]
        if not target:
            continue
        if target.startswith("/"):
            path = os.path.normpath(target.lstrip("/") or ".")
        else:
            path = os.path.normpath(os.path.join(folder, target))
        if target.endswith("/") or os.path.isdir(path):
            path = os.path.join(path, "index.html")
        if not os.path.exists(path):
            fail("%s line %d: <%s %s=\"%s\"> points at a file that is not in the repo"
                 % (page, line, tag, attr, url))
        else:
            checked += 1
    note("%s: %d local references resolve" % (page, checked))
    if not social:
        return doc

    # These break silently.
    for key in ("og:url", "og:image", "og:title", "og:description", "twitter:image"):
        if not doc.meta.get(key):
            fail("%s: meta tag %s is missing or empty" % (page, key))

    for key in ("og:url", "og:image", "twitter:image"):
        url = doc.meta.get(key, "")
        if not url:
            continue
        if not url.startswith("https://"):
            fail("%s: meta tag %s is \"%s\". Scrapers need an absolute https URL, "
                 "not a relative path." % (page, key, url))
            continue
        if base and not url.startswith(base):
            fail("%s: meta tag %s points at %s but the site is published at %s. "
                 "Update the tag, or add a CNAME if the domain moved."
                 % (page, key, url, base))

    for key in ("og:image", "twitter:image"):
        url = doc.meta.get(key, "")
        if url.startswith("https://"):
            rel = local_path(url, base)
            if rel and not os.path.exists(rel):
                fail("%s: meta tag %s points at %s, and %s is not in the repo. "
                     "The link preview would show a broken image." % (page, key, url, rel))

    return doc


def report():
    for n in notes:
        print("ok    %s" % n)
    for w in warnings:
        print("warn  %s" % w)
    if not problems:
        print("\nAll checks passed. Publishing.")
        return
    print("")
    for p in problems:
        print("FAIL  %s" % p)
    print("\n%d problem(s). The published page was left untouched." % len(problems))
    sys.exit(1)


if __name__ == "__main__":
    main()
