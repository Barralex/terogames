<div align="center">

<img src="docs/readme/landing-day.png" width="100%" alt="The Tero Games landing by day: the headline Sumérgete un rato, a lighthouse on a headland and bottles riding the swell">
<br><br>

[![Site](https://img.shields.io/badge/site-terogames.dev-0F6F96?style=flat-square)](https://terogames.dev/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-static-0A4874?style=flat-square&logo=github&logoColor=white)](https://terogames.dev/)
[![Build](https://img.shields.io/badge/build-one%20JSON%20per%20game-F2B84B?style=flat-square)](#one-file-one-game)
[![License](https://img.shields.io/badge/license-proprietary-072B50?style=flat-square)](LICENSE)

### Sumérgete un rato.

Tero Games is an independent studio from Uruguay.<br>
Handcrafted puzzle games with stories, made with care.

</div>

---

## The site

The studio's site: a landing, one page per game and the privacy policy each game needs for the
store, in Spanish and in English. Everything is drawn in code as inline SVG and it all moves: the water, the bottles, the
whales, the kelp. The day on the landing lasts sixty seconds and the lighthouse is lit only at
night.

<img src="docs/readme/landing-night.png" width="100%" alt="The same landing at night: the moon is up and the lighthouse beam crosses the sky">

Each game gets a page of its own, in night water, with three phones fanned out in the hero. This
is the template, before a game fills it:

<img src="docs/readme/game-page.png" width="100%" alt="The game page template: a name, one line, a Google Play button and three phones over deep blue water with jellyfish">

And its policy, on light chart paper so it reads easily after so much sea. The policy page ships
no script and makes no third-party request:

<img src="docs/readme/policy.png" width="100%" alt="The privacy policy page: chart paper, a compass rose and a four point summary">

## One file, one game

A game is one JSON file, `data/games/<slug>.json`: its copy, its Play link, the names of its
captures and the text of its policy. From that file the build writes the bottle on the landing,
`/juegos/<slug>/`, `/juegos/<slug>/privacidad/`, their English twins under `/en/games/<slug>/` and
the sitemap entries. The English copy is an `en` block in the same file. Remove the file and all
of it goes.

The pages themselves are not in this repository. They are built from the data on every deploy, and
the same way on your machine.

The loader is defensive by rule: an unknown field is ignored, a missing or wrong one falls back
with a warning, a broken file is skipped and the rest are built. Every such case has a test.

Every field is in [`data/README.md`](data/README.md).

## Under the hood

- **Design first.** The pages were designed on a canvas, mirrored in [`design/`](design/README.md)
  with the Python that draws every board. The site is written by those same generators, so a page
  and its board cannot drift apart.
- **No framework.** Plain HTML and CSS, one small script for the carousels, fonts served from the
  site itself.
- **A gate before every deploy.** `.github/scripts/check.py` fails on malformed HTML, a page over
  its weight budget, a broken local reference, a wrong canonical or social tag, and on data and
  pages that disagree. A failed check leaves the live site as it was.
- **Decisions on record**, in MADR format under [`docs/decisions/`](docs/decisions/README.md).

## Requirements

- Python 3.10 or later and `pip install -r design/gen/requirements.txt` (numpy).
- Chrome or Edge, only to shoot a board to PNG.

```bash
python design/gen/build.py                # the boards and the site
python -m unittest discover design/gen    # the data loader
python .github/scripts/check.py           # the gate
python -m http.server 8765                # then open http://127.0.0.1:8765/
```

Conventions, design tokens and open work: [CLAUDE.md](CLAUDE.md).

## License

All rights reserved. The code is public to read, not to reuse: see [LICENSE](LICENSE). The Tero
Games name and logo, and the names and copy of its games, belong to their owner. The fonts in
`assets/fonts/` are under the SIL Open Font License 1.1.
