# Games data

One file is one game. `python design/gen/build.py` reads this folder and writes the bottle on the
landing, the game page, its policy page and `sitemap.xml`. No Python is edited to add, change or
remove a game. The why is in
[`docs/decisions/0008`](../docs/decisions/0008-one-json-file-per-game.md).

```
data/games/<slug>.json            the game, all of it. The file name is its address: /juegos/<slug>/ and /en/games/<slug>/
assets/games/<slug>/              optional, its captures
```

## Adding a game

1. Copy `games/don-nestor.json` to `games/<slug>.json`. The slug is lowercase letters, digits and
   hyphens (`cruzadas`, `nanas-workshop`).
2. Fill it in. Every field is optional; what is missing is left out of the page.
3. Put the captures in `assets/games/<slug>/` and name them in the JSON.
4. If the game has a policy, write its sections in `privacy.sections`.
5. Fill in the search fields, in Spanish and in its `en` block: see "SEO checklist" below.
6. Run `python design/gen/build.py`, then `python .github/scripts/check.py`.

### SEO checklist

The why and the manual steps after a launch are in the "SEO" section of `CLAUDE.md`.

- `seo_title`, ES and EN: `<name> · <genre> para Android` / `<name> · <genre> for Android`, about
  60 characters at most (`check.py` fails over 70).
- `seo_description`, ES and EN: about 150 characters, naming the game, its genre, Android and Tero
  Games. No em dash. `check.py` warns when either field is missing in either language.
- `alternate_names`: the short names people search for ("Don Néstor").
- `captures`: the first one is the image of the game in the structured data.
- `trailer.uploaded`: the date the video went up on YouTube, if there is a trailer. Without it the
  trailer stays on the page but not in the structured data.
- `status`: "Publicado" only once the game is in Play production; that is what puts the Play link
  into the structured data.
- `ficha.precio` starting with "Gratis" marks the game free (`price: 0`) in the structured data;
  `ficha.idioma` gives the game's languages there.

Removing the JSON and building again removes the bottle, both pages and the sitemap entries.
The landing shows one bottle per file and nothing else: no placeholders fill the row. Every bottle
of a game with a page is a link to it; with `"page": false` it is a teaser and not a link.

## Fields

| Field | What it is | Missing |
|---|---|---|
| `order` | Whole number. Position on the landing, lowest first; ties go by slug | The game goes last |
| `page` | `false` shows the bottle on the landing with no page behind it (a teaser) | `true` |
| `name` | Name of the game, 24 characters | The slug |
| `alternate_names` | List of other names people search for (`["Don Néstor"]`), up to five. Only in the structured data (JSON-LD). An `en` list replaces it on the English page | None |
| `seo_title` | The `<title>`, `og:title` and `twitter:title` of the game page, about 60 characters. Not shown on the page | "<name> · Tero Games" |
| `seo_description` | The meta, `og:` and `twitter:` description and the structured data description, about 150 characters. Not shown on the page | The tagline |
| `status` | The label on the bottle on the landing (the game page shows no status chip: the badge or the lockup says it): "Publicado", "Próximamente", "En desarrollo", "En el taller". Only "Publicado" (any case) puts the Google Play badge on the page, and only with a valid `play_url`; any other value, or none, shows our "Próximamente en Google Play" lockup instead. See "Status and the Play badge" | "Próximamente" |
| `genre` | The only chip of the hero, over the name, and "Género" in the ficha | No chip |
| `bottle_line` | The line under the name on the landing | The genre |
| `tagline` | The line under the name on the game page, 80 characters. Also the page description for search and link previews when there is no `seo_description` | No line |
| `play_url` | The Google Play listing, `https://play.google.com/...`. Any other address is ignored. Linked by the badge once the game is "Publicado" | No badge |
| `bottle.capture` | The capture inside the bottle | A stand-in drawing |
| `bottle.scene` | The stand-in world inside the bottle while it has no capture: `"dia"`, `"tarde"` or `"noche"` | Day, dusk and night in turn, by position |
| `bottle.focus` | Which part of the capture shows through the glass, as `"50% 30%"` (across, down) | `"50% 30%"` |
| `captures` | Three captures for the hero: the main one, the left one, the right one | Stand-in drawings |
| `description` | List of paragraphs, 300 characters each | No "De qué va" text |
| `ficha` | `genero`, `plataforma`, `idioma`, `precio`, `edad`, one line each | That cell is left out |
| `scenes` | Up to six steps, each with `title` (32, a verb: "Juega"), `text` (140) and `capture`, numbered in order. Two or more make the carousel | No "Así se juega" |
| `scenes[].compare` | `{"before": "<file>", "after": "<file>"}`: the step shows a before and after with a curtain to drag. Both captures must exist, or it is dropped with a warning and the step shows its `capture`. A step with only `compare` is kept | A plain capture |
| `trailer.youtube` | A YouTube link (`youtu.be/...`, `watch?v=...`, `embed/...`, `shorts/...`) or the 11-character id | No trailer block |
| `trailer.cover` | A 16:9 image shown before the click | A stand-in drawing |
| `trailer.uploaded` | The date the video was uploaded to YouTube, `2026-11-30`. Only for the structured data, which needs it to describe the video | The trailer is left out of the structured data |
| `closing` | The line over the last button, 48 characters | The name |
| `privacy.subtitle` | The line under "Política de privacidad" | "<name>, juego para Android de Tero Games." |
| `privacy.updated` | The date of the policy, `2026-11-27` | No date |
| `privacy.summary` | "En pocas palabras": a list of `{ "icon", "text" }`. Icons: `phone`, `stats`, `ads`, `adult`; anything else is a check mark | No summary |
| `en` | The English copy, see below | The English pages show the Spanish, with one warning |

The character counts are the ones of board `G0-Campos`. Going over only prints a warning.

## English

Every page is built twice, in Spanish and in English (MADR `0011`). The English copy is the `en`
block of the same file, with the same names as the Spanish fields:

```json
"en": {
  "name": "El Kiosco de Don Néstor",
  "status": "Coming soon",
  "genre": "Word search",
  "bottle_line": "Word search · a newsstand in Montevideo",
  "tagline": "Calm word searches to fix up Don Néstor's newsstand, little by little.",
  "description": ["...", "..."],
  "ficha": { "genero": "Word search", "plataforma": "Android", "idioma": "Spanish", "precio": "Free, with ads", "edad": "12+" },
  "scenes": [{ "title": "Play", "text": "..." }],
  "closing": "Come on in, Néstor is keeping your magazines.",
  "privacy": { "subtitle": "...", "summary": [{ "text": "..." }], "sections": [{ "title": "...", "html": ["<p>...</p>"] }] }
}
```

- Only the words change. `order`, `page`, `play_url`, `bottle`, `captures`, `trailer` and every
  `capture` and `compare` of a scene are shared: an `en` copy of them is ignored. `privacy.updated`
  is shared too and written as "Last updated: December 1, 2026." `seo_title` and
  `seo_description` are translated like the copy; `alternate_names` is shared unless the block
  gives its own list, with no warning.
- What the block lacks shows the Spanish, with a `warning: <slug> [en]: no "<field>"` line. A
  missing or broken block is one warning, and the English pages carry the Spanish copy.
- English never adds a part the Spanish lacks, nor drops one: `description`, `scenes` and the
  policy summary go by position, extra items are left out with a warning, and a field with no
  Spanish is ignored. That keeps the two pages element for element alike, which `check.py` checks.
- The statuses of the table above need no translation: "Publicado", "Próximamente", "En
  desarrollo" and "En el taller" become "Out now", "Coming soon", "In development" and "In the
  workshop" by themselves.
- `privacy.sections` is taken whole: its HTML must keep the tags of the Spanish one (the same
  paragraphs, lists, links and bold). Without it the English policy page shows the Spanish text,
  marked `lang="es"`. `privacy.subtitle` falls back to "<name>, an Android game by Tero Games."
- An old `privacy.english_url` is ignored. The policy pages carry no link to the other language
  under the date: the ES · EN switch of the header is the way across.

## Status and the Play badge

The Spanish `status` decides, for both languages (an `en.status` only changes the words):

| `status` | `play_url` | Hero and closing block | Footer |
|---|---|---|---|
| "Publicado" | valid | Google's badge, linked to the listing | "Google Play y el logotipo de Google Play son marcas comerciales de Google LLC." |
| "Publicado" | missing or invalid | Nothing | Nothing |
| anything else, missing or not text | any | "Próximamente en Google Play" ("Coming soon to Google Play"), not a link | "Google Play es una marca comercial de Google LLC." |

Google's badge says "get it" and may not be altered, so a game that is not out yet never carries
it. **When a game goes to Play production:** set `status` to "Publicado", check that `play_url`
opens for everyone (signed out of Google), run `python design/gen/build.py`. The badge replaces
the lockup by itself.

Google also has an official "Pre-register on Google Play" badge (Partner Marketing Hub, the
download needs a Hub account). It could back a future "Preinscripción" status if pre-registration
is turned on in Play Console. Not implemented.

## Captures

A capture is named by its file name alone (`"capture": "mapa.png"`) and lives in
`assets/games/<slug>/`. PNG, JPG or WebP, portrait, 1080 x 2340. A name that is empty, or whose
file is not on disk, shows the stand-in drawing of the canvas instead, so a page can be built
before its captures exist.

## Privacy policy

The text of the policy is in the game's own file, in `privacy.sections`:

```json
"privacy": {
  "subtitle": "El Kiosco de Don Néstor, juego para Android de Tero Games.",
  "updated": "2026-11-27",
  "summary": [{ "icon": "phone", "text": "El juego no te pide cuenta." }],
  "sections": [
    { "title": "Quiénes somos", "html": ["<p>Tero Games.</p>", "<ul><li>Uruguay</li></ul>"] }
  ]
}
```

A section is a `title` (text, the page numbers it by position) and its `html`: the paragraphs and
lists under it, as one string or a list of strings. Any number of sections. With no section the
game has no policy page and its ficha has no "Privacidad" cell. A section with no title is skipped.
The policy page ships no script and makes no third-party request.

## What the build does with bad data

It never stops. An unknown field is ignored. A missing field, or one of the wrong kind, falls back
to what the table says and prints a `warning:` line. A file that is not valid JSON, or whose name
is not a slug, is skipped with a warning and the other games are built. Text is escaped, so
markup in the copy shows as text, and an em dash is replaced by a comma (the site never carries
one). `design/gen/test_games.py` has a test for each case:

```bash
python -m unittest discover design/gen
```
