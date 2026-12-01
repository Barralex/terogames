---
status: accepted
date: 2026-11-30
---

# Generate favicon and link preview from `C0-Logo`

## Context and Problem Statement

`.github/scripts/check.py` requires a local favicon and an absolute `https://terogames.dev/...`
1200 x 630 image for `og:image` and `twitter:image`. Previously `assets/` held the discarded
TeroTalk tero mark, which the owner explicitly ruled out for Tero Games. Board `C0-Logo.dc.html`
(`design/gen/complogo.py` and `design/gen/logo.py`) defines both the vertical studio splash lockup
and the circular head-cropped avatar designated for favicons and small sizes under 56 px.

## Decision Drivers

- Derive every visual asset strictly from the canvas generators (`logo.py` / `complogo.py`),
  inventing nothing new.
- Satisfy `check.py` and social scraper expectations (1200 x 630 PNG for Open Graph/Twitter, crisp
  SVG for browser tab icons).
- Strip file-transfer provenance chunks (`caBX`) when copying canvas `/_blob/` textures (`grain.png`)
  into `assets/img/`.

## Considered Options

1. Have `design/gen/site_page.py` generate `assets/img/favicon.svg` directly from `logo.head()` and
   render `assets/img/og.png` (1200 x 630) from `C0-Logo`'s vertical splash lockup (dark radial
   background, warm amber glow, full chick-in-nest mark and `Fredoka` 700 wordmark) via headless
   Chrome/Edge using the local `assets/fonts/fonts.css`.
2. Hand-draw a separate Open Graph banner unrelated to `C0-Logo`.

## Decision Outcome

Chosen option: "Option 1", because `C0-Logo` already specifies both exact compositions: the circular
head avatar for favicons and the splash lockup on dark radial background for large studio
presentation.

### Consequences

- Good, because `favicon.svg`, `og.png` and `grain.png` all trace straight back to `design/`.
- Good, because removing the old `assets/tero-games.svg` and `assets/favicon.svg` eliminates every
  remnant of the TeroTalk mark from the repository.
- Neutral: when a game page eventually gets its own game-specific Open Graph card, `site_page.emit()`
  can accept an optional per-page `og_image` override.
