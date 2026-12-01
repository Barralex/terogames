---
status: accepted
date: 2026-11-30
---

# Record architecture decisions with MADR

## Context and Problem Statement

`terogames.dev` shares a dual representation: a Claude Design canvas (`design/canvas/project/`)
where visual and motion design happens, and plain static pages served on GitHub Pages with strict
privacy, performance and quality-gate constraints. Choices around porting, URLs, third-party
requests and asset generation need an explicit, versioned record alongside `CLAUDE.md`.

## Decision Drivers

- Explicit request from the owner to track decisions with ADR / MADR.
- Clear separation between settled (`accepted`) decisions and reversible assumptions (`proposed`).
- Plain Markdown inside the repository, versioned in Git with zero extra tooling.

## Considered Options

1. MADR (Markdown Any Decision Records) in `docs/decisions/`.
2. Nygard-style unstructured ADRs without frontmatter or options list.
3. Inline prose notes in `CLAUDE.md` only.

## Decision Outcome

Chosen option: "MADR in `docs/decisions/`", because YAML frontmatter (`status`, `date`) plus
structured `Context`, `Decision Drivers`, `Considered Options` and `Decision Outcome` make trade-offs
and pending assumptions visible at a glance while keeping `CLAUDE.md` focused as the operational
guide.

### Consequences

- Good, because assumptions made to keep work moving are explicitly marked `proposed` until the
  owner confirms or changes them.
- Good, because future agents and contributors can inspect why an option was ruled out without
  reopening settled questions.
- Bad, because updating a decision requires keeping both its MADR file and `CLAUDE.md` in sync.
