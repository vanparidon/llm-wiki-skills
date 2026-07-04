---
name: publish-to-instapaper
description: Prepare local markdown wiki pages for Instapaper/Kobo reading and guide the user through a privacy-aware publish step. Use when the user asks to send a wiki page to Kobo, publish notes to Instapaper, read a markdown page offline on an e-reader, or export llm-wiki pages for later reading. This public skill does not handle credentials or upload content itself.
---

# Publish To Instapaper

## Overview

Prepare one or more markdown wiki pages for Instapaper/Kobo reading. This public version intentionally does not include a credentialed upload script. It renders or summarizes the page, applies a privacy gate, and then asks the user to publish with their own trusted Instapaper client, private script, or browser workflow.

## Why API Instead Of Email

Kobo's Instapaper integration syncs the main article list. Email-in saves and folder-specific organization are less reliable for Kobo reading. This skill posts HTML directly to Instapaper's `bookmarks/add` endpoint with the `content` parameter, so the note does not need a public URL.

## Workflow

1. Resolve which wiki page(s) the user means.
2. Apply the privacy gate below.
3. Render a clean local preview when useful:

   ```bash
   pandoc -f gfm -t html5 --standalone wiki/concepts/example.md -o /tmp/example.html
   ```

4. If the preview is acceptable, tell the user to publish it through their own trusted Instapaper workflow. Do not ask for Instapaper credentials and do not upload the content from this public skill.

## Markdown Handling

When rendering locally, strip or ignore YAML frontmatter, flatten Obsidian `[[wikilinks]]`, drop Dataview blocks, preserve standard Markdown, and use `pandoc` when available.

Title resolution is:

1. frontmatter `title:`
2. first H1
3. filename

## Privacy Gate

Publishing sends the page body to Instapaper. Ordinary concepts and public-source notes are usually fine. Before publishing pages with personal, financial, medical, workplace, or private source material, name the exposure and ask for explicit confirmation.

Never publish raw data files, private ledgers, credentials, or receipt/health exports.

## Requirements

- Python 3.8+
- `pandoc`
- A trusted Instapaper publishing method owned by the user
- Kobo with Instapaper enabled, if Kobo sync is the goal
