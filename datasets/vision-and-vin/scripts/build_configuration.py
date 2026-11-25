#!/usr/bin/env python3
"""Build the non-vPIC configuration tables from public pages.

Inputs are fetched into a cache directory. Nothing here copies an owner's
manual. SA codes and Entwicklungscodes are community compilations; the output
keeps the code and the short description with a source URL.

Retrieved date stamped on every row: 2026-11-25.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

RETRIEVED = "2026-11-25"
UA = "vehicle-repair-knowledge-base/1.0 (catalog; +https://github.com/timetravelerpurplehaze-bot/vehicle-repair-knowledge-base)"


def fetch(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=90) as response:
        dest.write_bytes(response.read())


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


class TableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._table: list[list[str]] | None = None
        self._row: list[str] | None = None
        self._cell: list[str] | None = None
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self._skip += 1
        elif tag == "table" and self._skip == 0:
            self._table = []
        elif tag == "tr" and self._table is not None and self._skip == 0:
            self._row = []
        elif tag in {"td", "th"} and self._row is not None and self._skip == 0:
            self._cell = []

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self._skip:
            self._skip -= 1
        elif tag in {"td", "th"} and self._cell is not None:
            text = html.unescape(re.sub(r"\s+", " ", "".join(self._cell)).strip())
            self._row.append(text)
            self._cell = None
        elif tag == "tr" and self._row is not None and self._table is not None:
            if any(self._row):
                self._table.append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            if self._table:
                self.tables.append(self._table)
            self._table = None

    def handle_data(self, data):
        if self._cell is not None and self._skip == 0:
            self._cell.append(data)


def is_35_model(name: str) -> str | None:
    if not name:
        return None
    n = name.upper().replace("_", " ")
    if re.search(r"\bX[1-7]\b", n) or re.search(r"\bZ[1-8]\b", n):
        return None
    if re.search(r"\bI[3478]\b", n):
        return None
    if re.search(r"\bI5\b", n):
        return "5"
    if re.search(r"\bM3\b", n) or re.search(r"\bM340\b", n) or re.search(r"\b3\s*SERIES\b", n) or "ACTIVEHYBRID 3" in n:
        return "3"
    if re.search(r"\bM5\b", n) or re.search(r"\bM550\b", n) or re.search(r"\b5\s*SERIES\b", n) or "ACTIVEHYBRID 5" in n:
        return "5"
    if re.search(r"(^|[^A-Z0-9])3[0-9]{2}[A-Z]{0,3}([^A-Z0-9]|$)", n):
        return "3"
    if re.search(r"(^|[^A-Z0-9])5[0-9]{2}[A-Z]{0,3}([^A-Z0-9]|$)", n):
        return "5"
    return None


def year_codes_from_vpic_function() -> list[dict]:
    """Transcribe vpic.fvinmodelyear2 from vPICList_lite_2026_11.

    The function maps position 10 onto the 2010-2039 cycle, then subtracts 30
    for a passenger car or light truck when position 7 is numeric. That matches
    the note under Table VII of 49 CFR 565.15 in the 2024 CFR.
    """
    rows = []

    def add(code: str, year_2010_cycle: int) -> None:
        rows.append(
            {
                "code": code,
                "year_if_position_7_is_a_letter": year_2010_cycle,
                "year_if_position_7_is_a_digit": year_2010_cycle - 30,
                "source": "vpic.fvinmodelyear2 in vPICList_lite_2026_11.sql",
                "cross_check": "49 CFR 565.15 Table VII (2024 edition) lists this code for the 2010-cycle year when that year is in the table (2005-2039).",
                "cfr_url": "https://www.govinfo.gov/content/pkg/CFR-2024-title49-vol6/xml/CFR-2024-title49-vol6-sec565-15.xml",
                "retrieved": RETRIEVED,
            }
        )

    for offset, code in enumerate("ABCDEFGH"):
        add(code, 2010 + offset)
    for offset, code in enumerate("JKLMN"):
        # J is the 10th letter; the function uses ascii(pos)-ascii('A')-1.
        add(code, 2010 + (ord(code) - ord("A")) - 1)
    add("P", 2023)
    for code in "RST":
        add(code, 2010 + (ord(code) - ord("A")) - 3)
    for code in "VWXY":
        add(code, 2010 + (ord(code) - ord("A")) - 4)
    for code in "123456789":
        add(code, 2031 + (ord(code) - ord("1")))
    return rows


def parse_sa(path: Path) -> list[dict]:
    parser = TableParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    rows = []
    for table in parser.tables:
        for cells in table:
            if len(cells) < 2:
                continue
            code, desc = cells[0], cells[1]
            if not re.fullmatch(r"[A-Z][0-9A-Z]{2,5}A?", code):
                continue
            rows.append(
                {
                    "code": code,
                    "description_de": desc,
                    "source_url": "https://www.ziegler-eu.de/bmw-sa-codes/",
                    "source_tier": "community",
                    "license": "No open license is stated on the page. Stored as a cited code-to-description index, not as a redistributable copy of the article.",
                    "retrieved": RETRIEVED,
                }
            )
    return rows


def parse_type_codes(path: Path) -> list[dict]:
    parser = TableParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    rows = []
    for table in parser.tables:
        for cells in table:
            if len(cells) < 4:
                continue
            years, code, description, kind = cells[0], cells[1], cells[2], cells[3]
            if not re.search(r"3er|5er|\bM3\b|\bM5\b", description):
                continue
            series = "3" if ("3er" in description or re.search(r"\bM3\b", description)) else "5"
            if "5er" in description or re.search(r"\bM5\b", description):
                if "3er" in description or re.search(r"\bM3\b", description):
                    series = "3+5"
                else:
                    series = "5"
            rows.append(
                {
                    "years": years.replace("\xa0", " "),
                    "type_code": code.replace("\xa0", " "),
                    "description_de": description.replace("\xa0", " "),
                    "kind": kind,
                    "series": series,
                    "source_url": "https://www.bimmerarchiv.de/e-code/",
                    "source_tier": "community",
                    "license": "No open license is stated on bimmerarchiv.de. Short factual rows only, cited to that page.",
                    "retrieved": RETRIEVED,
                }
            )
    return rows


def parse_models(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for year_row in data:
        for name in year_row["models"]:
            series = is_35_model(name)
            if not series:
                continue
            rows.append(
                {
                    "model_year": year_row["year"],
                    "model": name,
                    "series": series,
                    "make_id": 452,
                    "make": "BMW",
                    "source_url": f"https://vpic.nhtsa.dot.gov/api/vehicles/GetModelsForMakeIdYear/makeId/452/modelyear/{year_row['year']}?format=json",
                    "license": "U.S. government work (NHTSA vPIC API).",
                    "retrieved": RETRIEVED,
                }
            )
    return rows


def wiki_infobox(page: str, cache: Path) -> dict | None:
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "parse", "page": page, "prop": "wikitext", "format": "json"}
    )
    dest = cache / f"wiki_{page.replace('/', '_')}.json"
    fetch(url, dest)
    payload = json.loads(dest.read_text(encoding="utf-8"))
    if "error" in payload:
        return None
    text = payload["parse"]["wikitext"]["*"]
    # First infobox only.
    start = text.find("{{Infobox automobile")
    if start < 0:
        start = text.find("{{Infobox")
    if start < 0:
        return None
    depth = 0
    end = start
    i = start
    while i < len(text):
        if text.startswith("{{", i):
            depth += 1
            i += 2
            continue
        if text.startswith("}}", i):
            depth -= 1
            i += 2
            if depth == 0:
                end = i
                break
            continue
        i += 1
    box = text[start:end]
    fields = {}
    # Infobox values run until the next "| key =" at the start of a line.
    matches = list(re.finditer(r"^\|\s*([a-zA-Z0-9_]+)\s*=\s*", box, re.M))
    for index, match in enumerate(matches):
        value_start = match.end()
        value_end = matches[index + 1].start() if index + 1 < len(matches) else len(box)
        fields[match.group(1)] = re.sub(r"\s+", " ", box[value_start:value_end]).strip()
    return fields


def _innermost_template(value: str, start: int) -> tuple[int, int] | None:
    open_at = value.find("{{", start)
    if open_at < 0:
        return None
    depth = 0
    i = open_at
    while i < len(value) - 1:
        if value.startswith("{{", i):
            depth += 1
            i += 2
            continue
        if value.startswith("}}", i):
            depth -= 1
            i += 2
            if depth == 0:
                return open_at, i
            continue
        i += 1
    return None


def strip_wiki(value: str) -> str:
    """Keep the text of list templates. Drop formatting templates."""
    guard = 0
    while "{{" in value and guard < 40:
        guard += 1
        found = _innermost_template(value, 0)
        if not found:
            break
        a, b = found
        inner = value[a + 2 : b - 2]
        parts = [part.strip() for part in inner.split("|")]
        name = parts[0].lower()
        if name in {"ubl", "unbulleted list", "unbulletedlist", "plainlist", "hlist"}:
            replacement = "; ".join(part for part in parts[1:] if part)
        elif name in {"convert", "cvt"}:
            replacement = " ".join(parts[1:3])
        else:
            replacement = " ".join(part for part in parts[1:] if part and not part.startswith("date="))
        value = value[:a] + " " + replacement + " " + value[b:]
    value = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", value)
    value = value.replace("&nbsp;", " ").replace("''", "")
    value = re.sub(r"<br\s*/?>", "; ", value)
    value = re.sub(r"<ref[^>]*>.*?</ref>", "", value)
    value = re.sub(r"<ref[^>/]*/>", "", value)
    value = re.sub(r"<[^>]+>", "", value)
    value = html.unescape(value).replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", value).strip(" ;")


def parse_wiki_engines(cache: Path) -> list[dict]:
    pages = [
        ("3", "E21", "BMW_3_Series_(E21)"),
        ("3", "E30", "BMW_3_Series_(E30)"),
        ("3", "E36", "BMW_3_Series_(E36)"),
        ("3", "E46", "BMW_3_Series_(E46)"),
        ("3", "E90", "BMW_3_Series_(E90)"),
        ("3", "F30", "BMW_3_Series_(F30)"),
        ("3", "G20", "BMW_3_Series_(G20)"),
        ("5", "E12", "BMW_5_Series_(E12)"),
        ("5", "E28", "BMW_5_Series_(E28)"),
        ("5", "E34", "BMW_5_Series_(E34)"),
        ("5", "E39", "BMW_5_Series_(E39)"),
        ("5", "E60", "BMW_5_Series_(E60)"),
        ("5", "F10", "BMW_5_Series_(F10)"),
        ("5", "G30", "BMW_5_Series_(G30)"),
        ("5", "G60", "BMW_5_Series_(G60)"),
        ("3", "M3", "BMW_M3"),
        ("5", "M5", "BMW_M5"),
    ]
    rows = []
    for series, code, page in pages:
        fields = wiki_infobox(page, cache)
        if not fields:
            rows.append(
                {
                    "series": series,
                    "generation": code,
                    "wikipedia_page": page,
                    "found": False,
                    "source_url": f"https://en.wikipedia.org/wiki/{page}",
                    "retrieved": RETRIEVED,
                }
            )
            continue
        rows.append(
            {
                "series": series,
                "generation": code,
                "found": True,
                "wikipedia_page": page,
                "production": strip_wiki(fields.get("production", "")),
                "model_years": strip_wiki(fields.get("model_years", "")),
                "assembly": strip_wiki(fields.get("assembly", "")),
                "engines_as_stated": strip_wiki(fields.get("engine", "")),
                "engine_field_in_infobox": bool(fields.get("engine")),
                "layout": strip_wiki(fields.get("layout", "")),
                "model_code": strip_wiki(fields.get("model_code", "")),
                "predecessor": strip_wiki(fields.get("predecessor", "")),
                "successor": strip_wiki(fields.get("successor", "")),
                "source_url": f"https://en.wikipedia.org/wiki/{page}",
                "license": "Wikipedia text is CC BY-SA 4.0. These rows are the infobox fields, not the article prose.",
                "source_tier": "community",
                "retrieved": RETRIEVED,
            }
        )
    return rows


OPEN_IMAGES_KEEP = {
    "Car",
    "Vehicle",
    "Land vehicle",
    "Motor vehicle",
    "Passenger car",
    "Electric car",
    "Electric vehicle",
    "Hybrid vehicle",
    "Hybrid electric vehicle",
    "Wheel",
    "Tire",
    "Alloy wheel",
    "Automotive tire",
    "Automotive wheel system",
    "Vehicle registration plate",
    "Vehicle door",
    "Vehicle brake",
    "Steering wheel",
    "Hood (Vehicle Part)",
    "Bumper",
    "Fender",
    "Grille",
    "Trunk (Automobile)",
    "Windshield",
    "Windshield washer fluid",
    "Headlamp",
    "Automotive tail & brake light",
    "Brake fluid",
    "Engine",
    "Diesel engine",
    "Four-stroke engine",
    "Automotive engine part",
    "Automotive engine gasket",
    "Automotive engine timing belt",
    "Automotive alternator",
    "Automotive battery",
    "Oil filter",
    "Radiator",
    "Spark plug",
    "Carburetor",
    "Mirror",
    "Bicycle wheel",
}


def parse_open_images(boxable: Path, descriptions: Path) -> list[dict]:
    rows = []
    for path, kind in ((boxable, "boxable_v4_class_list"), (descriptions, "v7_class_descriptions")):
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if "," not in line:
                continue
            mid, name = line.split(",", 1)
            if name not in OPEN_IMAGES_KEEP:
                continue
            rows.append(
                {
                    "mid": mid,
                    "name": name,
                    "list": kind,
                    "source_url": (
                        "https://storage.googleapis.com/openimages/2018_04/class-descriptions-boxable.csv"
                        if kind.startswith("boxable")
                        else "https://storage.googleapis.com/openimages/v7/oidv7-class-descriptions.csv"
                    ),
                    "license": "Open Images images are CC BY 2.0. Class names are from Google's published class list.",
                    "retrieved": RETRIEVED,
                }
            )
    return rows


def parse_stanford(info_path: Path) -> list[dict]:
    info = json.loads(info_path.read_text(encoding="utf-8"))
    names = info["dataset_info"]["default"]["features"]["label"]["names"]
    rows = []
    for index, name in enumerate(names):
        if name.lower().startswith("bmw"):
            series = None
            low = name.lower()
            if "3 series" in low or low.startswith("bmw m3"):
                series = "3"
            elif "5 series" in low or "activehybrid 5" in low or low.startswith("bmw m5"):
                series = "5"
            rows.append(
                {
                    "class_index": index,
                    "class_name": name,
                    "series": series,
                    "dataset": "Stanford Cars (cars196), class list as published by the mteb/StanfordCars dataset card on Hugging Face",
                    "source_url": "https://huggingface.co/datasets/mteb/StanfordCars",
                    "upstream": "https://ai.stanford.edu/~jkrause/cars/car_dataset.html",
                    "retrieved": RETRIEVED,
                }
            )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("/tmp/vrkb-fetch"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    cache = args.cache
    out = args.out

    fetch("https://www.ziegler-eu.de/bmw-sa-codes/", cache / "extra/sa.html")
    fetch("https://www.bimmerarchiv.de/e-code/", cache / "extra/ecode.html")
    fetch("https://storage.googleapis.com/openimages/2018_04/class-descriptions-boxable.csv", cache / "meta/oid-classes.csv")
    fetch("https://storage.googleapis.com/openimages/v7/oidv7-class-descriptions.csv", cache / "meta/oid-v7-desc.csv")
    fetch("https://datasets-server.huggingface.co/info?dataset=mteb/StanfordCars", cache / "extra/hf_stanford_info.json")

    models_path = cache / "extra/bmw_models_by_year.json"
    if not models_path.exists():
        import time

        all_years = []
        for year in range(1996, 2027):
            url = f"https://vpic.nhtsa.dot.gov/api/vehicles/GetModelsForMakeIdYear/makeId/452/modelyear/{year}?format=json"
            request = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(request, timeout=60) as response:
                payload = json.loads(response.read().decode())
            all_years.append({"year": year, "models": [row.get("Model_Name") for row in payload.get("Results") or []]})
            time.sleep(0.1)
        models_path.write_text(json.dumps(all_years), encoding="utf-8")

    sa = parse_sa(cache / "extra/sa.html")
    types = parse_type_codes(cache / "extra/ecode.html")
    models = parse_models(models_path)
    years = year_codes_from_vpic_function()
    engines = parse_wiki_engines(cache / "wiki")
    classes = parse_open_images(cache / "meta/oid-classes.csv", cache / "meta/oid-v7-desc.csv")
    stanford = parse_stanford(cache / "extra/hf_stanford_info.json")

    write_jsonl(out / "sa_codes.jsonl", sa)
    write_jsonl(out / "type_codes.jsonl", types)
    write_jsonl(out / "models_by_year.jsonl", models)
    write_jsonl(out / "model_year_codes.jsonl", years)
    write_jsonl(out / "engines_by_generation.jsonl", engines)
    vision = out.parent / "vision"
    write_jsonl(vision / "open_images_vehicle_classes.jsonl", classes)
    write_jsonl(vision / "stanford_cars_bmw_classes.jsonl", stanford)
    print(
        json.dumps(
            {
                "sa_codes": len(sa),
                "type_codes": len(types),
                "models_by_year": len(models),
                "year_codes": len(years),
                "engines": len(engines),
                "open_images_classes": len(classes),
                "stanford_bmw_classes": len(stanford),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
