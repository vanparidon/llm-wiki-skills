# Examples

`toy-wiki/` is a fake markdown wiki for testing the core skills.

`ah-json/` contains a fake AH receipt payload for testing `ah-receipt-ledger`.

Example checks:

```bash
python3 skills/wiki-backlog-triage/scripts/scan_backlog.py --root examples/toy-wiki
python3 skills/wiki-lint/scripts/wiki_lint.py --root examples/toy-wiki --json
python3 skills/nightly-wiki-research/scripts/pick_target.py --root examples/toy-wiki --date 2026-07-04
python3 skills/ah-receipt-ledger/scripts/import_ah_receipts.py --json-dir examples/ah-json --out-dir /tmp/ah-ledger-test
pandoc -f gfm -t html5 --standalone examples/toy-wiki/wiki/concepts/vector-databases.md -o /tmp/vector-databases.html
```
