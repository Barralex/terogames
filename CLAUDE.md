# Tero Games: studio site

Working guide for this repository. Read it before making any change.

> **Maintenance rule.** This file is part of the deliverable. A change that touches a decision,
> the structure, the design, the pipeline or the open items below updates this file in the same
> commit.

The site of Tero Games, the owner's game studio, at **https://terogames.dev**: a landing for the
studio, one page per game and the privacy policy each game needs for the stores. Plain static
HTML, CSS and a little JavaScript on GitHub Pages, with the pipeline of `../terotalk`
(terotalk.com) plus one build step: the pages are written from `data/games/` at deploy time and
are not in the repository (MADR `0010`).

## Status on 2026-12-01

| Part | State |
|---|---|
| Design | Settled on the canvas (4 parts: Landing, Página de juego, Privacidad, Componentes). Mirrored in `design/` |
| Site | **Built from the canvas generators and `data/games/`**: one JSON file per game gives its bottle, `/juegos/<slug>/`, its policy and its sitemap entries (MADR `0008`, `0010`). The built pages are not committed. One game, `don-nestor`, with its real copy (2026-12-01, drawn from its live Play listing) and status "Próximamente": the game is on Play's internal track, not in production, so its Play link does not answer for the public yet. Its six captures (shot on a Pixel 10a, 1080 x 2340 WebP) and its 16:9 trailer (unlisted on YouTube) are in |
| Decisions | Recorded in MADR format under [`docs/decisions/`](docs/decisions/README.md) |
| Pipeline | Passing locally (`sitegen.py`, the tests, `check.py`). The deploy workflow now builds the site first; it has not run yet |
| Repository | `Barralex/terogames` on GitHub, private, `main` pushed on 2026-12-01. Pages is on (source "GitHub Actions", custom domain `terogames.dev`) and the first deploy passed that day |
| Domain | **Live on 2026-12-01** at https://terogames.dev: DNS pointed at GitHub, certificate issued (terogames.dev and www), "Enforce HTTPS" on. Mail forwarding untouched. Serves the canvas placeholders until the next deploy carries Don Néstor's copy |

## Next steps, in order

1. Confirm the proposed game slug (`/juegos/don-nestor/`, MADR `0003`) and the owner's read of
   Don Néstor's copy in `data/games/don-nestor.json`.
2. Close the remaining open items that need the owner (table at the end).
3. When the game reaches Play production, set its `status` to "Publicado".

## Decisions the owner already made

Settled. Do not reopen them unless he does.

- **The site is the studio's**, not one game's. It presents Tero Games as an indie studio of cozy,
  relaxing mobile games that keep the mind awake, with room to add games.
- **Quality bar:** the sites of professional studios such as Ironhide (Uruguay). He rejected
  proposals that looked AI-made, childish or built out of boxes. No visible cuts between sections:
  depth, shadows, one continuous sea.
- **Landing: "Mar adentro"** (2026-11-29), version 3 of the ones proposed. The sky and the coast on
  top, then one sea down to the seabed.
- **Everything moves, by sections**, like the hero of terotalk.com: water, bottles, sun, clouds,
  whales, kelp. The day turns to dusk and night; the lighthouse is lit only at night.
  **No pause button**: the motion is part of the page (the system setting for reduced motion is
  still honoured).
- **Logo:** the Tero Games splash of El Kiosco de Don Néstor, the chick in its nest, redrawn 1:1
  in `design/gen/logo.py`. The TeroTalk tero stays with TeroTalk and is not used here.
- **Menu:** Juegos, Contacto and one button. No "Estudio", no "Prensa", and no
  "Estudio indie · Uruguay" label over the headline.
- **Stores:** Google Play only. The App Store is out for the medium term.
- **Games on the landing:** each game is a bottle with a capture of the game inside, behind the
  glass. They rise, grow and tilt a little on hover. The bottles come from `data/games/` only, one
  per game, centred whatever their number: no placeholders fill the row. The whole card (bottle,
  label, name, line) is the link to the game page, with no "Ver juego" link under it (2026-12-01);
  a `"page": false` game is a teaser with no link and no pointer.
- **Values:** a carousel with depth, like a console menu (the side items smaller), with arrows,
  dots and swipe. Six glossy badges; "Hecho en Uruguay" is the flag in a round frame.
- **Closing block:** contact, not a newsletter: "¿Nos mandás un mensaje en una botella?".
- **No press kit, no button in `#estudio`** (2026-12-01): the section has only the title, the
  paragraph and the carousel. The contact block right below (`#contacto`) carries the call to
  write; a second one here was redundant.
- **Footer:** the email and "Quién está al timón", which opens `https://barral.dev/` and ends in a
  small brown ship's wheel (`pg.HELM`) that rocks and gives a quarter turn on hover. No TikTok,
  YouTube or Instagram, and no "Privacidad" (2026-11-30): a policy belongs to a game, so it is
  reached from that game's ficha.
- **Footer line** (2026-12-01): "© <year> Tero Games · Hecho en Uruguay" and a small Uruguay flag
  (`pg.FLAG_UY`, 2:3, nine stripes, the Sol de Mayo in the canton, the colors of the "Hecho en
  Uruguay" badge), static and decorative, on all three pages and on the boards. The year is the
  build's (see "Quality gate and deploy"), never the visitor's clock and never a script.
- **Game page: "Vitrina"** (2026-11-29), version 3 of four. Night water, everything centred, three
  phones fanned out in the hero.
- **"Más juegos"** closes a game page only once there is a second game. Until then the block
  lives in Componentes (board `C4`).
- **Privacy: "Carta náutica"** (2026-11-30), a page of its own reached from the ficha of the game
  page ("Privacidad: Ver política"), on light chart paper: it contrasts with so much sea and is
  easy to read.
- **Download button:** the official "Disponible en Google Play" badge, as Google ships it. Never
  redraw it, trace it or use a screenshot. See "Google Play badge".
- **Hosting:** GitHub Pages, and trailers on YouTube (2026-11-30). "Ya tenemos el know how":
  no new platform.
- **When a version wins**, it stays as it is and the others go. No archive of rejected versions.

## The design

It lives on a Claude design canvas, https://claude.ai/artifact/RwX16gmhvh9UBstWCWD7nx (private to
the owner), and is mirrored in `design/` with the Python that draws every board.
[`design/README.md`](design/README.md) has the list of boards, the build and how to shoot a board
to PNG. Look at the boards before writing a page:

```bash
python design/canvas/shot.py W3-Mar.dc.html
python design/canvas/shot.py G3-Vitrina.dc.html
python design/canvas/shot.py P1-Carta.dc.html
```

### Tokens

| | |
|---|---|
| Sea, top to bottom | `#22A3B4` `#1795AB` `#0F6F96` `#0A4874` `#072B50` `#041A36` |
| Text on water | foam `#F3FFFB` |
| Accent | sun `#FFD66B`, coral `#FF7E67` |
| Button | amber `#F2B84B` with ink `#2A1E22`, a pill 60 px tall |
| Wordmark | "Tero" cream `#FFF4E0`, "Games" amber `#F2B84B`, Fredoka 700 |
| Game page | night water `#0A2552` to `#071A40` to `#040D26` |
| Privacy page | chart paper `#F1EAD8` |
| Type | Outfit 400 to 800 for everything (display: 800, -0.02em). Fredoka only in the wordmark. Caveat for one handwritten accent on the game and privacy pages |

The sky, dusk and night palettes are in `design/gen/hero2.py` (`SKY`, `PAL`). JetBrains Mono
appears on the component sheets only, never on the site.

### The landing, `W3-Mar`

1. **Hero.** The header is a floating pill: logo, Juegos, Contacto, "Ver juegos". Headline
   "Sumergite un rato.", one line under it, one button. Sky, sun and moon, clouds, gulls, the
   headland with the lighthouse and the cottage, a sailboat, bottles riding the swell. The day
   lasts 60 s.
2. **`#juegos`, "Nuestros juegos".** "Historias grandes que entran en la palma de la mano."
   One bottle per game in `data/games/`, centred; the whole card links to its game page. The
   board draws three sample bottles (day, dusk, night), the site only the games there are.
3. **`#estudio`.** "Un estudio chico, de aguas tranquilas.", one paragraph ("Somos Tero Games,
   de Uruguay. Hacemos pocos juegos y sin apuro: ..."), no button and no email, the whales in
   the deep, and the carousel "Lo que vas a encontrar en cada juego": Cozy, Relax, Atención,
   Agilidad mental, Memoria, Hecho en Uruguay.
4. **`#contacto`**, on the seabed. "¿Nos mandás un mensaje en una botella?", the button
   "Escribinos" (a `mailto:`), the footer line.

### The game page, `G3-Vitrina`

What a game brings, in order (board `G0-Campos`):

| Section | Content | Limits |
|---|---|---|
| Hero | Name, one line, genre, state, three captures (the main one and two more), Google Play button | name 24, line 80, captures 1080 x 2340 |
| Descripción | Two paragraphs: what you do in the game, and who it is for | 300 characters each |
| Ficha | Genre, platform, language, price, age, and the link to the game's privacy page ("Ver política") | one line each |
| Escena 1, 2, 3 | A portrait capture, a title and a short text each, in a carousel | title 32, text 140 |
| Tráiler | Optional. A YouTube link, 16:9. No video, no section | |
| Final | A closing line and the Google Play button again | 48 |
| Más juegos | Optional, from the second game on (board `C4`) | |

Its footer links to "Todos los juegos" and "Quién está al timón" (`https://barral.dev/`). The
privacy page is reached from the ficha.

### The privacy page, `P1-Carta`

A header with "Juegos" and "Volver al juego", the title and date, "En pocas palabras" (four
points with icons), a sticky index and the fifteen sections. The board carries the real policy of
El Kiosco de Don Néstor, dated 2026-11-27, taken from https://donnestor.barral.dev/privacidad/
(`design/gen/priv_text.html`).

### Copy

Spanish from the Río de la Plata, with voseo ("Sumergite", "Escribinos", "mandás"). Calm and
warm, no hype, no countdowns. **Never an em dash**, anywhere: commas, colons, parentheses or
hyphens. Text in square brackets on a board is a placeholder.

## From boards to pages

A board is not a page: it is drawn by the canvas runtime and carries its markup inside `<x-dc>`.
What is true of every board:

- **Port from the generators, not from the boards.** The landing board is 540 KB of generated
  SVG. `design/gen/pg.py` has `page()`, the shell every board shares; `design/gen/site_page.py` is
  the second emitter next to it that writes each real page (doctype, the meta tags `check.py` asks
  for, the same styles, the same body) from `w3.py`, `g3.py` and `priv.py`. Running
  `python design/gen/build.py` rebuilds both the canvas mirror and the site. Hand-editing the output
  is a dead end. See MADR `0002`.
- **A board is the template, a page is a game.** `g3.page(game)`, `w3.landing(games)` and
  `priv.p1(policy)` draw from data. Called with nothing they draw the board, placeholders and all,
  byte for byte; `design/gen/sitegen.py` calls them with the games of `data/games/` and writes the
  site. Each starts from a fixed state of `world` (its gradient counter), and inside them the order
  things are drawn in is part of the bytes: keep it when editing. See "Adding a game" and MADR `0008`.
- **Holes.** `{{ name }}` is filled by the board's logic class (the `<script type="text/x-dc">`
  at the end). On the site `site_page.unhole()` turns them into `data-*` hooks read by
  `assets/js/carousel.js` (MADR `0005`). The only real logic is the carousel, `logic_carousel()` in
  `pg.py`: positions are the classes `p0` to `p(n-1)` on the items, the container gets `live` when
  the script runs, and without it `.ps:not(.live)` (landing) and `.cf:not(.live)` (game page)
  already lay the items out, so the page reads with JavaScript off. It advances by itself (3.8 s on
  the landing, 4.6 s on the game page), stops while the pointer is over it, waits 9 s after an
  arrow, a dot or a swipe, and starts paused under reduced motion.
- **Events** are written `onClick="{{ next }}"`, `onMouseEnter`, `onTouchStart` on the boards and
  mapped to listeners in `assets/js/carousel.js` on the site.
- **Links.** `W3-Mar.dc.html` becomes `/` (`site_page.HOME`). The links to a game and to its
  policy are not mapped: the generators receive the real address (`games.route()`,
  `games.privacy_route()`; MADR `0003`, `proposed`). "Quién está al timón" points to
  `https://barral.dev/` across all three footers (MADR `0007`).
- **Images** are `/_blob/<id>` on the canvas and copied without provenance chunks into `assets/img/`
  by `site_page.assets()`, alongside `favicon.svg` and `og.png` (1200 x 630) generated from
  `C0-Logo` (MADR `0006`).
- **Every animated element has a correct still pose** in its base `transform`, because the
  canvas does not run animations outside its player. Keep that: `site_page.STILL` pauses animations
  under `prefers-reduced-motion: reduce`, so that still pose is what a visitor with reduced motion
  sees.
- **Sea layers never cut their creatures.** The svgs that carry the jellyfish, bubbles, fish and kelp
  (`.shal` on the landing; the jellyfish, the scene jellyfish and the kelp layers of the game page)
  use `slice` with a fixed height, so past 1440 px wide the viewBox no longer fits and their own
  viewport cut a jellyfish and its glow on a straight line. They carry `overflow: visible`; the only
  edge is the sea wrapper (`.sea`, `.night`, `overflow: clip`). A new layer like them does the same.
- **Sections fade in on scroll** with `animation-timeline: view()` behind `@supports`; a browser
  without it shows them at once.
- **Weight.** Landing 537 KB, game page 295 KB with "Más juegos", privacy 209 KB. It is
  inline SVG, and Pages serves it compressed. `check.py` allows 600 KB a page for now.
- **Privacy page and fonts.** Section 14 of the policy says the page uses no cookies and no scripts.
  `design/gen/fonts.py` vendors Caveat, Fredoka and Outfit into `assets/fonts/`, so every page loads
  its fonts from `terogames.dev` and a policy page ships zero scripts and zero third-party requests
  (MADR `0004`).
- **Trailer.** The board shows a 16:9 cover with a play button. On the site a game without a video
  has no trailer block. With one, the cover is a link to the video that `assets/js/carousel.js`
  swaps for the `youtube-nocookie.com` player on the click, so nothing reaches YouTube before it.
  Built without a board: the owner has not seen it yet (MADR `0008`).
- **"Más juegos"** is added by itself to every game page once a second game has a page, in the
  footer after the closing block. Its place was not drawn on a board either (MADR `0008`).
- **A link never jumps** (`site_page.GLIDE`, every page, MADR `0009`): a link to a section glides
  there, a link to another page cross-fades where the browser can. Off under reduced motion.
- **The scroll is the browser's.** A screen-by-screen scroll (one section per wheel gesture) was
  built and removed on 2026-12-01: the owner tried it and preferred the plain scroll. Do not bring
  it back unless he asks.
- **Check at 1440, 900 and 375 px.** The boards carry their breakpoints (landing 1000, 900, 760,
  720; game page 720, 520; privacy 980, 900, 720).

Addresses, implemented as `proposed` in MADR `0003`: `/` for the landing, `/juegos/<game>/`
(`/juegos/don-nestor/` today) for a game and `/juegos/<game>/privacidad/` for its policy.

## Adding a game

One file is one game, all of it, the policy text too (MADR `0010`). Nothing else in the
repository is named after a game except its captures. No Python, `check.py`, `stamp.sh` or
`sitemap.xml` is edited by hand.
[`data/README.md`](data/README.md) has every field.

1. `data/games/<slug>.json`: the copy, the Play link, the names of its captures. The file name is
   the address. Every field is optional and what is missing is left out of the page.
2. `assets/games/<slug>/`: its captures (1080 x 2340). Until they are there, the stand-in drawings
   of the canvas show.
3. `privacy.sections` in that same file: its policy, if it has one. Without a section there is no
   policy page and no "Privacidad" in the ficha.
4. `python design/gen/build.py`, `python -m unittest discover design/gen`,
   `python .github/scripts/check.py`.

What follows by itself: the bottle on the landing (in `order`, one per game, nothing else;
`bottle.scene` picks `dia`, `tarde` or `noche` while it has no capture),
`/juegos/<slug>/`, `/juegos/<slug>/privacidad/`, "Más juegos" on the other game pages, the sitemap
entries. Deleting the JSON and building again removes all of it. `"page": false` keeps only the
bottle, as a teaser.

`design/gen/games.py` reads the files and is defensive by rule: an unknown field is ignored, a
missing or wrong one falls back with a warning, a broken file is skipped and the rest are built,
text is escaped. A new field or a new case gets its test in `design/gen/test_games.py`.

## What is here

```
data/games/<slug>.json             One game: copy, links, capture names, policy text. data/README.md has the fields
index.html, juegos/, sitemap.xml   NOT in the repo (.gitignore): built by design/gen/sitegen.py, here and at deploy
README.md, docs/readme/            The repository's front page and its four screenshots (shot from the boards)
assets/games/<slug>/               The captures of a game and its trailer cover
assets/fonts/                      Self-hosted Caveat, Fredoka and Outfit WOFF2 + OFL licenses
assets/img/                        grain.png, favicon.svg and og.png (1200 x 630), from design/
assets/js/carousel.js              Vanilla progressive carousel runtime (landing + game page) and the trailer click
docs/decisions/                    Architecture Decision Records in MADR format (0001 to 0010)
robots.txt                         For terogames.dev
CNAME                              terogames.dev. Pages ignores it on a workflow deploy; check.py reads it
LICENSE                            All rights reserved; notes SIL OFL 1.1 for assets/fonts/
.github/workflows/deploy.yml       Build, test, check, stamp, publish only the site (_site/) to GitHub Pages
.github/scripts/check.py           The gate before a deploy
.github/scripts/stamp.sh           Cache busting at deploy time
design/README.md                   How the design source is kept
design/canvas/project/             Mirror of the canvas: canvas.json and one .dc.html per board
design/canvas/_blob/               The uploaded images the boards use
design/canvas/shot.py              Shoots a board to PNG
design/gen/                        The Python that writes every board and page; build.py runs them all
design/gen/games.py                Reads and checks data/games/
design/gen/sitegen.py              Writes the site from it: pages, sitemap, pruning
design/gen/test_games.py           The tests of both
design/gen/requirements.txt        numpy, pinned: what the build needs, here and at deploy
```

Folders beside this one that matter here: `../terotalk` (the pipeline and the conventions come
from it; its CLAUDE.md §2 and §5 are the reference), `../puzzle-magazine` (El Kiosco de Don
Néstor, whose splash is the logo), `../donnestor-site` (by its name, the source of
donnestor.barral.dev; not read yet), `../nanas-workshop` (its policy text is in
`docs/privacy-policy.md`), `../cruzadas` (the next game, an idea; one of its captures is on
board `C3`).

## Quality gate and deploy

Every push to `main` builds the site (`design/gen/sitegen.py`), runs the tests and
`.github/scripts/check.py`; only if all pass does the site ship. Only the site is published
(`index.html`, `juegos/`, `assets/`, `robots.txt`, `sitemap.xml`, `CNAME`), never the generators,
the data or this guide. The workflow also runs every January 1 at 03:15 UTC (`schedule`) and on
demand (`workflow_dispatch`), on the last commit of `main`.

**The year of the footer.** The boards keep `pg.YEAR` (2026) byte for byte; the site pages carry
the year of the build, from the build machine's clock in UTC (`site_page.site_year()`), never the
visitor's. `SITE_YEAR=2031` fixes it for a test or a reproducible build; anything that is not four
digits from 2026 to 2100 is ignored with a warning and the clock is used. The site only rebuilds on
a push, so the January 1 run is what turns the year with no commit.

Build and check before committing:

```bash
python design/gen/build.py
python .github/scripts/check.py
```

It fails on malformed HTML, a page over the budget, a local `src` or `href` that is not in the
repo, an inline base64 image, a missing, relative or wrong-domain `og:`/`twitter:` tag, and a
page whose `lang`, canonical, `og:url`, `hreflang` or sitemap entry is not what it should be.
It also fails when `data/games/` and `juegos/` disagree (a game with no built page, a page with
no JSON): that is a `build.py` that was not run. With more than one language it also compares
them element for element.

The data has its own tests, run them after touching `design/gen/`:

```bash
python -m unittest discover design/gen
```

- Pages are not listed anywhere: `check.py` (`discover_pages()`) and `stamp.sh` take `index.html`
  and every `index.html` under `juegos/`. A page that should stay out of search (a 404) goes in
  `UTILITY_PAGES`.
- `stamp.sh` appends `?v=<commit>` to every local `assets/` URL in the published copy, because
  Pages caches for ten minutes and the file names never change. Link assets with a plain path
  under `assets/`. It also stamps the `@import url("x.css")` lines of `assets/css/site.css` when
  that file exists.
- The differences from terotalk's scripts: the constants at the top (`LANGS`, `UTILITY_PAGES`, the
  budget, `SITE_BASE`), the pages found in the tree instead of listed, `check_games()`, and a guard
  for the stylesheet.

## Publishing

Steps 1, 2 and 3 were done on 2026-12-01 (the repository is private; the owner has not said
whether it turns public for the README) and the deploy passed. Steps 4 and 5 are left: until the
DNS points at GitHub the domain shows Namecheap's parking page. The steps, in order:

1. **The GitHub repository.** `Barralex/terogames`, private (GitHub Pro publishes Pages from a
   private repository). If it does not exist yet:

   ```bash
   gh repo create Barralex/terogames --private \
     --description "Tero Games: the studio site and its game pages. Static, one JSON file per game, on GitHub Pages." \
     --homepage https://terogames.dev
   gh repo edit Barralex/terogames --add-topic github-pages,static-site,landing-page,game-studio,indie-games,mobile-games
   ```

   `origin` already points at it, so no `--source` or `--remote`.
2. **Push** `main`, when the owner says so. Until Pages is turned on (step 3) the deploy job
   fails and nothing is published: that is expected.
3. **Settings → Pages:** source "GitHub Actions"; custom domain `terogames.dev`. The domain is
   set here, not by the `CNAME` file.
4. **Namecheap → Advanced DNS** for terogames.dev. On 2026-11-30 `@` answers `192.64.119.211`
   (Namecheap's redirect) and `www` is a CNAME to `parkingpage.namecheap.com`:
   - delete the "URL Redirect Record" and the parking CNAME;
   - add four A records for `@`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`,
     `185.199.111.153` (optional AAAA: `2606:50c0:8000::153` to `2606:50c0:8003::153`);
   - add a CNAME for `www` to `barralex.github.io.`;
   - leave the mail settings on "Email Forwarding": its MX and SPF records keep
     hello@terogames.dev working.
5. Back in Settings → Pages, wait for the certificate and tick "Enforce HTTPS". A `.dev` domain
   only works over HTTPS.

The addresses were checked against
https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
on 2026-11-30. Check again before adding them.

## Domain and email

terogames.dev was bought at Namecheap on 2026-10-21, for two years, with auto-renew and domain
privacy. Its DNS is Namecheap's own.

`hello@terogames.dev` is the studio's public address. It is Namecheap's free forwarding (Domain
List → terogames.dev → Manage → Redirect Email) to `terogamesuy@gmail.com`; there is no mailbox.
To answer as hello@, add it in Gmail under Settings → Accounts → "Send mail as", through
`smtp.gmail.com` with a Google app password, and add `include:_spf.google.com` to the SPF record.
Don Néstor's policy gives `terogamesuy@gmail.com` as its contact; that is the policy's text and
is not changed here.

## Privacy policies and the stores

Google Play asks for a public URL (not a PDF), a page that says it is a privacy policy, the app
or the developer named in it, a contact, and how data is kept and deleted (User Data policy,
https://support.google.com/googleplay/android-developer/answer/10144311, read 2026-10-21).

- **El Kiosco de Don Néstor:** published today at https://donnestor.barral.dev/privacidad/. If it
  moves here, the old address must keep answering or the store listing must change first.
- **Nana's Workshop: Screw Puzzle:** its policy was in the discarded `projects/` base, never
  published. The text is kept in `../nanas-workshop/docs/privacy-policy.md`.

## Google Play badge

The download button of the game page is to be the official badge. Access to the files was
requested on 2026-11-30 at Google's Partner Marketing Hub, from the terogamesuy@gmail.com
account; approval takes about a working day, and the owner then downloads the Spanish badge
himself. Until it is in `assets/`, the amber button stays. From Google's badge guidelines, as
read that day (read them again before shipping): use the file unchanged, at least 28 px tall,
with clear space of a quarter of its height on every side, linked to the game's listing, and
with Google's trademark line in the footer. It is black: place it over the light glow of the
hero, not over the darkest water.

## Open items

| Item | Where | Needs |
|---|---|---|
| Addresses of the pages | MADR `0003` (`proposed`) | The owner's yes to `/juegos/don-nestor/` and `/juegos/don-nestor/privacidad/` |
| Don Néstor's content | `data/games/don-nestor.json` and `assets/games/don-nestor/` | Copy and captures in on 2026-12-01: the owner's read |
| Don Néstor's release | `status` and `play_url` in its JSON | "Próximamente" while the game is on Play's internal or closed track; "Publicado" once it is in production, when the Play link answers for everyone |
| Built without a board | MADR `0008` | The owner's look at: where "Más juegos" sits, the trailer with a real video, a carousel with other than three scenes, a ficha with fewer than six cells |
| Google Play badge | game page, hero and closing | The file, once Google approves |
| Don Néstor's policy URL | "Privacy policies" | Whether it moves here from donnestor.barral.dev |
| Nana's Workshop | `../nanas-workshop` | Whether it gets a page and a policy here |
| 404 page | none designed | A design on the canvas first, then `UTILITY_PAGES` |
| English | none designed | The design is in Spanish only (`Read in English` on `P1-Carta` is `#` for now) |

## Working with the owner

- An experienced software engineer who does not write code by hand: do the work end to end.
- Talk to him in Spanish, short and direct, no banter. No opinions on his work and no tips he
  did not ask for. Never an em dash.
- Everything in the repository is in English, except the site's own copy.
- Do not stop to ask what can be decided and undone later; go on and say what was assumed.
- **Never commit, push or publish on your own.** "cp" from him means commit and push, at once.
- Commits are one line, `type(scope): short message` (`feat`, `fix`, `docs`, `style`,
  `refactor`, `chore`), with no body and no co-author trailer.
- A design change is shown on the canvas. The canvas is updated from a Claude session that has
  the artifact tools; from one that does not, say so and leave `design/` ready to publish.
- Keep `LICENSE` current when an asset is added or removed.
