---
name: wiki-backlog-triage
description: Scan a markdown second-brain raw capture backlog, identify files that do not yet have wiki source pages, classify them for ingest, and maintain a review queue. Use when the user asks what is in their raw backlog, which bookmarks or notes to ingest next, or wants a batch of approved captures processed into an llm-wiki.
---

# Wiki Backlog Triage

## Overview

Find raw captures that are not represented in `wiki/sources/`, then make the next action clear. The skill classifies; it does not mass-ingest unless the user explicitly asks for a batch.

## Scan

Run the scanner from the repository root:

```bash
python3 skills/wiki-backlog-triage/scripts/scan_backlog.py --root .
```

Useful options:

```bash
python3 skills/wiki-backlog-triage/scripts/scan_backlog.py --root . --json
python3 skills/wiki-backlog-triage/scripts/scan_backlog.py --root . --raw-dir raw/bookmarks --raw-dir raw/notes
```

The scanner matches raw files against `raw_source`, source page names, titles, and aliases. Matching is intentionally generous because the output is a human-reviewed queue.

## Classify

Use three statuses:

- `ingest-worthy`: durable, teachable, decision-relevant, connected to an active project/question, or repeatedly referenced.
- `reference-only`: useful on demand, but not worth a polished wiki page yet.
- `skip`: ephemeral, duplicate, content-free, or not useful enough to preserve.

When unsure, choose `reference-only`. It is cheap to promote later.

## Queue

Maintain a table at `wiki/syntheses/source-backlog.md` when the repo has a syntheses area. Suggested columns:

```markdown
| Status | Path | Reason | Batch |
|---|---|---|---|
| ingest-worthy | raw/bookmarks/example.md | supports [[example-question]] | 1 |
```

Preserve human changes to statuses and reasons. Row state is the queue state; avoid hidden state files.

## Batch

Only ingest a batch when the user explicitly requests it. Take the top approved rows, cap the batch at five captures, and use the `wiki-source-ingest` workflow. Closely related captures can become one hub source page plus a few deep pages instead of many thin pages.

## Guardrails

- Do not edit immutable `raw/` captures.
- Do not delete backlog items from disk.
- Do not ingest sensitive captures into a public repo.
- Keep the review queue compact enough to inspect in a pull request.
