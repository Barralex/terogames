---
status: accepted
date: 2026-11-30
---

# One JSON file per game drives the landing, the game pages, the sitemap and the gate

## Context and Problem Statement

The first port wrote one game into the code: `site_page.GAME = 'don-nestor'`, three fixed bottles
in `w3.py`, the placeholders of the template in `g3.py`, the policy of El Kiosco de Don Néstor in
`priv.py`, and the three pages listed by hand in `check.py`, `stamp.sh` and `sitemap.xml`. A
`data/` folder had been added next to it, but nothing read it. The owner asked for the opposite:
adding a game means adding one JSON file, and everything appears.

## Decision Drivers

- Adding, changing or removing a game must not need a change to any Python or shell file.
- The boards stay what they are, samples with placeholders, and keep their bytes.
- The owner's first rule: defensive code. Bad data must not stop the build or reach a page as it came.
- No build step on the server: the pages are still generated locally and committed (MADR `0002`).

## Considered Options

1. One `data/games/<slug>.json` per game, read by the generators at build time.
2. A single `data/games.json` listing every game.
3. Render the games in the browser from JSON with JavaScript.

## Decision Outcome

Chosen option: "Option 1". The file name is the slug and the address (`/juegos/<slug>/`), so there
is no list to keep in step and two games cannot collide. Option 2 keeps a second place to edit.
Option 3 breaks the pages without scripts, hides the games from search and contradicts section 14
of the policy (no scripts on the privacy page).

How it is built:

- `design/gen/games.py` loads and checks every file. Unknown keys are ignored; a missing or
  wrong-typed field falls back to its default with a warning; a file that is not JSON, or whose
  name is not a slug, is skipped with a warning. Text is HTML-escaped and an em dash is replaced
  by a comma. It never raises on data.
- `g3.page(game)`, `w3.landing(games)` and `priv.p1(policy)` draw a page from that data. Each one
  starts from a fixed state of `world` (the gradient counter), so the same data gives the same
  bytes. The boards are the same functions called with the placeholders, byte for byte what they
  were.
- `design/gen/sitegen.py` writes the landing, one page per game, one policy per game that has a
  `data/games/<slug>.privacy.html`, and `sitemap.xml`; it removes the pages of a game whose file is
  gone. The policy text is a file of its own because it is long HTML, not a field.
- `check.py` and `stamp.sh` find the pages in the tree. `check.py` also fails when the data and
  the built pages disagree, which is what a forgotten `build.py` looks like.
- Sections a game does not bring are left out: no scenes, no carousel; one scene, no arrows; no
  trailer, no trailer block; no policy file, no "Privacidad" cell in the ficha.
- `design/gen/test_games.py` holds one test per defensive case.

### Consequences

- Good, because a second game is one JSON file, its captures and, if it has one, its policy.
- Good, because the landing shows the games in `order` and fills up to three bottles with the
  placeholders of the canvas, so the design holds with zero, one or two games.
- Good, because the canvas mirror did not change: no board needs publishing for this.
- Neutral: the placeholder bottles are no longer links. On the first port all three pointed at
  `/juegos/don-nestor/`.
- Bad, because three things were built with no board behind them and need the owner's look on the
  canvas before a game uses them:
  - where "Más juegos" sits on a game page (in the footer, after the closing block, over the kelp).
    Board `C4` draws the block, not its place;
  - the trailer once it has a video: the 16:9 cover is a link to YouTube that
    `assets/js/carousel.js` swaps for the `youtube-nocookie.com` player on the click, so nothing
    reaches YouTube before it. CLAUDE.md had this as "suggested, not decided";
  - a carousel with a number of scenes other than three, and a ficha with fewer than six cells
    (five cells leave the last row short at 900 px and below).
- Bad, because `sitemap.xml` is now generated: an edit by hand is lost on the next build. A page
  keeps its `lastmod` until its bytes change.

## More Information

On 2026-12-01 the owner changed the landing: the bottles come from `data/games/` only, one per
game and centred, with no placeholders filling up to three, and the whole card is the link (the
"Ver juego" link under it is gone, from the board too). The consequence above about filling up to
three no longer holds.

MADR `0010` (2026-12-01) changes two things said here: the policy text moved from
`data/games/<slug>.privacy.html` into the JSON, and the pages are built at deploy time instead of
being committed.
