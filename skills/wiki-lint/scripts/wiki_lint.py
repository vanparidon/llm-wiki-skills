#!/usr/bin/env python3
"""Small lint pass for Obsidian-style markdown wikis."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


WIKILINK = re.compile(r"(?<!!)\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
FENCE = re.compile(r"```.*?```", re.S)
INLINE = re.compile(r"`[^`\n]+`")


def slug(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def strip_code(text: str) -> str:
    return INLINE.sub("", FENCE.sub("", text))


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


def count_sources(value: str) -> int:
    value = value.strip()
    if value in {"", "[]"}:
        return 0
    wiki_links = re.findall(r"\[\[[^\]]+\]\]", value)
    if wiki_links:
        return len(wiki_links)
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    return len([part for part in value.split(",") if part.strip().strip('"')])


def page_index(root: Path) -> tuple[dict[str, Path], dict[Path, str]]:
    by_key: dict[str, Path] = {}
    titles: dict[Path, str] = {}
    for path in root.glob("wiki/**/*.md"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        fm = frontmatter(text)
        title = fm.get("title") or path.stem.replace("-", " ").title()
        titles[path] = title
        for key in {path.stem, title}:
            by_key[slug(key)] = path
        aliases = fm.get("aliases", "")
        for alias in re.findall(r"[\w][^,\]\[]+", aliases):
            by_key[slug(alias.strip().strip('"'))] = path
    return by_key, titles


def lint(root: Path, fix: bool = False) -> list[dict[str, str]]:
    by_key, _titles = page_index(root)
    findings: list[dict[str, str]] = []
    inbound: dict[Path, int] = {p: 0 for p in _titles}

    for path in root.glob("wiki/**/*.md"):
        original = path.read_text(encoding="utf-8", errors="ignore")
        text = strip_code(original)
        changed = original
        for target in WIKILINK.findall(text):
            key = slug(target)
            resolved = by_key.get(key)
            if not resolved and target.endswith(".md"):
                resolved = by_key.get(slug(target[:-3]))
                if resolved and fix:
                    changed = changed.replace(f"[[{target}]]", f"[[{target[:-3]}]]")
            if resolved:
                inbound[resolved] = inbound.get(resolved, 0) + 1
            else:
                findings.append({"severity": "LOW", "type": "broken-link", "file": str(path), "target": target})
        fm = frontmatter(original)
        if "sources" in fm:
            count = count_sources(fm.get("sources", ""))
            stated = fm.get("source_count", "")
            if stated and stated.isdigit() and int(stated) != count:
                findings.append({"severity": "LOW", "type": "source-count", "file": str(path), "detail": f"{stated} != {count}"})
        if fix and changed != original:
            path.write_text(changed, encoding="utf-8")

    for path, n in inbound.items():
        if n == 0 and "wiki/sources/" not in path.as_posix():
            findings.append({"severity": "MEDIUM", "type": "orphan-page", "file": str(path), "detail": "no inbound wikilinks"})
    return findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--fix", action="store_true")
    args = parser.parse_args()

    findings = lint(Path(args.root).resolve(), args.fix)
    if args.json:
        print(json.dumps({"findings": findings}, indent=2))
    else:
        if not findings:
            print("No findings.")
        for row in findings:
            loc = row.get("file", "")
            detail = row.get("target") or row.get("detail", "")
            print(f"{row['severity']}\t{row['type']}\t{loc}\t{detail}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
