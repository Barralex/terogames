---
status: proposed
date: 2026-11-30
---

# Use `/`, `/juegos/<game>/` and `/juegos/<game>/privacidad/`

## Context and Problem Statement

The three site boards (`W3-Mar`, `G3-Vitrina`, `P1-Carta`) link to one another by board filename on
the canvas. On GitHub Pages they need clean folder URLs (`index.html` per route) in Spanish, matching
the language of the site. Today El Kiosco de Don Néstor is the first game (its real policy is already
in `P1-Carta`), while `G3-Vitrina` still holds template placeholders until its final store copy and
captures are loaded.

## Decision Drivers

- Spanish URLs consistent with the site's Spanish copy.
- Clean hierarchy where each game owns its showcase page and its store-required privacy policy URL.
- Easy to add a second game later (`/juegos/<second-game>/`) without moving existing URLs.
- Controlled from one constant (`GAME` in `design/gen/site_page.py`) so renaming before launch is
  trivial.

## Considered Options

1. `/` (`index.html`), `/juegos/don-nestor/` (`juegos/don-nestor/index.html`) and
   `/juegos/don-nestor/privacidad/` (`juegos/don-nestor/privacidad/index.html`).
2. English paths from the discarded 2026-10-21 base (`/projects/<game>/privacy-policy/`).
3. Top-level game slugs (`/<game>/` and `/<game>/privacidad/`).

## Decision Outcome

Chosen option: "`/`, `/juegos/don-nestor/` and `/juegos/don-nestor/privacidad/`" (status:
`proposed`, pending owner confirmation), because `/juegos/` groups all studio titles cleanly in
Spanish, avoids top-level path collisions with future studio pages, and pairs `P1-Carta` (already
written for El Kiosco de Don Néstor) with its game route.

### Consequences

- Good, because every internal link across the landing, game template and privacy policy resolves
  and passes `.github/scripts/check.py` today.
- Good, because changing `don-nestor` to another slug before publishing only touches `site_page.py`,
  `check.py`, `stamp.sh` and `sitemap.xml`.
- Neutral: El Kiosco de Don Néstor's live Google Play listing currently points at
  `https://donnestor.barral.dev/privacidad/`; that URL must stay live until the Play Console listing
  is updated.

## More Information

MADR `0011` (2026-12-05) adds the English addresses: `/en/`, `/en/games/<game>/` and
`/en/games/<game>/privacy/`. The Spanish ones above do not change.
