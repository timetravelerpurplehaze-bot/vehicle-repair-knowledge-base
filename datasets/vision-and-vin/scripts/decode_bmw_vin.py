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
ENGINES = ROOT / "vin" / "engine_by_model.jsonl"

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


def _model_base(name: str) -> str:
    """Model name with the parenthetical year note removed.

    '320i (US)' and a vPIC model '320i' share the key '320I'.
    '320/6' stays distinct from '320i'.
    """
    name = re.sub(r"\([^)]*\)", "", name or "")
    return re.sub(r"\s+", "", name).upper()


def _year_spans(text: str) -> list[tuple[int, int]]:
    spans = []
    for match in re.finditer(r"\(([^)]*)\)", text or ""):
        inner = match.group(1)
        if not re.search(r"\d", inner) or "-" not in inner and "–" not in inner and "present" not in inner.lower():
            # A single year in parentheses, such as "(2011)" or "(1988)".
            lone = re.fullmatch(r"\s*(\d{2,4})\s*", inner)
            if not lone:
                continue
            year = int(lone.group(1))
            year = 1900 + year if year < 70 else (2000 + year if year < 100 else year)
            spans.append((year, year))
            continue
        numbers = re.findall(r"\d{2,4}", inner)
        if not numbers:
            continue

        def expand(value: str) -> int:
            number = int(value)
            if number < 100:
                return 1900 + number if number >= 70 else 2000 + number
            return number

        start = expand(numbers[0])
        end = expand(numbers[1]) if len(numbers) > 1 else 2099
        spans.append((start, end))
    return spans


class BmwVinDecoder:
    def __init__(self, vpic_dir: Path = VPIC, engines_path: Path = ENGINES):
        self.patterns = _load_jsonl(vpic_dir / "patterns.jsonl")
        self.links = _load_jsonl(vpic_dir / "wmi_vinschema.jsonl")
        self.by_schema: dict[str, list[dict]] = {}
        for row in self.patterns:
            self.by_schema.setdefault(str(row["vinschema_id"]), []).append(row)
        self.engines = _load_jsonl(engines_path) if engines_path.exists() else []

    def engine_families(self, model: str | None, model_year: int | None) -> list[dict]:
        """BMW engine-family codes for a decoded model name and model year.

        The VIN's positions 4-8 are a type code, but NHTSA's filings describe
        that code as displacement and cylinder count. The M/N/B/S family code
        is joined from the BimmerWorld model table when the model name and
        year match. Several codes can match one name, for example N52 and N51
        on a 2006-2013 328i.
        """
        if not model:
            return []
        wanted = _model_base(model)
        found = []
        seen = set()
        for row in self.engines:
            if _model_base(row.get("model", "")) != wanted:
                continue
            spans = row.get("year_spans") or []
            if model_year is not None and spans and not any(start <= model_year <= end for start, end in spans):
                continue
            key = (row.get("chassis"), row.get("short_code"), row.get("long_code"), row.get("model"))
            if key in seen:
                continue
            seen.add(key)
            found.append(
                {
                    "model": row.get("model"),
                    "chassis": row.get("chassis"),
                    "short_code": row.get("short_code"),
                    "long_code": row.get("long_code"),
                    "displacement_l": row.get("displacement_l"),
                    "layout": row.get("layout"),
                    "year_spans": spans,
                    "source_url": row.get("source_url"),
                }
            )
        return found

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
            "type_code": vin[3:8],
            "engine_families": self.engine_families(model, model_year),
            "elements": elements,
            "source": "NHTSA vPICList_lite_2026_11 patterns for BMW 3/5 Series. Engine family codes are joined from the BimmerWorld 3 Series and 5 Series tables by model name and year.",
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
