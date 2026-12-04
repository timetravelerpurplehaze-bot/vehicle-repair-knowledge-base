#!/usr/bin/env python3
"""Append lamp headings for the generations that were missing from the first pass.

Names are the headings read from each manual. Instructional sentences are not stored.
Re-running replaces rows with the same id.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

RETRIEVED = "2026-11-25"

MANUALS = [
    {
        "source_tier": "official_oem",
        "id": "bmw.3.e21.handbook-euro",
        "series": "3",
        "chassis": ["E21"],
        "printed_edition": "European Owner's Handbook. The cover names the 320 and the 323. No part number was legible in the text layer.",
        "source_url": "http://www.beemerlab.org/p/pdf-manuals.html",
        "pdf_url": "https://www.dropbox.com/s/xc7l6nfe8v4ke9q/BMWE21EuroOwnersManualComplete.pdf",
        "models_named_on_title": ["320", "323"],
        "access": "Beemer Lab links a Dropbox copy of the European E21 owner's handbook. Headings were read from that PDF.",
        "lamps": [
            (None, "Rear fog light", "yellow", 1),
            (None, "Brake pad wear indicator", "red", 1),
            (None, "Oil pressure", "red", 1),
            (None, "Brake fluid level and handbrake", "red", 1),
            (None, "Fuel level", "yellow", 1),
            (None, "Turn indicators", "green", 1),
            (None, "Battery charge", "red", 1),
            (None, "Headlight main beam", "blue", 1),
        ],
    },
    {
        "source_tier": "official_oem",
        "id": "bmw.3.e30.om-325i-scan",
        "series": "3",
        "chassis": ["E30"],
        "printed_edition": "Scanned owner's manual. The file name is BMW E30 Owner Manual (325i-325is). The scan has no text layer; headings below were read from OCR of the indicator-lamp pages.",
        "source_url": "https://www.billswebspace.com/BMW%20E30%20Owner%20Manual%20(325i-325is).pdf",
        "models_named_on_title": ["325i", "325is"],
        "access": "Public PDF linked by e30centre.co.uk. OCR of the scan, so a heading that the OCR could not read is not listed.",
        "lamps": [
            (None, "Emission-related indicator", None, None),
            (None, "Fog light indicator", None, None),
            (None, "Parking brake indicator", None, None),
            (None, "Brake lining wear indicator", "red", None),
            (None, "Brake fluid level warning light", "red", None),
            (None, "Antilock Brake System warning light", None, None),
            (None, "Battery charge indicator", None, None),
            (None, "Engine oil pressure warning light", "red", None),
            (None, "Low fuel warning light", "yellow", None),
            (None, "Coolant temperature, red zone", "red", None),
            (None, "Service indicator green lights", "green", None),
            (None, "Service indicator yellow light", "yellow", None),
            (None, "Service indicator red light", "red", None),
        ],
    },
    {
        "source_tier": "official_oem",
        "id": "bmw.3.e36.om-01419790377",
        "series": "3",
        "chassis": ["E36"],
        "printed_edition": "Order-No. 01 41 9 790 377, US VIII/97, © 1997 BMW AG. Title models 318i, 318is, 323i, 323is, 328i, 328is.",
        "source_url": "https://www.todomecanica.com/component/k2/download/4307_89e17e3dc7377e98609de4973f21e8df.html",
        "models_named_on_title": ["318i", "318is", "323i", "323is", "328i", "328is"],
        "access": "HTML conversion of the US E36 owner's manual. Lamp names are the headings on printed pages 20 and 21.",
        "lamps": [
            (20, "Turn signal left/right", "green", None),
            (20, "High beams", "blue", None),
            (20, "Battery charge current", "red", None),
            (20, "Engine oil pressure", "red", None),
            (20, "Foglamps", "green", None),
            (20, "Brake pad wear", "yellow", None),
            (20, "ABS (Antilock Brake System)", "yellow", None),
            (20, "ASC+T (Automatic Stability Control plus Traction)", "yellow", None),
            (20, "Automatic transmission", "yellow", None),
            (21, "Brake hydraulics", "red", None),
            (21, "Parking brake", None, None),
            (21, "Please fasten safety belts", "red", None),
            (21, "Airbags", "red", None),
            (21, "Rollover protection system", None, None),
        ],
    },
    {
        "source_tier": "official_oem",
        "id": "bmw.3.f30.om-01402960440",
        "series": "3",
        "chassis": ["F30"],
        "printed_edition": "Online Edition for Part no. 01 40 2 960 440 - II/15. 2016 3 Series sedan, 257 pages.",
        "source_url": "https://www.carmanualsonline.info/bmw-3-series-sedan-2016-f30-owner-s-manual/?srch=warning+lights",
        "models_named_on_title": ["BMW 3 SERIES SEDAN"],
        "access": "Headings read from the site's text of printed pages 78 and 80. The page between them was not in the retrieved extract, so some yellow-group lamps are absent.",
        "lamps": [
            (78, "Safety belt reminder", "red", None),
            (78, "Airbag system", "red", None),
            (78, "Parking brake, brake system", "red", None),
            (78, "Front-end collision warning", "red", None),
            (78, "Pedestrian warning", "red", None),
            (80, "Steering system", "yellow", None),
            (80, "Engine functions", "yellow", None),
            (80, "Lane departure warning", "yellow", None),
            (80, "Turn signal", "green", None),
            (80, "Parking lights, headlight control", "green", None),
            (80, "Front fog lights", "green", None),
            (80, "High-beam Assistant", "green", None),
            (80, "Cruise control", "green", None),
            (80, "High beams", "blue", None),
            (80, "Check Control", None, None),
        ],
    },
    {
        "source_tier": "official_oem",
        "id": "bmw.5.e28.om-01479699397",
        "series": "5",
        "chassis": ["E28"],
        "printed_edition": "1986 owner's manual, Order No. 01 47 9 699 397, 1st edition 30 VIII/86. The file covers the 528e, 535i, and M5. The PDF is a scan; headings were read from OCR.",
        "source_url": "https://www.shiftbmw.com/wp-content/uploads/2020/06/BMW-E28-528e-535i-M5-owners-manual.pdf",
        "models_named_on_title": ["528e", "535i", "M5"],
        "access": "ShiftBMW hosts the scan. OCR missed some words, so only headings that were legible are listed.",
        "lamps": [
            (None, "Fog light telltale", None, None),
            (None, "Antilock brake system telltale", None, None),
            (None, "Brake and steering hydraulic system", None, None),
            (None, "Parking brake telltale", "red", None),
            (None, "Oil pressure warning light", "red", None),
            (None, "Brake lining wear telltale", "red", None),
            (None, "Battery charge telltale", "red", None),
            (None, "Fasten-seat-belts reminder", None, None),
            (None, "Brake lights warning", None, None),
            (None, "Washer fluid", None, None),
            (None, "Engine oil level, Check Control", None, None),
            (None, "Service indicator green LEDs", "green", None),
            (None, "Service indicator yellow LED", "yellow", None),
            (None, "Service indicator red LEDs", "red", None),
            (None, "Low fuel warning light", "yellow", None),
            (None, "Coolant temperature, red zone", "red", None),
            (None, "Hazard warning flasher telltale", "red", None),
            (None, "Front fog lights telltale", "yellow", None),
        ],
    },
    {
        "source_tier": "official_oem",
        "id": "bmw.5.e34.om-archive-1994",
        "series": "5",
        "chassis": ["E34"],
        "printed_edition": "Internet Archive scan titled BMW E34 5 Series Owner's Manual 1994. Headings were read from the Archive text layer of the telltale chapter, printed pages 35-37.",
        "source_url": "https://archive.org/details/BMWE34Manual",
        "models_named_on_title": ["5 Series"],
        "access": "Archive.org item BMWE34Manual. The text layer is an OCR scan, so only headings that were readable are listed.",
        "lamps": [
            (35, "Left/right flashing turn indicators", None, None),
            (35, "High headlight beam", None, None),
            (35, "Trailer turn indicators", None, None),
            (35, "Brake lining wear", None, None),
            (36, "Handbrake", None, None),
            (36, "Brake hydraulics", None, None),
            (36, "Antilock braking system (ABS)", None, None),
            (36, "Fasten seat belt", None, None),
            (36, "Engine oil pressure", None, None),
            (36, "ASC+T Automatic Stability plus Traction Control", None, None),
            (36, "Battery charge", None, None),
            (37, "Front fog lights", "green", None),
            (37, "Rear fog lights", "yellow", None),
            (37, "Preheating, 525td/tds", None, None),
            (37, "Electronic fuel injection control", None, None),
            (37, "Hazard warning flashers", "red", None),
        ],
    },
    {
        "source_tier": "official_oem",
        "id": "bmw.5.e39.om-01410156818",
        "series": "5",
        "chassis": ["E39"],
        "printed_edition": "Order No. 01 41 0 156 818. The PDF title page names the 525i, 530i, and 540i. Lamp chapter is printed pages 18-22.",
        "source_url": "http://e38.org/2003Manual-5Series.pdf",
        "models_named_on_title": ["525i", "530i", "540i"],
        "access": "Public PDF of the 2003 5 Series sedan and sport wagon owner's manual.",
        "lamps": [
            (18, "Battery charge current", "red", None),
            (18, "Engine oil pressure", "red", None),
            (18, "Tire Pressure Monitor (RDC)", "red", None),
            (18, "Parking brake / brake system hydraulic circuits", "red", None),
            (20, "Parking brake", "red", None),
            (20, "Please fasten safety belts", "red", None),
            (20, "Airbags", "red", None),
            (20, "Antilock Brake System (ABS)", "yellow", None),
            (20, "Engine oil level, while driving", "yellow", None),
            (20, "Engine oil level, after the engine is switched off", "yellow", None),
            (20, "Automatic transmission", "yellow", None),
            (20, "Brake pads", "yellow", None),
            (20, "Dynamic Brake Control (DBC)", "yellow", None),
            (20, "Tire Pressure Monitor (RDC), check pressure", "yellow", None),
            (21, "Self-leveling suspension", "yellow", None),
            (21, "ASC+T / DSC", "yellow", None),
            (21, "Engine electronics", "yellow", None),
            (21, "Service Engine Soon", "yellow", None),
            (21, "Check Filler Cap", "yellow", None),
            (22, "Turn signal indicators", "green", None),
            (22, "Cruise control", "green", None),
            (22, "Front fog lamps", "green", None),
            (22, "High beams", "blue", None),
        ],
    },
    {
        "source_tier": "specialist",
        "id": "bmw.5.e12.starting-notes",
        "series": "5",
        "chassis": ["E12"],
        "printed_edition": "Not an owner's manual. A translated starting procedure names two lamps and says they should go out after the 520i reaches fast idle.",
        "source_url": "https://www.bmwman.ru/en/5er/E12/main/maintenance/pusk-dvigatelya",
        "models_named_on_title": ["520i"],
        "access": "No E12 owner's manual PDF was found on archive.org, BMW Classic, or the manual hosts that were checked. These two names are the only lamp headings that page states.",
        "lamps": [
            (None, "Oil pressure indicator light", None, None),
            (None, "Battery charge indicator light", None, None),
        ],
    },
]


def slug(text: str) -> str:
    import re

    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    existing = []
    if args.out.exists():
        existing = [json.loads(line) for line in args.out.read_text(encoding="utf-8").splitlines() if line.strip()]
    new_ids = set()
    added = []
    for manual in MANUALS:
        for page, name, color, _extra in manual["lamps"]:
            record = {
                "id": f"{manual['id']}.{slug(name)}",
                "name": name,
                "color_group": color,
                "role": "other",
                "page": page,
                "series": manual["series"],
                "chassis": manual["chassis"],
                "manual_id": manual["id"],
                "printed_edition": manual["printed_edition"],
                "models_named_on_title": manual["models_named_on_title"],
                "source_url": manual["source_url"],
                "source_tier": manual["source_tier"],
                "icon_artwork_stored": False,
                "manual_text_stored": False,
                "note": manual["access"],
                "retrieved": RETRIEVED,
            }
            new_ids.add(record["id"])
            added.append(record)
    kept = [row for row in existing if row.get("id") not in new_ids]
    rows = kept + added
    with args.out.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"lamps now {len(rows)} ({len(added)} added or replaced)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
