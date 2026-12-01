---
status: accepted
date: 2026-11-30
---

# Build the site directly from the design generators

## Context and Problem Statement

The Claude Design canvas (`Tero Games · Landing`) is organized into four parts:

1. **Landing · Mar adentro** (`W3-Mar.dc.html`, written by `design/gen/w3.py`): sky, coast, 60 s
   day-to-night cycle, continuous sea, three game bottles, deep whales, six-badge values carousel
   and seabed contact footer.
2. **Página de juego · plantilla** (`G0-Campos.dc.html` and `G3-Vitrina.dc.html`, written by `g0.py`
   and `g3.py`): field specification sheet plus the night-water game showcase template with three
   fanned phones, description, ficha, three-scene carousel, trailer slot and closing block.
3. **Privacidad** (`P1-Carta.dc.html`, written by `priv.py` from `priv_text.html`): nautical chart
   legal page carrying El Kiosco de Don Néstor's privacy policy.
4. **Componentes** (`C0-Logo.dc.html`, `C1` to `C3-Botella-*.dc.html`, `C4-Mas-Juegos.dc.html`,
   written by `complogo.py`, `comp.py` and `compmas.py`): design specifications for the logo, game
   bottle and future multi-game block.

The owner's primary rule is strict: nothing on the site (layout, copy, placeholders, SVG artwork or
animations) may be invented outside the canvas. At the same time, `.dc.html` boards wrap their
markup inside `<x-dc>` and rely on the private canvas runtime (`support.js` and `DCLogic`) and
`/_blob/` URLs, so they cannot be served directly on GitHub Pages.

## Decision Drivers

- 1:1 visual and motion fidelity with the canvas; zero invented styles, copy or animations.
- Single source of truth: a change in `design/gen/` must update both the canvas mirror and the site.
- GitHub Pages deployment with no CI build step beyond `check.py` and `stamp.sh`.
- Component and spec boards (`C0` to `C4`, `G0`) stay canvas-only; only the three public boards
  (`W3-Mar`, `G3-Vitrina`, `P1-Carta`) become site pages.

## Considered Options

1. Add a second emitter (`design/gen/site_page.py`) alongside `pg.page()` so `w3.py`, `g3.py` and
   `priv.py` write both their `.dc.html` board and their static HTML page in one run of `build.py`.
2. Post-process `.dc.html` files with regex stripping at deploy time.
3. Hand-write separate HTML/CSS files for the site by reading the boards as visual reference.

## Decision Outcome

Chosen option: "Add a second emitter (`design/gen/site_page.py`) alongside `pg.page()`", because the
generators already hold the clean `css` and `body` strings before `pg.page()` wraps them in `<x-dc>`.
`site_page.emit()` wraps the exact same `css` and `body` in a standard HTML5 document with SEO/Open
Graph metadata, rewrites board links and `/_blob/` paths to repo paths, turns `{{ ... }}` carousel
holes into `data-*` attributes, and asserts that no unresolved canvas token, self-closing tag or em
dash remains.

### Consequences

- Good, because `python design/gen/build.py` updates `design/canvas/project/*.dc.html` (zero byte
  drift) and writes the committed static HTML pages in one deterministic pass.
- Good, because hand-editing generated SVG (540 KB on the landing) is completely avoided.
- Bad, because adding a new interactive `DCLogic` pattern on a board requires teaching
  `site_page.unhole()` how to map its holes.
