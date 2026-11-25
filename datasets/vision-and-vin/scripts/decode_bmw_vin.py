#!/usr/bin/env python3
"""Decode a BMW VIN with the NHTSA vPIC pattern tables in ../vin/vpic.

The match rule is the one in vpic.spvindecode_core (vPICList_lite_2026_11):
the key is VIN positions 4-8, a '|', then positions 10-17. A pattern matches
when the key matches the pattern as a SQL LIKE prefix ('*' is one character,
a trailing remainder is allowed). Character classes use the same '[AB]' form
as the database.

When several patterns match one element, the decoder keeps the pattern with
the most literal characters, then the latest createdon timestamp. That is a
readable stand-in for vPIC's priority sort. tests/test_decode_bmw_vin.py
checks it against DecodeVinValues responses saved from the live API.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VPIC = ROOT / "vin" / "vpic"

CLASS_RE = re.compile(r"\[([^\]]+)\]")


def vin_key(vin: str) -> str:
    vin = vin.upper().strip()
    if len(vin) < 8:
        raise ValueError("VIN must have at least 8 characters (WMI + 5 VDS characters)")
    key = vin[3:8]
    if len(vin) > 9:
        key += "|" + vin[9:17]
    return key


def pattern_matches(pattern: str, key: str) -> bool:
    """SQL LIKE semantics used by spvindecode_core, including bracket classes."""
    pattern = pattern.upper()
    key = key.upper()
    if "[" in pattern:
        regex = []
        i = 0
        while i < len(pattern):
            if pattern[i] == "[":
                end = pattern.find("]", i)
                if end < 0:
                    return False
                chars = pattern[i + 1 : end]
                regex.append("[" + re.escape(chars) + "]")
                i = end + 1
            elif pattern[i] == "*":
                regex.append(".")
                i += 1
            else:
                regex.append(re.escape(pattern[i]))
                i += 1
        return re.match("^" + "".join(regex), key) is not None
    # replace * with a single-character wildcard and allow a longer key
    like = "".join("." if ch == "*" else re.escape(ch) for ch in pattern)
    return re.match("^" + like, key) is not None


def specificity(pattern: str) -> tuple[int, int]:
    literals = 0
    i = 0
    while i < len(pattern):
        if pattern[i] == "[":
            end = pattern.find("]", i)
            i = len(pattern) if end < 0 else end + 1
            continue
        if pattern[i] != "*":
            literals += 1
        i += 1
    return (literals, len(pattern))


def _load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


class BmwVinDecoder:
    def __init__(self, vpic_dir: Path = VPIC):
        self.patterns = _load_jsonl(vpic_dir / "patterns.jsonl")
        self.links = _load_jsonl(vpic_dir / "wmi_vinschema.jsonl")
        self.by_schema: dict[str, list[dict]] = {}
        for row in self.patterns:
            self.by_schema.setdefault(str(row["vinschema_id"]), []).append(row)

    def schema_ids(self, wmi: str, model_year: int | None) -> list[str]:
        found = []
        for link in self.links:
            if link["wmi"] != wmi:
                continue
            if model_year is not None:
                start = link.get("year_from") or 0
                end = link.get("year_to") or 9999
                if not (start <= model_year <= end):
                    continue
            found.append(str(link["vinschema_id"]))
        return found

    def decode(self, vin: str, model_year: int | None = None) -> dict:
        vin = vin.upper().strip()
        wmi = vin[:3]
        key = vin_key(vin)
        best: dict[str, tuple[tuple, dict]] = {}
        for schema_id in self.schema_ids(wmi, model_year):
            for row in self.by_schema.get(schema_id, []):
                if not pattern_matches(row["keys"], key):
                    continue
                rank = (specificity(row["keys"]), row.get("createdon") or "")
                current = best.get(row["element"])
                if current is None or rank > current[0]:
                    best[row["element"]] = (rank, row)
        elements = {name: item[1]["value"] for name, item in best.items()}
        model = elements.get("Model")
        return {
            "vin": vin,
            "wmi": wmi,
            "model_year_input": model_year,
            "key": key,
            "model": model,
            "series_text": elements.get("Series"),
            "trim": elements.get("Trim"),
            "body_class": elements.get("Body Class"),
            "drive_type": elements.get("Drive Type"),
            "engine_model": elements.get("Engine Model"),
            "displacement_l": elements.get("Displacement (L)"),
            "cylinders": elements.get("Engine Number of Cylinders"),
            "fuel_primary": elements.get("Fuel Type - Primary"),
            "transmission_style": elements.get("Transmission Style"),
            "plant_city": elements.get("Plant City"),
            "plant_country": elements.get("Plant Country"),
            "doors": elements.get("Doors"),
            "elements": elements,
            "source": "NHTSA vPICList_lite_2026_11 patterns for BMW 3/5 Series",
        }


def main() -> int:
    parser = argparse.ArgumentParser(description="Decode a BMW 3/5 Series VIN from the local vPIC extract")
    parser.add_argument("vin")
    parser.add_argument("--year", type=int, default=None)
    args = parser.parse_args()
    result = BmwVinDecoder().decode(args.vin, args.year)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
