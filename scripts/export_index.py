#!/usr/bin/env python3
"""Export a flat JSONL and CSV index for ingestion by a training or retrieval pipeline."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from catalog import RECORD_KEYS, ROOT, iter_catalog_files, load_yaml, rel

CSV_FIELDS = [
    "record_type",
    "id",
    "path",
    "make",
    "model",
    "scope",
    "title",
    "url",
    "tier",
    "source_type",
    "category",
    "difficulty",
    "severity",
    "chassis_codes",
    "engines",
    "tags",
    "summary",
]


def main() -> int:
    rows = []
    for path, kind in iter_catalog_files():
        document = load_yaml(path)
        if not isinstance(document, dict):
            continue
        if kind == "generation":
            rows.append(_generation_row(path, document))
            continue
        key = RECORD_KEYS[kind]
        record_type = key[:-1] if key.endswith("s") else key
        if key == "warning_lights":
            record_type = "warning_light"
        for record in document.get(key) or []:
            if isinstance(record, dict):
                rows.append(_record_row(path, document, record_type, record))

    rows.sort(key=lambda row: (row["record_type"], row["path"], row["id"]))
    out_dir = ROOT / "catalog"
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / "index.jsonl"
    csv_path = out_dir / "index.csv"
    stats_path = out_dir / "stats.json"

    with jsonl_path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            flat = dict(row)
            for field in ("chassis_codes", "engines", "tags"):
                value = flat.get(field)
                if isinstance(value, list):
                    flat[field] = "|".join(str(item) for item in value)
            writer.writerow({field: flat.get(field, "") for field in CSV_FIELDS})

    counts: dict[str, int] = {}
    by_scope: dict[str, dict[str, int]] = {}
    for row in rows:
        counts[row["record_type"]] = counts.get(row["record_type"], 0) + 1
        scope = row.get("scope") or ""
        by_scope.setdefault(scope, {})
        by_scope[scope][row["record_type"]] = by_scope[scope].get(row["record_type"], 0) + 1

    stats = {"records": len(rows), "by_type": counts, "by_scope": by_scope}
    stats_path.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} records to {jsonl_path.relative_to(ROOT)} and {csv_path.relative_to(ROOT)}")
    print(json.dumps(counts, indent=2))
    return 0


def _applies(record: dict) -> dict:
    applies = record.get("applies_to") or {}
    return applies if isinstance(applies, dict) else {}


def _generation_row(path: Path, document: dict) -> dict:
    engines = []
    for engine in document.get("engines") or []:
        if isinstance(engine, dict):
            engines.append(engine.get("engine_code") or engine.get("name"))
    return {
        "record_type": "generation",
        "id": document.get("id"),
        "path": rel(path),
        "make": document.get("make"),
        "model": document.get("model"),
        "scope": document.get("generation_code"),
        "title": document.get("name"),
        "url": "",
        "tier": "official_oem",
        "source_type": "",
        "category": "",
        "difficulty": "",
        "severity": "",
        "chassis_codes": document.get("chassis_codes") or [],
        "engines": [item for item in engines if item],
        "tags": [],
        "summary": document.get("notes") or "",
        "source_ids": document.get("source_ids") or [],
    }


def _record_row(path: Path, document: dict, record_type: str, record: dict) -> dict:
    applies = _applies(record)
    tags = record.get("topics") or record.get("procedure_tags") or []
    summary = record.get("summary") or record.get("meaning") or ""
    return {
        "record_type": record_type,
        "id": record.get("id"),
        "path": rel(path),
        "make": document.get("make"),
        "model": document.get("model", ""),
        "scope": document.get("scope"),
        "title": record.get("title") or record.get("name"),
        "url": record.get("url", ""),
        "tier": record.get("tier", ""),
        "source_type": record.get("source_type", ""),
        "category": record.get("category", ""),
        "difficulty": record.get("difficulty", ""),
        "severity": record.get("severity", ""),
        "chassis_codes": applies.get("chassis_codes") or [],
        "engines": applies.get("engines") or [],
        "tags": tags,
        "summary": summary,
        "channel": record.get("channel", ""),
        "can_drive": record.get("can_drive", ""),
        "source_ids": record.get("source_ids") or [],
        "video_ids": record.get("video_ids") or [],
    }


if __name__ == "__main__":
    sys.exit(main())
