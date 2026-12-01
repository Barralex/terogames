---
status: accepted
date: 2026-12-01
---

# Build the pages at deploy time, and keep a game's policy inside its JSON

## Context and Problem Statement

MADR `0008` made one JSON file per game the source of the site, but two things still carried a
game's name outside its file. The policy text lived beside it in `data/games/<slug>.privacy.html`,
and the built pages (`index.html`, `juegos/<slug>/`, `juegos/<slug>/privacidad/`, `sitemap.xml`)
were committed. The owner saw `juegos/don-nestor/privacidad/` in the repository and asked why a
game still had a folder of its own if everything had moved to JSON: the repository should be a
general template, with no game in a folder name.

## Decision Drivers

- One file rules one game. Nothing else in the repository is named after a game, except its
  captures under `assets/games/<slug>/`.
- Google Play needs a public address per game for its policy, so the addresses stay.
- The policy page ships no script (MADR `0004`), so a page drawn in the browser from the JSON is out.

## Considered Options

1. Keep the built pages in the repository (MADR `0002`, `0008`).
2. Build the pages in the deploy workflow and keep them out of the repository.
3. One page that reads the JSON in the browser.

## Decision Outcome

Chosen option: "Option 2", with the policy text moved into the JSON.

- `privacy.sections` in `data/games/<slug>.json` is a list of `{"title", "html"}`. The title is
  text; the html is the game's own markup, one string or a list of them. No section, no policy
  page. A leftover `<slug>.privacy.html` is ignored.
- `index.html`, `juegos/` and `sitemap.xml` are in `.gitignore`. `deploy.yml` installs
  `design/gen/requirements.txt` and runs `design/gen/sitegen.py` before the tests, the check and
  the stamp.
- The deploy publishes only the site (`index.html`, `juegos/`, `assets/`, `robots.txt`,
  `sitemap.xml`, `CNAME`, gathered in `_site/`). Before, the whole repository went out, guides and
  generators included.

Moving the policy changed no byte of the three built pages.

### Consequences

- Good, because adding or removing a game is one file, and the repository has no generated page
  to forget to rebuild.
- Good, because `CLAUDE.md`, `design/` and `data/` are no longer served from the site.
- Bad, because the site now has a build step: the deploy needs Python and numpy, and a page is
  seen locally only after `python design/gen/build.py`. This replaces "no build step".
- Bad, because `sitemap.xml` is written fresh on every deploy, so every `lastmod` is the day of
  the deploy, not the day the page last changed.
- Neutral: the boards under `design/canvas/project/` stay committed, they are the mirror of the
  canvas. The sample policy the `P1-Carta` board shows is still `design/gen/priv_text.html` and
  the constants in `priv.py`, a second copy of Don Néstor's text: open.
- Neutral: the workflow was not run before this record was written. `actions/setup-python@v6` and
  Python 3.14 on the runner are assumed.
