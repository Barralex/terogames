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

## Status on 2026-12-05

| Part | State |
|---|---|
| Design | Settled on the canvas (4 parts: Landing, Página de juego, Privacidad, Componentes). Mirrored in `design/` |
| Site | **Built from the canvas generators and `data/games/`**: one JSON file per game gives its bottle, `/juegos/<slug>/`, its policy and its sitemap entries (MADR `0008`, `0010`), in Spanish and, since 2026-12-05, in English under `/en/` (MADR `0011`). The built pages are not committed. One game, `don-nestor`, with its real copy (2026-12-01, drawn from its live Play listing) and status "Próximamente": the game is on Play's internal track, not in production, so its Play link does not answer for the public yet. Its captures (1080 x 2340 WebP: four shot on a Pixel 10a, three from the ad on its own canvas) and its 16:9 trailer (unlisted on YouTube) are in. On 2026-12-05 its page was redone to sell the game: the hero shows sopa, decorated kiosk and Colección, and the scenes became five steps named by a verb, one of them a before and after |
| SEO | Since 2026-12-05: schema.org JSON-LD on the landing and game pages, search titles and descriptions per page (MADR `0012`, "SEO"). Search Console (domain property, TXT at Namecheap) and Bing Webmaster (imported from it) set up and the sitemap submitted in both on 2026-12-05. The other off-code steps are in the open items |
| Decisions | Recorded in MADR format under [`docs/decisions/`](docs/decisions/README.md) |
| Pipeline | Passing locally (`sitegen.py`, the tests, `check.py`). The deploy workflow now builds the site first; it has not run yet |
| Repository | `Barralex/terogames` on GitHub, private, `main` pushed on 2026-12-01. Pages is on (source "GitHub Actions", custom domain `terogames.dev`) and the first deploy passed that day |
| Domain | **Live on 2026-12-01** at https://terogames.dev: DNS pointed at GitHub, certificate issued (terogames.dev and www), "Enforce HTTPS" on. Mail forwarding untouched. Serves the canvas placeholders until the next deploy carries Don Néstor's copy |

## Next steps, in order

1. Confirm the proposed game slug (`/juegos/don-nestor/`, MADR `0003`) and the owner's read of
   Don Néstor's copy in `data/games/don-nestor.json`.
2. Close the remaining open items that need the owner (table at the end).
3. When the game reaches Play production, set its `status` to "Publicado", confirm its
   `play_url` answers for everyone (signed out), and build again: the Google Play badge then
   replaces the "Próximamente en Google Play" lockup by itself (see "Google Play badge").

## Decisions the owner already made

Settled. Do not reopen them unless he does.

- **The site is the studio's**, not one game's. It presents Tero Games as an independent studio
  from Uruguay that makes handcrafted puzzle games with stories, with quality and care: word
  searches, mysteries to solve and whatever comes next. Not "cozy" only (2026-12-05). A
  murder-mystery logic puzzle game is in the works: it is not named on the site until the owner
  says so.
- **Two languages** (2026-12-05): neutral Spanish with tú, the default, and English. Every page
  has its English counterpart (`/en/`, `/en/games/<slug>/`, `/en/games/<slug>/privacy/`) and a
  small "ES · EN" switch in the header pill, each code next to its flag (MADR `0011`).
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
- **Menu:** Juegos, Contacto, one button and the "ES · EN" switch. No "Estudio", no "Prensa",
  and no "Estudio indie · Uruguay" label over the headline. The button is the landing's "Ver
  juegos" and the policy's "Volver al juego"; the game page has none (2026-12-05: its "Descargar"
  went, the hero already carries the store).
- **Language flags** (2026-12-05): the switch shows the Uruguay flag before "ES" and the United
  States flag before "EN", drawn in `lang.py` (`FLAGS`) as inline SVG, both 27 x 18 (the US flag
  drawn at 2:3 to match the Uruguayan one), rounded 2.5 px, with a dark hairline inside the edge. The
  Uruguayan sun is drawn by hand, sixteen rays alternating straight and flame-shaped, no face
  (it cannot read at that size); the US canton has its 50 stars. The current language is in
  amber at full colour; the other is dimmed and brightens on hover and focus. The flags are
  `aria-hidden`: the links keep their text, `hreflang` and `lang`.
- **Stores:** Google Play only. The App Store is out for the medium term.
- **Games on the landing:** each game is a bottle with a capture of the game inside, behind the
  glass. They rise, grow and tilt a little on hover. The bottles come from `data/games/` only, one
  per game, centred whatever their number: no placeholders fill the row. The whole card (bottle,
  label, name, line) is the link to the game page, with no "Ver juego" link under it (2026-12-01);
  a `"page": false` game is a teaser with no link and no pointer.
- **Values:** a carousel with depth, like a console menu (the side items smaller), with arrows,
  dots and swipe. Six glossy badges: Hecho a mano (a sketch and a pencil), Historias (an open
  book), Atención, Agilidad mental, Memoria, Hecho en Uruguay (the flag in a round frame). Cozy
  and Relax were replaced on 2026-12-05.
- **Closing block:** contact, not a newsletter: "¿Nos envías un mensaje en una botella?".
- **No press kit, no button in `#estudio`** (2026-12-01): the section has only the title, the
  paragraph and the carousel. The contact block right below (`#contacto`) carries the call to
  write; a second one here was redundant.
- **Footer:** the email and "Quién está al timón", which opens `https://barral.dev/` in a new tab and ends in a
  small brown ship's wheel (`pg.HELM`) that rocks and gives a quarter turn on hover. No TikTok,
  YouTube or Instagram, and no "Privacidad" (2026-11-30): a policy belongs to a game, so it is
  reached from that game's ficha.
- **Footer line** (2026-12-01): "© <year> Tero Games · Hecho en Uruguay" ("Made in Uruguay") and a small Uruguay flag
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
- **Download button:** Google's official badge in the page's language ("Descargar en Google
  Play", "Get it on Google Play"), as Google ships it. Never redraw it, trace it or use a
  screenshot. See "Google Play badge".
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

1. **Hero.** The header is a floating pill: logo, Juegos, Contacto, "Ver juegos", "ES · EN".
   Headline "Sumérgete un rato." ("Dive in for a while."), one line under it ("Juegos de ingenio
   con historias, hechos a mano para mantener la mente despierta."), one button. Sky, sun and moon, clouds, gulls, the
   headland with the lighthouse and the cottage, a sailboat, bottles riding the swell. The day
   lasts 60 s.
2. **`#juegos`, "Nuestros juegos".** "Historias grandes que entran en la palma de la mano."
   One bottle per game in `data/games/`, centred; the whole card links to its game page. The
   board draws three sample bottles (day, dusk, night), the site only the games there are.
3. **`#estudio`.** The title on two lines, "Juegos hechos a mano," in white and "con cariño." in
   amber, one paragraph ("Somos Tero Games, un estudio independiente de Uruguay. Hacemos juegos de
   ingenio con historias: ..."), no button and no email, the whales in the deep, and the carousel
   "Lo que vas a encontrar en cada juego": Hecho a mano, Historias, Atención, Agilidad mental,
   Memoria, Hecho en Uruguay.
4. **`#contacto`**, on the seabed. "¿Nos envías un mensaje en una botella?", the button
   "Escríbenos" (a `mailto:`), the footer line.

### The game page, `G3-Vitrina`

What a game brings, in order (board `G0-Campos`):

| Section | Content | Limits |
|---|---|---|
| Hero | Genre chip, name, one line, three captures (the main one and two more), the Google Play badge or, until the game is "Publicado", the "Próximamente en Google Play" lockup. No status chip (2026-12-05): the badge or the lockup already says whether the game is out | name 24, line 80, captures 1080 x 2340 |
| Descripción | Two paragraphs: what you do in the game, and who it is for | 300 characters each |
| Ficha | Genre, platform, language, price, age, and the link to the game's privacy page ("Ver política") | one line each |
| Pasos ("Así se juega") | Up to six steps in a carousel, each named by what you do: a number, the verb big ("Juega", "Gana tickets"), one short line and a portrait capture. A step may instead carry a before and after of two captures | verb 32, line 140 |
| Tráiler | Optional. A YouTube link, 16:9. No video, no section | |
| Final | A closing line and the badge (or the lockup) again | 48 |
| Más juegos | Optional, from the second game on (board `C4`) | |

Its header pill is the logo, Juegos, Contacto and the switch: no download button (2026-12-05).
Its footer links to "Todos los juegos" and "Quién está al timón" (`https://barral.dev/`). The
privacy page is reached from the ficha.

**Before and after** (2026-12-05, approved by the owner for Don Néstor's "Arregla y decora"). The
"after" capture fills the phone; the "before" sits over it, cut at `--x` by a 4 px mustard curtain
(`#E9B949`, the curtain of the chosen ad) with a round knob. `assets/js/carousel.js` moves `--x`:
a mouse drags or clicks, a finger drags sideways (`touch-action: pan-y` keeps the vertical
scroll) and its touches never reach the carousel swipe; a visually hidden `<input type="range">`
with a Spanish label does it from the keyboard. Dragging pauses the carousel like an arrow does
(event `carhold`). A side slide only comes to the centre on a click; it is not dragged. With no
script, or before it runs, the split stays at 50% and the range is hidden. The board opens on
that step (`g3.BOARD_START`) so the canvas shows it first; the site starts on step 1.

### The privacy page, `P1-Carta`

A header with "Juegos", "Volver al juego" and "ES · EN", the title, the date (no link to the
other language and no translation note under it since 2026-12-05: the switch covers it), "En
pocas palabras" (four
points with icons), a sticky index and the fifteen sections. The board carries the real policy of
El Kiosco de Don Néstor, dated 2026-11-27, taken from https://donnestor.barral.dev/privacidad/
(`design/gen/priv_text.html`).

### Copy

Neutral Spanish with tú (2026-12-05): "Sumérgete", "Escríbenos", "¿Nos envías...?", "haces". No
voseo and no Rioplatense words ("acá", "lindo", "de a poco"); names and culture of the games stay
(mate, murga, Montevideo). A quoted in-game label stays as the game shows it ("Avisame" in Don
Néstor's policy). English: natural and warm, about quality and handwork, no hype. Both calm, no
countdowns. **Never an em dash**, anywhere: commas, colons, parentheses or hyphens. Text in square
brackets on a board is a placeholder. The boards are in Spanish only; the English copy lives in the
generators (`COPY`, `VALUES`, `TXT` dicts) and in the `en` block of each game.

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
- **Links.** `W3-Mar.dc.html` becomes the home of the page's language, `/` or `/en/`
  (`site_page.HOME`). The links to a game and to its policy are not mapped: the generators receive
  the real address (`games.route()`, `games.privacy_route()`; MADR `0003`, `proposed`, and `0011`).
  The switch gets the same page in every language from `sitegen.py`; on the boards both its links
  are `#`. "Quién está al timón" points to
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
- **Structured data** (MADR `0012`). The landing and the game pages carry one
  `<script type="application/ld+json">` in the head, written by `design/gen/ld.py` from the game
  data; the policy pages carry none and the boards never do. Titles and descriptions for search
  come from `w3.COPY` and the game's `seo_title` and `seo_description`. See "SEO".
- **Weight.** Landing 449 KB, Don Néstor's page 78 KB (real captures replace the drawn
  stand-ins; a page of stand-ins with "Más juegos" is about 300 KB), privacy 210 KB; the English
  pages within 1 KB of those. It is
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
(`/juegos/don-nestor/` today) for a game and `/juegos/<game>/privacidad/` for its policy. In
English (MADR `0011`): `/en/`, `/en/games/<game>/` and `/en/games/<game>/privacy/`. All the
addresses live in `design/gen/lang.py`.

**Languages** (MADR `0011`). Every generator takes `lang` (`es` or `en`) and `alt` (this page in
every language). `html lang` is `es` or `en`, each page lists both `hreflang` plus `x-default`
(the Spanish), and `check.py` compares the two element for element, so a translation never adds
or drops markup. The switch (`lang.switch()`) is two plain links with `hreflang`, `lang` and
`aria-current="page"` on the current one, each with its flag (`lang.FLAGS`, decorative): no
script, no cookie, no redirect by browser language. The policy pages carry no other language
link and no "the Spanish prevails" note (removed 2026-12-05 at the owner's request): the switch
is the way across.

## Adding a game

One file is one game, all of it, the policy text too (MADR `0010`). Nothing else in the
repository is named after a game except its captures. No Python, `check.py`, `stamp.sh` or
`sitemap.xml` is edited by hand.
[`data/README.md`](data/README.md) has every field.

1. `data/games/<slug>.json`: the copy, the Play link, the names of its captures. The file name is
   the address. Every field is optional and what is missing is left out of the page. Its `en`
   block holds the English copy; what it lacks shows the Spanish, with a warning.
2. `assets/games/<slug>/`: its captures (1080 x 2340). Until they are there, the stand-in drawings
   of the canvas show.
3. `privacy.sections` in that same file: its policy, if it has one. Without a section there is no
   policy page and no "Privacidad" in the ficha.
4. Its search fields, in Spanish and English: follow "SEO" below and the checklist in
   [`data/README.md`](data/README.md).
5. `python design/gen/build.py`, `python -m unittest discover design/gen`,
   `python .github/scripts/check.py`.

What follows by itself: the bottle on the landing (in `order`, one per game, nothing else;
`bottle.scene` picks `dia`, `tarde` or `noche` while it has no capture),
`/juegos/<slug>/`, `/juegos/<slug>/privacidad/`, their English pages under `/en/games/<slug>/`,
"Más juegos" on the other game pages, the sitemap entries. Deleting the JSON and building again removes all of it. `"page": false` keeps only the
bottle, as a teaser.

`design/gen/games.py` reads the files and is defensive by rule: an unknown field is ignored, a
missing or wrong one falls back with a warning, a broken file is skipped and the rest are built,
text is escaped. A new field or a new case gets its test in `design/gen/test_games.py`.

## SEO

**Goal** (2026-12-05): people who search "Tero Games", "terogames" or the name of a game find
this site. Brand and game-name searches only, organic: no keyword stuffing, no growth tricks.
Another "Tero Games" exists on Steam, so the pages say plainly that this one is the independent
studio from Uruguay and that its games are for Android (MADR `0012`).

- **Titles.** Landing: "Tero Games · Juegos de ingenio hechos en Uruguay" and "Tero Games · Puzzle
  games made in Uruguay" (`w3.COPY`, `seo_title`). Game page: `<name> · <genre> para Android` and
  `<name> · <genre> for Android`. About 60 characters at most. `og:title` and `twitter:title` are
  the same title; `og:site_name` stays "Tero Games".
- **Descriptions.** About 150 characters, naming the game, its genre, Android and Tero Games, in
  both languages. Neutral Spanish with tú, no em dash. The landing's is `w3.COPY` `seo_desc`.
- **Every new game** gets `seo_title` and `seo_description`, in Spanish and in its `en` block.
  They are optional in the data (missing, the page falls back to "<name> · Tero Games" and the
  tagline) but required in practice. Also `alternate_names` (the short names people search for),
  and the main capture first in `captures`: it is the image of the game in the structured data.
- **When a game reaches Play production**, set its `status` to "Publicado": that is what puts its
  Play link (`installUrl`, `sameAs`) into the structured data and the badge on its page. Before
  that both stay out, because the link does not answer for the public.
- **A trailer** enters the structured data only with `trailer.uploaded`, the date it went up on
  YouTube. Never guess one.
- **Policy pages** carry no JSON-LD and no script.
- **What `check.py` enforces.** Fails: a JSON-LD block that does not parse, has no schema.org
  context, whose first node's `url` is not the canonical, or that points at a missing local asset;
  a landing or game page with none; a policy page with one; a title over 70 characters; an empty
  title or description; an em dash in either. Warns: a title over 60 or a description over 160
  characters, and a game with a page and no `seo_title` or `seo_description` in either language.
- **After a new game ships** (by hand, off the code): request indexing of its two pages in Search
  Console; set the game's website in Play Console to its terogames.dev page; put that page's link
  in the trailer's YouTube description.

## What is here

```
data/games/<slug>.json             One game: copy, links, capture names, policy text. data/README.md has the fields
index.html, juegos/, en/, sitemap.xml  NOT in the repo (.gitignore): built by design/gen/sitegen.py, here and at deploy
README.md, docs/readme/            The repository's front page and its four screenshots (shot from the boards)
assets/games/<slug>/               The captures of a game and its trailer cover
assets/fonts/                      Self-hosted Caveat, Fredoka and Outfit WOFF2 + OFL licenses
assets/img/                        grain.png, favicon.svg, og.png (1200 x 630) and logo.png (512 x 512, the JSON-LD logo), from design/; Google's Play badges, es and en
assets/js/carousel.js              Vanilla progressive carousel runtime (landing + game page), the before and after, the trailer click
docs/decisions/                    Architecture Decision Records in MADR format (0001 to 0012)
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
design/gen/lang.py                 The languages: addresses and the ES · EN switch with its flags
design/gen/games.py                Reads and checks data/games/, in each language
design/gen/ld.py                   The schema.org JSON-LD of the landing and the game pages (MADR 0012)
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
(`index.html`, `juegos/`, `en/`, `assets/`, `robots.txt`, `sitemap.xml`, `CNAME`), never the generators,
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
It also fails when `data/games/` and `juegos/` or `en/games/` disagree (a game with no built
page, a page with no JSON): that is a `build.py` that was not run. It compares the Spanish and
English pages element for element (tag, class, id). It checks the JSON-LD and the length of
titles and descriptions as "SEO" lists, and prints `warn` lines that do not block the deploy.
`main()` runs only as a script, so `test_games.py` (`Gate`) imports it and tests those rules.

The data has its own tests, run them after touching `design/gen/`:

```bash
python -m unittest discover design/gen
```

- Pages are not listed anywhere: `check.py` (`discover_pages()`) and `stamp.sh` take `index.html`,
  `en/index.html` and every `index.html` under `juegos/` and `en/games/`. `LANGS` in `check.py`
  holds each language's prefix and folder words. A page that should stay out of search (a 404) goes in
  `UTILITY_PAGES`.
- `stamp.sh` appends `?v=<commit>` to every local `assets/` URL in the published copy, because
  Pages caches for ten minutes and the file names never change. Link assets with a plain path
  under `assets/`. It also stamps the `@import url("x.css")` lines of `assets/css/site.css` when
  that file exists.
- The differences from terotalk's scripts: the constants at the top (`LANGS`, `UTILITY_PAGES`, the
  budget, `SITE_BASE`), the pages found in the tree instead of listed, translated folder names
  (`counterpart()`), `check_games()`, and a guard for the stylesheet.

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

- **El Kiosco de Don Néstor:** Play Console declares https://terogames.dev/juegos/don-nestor/privacidad/
  since 2026-12-01 (seen in Play Console, App content, on 2026-12-05). The old
  donnestor.barral.dev no longer resolves and nothing points at it.
- **Nana's Workshop: Screw Puzzle:** its policy was in the discarded `projects/` base, never
  published. The text is kept in `../nanas-workshop/docs/privacy-policy.md`.

## Google Play badge

The download button of the game page is the official badge, in since 2026-12-05:
`assets/img/google-play-badge-es.png`, Google's `es-419_badge_web_generic.png`
(https://play.google.com/intl/en_us/badges/static/images/badges/es-419_badge_web_generic.png),
646 x 250, copied byte for byte. It reads "Descargar en Google Play", which is its alt text. The
English pages use `assets/img/google-play-badge-en.png`, Google's `en_badge_web_generic.png`
(https://play.google.com/intl/en_us/badges/static/images/badges/en_badge_web_generic.png), also
646 x 250 and unchanged, alt "Get it on Google Play".
`gsite.stores()` draws it in the hero and the closing block, linked to the game's `play_url`,
**only when the game's `status` is "Publicado"** (decided on the Spanish value, so both
languages agree) and its `play_url` is a valid Play address. Google's badge says "get it" and may
not be altered (no grey, no tint), so a game that is not out yet never carries it.

| Spanish `status` | `play_url` | Hero and closing block | Footer line |
|---|---|---|---|
| "Publicado" | valid | The badge | `gsite.TRADEMARKS`, the logo line |
| "Publicado" | missing or invalid | Nothing | Nothing |
| anything else, missing or broken | any | `gsite.soon()`: "Próximamente en Google Play" / "Coming soon to Google Play" | `gsite.TRADEMARKS_NAME`: "Google Play es una marca comercial de Google LLC." / "Google Play is a trademark of Google LLC." |

The lockup (`gsite.soon()`, `SOON_CSS`, 2026-12-05) is ours, not Google's: no triangle, no black
badge shape, not a link and not a box, so it never reads as a button. An amber small-caps kicker
("Próximamente") between two fading hairlines, and under it "en Google Play" in Outfit 800 foam
with a soft aqua glow and a slow light sweep across the letters every 8 s (paused, with the light
off the text, under reduced motion). It is 90 px tall, the badge's footprint, so the hero does
not move when the badge replaces it. **When a game goes to Play production:** set its `status`
to "Publicado", confirm `play_url` answers for everyone, build: the badge replaces the lockup by
itself.

Google also offers an official "Pre-register on Google Play" badge (Partner Marketing Hub; the
download needs a Hub account). It could back a future "Preinscripción" status if the owner turns
on pre-registration in Play Console, linked to the listing. Not implemented.

The board `G3-Vitrina` is an unpublished game, like Don Néstor today: it draws the lockup in the
hero and the closing block and the name-only trademark line, as the site does. There is no amber
stand-in button any more (2026-12-05).

The hero has no status chip, only the genre one (2026-12-05, the owner: "Próximamente" twice read
wrong). A published game gets no "Publicado" chip either: the badge says it. `status` still names
the bottle on the landing.

Google's rules (Partner Marketing Hub, read 2026-12-05): the file unchanged, at least 28 px
tall, clear space of a quarter of its height on every side, linked to the listing. The file has
29 transparent rows above and below the black badge, so it is drawn 78 px tall for a visible
badge of 60 px, inside `.gp` with 6 px and 15 px of padding for the clear space, over a soft
light halo (it is black: never over the darkest water). The English file has 41 transparent
pixels on every side, so it is drawn 89 px tall with no padding: the same visible 60 px badge, its
own margin about the clear space (`gsite.BADGE_SIZE`). The footer line of the game page carries
the trademark line, `gsite.TRADEMARK`: "Google Play y el logotipo de Google Play son marcas
comerciales de Google LLC." Google's pages did not show the Spanish wording on 2026-12-05; it
is the usual translation of "Google Play and the Google Play logo are trademarks of Google
LLC.", which is the English page's line (`gsite.TRADEMARKS`). Check it again if Google publishes
one.

## Open items

| Item | Where | Needs |
|---|---|---|
| Addresses of the pages | MADR `0003` (`proposed`) | The owner's yes to `/juegos/don-nestor/` and `/juegos/don-nestor/privacidad/` |
| Don Néstor's content | `data/games/don-nestor.json` and `assets/games/don-nestor/` | Copy and captures in on 2026-12-01: the owner's read |
| Don Néstor's release | `status` and `play_url` in its JSON | "Próximamente" while the game is on Play's internal or closed track (the page shows the "Próximamente en Google Play" lockup, no badge); "Publicado" once it is in production and the Play link answers for everyone, then build: the badge comes in by itself |
| Built without a board | MADR `0008` | The owner's look at: where "Más juegos" sits, the trailer with a real video, the before and after working on the site (the board draws it still at 50%), a ficha with fewer than six cells, the Google Play badge of a published game (the board draws the lockup, the badge is not on the canvas) |
| Request indexing | Search Console, URL inspection | After the deploy that carries the JSON-LD and the new titles: `/`, `/en/`, `/juegos/don-nestor/`. Search Console and Bing themselves are done (2026-12-05); keep the `google-site-verification` TXT at Namecheap |
| Play Console websites | Play Console | The developer website `https://terogames.dev/` and the game's website `https://terogames.dev/juegos/don-nestor/` |
| Link from barral.dev | `../` the barral.dev site | A link to https://terogames.dev/ |
| Trailer in the structured data | `trailer.uploaded` in `data/games/don-nestor.json` | The date the trailer went up on YouTube; until then it is left out of the JSON-LD. Its YouTube description should link the game page |
| SEO wording | `w3.COPY`, `seo_title`/`seo_description` of Don Néstor | The owner's read of the titles and descriptions (2026-12-05) |
| Nana's Workshop | `../nanas-workshop` | Whether it gets a page and a policy here |
| 404 page | none designed | A design on the canvas first, then `UTILITY_PAGES` |
| English | Done 2026-12-05 (MADR `0011`) | The owner's read of the English copy and of Don Néstor's English policy |
| Language switch on the canvas | the three boards | Drawn in the header with both links `#`; the English pages have no board of their own |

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
