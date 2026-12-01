# Games data

One file is one game. `python design/gen/build.py` reads this folder and writes the bottle on the
landing, the game page, its policy page and `sitemap.xml`. No Python is edited to add, change or
remove a game. The why is in
[`docs/decisions/0008`](../docs/decisions/0008-one-json-file-per-game.md).

```
data/games/<slug>.json            the game, all of it. The file name is its address: /juegos/<slug>/
assets/games/<slug>/              optional, its captures
```

## Adding a game

1. Copy `games/don-nestor.json` to `games/<slug>.json`. The slug is lowercase letters, digits and
   hyphens (`cruzadas`, `nanas-workshop`).
2. Fill it in. Every field is optional; what is missing is left out of the page.
3. Put the captures in `assets/games/<slug>/` and name them in the JSON.
4. If the game has a policy, write its sections in `privacy.sections`.
5. Run `python design/gen/build.py`, then `python .github/scripts/check.py`.

Removing the JSON and building again removes the bottle, both pages and the sitemap entries.
The landing shows one bottle per file and nothing else: no placeholders fill the row. Every bottle
of a game with a page is a link to it; with `"page": false` it is a teaser and not a link.

`games/ejemplo-dos.json` and `games/ejemplo-tres.json` are mock games, there only so the landing
shows three bottles. Delete them once real games are in.

## Fields

| Field | What it is | Missing |
|---|---|---|
| `order` | Whole number. Position on the landing, lowest first; ties go by slug | The game goes last |
| `page` | `false` shows the bottle on the landing with no page behind it (a teaser) | `true` |
| `name` | Name of the game, 24 characters | The slug |
| `status` | The label on the bottle and the amber chip of the hero: "Publicado", "Próximamente", "En desarrollo", "En el taller" | "Próximamente" |
| `genre` | The first chip of the hero and "Género" in the ficha | No chip |
| `bottle_line` | The line under the name on the landing | The genre |
| `tagline` | The line under the name on the game page, 80 characters. Also the page description for search and link previews | No line |
| `play_url` | The Google Play listing, `https://play.google.com/...`. Any other address is ignored | The button points nowhere |
| `bottle.capture` | The capture inside the bottle | A stand-in drawing |
| `bottle.scene` | The stand-in world inside the bottle while it has no capture: `"dia"`, `"tarde"` or `"noche"` | Day, dusk and night in turn, by position |
| `bottle.focus` | Which part of the capture shows through the glass, as `"50% 30%"` (across, down) | `"50% 30%"` |
| `captures` | Three captures for the hero: the main one, the left one, the right one | Stand-in drawings |
| `description` | List of paragraphs, 300 characters each | No "De qué va" text |
| `ficha` | `genero`, `plataforma`, `idioma`, `precio`, `edad`, one line each | That cell is left out |
| `scenes` | Up to six, each with `title` (32), `text` (140) and `capture`. Two or more make the carousel | No "Así se juega" |
| `trailer.youtube` | A YouTube link (`youtu.be/...`, `watch?v=...`, `embed/...`, `shorts/...`) or the 11-character id | No trailer block |
| `trailer.cover` | A 16:9 image shown before the click | A stand-in drawing |
| `closing` | The line over the last button, 48 characters | The name |
| `privacy.subtitle` | The line under "Política de privacidad" | "<name>, juego para Android de Tero Games." |
| `privacy.updated` | The date of the policy, `2026-11-27` | No date |
| `privacy.english_url` | Where "Read in English" goes | No link |
| `privacy.summary` | "En pocas palabras": a list of `{ "icon", "text" }`. Icons: `phone`, `stats`, `ads`, `adult`; anything else is a check mark | No summary |

The character counts are the ones of board `G0-Campos`. Going over only prints a warning.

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
