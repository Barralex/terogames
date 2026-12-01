---
status: accepted
date: 2026-12-01
---

# Links glide, and the scroll stays the browser's

## Context and Problem Statement

The landing is close to five screens tall and the game page close to four. The owner found them
long to scroll and found the jump of a link to a section ugly. He asked for a scroll that goes one
section per gesture, tried it, asked for the free scroll to stay possible as well, tried that, and
then asked for the plain scroll back.

## Decision Drivers

- The owner's call after using each take in Chrome.
- A page must read the same with JavaScript off.
- The policy page ships no script (MADR `0004`).

## Considered Options

1. Plain scroll; links glide.
2. Screen-by-screen scroll with CSS scroll snap alone.
3. Screen-by-screen scroll by script, with a long gesture left free.

## Decision Outcome

Chosen option: "Option 1". `site_page.GLIDE` is on every page: `scroll-behavior: smooth` for a link
to a section and `@view-transition` for a cross-fade between pages where the browser has it, both
only without reduced motion. It is CSS, so the policy pages get it with no script.

Options 2 and 3 were built and removed on 2026-12-01. Option 2 does not work with a mouse wheel: in
Chrome one notch moves 100 px and mandatory snapping pulls the page back. Option 3 worked (one
notch per stop, free from the fourth notch on) and the owner still preferred the plain scroll.

### Consequences

- Good, because nothing takes the wheel from the visitor and no page needs a script to scroll.
- Good, because "Juegos", "Contacto" and "Ver juegos" no longer jump.
- Bad, because the length of the pages is still open: shorter spacing or smaller elements would be
  a design change, shown on the canvas first.
- Neutral: the cross-fade between pages was not looked at in a browser.
