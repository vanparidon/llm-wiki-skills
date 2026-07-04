---
name: cornell-chaser
description: Guide a user through active recall for Cornell-style concept pages in a markdown second brain. Use when the user wants to fill "My Take" bullets, work through a Cornell inbox, review concepts from memory, or mark human summaries complete. The agent interviews and transcribes; it must not author the user's synthesis.
---

# Cornell Chaser

## Overview

Turn passive concept pages into remembered concepts. The agent brings the queue, asks for recall, and writes only the user's own summary.

## Page Convention

This skill expects general-knowledge concept pages with:

- `type: concept`
- `human_summary: false`
- A `## My Take` section near the top
- Three empty bullets or equivalent placeholders

Applied project records should not be forced into the Cornell pattern.

## Workflow

1. Find candidate pages:

   ```bash
   rg -l "human_summary: false" wiki/concepts
   ```

2. Sort oldest first by `created:` or file age. Show a short queue with titles and age.

3. Run a small session. Default to three pages and cap at five unless the user names specific pages.

4. For each page, ask for three bullets from memory first:
   - What is the gist?
   - What surprised you?
   - What does it connect to?

5. If the user asks for a refresher, summarize the page briefly, then ask again.

6. Write the user's bullets verbatim with only approved typo cleanup. Flip `human_summary: true` only when the user supplies the summary.

7. Leave skipped or weak pages as `human_summary: false`.

## Guardrails

- Do not write the bullets yourself.
- Do not improve the user's wording beyond light cleanup they accept.
- Do not flip `human_summary` for a skipped page.
- Do not add Cornell scaffolding to applied or personal record pages unless the user explicitly wants that system.
