---
name: ah-receipt-ledger
description: Import Albert Heijn digital receipt JSON into normalized CSV ledgers for a markdown second brain. Use when the user wants to process AH/Appie receipt exports, build grocery receipt/product/discount/payment ledgers, or compare grocery spending from exported receipt JSON. Netherlands-specific and experimental.
---

# AH Receipt Ledger

## Overview

Preserve AH receipt data as reviewable CSVs. This skill expects bring-your-own JSON in `.staging/ah-receipts-json/`; it does not fetch from AH or handle credentials.

## Inputs

Preferred:

```text
.staging/ah-receipts-json/*.json
```

Each file should contain one AH receipt detail payload or a wrapper around one.

## Import

Run:

```bash
python3 skills/ah-receipt-ledger/scripts/import_ah_receipts.py \
  --json-dir .staging/ah-receipts-json \
  --out-dir data/groceries
```

The importer writes:

- `ah-api-receipts.csv`
- `ah-api-products.csv`
- `ah-api-discounts.csv`
- `ah-api-payments.csv`

## Review

Check:

- receipt count and total EUR imported,
- product, discount, and payment row counts,
- product totals plus discounts versus receipt totals,
- payment totals versus receipt totals,
- unmodeled adjustment rows.

## Caveats

- This is AH/Appie-specific and Netherlands-specific.
- The import script is intentionally tolerant because payload shapes can drift.
- Raw JSON can reveal stores, payment fragments, shopping habits, and timestamps.

## Guardrails

- Never commit `.staging/ah-receipts-json/`.
- Do not add credential handling or live API fetching to this public skill.
- Prefer CSV ledgers over generated databases as the committed source of truth.
