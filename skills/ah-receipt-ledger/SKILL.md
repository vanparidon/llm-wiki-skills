---
name: ah-receipt-ledger
description: Import Albert Heijn digital receipt JSON into normalized CSV ledgers for a markdown second brain. Use when the user wants to process AH/Appie receipt exports, build grocery receipt/product/discount/payment ledgers, compare grocery spending, or experiment with the unofficial AH receipt API. Netherlands-specific and experimental.
---

# AH Receipt Ledger

## Overview

Preserve AH receipt data as reviewable CSVs. The safe default is bring-your-own JSON in `.staging/ah-receipts-json/`. The optional fetch path uses unofficial endpoints and may break.

## Inputs

Preferred:

```text
.staging/ah-receipts-json/*.json
```

Each file should contain one AH receipt detail payload or a wrapper around one.

Optional experimental fetch:

```bash
python3 skills/ah-receipt-ledger/scripts/fetch_ah_receipts.py --help
```

Do not store credentials or refresh tokens in the repo.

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
- AH's private API is not a stable public contract.
- The import script is intentionally tolerant because payload shapes can drift.
- Raw JSON can reveal stores, payment fragments, shopping habits, and timestamps.

## Guardrails

- Never commit `.staging/ah-receipts-json/`.
- Never print tokens in logs.
- Never add live credential persistence unless the user explicitly requests it and the repo is private.
- Prefer CSV ledgers over generated databases as the committed source of truth.
