# Public LLM-Wiki Skills

Reusable agent skills extracted from a markdown second-brain workflow.

The package is intentionally plain: one folder per skill, `SKILL.md` as the contract, and scripts only where deterministic parsing or checking matters.

## Skills

Core wiki skills:

- `wiki-source-ingest`: turn source files or pasted text into source-backed wiki pages.
- `wiki-backlog-triage`: scan raw captures, find unprocessed files, and maintain a review queue.
- `wiki-lint`: audit broken wikilinks, orphan pages, frontmatter drift, stale claims, and source gaps.
- `cornell-chaser`: interview the user for active-recall "My Take" bullets.
- `nightly-wiki-research`: improve exactly one weak concept page or open question per run.
- `publish-to-instapaper`: prepare wiki pages for privacy-aware Instapaper/Kobo reading.

Integration skills:

- `coros-weekly-report`: write weekly health reports and CSV ledgers from COROS data.
- `coros-session-review`: explain one COROS workout in depth.
- `ah-receipt-ledger`: import Albert Heijn receipt JSON into normalized grocery CSV ledgers.

## Expected Wiki Shape

These skills assume a repo roughly like:

```text
raw/                 immutable captures
wiki/                generated or curated wiki pages
wiki/sources/        source pages
wiki/concepts/       concept pages
wiki/questions/      open questions
wiki/syntheses/      dashboards and queue pages
data/                optional CSV ledgers
index.md            optional manual catalog
log/                 optional one-file-per-change log
```

The conventions are configurable. If your repo uses different paths, tell the agent before running a skill.

## Example Prompts

```text
Ingest raw/bookmarks/vector-databases.md into my wiki.
Triage my raw backlog and show what is worth ingesting.
Lint this wiki for broken links and orphan pages.
Run a Cornell session for the oldest three concept pages.
Run tonight's wiki research pass.
Make this week's COROS report.
Analyze my last threshold run from COROS.
Import AH receipts from .staging/ah-receipts-json into data/groceries.
Send the RAG page to my Kobo.
```

## Publishing Notes

- Do not publish private raw captures, health data, receipts, or CSV ledgers.
- The AH skill is experimental and works from exported JSON only. It does not fetch from AH or handle credentials.
- The COROS skills assume the user has authorized access to their own data through a connector or export.
- The Instapaper/Kobo skill does not upload or handle credentials; it keeps the privacy gate before a user-owned publish step.
- The examples under `examples/toy-wiki/` and `examples/ah-json/` are fake.

## Install

Copy the skill folders you want into your agent's skills directory, or point your agent at this repository if it supports loading skills from a repo.

Each skill is self-contained. Start with `wiki-lint` and `wiki-source-ingest` if you are building a new llm-wiki.
