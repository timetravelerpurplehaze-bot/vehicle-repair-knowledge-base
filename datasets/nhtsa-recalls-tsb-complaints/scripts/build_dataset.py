#!/usr/bin/env python3
"""Build the BMW 3 Series and 5 Series NHTSA / international safety dataset.

Run from the repository root:

    python3 datasets/nhtsa-recalls-tsb-complaints/scripts/build_dataset.py

Raw archives are cached under --cache (default /tmp/nhtsa-raw) and are not
written into the repository. Normalized JSONL, the failure-mode table, and
coverage stats are written under this dataset directory.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import sys
import time
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bmw_series import (  # noqa: E402
    assign_generation,
    classify_model,
    load_generations,
)

RETRIEVED = "2026-11-25"
UA = "vehicle-repair-kb/1.0 (BMW 3/5 Series safety dataset; public-data retrieval)"

NHTSA_PAGE = "https://www.nhtsa.gov/nhtsa-datasets-and-apis"
RCL_URL = {
    "FLAT_RCL_PRE_2010.zip": "https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_PRE_2010.zip",
    "FLAT_RCL_POST_2010.zip": "https://static.nhtsa.gov/odi/ffdd/rcl/FLAT_RCL_POST_2010.zip",
}
CMPL_URL = "https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip"
INV_URL = "https://static.nhtsa.gov/odi/ffdd/inv/FLAT_INV.zip"
TSB_PERIODS = [
    "1995-1999",
    "2000-2004",
    "2005-2009",
    "2010-2014",
    "2015-2019",
    "2020-2024",
    "2025-2025",
    "2025-2026",
]
CANADA_URL = "https://opendatatc.tc.canada.ca/vrdb_full_monthly.csv"
CANADA_PAGE = "https://open.canada.ca/data/en/dataset/1ec92326-47ef-4110-b7ca-959fab03f96d"
UK_URL = "https://www.check-vehicle-recalls.service.gov.uk/documents/RecallsFile.csv"
UK_PAGE = "https://www.check-vehicle-recalls.service.gov.uk/recall-type/vehicle/make"
KBA_URL = "https://www.kba-online.de/rrdb/buerger/api/rueckruf/export?format=csv&type=cars"
KBA_PAGE = "https://www.kba-online.de/rrdb/buerger/"

PHEV_BADGES = {"330e", "530e", "550e"}
ETA_BADGES = {"325e", "528e", "525e"}
FUEL_CODE = {
    "DS": "diesel",
    "GS": "gasoline",
    "HE": "hybrid",
    "CN": "cng",
    "BF": "bifuel",
}


def repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "makes" / "bmw").is_dir():
            return parent
    raise SystemExit("Could not find makes/bmw from the script path")


def dataset_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def fuel_hint(badge: str) -> str:
    if badge == "i5":
        return "electric"
    if badge in {"activehybrid3", "activehybrid5"}:
        return "hybrid"
    if badge in PHEV_BADGES:
        return "phev"
    if badge in ETA_BADGES:
        return "gasoline"
    if len(badge) == 4 and badge[:3].isdigit() and badge.endswith("d"):
        return "diesel"
    if len(badge) == 4 and badge[:3].isdigit() and badge.endswith("i"):
        return "gasoline"
    if len(badge) == 4 and badge[:3].isdigit() and badge.endswith("e"):
        return "unknown_e_suffix"
    return ""


def component_group(text: str) -> str:
    raw = (text or "").strip()
    if not raw:
        return "UNKNOWN"
    return raw.split(":")[0].strip() or "UNKNOWN"


def parse_year(text: str) -> int | None:
    token = (text or "").strip()
    if not token:
        return None
    try:
        if "." in token:
            year = int(float(token))
        else:
            year = int(token)
    except ValueError:
        return None
    if year == 9999 or year < 1940 or year > 2030:
        return None
    return year


def http_json(url: str, timeout: int = 90) -> tuple[int, dict | list | None]:
    req = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            status = resp.status
    except HTTPError as exc:
        body = exc.read()
        status = exc.code
    try:
        return status, json.loads(body.decode("utf-8"))
    except json.JSONDecodeError:
        return status, None


def download(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        print(f"cache hit {dest.name} ({dest.stat().st_size} bytes)", flush=True)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    print(f"download {url}", flush=True)
    req = Request(url, headers={"User-Agent": UA})
    with urlopen(req, timeout=300) as resp, tmp.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
    tmp.replace(dest)
    print(f"saved {dest.name} ({dest.stat().st_size} bytes)", flush=True)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def open_zip_text(path: Path):
    archive = zipfile.ZipFile(path)
    names = [n for n in archive.namelist() if not n.endswith("/")]
    if len(names) != 1:
        raise RuntimeError(f"{path} expected 1 member, found {names}")
    return archive, archive.open(names[0]), names[0]


def base_record(kind: str, source: str, source_url: str, source_file: str, model: str, year, generations, details: dict) -> dict:
    classification = classify_model(model)
    mapped = (
        assign_generation(classification, year, generations)
        if classification
        else {
            "series": None,
            "series_list": [],
            "badge": "unspecified",
            "generation": None,
            "generation_candidates": [],
            "generation_resolution": "not_3_or_5",
            "chassis_codes": [],
            "engine_code_candidates": [],
            "generation_sources": [],
        }
    )
    return {
        "record_type": kind,
        "jurisdiction": "US",
        "source": source,
        "source_url": source_url,
        "source_file": source_file,
        "retrieved_date": RETRIEVED,
        "make": "BMW",
        "model": model,
        "model_year": year,
        "series": mapped["series"],
        "series_list": mapped["series_list"],
        "badge": mapped["badge"],
        "fuel_hint": fuel_hint(mapped["badge"]),
        "generation": mapped["generation"],
        "generation_candidates": mapped["generation_candidates"],
        "generation_resolution": mapped["generation_resolution"],
        "chassis_codes": mapped["chassis_codes"],
        "engine_code_candidates": mapped["engine_code_candidates"],
        "generation_sources": mapped.get("generation_sources") or [],
        "component": details.get("component") or "",
        "component_group": component_group(details.get("component") or ""),
        "summary": details.get("summary") or "",
        "consequence": details.get("consequence") or "",
        "remedy": details.get("remedy") or "",
        "nhtsa_campaign_number": details.get("nhtsa_campaign_number") or "",
        "manufacturer_campaign_number": details.get("manufacturer_campaign_number") or "",
        "nhtsa_id": details.get("nhtsa_id") or "",
        "tsb_document_id": details.get("tsb_document_id") or "",
        "details": {k: v for k, v in details.items() if k not in {
            "component", "summary", "consequence", "remedy",
            "nhtsa_campaign_number", "manufacturer_campaign_number",
            "nhtsa_id", "tsb_document_id",
        }},
    }


class JsonlGzip:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.handle = gzip.open(path, "wt", encoding="utf-8")
        self.count = 0

    def write(self, record: dict) -> None:
        self.handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")))
        self.handle.write("\n")
        self.count += 1

    def close(self) -> None:
        self.handle.close()


def parse_recalls(cache: Path, out: JsonlGzip, generations, audit: Counter) -> dict:
    seen = set()
    stats = Counter()
    files = [
        ("FLAT_RCL_PRE_2010.zip", "FLAT_RCL_PRE_2010.txt", RCL_URL["FLAT_RCL_PRE_2010.zip"]),
        ("FLAT_RCL_POST_2010.zip", "FLAT_RCL_POST_2010.txt", RCL_URL["FLAT_RCL_POST_2010.zip"]),
    ]
    for name, _inner, url in files:
        path = cache / name
        archive, handle, member = open_zip_text(path)
        try:
            for raw in handle:
                stats["lines"] += 1
                parts = raw.decode("cp1252", "replace").rstrip("\n\r").split("\t")
                if len(parts) < 29:
                    stats["short_rows"] += 1
                    continue
                if parts[2].strip().upper() != "BMW":
                    continue
                stats["bmw_rows"] += 1
                model = parts[3].strip()
                audit[("recall", model, bool(classify_model(model)))] += 1
                if not classify_model(model):
                    continue
                record_id = parts[0].strip()
                if record_id in seen:
                    stats["duplicate_record_id"] += 1
                    continue
                seen.add(record_id)
                year = parse_year(parts[4])
                details = {
                    "component": parts[6].strip(),
                    "summary": parts[19].strip(),
                    "consequence": parts[20].strip(),
                    "remedy": parts[21].strip(),
                    "nhtsa_campaign_number": parts[1].strip(),
                    "manufacturer_campaign_number": parts[5].strip(),
                    "flat_record_id": record_id,
                    "manufacturer_name": parts[7].strip(),
                    "manufacture_start": parts[8].strip(),
                    "manufacture_end": parts[9].strip(),
                    "recall_type": parts[10].strip(),
                    "potentially_affected": parts[11].strip(),
                    "owner_notification_date": parts[12].strip(),
                    "influenced_by": parts[13].strip(),
                    "recalled_manufacturer": parts[14].strip(),
                    "report_received_date": parts[15].strip(),
                    "record_created": parts[16].strip(),
                    "regulation_part": parts[17].strip(),
                    "fmvss": parts[18].strip(),
                    "notes": parts[22].strip(),
                    "recalled_component_id": parts[23].strip(),
                    "mfr_component_name": parts[24].strip(),
                    "mfr_component_description": parts[25].strip(),
                    "mfr_component_part_number": parts[26].strip(),
                    "do_not_drive": parts[27].strip(),
                    "park_outside": parts[28].strip(),
                }
                record = base_record("recall", "nhtsa_flat_rcl", url, f"{name}:{member}", model, year, generations, details)
                out.write(record)
                stats["kept"] += 1
        finally:
            handle.close()
            archive.close()
        print(f"recalls {name} kept_so_far={stats['kept']}", flush=True)
    return dict(stats)


def parse_complaints(cache: Path, out_dir: Path, generations, audit: Counter) -> tuple[dict, list[Path]]:
    path = cache / "FLAT_CMPL.zip"
    url = CMPL_URL
    writers = {
        "3-series": JsonlGzip(out_dir / "complaints-3-series.jsonl.gz"),
        "5-series": JsonlGzip(out_dir / "complaints-5-series.jsonl.gz"),
        "multi": JsonlGzip(out_dir / "complaints-multi.jsonl.gz"),
    }
    stats = Counter()
    odi_seen = set()
    archive, handle, member = open_zip_text(path)
    try:
        for raw in handle:
            stats["lines"] += 1
            if stats["lines"] % 500000 == 0:
                print(f"complaints scanned {stats['lines']} kept {stats['kept']}", flush=True)
            parts = raw.decode("cp1252", "replace").rstrip("\n\r").split("\t")
            if len(parts) < 20:
                stats["short_rows"] += 1
                continue
            if len(parts) > 51:
                head = parts[:19]
                tail_len = 51 - 20
                tail = parts[-tail_len:]
                summary = "\t".join(parts[19:-tail_len])
                parts = head + [summary] + tail
                stats["tab_in_summary"] += 1
            elif len(parts) < 51:
                parts = parts + [""] * (51 - len(parts))
                stats["padded"] += 1
            if parts[3].strip().upper() != "BMW":
                continue
            stats["bmw_rows"] += 1
            model = parts[4].strip()
            classification = classify_model(model)
            audit[("complaint", model, bool(classification))] += 1
            if not classification:
                continue
            year = parse_year(parts[5])
            injured = _int(parts[9])
            deaths = _int(parts[10])
            cylinders = _int(parts[26])
            fuel_code = parts[29].strip().upper()
            details = {
                "component": parts[11].strip(),
                "summary": parts[19].strip(),
                "nhtsa_id": parts[1].strip(),
                "cmplid": parts[0].strip(),
                "odi_number": parts[1].strip(),
                "manufacturer_name": parts[2].strip(),
                "crash": parts[6].strip(),
                "fire": parts[8].strip(),
                "injured": injured,
                "deaths": deaths,
                "incident_date": parts[7].strip(),
                "consumer_state": parts[13].strip(),
                "vin11": parts[14].strip(),
                "date_added": parts[15].strip(),
                "date_received": parts[16].strip(),
                "miles": parts[17].strip(),
                "occurrences": parts[18].strip(),
                "complaint_type": parts[20].strip(),
                "police_report": parts[21].strip(),
                "purchase_date": parts[22].strip(),
                "original_owner": parts[23].strip(),
                "cylinders": cylinders if cylinders else None,
                "drivetrain": parts[27].strip(),
                "fuel_system": parts[28].strip(),
                "fuel_code": fuel_code,
                "fuel_reported": FUEL_CODE.get(fuel_code, ""),
                "transmission": parts[30].strip(),
                "speed": parts[31].strip(),
                "product_type": parts[45].strip() if len(parts) > 45 else "",
                "medical_attention": parts[47].strip() if len(parts) > 47 else "",
                "towed": parts[48].strip() if len(parts) > 48 else "",
                "incident_state": parts[49].strip() if len(parts) > 49 else "",
            }
            record = base_record(
                "complaint", "nhtsa_flat_cmpl", url, f"FLAT_CMPL.zip:{member}",
                model, year, generations, details,
            )
            bucket = record["series"] if record["series"] in writers else "multi"
            writers[bucket].write(record)
            stats["kept"] += 1
            if details["odi_number"]:
                odi_seen.add(details["odi_number"])
    finally:
        handle.close()
        archive.close()
        for writer in writers.values():
            writer.close()
    stats["unique_odi"] = len(odi_seen)
    paths = [w.path for w in writers.values() if w.count]
    # Remove empty multi file if unused.
    for writer in writers.values():
        if writer.count == 0 and writer.path.exists():
            writer.path.unlink()
    print(f"complaints kept {stats['kept']} unique_odi {stats['unique_odi']}", flush=True)
    return dict(stats), [p for p in paths if p.exists()]


def _int(text: str) -> int:
    try:
        return int((text or "").strip() or 0)
    except ValueError:
        return 0


def parse_investigations(cache: Path, out: JsonlGzip, generations, audit: Counter) -> dict:
    path = cache / "FLAT_INV.zip"
    stats = Counter()
    archive, handle, member = open_zip_text(path)
    try:
        for raw in handle:
            stats["lines"] += 1
            parts = raw.decode("cp1252", "replace").rstrip("\n\r").split("\t")
            if len(parts) < 11:
                stats["short_rows"] += 1
                continue
            if len(parts) > 11:
                parts = parts[:10] + ["\t".join(parts[10:])]
            if parts[1].strip().upper() != "BMW":
                continue
            model = parts[2].strip()
            audit[("investigation", model, bool(classify_model(model)))] += 1
            if not classify_model(model):
                continue
            year = parse_year(parts[3])
            details = {
                "component": parts[4].strip(),
                "summary": parts[10].strip(),
                "nhtsa_id": parts[0].strip(),
                "nhtsa_campaign_number": parts[8].strip(),
                "subject": parts[9].strip(),
                "manufacturer_name": parts[5].strip(),
                "date_opened": parts[6].strip(),
                "date_closed": parts[7].strip(),
            }
            out.write(base_record(
                "investigation", "nhtsa_flat_inv", INV_URL, f"FLAT_INV.zip:{member}",
                model, year, generations, details,
            ))
            stats["kept"] += 1
    finally:
        handle.close()
        archive.close()
    print(f"investigations kept {stats['kept']}", flush=True)
    return dict(stats)


def parse_tsbs(cache: Path, out: JsonlGzip, generations, audit: Counter) -> dict:
    grouped: dict[tuple, dict] = {}
    stats = Counter()
    for period in TSB_PERIODS:
        name = f"TSBS_RECEIVED_{period}.zip"
        path = cache / name
        if not path.exists():
            stats["missing_files"] += 1
            print(f"missing {name}", flush=True)
            continue
        url = f"https://static.nhtsa.gov/odi/ffdd/tsbs/{name}"
        archive, handle, member = open_zip_text(path)
        try:
            for raw in handle:
                stats["lines"] += 1
                parts = raw.decode("cp1252", "replace").rstrip("\n\r").split("\t")
                if len(parts) < 14:
                    stats["short_rows"] += 1
                    continue
                if len(parts) > 14:
                    parts = parts[:13] + ["\t".join(parts[13:])]
                if parts[7].strip().upper() != "BMW":
                    continue
                model = parts[8].strip()
                classification = classify_model(model)
                audit[("tsb", model, bool(classification))] += 1
                if not classification:
                    continue
                stats["bmw_35_rows"] += 1
                year = parse_year(parts[9])
                key = (parts[0].strip(), model, parts[9].strip(), parts[3].strip())
                slot = grouped.get(key)
                if slot is None:
                    slot = {
                        "model": model,
                        "year": year,
                        "url": url,
                        "file": f"{name}:{member}",
                        "nhtsa_id": parts[0].strip(),
                        "replacement": parts[1].strip(),
                        "date_added": parts[2].strip(),
                        "tsb_document_id": parts[3].strip(),
                        "mfr_date": parts[4].strip(),
                        "mfr_campaign": parts[5].strip(),
                        "communication_type": parts[6].strip(),
                        "components": [],
                        "mfr_systems": [],
                        "mfr_subsystems": [],
                        "summary": parts[13].strip(),
                    }
                    grouped[key] = slot
                comp = parts[10].strip()
                if comp and comp not in slot["components"]:
                    slot["components"].append(comp)
                system = parts[11].strip()
                if system and system not in slot["mfr_systems"]:
                    slot["mfr_systems"].append(system)
                sub = parts[12].strip()
                if sub and sub not in slot["mfr_subsystems"]:
                    slot["mfr_subsystems"].append(sub)
                if len(parts[13].strip()) > len(slot["summary"]):
                    slot["summary"] = parts[13].strip()
        finally:
            handle.close()
            archive.close()
        print(f"tsb {name} groups {len(grouped)}", flush=True)
    for slot in grouped.values():
        component = "; ".join(slot["components"])
        details = {
            "component": component,
            "summary": slot["summary"],
            "nhtsa_id": slot["nhtsa_id"],
            "tsb_document_id": slot["tsb_document_id"],
            "manufacturer_campaign_number": slot["mfr_campaign"],
            "replacement_bulletin": slot["replacement"],
            "date_added": slot["date_added"],
            "manufacturer_communication_date": slot["mfr_date"],
            "communication_type": slot["communication_type"],
            "components": slot["components"],
            "mfr_component_systems": slot["mfr_systems"],
            "mfr_component_subsystems": slot["mfr_subsystems"],
            "flat_row_collapsed": True,
        }
        out.write(base_record(
            "manufacturer_communication", "nhtsa_tsbs_flat", slot["url"], slot["file"],
            slot["model"], slot["year"], generations, details,
        ))
    stats["groups"] = len(grouped)
    print(f"tsb groups kept {len(grouped)}", flush=True)
    return dict(stats)


def discover_api_models(cache: Path) -> list[tuple[int, str, str]]:
    """Return (year, model, origin) for 3/5 Series names the APIs can be asked about."""
    found: dict[tuple[int, str], str] = {}
    years = list(range(1967, 2028))

    def one(kind: str, year: int) -> list[tuple[int, str, str]]:
        rows = []
        if kind == "vpic":
            url = (
                "https://vpic.nhtsa.dot.gov/api/vehicles/GetModelsForMakeYear/make/bmw/"
                f"modelyear/{year}?format=json"
            )
            status, payload = http_json(url)
            if not isinstance(payload, dict):
                return rows
            for item in payload.get("Results") or []:
                name = item.get("Model_Name") or ""
                if classify_model(name):
                    rows.append((year, name, "vpic"))
            return rows
        url = (
            "https://api.nhtsa.gov/products/vehicle/models?"
            + urlencode({"modelYear": year, "make": "BMW", "issueType": kind})
        )
        status, payload = http_json(url)
        if not isinstance(payload, dict):
            return rows
        results = payload.get("results") or []
        if payload.get("count") and payload["count"] > len(results):
            rows.append((year, f"__TRUNCATED_{kind}__", "truncated"))
        for item in results:
            name = item.get("model") or ""
            if classify_model(name):
                rows.append((year, name, f"products-{kind}"))
        return rows

    jobs = [("r", y) for y in years] + [("c", y) for y in years] + [("vpic", y) for y in range(1972, 2028)]
    print(f"discovering model names via {len(jobs)} catalog calls", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(one, kind, year) for kind, year in jobs]
        for fut in as_completed(futures):
            for year, name, origin in fut.result():
                if name.startswith("__TRUNCATED"):
                    print("truncated catalog", year, name, flush=True)
                    continue
                found.setdefault((year, name), origin)
    pairs = [(y, m, o) for (y, m), o in sorted(found.items())]
    (cache / "api-model-years.json").write_text(json.dumps(
        [{"model_year": y, "model": m, "origin": o} for y, m, o in pairs], indent=2
    ))
    print(f"api model-years to query: {len(pairs)}", flush=True)
    return pairs


def fetch_vehicle_apis(cache: Path, out_dir: Path, generations, pairs: list[tuple[int, str, str]]) -> dict:
    api_cache = cache / "api-json"
    api_cache.mkdir(parents=True, exist_ok=True)
    recalls_out = JsonlGzip(out_dir / "recalls-api.jsonl.gz")
    complaints_out = JsonlGzip(out_dir / "complaints-api.jsonl.gz")
    stats = Counter()

    def fetch_one(year: int, model: str, kind: str) -> dict:
        slug = hashlib.sha1(f"{kind}|{year}|{model}".encode()).hexdigest()
        dest = api_cache / kind / f"{slug}.json"
        if dest.exists():
            return json.loads(dest.read_text())
        param = quote(model, safe="")
        if kind == "recall":
            url = f"https://api.nhtsa.gov/recalls/recallsByVehicle?make=BMW&model={param}&modelYear={year}"
        else:
            url = f"https://api.nhtsa.gov/complaints/complaintsByVehicle?make=BMW&model={param}&modelYear={year}"
        status, payload = http_json(url)
        record = {"url": url, "status": status, "payload": payload, "model": model, "model_year": year}
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(record))
        return record

    jobs = []
    for year, model, _origin in pairs:
        jobs.append((year, model, "recall"))
        jobs.append((year, model, "complaint"))
    print(f"fetching {len(jobs)} recallsByVehicle and complaintsByVehicle calls", flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(fetch_one, y, m, k): (y, m, k) for y, m, k in jobs}
        for fut in as_completed(futures):
            done += 1
            year, model, kind = futures[fut]
            try:
                result = fut.result()
            except (HTTPError, URLError, TimeoutError, OSError) as exc:
                stats[f"{kind}_error"] += 1
                print(f"api error {kind} {year} {model}: {exc}", flush=True)
                continue
            payload = result.get("payload") if isinstance(result, dict) else None
            if not isinstance(payload, dict):
                stats[f"{kind}_bad"] += 1
                continue
            rows = payload.get("results") or payload.get("Results") or []
            count = payload.get("count", payload.get("Count"))
            if isinstance(count, int) and count > len(rows):
                stats[f"{kind}_truncated"] += 1
            if kind == "recall":
                for row in rows:
                    details = {
                        "component": row.get("Component") or "",
                        "summary": row.get("Summary") or "",
                        "consequence": row.get("Consequence") or "",
                        "remedy": row.get("Remedy") or "",
                        "nhtsa_campaign_number": row.get("NHTSACampaignNumber") or "",
                        "nhtsa_id": row.get("NHTSAActionNumber") or "",
                        "manufacturer_name": row.get("Manufacturer") or "",
                        "report_received_date": row.get("ReportReceivedDate") or "",
                        "park_it": row.get("parkIt"),
                        "park_outside": row.get("parkOutSide"),
                        "over_the_air_update": row.get("overTheAirUpdate"),
                        "notes": row.get("Notes") or "",
                        "api_model": row.get("Model") or model,
                        "api_url": result["url"],
                    }
                    recalls_out.write(base_record(
                        "recall", "nhtsa_api_recallsByVehicle", result["url"], "api",
                        row.get("Model") or model, parse_year(str(row.get("ModelYear") or year)),
                        generations, details,
                    ))
                    stats["recall_rows"] += 1
            else:
                for row in rows:
                    details = {
                        "component": row.get("components") or "",
                        "summary": row.get("summary") or "",
                        "nhtsa_id": str(row.get("odiNumber") or ""),
                        "odi_number": str(row.get("odiNumber") or ""),
                        "manufacturer_name": row.get("manufacturer") or "",
                        "crash": row.get("crash"),
                        "fire": row.get("fire"),
                        "injured": row.get("numberOfInjuries"),
                        "deaths": row.get("numberOfDeaths"),
                        "incident_date": row.get("dateOfIncident") or "",
                        "date_received": row.get("dateComplaintFiled") or "",
                        "vin11": row.get("vin") or "",
                        "products": row.get("products") or [],
                        "api_url": result["url"],
                    }
                    complaints_out.write(base_record(
                        "complaint", "nhtsa_api_complaintsByVehicle", result["url"], "api",
                        model, year, generations, details,
                    ))
                    stats["complaint_rows"] += 1
            if done % 200 == 0:
                print(f"api {done}/{len(jobs)} recall_rows={stats['recall_rows']} complaint_rows={stats['complaint_rows']}", flush=True)
    recalls_out.close()
    complaints_out.close()
    stats["calls"] = len(jobs)
    return dict(stats)


def fetch_safety(out: JsonlGzip, generations) -> dict:
    status, payload = http_json("https://api.nhtsa.gov/SafetyRatings")
    years = []
    if isinstance(payload, dict):
        years = [item.get("ModelYear") for item in payload.get("Results") or [] if item.get("ModelYear")]
    stats = Counter()
    for year in years:
        status, makes = http_json(f"https://api.nhtsa.gov/SafetyRatings/modelyear/{year}/make/BMW")
        if not isinstance(makes, dict):
            continue
        models = []
        for item in makes.get("Results") or []:
            name = item.get("Model") or ""
            if classify_model(name):
                models.append(name)
        for model in models:
            param = quote(model, safe="")
            status, variants = http_json(
                f"https://api.nhtsa.gov/SafetyRatings/modelyear/{year}/make/BMW/model/{param}"
            )
            rows = (variants or {}).get("Results") if isinstance(variants, dict) else None
            if not rows:
                stats["models_without_variants"] += 1
                continue
            for variant in rows:
                vid = variant.get("VehicleId") or 0
                if not vid:
                    stats["zero_vehicle_id"] += 1
                    continue
                status, detail = http_json(f"https://api.nhtsa.gov/SafetyRatings/VehicleId/{vid}")
                results = (detail or {}).get("Results") if isinstance(detail, dict) else None
                if not results:
                    stats["empty_detail"] += 1
                    continue
                row = results[0]
                description = row.get("VehicleDescription") or variant.get("VehicleDescription") or ""
                details = {
                    "component": "SAFETY RATING",
                    "summary": description,
                    "vehicle_id": vid,
                    "vehicle_description": description,
                    "ratings": {k: v for k, v in row.items() if k not in {"Make", "Model", "ModelYear"}},
                    "api_url": f"https://api.nhtsa.gov/SafetyRatings/VehicleId/{vid}",
                }
                out.write(base_record(
                    "safety_rating", "nhtsa_api_safetyratings",
                    f"https://api.nhtsa.gov/SafetyRatings/VehicleId/{vid}", "api",
                    row.get("Model") or model, parse_year(str(row.get("ModelYear") or year)),
                    generations, details,
                ))
                stats["kept"] += 1
        print(f"safety {year} kept {stats['kept']}", flush=True)
    return dict(stats)


def _mapped_international(model: str, year, generations, extra: dict) -> dict:
    classification = classify_model(model)
    if classification is None:
        return {}
    mapped = assign_generation(classification, year, generations)
    record = {
        "jurisdiction": extra["jurisdiction"],
        "source": extra["source"],
        "source_url": extra["source_url"],
        "source_file": extra["source_file"],
        "retrieved_date": RETRIEVED,
        "make": extra.get("make") or "BMW",
        "model": model,
        "model_year": year,
        "series": mapped["series"],
        "series_list": mapped["series_list"],
        "badge": mapped["badge"],
        "fuel_hint": fuel_hint(mapped["badge"]),
        "generation": mapped["generation"],
        "generation_candidates": mapped["generation_candidates"],
        "generation_resolution": mapped["generation_resolution"],
        "chassis_codes": mapped["chassis_codes"],
        "engine_code_candidates": mapped["engine_code_candidates"],
        "generation_sources": mapped.get("generation_sources") or [],
        "component": extra.get("component") or "",
        "component_group": component_group(extra.get("component") or ""),
        "summary": extra.get("summary") or "",
        "consequence": extra.get("consequence") or "",
        "remedy": extra.get("remedy") or "",
        "nhtsa_campaign_number": "",
        "manufacturer_campaign_number": extra.get("manufacturer_campaign_number") or "",
        "nhtsa_id": "",
        "tsb_document_id": "",
        "record_type": extra["record_type"],
        "details": extra.get("details") or {},
    }
    return record


def parse_canada(cache: Path, out: JsonlGzip, generations) -> dict:
    path = cache / "vrdb_full_monthly.csv"
    stats = Counter()
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        for row in csv.DictReader(handle):
            stats["rows"] += 1
            make = (row.get("MAKE_NAME_NM") or "").strip()
            if make.upper() != "BMW":
                continue
            model = (row.get("MODEL_NAME_NM") or "").strip()
            if not classify_model(model):
                stats["bmw_other"] += 1
                continue
            year = parse_year(row.get("YEAR") or "")
            record = _mapped_international(model, year, generations, {
                "record_type": "recall",
                "jurisdiction": "CA",
                "source": "transport_canada_vrdb_monthly_csv",
                "source_url": CANADA_URL,
                "source_file": path.name,
                "make": make,
                "component": row.get("SYSTEM_TYPE_ETXT") or "",
                "summary": row.get("COMMENT_ETXT") or "",
                "manufacturer_campaign_number": row.get("MANUFACTURER_RECALL_NO_TXT") or "",
                "details": {
                    "recall_number": row.get("RECALL_NUMBER_NUM") or "",
                    "recall_date": row.get("RECALL_DATE_DTE") or "",
                    "units_affected": row.get("UNIT_AFFECTED_NBR") or "",
                    "category_en": row.get("CATEGORY_ETXT") or "",
                    "category_fr": row.get("CATEGORY_FTXT") or "",
                    "system_fr": row.get("SYSTEM_TYPE_FTXT") or "",
                    "notification_type_en": row.get("NOTIFICATION_TYPE_ETXT") or "",
                    "notification_type_fr": row.get("NOTIFICATION_TYPE_FTXT") or "",
                    "comment_fr": row.get("COMMENT_FTXT") or "",
                    "dataset_page": CANADA_PAGE,
                },
            })
            if record:
                out.write(record)
                stats["kept"] += 1
    print(f"canada kept {stats['kept']}", flush=True)
    return dict(stats)


def parse_uk(cache: Path, out: JsonlGzip, generations) -> dict:
    path = cache / "RecallsFile.csv"
    stats = Counter()
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        for row in csv.DictReader(handle):
            stats["rows"] += 1
            make = (row.get("Make") or "").strip()
            if "BMW" not in make.upper() or "MOTORRAD" in make.upper():
                continue
            model = (row.get("Model") or "").strip()
            info = (row.get("Recalls Model Information") or "").strip()
            chosen = model if classify_model(model) else info
            if not classify_model(chosen):
                stats["bmw_other"] += 1
                continue
            if "MINI" in model.upper() or "MINI" in info.upper():
                stats["mini_skipped"] += 1
                continue
            start = _year_from_uk(row.get("Build Start") or "")
            record = _mapped_international(chosen, start, generations, {
                "record_type": "recall",
                "jurisdiction": "UK",
                "source": "dvsa_recalls_file_csv",
                "source_url": UK_URL,
                "source_file": path.name,
                "make": make,
                "component": row.get("Concern") or "",
                "summary": row.get("Defect") or "",
                "consequence": "",
                "remedy": row.get("Remedy") or "",
                "manufacturer_campaign_number": row.get("Manufacturer Ref") or "",
                "details": {
                    "launch_date": row.get("Launch Date") or "",
                    "recalls_number": row.get("Recalls Number") or "",
                    "model_information": info,
                    "model_field": model,
                    "vehicle_numbers": row.get("Vehicle Numbers") or "",
                    "vin_start": row.get("VIN Start") or "",
                    "vin_end": row.get("Vin End") or "",
                    "build_start": row.get("Build Start") or "",
                    "build_end": row.get("Build End") or "",
                    "service_page": UK_PAGE,
                },
            })
            if record:
                out.write(record)
                stats["kept"] += 1
    print(f"uk kept {stats['kept']}", flush=True)
    return dict(stats)


def _year_from_uk(text: str) -> int | None:
    token = (text or "").strip()
    if not token:
        return None
    # Dates in the file are DD/MM/YYYY.
    parts = token.replace("-", "/").split("/")
    if len(parts) == 3 and parts[2].isdigit():
        return parse_year(parts[2])
    return parse_year(token[:4])


def parse_kba(cache: Path, out: JsonlGzip, generations) -> dict:
    path = cache / "kba-cars.csv"
    stats = Counter()
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        for row in reader:
            stats["rows"] += 1
            make = (row.get("Marke") or "").strip()
            if "BMW" not in make.upper() or "MOTORRAD" in make.upper():
                continue
            model = (row.get("Modell") or "").strip()
            if not classify_model(model):
                stats["bmw_other"] += 1
                continue
            start = _year_from_de(row.get("Produktionszeitraum von") or "")
            record = _mapped_international(model, start, generations, {
                "record_type": "recall",
                "jurisdiction": "DE",
                "source": "kba_rrdb_cars_csv",
                "source_url": KBA_URL,
                "source_file": path.name,
                "make": make,
                "component": row.get("Mangelbezeichnung") or "",
                "summary": row.get("Mangelbeschreibung") or "",
                "remedy": row.get("Beschreibung der Maßnahme") or "",
                "manufacturer_campaign_number": row.get("Rückrufcode des Herstellers") or "",
                "details": {
                    "kba_reference": row.get("KBA-Referenznummer") or "",
                    "published": row.get("Veröffentlichungsdatum") or "",
                    "production_start": row.get("Produktionszeitraum von") or "",
                    "production_end": row.get("Produktionszeitraum bis") or "",
                    "action_title": row.get("Titel der Maßnahme") or "",
                    "scope_limit": row.get("Mögliche Eingrenzung der betroffenen Modelle") or "",
                    "known_incidents": row.get("Bekannte Vorfälle mit Sach- und/oder Personenschäden") or "",
                    "potentially_affected_worldwide": row.get("Anzahl potentiell betroffene Fahrzeugteile und Fahrzeugzubehör weltweit") or "",
                    "potentially_affected_germany": row.get("Anzahl potentiell betroffene Fahrzeugteile und Fahrzeugzubehör deutschlandweit") or "",
                    "supervision_status": row.get("Überwachung der Rückrufaktion durch das KBA") or "",
                    "manufacturer_hotline": row.get("Hotline des Herstellers") or "",
                    "manufacturer_recall_page": row.get("Rückrufseite des Herstellers") or "",
                    "portal": KBA_PAGE,
                },
            })
            if record:
                # A production span often crosses generations. Record the end year too.
                end = _year_from_de(row.get("Produktionszeitraum bis") or "")
                if start and end and end != start:
                    codes = []
                    sources = []
                    classification = classify_model(model)
                    for year in range(start, end + 1):
                        mapped = assign_generation(classification, year, generations)
                        for code in mapped["generation_candidates"]:
                            if code not in codes:
                                codes.append(code)
                        for source in mapped.get("generation_sources") or []:
                            if source not in sources:
                                sources.append(source)
                    record["generation_candidates"] = codes
                    record["generation_sources"] = sources
                    if len(codes) == 1:
                        record["generation"] = codes[0]
                        record["generation_resolution"] = "unique"
                    elif len(codes) > 1:
                        record["generation"] = None
                        record["generation_resolution"] = "spans_production_range"
                out.write(record)
                stats["kept"] += 1
    print(f"kba kept {stats['kept']}", flush=True)
    return dict(stats)


def _year_from_de(text: str) -> int | None:
    token = (text or "").strip()
    if not token:
        return None
    if "-" in token and token[:4].isdigit():
        return parse_year(token[:4])
    if "." in token:
        parts = token.split(".")
        if parts[-1].isdigit() and len(parts[-1]) == 4:
            return parse_year(parts[-1])
    return parse_year(token[:4])


def iter_jsonl(paths: list[Path]):
    for path in paths:
        if not path.exists() or path.stat().st_size == 0:
            continue
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    yield json.loads(line)


def compare_api(out_dir: Path, report_path: Path) -> dict:
    flat_odi = set()
    flat_campaigns = set()
    flat_complaints = sorted(
        p for p in out_dir.glob("complaints-*.jsonl.gz") if "api" not in p.name
    )
    for record in iter_jsonl(flat_complaints):
        odi = (record.get("details") or {}).get("odi_number") or record.get("nhtsa_id")
        if odi:
            flat_odi.add(str(odi))
    for record in iter_jsonl([out_dir / "recalls.jsonl.gz"]):
        camp = record.get("nhtsa_campaign_number")
        if camp:
            flat_campaigns.add(camp)
    api_odi = set()
    api_only_odi = set()
    for record in iter_jsonl([out_dir / "complaints-api.jsonl.gz"]):
        odi = str((record.get("details") or {}).get("odi_number") or "")
        if not odi:
            continue
        api_odi.add(odi)
        if odi not in flat_odi:
            api_only_odi.add(odi)
    api_campaigns = set()
    api_only_campaigns = set()
    for record in iter_jsonl([out_dir / "recalls-api.jsonl.gz"]):
        camp = record.get("nhtsa_campaign_number") or ""
        if not camp:
            continue
        api_campaigns.add(camp)
        if camp not in flat_campaigns:
            api_only_campaigns.add(camp)
    report = {
        "retrieved_date": RETRIEVED,
        "flat_complaint_odi": len(flat_odi),
        "api_complaint_odi": len(api_odi),
        "api_odi_missing_from_flat": len(api_only_odi),
        "flat_odi_missing_from_api": len(flat_odi - api_odi),
        "flat_recall_campaigns": len(flat_campaigns),
        "api_recall_campaigns": len(api_campaigns),
        "api_campaigns_missing_from_flat": sorted(api_only_campaigns),
        "flat_campaigns_missing_from_api": sorted(flat_campaigns - api_campaigns),
    }
    report_path.write_text(json.dumps(report, indent=2))
    return report


def derive(out_dir: Path, derived: Path) -> dict:
    """Failure modes from US flat-file complaints and recalls.

    A complaint counts once per ODI number inside a bucket. A recall counts
    once per NHTSA campaign number. TSB and investigation counts are attached
    when the same series, generation, badge, and component group occur.
    """
    groups: dict[tuple, dict] = {}

    def slot(record, fuel: str, cylinders: str):
        gens = record.get("generation_candidates") or []
        label = record.get("generation") or ("|".join(gens) if gens else record.get("generation_resolution") or "unresolved")
        key = (
            record.get("series") or "",
            label,
            record.get("generation_resolution") or "",
            record.get("badge") or "unspecified",
            fuel,
            cylinders,
            record.get("component_group") or "UNKNOWN",
        )
        found = groups.get(key)
        if found is None:
            found = {
                "series": key[0],
                "generation": key[1],
                "generation_resolution": key[2],
                "badge": key[3],
                "fuel": key[4],
                "cylinders": key[5],
                "component_group": key[6],
                "chassis_codes": record.get("chassis_codes") or [],
                "engine_code_candidates": record.get("engine_code_candidates") or [],
                "components": Counter(),
                "odi": set(),
                "odi_fire": set(),
                "odi_crash": set(),
                "odi_injury": {},
                "odi_death": {},
                "campaigns": set(),
                "recall_rows": 0,
                "tsb": set(),
                "investigations": set(),
            }
            groups[key] = found
        return found

    complaint_paths = sorted(
        p for p in out_dir.glob("complaints-*.jsonl.gz") if "api" not in p.name
    )
    for record in iter_jsonl(complaint_paths):
        if record.get("series") not in {"3-series", "5-series"}:
            continue
        details = record.get("details") or {}
        reported = details.get("fuel_reported") or ""
        fuel = reported or record.get("fuel_hint") or ""
        cylinders = str(details.get("cylinders") or "")
        bucket = slot(record, fuel, cylinders)
        bucket["components"][record.get("component") or ""] += 1
        odi = str(details.get("odi_number") or record.get("nhtsa_id") or "")
        if not odi:
            continue
        bucket["odi"].add(odi)
        if str(details.get("fire") or "").upper() in {"Y", "TRUE"}:
            bucket["odi_fire"].add(odi)
        if str(details.get("crash") or "").upper() in {"Y", "TRUE"}:
            bucket["odi_crash"].add(odi)
        injured = details.get("injured") or 0
        deaths = details.get("deaths") or 0
        try:
            injured = int(injured)
        except (TypeError, ValueError):
            injured = 0
        try:
            deaths = int(deaths)
        except (TypeError, ValueError):
            deaths = 0
        bucket["odi_injury"][odi] = max(bucket["odi_injury"].get(odi, 0), injured)
        bucket["odi_death"][odi] = max(bucket["odi_death"].get(odi, 0), deaths)

    for record in iter_jsonl([out_dir / "recalls.jsonl.gz"]):
        if record.get("series") not in {"3-series", "5-series"}:
            continue
        bucket = slot(record, record.get("fuel_hint") or "", "")
        bucket["components"][record.get("component") or ""] += 1
        bucket["recall_rows"] += 1
        camp = record.get("nhtsa_campaign_number") or ""
        if camp:
            bucket["campaigns"].add(camp)

    for record in iter_jsonl([out_dir / "manufacturer-communications.jsonl.gz"]):
        if record.get("series") not in {"3-series", "5-series"}:
            continue
        # TSBs can list several components. Count the document once per group.
        components = (record.get("details") or {}).get("components") or [record.get("component") or ""]
        for component in components:
            clone = dict(record)
            clone["component"] = component
            clone["component_group"] = component_group(component)
            bucket = slot(clone, record.get("fuel_hint") or "", "")
            if record.get("nhtsa_id"):
                bucket["tsb"].add(str(record["nhtsa_id"]))

    for record in iter_jsonl([out_dir / "investigations.jsonl.gz"]):
        if record.get("series") not in {"3-series", "5-series"}:
            continue
        bucket = slot(record, record.get("fuel_hint") or "", "")
        if record.get("nhtsa_id"):
            bucket["investigations"].add(str(record["nhtsa_id"]))

    rows = []
    for bucket in groups.values():
        if not (bucket["odi"] or bucket["campaigns"] or bucket["tsb"] or bucket["investigations"]):
            continue
        engines = []
        for item in bucket["engine_code_candidates"]:
            codes = item.get("engine_codes") or []
            if codes:
                engines.append(item["generation"] + ":" + "|".join(codes))
        top_component = ""
        if bucket["components"]:
            top_component = bucket["components"].most_common(1)[0][0]
        rows.append({
            "series": bucket["series"],
            "generation": bucket["generation"],
            "generation_resolution": bucket["generation_resolution"],
            "chassis_codes": "|".join(bucket["chassis_codes"]),
            "badge": bucket["badge"],
            "fuel": bucket["fuel"],
            "cylinders": bucket["cylinders"],
            "engine_code_candidates": ";".join(engines),
            "component_group": bucket["component_group"],
            "top_component": top_component,
            "complaint_odi_count": len(bucket["odi"]),
            "complaint_fire_odi_count": len(bucket["odi_fire"]),
            "complaint_crash_odi_count": len(bucket["odi_crash"]),
            "complaint_injury_count": sum(1 for v in bucket["odi_injury"].values() if v),
            "complaint_death_count": sum(bucket["odi_death"].values()),
            "recall_campaign_count": len(bucket["campaigns"]),
            "recall_model_rows": bucket["recall_rows"],
            "tsb_count": len(bucket["tsb"]),
            "investigation_count": len(bucket["investigations"]),
            "example_campaign_numbers": "|".join(sorted(bucket["campaigns"])[:8]),
            "example_tsb_nhtsa_ids": "|".join(sorted(bucket["tsb"])[:8]),
            "example_investigation_ids": "|".join(sorted(bucket["investigations"])[:8]),
        })
    rows.sort(key=lambda r: (
        r["series"], r["generation"], r["badge"], r["fuel"], r["cylinders"],
        -r["complaint_odi_count"], -r["recall_campaign_count"], r["component_group"],
    ))
    derived.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys()) if rows else []
    csv_path = derived / "known_failure_modes.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    jsonl_path = derived / "known_failure_modes.jsonl.gz"
    with gzip.open(jsonl_path, "wt", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    notable = [
        r for r in rows
        if r["complaint_odi_count"] >= 5 or r["recall_campaign_count"] >= 1 or r["investigation_count"] >= 1
    ]
    notable_path = derived / "known_failure_modes_notable.csv"
    with notable_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(notable)
    totals = write_generation_totals(out_dir, derived)
    return {
        "failure_mode_rows": len(rows),
        "notable_rows": len(notable),
        "csv": str(csv_path),
        "notable_csv": str(notable_path),
        "generation_totals": totals,
    }


def write_generation_totals(out_dir: Path, derived: Path) -> dict:
    """Unique complaint ODI numbers and recall campaigns by generation label.

    Component-level failure-mode rows count an ODI once per component group.
    This table counts each ODI and each campaign once per generation label.
    """
    complaints: dict[tuple, set] = defaultdict(set)
    campaigns: dict[tuple, set] = defaultdict(set)
    tsbs: dict[tuple, set] = defaultdict(set)
    investigations: dict[tuple, set] = defaultdict(set)

    def label(record: dict) -> tuple[str, str, str]:
        gens = record.get("generation_candidates") or []
        text = record.get("generation") or ("|".join(gens) if gens else record.get("generation_resolution") or "unresolved")
        return record.get("series") or "", text, record.get("generation_resolution") or ""

    for record in iter_jsonl(sorted(p for p in out_dir.glob("complaints-*.jsonl.gz") if "api" not in p.name)):
        if record.get("series") not in {"3-series", "5-series"}:
            continue
        odi = str((record.get("details") or {}).get("odi_number") or "")
        if odi:
            complaints[label(record)].add(odi)
    for record in iter_jsonl([out_dir / "recalls.jsonl.gz"]):
        if record.get("series") not in {"3-series", "5-series"}:
            continue
        camp = record.get("nhtsa_campaign_number") or ""
        if camp:
            campaigns[label(record)].add(camp)
    for record in iter_jsonl([out_dir / "manufacturer-communications.jsonl.gz"]):
        if record.get("series") not in {"3-series", "5-series"}:
            continue
        if record.get("nhtsa_id"):
            tsbs[label(record)].add(str(record["nhtsa_id"]))
    for record in iter_jsonl([out_dir / "investigations.jsonl.gz"]):
        if record.get("series") not in {"3-series", "5-series"}:
            continue
        if record.get("nhtsa_id"):
            investigations[label(record)].add(str(record["nhtsa_id"]))
    keys = sorted(set(complaints) | set(campaigns) | set(tsbs) | set(investigations))
    rows = []
    for key in keys:
        rows.append({
            "series": key[0],
            "generation": key[1],
            "generation_resolution": key[2],
            "complaint_odi_count": len(complaints[key]),
            "recall_campaign_count": len(campaigns[key]),
            "manufacturer_communication_ids": len(tsbs[key]),
            "investigation_ids": len(investigations[key]),
        })
    path = derived / "generation_totals.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()) if rows else [])
        writer.writeheader()
        writer.writerows(rows)
    return {"rows": len(rows), "csv": str(path)}


def file_size(path: Path) -> int:
    return path.stat().st_size if path.exists() else 0


def attach_tsb_documents(cache: Path, path: Path) -> dict:
    """Attach NHTSA-hosted bulletin PDF URLs returned by safetyIssues/byNhtsaId.

    The PDF is the manufacturer file NHTSA publishes. This stores the URL only.
    """
    records = list(iter_jsonl([path]))
    ids = sorted({str(r.get("nhtsa_id")) for r in records if r.get("nhtsa_id")})
    api_cache = cache / "api-json" / "safety-issues"
    api_cache.mkdir(parents=True, exist_ok=True)
    stats = Counter()

    def fetch(nhtsa_id: str) -> tuple[str, dict]:
        dest = api_cache / f"{nhtsa_id}.json"
        if dest.exists():
            return nhtsa_id, json.loads(dest.read_text())
        url = f"https://api.nhtsa.gov/safetyIssues/byNhtsaId?nhtsaId={quote(nhtsa_id)}"
        status, payload = http_json(url)
        result = {"url": url, "status": status, "payload": payload}
        dest.write_text(json.dumps(result))
        return nhtsa_id, result

    docs: dict[str, dict] = {}
    print(f"looking up document URLs for {len(ids)} manufacturer communications", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(fetch, nhtsa_id) for nhtsa_id in ids]
        done = 0
        for fut in as_completed(futures):
            done += 1
            nhtsa_id, result = fut.result()
            payload = result.get("payload") if isinstance(result, dict) else None
            documents = []
            api_summary = ""
            if isinstance(payload, dict):
                for item in payload.get("results") or []:
                    for comm in item.get("manufacturerCommunications") or []:
                        if str(comm.get("nhtsaIdNumber") or "") != nhtsa_id:
                            continue
                        summary = comm.get("summary") or ""
                        if len(summary) > len(api_summary):
                            api_summary = summary
                        for doc in comm.get("associatedDocuments") or []:
                            url = doc.get("url") or ""
                            if url:
                                documents.append({
                                    "url": url,
                                    "file_name": doc.get("fileName") or "",
                                    "mime_type": doc.get("mimeType") or "",
                                    "file_size": doc.get("fileSize"),
                                    "load_date": doc.get("loadDate") or "",
                                })
            # Preserve order and drop duplicate URLs.
            uniq = []
            seen = set()
            for doc in documents:
                if doc["url"] in seen:
                    continue
                seen.add(doc["url"])
                uniq.append(doc)
            docs[nhtsa_id] = {"documents": uniq, "api_summary": api_summary}
            if done % 400 == 0:
                print(f"tsb documents {done}/{len(ids)}", flush=True)
    out_tmp = path.with_suffix(".tmp.gz")
    with gzip.open(out_tmp, "wt", encoding="utf-8") as handle:
        for record in records:
            info = docs.get(str(record.get("nhtsa_id") or ""), {})
            documents = info.get("documents") or []
            record.setdefault("details", {})
            record["details"]["nhtsa_document_urls"] = [d["url"] for d in documents]
            record["details"]["nhtsa_documents"] = documents
            api_summary = info.get("api_summary") or ""
            if api_summary and len(api_summary) > len(record.get("summary") or ""):
                record["details"]["flat_file_summary"] = record.get("summary") or ""
                record["summary"] = api_summary
                stats["summary_extended"] += 1
            if documents:
                stats["with_pdf"] += 1
            else:
                stats["without_pdf"] += 1
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    out_tmp.replace(path)
    stats["ids"] = len(ids)
    stats["records"] = len(records)
    print(f"tsb documents attached {dict(stats)}", flush=True)
    return dict(stats)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=Path("/tmp/nhtsa-raw"))
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--skip-api", action="store_true")
    parser.add_argument("--skip-flat", action="store_true")
    parser.add_argument("--skip-documents", action="store_true")
    args = parser.parse_args()
    root = repo_root()
    out = dataset_dir() / "data" / "normalized"
    derived = dataset_dir() / "data" / "derived"
    coverage = dataset_dir() / "data" / "coverage"
    out.mkdir(parents=True, exist_ok=True)
    coverage.mkdir(parents=True, exist_ok=True)
    args.cache.mkdir(parents=True, exist_ok=True)
    generations = load_generations(root)
    print(f"loaded {len(generations)} generations", flush=True)

    for name, url in RCL_URL.items():
        download(url, args.cache / name)
    download(CMPL_URL, args.cache / "FLAT_CMPL.zip")
    download(INV_URL, args.cache / "FLAT_INV.zip")
    for period in TSB_PERIODS:
        name = f"TSBS_RECEIVED_{period}.zip"
        download(f"https://static.nhtsa.gov/odi/ffdd/tsbs/{name}", args.cache / name)
    download(CANADA_URL, args.cache / "vrdb_full_monthly.csv")
    download(UK_URL, args.cache / "RecallsFile.csv")
    download(KBA_URL, args.cache / "kba-cars.csv")
    # The Canada and UK files may already live beside an earlier manual download.
    for src, dest_name in (
        (Path("/tmp/nhtsa-intl/vrdb_full_monthly.csv"), "vrdb_full_monthly.csv"),
        (Path("/tmp/nhtsa-intl/RecallsFile.csv"), "RecallsFile.csv"),
        (Path("/tmp/nhtsa-intl/kba-cars.csv"), "kba-cars.csv"),
    ):
        dest = args.cache / dest_name
        if src.exists() and (not dest.exists() or dest.stat().st_size == 0):
            dest.write_bytes(src.read_bytes())

    audit: Counter = Counter()
    stats: dict = {"retrieved_date": RETRIEVED, "generations": len(generations)}
    if not args.skip_flat:
        recalls = JsonlGzip(out / "recalls.jsonl.gz")
        stats["recalls"] = parse_recalls(args.cache, recalls, generations, audit)
        recalls.close()
        stats["complaints"], _paths = parse_complaints(args.cache, out, generations, audit)
        investigations = JsonlGzip(out / "investigations.jsonl.gz")
        stats["investigations"] = parse_investigations(args.cache, investigations, generations, audit)
        investigations.close()
        tsbs = JsonlGzip(out / "manufacturer-communications.jsonl.gz")
        stats["manufacturer_communications"] = parse_tsbs(args.cache, tsbs, generations, audit)
        tsbs.close()
        canada = JsonlGzip(out / "canada-recalls.jsonl.gz")
        stats["canada"] = parse_canada(args.cache, canada, generations)
        canada.close()
        uk = JsonlGzip(out / "uk-recalls.jsonl.gz")
        stats["uk"] = parse_uk(args.cache, uk, generations)
        uk.close()
        kba = JsonlGzip(out / "kba-recalls.jsonl.gz")
        stats["kba"] = parse_kba(args.cache, kba, generations)
        kba.close()

    if not args.skip_api:
        pairs = discover_api_models(args.cache)
        stats["api_model_years"] = len(pairs)
        stats["api"] = fetch_vehicle_apis(args.cache, out, generations, pairs)
        safety = JsonlGzip(out / "safety-ratings.jsonl.gz")
        stats["safety_ratings"] = fetch_safety(safety, generations)
        safety.close()
        stats["api_vs_flat"] = compare_api(out, coverage / "api_vs_flat.json")

    tsb_path = out / "manufacturer-communications.jsonl.gz"
    if tsb_path.exists() and not args.skip_documents:
        stats["tsb_documents"] = attach_tsb_documents(args.cache, tsb_path)

    stats["failure_modes"] = derive(out, derived)
    sizes = {}
    for path in sorted(out.glob("*.gz")) + sorted(derived.glob("*")):
        sizes[str(path.relative_to(dataset_dir()))] = file_size(path)
    stats["output_bytes"] = sizes
    over = {k: v for k, v in sizes.items() if v > 50 * 1024 * 1024}
    stats["files_over_50mb"] = over
    # Audit of BMW model strings seen in the flat files.
    included = []
    excluded = []
    for (kind, model, keep), count in audit.items():
        row = {"dataset": kind, "model": model, "rows": count, "included": bool(keep)}
        (included if keep else excluded).append(row)
    (coverage / "model_audit_included.json").write_text(json.dumps(sorted(included, key=lambda r: -r["rows"]), indent=2))
    (coverage / "model_audit_excluded.json").write_text(json.dumps(sorted(excluded, key=lambda r: -r["rows"])[:400], indent=2))
    provenance = []
    for path in sorted(args.cache.glob("*")):
        if path.is_file() and path.suffix in {".zip", ".csv"}:
            provenance.append({
                "file": path.name,
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            })
    stats["source_files"] = provenance
    (coverage / "stats.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps({k: stats[k] for k in stats if k not in {"source_files"}}, indent=2)[:4000])
    if over:
        print("FILES OVER 50MB", over)


if __name__ == "__main__":
    main()
