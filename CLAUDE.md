# Tero Games: studio site

Working guide for this repository. Read it before making any change.

> **Maintenance rule.** This file is part of the deliverable. A change that touches a decision,
> the structure, the design, the pipeline or the open items below updates this file in the same
> commit.

The site of Tero Games, the owner's game studio, at **https://terogames.dev**: a landing for the
studio, one page per game and the privacy policy each game needs for the stores. Plain static
HTML, CSS and a little JavaScript, no build step, on GitHub Pages, the same way as
`../terotalk` (terotalk.com).

## Status on 2026-11-30

| Part | State |
|---|---|
| Design | Settled on the canvas: landing, game page template, privacy page, components. Mirrored in `design/` |
| Site | **Not built.** The three pages exist only as canvas boards. Porting them is the next job |
| Pipeline | In place, copied from `../terotalk`: check, stamp, deploy to Pages |
| Repository | Local, one commit on `main`, `origin` set to `git@github.com:Barralex/terogames.git`. See "Publishing" for what is left |
| Domain | Bought, DNS still on Namecheap's parking page. Nothing is published |

## Next steps, in order

1. Port the landing (`W3-Mar`) to `index.html`. See "From boards to pages".
2. Port the game page (`G3-Vitrina`) and fill it for El Kiosco de Don Néstor, the only game to
   show today. The fields are listed in "The game page".
3. Port the privacy page (`P1-Carta`) with Don Néstor's policy.
4. Close the open items that need the owner (table at the end).
5. Publish: push, Pages settings, DNS.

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
  glass. They rise, grow and tilt a little on hover. Three placeholders today.
- **Values:** a carousel with depth, like a console menu (the side items smaller), with arrows,
  dots and swipe. Six glossy badges; "Hecho en Uruguay" is the flag in a round frame.
- **Closing block:** contact, not a newsletter: "¿Nos mandás un mensaje en una botella?".
- **Footer:** the email, "Quién está detrás (LinkedIn)" and "Privacidad". No TikTok, YouTube or
  Instagram.
- **Game page: "Vitrina"** (2026-11-29), version 3 of four. Night water, everything centred, three
  phones fanned out in the hero.
- **"Más juegos"** closes a game page only once there is a second game. Until then the block
  lives in Componentes (board `C4`).
- **Privacy: "Carta náutica"** (2026-11-30), a page of its own reached from the game page, on light
  chart paper: it contrasts with so much sea and is easy to read.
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
   Three bottles; each links to its game page.
3. **`#estudio`.** "Un estudio chico, de aguas tranquilas.", the whales in the deep, and the
   carousel "Lo que vas a encontrar en cada juego": Cozy, Relax, Atención, Agilidad mental,
   Memoria, Hecho en Uruguay.
4. **`#contacto`**, on the seabed. "¿Nos mandás un mensaje en una botella?", the button
   "Escribinos" (a `mailto:`), the footer line.

### The game page, `G3-Vitrina`

What a game brings, in order (board `G0-Campos`):

| Section | Content | Limits |
|---|---|---|
| Hero | Name, one line, genre, state, three captures (the main one and two more), Google Play button | name 24, line 80, captures 1080 x 2340 |
| Descripción | Two paragraphs: what you do in the game, and who it is for | 300 characters each |
| Ficha | Genre, platform, language, price, age | one line each |
| Escena 1, 2, 3 | A portrait capture, a title and a short text each, in a carousel | title 32, text 140 |
| Tráiler | Optional. A YouTube link, 16:9. No video, no section | |
| Final | A closing line and the Google Play button again | 48 |
| Más juegos | Optional, from the second game on (board `C4`) | |

Its footer links to "Todos los juegos", LinkedIn and the game's privacy page.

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
  SVG. `design/gen/pg.py` has `page()`, the shell every board shares; a second emitter next to it
  that writes a real page (doctype, the meta tags `check.py` asks for, the same styles, the same
  body) keeps one source for the canvas and the site. Hand-editing the output is a dead end.
- **Holes.** `{{ name }}` is filled by the board's logic class (the `<script type="text/x-dc">`
  at the end). On the site they become a small vanilla script. The only real logic is the
  carousel, `logic_carousel()` in `pg.py`: positions are the classes `p0` to `p(n-1)` on the
  items, the container gets `live` when the script runs, and without it `.ps:not(.live)`
  (landing) and `.cf:not(.live)` (game page) already lay the items out, so the page reads with
  JavaScript off. It advances by itself (3.8 s on the landing, 4.6 s on the game page), stops
  while the pointer is over it, waits 9 s after an arrow, a dot or a swipe, and starts paused
  under reduced motion.
- **Events** are written `onClick="{{ next }}"`, `onMouseEnter`, `onTouchStart`: runtime
  syntax, to be replaced by listeners.
- **Links** between boards (`W3-Mar.dc.html`, `G3-Vitrina.dc.html`, `P1-Carta.dc.html`) become
  the real addresses. The landing's footer "Privacidad" and every LinkedIn link are still `#`.
- **Images** are `/_blob/<id>` on the canvas: on the site they are files under `assets/`
  (`design/README.md` has the table).
- **Every animated element has a correct still pose** in its base `transform`, because the
  canvas does not run animations outside its player. Keep that: it is also what a visitor with
  reduced motion sees.
- **Sections fade in on scroll** with `animation-timeline: view()` behind `@supports`; a browser
  without it shows them at once.
- **Weight.** Landing 540 KB (102 KB gzipped), game page 271 KB (67), privacy 211 KB (80). It is
  inline SVG, and Pages serves it compressed. `check.py` allows 600 KB a page for now.
- **Privacy page.** Section 14 of the policy says the page uses no cookies and no scripts. The
  board loads its fonts from Google Fonts: on the site, serve that page's fonts from the repo
  and keep it script-free, or that sentence stops being true.
- **Trailer.** The board shows a 16:9 cover with a play button. Suggested, not decided: load the
  YouTube player only on that click, so nothing reaches YouTube before it.
- **Check at 1440, 900 and 375 px.** The boards carry their breakpoints (landing 1000, 900, 760,
  720; game page 720, 520; privacy 980, 900, 720).

Addresses, proposed and **not decided**: `/` for the landing, `/juegos/<game>/` for a game and
`/juegos/<game>/privacidad/` for its policy.

## What is here

```
index.html, assets/, projects/     The base from 2026-10-21, before the design. See "The old base"
robots.txt, sitemap.xml            For terogames.dev; bump lastmod when the copy changes
CNAME                              terogames.dev. Pages ignores it on a workflow deploy; check.py reads it
LICENSE                            All rights reserved. Out of date, see the open items
.github/workflows/deploy.yml       Check, stamp, publish to GitHub Pages. The same file as ../terotalk
.github/scripts/check.py           The gate before a deploy
.github/scripts/stamp.sh           Cache busting at deploy time
design/README.md                   How the design source is kept
design/canvas/project/             Mirror of the canvas: canvas.json and one .dc.html per board
design/canvas/_blob/               The uploaded images the boards use
design/canvas/shot.py              Shoots a board to PNG
design/gen/                        The Python that writes every board; build.py runs them all
```

Folders beside this one that matter here: `../terotalk` (the pipeline and the conventions come
from it; its CLAUDE.md §2 and §5 are the reference), `../puzzle-magazine` (El Kiosco de Don
Néstor, whose splash is the logo), `../donnestor-site` (by its name, the source of
donnestor.barral.dev; not read yet), `../nanas-workshop` (its policy text is in
`docs/privacy-policy.md`), `../cruzadas` (the next game, an idea; one of its captures is on
board `C3`).

### The old base

`index.html`, `assets/` and `projects/nanas-workshop/privacy-policy/` are a base started from
Nana's Workshop on 2026-10-21: English, another palette, and the TeroTalk tero as the mark, which
the owner later ruled out for Tero Games. The port replaces it. **It must not be published**, and
it cannot be: `check.py` fails on it (no canonical, no link preview tags, wrong language), and a
failed check stops the deploy.

## Quality gate and deploy

Every push to `main` runs `.github/scripts/check.py`; only if it passes does the site ship. Run
it before committing:

```bash
python .github/scripts/check.py
```

It fails on malformed HTML, a page over the budget, a local `src` or `href` that is not in the
repo, an inline base64 image, a missing, relative or wrong-domain `og:`/`twitter:` tag, and a
page whose `lang`, canonical, `og:url`, `hreflang` or sitemap entry is not what `PAGES` says.
With more than one language it also compares them element for element.

- A new page goes in `PAGES` in `check.py`, in `pages` in `stamp.sh` and in `sitemap.xml`. A page
  that should stay out of search (a 404) goes in `UTILITY_PAGES` instead.
- `stamp.sh` appends `?v=<commit>` to every local `assets/` URL in the published copy, because
  Pages caches for ten minutes and the file names never change. Link assets with a plain path
  under `assets/`. It also stamps the `@import url("x.css")` lines of `assets/css/site.css` when
  that file exists.
- The only differences from terotalk's scripts are the constants at the top (`PAGES`,
  `UTILITY_PAGES`, the budget, `SITE_BASE`, the page list) and a guard for the stylesheet.

## Publishing

Nothing is live. What is left, in order:

1. **The GitHub repository.** `Barralex/terogames`, private (GitHub Pro publishes Pages from a
   private repository). If it does not exist yet:

   ```bash
   gh repo create Barralex/terogames --private \
     --description "Tero Games: the studio site and its game pages. Static, no build step, on GitHub Pages." \
     --homepage https://terogames.dev
   gh repo edit Barralex/terogames --add-topic github-pages,static-site,landing-page,game-studio,indie-games,mobile-games
   ```

   `origin` already points at it, so no `--source` or `--remote`.
2. **Push** `main`, when the owner says so. Until the port is in, the check fails and nothing is
   published: that is expected.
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
- **Nana's Workshop: Screw Puzzle:** its policy is the old page in `projects/`, never published.
  The text is kept in `../nanas-workshop/docs/privacy-policy.md`.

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
| The port | `index.html` and the pages to come | Work, no decision. Steps 1 to 3 above |
| LinkedIn link | the three footers, `href="#"` | The owner's URL |
| Google Play badge | game page, hero and closing | The file, once Google approves |
| Addresses of the pages | "From boards to pages" | The owner's yes to `/juegos/<game>/` |
| Landing footer "Privacidad" | `W3-Mar`, `href="#"` | Where it goes while policies are per game |
| "Press kit" button | landing, `#estudio` | A target, or out. "Prensa" already left the menu |
| Don Néstor's content | the game page | Name line, two paragraphs, ficha, three scenes, captures, closing line, the Play link |
| Don Néstor's policy URL | "Privacy policies" | Whether it moves here from donnestor.barral.dev |
| Nana's Workshop | `projects/` | Whether it gets a page and a policy here |
| Link preview image, favicon | `assets/` | To draw from the logo (`design/gen/logo.py`), 1200 x 630 and SVG |
| 404 page | none designed | A design, then `UTILITY_PAGES` |
| `LICENSE` | root | It still names the TeroTalk tero, Nana's Workshop and Fraunces. Rewrite when the old base goes |
| English | none designed | The old base was in English; the design is in Spanish only |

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
