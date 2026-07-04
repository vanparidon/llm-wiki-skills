---
name: wiki-source-ingest
description: Turn a source document or pasted source-like text into a structured markdown wiki entry. Use when the user asks to ingest a file, clip text into a second brain, create a source page, connect a raw capture to wiki pages, or preserve article/note/email/meeting content in an llm-wiki style repository.
---

# Wiki Source Ingest

## Purpose

Create source-backed wiki pages without losing provenance. The target repository is a markdown knowledge base with immutable captures in `raw/`, generated pages in `wiki/`, source pages in `wiki/sources/`, a catalog in `index.md`, and optional one-file-per-change entries in `log/`.

## Workflow

1. Resolve the input.
   - If the user points at a file, read it from its current path.
   - If the user pasted text into chat, treat the chat as the source and record `raw_source: "chat"` or `raw_source: "pending"`.
   - If the file is a PDF, DOCX, RTF, HTML, or email, prefer local text extraction before visual rendering.

2. Create one page in `wiki/sources/<slug>.md`.
   - Use Dataview-friendly frontmatter when the repo uses it.
   - Include title, source location, ingest date, summary, key claims, useful short excerpts, and related links.
   - Preserve uncertainty and disagreement. Do not smooth conflicting source claims into a false consensus.

3. Identify durable entities.
   - People: `wiki/people/`
   - Organizations: `wiki/organizations/`
   - Concepts: `wiki/concepts/`
   - Projects: `wiki/projects/`
   - Questions: `wiki/questions/`

4. Create or update only pages justified by the source.
   - New pages should be useful, not stubs created for every proper noun.
   - Existing pages should get a concise claim, a link back to the source page, and updated source metadata.
   - Important claims need source support. Do not invent facts from memory.

5. Wire the catalog.
   - Add the source page to `index.md` if the repo keeps a manual catalog.
   - Add one log entry if the repo uses one-file-per-change logs.
   - Keep Obsidian `[[wikilinks]]` bidirectional where practical.

## Source Page Template

```markdown
---
title: "Source Title"
type: source
status: active
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: []
aliases: []
sources: []
source_count: 0
raw_source: "raw/path-or-chat"
---

# Source Title

## Source location

## Summary

## Key claims

## Useful excerpts

## Related
```

## Guardrails

- Never edit immutable source captures unless the user explicitly says that folder is mutable.
- Never create private raw documents to stage a paste. If the original does not exist as a file, record it as chat or pending provenance.
- Quote short excerpts accurately. Summarize the rest.
- If a page would contain personal, financial, medical, or workplace-sensitive content, make the sensitivity visible before publishing or syncing outside the private repo.
