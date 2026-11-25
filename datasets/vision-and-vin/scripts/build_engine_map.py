#!/usr/bin/env python3
"""Build the 3 Series and 5 Series engine-family table.

Source: BimmerWorld's public chassis and engine code page. The page is a
specialist compilation, not an OEM filing. Rows are copied as published,
including a long code that does not match its short code when that is how
the page prints it.

The VIN itself is not rewritten. NHTSA's 565 filings describe positions 4-8
as line, series, body, restraint, and an engine displacement. They do not
print the BMW M/N/B/S family code. This table is joined to a decoded model
name and model year by scripts/decode_bmw_vin.py.
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
from pathlib import Path

SOURCE = "https://www.bimmerworld.com/About-Us/BMW-Chassis-Engine-Codes/"
RETRIEVED = "2026-11-25"
UA = "vehicle-repair-knowledge-base/1.0"


def fetch(url: str, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists() or dest.stat().st_size < 1000:
        request = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(request, timeout=60) as response:
            dest.write_bytes(response.read())
    return dest.read_text(encoding="utf-8", errors="replace")


def html_to_lines(html: str) -> list[str]:
    text = re.sub(r"(?is)<script.*?>.*?</script>", " ", html)
    text = re.sub(r"(?is)<style.*?>.*?</style>", " ", text)
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(r"(?i)</tr>", "\n", text)
    text = re.sub(r"(?i)</t[dh]>", " | ", text)
    text = re.sub(r"(?i)<[^>]+>", " ", text)
    text = text.replace("&amp;", "&").replace("&#8211;", "-").replace("&nbsp;", " ")
    lines = []
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip(" |")
        if line:
            lines.append(line)
    return lines


def year_spans(text: str) -> list[list[int]]:
    spans = []
    for match in re.finditer(r"\(([^)]*)\)", text or ""):
        inner = match.group(1)
        if not re.search(r"\d", inner):
            continue
        numbers = re.findall(r"\d{2,4}", inner)

        def expand(value: str) -> int:
            number = int(value)
            if number < 100:
                return 1900 + number if number >= 70 else 2000 + number
            return number

        ranged = "-" in inner or "–" in inner
        if ranged and numbers:
            start = expand(numbers[0])
            end = expand(numbers[1]) if len(numbers) > 1 else 2099
            spans.append([start, end])
        elif len(numbers) == 1 and re.fullmatch(r"\s*\d{2,4}\s*", inner):
            year = expand(numbers[0])
            spans.append([year, year])
    return spans


def parse(html: str) -> list[dict]:
    lines = html_to_lines(html)
    # Keep the 3 Series block and the 5 Series block. Headings survive as a
    # line whose first cell is the series name.
    blocks = {"3 Series": [], "5 Series": []}
    current = None
    generation = ""
    generation_spans: list[list[int]] = []
    for line in lines:
        cells = [cell.strip() for cell in line.split("|")]
        cells = [cell for cell in cells if cell != ""]
        if not cells:
            continue
        if cells[0] in {"1 Series", "2 Series", "3 Series", "4 Series", "5 Series", "6 Series", "7 Series", "8 Series"}:
            current = cells[0] if cells[0] in blocks else None
            generation = ""
            generation_spans = []
            continue
        if current is None:
            continue
        if cells[0] in {"Models", "Chassis"}:
            continue
        # A generation header is a chassis code plus a year range, with no engine columns.
        if re.match(r"^[EFG][0-9]", cells[0]) and len(cells) <= 2:
            generation = cells[0]
            generation_spans = year_spans(cells[0])
            continue
        if len(cells) < 6:
            continue
        model, chassis, layout, size, short_code, long_code = cells[:6]
        if not re.match(r"^[EFG][0-9A-Z/]", chassis):
            continue
        spans = year_spans(model) or generation_spans
        blocks[current].append(
            {
                "series": "3" if current == "3 Series" else "5",
                "generation": generation,
                "model": model,
                "chassis": chassis,
                "layout": layout,
                "displacement_l": size,
                "short_code": short_code,
                "long_code": long_code,
                "transmission": cells[6] if len(cells) > 6 else "",
                "notes": cells[7] if len(cells) > 7 else "",
                "year_spans": spans,
                "source_url": SOURCE,
                "source_tier": "specialist",
                "license": "No open license is stated on the BimmerWorld page. Cited rows only.",
                "retrieved": RETRIEVED,
            }
        )
    return blocks["3 Series"] + blocks["5 Series"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("/tmp/vrkb-fetch/bimmerworld-engines.html"))
    parser.add_argument("--markdown", type=Path, default=None, help="Use a saved markdown extract if the live page is blocked")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.markdown:
        html = args.markdown.read_text(encoding="utf-8", errors="replace")
    else:
        html = fetch(SOURCE, args.cache)
    rows = parse(html)
    if not rows and not args.markdown:
        raise SystemExit("no rows parsed; pass --markdown if the live page is not a simple table")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} engine rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
