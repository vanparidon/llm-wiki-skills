---
name: wiki-lint
description: Audit a markdown llm-wiki or Obsidian-style knowledge base for broken wikilinks, orphan pages, duplicate or stale pages, source-support gaps, and frontmatter drift. Use when the user asks to lint, health-check, audit, repair links, find orphan pages, or prepare a second-brain repo for publication.
---

# Wiki Lint

## Overview

Run a maintenance pass over a markdown knowledge base. Report first. Apply only mechanical fixes when the user asks for fixes.

## Mechanical Checks

Run:

```bash
python3 skills/wiki-lint/scripts/wiki_lint.py --root .
```

Use `--json` for machine-readable output. Use `--fix` only for safe repairs such as removing a trailing `.md` from a wikilink when the target resolves without it.

## Human Checks

After the script, inspect:

- Duplicate pages covering the same concept.
- Stale claims, especially prices, dates, current product behavior, laws, APIs, and company facts.
- Concepts linked often but missing pages.
- Source pages that lack backlinks from the pages they support.
- General-knowledge concept pages with no sources.
- Private material that would block public release.

## Severity

- `HIGH`: broken links used repeatedly, contradictions, central orphan pages, or stale high-impact claims.
- `MEDIUM`: single important broken links, unsourced substantial pages, duplicate pages.
- `LOW`: cosmetic frontmatter drift, weak backlinks, minor stale wording.

## Output

Write a short report grouped by severity. For each finding include file path, one-line issue, and suggested fix. Cap each category so the report remains actionable.

If the repo keeps reports, save to `wiki/maintenance/lint-YYYY-MM-DD.md`. If not, answer in chat.

## Guardrails

- Do not create factual pages from memory. Research claims and cite sources.
- Do not delete pages automatically.
- Do not rename pages without updating backlinks and aliases.
- Do not treat generated dashboards, archives, caches, or private raw captures as public wiki coverage.
