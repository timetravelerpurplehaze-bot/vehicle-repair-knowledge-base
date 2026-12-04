#!/usr/bin/env python3
"""Build a dash-icon reference list from BMW owner's manuals.

The manuals are copyrighted. This script stores the lamp heading, the color
group printed in that manual, the page, and the manual's part number. It does
not copy the instructional paragraphs or the icon artwork.

PDFs are cached outside the repository (default /tmp/vrkb-manuals). Pass
--text-dir if pdftotext output already exists.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

RETRIEVED = "2026-11-25"

MANUALS = [
    {
        "id": "bmw.3.e46.om-01410157605",
        "url": "https://www.carmanualdb.com/files/BMW%203%20Series%202005%20%28E46%29%20Owners%20Manual.pdf",
        "series": "3",
        "chassis": ["E46"],
        "printed_edition": "Online Edition for Part-No. 01 41 0 157 605 - © 09/03 BMW AG",
        "models_named_on_title": ["325i", "325xi"],
        "parser": "e46",
        "access": "Third-party host of a BMW AG owner's manual. The manual text and icons stay with BMW; this file keeps headings and page numbers only.",
    },
    {
        "id": "bmw.3.e90.om-01412602099",
        "url": "https://www.carmanualdb.com/files/BMW%203%20Series%202009%20%28E90%29%20Owners%20Manual.pdf",
        "series": "3",
        "chassis": ["E90", "E91"],
        "printed_edition": "Online Edition for Part no. 01 41 2 602 099 - © 10/08 BMW AG",
        "models_named_on_title": [],
        "parser": "at_a_glance",
        "access": "Third-party host of a BMW AG owner's manual.",
    },
    {
        "id": "bmw.3.g20.om-01405A38F56",
        "url": "https://www.carmanualdb.com/files/BMW%203%20Series%202022%20%28G20%29%20Owners%20Manual.pdf",
        "series": "3",
        "chassis": ["G20"],
        "printed_edition": "Online Edition for Part no. 01405A38F56 - VI/21",
        "models_named_on_title": ["BMW 3 SERIES SEDAN"],
        "parser": "color_groups",
        "access": "Third-party host of a BMW AG owner's manual.",
    },
    {
        "id": "bmw.5.e60.om-01412600721",
        "url": "https://www.carmanualdb.com/files/BMW%205%20Series%202009%20%28E60%29%20Owners%20Manual.pdf",
        "series": "5",
        "chassis": ["E60"],
        "printed_edition": "Online Edition for Part no. 01 41 2 600 721 - © 08/08 BMW AG",
        "models_named_on_title": ["528i", "535i", "550i", "528i xDrive", "535i xDrive"],
        "parser": "at_a_glance",
        "access": "Third-party host of a BMW AG owner's manual.",
    },
    {
        "id": "bmw.5.f10.om-01402972586",
        "url": "https://www.carmanualdb.com/files/BMW%205%20Series%202016%20%28F10%29%20Owners%20Manual.pdf",
        "series": "5",
        "chassis": ["F10"],
        "printed_edition": "Online Edition for Part no. 01 40 2 972 586 - VI/16",
        "models_named_on_title": ["BMW 5 SERIES SEDAN"],
        "parser": "color_groups",
        "access": "Third-party host of a BMW AG owner's manual.",
    },
    {
        "id": "bmw.5.g30.om-01405A37F46",
        "url": "https://www.carmanualdb.com/files/BMW%205%20Series%202022%20%28G30%29%20Owners%20Manual.pdf",
        "series": "5",
        "chassis": ["G30"],
        "printed_edition": "Online Edition for Part no. 01405A37F46 - VI/21",
        "models_named_on_title": ["BMW 5 SERIES SEDAN"],
        "parser": "color_groups",
        "access": "Third-party host of a BMW AG owner's manual.",
    },
]

# Headings read from the E46 indicator chapter, pages 18-21 of the 09/03 edition.
# Color groups are the manual's own section labels. The icon art is not stored.
E46_LAMPS = [
    ("red", "Battery charge current", 18),
    ("red", "Engine oil pressure", 18),
    ("red", "Brake warning lamp", 18),
    ("red", "Brake warning lamp for Canadian models", 18),
    ("red", "Flat Tire Monitor", 18),
    ("red_and_yellow", "Brake warning lamp together with ABS and DSC", 18),
    ("red_and_yellow", "CBC, ABS, DSC and ADB-X/DBC indicator and warning lamps for Canadian models", 18),
    ("red", "Brake warning lamp (parking brake applied)", 18),
    ("red", "Please fasten safety belts", 19),
    ("red", "Airbags", 19),
    ("orange", "Automatic transmission/sequential manual gearbox", 19),
    ("yellow", "Engine oil level (while driving)", 19),
    ("yellow", "Engine oil level (after the engine is switched off)", 19),
    ("yellow", "Brake pads", 19),
    ("yellow", "Flat Tire Monitor (system fault)", 19),
    ("yellow", "Dynamic Stability Control (DSC)", 19),
    ("yellow", "Dynamic Stability Control (DSC) and brake warning lamp", 20),
    ("yellow", "DSC indicator and brake warning lamps for Canadian models", 20),
    ("yellow", "Dynamic Brake Control (DBC)", 20),
    ("yellow", "Dynamic Brake Control (DBC) warning lamp for Canadian models", 20),
    ("yellow", "Add washer fluid", 20),
    ("yellow", "CHECK GAS CAP", 20),
    ("yellow", "SERVICE ENGINE SOON", 20),
    ("yellow", "Service Engine Soon indicator lamp for Canadian models", 20),
    ("yellow", "Engine electronics", 20),
    ("yellow", "Add coolant", 20),
    ("green", "Turn signal indicator", 20),
    ("green", "Cruise control", 20),
    ("green", "Front fog lamps", 21),
    ("blue", "High beams", 21),
]

COLOR_HEADERS = {
    "red lights": "red",
    "yellow lights": "yellow",
    "green lights": "green",
    "blue lights": "blue",
    "gray lights": "gray",
    "grey lights": "gray",
    "white lights": "white",
}

STOP_HEADINGS = {
    "fuel gauge",
    "tachometer",
    "instrument cluster",
    "check control",
    "odometer",
    "service requirements",
    "range",
}


def slug(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text[:80]


def download_and_text(manual: dict, cache: Path) -> str:
    cache.mkdir(parents=True, exist_ok=True)
    name = urllib.parse.unquote(manual["url"].split("/")[-1])
    pdf = cache / name
    txt = cache / (pdf.stem + ".txt")
    if not pdf.exists():
        urllib.request.urlretrieve(manual["url"], pdf)
    if not txt.exists() or txt.stat().st_mtime < pdf.stat().st_mtime:
        subprocess.check_call(["pdftotext", "-enc", "UTF-8", str(pdf), str(txt)])
    return txt.read_text(encoding="utf-8", errors="replace")


def page_marks(text: str) -> list[tuple[int, int]]:
    """Return (line_index, printed_page) for lines that are only a page number."""
    marks = []
    for i, line in enumerate(text.splitlines()):
        stripped = line.strip()
        if re.fullmatch(r"\d{1,3}", stripped):
            marks.append((i, int(stripped)))
    return marks


def page_at(marks: list[tuple[int, int]], line_no: int) -> int | None:
    current = None
    for idx, page in marks:
        if idx <= line_no:
            current = page
        else:
            break
    return current


SENTENCE_STARTS = {
    "the", "this", "have", "make", "depending", "with", "additional", "for",
    "press", "select", "some", "several", "in", "if", "a", "an", "when",
    "please", "indicator", "you", "it", "there", "these", "those", "do",
    "to", "or", "and", "online", "controls", "displays", "overview", "text",
    "messages", "principle", "general", "display", "concept", "supplementary",
    "certain", "messages", "hiding", "continuous", "temporary",
}


DROP_NAMES = {
    '1. "car"',
    '2. "vehicle status"',
    "orange lights",
    "symbols",
    '"owner\'s manual"',
    '"roadside assistance"',
    "collision mitigation",
    "dsc dynamic stability control is",
    "automatic high beam assistant is",
    "steering system in some cases not",
    "braking system impaired. continue to",
    "arrow symbol for lane change gray: lane",
    "arrow symbol for lane change green: the",
}

RENAME_NAMES = {
    "approach control warning with light": "Approach control warning with light braking function",
    "active cruise control with stop&go": "Active Cruise Control with Stop&Go function",
    "pedestrian warning with city": "Pedestrian Warning with City Collision Mitigation",
}


def clean_lamp_name(line: str) -> str:
    return RENAME_NAMES.get(line.lower(), line)


def looks_like_lamp_name(line: str) -> bool:
    low = line.lower()
    if low in COLOR_HEADERS or low in STOP_HEADINGS:
        return False
    if not (4 <= len(line) <= 62) or line[-1] in ".:;,‐-":
        return False
    if "‐" in line or line[:1].islower():
        return False
    words = re.findall(r"[A-Za-z0-9+/&']+", line)
    if not 1 <= len(words) <= 8 or words[0].lower() in SENTENCE_STARTS:
        return False
    banned = (
        " the ", " and ", " or ", " is ", " are ", " to ", " of ", " by ",
        "refer", "page", "service", "switched", "indicator", "signal",
        "dealer", "check control", "online", "have the", "make sure",
        "additional", "function,", "brake and", "cluster", "message",
    )
    if any(token in low for token in banned):
        return False
    if low in DROP_NAMES or low.startswith("▷") or low.startswith('"'):
        return False
    return True


def parse_color_groups(text: str) -> list[tuple[str, str, int | None]]:
    """Read the color-grouped lamp list from a raw (non-layout) pdftotext dump."""
    lines = text.splitlines()
    marks = page_marks(text)
    start = None
    for i, line in enumerate(lines):
        if line.strip().lower() != "red lights":
            continue
        window = "\n".join(lines[i : i + 500]).lower()
        if "yellow lights" in window and "green lights" in window:
            start = i
            break
    if start is None:
        return []
    color = None
    out: list[tuple[str, str, int | None]] = []
    for i in range(start, min(len(lines), start + 1800)):
        stripped = lines[i].strip()
        low = stripped.lower()
        if low in COLOR_HEADERS:
            color = COLOR_HEADERS[low]
            continue
        if low in STOP_HEADINGS and color in {"white", "gray", "blue", "green"}:
            break
        if color and looks_like_lamp_name(stripped):
            out.append((color, clean_lamp_name(stripped), page_at(marks, i)))
    seen = set()
    unique = []
    for color, name, page in out:
        # The G20/G30 text stream places this heading just before the
        # "Green lights" heading. The sentence under it says the lamps are
        # switched on, which is the green-group wording.
        if name == "Front fog lights" and color == "yellow":
            color = "green"
        key = (color, name.lower())
        if key in seen:
            continue
        seen.add(key)
        unique.append((color, name, page))
    return unique


# Names read from the "Indicator lamps without text messages" block.
# The manuals say the other lamps are explained by Check Control text, not by a printed icon glossary.
AT_A_GLANCE = {
    "bmw.3.e90.om-01412602099": [
        (None, "High beams/headlamp flasher", 13),
        (None, "Fog lamps", 13),
        (None, "DSC or DTC (lamp flashes)", 13),
        (None, "Parking brake applied", 13),
        (None, "Canada: parking brake applied", 13),
        (None, "Engine malfunction with adverse effect on exhaust emissions", 13),
        (None, "Canada: engine malfunction with adverse effect on exhaust emissions", 13),
    ],
    "bmw.5.e60.om-01412600721": [
        (None, "High beams/headlamp flasher", 13),
        (None, "Handbrake applied", 13),
        (None, "DSC or DTC (lamp flashes)", 13),
        (None, "DTC Dynamic Traction Control", 13),
        (None, "Exhaust-gas values", 13),
        (None, "Handbrake applied for Canadian models", 13),
    ],
}


def parse_at_a_glance(text: str) -> list[tuple[str, str, int | None]]:
    """The E90/E60 'at a glance' list names a few lamps and says the rest are Check Control text."""
    lines = text.splitlines()
    marks = page_marks(text)
    start = None
    for i, line in enumerate(lines):
        if "Indicator lamps without text messages" in line:
            start = i
            break
    if start is None:
        return []
    names = []
    for i in range(start, min(len(lines), start + 80)):
        stripped = lines[i].strip()
        if not stripped:
            continue
        if stripped.startswith("Indicator and warning lamps can light"):
            break
        if "At a glance" in stripped or "Controls" in stripped or stripped.startswith("Online Edition"):
            continue
        if stripped.startswith("The following") or stripped.startswith("Indicator lamps"):
            continue
        # Lines in this block are short lamp names, often with a page reference.
        cleaned = re.sub(r"\s+\d{1,3}$", "", stripped)
        cleaned = re.sub(r"\s+", " ", cleaned).strip(" >")
        if 3 <= len(cleaned) <= 70 and not cleaned.endswith("."):
            names.append((None, cleaned, page_at(marks, i)))
    seen = set()
    out = []
    for color, name, page in names:
        if name.lower() in seen:
            continue
        seen.add(name.lower())
        out.append((color, name, page))
    return out


def role_for(name: str) -> str:
    low = name.lower()
    rules = [
        ("restraint", ["belt", "airbag"]),
        ("brakes", ["brake", "dsc", "abs", "dtc", "dbc", "hold"]),
        ("tires", ["tire", "tyre", "flat tire", "ftm", "tpm"]),
        ("lighting", ["beam", "fog", "turn signal", "parking light", "headlight", "high-beam", "high beam"]),
        ("powertrain", ["engine", "coolant", "oil", "emissions", "gas cap", "drive power", "battery charge"]),
        ("driver_assistance", ["cruise", "lane", "collision", "steering assistant", "speed limit", "pedestrian", "traffic jam"]),
        ("washer", ["washer"]),
    ]
    for role, keys in rules:
        if any(key in low for key in keys):
            return role
    return "other"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("/tmp/vrkb-manuals"))
    parser.add_argument("--text-dir", type=Path, default=None, help="Directory of existing pdftotext output")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    records = []
    for manual in MANUALS:
        if args.text_dir:
            name = urllib.parse.unquote(manual["url"].split("/")[-1])
            text_path = args.text_dir / (Path(name).stem + ".txt")
            text = text_path.read_text(encoding="utf-8", errors="replace")
        else:
            text = download_and_text(manual, args.cache)
        if manual["parser"] == "e46":
            lamps = [(c, n, p) for c, n, p in E46_LAMPS]
        elif manual["parser"] == "color_groups":
            lamps = parse_color_groups(text)
        else:
            lamps = AT_A_GLANCE[manual["id"]]
        for color, name, page in lamps:
            records.append(
                {
                    "id": f"{manual['id']}.{slug(name)}",
                    "name": name,
                    "color_group": color,
                    "role": role_for(name),
                    "page": page,
                    "series": manual["series"],
                    "chassis": manual["chassis"],
                    "manual_id": manual["id"],
                    "printed_edition": manual["printed_edition"],
                    "models_named_on_title": manual["models_named_on_title"],
                    "source_url": manual["url"],
                    "source_tier": "official_oem",
                    "icon_artwork_stored": False,
                    "manual_text_stored": False,
                    "note": (
                        "Heading and color group only, so a dash-icon set can be labeled against this manual. "
                        "The symbol is a graphic in the book and is not copied. "
                        + manual["access"]
                    ),
                    "retrieved": RETRIEVED,
                }
            )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        for row in records:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(records)} lamp references to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
