---
status: accepted
date: 2026-12-05
---

# Structured data (JSON-LD) and search wording on the site pages

## Context and Problem Statement

The owner wants people who search "Tero Games", "terogames", "El Kiosco de Don Néstor" or "Don
Néstor" to find terogames.dev. Another "Tero Games" exists on Steam, so search engines need to be
told which studio this is (independent, from Uruguay) and what its game is (an Android word search).
The pages carried only a title "Tero Games" or "<name> · Tero Games" and the tagline as their
description. Growth tricks are out: brand and game-name searches only, organic.

## Decision Drivers

- Everything comes from `data/games/<slug>.json` (MADR `0008`, `0010`); nothing names a game in code.
- The boards stay byte for byte: structured data is a site matter (MADR `0002`).
- The policy pages promise no scripts (MADR `0004`).
- Defensive data: a missing or wrong field is left out, never invented, never a crash.
- The two languages keep the same markup (MADR `0011`).

## Considered Options

1. schema.org JSON-LD in the head of the landing and the game pages, written by
   `design/gen/ld.py` from the game data, plus search-only `seo_title` and `seo_description` fields.
2. Microdata attributes in the body markup.
3. Only better titles and descriptions, no structured data.

## Decision Outcome

Chosen option: "Option 1", because JSON-LD sits apart from the body (the boards and the visible
page do not change) and is what Google recommends. Option 2 would touch the markup the boards share.
Option 3 does not tell the two "Tero Games" apart.

What is emitted, through `site_page.emit(data=...)`:

- **Landing** (`/`, `/en/`): one `@graph` with a `WebSite` (`@id` `<home>#website`, per language,
  `inLanguage`, `alternateName` "terogames" and "Tero Games Uruguay") and the `Organization`
  (`@id` `https://terogames.dev/#org`: logo, email, address and founding place Uruguay, a
  description in the page's language).
- **Game page**: a `WebPage` (the canonical, the page's language, part of that language's
  `WebSite`), the game and the `Organization`. The game is typed `["VideoGame",
  "MobileApplication"]`: Google's software app documentation supports `VideoGame` only when it is
  co-typed with another app type, and the game is an Android app. Its `inLanguage` is the game's own
  language, read from the Spanish `ficha.idioma`; the page's language is on the `WebPage`.
  `alternateName` comes from the new `alternate_names` field; `image` from the main capture;
  `offers` with price 0 only if the Spanish `ficha.precio` starts with "Gratis" (or "Gratuito",
  "Free"); `installUrl` and `sameAs` (the Play listing) only while the Spanish `status` is
  "Publicado", since the link does not answer for the public before production. The trailer is a
  `VideoObject` only with the new `trailer.uploaded` date: Google requires `uploadDate`, and a date
  is never guessed.
- **Policy pages**: nothing.
- The JSON is `json.dumps` with `<`, `>` and `&` written as `<`, `>`, `&`, so no
  value can close the script or open a comment.
- **Logo**: `assets/img/logo.png`, 512 x 512, the `C0-Logo` splash lockup in a square, rendered by
  `site_page.assets()` the way `og.png` is (MADR `0006`) and committed: Google asks for a square
  raster of 112 px or more, and `favicon.svg` is a vector.
- **Search wording**: the landing title and description live in `w3.COPY` (`seo_title`,
  `seo_desc`); a game has optional `seo_title` and `seo_description` (and in its `en` block). Missing,
  they fall back to "<name> · Tero Games" and the tagline; wrong or empty, the same with a warning.
  `og:site_name` stays "Tero Games".
- **Gate**: `check.py` fails when a JSON-LD block does not parse, has no schema.org context, has a
  main url (first node) other than the canonical, points at a local asset that is missing, is
  missing on a landing or game page, or sits on a policy page. It fails on a title over 70
  characters, an empty title or description, or an em dash in either; it warns over 60 and 160
  characters, and when a game with a page has no `seo_title` or `seo_description` in either language.

### Consequences

- Good, because the studio, its country and its game are described once, from the same data.
- Good, because a game that reaches production gets its Play link into the data by changing its
  status, and nothing else.
- Neutral: with no ratings or reviews, Google shows no rich result for the game; the data still
  ties the names to the site.
- Neutral: the trailer is out of the structured data until its upload date is in the JSON.
- Bad, because the landing and game pages now carry one inert `<script>` each; the policy pages
  stay script-free.
