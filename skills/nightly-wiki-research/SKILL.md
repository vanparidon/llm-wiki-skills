---
name: nightly-wiki-research
description: "Run a narrow self-maintenance pass for an llm-wiki: choose one weak general-knowledge page or open question, research it, improve it with citations, and stop. Use for scheduled nightly wiki improvement, Karpathy-style autoresearch loops, deepening one concept page, or improving a second-brain page without doing a broad lint pass."
---

# Nightly Wiki Research

## Overview

Improve one page per run. This is the depth-first counterpart to `wiki-lint`, which is broad and mostly mechanical.

## Select One Target

Run:

```bash
python3 skills/nightly-wiki-research/scripts/pick_target.py --root . --date YYYY-MM-DD
```

Target priority:

1. Missing general-knowledge concept pages linked multiple times.
2. General-knowledge concept pages with no sources.
3. General-knowledge stubs.
4. Open questions.
5. Oldest stale concept page.

If no useful target exists, stop without inventing work.

## Research

Use current, credible sources. Prefer primary docs, papers, official pages, books, or reputable technical writing. Avoid SEO filler. Cite important claims in the page's `sources:` frontmatter or a supporting sources section.

## Edit

- Keep the page concise.
- Preserve any human-authored `## My Take` section.
- Mark unresolved uncertainty instead of overclaiming.
- Add backlinks to related pages.
- Update `updated:` and `source_count` when the repo uses those fields.

## Validation

Before finishing, run the wiki lint script or the repo's own link checks. Reject the edit if it introduces broken links, source-count drift, or unsupported claims.

## Guardrails

- Exactly one target per run.
- Do not touch private, applied, or journal pages unless the user explicitly includes them.
- Do not fill human-summary sections.
- Do not merge or publish automatically without the user's review process.
