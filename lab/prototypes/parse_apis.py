#!/usr/bin/env python3
"""Parse public-apis README.md into structured JSON records.

Only tables under the real category headings (### Heading, after ## Index)
are parsed; the sponsor/APILayer tables at the top are skipped because they
appear before the Index.
"""
import json
import re
import sys
from collections import Counter
from datetime import date, datetime, timezone

# Paths are repo-relative by default (script lives at lab/prototypes/), and
# both can be overridden: parse_apis.py [README_PATH] [OUT_PATH]
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
README = sys.argv[1] if len(sys.argv) > 1 else str(_REPO_ROOT / "README.md")
OUT = sys.argv[2] if len(sys.argv) > 2 else str(Path(__file__).resolve().parent / "apis.json")

LINK_RE = re.compile(r"\[([^\]]+)\]\(\s*([^)\s]+)\s*\)")


def split_row(line):
    """Split a markdown table row into cells, honoring escaped pipes."""
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)]
    # Drop trailing empty cells caused by stray `| |` endings
    while cells and cells[-1] == "":
        cells.pop()
    return cells


def clean(text):
    return text.replace("`", "").replace("\\|", "|").strip()


def main():
    with open(README, encoding="utf-8") as f:
        lines = f.read().splitlines()

    # Find the Index heading; categories only start after it.
    try:
        index_at = next(i for i, l in enumerate(lines) if l.strip() == "## Index")
    except StopIteration:
        sys.exit("ERROR: ## Index heading not found")

    apis = []
    category = None
    for line in lines[index_at + 1:]:
        stripped = line.strip()
        if stripped.startswith("## ") and not stripped.startswith("###"):
            category = None  # e.g. ## License ends the category zone
            continue
        if stripped.startswith("### "):
            category = stripped[4:].strip()
            continue
        if category is None or "|" not in stripped:
            continue
        # Skip separator rows like |:---|:---|
        if re.fullmatch(r"\|?[\s:|-]+\|?", stripped):
            continue
        cells = split_row(stripped)
        if len(cells) < 5:
            continue
        # Skip header row (API | Description | Auth | HTTPS | CORS)
        if cells[0].lower() == "api" and cells[1].lower() == "description":
            continue
        m = LINK_RE.search(cells[0])
        if not m:
            continue
        apis.append({
            "name": clean(m.group(1)),
            "url": m.group(2).strip(),
            "description": clean(cells[1]),
            "auth": clean(cells[2]) or "No",
            "https": clean(cells[3]),
            "cors": clean(cells[4]),
            "category": category,
        })

    categories = sorted({a["category"] for a in apis})
    payload = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "count": len(apis),
        "categories": categories,
        "apis": apis,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))

    # Stats
    print(f"Total APIs: {len(apis)}  across {len(categories)} categories")
    print("\nPer-category counts:")
    for cat, n in Counter(a["category"] for a in apis).most_common():
        print(f"  {cat}: {n}")
    for field in ("auth", "https", "cors"):
        print(f"\nBy {field}:")
        for val, n in Counter(a[field] for a in apis).most_common():
            print(f"  {val!r}: {n}")
    import os
    print(f"\nWrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
