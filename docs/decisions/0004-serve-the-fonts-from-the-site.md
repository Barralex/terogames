---
status: accepted
date: 2026-11-30
---

# Serve Caveat, Fredoka and Outfit from the site

## Context and Problem Statement

On the Claude Design canvas, boards load `Caveat` (600, 700), `Fredoka` (600, 700) and `Outfit`
(400 to 800) from `https://fonts.googleapis.com`. However, Section 14 of the privacy policy
(`design/gen/priv_text.html`) explicitly states that the page makes no use of cookies or scripts and
only GitHub Pages sees the visitor's IP address. Calling Google Fonts from the published pages would
send every visitor's IP address and browser headers to Google.

## Decision Drivers

- Keep Section 14 of the privacy policy strictly true: zero third-party network requests on page load.
- Identical typography (`Outfit`, `Fredoka`, `Caveat`) to the canvas boards across all three pages.
- Fast, cache-busted static delivery from the same `terogames.dev` connection on GitHub Pages.

## Considered Options

1. Vendor the `latin` and `latin-ext` WOFF2 subsets and `@font-face` rules into `assets/fonts/` via
   `design/gen/fonts.py` (alongside each family's SIL Open Font License 1.1 text) and serve them
   from `/assets/fonts/fonts.css` on every page.
2. Self-host fonts on the privacy page only and keep `fonts.googleapis.com` on the landing and game
   pages.
3. Keep `fonts.googleapis.com` everywhere and rewrite the privacy policy text.

## Decision Outcome

Chosen option: "Vendor the `latin` and `latin-ext` WOFF2 subsets into `assets/fonts/` for every
page", because the six variable WOFF2 files weigh 186 KB in total, are cached across all pages of
the studio site, eliminate an external DNS/TLS round-trip, and avoid any third-party tracking or IP
leakage site-wide.

### Consequences

- Good, because zero requests leave `terogames.dev` on initial load of any page.
- Good, because headless browser screenshots (`shot.py` and `og.png` generation) render the exact
  fonts offline.
- Neutral: `LICENSE` records that `assets/fonts/*` are governed by the SIL Open Font License 1.1.
