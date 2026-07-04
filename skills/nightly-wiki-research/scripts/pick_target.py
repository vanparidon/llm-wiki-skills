#!/usr/bin/env python3
"""Pick one wiki page or missing concept for a narrow research pass."""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path


WIKILINK = re.compile(r"(?<!!)\[\[([^\]|#]+)")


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


def page_keys(root: Path) -> set[str]:
    keys: set[str] = set()
    for path in root.glob("wiki/**/*.md"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        fm = frontmatter(text)
        keys.add(slug(path.stem))
        if fm.get("title"):
            keys.add(slug(fm["title"]))
    return keys


def choose(root: Path) -> dict[str, str] | None:
    keys = page_keys(root)
    missing: dict[str, int] = {}
    for path in root.glob("wiki/**/*.md"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for target in WIKILINK.findall(text):
            key = slug(target)
            if key and key not in keys:
                missing[target] = missing.get(target, 0) + 1
    repeated = sorted((n, target) for target, n in missing.items() if n >= 2)
    if repeated:
        n, target = repeated[-1]
        return {"kind": "missing-concept", "target": target, "reason": f"linked {n} times"}

    candidates = []
    for path in root.glob("wiki/concepts/*.md"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        fm = frontmatter(text)
        words = len(re.findall(r"\w+", text))
        sources = fm.get("sources", "")
        updated = fm.get("updated", "0000-00-00")
        if not sources or sources in {"[]", ""}:
            candidates.append(("unsourced-concept", updated, path))
        elif words < 500:
            candidates.append(("concept-stub", updated, path))
        else:
            candidates.append(("stale-concept", updated, path))
    if candidates:
        kind, updated, path = sorted(candidates, key=lambda row: (row[0] != "unsourced-concept", row[1]))[0]
        return {"kind": kind, "target": path.relative_to(root).as_posix(), "reason": f"updated {updated}"}

    questions = sorted(root.glob("wiki/questions/*.md"))
    if questions:
        return {"kind": "open-question", "target": questions[0].relative_to(root).as_posix(), "reason": "oldest question by path"}
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--date", default=date.today().isoformat(), help="Accepted for reproducible schedulers")
    args = parser.parse_args()
    result = choose(Path(args.root).resolve())
    print(json.dumps({"date": args.date, "chosen": result}, indent=2))
    return 0 if result else 3


if __name__ == "__main__":
    raise SystemExit(main())
