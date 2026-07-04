---
name: publish-to-instapaper
description: Publish local markdown wiki pages to Instapaper so they sync to a Kobo e-reader. Use when the user asks to send a wiki page to Kobo, publish notes to Instapaper, read a markdown page offline on an e-reader, or export llm-wiki pages through Instapaper's API. Manual/privacy-sensitive by default because page content leaves the local repo.
---

# Publish To Instapaper

## Overview

Render one or more markdown wiki pages to HTML and push them to Instapaper with the Full API. Pages land in Instapaper's main article list, which Kobo syncs through its built-in Instapaper integration.

The helper script is `scripts/instapaper_publish.py`.

## Why API Instead Of Email

Kobo's Instapaper integration syncs the main article list. Email-in saves and folder-specific organization are less reliable for Kobo reading. This skill posts HTML directly to Instapaper's `bookmarks/add` endpoint with the `content` parameter, so the note does not need a public URL.

## One-Time Setup

1. Create an Instapaper API application at <https://www.instapaper.com/developers/applications/create>.
2. Run:

   ```bash
   python3 skills/publish-to-instapaper/scripts/instapaper_publish.py auth
   ```

The script prompts for consumer key, consumer secret, Instapaper username, and password. It exchanges them for an OAuth token and stores that token outside the repo at `~/.config/instapaper/credentials.json` with mode `0600`. The password is not stored.

## Publish

Preview without sending:

```bash
python3 skills/publish-to-instapaper/scripts/instapaper_publish.py publish wiki/concepts/example.md --dry-run
```

Send one or more pages:

```bash
python3 skills/publish-to-instapaper/scripts/instapaper_publish.py publish wiki/concepts/example.md
python3 skills/publish-to-instapaper/scripts/instapaper_publish.py publish wiki/concepts/a.md wiki/concepts/b.md
```

Optional flags:

- `--title "Title"` overrides the detected title for a single page.
- `--url "https://example.local/page"` overrides the stable placeholder URL used for Instapaper deduplication.

## Markdown Handling

The script strips YAML frontmatter, flattens Obsidian `[[wikilinks]]`, drops Dataview blocks, preserves standard Markdown, and uses `pandoc` to render HTML.

Title resolution is:

1. `--title`
2. frontmatter `title:`
3. first H1
4. filename

## Privacy Gate

Publishing sends the page body to Instapaper. Ordinary concepts and public-source notes are usually fine. Before publishing pages with personal, financial, medical, workplace, or private source material, name the exposure and ask for explicit confirmation.

Never publish raw data files, private ledgers, credentials, or receipt/health exports.

## Requirements

- Python 3.8+
- `pandoc`
- Instapaper account and API credentials
- Kobo with Instapaper enabled, if Kobo sync is the goal
