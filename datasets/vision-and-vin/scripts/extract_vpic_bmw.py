#!/usr/bin/env python3
"""Extract BMW 3 Series and 5 Series VIN patterns from the public NHTSA vPIC dump.

The standalone database is a U.S. government work (NHTSA vPIC). This script
does not keep the full dump. It writes only the BMW rows needed to key repair
guidance to a decoded car.

Download the plain PostgreSQL backup named on
https://vpic.nhtsa.dot.gov/Downloads (retrieved 2026-11-25:
vPICList_lite_2026_11.plain.zip) and pass the unzipped .sql path.

Pattern keys use the layout in vpic.spvindecode_core: VIN positions 4-8,
a literal '|', then VIN positions 10-17. '*' is one character. A bracket
class such as '[AB]' is one character.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

# Make id for BMW in the November 2026 vPIC make table. Confirmed against
# GetMakeForManufacturer, which returns Make_ID 452 / Make_Name BMW.
BMW_MAKE_ID = 452

# Passenger-car and MPV WMIs whose DecodeWMI result names the BMW make.
# Mini (WMW, WMZ) and the Toyota-badged WZ1 row are recorded separately
# and are not treated as 3/5 Series patterns.
BMW_WMI_KEEP = {
    "WBA",
    "WBS",
    "4US",
    "5UM",
    "WBY",
    "WAP",
    "3MW",
    "3MF",
    "WBX",
    "5UX",
    "5YM",
    "WB5",
}

SERIES_ELEMENTS = {
    "Model",
    "Series",
    "Trim",
    "Trim2",
    "Body Class",
    "Vehicle Type",
    "Drive Type",
    "Engine Model",
    "Displacement (L)",
    "Displacement (CI)",
    "Engine Number of Cylinders",
    "Engine Configuration",
    "Fuel Type - Primary",
    "Fuel Type - Secondary",
    "Turbo",
    "Transmission Style",
    "Transmission Speeds",
    "Plant City",
    "Plant Country",
    "Plant Company Name",
    "Plant State",
    "Doors",
    "Note",
}

COPY_RE = re.compile(r"^COPY vpic\.(\w+) \((.+)\) FROM stdin;")


def unescape_field(raw: str):
    if raw == r"\N":
        return None
    out = []
    i = 0
    while i < len(raw):
        if raw[i] == "\\" and i + 1 < len(raw):
            n = raw[i + 1]
            out.append({"\\": "\\", "t": "\t", "n": "\n", "r": "\r"}.get(n, n))
            i += 2
        else:
            out.append(raw[i])
            i += 1
    return "".join(out)


def split_copy(line: str) -> list:
    fields = []
    buf = []
    i = 0
    while i < len(line):
        if line[i] == "\\" and i + 1 < len(line) and line[i + 1] != "\t":
            # Keep the escape pair for unescape_field, except a tab never
            # appears unescaped inside a field.
            buf.append(line[i])
            buf.append(line[i + 1])
            i += 2
            continue
        if line[i] == "\t":
            fields.append(unescape_field("".join(buf)))
            buf = []
            i += 1
            continue
        buf.append(line[i])
        i += 1
    fields.append(unescape_field("".join(buf)))
    return fields


def load_sections(sql_path: Path, wanted: set[str]) -> dict[str, tuple[list[str], list[list]]]:
    """Stream COPY blocks. Returns table -> (columns, rows)."""
    found: dict[str, tuple[list[str], list[list]]] = {}
    current = None
    cols: list[str] = []
    rows: list[list] = []
    with sql_path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if current is None:
                match = COPY_RE.match(line)
                if not match:
                    continue
                name = match.group(1)
                if name not in wanted:
                    # Skip the block without storing it.
                    for skip in handle:
                        if skip == "\\.\n" or skip == "\\.\r\n":
                            break
                    continue
                current = name
                cols = [c.strip().strip('"') for c in match.group(2).split(",")]
                rows = []
                continue
            if line == "\\.\n" or line == "\\.\r\n":
                found[current] = (cols, rows)
                current = None
                continue
            rows.append(split_copy(line.rstrip("\n").rstrip("\r")))
    missing = wanted - set(found)
    if missing:
        print(f"warning: missing COPY blocks: {sorted(missing)}", file=sys.stderr)
    return found


def index_by_id(table: tuple[list[str], list[list]] | None) -> dict[str, dict]:
    if not table:
        return {}
    cols, rows = table
    out = {}
    for row in rows:
        rec = dict(zip(cols, row))
        if rec.get("id") is not None:
            out[str(rec["id"])] = rec
    return out


def is_3_or_5(name: str) -> str | None:
    """Return '3' or '5' when a vPIC model name is a 3 Series or 5 Series car.

    X3/X5, Z3/Z4, and the i3 city car are not the 3/5 Series. M3, M5, and i5
    are. Matching is on the model string NHTSA stored, not on a guessed chassis.
    """
    if not name:
        return None
    n = name.upper().replace("_", " ")
    if re.search(r"\bX[1-7]\b", n) or re.search(r"\bZ[1-8]\b", n):
        return None
    if re.search(r"\bI3\b", n) or re.search(r"\bI4\b", n) or re.search(r"\bI7\b", n) or re.search(r"\bI8\b", n):
        return None
    if re.search(r"\bI5\b", n):
        return "5"
    if re.search(r"\bM3\b", n) or re.search(r"\bM340\b", n):
        return "3"
    if re.search(r"\bM5\b", n) or re.search(r"\bM550\b", n) or re.search(r"\bM535\b", n):
        return "5"
    if re.search(r"\b3\s*SERIES\b", n) or "ACTIVEHYBRID 3" in n:
        return "3"
    if re.search(r"\b5\s*SERIES\b", n) or "ACTIVEHYBRID 5" in n:
        return "5"
    # 316, 318d, 320i, 328xi, 330e, 335is, 340i, and the 5 Series equivalents.
    # Require the series digit to start the token so 750 and 435 do not match.
    if re.search(r"(^|[^A-Z0-9])3[0-9]{2}[A-Z]{0,3}([^A-Z0-9]|$)", n):
        return "3"
    if re.search(r"(^|[^A-Z0-9])5[0-9]{2}[A-Z]{0,3}([^A-Z0-9]|$)", n):
        return "5"
    return None


def key_constraints(keys: str) -> dict[int, set[str]]:
    """Map a vPIC pattern key onto positions in the 14-character key string.

    Position 0 is VIN character 4. Position 5 is the separator. Position 6
    is VIN character 10.
    """
    constraints: dict[int, set[str]] = {}
    i = 0
    pos = 0
    while i < len(keys):
        ch = keys[i]
        if ch == "[":
            end = keys.find("]", i)
            if end < 0:
                break
            constraints[pos] = set(keys[i + 1 : end])
            i = end + 1
            pos += 1
            continue
        if ch == "*":
            i += 1
            pos += 1
            continue
        constraints[pos] = {ch}
        i += 1
        pos += 1
    return constraints


def keys_compatible(a: str, b: str) -> bool:
    ca = key_constraints(a.upper())
    cb = key_constraints(b.upper())
    for pos in ca.keys() & cb.keys():
        if ca[pos].isdisjoint(cb[pos]):
            return False
    return True


def resolve_value(element: dict, attribute, lookups: dict[str, dict[str, dict]]) -> str | None:
    if attribute is None:
        return None
    datatype = (element.get("datatype") or "").lower()
    table = (element.get("lookuptable") or "").lower()
    if datatype == "lookup" and table in lookups:
        rec = lookups[table].get(str(attribute))
        if rec and rec.get("name"):
            return rec["name"]
        # Model ids are integers stored as text.
        rec = lookups[table].get(str(attribute).split(".")[0])
        if rec and rec.get("name"):
            return rec["name"]
    return str(attribute)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sql", type=Path, help="Unzipped vPICList_lite_*.sql")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    wanted = {
        "element",
        "model",
        "make",
        "manufacturer",
        "wmi",
        "wmi_vinschema",
        "vinschema",
        "enginemodel",
        "drivetype",
        "fueltype",
        "bodystyle",
        "transmission",
        "engineconfiguration",
        "turbo",
        "destinationmarket",
        "vehicletype",
        "country",
    }
    print("pass 1: lookup tables", file=sys.stderr)
    tables = load_sections(args.sql, wanted)

    elements = index_by_id(tables.get("element"))
    element_by_name = {rec["name"]: rec for rec in elements.values() if rec.get("name")}
    lookups = {
        "model": index_by_id(tables.get("model")),
        "make": index_by_id(tables.get("make")),
        "manufacturer": index_by_id(tables.get("manufacturer")),
        "drivetype": index_by_id(tables.get("drivetype")),
        "fueltype": index_by_id(tables.get("fueltype")),
        "bodystyle": index_by_id(tables.get("bodystyle")),
        "transmission": index_by_id(tables.get("transmission")),
        "engineconfiguration": index_by_id(tables.get("engineconfiguration")),
        "turbo": index_by_id(tables.get("turbo")),
        "destinationmarket": index_by_id(tables.get("destinationmarket")),
        "vehicletype": index_by_id(tables.get("vehicletype")),
        "country": index_by_id(tables.get("country")),
    }
    # Engine model values are stored as the name itself (see spvindecode_core,
    # which compares Element 18's AttributeId to EngineModel.Name).
    makes = lookups["make"]
    manufacturers = lookups["manufacturer"]
    vehicletypes = lookups["vehicletype"]
    countries = lookups["country"]

    wmi_cols, wmi_rows = tables["wmi"]
    wmis = []
    wmi_by_id = {}
    for row in wmi_rows:
        rec = dict(zip(wmi_cols, row))
        if str(rec.get("makeid")) != str(BMW_MAKE_ID) and rec.get("wmi") not in BMW_WMI_KEEP:
            continue
        rec["make_name"] = (makes.get(str(rec.get("makeid"))) or {}).get("name")
        rec["manufacturer_name"] = (manufacturers.get(str(rec.get("manufacturerid"))) or {}).get("name")
        rec["vehicle_type"] = (vehicletypes.get(str(rec.get("vehicletypeid"))) or {}).get("name")
        rec["country"] = (countries.get(str(rec.get("countryid"))) or {}).get("name")
        wmis.append(rec)
        wmi_by_id[str(rec["id"])] = rec

    schema_cols, schema_rows = tables["vinschema"]
    schemas = {str(dict(zip(schema_cols, row))["id"]): dict(zip(schema_cols, row)) for row in schema_rows}

    link_cols, link_rows = tables["wmi_vinschema"]
    links = []
    schema_ids: set[str] = set()
    for row in link_rows:
        rec = dict(zip(link_cols, row))
        wmi = wmi_by_id.get(str(rec.get("wmiid")))
        if not wmi or wmi.get("wmi") not in BMW_WMI_KEEP:
            continue
        rec["wmi"] = wmi["wmi"]
        schema = schemas.get(str(rec.get("vinschemaid"))) or {}
        rec["schema_name"] = schema.get("name")
        rec["sourcewmi"] = schema.get("sourcewmi")
        links.append(rec)
        schema_ids.add(str(rec["vinschemaid"]))

    print(
        f"BMW WMIs kept: {len({r['wmi'] for r in wmis if r.get('wmi') in BMW_WMI_KEEP})}, "
        f"schema links: {len(links)}, schemas: {len(schema_ids)}",
        file=sys.stderr,
    )

    # Second pass: patterns and valid characters. The pattern COPY is earlier
    # in the file than WMI, so it cannot be filtered on the first pass.
    print("pass 2: patterns and year characters", file=sys.stderr)
    patterns = []
    valid_chars = []
    model_element_id = str(element_by_name["Model"]["id"])
    with args.sql.open("r", encoding="utf-8", errors="replace") as handle:
        mode = None
        for line in handle:
            if mode is None:
                if line.startswith("COPY vpic.pattern "):
                    mode = "pattern"
                elif line.startswith("COPY vpic.wmiyearvalidchars "):
                    mode = "chars"
                continue
            if line == "\\.\n" or line == "\\.\r\n":
                mode = None
                continue
            if mode == "pattern":
                rec_fields = split_copy(line.rstrip("\n").rstrip("\r"))
                # id, vinschemaid, keys, elementid, attributeid, createdon, updatedon
                if len(rec_fields) < 5 or str(rec_fields[1]) not in schema_ids:
                    continue
                element = elements.get(str(rec_fields[3]))
                if not element:
                    continue
                if element.get("name") not in SERIES_ELEMENTS:
                    continue
                if (element.get("isprivate") or "").lower() == "t":
                    continue
                value = resolve_value(element, rec_fields[4], lookups)
                patterns.append(
                    {
                        "pattern_id": rec_fields[0],
                        "vinschema_id": rec_fields[1],
                        "keys": rec_fields[2],
                        "element_id": rec_fields[3],
                        "element": element.get("name"),
                        "attribute_id": rec_fields[4],
                        "value": value,
                        "createdon": rec_fields[5],
                        "updatedon": rec_fields[6] if len(rec_fields) > 6 else None,
                    }
                )
            else:
                rec_fields = split_copy(line.rstrip("\n").rstrip("\r"))
                # id, wmi, year, position, char
                if len(rec_fields) < 5 or rec_fields[1] not in BMW_WMI_KEEP:
                    continue
                valid_chars.append(
                    {
                        "id": rec_fields[0],
                        "wmi": rec_fields[1],
                        "year": int(rec_fields[2]) if rec_fields[2] else None,
                        "position": int(rec_fields[3]) if rec_fields[3] else None,
                        "char": rec_fields[4],
                    }
                )

    # Attach schema year ranges. A schema can be linked to more than one WMI.
    schema_links: dict[str, list[dict]] = defaultdict(list)
    for link in links:
        schema_links[str(link["vinschemaid"])].append(link)

    model_patterns = [p for p in patterns if p["element"] == "Model" and is_3_or_5(p["value"] or "")]
    model_schema_ids = {p["vinschema_id"] for p in model_patterns}
    # Keep non-model patterns from schemas that actually decode a 3/5 Series
    # model, so engine, drive, and plant rows stay attached to those schemas.
    kept_patterns = [
        p
        for p in patterns
        if p["vinschema_id"] in model_schema_ids
        and (p["element"] != "Model" or is_3_or_5(p["value"] or ""))
    ]
    for p in kept_patterns:
        series = is_3_or_5(p["value"] or "") if p["element"] == "Model" else None
        p["series"] = series
        p["schema_links"] = [
            {
                "wmi": link["wmi"],
                "year_from": int(link["yearfrom"]) if link.get("yearfrom") else None,
                "year_to": int(link["yearto"]) if link.get("yearto") else None,
                "schema_name": link.get("schema_name"),
            }
            for link in schema_links.get(p["vinschema_id"], [])
        ]

    other_by_schema: dict[str, list[dict]] = defaultdict(list)
    for p in kept_patterns:
        if p["element"] != "Model":
            other_by_schema[p["vinschema_id"]].append(p)

    # One decoding row per model pattern, with the engine, drive, and plant
    # patterns whose keys can match the same VIN.
    join_elements = {
        "Engine Model",
        "Displacement (L)",
        "Engine Number of Cylinders",
        "Fuel Type - Primary",
        "Drive Type",
        "Plant City",
        "Plant Country",
        "Plant Company Name",
        "Body Class",
        "Transmission Style",
        "Series",
        "Trim",
        "Doors",
    }
    decoding_rows = []
    for model in model_patterns:
        companions = [
            other
            for other in other_by_schema.get(model["vinschema_id"], [])
            if other["element"] in join_elements and keys_compatible(model["keys"], other["keys"])
        ]
        grouped: dict[str, list[str]] = defaultdict(list)
        for other in companions:
            if other["value"] and other["value"] not in grouped[other["element"]]:
                grouped[other["element"]].append(other["value"])
        for link in schema_links.get(model["vinschema_id"], []):
            decoding_rows.append(
                {
                    "wmi": link["wmi"],
                    "year_from": int(link["yearfrom"]) if link.get("yearfrom") else None,
                    "year_to": int(link["yearto"]) if link.get("yearto") else None,
                    "schema_id": model["vinschema_id"],
                    "schema_name": link.get("schema_name"),
                    "model_pattern_id": model["pattern_id"],
                    "model_keys": model["keys"],
                    "model": model["value"],
                    "series": is_3_or_5(model["value"] or ""),
                    "key_layout": "VIN[4:9] + '|' + VIN[10:18]",
                    "engine_model": grouped.get("Engine Model", []),
                    "displacement_l": grouped.get("Displacement (L)", []),
                    "cylinders": grouped.get("Engine Number of Cylinders", []),
                    "fuel_primary": grouped.get("Fuel Type - Primary", []),
                    "drive_type": grouped.get("Drive Type", []),
                    "plant_city": grouped.get("Plant City", []),
                    "plant_country": grouped.get("Plant Country", []),
                    "plant_company": grouped.get("Plant Company Name", []),
                    "body_class": grouped.get("Body Class", []),
                    "transmission_style": grouped.get("Transmission Style", []),
                    "series_text": grouped.get("Series", []),
                    "trim": grouped.get("Trim", []),
                    "doors": grouped.get("Doors", []),
                }
            )

    def dump_jsonl(path: Path, rows: list[dict]) -> None:
        with path.open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    wmi_out = []
    seen = set()
    for rec in wmis:
        if rec.get("wmi") not in BMW_WMI_KEEP or rec["wmi"] in seen:
            continue
        seen.add(rec["wmi"])
        wmi_out.append(
            {
                "wmi": rec["wmi"],
                "wmi_id": rec["id"],
                "make_id": rec.get("makeid"),
                "make": rec.get("make_name"),
                "manufacturer_id": rec.get("manufacturerid"),
                "manufacturer": rec.get("manufacturer_name"),
                "vehicle_type_id": rec.get("vehicletypeid"),
                "vehicle_type": rec.get("vehicle_type"),
                "country": rec.get("country"),
                "public_availability_date": rec.get("publicavailabilitydate"),
                "createdon": rec.get("createdon"),
                "updatedon": rec.get("updatedon"),
            }
        )

    dump_jsonl(args.out / "wmi.jsonl", wmi_out)
    dump_jsonl(
        args.out / "wmi_vinschema.jsonl",
        [
            {
                "wmi": link["wmi"],
                "wmi_id": link["wmiid"],
                "vinschema_id": link["vinschemaid"],
                "schema_name": link.get("schema_name"),
                "year_from": int(link["yearfrom"]) if link.get("yearfrom") else None,
                "year_to": int(link["yearto"]) if link.get("yearto") else None,
                "org_id": link.get("orgid"),
            }
            for link in links
        ],
    )
    dump_jsonl(args.out / "patterns.jsonl", kept_patterns)
    dump_jsonl(args.out / "decoding.jsonl", decoding_rows)

    # Valid characters are only useful for positions inside the VDS / plant /
    # model-year slots. Keep them; the file is small for 12 WMIs.
    dump_jsonl(args.out / "wmi_year_valid_chars.jsonl", valid_chars)

    # Wide CSV for the decoding table, lists joined with " | ".
    csv_path = args.out / "decoding.csv"
    csv_fields = [
        "series",
        "wmi",
        "year_from",
        "year_to",
        "model",
        "model_keys",
        "engine_model",
        "displacement_l",
        "cylinders",
        "fuel_primary",
        "drive_type",
        "transmission_style",
        "body_class",
        "doors",
        "plant_city",
        "plant_country",
        "plant_company",
        "schema_name",
        "schema_id",
        "model_pattern_id",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=csv_fields)
        writer.writeheader()
        for row in decoding_rows:
            flat = {}
            for field in csv_fields:
                value = row.get(field)
                if isinstance(value, list):
                    flat[field] = " | ".join(value)
                else:
                    flat[field] = value
            writer.writerow(flat)

    models = sorted({row["model"] for row in decoding_rows if row.get("model")})
    summary = {
        "source": "https://vpic.nhtsa.dot.gov/downloads/vPICList_lite_2026_11.plain.zip",
        "source_page": "https://vpic.nhtsa.dot.gov/Downloads",
        "database_file": "vPICList_lite_2026_11.sql",
        "database_updated": "2026-11-14",
        "retrieved": "2026-11-25",
        "license": "U.S. government work (NHTSA vPIC standalone database). Public domain in the United States.",
        "make_id": BMW_MAKE_ID,
        "wmi_count": len(wmi_out),
        "schema_link_count": len(links),
        "pattern_row_count": len(kept_patterns),
        "decoding_row_count": len(decoding_rows),
        "model_count": len(models),
        "models": models,
        "valid_char_row_count": len(valid_chars),
        "key_layout": "Pattern keys are matched against VIN positions 4-8, a '|', then VIN positions 10-17, as implemented by vpic.spvindecode_core.",
        "scope": "Rows whose Model value is a BMW 3 Series or 5 Series name, from schemas linked to BMW passenger-car and MPV WMIs. X3/X5, Z3/Z4, and i3 are excluded.",
    }
    (args.out / "extract_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in summary if k != "models"}, indent=2))
    print(f"models ({len(models)}): {', '.join(models[:40])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
