# Architecture Decision Records (MADR)

Architectural, design-porting and publishing decisions for **terogames.dev**, recorded in
[MADR](https://adr.github.io/madr/) (Markdown Any Decision Records) format.

## Index

| ID | Decision | Status | Date |
|---|---|---|---|
| [0001](0001-record-architecture-decisions-with-madr.md) | Record architecture decisions with MADR | accepted | 2026-11-30 |
| [0002](0002-build-the-site-from-the-design-generators.md) | Build the site directly from the canvas generators | accepted | 2026-11-30 |
| [0003](0003-page-addresses.md) | Use `/`, `/juegos/<game>/` and `/juegos/<game>/privacidad/` | proposed | 2026-11-30 |
| [0004](0004-serve-the-fonts-from-the-site.md) | Serve Caveat, Fredoka and Outfit from the site | accepted | 2026-11-30 |
| [0005](0005-carousel-and-reduced-motion-on-the-site.md) | Progressive carousel script and system reduced motion | accepted | 2026-11-30 |
| [0006](0006-link-preview-and-favicon.md) | Generate favicon and link preview from `C0-Logo` | accepted | 2026-11-30 |
| [0007](0007-footer-helm-link-and-per-game-privacy.md) | Link privacy from each game's ficha and point "Quién está al timón" to `barral.dev` | accepted | 2026-11-30 |
| [0008](0008-one-json-file-per-game.md) | One JSON file per game drives the landing, the game pages, the sitemap and the gate | accepted | 2026-11-30 |
| [0009](0009-links-glide-and-the-scroll-stays-plain.md) | Links glide, and the scroll stays the browser's | accepted | 2026-12-01 |
| [0010](0010-build-the-pages-at-deploy-and-keep-the-policy-in-the-json.md) | Build the pages at deploy time, and keep a game's policy inside its JSON | accepted | 2026-12-01 |
| [0011](0011-two-languages-spanish-and-english.md) | Two languages: neutral Spanish by default, English under `/en/` | accepted | 2026-12-05 |
| [0012](0012-structured-data-and-search-wording.md) | Structured data (JSON-LD) and search wording on the site pages | accepted | 2026-12-05 |

## Rules

- Every decision that changes how the site is generated, routed, checked or deployed gets a new
  numbered MADR file or updates a `proposed` one.
- Statuses: `proposed` (assumed to unblock work, awaiting owner confirmation), `accepted`,
  `deprecated`, `superseded by NNNN`.
- Keep records concise, in English, and without em dashes.

## Template

```markdown
---
status: proposed | accepted | deprecated | superseded by NNNN
date: YYYY-MM-DD
---

# Short noun phrase of the decision

## Context and Problem Statement

What problem or question forces a choice?

## Decision Drivers

- Driver 1
- Driver 2

## Considered Options

1. Option 1
2. Option 2

## Decision Outcome

Chosen option: "Option 1", because ...

### Consequences

- Good, because ...
- Bad, because ...
```
