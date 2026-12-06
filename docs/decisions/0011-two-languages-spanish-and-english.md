---
status: accepted
date: 2026-12-05
---

# Two languages: neutral Spanish by default, English under `/en/`

## Context and Problem Statement

The site was written in Rioplatense Spanish with voseo, and its privacy page carried a "Read in
English" link pointing at `#`. On 2026-12-05 the owner decided three things: the Spanish copy moves
to neutral Spanish with tú, every page gets an English version, and every page carries a small
"ES · EN" switch. The site ships no script on the policy pages (MADR `0004`), builds every page from
one JSON file per game (MADR `0008`, `0010`), and `check.py` already had the multi-language checks
of terotalk (`LANGS`, `hreflang`, canonical, `og:url`, sitemap, element-for-element parity) with a
single language in it.

## Decision Drivers

- Spanish addresses stay as they are: Google Play already knows `/juegos/<slug>/privacidad/` as the
  policy of a game, or will.
- One JSON file still rules one game, both languages included.
- The owner's first rule: defensive data. A missing translation must not stop the build or leave a
  hole in a page.
- The two languages must not drift: the same markup, so a fix in one cannot be forgotten in the
  other.
- No script, cookie or browser-language redirect: the policy page says it uses none.

## Considered Options

1. English under `/en/` with English folder words: `/en/`, `/en/games/<slug>/`,
   `/en/games/<slug>/privacy/`, the copy in an `en` block of each game's JSON.
2. English under `/en/` with the Spanish folder words (`/en/juegos/<slug>/privacidad/`), as
   terotalk does.
3. A second JSON file per game and language (`<slug>.en.json`).
4. One page that swaps its text with a script by the browser's language.

## Decision Outcome

Chosen option: "Option 1", because English readers get English addresses, the Spanish ones do not
move, and a game is still one file. Option 2 reads oddly in English. Option 3 puts a game in two
places. Option 4 breaks the script-free policy page and hides the English text from search.

How it is built:

- `design/gen/lang.py` holds the languages and their addresses (`home()`, `game_route()`,
  `privacy_route()`) and draws the switch. Every generator takes `lang` and `alt` (this page in
  every language); `sitegen.py` builds every page once per language and writes one sitemap with
  all of them. `prune()` cleans `juegos/` and `en/games/` alike.
- **Data.** `games.translated()` lays the `en` block over the Spanish field by field. What it lacks
  shows the Spanish with a `warning`; a missing or broken block is one warning. Only words are
  translated: captures, Play link, trailer, order and `page` are shared. English never adds or
  drops a part the Spanish has (descriptions, scenes and summary items go by position, a field
  with no Spanish is ignored), so the two pages keep the same markup. Known statuses translate
  themselves. A policy without English sections shows the Spanish text marked `lang="es"`.
  Both languages read the same files, so `sitegen.quiet_twice()` says a shared warning once.
- **Pages.** `html lang` is `es` (no longer `es-UY`: the copy is neutral now) or `en`;
  `og:locale` is `es_LA` or `en_US` with the other as `og:locale:alternate`; every page lists
  `hreflang` for both and `x-default` for the Spanish. The English game page uses Google's English
  badge, `assets/img/google-play-badge-en.png`, and the English trademark line. The policy pages
  first carried a link to the other language under the date ("Read in English", and on the English
  page a note that the Spanish version prevails); both went on 2026-12-05 at the owner's request,
  so the switch is the only way across. The policy text's own last section still says which
  version prevails.
- **The flags** (2026-12-05). Each code of the switch follows its flag, Uruguay for "ES" and the
  United States for "EN", inline SVG from `lang.FLAGS`, `aria-hidden`.
- **The switch.** "ES · EN" at the end of the nav, inside the header pill, on every page and on the
  three boards. Two plain links with `hreflang` and `lang`, `aria-label` "Español" and "English",
  `aria-current="page"` on the current one, a visible focus ring, inside a `role="group"` labelled
  "Idioma" or "Language". On the boards both links are `#`. At 720 px and below the nav centres, so
  the switch sits under the logo with the links, or on its own row on the policy page.
- **Gate.** `check.py` `LANGS` maps the prefix `""` and `"en/"` to their `lang`, `hreflang` and
  folder words; `counterpart()` pairs each Spanish page with its English one, and the existing
  checks run on every pair, element for element. `check_games()` runs once per language folder.
  `stamp.sh` stamps `en/index.html` and `en/games/`; `deploy.yml` publishes `en/`.

### Consequences

- Good, because a game gets its English pages from the same file, and the build passes with no
  English at all.
- Good, because a translation that adds or loses a paragraph, a list item or a link fails the gate.
- Bad, because the English policy's HTML has to keep the Spanish tags one for one.
- Bad, because the boards stay in Spanish: the English pages have no board to compare against on
  the canvas, only the generators.
- Neutral: the English pages of a game in progress may show Spanish text with a warning; the owner
  reads the warnings of the build.
- Neutral: the Spanish policy quotes the game's own button, "Avisame", as the game shows it.
