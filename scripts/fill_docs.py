#!/usr/bin/env python3
"""Find knowledge doc files that still contain skeleton placeholders.

Run this after materialize_docs.py to get the queue of files that need
real LLM content. Claude must process every item in this list before
the knowledge build is considered complete.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


TODO_MARKERS = ["待补充。", "To be completed."]
SOURCE_FILE_RE = re.compile(r"(?:来源文件|Source file)[：:]\s*`([^`]+)`")


def scan_incomplete(docs_root: Path) -> list[dict]:
    incomplete = []
    for md_file in sorted(docs_root.rglob("*.md")):
        if md_file.parent.name == "indices":
            continue
        try:
            text = md_file.read_text(encoding="utf-8")
        except Exception:
            continue
        if not any(marker in text for marker in TODO_MARKERS):
            continue
        source_match = SOURCE_FILE_RE.search(text)
        source_file = source_match.group(1) if source_match else None
        title_match = re.match(r"#\s+(.+)", text)
        title = title_match.group(1).strip() if title_match else md_file.stem
        incomplete.append(
            {
                "doc": str(md_file.relative_to(docs_root)),
                "abs_path": str(md_file),
                "title": title,
                "source_file": source_file,
            }
        )
    return incomplete


def main() -> int:
    parser = argparse.ArgumentParser(
        description="List skeleton doc files that still need LLM content."
    )
    parser.add_argument("--docs-root", required=True, help="Knowledge docs root directory")
    parser.add_argument("--out", help="Optional JSON path to write the incomplete-files queue")
    args = parser.parse_args()

    docs_root = Path(args.docs_root).resolve()
    if not docs_root.exists():
        print(f"Docs root not found: {docs_root}")
        return 1

    incomplete = scan_incomplete(docs_root)

    if not incomplete:
        print("All doc files appear to be filled — no skeleton placeholders found.")
        return 0

    print(f"Found {len(incomplete)} skeleton files that need LLM content:\n")
    for item in incomplete:
        src = f"  ← {item['source_file']}" if item["source_file"] else ""
        print(f"  {item['doc']}{src}")

    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(incomplete, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(f"\nQueue written to {args.out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
