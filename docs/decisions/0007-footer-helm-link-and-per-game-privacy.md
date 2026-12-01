---
status: accepted
date: 2026-11-30
---

# Link privacy from each game's ficha and point "Quién está al timón" to `barral.dev`

## Context and Problem Statement

Earlier drafts placed a "Privacidad" link and "Quién está detrás (LinkedIn)" (`href="#"`) in all
three footers. Because privacy policies on Google Play are per game rather than studio-wide, a
footer "Privacidad" link on the landing had no natural target. On the updated design canvas
(`1796087142-9447`), "Privacidad" moved into each game's six-column ficha ("Privacidad: Ver
política"), and the footer credit became "Quién está al timón" followed by an animated SVG ship's
wheel (`pg.HELM`), which the owner directed to `https://barral.dev/`.

## Decision Drivers

- Match the updated canvas boards (`W3-Mar`, `G3-Vitrina`, `P1-Carta`) 1:1, including `pg.HELM` and
  `pg.HELM_CSS`.
- Keep privacy policies scoped to the game they govern, directly reachable from that game's ficha.
- Point the studio author credit to `https://barral.dev/` without exposing social network labels in
  the footer.

## Considered Options

1. Move "Privacidad" to the game ficha (`Ver política` -> `/juegos/<game>/privacidad/`) and link
   `Quién está al timón` + `pg.HELM` to `https://barral.dev/` in all three footers.
2. Keep a studio-level privacy hub linked from the landing footer and link the author credit to
   LinkedIn.

## Decision Outcome

Chosen option: "Option 1", because every game brings its own store-compliant policy in its ficha and
`https://barral.dev/` is the owner's canonical personal site.

### Consequences

- Good, because no footer carries dead `#` links anymore (`W3-Mar`, `G3-Vitrina` and `P1-Carta`
  footers all resolve cleanly).
- Good, because adding a second game automatically pairs its ficha with `/juegos/<second>/privacidad/`.
- Neutral: the updated `.dc.html` boards in `design/canvas/project/` also carry `href="https://barral.dev/"`
  and are ready to publish back to the Claude canvas from a session with artifact tools.
