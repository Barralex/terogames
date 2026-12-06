# Design

Source of the Tero Games site design. The pages were designed on a Claude design canvas,
https://claude.ai/artifact/RwX16gmhvh9UBstWCWD7nx ("Tero Games · Landing", private to the owner).
This folder mirrors that canvas and holds the Python that draws it. The site is built from here:
see "From boards to pages" in [`../CLAUDE.md`](../CLAUDE.md).

## Contents

| Path | What it is |
|---|---|
| [`canvas/project/`](canvas/project/) | Mirror of the canvas: `canvas.json` (pages, boards, sizes) plus one `.dc.html` per board. In step with canvas version `1796087142-9447` (2026-11-30) |
| [`canvas/_blob/`](canvas/_blob/) | The uploaded images the boards use, saved under the id their `/_blob/<id>` refers to |
| [`canvas/shot.py`](canvas/shot.py) | Shoots a board to PNG without the canvas runtime, at any second of its motion |
| [`gen/`](gen/) | The generators. Every board is written by one of them, and so is every site page, from the games in [`../data/games/`](../data/README.md): edit the generator or the data, never the board or the HTML page |
| [`gen/build.py`](gen/build.py) | Rebuilds every board and every site page |
| [`gen/games.py`](gen/games.py) | Reads and checks `data/games/<slug>.json`, defensively |
| [`gen/sitegen.py`](gen/sitegen.py) | Writes the site: the landing, a page and a policy per game, `sitemap.xml`; removes the pages of a game that is gone |
| [`gen/test_games.py`](gen/test_games.py) | Tests of the data and of what the pages make of it: `python -m unittest discover design/gen` |
| [`gen/fonts.py`](gen/fonts.py) | Vendors Caveat, Fredoka and Outfit WOFF2 subsets into `../assets/fonts/` |

## Boards

| Board | Canvas page | Written by | What it is |
|---|---|---|---|
| `W3-Mar.dc.html` | Landing · Mar adentro | `gen/w3.py` | The landing, 1440 x 4370 |
| `G3-Vitrina.dc.html` | Página de juego · plantilla | `gen/g3.py` | The game page template, 1440 x 4030 |
| `G0-Campos.dc.html` | Página de juego · plantilla | `gen/g0.py` | The fields a game brings to fill the template |
| `P1-Carta.dc.html` | Privacidad | `gen/priv.py` | The privacy page, "Carta náutica", 1440 x 7720 |
| `C0-Logo.dc.html` | Componentes | `gen/complogo.py` | The logo: lockups, avatar, layers, colours, rules |
| `C1`, `C2`, `C3-Botella-*.dc.html` | Componentes | `gen/comp.py` | The game bottle: layers, recipe, capture and framing |
| `C4-Mas-Juegos.dc.html` | Componentes | `gen/compmas.py` | "Más juegos", the optional block for when there is a second game |

Shared modules: `pg.py` (page shell, carousel logic, output path), `world.py` (SVG helpers,
gradients, ridges), `hero2.py` (the sky, the coast and the day of the landing), `whale2.py`,
`icons.py` (the six value badges), `logo.py` (the mark and the wordmark), `bottle.py`, `gsite.py`
(header, footer, phones and store button of the game pages), `lang.py` (the two languages: their
addresses and the ES · EN switch, MADR `0011`). `site_page.py` is the shell of a site page. `g3.py`, `w3.py` and `priv.py` draw
from data: with none they draw the board, and `sitegen.py` hands them each game, once per language. The boards are in Spanish; the English copy
lives in the generators and in the `en` block of each game. `priv_text.html` is the policy text
the privacy page is set from.

## Build

```bash
python design/gen/build.py                        # every board and the site
python design/gen/sitegen.py                      # only the site, from data/games/
python -m unittest discover design/gen            # the tests of the data
python design/gen/w3.py 4370                      # one board; the argument is its height
python design/canvas/shot.py W3-Mar.dc.html       # design/canvas/shots/W3-Mar.png, day
python design/canvas/shot.py W3-Mar.dc.html --at 33 --out night.png
python design/canvas/shot.py G3-Vitrina.dc.html --width 390 --height 5200 --out phone.png
```

Requires Python 3.10 or later with numpy. `shot.py` also needs Chrome or Edge (`CHROME` overrides
the path). A rebuild with no change to a generator writes the same bytes: `git status` stays clean.

The landing's day lasts 60 s: day until second 12, dusk around 16, night from 21 to 40, dawn around
44 and day again from 49. `--at` picks the moment.

## Uploaded images

| Id in the boards | File | What it is |
|---|---|---|
| `9d471dd2493bf8aef5cc5e16e3563016` | `canvas/_blob/…png` | Light paper grain, 320 x 320, tiled over the landing |
| `6ed3ce71eb6ab7c50b19d67c15e92430` | `canvas/_blob/…png` | A capture of El Kiosco de Don Néstor, 1170 x 2532, inside the bottles of C1 and C3 |
| `8808d58ad211216f90f42d7a2c46cdc4` | not copied (2 MB) | The map of Cruzadas, `../../cruzadas/prototypes/captures/f-map.png`, one bottle of C3 |

These are references for the boards, not site assets: the two copies went through a file transfer
that adds a provenance chunk (`caBX`) to a PNG, pixels untouched. On the site, use the game's own
captures.

## Keeping the mirror true

The canvas is the place the owner looks at and comments on; the generators are the place a change
is made. A design change goes: generator, `build.py`, publish the changed boards to the canvas,
commit. If the owner edits a board on the canvas by hand, bring that file back here and carry the
change into its generator before the next rebuild, or the rebuild undoes it.

The canvas draws a board through its own runtime, `support.js`, which is not in this folder. That
is why a `.dc.html` opened as a file shows nothing, and what `shot.py` works around.
