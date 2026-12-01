---
status: accepted
date: 2026-11-30
---

# Progressive carousel script and system reduced motion

## Context and Problem Statement

On the canvas, two boards run interactive state via `DCLogic` (`pg.logic_carousel()`):

- `W3-Mar.dc.html`: six-item console-depth carousel ("Lo que vas a encontrar en cada juego"),
  stepping every 3.8 s.
- `G3-Vitrina.dc.html`: three-scene phone carousel ("Así se juega"), stepping every 4.6 s.

In addition, the owner decided there is no motion pause button on the site, while the operating
system's `prefers-reduced-motion: reduce` setting must still be honoured, and Section 14 of the
privacy policy requires the privacy page (`P1-Carta`) to remain completely script-free.

## Decision Drivers

- Exact behavioural parity with `pg.logic_carousel()`: auto-advance interval, pause on pointer hover,
  9 s hold after manual click or touch swipe (40 px threshold), and paused auto-advance under
  reduced motion.
- Graceful no-JavaScript layout via the existing `.ps:not(.live)` and `.cf:not(.live)` CSS rules.
- Zero `<script>` tags on `/juegos/<game>/privacidad/`.
- Honour `prefers-reduced-motion: reduce` for all CSS animations without a UI toggle button.

## Considered Options

1. Emit `data-car`, `data-ci`, `data-dot`, `data-go` and `data-step` attributes on carousel pages,
   load tiny vanilla `/assets/js/carousel.js` (`defer`) only when `carousel` is set, and pause CSS
   animations via `@media (prefers-reduced-motion: reduce)` in `site_page.py`.
2. Inline a separate `<script>` block at the bottom of every page.
3. Pure CSS scroll-snap carousel replacing the console-depth 3D transform positions.

## Decision Outcome

Chosen option: "Option 1", because it preserves the exact 3D depth transforms (`p0`..`p(N-1)`),
keeps the privacy page 100% script-free, leaves pages readable without JavaScript, and honours
`prefers-reduced-motion: reduce` in CSS from the very first frame without layout shift.

### Consequences

- Good, because `carousel.js` is ~2 KB unminified, dependency-free and shared by both the landing
  and all game pages.
- Good, because visitors with `prefers-reduced-motion: reduce` see every scene in its designed base
  pose (daytime hero, still water, unshifted scroll sections) and can still step carousels manually.
- Good, because `/juegos/<game>/privacidad/` ships zero JavaScript.
