#!/usr/bin/env python3
"""Experimental AH receipt fetch helper.

This uses unofficial AH/Appie endpoints. Prefer exported JSON when possible.
Tokens are read from the environment and are never stored by this script.
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


BASE = "https://api.ah.nl"
USER_AGENT = "Appie/9.28"


def request_json(url: str, token: str, payload: dict[str, Any] | None = None) -> Any:
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    method = "POST" if payload is not None else "GET"
    req = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"AH request failed: HTTP {exc.code}\n{detail}") from exc


QUERY = """query FetchPosReceipts($offset: Int!, $limit: Int!) {
  posReceiptsPage(pagination: {offset: $offset, limit: $limit}) {
    posReceipts { id dateTime totalAmount { amount } }
  }
}"""


DETAIL_QUERY = """query FetchPosReceiptDetails($id: String!) {
  posReceiptDetails(id: $id) {
    id
    dateTime
    totalAmount { amount }
    products { description quantity amount { amount } }
    discounts { description amount { amount } }
    payments { description amount { amount } }
  }
}"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=".staging/ah-receipts-json")
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--token-env", default="AH_ACCESS_TOKEN")
    args = parser.parse_args()
    token = os.environ.get(args.token_env, "").strip()
    if not token:
        raise SystemExit(f"Set {args.token_env} to a short-lived AH access token.")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    listing = request_json(f"{BASE}/graphql", token, {"query": QUERY, "variables": {"offset": 0, "limit": args.limit}})
    rows = (((listing.get("data") or {}).get("posReceiptsPage") or {}).get("posReceipts") or [])
    for row in rows:
        rid = str(row.get("id") or "").strip()
        if not rid:
            continue
        detail = request_json(f"{BASE}/graphql", token, {"query": DETAIL_QUERY, "variables": {"id": rid}})
        (out_dir / f"{rid}.json").write_text(json.dumps(detail, indent=2, sort_keys=True), encoding="utf-8")
    print(f"Wrote {len(rows)} receipt JSON files to {out_dir}. Do not commit this directory.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
