#!/usr/bin/env python3
"""Import AH/Appie receipt JSON into normalized CSV ledgers.

The parser is tolerant of nested GraphQL or REST-shaped payloads. It looks for a
receipt-like object, then extracts products, discounts, payments, totals, date,
time, and store fields when present.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


RECEIPT_FIELDS = [
    "Receipt ID",
    "Date",
    "Time",
    "Source File",
    "Store",
    "Total EUR",
    "Product Total EUR",
    "Discount Total EUR",
    "Payment Total EUR",
    "Unmodeled Receipt Adjustment EUR",
    "Payment Delta EUR",
    "Product Count",
    "Discount Count",
    "Payment Count",
    "Imported At",
]

PRODUCT_FIELDS = [
    "Observation ID",
    "Receipt ID",
    "Line Number",
    "Date",
    "Product ID",
    "Product Name",
    "Normalized Name",
    "Quantity",
    "Price EUR",
    "Amount EUR",
    "Inferred Unit Price EUR",
]

DISCOUNT_FIELDS = ["Discount ID", "Receipt ID", "Line Number", "Date", "Discount Name", "Amount EUR"]
PAYMENT_FIELDS = ["Payment ID", "Receipt ID", "Line Number", "Date", "Method", "Amount EUR"]


def walk(value: Any):
    yield value
    if isinstance(value, dict):
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def first(mapping: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in mapping and mapping[key] not in (None, ""):
            return mapping[key]
    return ""


def money(value: Any) -> float:
    if value in (None, ""):
        return 0.0
    if isinstance(value, dict):
        return money(first(value, "amount", "value", "total", "price"))
    if isinstance(value, (int, float)):
        return round(float(value), 2)
    text = str(value).replace("EUR", "").replace("€", "").strip()
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".")
    else:
        text = text.replace(",", ".")
    return round(float(re.sub(r"[^0-9.-]", "", text) or 0), 2)


def dec(value: float) -> str:
    return f"{value:.2f}"


def text_norm(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().upper()


def receipt_id(node: dict[str, Any]) -> str:
    return str(first(node, "receiptId", "receiptID", "transactionId", "transactionID", "id")).strip()


def receipt_datetime(node: dict[str, Any]) -> tuple[str, str]:
    raw = str(first(node, "dateTime", "transactionDateTime", "purchaseDateTime", "date", "createdAt")).strip()
    date_match = re.search(r"\d{4}-\d{2}-\d{2}", raw)
    time_match = re.search(r"T?(\d{2}:\d{2})(?::\d{2})?", raw)
    return (date_match.group(0) if date_match else "", time_match.group(1) if time_match else "")


def find_receipt(payload: Any) -> dict[str, Any]:
    for node in walk(payload):
        if not isinstance(node, dict):
            continue
        keys = {k.lower() for k in node}
        has_id = any(k in keys for k in {"receiptid", "transactionid", "id"})
        has_receipt_shape = any(k in keys for k in {"products", "receiptuiitems", "payments", "totalamount"})
        if has_id and has_receipt_shape:
            return node
    raise ValueError("No receipt-like object found")


def list_from(node: dict[str, Any], *keys: str) -> list[Any]:
    for key in keys:
        value = node.get(key)
        if isinstance(value, list):
            return value
        if isinstance(value, dict):
            for child in value.values():
                if isinstance(child, list):
                    return child
    return []


def product_rows(receipt: dict[str, Any], rid: str, date: str) -> list[dict[str, str]]:
    rows = []
    products = list_from(receipt, "products", "receiptUiItems", "items")
    for idx, row in enumerate(products, 1):
        if not isinstance(row, dict):
            continue
        product = row.get("product") if isinstance(row.get("product"), dict) else row
        name = str(first(product, "description", "name", "title", "productName")).strip()
        if not name:
            continue
        amount = money(first(row, "amount", "lineAmount", "totalAmount", "price"))
        qty = first(row, "quantity", "qty", "amountInUnits") or 1
        try:
            qty_f = float(str(qty).replace(",", "."))
        except ValueError:
            qty_f = 1.0
        unit = round(amount / qty_f, 4) if qty_f else 0.0
        rows.append(
            {
                "Observation ID": f"{rid}:{idx}",
                "Receipt ID": rid,
                "Line Number": str(idx),
                "Date": date,
                "Product ID": str(first(product, "id", "productId", "gtin")),
                "Product Name": name,
                "Normalized Name": text_norm(name),
                "Quantity": str(qty_f).rstrip("0").rstrip("."),
                "Price EUR": dec(money(first(product, "price", "salesPrice"))),
                "Amount EUR": dec(amount),
                "Inferred Unit Price EUR": f"{unit:.4f}",
            }
        )
    return rows


def discount_rows(receipt: dict[str, Any], rid: str, date: str) -> list[dict[str, str]]:
    rows = []
    discounts = list_from(receipt, "discounts", "promotions")
    for idx, row in enumerate(discounts, 1):
        if not isinstance(row, dict):
            continue
        rows.append(
            {
                "Discount ID": f"{rid}:discount:{idx}",
                "Receipt ID": rid,
                "Line Number": str(idx),
                "Date": date,
                "Discount Name": str(first(row, "description", "name", "title")),
                "Amount EUR": dec(money(first(row, "amount", "discountAmount", "value"))),
            }
        )
    return rows


def payment_rows(receipt: dict[str, Any], rid: str, date: str) -> list[dict[str, str]]:
    rows = []
    payments = list_from(receipt, "payments", "paymentMethods")
    for idx, row in enumerate(payments, 1):
        if not isinstance(row, dict):
            continue
        rows.append(
            {
                "Payment ID": f"{rid}:payment:{idx}",
                "Receipt ID": rid,
                "Line Number": str(idx),
                "Date": date,
                "Method": str(first(row, "method", "description", "type", "paymentType")),
                "Amount EUR": dec(money(first(row, "amount", "value", "paidAmount"))),
            }
        )
    return rows


def parse_file(path: Path) -> tuple[dict[str, str], list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    receipt = find_receipt(payload)
    rid = receipt_id(receipt) or path.stem
    date, time = receipt_datetime(receipt)
    products = product_rows(receipt, rid, date)
    discounts = discount_rows(receipt, rid, date)
    payments = payment_rows(receipt, rid, date)

    total = money(first(receipt, "totalAmount", "total", "receiptTotal"))
    product_total = round(sum(money(row["Amount EUR"]) for row in products), 2)
    discount_total = round(sum(money(row["Amount EUR"]) for row in discounts), 2)
    payment_total = round(sum(money(row["Amount EUR"]) for row in payments), 2)
    unmodeled = round(total - product_total - discount_total, 2)
    payment_delta = round(total - payment_total, 2) if payments else 0.0
    store = first(receipt, "storeName", "store", "retailerName")
    if isinstance(store, dict):
        store = first(store, "name", "description", "id")

    receipt_row = {
        "Receipt ID": rid,
        "Date": date,
        "Time": time,
        "Source File": path.name,
        "Store": str(store),
        "Total EUR": dec(total),
        "Product Total EUR": dec(product_total),
        "Discount Total EUR": dec(discount_total),
        "Payment Total EUR": dec(payment_total),
        "Unmodeled Receipt Adjustment EUR": dec(unmodeled),
        "Payment Delta EUR": dec(payment_delta),
        "Product Count": str(len(products)),
        "Discount Count": str(len(discounts)),
        "Payment Count": str(len(payments)),
        "Imported At": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
    }
    return receipt_row, products, discounts, payments


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-dir", default=".staging/ah-receipts-json")
    parser.add_argument("--out-dir", default="data/groceries")
    args = parser.parse_args()

    json_dir = Path(args.json_dir)
    out_dir = Path(args.out_dir)
    receipts: list[dict[str, str]] = []
    products: list[dict[str, str]] = []
    discounts: list[dict[str, str]] = []
    payments: list[dict[str, str]] = []
    for path in sorted(json_dir.glob("*.json")):
        if path.name.startswith("_"):
            continue
        receipt, prod, disc, pay = parse_file(path)
        receipts.append(receipt)
        products.extend(prod)
        discounts.extend(disc)
        payments.extend(pay)

    write_csv(out_dir / "ah-api-receipts.csv", RECEIPT_FIELDS, receipts)
    write_csv(out_dir / "ah-api-products.csv", PRODUCT_FIELDS, products)
    write_csv(out_dir / "ah-api-discounts.csv", DISCOUNT_FIELDS, discounts)
    write_csv(out_dir / "ah-api-payments.csv", PAYMENT_FIELDS, payments)
    total = sum(money(row["Total EUR"]) for row in receipts)
    print(f"Imported {len(receipts)} receipts, {len(products)} products, {len(discounts)} discounts, {len(payments)} payments, total EUR {total:.2f}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
