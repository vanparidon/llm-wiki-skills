#!/usr/bin/env python3
"""Find raw capture files that do not appear to have wiki source pages."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


DEFAULT_RAW_DIRS = ["raw/bookmarks", "raw/notes", "raw/articles", "raw/podcasts", "raw/instapaper"]
SKIP_NAMES = {".DS_Store", ".gitignore", ".gitkeep"}


def slug(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    out: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            out[key.strip()] = value.strip().strip('"')
    return out


def source_keys(root: Path) -> set[str]:
    keys: set[str] = set()
    for path in (root / "wiki" / "sources").glob("*.md"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        fm = frontmatter(text)
        keys.add(slug(path.stem))
        for field in ("title", "raw_source", "aliases"):
            value = fm.get(field, "")
            if value:
                keys.add(slug(value))
    return keys


def iter_raw(root: Path, raw_dirs: list[str]):
    for raw_dir in raw_dirs:
        base = root / raw_dir
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.name not in SKIP_NAMES:
                yield path


def represented(path: Path, root: Path, keys: set[str]) -> bool:
    rel = path.relative_to(root).as_posix()
    candidates = {slug(rel), slug(path.stem), slug(path.name)}
    for candidate in candidates:
        if not candidate:
            continue
        if candidate in keys:
            return True
        if len(candidate) >= 8 and any(candidate in key or key in candidate for key in keys if len(key) >= 8):
            return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".", help="Wiki repository root")
    parser.add_argument("--raw-dir", action="append", help="Raw capture directory to scan; can repeat")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    raw_dirs = args.raw_dir or DEFAULT_RAW_DIRS
    keys = source_keys(root)
    rows = []
    for path in sorted(iter_raw(root, raw_dirs)):
        if not represented(path, root, keys):
            rel = path.relative_to(root).as_posix()
            rows.append({"path": rel, "status": "unmatched", "suggested_slug": slug(path.stem)})

    if args.json:
        print(json.dumps({"unmatched": rows}, indent=2))
    else:
        if not rows:
            print("No unmatched raw captures found.")
        for row in rows:
            print(f"{row['path']}\t{row['suggested_slug']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
