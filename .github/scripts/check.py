#!/usr/bin/env python3
"""Pre-deploy checks, per page and across the languages.

A failure blocks the deploy, so the live site is never replaced by a broken build.
"""

import glob
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

# The languages of a page: <html lang> and the hreflang the other pages use for it.
# The first one is the default (x-default).
LANGS = {"": {"lang": "es-UY", "hreflang": "es"}}
# The games come from data/games/<slug>.json (design/gen/sitegen.py builds their pages), so the
# list of pages is read from the tree, not written here. See discover_pages().
GAMES_DATA = "data/games"
GAMES_DIR = "juegos"
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Utility pages, kept out of search (a 404, for one): noindex, no canonical, no sitemap
# entry, root-relative asset paths. None yet.
UTILITY_PAGES = []
# The scenes are inline SVG, so the pages are heavy as text and light on the wire: the
# landing board is 540 KB, 102 KB gzipped (2026-11-30). Tighten this once the port settles.
MAX_PAGE_BYTES = 600 * 1024

# Custom domain is set in the Pages settings (artifact deploy, Pages does not read CNAME).
# The CNAME file in the repo still wins here.
SITE_BASE = "https://terogames.dev/"

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

problems = []
notes = []


def fail(msg):
    problems.append(msg)


def note(msg):
    notes.append(msg)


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

    def handle_startendtag(self, tag, attrs):
        self.collect(tag, attrs)

    def handle_starttag(self, tag, attrs):
        self.collect(tag, attrs)
        if tag not in VOID:
            self.stack.append((tag, self.getpos()[0]))

    def handle_endtag(self, tag):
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
        # Parity key: tag, class, id, in order. Text and other attributes may differ.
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
    """Where the page will live. A CNAME wins, then SITE_BASE."""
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
    """Map a URL that should live in this repo to a path on disk."""
    if url.startswith(base) and base:
        return url[len(base):].split("?")[0].split("#")[0]
    path = urlparse(url).path.lstrip("/")
    parts = [p for p in path.split("/") if p]
    slug = os.environ.get("GITHUB_REPOSITORY", "")
    repo = slug.split("/")[-1] if slug else os.path.basename(os.getcwd())
    if parts and repo and parts[0] == repo:
        parts = parts[1:]
    return "/".join(parts)


def discover_pages():
    """One dict per logical page; inside each dict, one entry per language (first is x-default).

    The landing, then every game page and its policy, as they are in the tree."""
    found = ["index.html"]
    for slug in sorted(os.listdir(GAMES_DIR)) if os.path.isdir(GAMES_DIR) else []:
        for page in ("%s/%s/index.html" % (GAMES_DIR, slug), "%s/%s/privacidad/index.html" % (GAMES_DIR, slug)):
            if os.path.isfile(page):
                found.append(page)
    return [{page: lang for lang in LANGS.values()} for page in found]


def check_games():
    """The pages and the data agree: a game with a page was built, and no page is an orphan."""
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
        if not os.path.isfile("%s/%s/index.html" % (GAMES_DIR, slug)):
            fail("%s/%s.json has no built page: run python design/gen/build.py" % (GAMES_DATA, slug))
    built = set(os.listdir(GAMES_DIR)) if os.path.isdir(GAMES_DIR) else set()
    for slug in sorted(built - with_page):
        fail("%s/%s/ has no %s/%s.json: run python design/gen/build.py" % (GAMES_DIR, slug, GAMES_DATA, slug))
    note("%d game page(s) match %s" % (len(with_page & built), GAMES_DATA))


def main():
    check_games()
    for group in discover_pages():
        docs = {}
        for page in group:
            doc = check_page(page)
            if doc:
                docs[page] = doc
        check_languages(docs, group)
        check_parity(docs, group)
    for page in UTILITY_PAGES:
        doc = check_page(page, social=False)
        if doc:
            check_utility(page, doc)
    report()


def check_utility(page, doc):
    """Utility pages: noindex, no canonical/hreflang/sitemap, root-relative paths."""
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
    """Published URL of a page: its folder, never index.html."""
    folder = os.path.dirname(page).replace("\\", "/")
    return base + (folder + "/" if folder else "")


def check_languages(docs, group):
    """lang, canonical, og:url, hreflang and sitemap agree across languages.

    Google ignores hreflang unless every page lists the full set (itself included)
    plus x-default, and every alternate links back.
    """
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


def check_parity(docs, group):
    """Both languages share the same markup: tag, class and id, in order.

    The pages are hand-written with no build step; this catches an edit made to
    one language only.
    """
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

    # Local refs must exist. Paths resolve from the page; a folder means its index.html.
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

    # OG/Twitter tags break silently, so check them too.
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
    if not problems:
        print("\nAll checks passed. Publishing.")
        return
    print("")
    for p in problems:
        print("FAIL  %s" % p)
    print("\n%d problem(s). The published page was left untouched." % len(problems))
    sys.exit(1)


main()
