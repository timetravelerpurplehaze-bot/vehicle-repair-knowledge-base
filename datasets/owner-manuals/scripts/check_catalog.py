#!/usr/bin/env python3
"""Check the owner's-manual catalog files.

This does not download anything. It checks that every row is JSON, that
identifiers are unique, and that every specification points at a manual.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str) -> list[dict]:
    path = ROOT / name
    rows = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{name}:{lineno}: {exc}") from exc
    return rows


def main() -> None:
    manuals = load("manuals.jsonl")
    specs = load("specs.jsonl")
    sections = load("sections.jsonl")
    ids = [row["id"] for row in manuals]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate manual id")
    spec_ids = [row["id"] for row in specs]
    if len(spec_ids) != len(set(spec_ids)):
        raise SystemExit("duplicate spec id")
    known = set(ids)
    for row in specs + sections:
        if row["manual_id"] not in known:
            raise SystemExit(f"unknown manual {row['manual_id']}")
        if not row.get("source_url"):
            raise SystemExit(f"missing source_url on {row.get('id', row['manual_id'])}")
        if row.get("body_stored") or row.get("page_text_in_repo") or row.get("pdf_in_repo"):
            raise SystemExit("a row claims the book is stored")
    for row in manuals:
        if row.get("pdf_in_repo") or row.get("page_text_in_repo"):
            raise SystemExit(f"{row['id']} claims the book is stored")
        if "retrieved" not in row:
            raise SystemExit(f"{row['id']} has no retrieved date")
    print(f"ok manuals={len(manuals)} specs={len(specs)} sections={len(sections)}")


if __name__ == "__main__":
    main()
    sys.exit(0)
