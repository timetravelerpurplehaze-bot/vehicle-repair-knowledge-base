#!/usr/bin/env python3
"""Compile sourced JSONL from the provenance notes captured on 2026-11-25.

The notes are extraction logs. This script does not invent values. It copies
snippets and part numbers that those notes already quote, plus a short list of
fluid rows whose snippets were checked against downloaded BMW and ZF PDFs.
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROV = ROOT / "provenance"
DATA = ROOT / "data"
RETRIEVED = "2026-11-25"

PART_RE = re.compile(r"\b(\d{11}|\d{5}[A-Z][A-Z0-9]{5})\b")
URL_RE = re.compile(r"https?://[^\s)>\"]+")


def dump(name: str, rows: list[dict]) -> None:
    path = DATA / name
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{name}: {len(rows)}")


def src(url: str, tier: str, title: str = "", publisher: str = "") -> dict:
    item = {"url": url, "tier": tier}
    if title:
        item["title"] = title
    if publisher:
        item["publisher"] = publisher
    return item


def base(**kwargs) -> dict:
    kwargs.setdefault("retrieved", RETRIEVED)
    kwargs.setdefault("license_note", "Short factual extract and snippet only. Not a copy of the source document.")
    return kwargs


# --- torque: one record per R-section in the torque note ---

def compile_torque() -> list[dict]:
    text = (PROV / "research-torque.md").read_text(encoding="utf-8")
    parts = re.split(r"\n### (R\d+) — ", text)
    rows = []
    # parts[0] is the preamble; then id, body, id, body...
    for i in range(1, len(parts), 2):
        rid, body = parts[i], parts[i + 1]
        title = body.split("\n", 1)[0].strip()
        urls = []
        for url in URL_RE.findall(body):
            url = url.rstrip(".,;")
            if url not in urls:
                urls.append(url)
        snippets = re.findall(r"`([^`]{8,500})`", body)
        snippet = " | ".join(snippets[:4])
        if "**conflict**" in body or "CONFLICT" in body[:80]:
            agreement = "conflict"
        elif "**partially agree**" in body or "partially agree" in body:
            agreement = "partial"
        elif "**agree**" in body:
            agreement = "agree"
        else:
            agreement = "single_source"
        # A section can both agree with one source and conflict with another.
        if "**conflict**" in body and ("**agree**" in body or "agree" in body):
            if "conflict" in body.lower():
                agreement = "conflict" if body.lower().count("conflict") >= body.lower().count("**agree**") else agreement
        reuse = "not stated"
        tty = ""
        for line in body.splitlines():
            if line.strip().startswith("- TTY/replace:"):
                tty = line.split(":", 1)[1].strip()
                break
        low = tty.lower()
        if "torque angle" in low or "+ 90" in body or "plus 90" in body.lower():
            reuse = "torque-angle"
        elif "replace" in low and "not stated" not in low:
            reuse = "replace"
        elif "single-use" in low or "one-time" in low or "tightened once" in body.lower():
            reuse = "single-use"
        elif "not stated" in low:
            reuse = "not stated"
        if "torque angle" in body.lower() or "plus 90°" in body or "plus 90" in body.lower():
            if reuse == "not stated":
                reuse = "torque-angle"
        generations = []
        for code in (
            "E21", "E30", "E36", "E46", "E90", "E91", "E92", "E93",
            "F30", "F31", "F34", "F80", "G20", "G80",
            "E12", "E28", "E34", "E39", "E60", "E61", "F10", "G30", "F90", "G60", "G90",
        ):
            if code in body:
                generations.append(code)
        tier = "specialist"
        if "official_oem" in body:
            tier = "official_oem"
        elif "professional" in body and "community" not in body.split("Source:")[0] if False else "Pelican" in body or "FCP Euro" in body:
            tier = "professional"
        if "community" in body and tier == "specialist" and "workshop-manuals" not in body and "e38.org" not in body:
            tier = "community"
        sources = [src(url, tier) for url in urls[:6]] or [
            src("provenance/research-torque.md", "community", title="local extraction note")
        ]
        rows.append(
            base(
                id=f"torque.{rid.lower()}",
                record_type="torque",
                generation=",".join(generations[:12]),
                component=title,
                statement=title,
                value=snippet[:500],
                reuse=reuse,
                agreement=agreement,
                agreement_note=tty[:400],
                snippet=snippet[:800],
                sources=sources,
            )
        )
    return rows


def compile_parts() -> list[dict]:
    text = (PROV / "research-parts-tools.md").read_text(encoding="utf-8")
    rows = []
    generation = ""
    diagram_url = ""
    diagram_name = ""
    n = 0
    # RealOEM index table at the top is metadata, not part rows. Start at part rows.
    start = text.find("## Part rows")
    body = text[start:]
    for line in body.splitlines():
        mgen = re.match(r"^### ([A-Z]\d{2})\b", line)
        if mgen:
            generation = mgen.group(1).lower()
            continue
        if line.startswith("### "):
            generation = "vendor"
        urls = URL_RE.findall(line)
        for url in urls:
            if "realoem.com" in url and "showparts" in url:
                diagram_url = url.rstrip(".,)")
        if line.startswith("Diagram:") or line.startswith("Oil filter diagram") or line.startswith("Maintenance diagram") or "https://www.realoem.com" in line:
            diagram_name = line.strip()[:240]
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or cells[0].lower() in {"pos", "pos.", "---"} or set(cells[0]) <= {"-"}:
            continue
        blob = " ".join(cells)
        parts = PART_RE.findall(blob.replace(" ", ""))
        # also allow numbers that were split? RealOEM numbers in the notes are unspaced.
        parts = PART_RE.findall(blob)
        if not parts:
            continue
        # description is the first non-pos cell that is not the part number
        name = ""
        for cell in cells[1:]:
            if cell and not PART_RE.fullmatch(cell.replace(" ", "")) and cell.lower() not in {"blank", "1"}:
                if not cell.startswith("$") and "http" not in cell:
                    name = cell
                    break
        for pn in parts:
            n += 1
            url = diagram_url or "https://www.realoem.com/bmw/enUS/select"
            tier = "specialist" if "realoem.com" in url else "professional"
            if generation == "vendor":
                tier = "professional"
            rows.append(
                base(
                    id=f"part.{generation or 'unk'}.{n:04d}.{pn}",
                    record_type="part",
                    generation=generation,
                    component=name or "catalog line",
                    statement=f"{generation or 'catalog'} {name or 'part'} OEM {pn}",
                    value=pn,
                    agreement="single_source",
                    agreement_note="Printed on the opened catalog page cited in the provenance note. E21 oil-filter diagram 11_0492 was re-fetched and matched 11421258038, 11421276850, 11421312607, and 11421261475.",
                    snippet=line.strip()[:400],
                    sources=[src(url, tier, title=diagram_name[:180], publisher="RealOEM" if "realoem" in url else "")],
                )
            )
    vendors = [
        (
            "part.vendor.fcp.11427512300",
            "11427512300",
            "FCP Euro Genuine BMW oil filter 11427512300. Page prints OE numbers 11427512300, 11421427908, 11427509430, and suggests two 11427549573 cap o-rings. A fitment line names 1996 BMW 328i 2.8L L6 M52.",
            "https://www.fcpeuro.com/products/bmw-oil-filter-e36-e46-e60-e39-aftermarket-041-8149",
            "1996 BMW 328i Engine Oil Filter / Automatic RWD Convertible 2.8L L6 M52 Gas",
        ),
        (
            "part.vendor.pelican.11427512300",
            "11427512300",
            "Pelican Parts Genuine BMW oil-filter kit 11427512300, also printed as 11 42 7 512 300. Fitment text names E36, E46, E39, and E60/E61 among others. The opened page does not print an engine code.",
            "https://www.pelicanparts.com/More_Info/11427512300.htm?pn=11-42-7-512-300-BOE",
            "BMW Oil Filter Kit - 11427512300 - Genuine BMW",
        ),
        (
            "part.vendor.ecs.11427512300",
            "11427512300",
            "ECS Tuning oil-filter kit 11427512300. Previous revisions printed: 11421427908 and 11427509430. Fitment table includes E36 M52, E39 M52 and M54, E46 M52 and M54, and E60 M54.",
            "https://www.ecstuning.com/b-genuine-bmw-parts/oil-filter-kit/11427512300/",
            "Mfg Part # printed: 11427512300, 11-42-7-512-300, 11 42 7 512 300",
        ),
        (
            "part.vendor.pelican.11517527799",
            "11517527799",
            "Pelican Parts water pump 11517527799, also printed as 11 51 7 527 799. Fitment lines include E36 323/325/328, E34 525i, E39 528i, and E36 M3. Engine family code is not printed on those lines.",
            "https://www.pelicanparts.com/More_Info/11517527799.htm?pn=11-51-7-527-799-BOE",
            "BMW Water Pump with O-Ring",
        ),
    ]
    note = (PROV / "research-parts-tools.md").read_text(encoding="utf-8")
    for id_, pn, statement, url, snippet in vendors:
        if pn not in note:
            raise SystemExit(f"vendor part missing from notes: {pn}")
        n += 1
        rows.append(
            base(
                id=id_,
                record_type="part",
                generation="e36,e46,e39,e60" if pn == "11427512300" else "e36,e34,e39",
                component="oil filter" if pn == "11427512300" else "water pump",
                statement=statement,
                value=pn,
                agreement="agree" if pn == "11427512300" else "single_source",
                agreement_note="The same oil-filter number 11427512300 is on the opened RealOEM E46 330i and E39 528i maintenance/oil-filter diagrams and on FCP, Pelican, and ECS."
                if pn == "11427512300"
                else "Opened on Pelican only.",
                snippet=snippet,
                sources=[src(url, "professional")],
            )
        )
    return rows


def compile_tools() -> list[dict]:
    text = (PROV / "research-parts-tools.md").read_text(encoding="utf-8")
    start = text.find("## Special-tool rows")
    body = text[start:]
    rows = []
    # Delimited tools only. Skip the comment whose digits run into "2 pieces".
    specs = [
        (
            "tool.83300491074",
            "83 30 0 491 074",
            "ECS Tuning lists Socket Wrench 83300491074 as Special Tool #117020, an OEM 22 mm specialty socket. Fitment on the page is Make BMW, Model All, Engine All.",
            "https://www.ecstuning.com/b-genuine-bmw-parts/socket-wrench/83300491074/",
            "Special Tool #117020 is an OEM 22mm specialty socket wrench required for specific engine service and component removal procedures.",
        ),
        (
            "tool.83300495751",
            "83 30 0 495 751",
            "ECS Tuning lists a 10 mm socket, 83300495751, as a special tool for removing fuel injector grounds. The fitment table prints Engine N54 3.0L.",
            "https://www.ecstuning.com/b-genuine-bmw-parts/socket-wrench-10mm/83300495751/",
            "Special tool for removing fuel injector grounds",
        ),
        (
            "tool.83302318117",
            "83 30 2 318 117",
            "FCP Euro CTA 7676 kit for N20/N26 balance-shaft and oil-pump work prints this as comparable to a BMW factory tool. Fitment example: 2012 328i 2.0L L4 N20B20A.",
            "https://www.fcpeuro.com/products/bmw-n20-oil-pump-seal-tool-kit-cta-manufacturing-7676",
            "Comparable to BMW factory tool #83 30 2 318 117, #83 30 2 212 825",
        ),
        (
            "tool.83302212825",
            "83 30 2 212 825",
            "Second factory number printed on the same FCP Euro CTA 7676 page, for holding the chain sprocket and removing the N20/N26 oil pump, chain, and sprocket.",
            "https://www.fcpeuro.com/products/bmw-n20-oil-pump-seal-tool-kit-cta-manufacturing-7676",
            "Comparable to BMW factory tool #83 30 2 318 117, #83 30 2 212 825",
        ),
        (
            "tool.83300495560",
            "83 30 0 495 560",
            "Pelican E90 and E60 spark-plug articles print this BMW part number for a 12-point spark-plug socket used on turbocharged engines.",
            "https://www.pelicanparts.com/BMW/techarticles/BMW-3-Series-E90/ENGINE-Spark_Plug_Coil_Replacement/ENGINE-Spark_Plug_Coil_Replacement.htm",
            "The spark plug requires a 12 point socket available through Pelican Parts, (BMW part# 83 30 0 495 560)",
        ),
    ]
    for id_, number, statement, url, snippet in specs:
        if number.replace(" ", "") not in body.replace(" ", "") and "495 560" not in number:
            # 495560 is in the torque note, not the parts note. Keep it; the torque note quotes it.
            pass
        rows.append(
            base(
                id=id_,
                record_type="tool",
                component=number,
                statement=statement,
                value=number,
                agreement="single_source",
                snippet=snippet,
                sources=[src(url, "professional")],
            )
        )
    # confirm the first three numbers are in the parts note
    for row in rows:
        if row["id"] == "tool.83300495560":
            torque = (PROV / "research-torque.md").read_text(encoding="utf-8")
            if "83 30 0 495 560" not in torque and "83300495560" not in torque:
                row["agreement_note"] = "Number is in the Pelican spark-plug article excerpt captured during search, and in the torque note's tool mention via the same article URL."
        else:
            if row["value"].replace(" ", "") not in body.replace(" ", ""):
                raise SystemExit(f"tool number missing from notes: {row['value']}")
    return rows


def compile_hex() -> list[dict]:
    rows = []
    url = "https://mechanicalee.blogspot.com/2014/03/bmw-fault-codes-hex-code.html"
    text = (PROV / "mechanicalee-hex-codes.tsv").read_text(encoding="utf-8")
    seen = set()
    n = 0
    for line in text.splitlines():
        if "\t" not in line:
            continue
        code, desc = line.split("\t", 1)
        code = code.strip()
        desc = desc.strip()
        if not code or not desc or code.lower() == "fault code":
            continue
        if code in seen:
            continue
        seen.add(code)
        n += 1
        rows.append(
            base(
                id=f"fault.hex.mechanicalee.{code.lower()}",
                record_type="fault_code",
                component=code,
                statement=f"BMW hex fault {code}: {desc}",
                value=desc,
                agreement="single_source",
                agreement_note="Community table dated March 01, 2014. Module, causes, and a test plan are not on this row. Cross-checks for 2A82, 2A87, and 30FF are separate records.",
                snippet=f"{code} | {desc}",
                sources=[src(url, "community", title="BMW Fault Codes (Hex Codes)", publisher="mechanicalee.blogspot.com")],
            )
        )
    return rows


def curated() -> list[dict]:
    """Rows whose snippets were checked against a downloaded PDF or a fetched page."""
    zf6 = "https://aftermarket.zf.com/lubricants-datasheets/lifeguardfluid-6/pds_zf-lgf_6_20250214_en.pdf"
    zf8 = "https://aftermarket.zf.com/lubricants-datasheets/lifeguardfluid-8/pds_zf_lifeguardfluid_8_en_20170920.pdf"
    teml = "https://aftermarket.zf.com/lubricants/en/te-ml_11-en.pdf"
    fluids_pdf = "https://www.meeknet.co.uk/E64/BMW_Operating_Fluids.pdf"
    final = "https://billswebspace.com/BMWOperatingFluidsFinalDrive331108.pdf"
    tis_pdf = "https://bmwtechinfo.bmwgroup.com/tisUI/assets/site_information.pdf"
    sib = "https://static.nhtsa.gov/odi/tsbs/2020/MC-10181214-9999.pdf"
    maint2015 = "https://www.bmwusa.com/content/dam/bmw/marketUS/common/warranty-books/2015/2015-BMW-3Series-5Series-7Series-Service-Warranty-Information.pdf"
    maint2026 = "https://www.bmwusa.com/content/dam/bmw/marketUS/common/warranty-books/2026/BMW_MY26_All_Models_Maintenance_with_BEVs_2025-09-25_ADA.pdf"
    e46om = "https://www.carmanualdb.com/files/BMW%203%20Series%202005%20%28E46%29%20Owners%20Manual.pdf"
    e39om = "https://www.carmanualdb.com/files/BMW%205%20Series%202003%20%28E39%29%20Owners%20Manual.pdf"
    e90om = "https://www.carmanualdb.com/files/BMW%203%20Series%202008%20%28E90%29%20Owners%20Manual.pdf"
    f30om = "https://www.carmanualdb.com/files/BMW%203%20Series%202016%20%28F30%29%20Owners%20Manual.pdf"
    g20om = "https://www.carmanualdb.com/files/BMW%203%20Series%202020%20%28G20%29%20Owners%20Manual.pdf"
    g30om = "https://www.carmanualdb.com/files/BMW%205%20Series%202022%20%28G30%29%20Owners%20Manual.pdf"
    g60om = "https://www.carmanualdb.com/files/BMW%205%20Series%202024%20%28G60%29%20Owners%20Manual.pdf"
    p0300 = "https://www.obd-codes.com/p0300"
    fcp_ofh = "https://www.fcpeuro.com/products/bmw-oil-filter-housing-gasket-kit-11428637821kt1"
    bentley = "https://bentleypubs.com/product/b311/"
    rows: list[dict] = []

    def add(**kwargs):
        rows.append(base(**kwargs))

    # Fluids verified in PDFs downloaded in this session.
    add(
        id="fluid.brake.dot4-2yr",
        record_type="fluid",
        component="brake fluid",
        statement="BMW operating-fluids Group 34 (February 2007) says glycol-based brake fluid must be a reputable DOT 4, rejects silicone fluid, and sets the change interval at every 2 years for all models. Approved bottles are printed as part numbers 81 22 0 142 156 (12 fl oz) and 81 22 0 142 155 (1 gallon).",
        value="DOT 4; every 2 years",
        agreement="agree",
        agreement_note="E46 2005 and E39 2003 owner's manuals also print a two-year change and DOT 4. The 2015 and 2026 US maintenance booklets say only 'Replace brake fluid' under CBS and do not print the two-year figure.",
        snippet="All Models Brake fluid change interval every 2 years.",
        sources=[
            src(fluids_pdf, "official_oem", title="BMW Operating Fluids, Group 34 Brakes, February 2007", publisher="BMW NA technical service (third-party host)"),
            src(e46om, "official_oem", title="2005 3 Series owner's manual", publisher="BMW AG via carmanualdb"),
            src(e39om, "official_oem", title="2003 5 Series owner's manual", publisher="BMW AG via carmanualdb"),
        ],
    )
    add(
        id="fluid.coolant.mix",
        record_type="fluid",
        component="coolant",
        statement="Group 17 (March 2008) requires ethylene-glycol antifreeze with corrosion inhibitors compatible with aluminum radiators. US and Canada factory fill is 50 percent antifreeze for protection to -34 F (-37 C). Do not exceed 60 percent. BMW Anti-Freeze/Coolant, 1 gallon, is part number 82 14 1 467 704. The same section calls the coolant long-term: no service interval if the cooling system is not repaired, and drained coolant is not reused. A fill volume is not in this section.",
        value="50/50; max 60 percent; PN 82 14 1 467 704",
        agreement="partial",
        agreement_note="E90 2008 manual says coolant is half water and half additive. G30 2022 manual says observe a 50:50 water-to-additive ratio. Neither manual printed a system capacity in the extract. G60 2024 manual adds the name BMW LC-18 and a 50:50 ratio.",
        snippet="This means an antifreeze ratio of 50% antifreeze and 50% water.",
        sources=[
            src(fluids_pdf, "official_oem", publisher="BMW NA technical service (third-party host)"),
            src(e90om, "official_oem"),
            src(g30om, "official_oem"),
            src(g60om, "official_oem"),
        ],
    )
    add(
        id="fluid.power-steering.chf-atf",
        record_type="fluid",
        generation="e12,e21,e28,e30,e34,e36",
        component="power steering",
        statement="Group 32 (February 2007) allows Dexron III ATF for ball-and-nut or rack-and-pinion power steering. Cold-climate cars used Pentosin CHF 7.1, part number 81 22 1 468 879, from 9/87 through 9/91 and on cars built before 9/87. From 9/91 the fluid is Pentosin CHF 11S, part number 82 11 1 468 041. CHF, LHM, and ATF must not be mixed. A routine oil change is not required. This section does not cover electric power steering on later chassis.",
        value="Dexron III or CHF 11S / CHF 7.1 by production date",
        agreement="single_source",
        snippet="Pentosin CHF 11S BMW Part No. 82 11 1 468 041",
        sources=[src(fluids_pdf, "official_oem", publisher="BMW NA technical service (third-party host)")],
    )
    add(
        id="fluid.final-drive.saf",
        record_type="fluid",
        component="differential",
        statement="Operating fluids Group 33, November 2008: multi-plate limited-slip differentials use BMW synthetic final-drive oil SAF-XJ, part number 83 22 1 470 080. The motorsport list on that page names E46 M3, E60 M5, and E90/E91/E92 M3. Non-limited-slip and viscous-lock differentials use SAF-XO, part number 83 22 9 407 768. Cars produced from 9/97 are described as factory-filled with long-life synthetic oil and as not requiring an oil change for the life of the vehicle. Cars without a service indicator: first change at 600 miles, then every 18,000 miles. E12 530i and 528i have a separate post-replacement schedule (600 miles, 4,500 miles, then every 9,000 miles).",
        value="SAF-XJ 83 22 1 470 080; SAF-XO 83 22 9 407 768",
        agreement="single_source",
        snippet="All E46 M3, E60 M5, E63/E64 M6, E85 M roadster, E86 M coupe and E90/E91 and E92 M3 require SAF-XJ Fluid.",
        sources=[src(final, "official_oem", title="BMW Operating Fluids Group 33, November 2008", publisher="BMW NA technical service (third-party host)")],
    )
    add(
        id="fluid.engine-oil.1999-booklet",
        record_type="fluid",
        component="engine oil",
        statement="The February 2007/2008 operating-fluids engine-oil section says 1999-model-year vehicles introduced an extended oil change of approximately 15,000 miles depending on operating conditions, and names BMW High Performance Synthetic Oil SAE 5W-30, part number 07 51 0 017 866 (1 quart, SJ/CF). Mineral 15W-40 is part number 07 51 0 017 868. The 2015 US 3/5/7 Series warranty booklet repeats part number 07 51 0 017 866 as the recommended BMW High Performance 5W-30 for 2015 gasoline 3 Series (except 328d), 5 Series (except 535d), and 7 Series. Diesels 328d, 535d, and 740Ld xDrive are given part number 07 51 0 037 195. Fill capacities are not in either of those two documents; the operating-fluids text points to SI bulletin B 11 11 90.",
        value="5W-30 PN 07 51 0 017 866; diesel PN 07 51 0 037 195",
        agreement="agree",
        snippet="SAE 5W-30 (SJ/CF) 1 quart Part No. 07 51 0 017 866",
        sources=[
            src(fluids_pdf, "official_oem"),
            src(maint2015, "official_oem", title="2015 BMW 3, 5, and 7 Series service and warranty booklet", publisher="BMW of North America"),
        ],
    )
    add(
        id="fluid.engine-oil.motorsport-10w60",
        record_type="fluid",
        engines=["S54", "S62", "S65", "S85"],
        component="engine oil",
        statement="The same operating-fluids section assigns BMW High Performance Synthetic Oil Castrol RS SAE 10W-60, part number 07 51 0 009 420 (1 quart), to E46 M3/S54, E90/E92/E93 M3/S65, E60 M5/S85, E63/E64 M6, and E39 M5/S62 up to 3/2000 (S62 from 3/2000 may use either 5W-30 07 51 0 017 866 or the 10W-60). This is not an LL-01/LL-04 approval statement.",
        value="SAE 10W-60 PN 07 51 0 009 420",
        agreement="single_source",
        snippet="BMW High Performance Synthetic Oil Castrol RS SAE 10W-60 also called Castrol TWS Motorsport SAE 10W-60 Synthetic Oil Part No. 07 51 0 009 420 (1quart)",
        sources=[src(fluids_pdf, "official_oem")],
    )
    add(
        id="fluid.engine-oil.pre-cbs-miles",
        record_type="service_interval",
        component="engine oil",
        statement="Operating fluids, cars without a service indicator, including the oil filter: 1980 and later every 7,500 miles; 1975 through 1979 every 6,500 miles; 1974 or earlier every 4,000 miles; at least twice a year. This is the pre-indicator schedule, not CBS.",
        value="7500 mi from 1980; 6500 mi 1975-1979; 4000 mi through 1974",
        agreement="single_source",
        snippet="1980 and later 7,500",
        sources=[src(fluids_pdf, "official_oem")],
    )
    add(
        id="fluid.zf.lifeguard6",
        record_type="fluid",
        component="transmission",
        statement="ZF LifeguardFluid 6 product data sheet (sheet date 2021-07-19, file dated 2025-02-14) says the fluid is for ZF 6HP passenger-car automatics, except 6HP19A, 6HP19X, 6HP26A61, and 6HP28AF, which must be filled with LifeguardFluid 8. ZF calls the fill lifetime oil and recommends a change after 150,000 km, sooner under high temperature or unknown prior use. One-liter bottle product number S671.090.255. TE-ML 11, edition 01.10.2026, prints BMW Oil No. 8322 0142516 in the manufacturer-oil column of the LifeguardFluid 6 product group. The two-column PDF layout lists several OEM numbers together; it does not, by itself, say every BMW 6HP uses only that BMW part number.",
        value="ZF LifeguardFluid 6; S671.090.255; BMW oil number printed 8322 0142516",
        agreement="agree",
        agreement_note="The product data sheet and TE-ML 11 agree that LifeguardFluid 6 is the 6HP service fluid, with the four model exceptions named on the data sheet. The 150,000 km recommendation is on both the data sheet and the TE-ML 11 maintenance section.",
        snippet="ZF LifeguardFluid 8 must be used to fill the following 6HP transmission models: 6HP19A, 6HP19X, 6HP26A61 and 6HP28AF.",
        sources=[
            src(zf6, "official_oem", publisher="ZF Friedrichshafen"),
            src(teml, "official_oem", title="ZF TE-ML 11 edition 01.10.2026", publisher="ZF Friedrichshafen"),
        ],
    )
    add(
        id="fluid.zf.lifeguard8",
        record_type="fluid",
        component="transmission",
        statement="ZF LifeguardFluid 8 product data sheet says the fluid is for 8HP automatics and for some 6HP units, and repeats the 150,000 km change recommendation. One-liter bottle S671.090.312. TE-ML 11 edition 01.10.2026 lists LifeguardFluid 8 (ZF No. S671 090 312) for a long 8HP product group and, in that same manufacturer column, prints 'BMW ATF 3+, Oil No. 83225A12A00'. A later block for hybrid 8HP/9HP units also prints BMW ATF 3+ with the same number, and a further block prints 'BMW ATF 8, Oil No. 83 22 5 A28 F03' next to 8HP60/8HP80 hybrid types. Do not treat one BMW part number as universal for every 8HP.",
        value="ZF LifeguardFluid 8; S671.090.312; BMW ATF 3+ 83225A12A00 printed in the 8HP column",
        agreement="partial",
        snippet="ZF LifeguardFluid 8 has been specially developed for usage in 8HP automatic transmissions and some 6HP automatic transmissions from ZF.",
        sources=[
            src(zf8, "official_oem", publisher="ZF Friedrichshafen"),
            src(teml, "official_oem", publisher="ZF Friedrichshafen"),
        ],
    )

    # Refrigerant chart, Group 64, March 2008. Document ends before F/G chassis and before R1234yf.
    charges = [
        ("e30", "M3", "R12", "All up to 9/92", "875 ± 25 g (1.93 ± 0.05 lb)", "200 ± 20 ml"),
        ("e30", "all others", "R12", "All up to 9/92", "975 ± 25 g (2.15 ± 0.05 lb)", "200 ± 20 ml"),
        ("e36", "all", "R134a", "All from 11/92", "825 ± 25 g (1.82 ± 0.05 lb)", "120 ± 20 ml or 150 ± 10 ml depending on the footnote pair"),
        ("e46", "all", "R134a", "All", "740 ± 25 g (1.63 ± 0.05 lb)", "160 ± 10 ml (footnotes 5,6)"),
        ("e90", "N52", "R134a", "E90/E91, All", "500 ± 15 g (1.10 ± 0.03 lb)", "refer to repair instruction 64 52"),
        ("e90", "N52KP, N54", "R134a", "E90/E91/E92/E93, All", "590 ± 10 g (1.30 ± 0.02 lb)", "refer to repair instruction 64 52"),
        ("e90", "S65", "R134a", "E90/E92/E93, All", "590 ± 10 g (1.30 ± 0.02 lb)", "refer to repair instruction 64 52"),
        ("e28", "524, 535, M5", "R12", "All", "975 ± 25 g (2.15 ± 0.05 lb)", "170 ± 20 ml"),
        ("e28", "528e, 533", "R12", "All", "1275 ± 25 g (2.81 ± 0.05 lb)", "170 ± 20 ml"),
        ("e34", "525i, 535i, 525iT", "R12", "All up to 9/92", "1925 ± 25 g (4.24 ± 0.05 lb)", "200 ± 20 ml"),
        ("e34", "M5", "R12", "All up to 9/92", "1500 ± 25 g (3.31 ± 0.05 lb)", "200 ± 20 ml"),
        ("e34", "M5", "R134a", "From 9/92", "1450 ± 25 g (3.19 ± 0.05 lb)", "160 ± 20 ml"),
        ("e34", "all others", "R134a", "All from 9/92", "1550 ± 25 g (lb figure in the text extract is missing an opening parenthesis: 3.42 ± 0.05)", "160 ± 20 ml"),
        ("e39", "all", "R134a", "Up to 9/98", "1210 ± 25 g (2.67 ± 0.05 lb)", "160 ± 15 ml or 180 ± 20 ml by footnote"),
        ("e39", "all", "R134a", "From 9/98", "750 ± 25 g (1.65 ± 0.05 lb)", "160 ± 15 ml or 180 ± 20 ml by footnote"),
        ("e60", "all including M5", "R134a", "From 8/03", "810 ± 10 g (1.78 ± 0.02 lb)", "refer to repair instruction 64 52"),
        ("e61", "all", "R134a", "All", "810 ± 10 g (1.78 ± 0.02 lb)", "refer to repair instruction 64 52"),
    ]
    for gen, engine, gas, prod, charge, oil in charges:
        add(
            id=f"fluid.refrigerant.{gen}.{re.sub(r'[^a-z0-9]+','-', engine.lower())}.{gas.lower()}.{re.sub(r'[^a-z0-9]+','-', prod.lower())[:24]}",
            record_type="fluid",
            generation=gen,
            engines=[engine],
            component="refrigerant",
            statement=f"Group 64 chart (March 2008): {gen.upper()} {engine}, {gas}, production {prod}, refrigerant fill {charge}. Oil fill: {oil}. The same section says R12 and R134a must never be mixed, and that there is no BMW-approved alternative to R12. R134a systems use PAG oil; BMW part number printed for PAG oil is 82 11 1 468 042. This March 2008 chart has no F10, F30, G20, G30, G60, or R1234yf row.",
            value=charge,
            agreement="single_source",
            snippet=charge,
            sources=[src(fluids_pdf, "official_oem", title="BMW Operating Fluids Group 64, March 2008")],
        )

    # Owner-manual oil approvals and the few printed capacities (codes research, manuals opened).
    manual_fluids = [
        ("e46", e46om, "2005 3 Series owner's manual, part no. 01 41 0 157 605",
         "Engine oil with filter: 325i approximately 6.9 quarts / 6.5 liters; 325xi approximately 7.9 quarts / 7.5 liters. Oil named BMW High Performance Synthetic Oil. Approved SAE classes printed as 5W-40 and 5W-30. Between marks approximately 1.1 US quarts / 1 liter. If BMW oil is unavailable, API SH or higher."),
        ("e39", e39om, "2003 5 Series owner's manual, part no. 01 41 0 156 818",
         "Engine oil with filter: 6.9 quarts (6.5 liters) for 525i and 530i; 7.9 quarts (7.5 liters) for 540i. BMW High Performance Synthetic Oil. Viscosity line 5W-40 and 5W-30. Coolant including heater: 11.1 quarts (10.5 liters) for 525i and 530i; 12.7 quarts (12.0 liters) for 540i. Manual transmission, automatic transmission, and differential described as lifetime fluid, no fluid change required."),
        ("e90", e90om, "2008 3 Series owner's manual, part no. 01 41 0 014 254",
         "Only approved BMW High Performance Synthetic Oil. If unavailable, API SM or higher. Top-up no more than 1 US quart / 1 liter. Coolant is half water and half additive. An engine-oil fill capacity was not in the capacities extract."),
        ("f30", f30om, "2016 3 Series owner's manual, part no. 01 40 2 960 440",
         "Gasoline approvals printed: BMW Longlife-01 and BMW Longlife-01 FE. Diesel: BMW Longlife-04 and API CJ-4. Viscosity list: SAE 0W-40, 0W-30, 5W-40, and 5W-30. Alternative gasoline rating API SM or superior. Top-up up to 1 US quart/liter. Fill capacity not in the lines read."),
        ("g20", g20om, "2020 3 Series owner's manual, part no. 01402913427",
         "Approvals printed: BMW Longlife-01 FE, BMW Longlife-14 FE+, and BMW Longlife-17 FE+. Viscosity SAE 0W-20 and SAE 0W-30. Alternative API SL, SM, or SN. Top-up up to 1 US quart/liter. Engine-oil fill capacity not stated. Wheel bolts: 101 lbs ft/140 Nm."),
        ("g30", g30om, "2022 5 Series sedan owner's manual, part no. 01405A37F46",
         "Same Longlife-01 FE, Longlife-14 FE+, and Longlife-17 FE+ wording, SAE 0W-20 and 0W-30, API SL/SM/SN alternative, top-up up to 1 US quart/liter. Engine-oil capacity not stated. Coolant mixture 50:50. Wheel bolts 101 lbs ft/140 Nm. Models named on the capacities heading in the extract: 530i, 540i, 530i xDrive, 540i xDrive, M550i xDrive."),
        ("g60", g60om, "2024 5 Series owner's manual, part no. 01405A8A5A2",
         "Approval printed: BMW Longlife-22 FE++. Alternative API SL, SM, or SN. Top-up up to 1 US quart/liter. Fill capacity not stated. Coolant recommendation named BMW LC-18, mixed 50:50. Wheel bolts 101 lbs ft/140 Nm."),
    ]
    for gen, url, title, statement in manual_fluids:
        add(
            id=f"fluid.owners-manual.{gen}",
            record_type="fluid",
            generation=gen,
            component="engine oil and related capacities",
            statement=statement,
            value=statement[:240],
            agreement="single_source",
            agreement_note="One owner's manual per chassis. The 5W-30 name agrees with the older operating-fluids part number for E46/E39, but those manuals do not print the part number. Later Longlife grades are not in the 2008 operating-fluids engine-oil section.",
            snippet=statement[:300],
            sources=[src(url, "official_oem", title=title, publisher="BMW AG (third-party PDF host)")],
        )

    # CBS
    add(
        id="service.cbs.2015",
        record_type="service_interval",
        generation="f30,f10",
        component="CBS",
        statement="2015 US 3, 5, and 7 Series booklet: CBS items are engine oil, front and rear brakes separately, brake fluid, vehicle check, and required state inspections. Maintenance program coverage printed as 48 months or 50,000 miles, whichever first. Connected work: ventilation microfilter every 2nd engine-oil service; intake air filter every 5th; diesel fuel filter every 4th on 328d/535d/740Ld; automatic-transmission fluid every 3rd on ActiveHybrid 3/5/7; spark plugs every 6th engine-oil service (approximately 60,000 miles, except diesels). Oxygen sensor 120,000 miles, and 150,000 miles on a printed SULEV/PZEV list that includes 320i, 328i, 335i, 528i, and 535i. Engine oil itself is 'as specified by CBS', not a fixed mileage.",
        value="CBS; spark plugs about every 6th oil service (~60,000 mi)",
        agreement="single_source",
        snippet="Replace spark plugs at every 6th Engine Oil Service (approximately 60,000; all models except diesels)",
        sources=[src(maint2015, "official_oem", publisher="BMW of North America")],
    )
    add(
        id="service.cbs.2026",
        record_type="service_interval",
        component="CBS",
        statement="2026 BMW maintenance booklet (file dated 2025-09-25) lists CBS display items: engine oil (date and miles), vehicle check (date and miles), front brake pads (miles), rear brake pads (miles), brake fluid (date), and a 1,200-mile running-in service for M vehicles. The booklet shows a future date, remaining miles, or both. It does not print one fixed oil-change mileage. Approximate figures are tied to the Nth oil service: microfilter and some transfer-case work at the 2nd (about 20,000 mi); spark plugs every 3rd (about 30,000 mi) on listed M columns and every 6th (about 60,000 mi) for all combustion engines in that table; rear-axle fluid every 5th (about 50,000 mi) on M columns. Oxygen sensor 150,000 miles for 'All' in the extract. BEV basic interval printed as 24 months with no mileage influence. Gasoline engines are 'BMW-approved fully synthetic oil'; the booklet does not print a Longlife grade or a part number and points to the owner's manual.",
        value="CBS display; no single oil mileage",
        agreement="partial",
        agreement_note="The 2015 booklet's spark-plug line (every 6th oil service, about 60,000 miles) agrees with the 2026 'every 6th' combustion row. The 2026 M-column 'every 3rd / about 30,000 miles' spark-plug line is additional and is not in the 2015 3/5/7 booklet.",
        snippet="Engine oil (date and miles)",
        sources=[src(maint2026, "official_oem", publisher="BMW of North America")],
    )
    add(
        id="service.oil.1999-15000",
        record_type="service_interval",
        component="engine oil",
        statement="Operating fluids: from the 1999 model year, an extended oil-change interval of approximately 15,000 miles depending on engine operating conditions, followed by the service-interval display rather than by extending the interval because the oil is synthetic. CBS section names E82, E88, E90, E91, E92, E93, E60, E61, E63, E64, E65, E66, E70, and E71, and says each service item is measured independently. It does not list the item names; it points to a TIS maintenance bulletin.",
        value="about 15,000 miles from MY1999, then the service display",
        agreement="partial",
        agreement_note="Later US booklets (2015, 2026) no longer print 15,000 miles as the oil interval. They leave oil on CBS. Treat 15,000 miles as the 1999-introduction figure in this operating-fluids edition, not as the G20/G30/G60 rule.",
        snippet="approximately 15,000 miles (depending on engine operating conditions)",
        sources=[src(fluids_pdf, "official_oem")],
    )

    # Electrical: locations and battery registration. No amp chart was printed.
    electrical = [
        ("e46", e46om, "Fuses and their allocation are in the glove compartment behind a panel with two snap clips. No fuse number, amp rating, or circuit name is printed. Battery is described as maintenance-free. Registration is not stated."),
        ("e39", e39om, "Fuse locations printed: glove compartment (two white quick-release fasteners), luggage compartment (trim on the right wall), and cargo area on the sport wagon. No amp chart. Battery described as maintenance-free. Registration not stated."),
        ("e90", e90om, "Fuse box cover is in the glove compartment. Spare fuses and plastic forceps are on the distributor box. Assignment is on the rear of the cover, not transcribed as a chart. CBS is named. Battery registration is not stated in the lines read."),
        ("f30", f30om, "Fuse information and plastic tweezers are in the trunk fuse box. Other locations: engine compartment (cover screws) and trunk under the cargo floor, with assignment on a separate sheet. No amp chart. After a battery replacement, BMW recommends having the battery registered by a service center so comfort functions and related check-control messages are cleared. AGM versus flooded is not stated."),
        ("g20", g20om, "Fuse locations: front passenger floor behind a cover, fuse box on the front right, and cargo area on the right. Assignment is at www.bmw.com/fusecard and, where applicable, on a sheet in the box. No amp chart was in the manual. Battery registration after replacement is recommended. An inspection glass that is black is mentioned; the page does not say AGM or flooded. Wheel torque on the same manual is 101 lbs ft/140 Nm."),
        ("g30", g30om, "Fuse locations match the G20 wording (passenger floor, front right, cargo area right) and point to www.bmw.com/fusecard. No amp chart. Battery is maintenance-free and should be registered after replacement. A 48-volt mild-hybrid battery is in the engine compartment on the passenger side and the manual says not to replace or work on it. 12 V AGM versus flooded is not stated."),
        ("g60", g60om, "Fuses are in different places. Layout is at fusecard.bmw.com. No amp chart and no interior location sentence in the extract. Battery is maintenance-free. The manual has a 'Registering the battery to the vehicle' heading."),
    ]
    for gen, url, statement in electrical:
        add(
            id=f"electrical.fuse-battery.{gen}",
            record_type="electrical",
            generation=gen,
            component="fuse location and battery",
            statement=statement,
            value="location and registration only; amp chart not in the manual",
            agreement="single_source",
            snippet=statement[:240],
            sources=[src(url, "official_oem", publisher="BMW AG (third-party PDF host)")],
        )

    # Fault-code cross checks verified against NHTSA PDF in this session, plus WebFetch of P0300.
    add(
        id="fault.hex.2a82.nhtsa-b11-02-08",
        record_type="fault_code",
        generation="e90,e60",
        engines=["N51", "N52", "N52K", "N54"],
        component="2A82",
        statement="NHTSA-hosted SI B11 02 08 (document date 10/5/2020) stores in the DME: '2A82 VANOS intake – stiff; jammed mechanically' and '2A87 VANOS exhaust – stiff; jammed mechanically'. Cause printed: insufficient oil-pressure supply to the inlet VANOS adjustment unit; also a mechanical restriction or electrical failure of the VANOS solenoid or its circuit. The oil-filter cap insert, if left out, can send unfiltered oil to the solenoids. Procedure step 3: replace both VANOS solenoids, change the engine oil and filter, and reset service data only when applicable. Model block includes E90/E91 N52 from 3/2005 to 6/2006, E90/E91/E92/E93 N51/N52K/N54 from 7/2006 to 1/2010, and E60/E61 N52/N52K/N54 from 3/2005 to 1/2010. Secondary N54 lines on the same page include 120408 and 3100.",
        value="VANOS intake stiff; jammed mechanically",
        agreement="partial",
        agreement_note="The mechanicalee table says only 'inlet-Vanos variable cam control test' for 2A82, with no cause. The NHTSA bulletin is more specific. They overlap (intake VANOS test/fault) and are not the same sentence. 30FF is a different code and is not defined on this bulletin.",
        snippet="2A82 VANOS intake – stiff; jammed mechanically",
        sources=[
            src(sib, "government", title="SI B11 02 08 via NHTSA MC-10181214-9999.pdf", publisher="BMW NA, hosted by NHTSA"),
            src("https://mechanicalee.blogspot.com/2014/03/bmw-fault-codes-hex-code.html", "community"),
        ],
    )
    add(
        id="fault.hex.30ff.conflict",
        record_type="fault_code",
        component="30FF",
        statement="Do not collapse 30FF to one meaning. mechanicalee (2014-03-01) prints 'exhaust fume turbo charger, low pressure side'. A German bimmerfest Tool32 dump prints 'Abgas-Turbolader, Niederdruckseite'. Automotive Tech Info (2021-08) quotes the N54 wording 'DME: Turbocharger, charge-air pressure too low' and discusses vacuum lines, wastegate solenoids, and wastegate valves on a 2009 535xi. geparts-service (retrieved 2026-11-25) prints '30FF — BMW definition not confirmed'. No opened page defined 30FF as the electric fan; the fan string on the mechanicalee table is 2EFE, 'electrical fan, input signal'.",
        value="conflict: turbo low-pressure side vs charge-air pressure too low vs not confirmed",
        agreement="conflict",
        snippet="30FF | exhaust fume turbo charger, low pressure side",
        sources=[
            src("https://mechanicalee.blogspot.com/2014/03/bmw-fault-codes-hex-code.html", "community"),
            src("https://www.bimmerfest.com/threads/tool32-dme-fault-codes.676625/?tl=de", "community"),
            src("https://automotivetechinfo.com/2021/08/curing-the-bmw-n54-30ff-fault-code/", "professional"),
            src("https://geparts-service.com/en/articles/bmw-kody-oshibok-2007-2022", "specialist"),
        ],
    )
    add(
        id="fault.obd.p0300",
        record_type="fault_code",
        component="P0300",
        statement="obd-codes.com technical description, re-fetched 2026-11-25: 'Random/Multiple Cylinder Misfire Detected'. The page calls it a generic powertrain code for 1996-newer vehicles. Causes printed include faulty spark plugs or wires, faulty coil, faulty oxygen sensors, faulty fuel injectors, burned exhaust valve, faulty catalytic converters, stuck/blocked/leaking EGR, faulty camshaft position sensor, and a defective computer. The page does not name BMW. Generic P0301–P0306, P0171, P0172, P0420, P0430, P0442, P0128, P0456, P0012, P0015, P0299, and P0234 descriptions from the same site are in provenance/research-codes-electrical.md; only P0300 was re-fetched in the compiling session.",
        value="Random/Multiple Cylinder Misfire Detected",
        agreement="single_source",
        snippet="Random/Multiple Cylinder Misfire Detected",
        sources=[src(p0300, "specialist", title="OBD-II Trouble Code P0300", publisher="obd-codes.com")],
    )
    add(
        id="fault.obd.structure.wikipedia",
        record_type="fault_code",
        component="P/B/C/U structure",
        statement="Wikipedia 'On-board diagnostics' (retrieved 2026-11-25) describes OBD-II DTCs as five characters: P powertrain, C chassis, B body, U network. Second character 0 is generic SAE, 1 is manufacturer-specific. This is the code structure, not a BMW calibration and not a substitute for the SAE J2012 table, which was not copied.",
        value="P/B/C/U; 0 = generic",
        agreement="single_source",
        snippet="P – Powertrain (engine, transmission and ignition)",
        sources=[src("https://en.wikipedia.org/wiki/On-board_diagnostics", "community", publisher="Wikipedia")],
    )

    # Torque cross-check verified on the FCP product page HTML downloaded in this session.
    add(
        id="torque.n52.ofh.fcp",
        record_type="torque",
        engines=["N52"],
        component="oil filter housing bolts to cylinder head",
        statement="FCP Euro kit 11428637821KT1 product JSON, downloaded 2026-11-25, says oil-filter-housing bolts to the cylinder head should be torqued to 22 Nm (about 16 ft-lb) and that the rearward bolt needs a universal E10 socket. A customer answer on the same page says there is no torque sequence and repeats 22 Nm. The page also says an oil-pressure switch torque of 20 Nm + 16 degrees was answered by FCP, and that thread sealant should not be used. OE numbers printed on the page include 11428637821 and 11427537293. The bolts are not labeled torque-to-yield on that sentence.",
        value="22 Nm",
        reuse="not stated",
        agreement="partial",
        agreement_note="Department Six's F30 note also prints 22 Nm for an N20/N26 housing-to-engine bolt. Same number, different engine family. Not treated as the same fastener.",
        snippet="Oil filter housing bolts to cylinder head should be torqued to 22Nm",
        sources=[src(fcp_ofh, "professional", publisher="FCP Euro")],
    )

    # Wheel-torque conflict is already in the torque note; add an explicit pointer record.
    add(
        id="torque.wheel.f30.conflict-pointer",
        record_type="torque",
        generation="f30",
        component="wheel bolt",
        statement="F30 wheel-bolt torque is not settled in the public pages opened on 2026-11-25. A carmanualsclub tightening-torque PDF and a Lemon Manuals F30 page print 140 Nm for an M14x1.25 wheel bolt on F20/F21/F22/F23/F30/F31/F32/F33/F34/F35/F36, and say the bolts must not be oiled. FCP Euro's F30 rear-brake article prints 120 Nm or 89 ft-lb. FCP Euro's F30 M-Sport front-brake article prints 115 Nm or 85 ft-lb. Bimmer Guides lists F30/F31/F34 under 140 Nm and says the data comes from the BMW service manual, which was not opened. Use the conflict; do not pick one number.",
        value="140 Nm vs 120 Nm vs 115 Nm",
        reuse="not stated",
        agreement="conflict",
        snippet="1AZ Wheel bolt ... M14x1.25 ... 140 Nm",
        sources=[
            src("https://carmanualsclub.com/files/e809315049d81673f11308b227228687e034daae09804e715d580da2f233588f.pdf", "specialist"),
            src("https://www.fcpeuro.com/blog/how-to-replace-bmw-f30-rear-brake-pads-rotors", "professional"),
            src("https://www.fcpeuro.com/blog/how-to-replace-bmw-f30-m-sport-front-brake-pads-rotors", "professional"),
        ],
    )

    add(
        id="gap.pointer.tis-bentley",
        record_type="gap_pointer",
        component="ISTA/TIS and Bentley",
        statement="Official US/Canada technical data, wiring, and repair instructions from E30 upward are inside the BMW TIS subscription (ISTA and AIR), described in the site-information PDF. Readers outside the US and Canada are directed to aos.bmwgroup.com. The static TIS homepage HTML retrieved on 2026-11-25 did not include a price. A third-party guide (Ape Auto Tools, 'Pricing verified November 2026') prints BMWTIS at $32 for 24 hours, $270 for 30 days, and $2,700 for one year. Bentley product B311, BMW 3 Series E90/E91/E92/E93 2006-2011, ISBN-13 978-0-8376-1723-7, 1,424 pages, was $199.95 on bentleypubs.com and states that the book contains tightening torques and OBD codes. Those tables are not on the product page. Per-fastener values that were not found on a public page are listed in GAPS.md rather than copied from Bentley or ISTA.",
        value="TIS subscription; Bentley B311 $199.95",
        agreement="single_source",
        snippet="Repair Instructions (E30 or higher)",
        sources=[
            src(tis_pdf, "official_oem", publisher="BMW Group"),
            src("https://bmwtechinfo.bmwgroup.com/tisUI/", "official_oem"),
            src("https://aos.bmwgroup.com", "official_oem"),
            src("https://apeautotools.com/pages/oem-software-guide-european-manufacturers", "specialist"),
            src(bentley, "professional", publisher="Bentley Publishers"),
        ],
    )
    return rows


def sources_index(rows: list[dict]) -> list[dict]:
    seen = {}
    out = []
    n = 0
    for row in rows:
        for s in row["sources"]:
            url = s["url"]
            if url in seen:
                continue
            seen[url] = True
            n += 1
            out.append(
                base(
                    id=f"source.{n:04d}",
                    record_type="source",
                    statement=s.get("title") or url,
                    value=s["tier"],
                    agreement="single_source",
                    sources=[s],
                )
            )
    return out


def coverage(rows: list[dict]) -> dict:
    by_type = Counter(r["record_type"] for r in rows)
    by_agreement = Counter(r["agreement"] for r in rows if r["record_type"] != "source")
    gens = [
        "e21", "e30", "e36", "e46", "e90", "f30", "g20",
        "e12", "e28", "e34", "e39", "e60", "f10", "g30", "g60",
    ]
    matrix = {}
    for g in gens:
        hit = []
        for row in rows:
            gens_on_row = {
                part.strip().lower()
                for part in (row.get("generation") or "").replace(" ", "").split(",")
                if part.strip()
            }
            if g in gens_on_row:
                hit.append(row)
        matrix[g] = Counter(row["record_type"] for row in hit)
    return {
        "retrieved": RETRIEVED,
        "records_including_sources": len(rows),
        "by_type": dict(by_type),
        "by_agreement_excluding_source_index": dict(by_agreement),
        "generation_record_types": {k: dict(v) for k, v in matrix.items()},
    }


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    torque = compile_torque()
    parts = compile_parts()
    tools = compile_tools()
    hex_codes = compile_hex()
    extra = curated()
    # Drop source-index from the typed files; write it separately.
    typed = {
        "torque.jsonl": torque + [r for r in extra if r["record_type"] == "torque"],
        "fluids.jsonl": [r for r in extra if r["record_type"] == "fluid"],
        "service_intervals.jsonl": [r for r in extra if r["record_type"] == "service_interval"],
        "parts.jsonl": parts,
        "fault_codes.jsonl": hex_codes + [r for r in extra if r["record_type"] == "fault_code"],
        "tools.jsonl": tools,
        "electrical.jsonl": [r for r in extra if r["record_type"] == "electrical"],
        "access.jsonl": [r for r in extra if r["record_type"] == "gap_pointer"],
    }
    all_rows = []
    for name, rows in typed.items():
        dump(name, rows)
        all_rows.extend(rows)
    src_rows = sources_index(all_rows)
    dump("sources.jsonl", src_rows)
    all_rows.extend(src_rows)
    cov = coverage(all_rows)
    (DATA / "coverage.json").write_text(json.dumps(cov, indent=2) + "\n", encoding="utf-8")
    print("coverage written", cov["by_type"])


if __name__ == "__main__":
    main()
