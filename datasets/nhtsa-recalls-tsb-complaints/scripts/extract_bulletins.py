#!/usr/bin/env python3
"""Download NHTSA-hosted BMW manufacturer-communication PDFs and store text.

Raw PDFs stay in --cache (default /tmp/nhtsa-pdfs) and are not written into
the repository. Text is sharded JSONL under data/normalized/bulletin-text/.

    python3 datasets/nhtsa-recalls-tsb-complaints/scripts/extract_bulletins.py
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys

os.environ["OMP_THREAD_LIMIT"] = "1"
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

RETRIEVED = "2026-11-25"
UA = "vehicle-repair-kb/1.0 (NHTSA manufacturer-communication text extract)"
TEXT_MIN = 100
SHARD_DOCS = 400

SECTION_NAMES = [
    "SUBJECT",
    "MODEL",
    "SITUATION",
    "COMPLAINT",
    "CAUSE",
    "CORRECTION",
    "PROCEDURE",
    "PARTS INFORMATION",
    "WARRANTY INFORMATION",
    "CLAIM INFORMATION",
]
SECTION_RE = re.compile(
    r"(?m)^[ \t]*(" + "|".join(SECTION_NAMES) + r")\b[ \t]*$"
)
PART_RE = re.compile(r"\b(\d{2}\s+\d{2}\s+\d\s+\d{3}\s+\d{3})\b")
LABOR_RE = re.compile(r"\b(\d{2}\s+\d{2}\s+\d{3})\b")
DEFECT_SPACED_RE = re.compile(r"\b(\d{2}\s+\d{2}\s+\d{2}\s+\d{2}\s+\d{2})\b")
DEFECT_LINE_RE = re.compile(r"(?i)Defect Code:\s*([0-9][0-9 ]{6,24})")
TORQUE_RE = re.compile(
    r"(?i)\b(\d+(?:\.\d+)?)\s*(Nm|N·m|lb-ft|lb ft|ft-lbs|ft-lb)\b"
)
FAULT_LABEL_RE = re.compile(
    r"(?i)\b(?:FC|fault(?:\s+codes?)?)\s*[:\-]?\s*([0-9A-F]{4,6})\b"
)
FAULT_LINE_RE = re.compile(
    r"(?m)^[ \t]*[•\-\*]?\s*([0-9A-F]{4,6})\s+[A-Za-z]"
)
STEP_RE = re.compile(r"(?m)^[ \t]*(\d{1,2})[\.\)]\s+(\S.*)$")


def dataset_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def load_documents(source: Path) -> dict[str, dict]:
    docs: dict[str, dict] = {}
    with gzip.open(source, "rt", encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            details = record.get("details") or {}
            documents = details.get("nhtsa_documents") or []
            if not documents and details.get("nhtsa_document_urls"):
                documents = [{"url": url} for url in details["nhtsa_document_urls"]]
            for doc in documents:
                url = (doc.get("url") or "").strip()
                if not url:
                    continue
                slot = docs.get(url)
                if slot is None:
                    slot = {
                        "document_url": url,
                        "file_name": doc.get("file_name") or url.rsplit("/", 1)[-1],
                        "mime_type": doc.get("mime_type") or "",
                        "file_size_reported": doc.get("file_size"),
                        "nhtsa_ids": [],
                        "tsb_document_ids": [],
                        "nhtsa_summaries": [],
                        "applicability": [],
                        "components": [],
                        "component_groups": [],
                        "_seen": set(),
                    }
                    docs[url] = slot
                if record.get("nhtsa_id") and record["nhtsa_id"] not in slot["nhtsa_ids"]:
                    slot["nhtsa_ids"].append(record["nhtsa_id"])
                tsb = record.get("tsb_document_id") or ""
                if tsb and tsb not in slot["tsb_document_ids"]:
                    slot["tsb_document_ids"].append(tsb)
                summary = (record.get("summary") or "").strip()
                if summary and summary not in slot["nhtsa_summaries"]:
                    slot["nhtsa_summaries"].append(summary)
                component = record.get("component") or ""
                if component and component not in slot["components"]:
                    slot["components"].append(component)
                group = record.get("component_group") or ""
                if group and group not in slot["component_groups"]:
                    slot["component_groups"].append(group)
                key = (
                    record.get("model"),
                    record.get("model_year"),
                    record.get("series"),
                    record.get("badge"),
                    tuple(record.get("generation_candidates") or []),
                    record.get("generation_resolution"),
                    group,
                )
                if key not in slot["_seen"]:
                    slot["_seen"].add(key)
                    slot["applicability"].append({
                        "model": record.get("model"),
                        "model_year": record.get("model_year"),
                        "series": record.get("series"),
                        "badge": record.get("badge"),
                        "generation": record.get("generation"),
                        "generation_candidates": record.get("generation_candidates") or [],
                        "generation_resolution": record.get("generation_resolution"),
                        "component_group": group,
                    })
    for slot in docs.values():
        slot.pop("_seen", None)
    return docs


def cache_path(cache: Path, url: str) -> Path:
    name = url.rsplit("/", 1)[-1]
    digest = hashlib.sha1(url.encode()).hexdigest()[:10]
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", name)[:80]
    return cache / f"{digest}-{safe}"


def download(url: str, dest: Path) -> str | None:
    if dest.exists() and dest.stat().st_size > 1000 and dest.read_bytes()[:4] == b"%PDF":
        return None
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    last = "download failed"
    for _ in range(3):
        try:
            req = Request(url, headers={"User-Agent": UA})
            with urlopen(req, timeout=90) as resp:
                data = resp.read()
            if not data.startswith(b"%PDF"):
                last = f"not a pdf ({len(data)} bytes)"
                continue
            tmp.write_bytes(data)
            tmp.replace(dest)
            return None
        except HTTPError as exc:
            last = f"HTTP {exc.code}"
        except (URLError, TimeoutError, OSError) as exc:
            last = str(exc)
    if tmp.exists():
        tmp.unlink()
    return last


def pdftotext(path: Path) -> str:
    result = subprocess.run(
        ["pdftotext", "-layout", "-q", str(path), "-"],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace")[:300] or "pdftotext failed")
    return result.stdout.decode("utf-8", "replace")


def page_count(path: Path) -> int:
    result = subprocess.run(["pdfinfo", str(path)], check=False, capture_output=True, text=True)
    for line in result.stdout.splitlines():
        if line.startswith("Pages:"):
            try:
                return int(line.split()[1])
            except (IndexError, ValueError):
                return 0
    return 0


def ocr_pdf(path: Path, work: Path, max_pages: int = 12) -> tuple[str, int, str]:
    """OCR up to max_pages. Returns text, pages read, and a note if truncated or timed out."""
    work.mkdir(parents=True, exist_ok=True)
    prefix = work / path.stem
    rendered = subprocess.run(
        ["pdftoppm", "-png", "-r", "120", "-f", "1", "-l", str(max_pages), str(path), str(prefix)],
        check=False,
        capture_output=True,
        timeout=90,
    )
    if rendered.returncode != 0:
        raise RuntimeError(rendered.stderr.decode("utf-8", "replace")[:300] or "pdftoppm failed")
    images = sorted(work.glob(prefix.name + "-*.png"))
    pages = []
    note = ""
    total = page_count(path)
    if total > max_pages:
        note = f"ocr truncated to {max_pages} of {total} pages"
    for image in images:
        try:
            result = subprocess.run(
                ["tesseract", str(image), "stdout", "--psm", "6", "--oem", "1"],
                check=False,
                capture_output=True,
                timeout=45,
                env={**os.environ, "OMP_THREAD_LIMIT": "1"},
            )
        except subprocess.TimeoutExpired:
            note = (note + "; " if note else "") + f"tesseract timeout on {image.name}"
            image.unlink(missing_ok=True)
            continue
        if result.returncode != 0:
            note = (note + "; " if note else "") + (result.stderr.decode("utf-8", "replace")[:200] or "tesseract failed")
        else:
            pages.append(result.stdout.decode("utf-8", "replace"))
        image.unlink(missing_ok=True)
    return "\n\n".join(pages), len(pages), note


def sections(text: str) -> dict[str, str]:
    matches = list(SECTION_RE.finditer(text))
    found: dict[str, str] = {}
    for index, match in enumerate(matches):
        name = match.group(1).upper()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if name not in found and body:
            found[name] = body
    return found


def procedure_steps(body: str) -> list[dict]:
    steps = []
    for match in STEP_RE.finditer(body):
        number = int(match.group(1))
        if number > 40:
            continue
        line = match.group(2).strip()
        if line:
            steps.append({"number": number, "text": line})
    return steps


def part_rows(body: str) -> list[dict]:
    rows = []
    seen = set()
    for line in body.splitlines():
        match = PART_RE.search(line)
        if not match:
            continue
        raw = re.sub(r"\s+", " ", match.group(1)).strip()
        if raw in seen:
            continue
        seen.add(raw)
        description = line[match.end():].strip(" \t-|")
        rows.append({"part_number": raw, "description": description})
    return rows


def labor_rows(body: str) -> list[dict]:
    rows = []
    seen = set()
    for line in body.splitlines():
        if "labor" not in line.lower() and not LABOR_RE.search(line):
            continue
        for match in LABOR_RE.finditer(line):
            code = match.group(1)
            if code in seen:
                continue
            seen.add(code)
            rows.append({"labor_operation": code, "line": line.strip()[:240]})
    return rows


def defect_codes(body: str) -> list[str]:
    found = []
    for match in DEFECT_LINE_RE.finditer(body):
        code = re.sub(r"\s+", " ", match.group(1)).strip()
        if code and code not in found:
            found.append(code)
    for match in DEFECT_SPACED_RE.finditer(body):
        code = match.group(1)
        if code not in found:
            found.append(code)
    return found


def fault_codes(text: str, situation: str) -> list[str]:
    found = []
    for source in (situation, text):
        for match in FAULT_LABEL_RE.finditer(source):
            code = match.group(1).upper()
            if code not in found:
                found.append(code)
    for match in FAULT_LINE_RE.finditer(situation):
        code = match.group(1).upper()
        if code not in found:
            found.append(code)
    return found


def torque_values(text: str) -> list[dict]:
    rows = []
    seen = set()
    for match in TORQUE_RE.finditer(text):
        raw = f"{match.group(1)} {match.group(2)}"
        if raw.lower() in seen:
            continue
        seen.add(raw.lower())
        start = max(0, match.start() - 80)
        end = min(len(text), match.end() + 80)
        rows.append({"value": raw, "context": " ".join(text[start:end].split())})
    return rows


def parse_text(text: str) -> dict:
    found = sections(text)
    situation = found.get("SITUATION") or found.get("COMPLAINT") or ""
    cause = found.get("CAUSE") or ""
    procedure_body = found.get("PROCEDURE") or found.get("CORRECTION") or ""
    parts_body = found.get("PARTS INFORMATION") or text
    warranty = found.get("WARRANTY INFORMATION") or found.get("CLAIM INFORMATION") or ""
    return {
        "subject": (found.get("SUBJECT") or "").split("\n", 1)[0].strip()[:400],
        "symptoms": situation,
        "cause": cause,
        "correction": found.get("CORRECTION") or "",
        "procedure_text": procedure_body,
        "procedure_steps": procedure_steps(procedure_body),
        "part_numbers": part_rows(parts_body),
        "torque_values": torque_values(text),
        "labor_operations": labor_rows(warranty),
        "defect_codes": defect_codes(warranty),
        "fault_codes": fault_codes(text, situation),
        "sections_found": sorted(found),
    }


def text_record(path: Path, text: str, method: str, ocr_pages: int, error: str, pages: int) -> dict:
    return {
        "text": text,
        "text_chars": len(text.strip()),
        "extraction": method,
        "ocr_pages": ocr_pages,
        "page_count": pages,
        "extract_error": error,
        "parsed": parse_text(text) if len(text.strip()) >= TEXT_MIN else {},
    }


def pdftotext_one(path: Path) -> dict:
    try:
        text = pdftotext(path)
        error = ""
    except RuntimeError as exc:
        text = ""
        error = str(exc)
    return text_record(path, text, "pdftotext", 0, error, page_count(path) if not error else 0)


def ocr_one(path: Path, work: Path, prior: dict) -> dict:
    try:
        text, ocr_pages, note = ocr_pdf(path, work / path.stem)
    except (RuntimeError, subprocess.TimeoutExpired) as exc:
        prior["extract_error"] = str(exc)[:300]
        return prior
    if len(text.strip()) > prior["text_chars"]:
        updated = text_record(path, text, "ocr", ocr_pages, note, prior["page_count"] or page_count(path))
        return updated
    prior["extract_error"] = note or prior.get("extract_error") or "ocr produced no additional text"
    prior["ocr_pages"] = ocr_pages
    return prior


def write_shards(records: list[dict], out_dir: Path) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("part-*.jsonl.gz"):
        old.unlink()
    shards = []
    handle = None
    count = 0
    shard_index = -1
    path = None
    for record in records:
        if count % SHARD_DOCS == 0:
            if handle:
                handle.close()
            shard_index += 1
            path = out_dir / f"part-{shard_index:03d}.jsonl.gz"
            handle = gzip.open(path, "wt", encoding="utf-8")
            shards.append({"file": str(path), "documents": 0})
        handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
        shards[-1]["documents"] += 1
        count += 1
    if handle:
        handle.close()
    for shard in shards:
        shard["bytes"] = Path(shard["file"]).stat().st_size
        shard["file"] = str(Path(shard["file"]).relative_to(dataset_dir()))
    return shards


def candidates(label: str) -> frozenset[str]:
    if not label or label in {"unknown_year", "unresolved", "multi_series"}:
        return frozenset()
    return frozenset(part for part in label.split("|") if part)


def link_bulletins(records: list[dict], derived: Path) -> dict:
    exact: dict[tuple, list[str]] = defaultdict(list)
    overlap: dict[tuple, list[str]] = defaultdict(list)
    for record in records:
        if record.get("extract_error") and not record.get("text"):
            continue
        bulletin_id = record["nhtsa_ids"][0] if record["nhtsa_ids"] else record["document_url"]
        pointer = bulletin_id
        seen_exact = set()
        seen_overlap = set()
        for item in record["applicability"]:
            if item.get("series") not in {"3-series", "5-series"}:
                continue
            gens = item.get("generation_candidates") or []
            badge = item.get("badge") or "unspecified"
            group = item.get("component_group") or ""
            if not gens or not group:
                continue
            gen_set = frozenset(gens)
            label = "|".join(gens) if len(gens) > 1 else gens[0]
            key = (item["series"], label, badge, group)
            if key not in seen_exact:
                seen_exact.add(key)
                if pointer not in exact[key]:
                    exact[key].append(pointer)
            # Also index by each single generation so a unique bucket can see
            # a bulletin whose only candidate is that generation.
            for gen in gens:
                one = (item["series"], gen, badge, group)
                if one == key or one in seen_exact:
                    continue
                seen_overlap.add(one)
                if pointer not in overlap[one]:
                    overlap[one].append(pointer)
        # unspecified-badge bulletins also attach to every badge of that
        # series/generation/component via the overlap map, not the exact map.
        if any((item.get("badge") or "unspecified") == "unspecified" for item in record["applicability"]):
            for item in record["applicability"]:
                if (item.get("badge") or "unspecified") != "unspecified":
                    continue
                if item.get("series") not in {"3-series", "5-series"}:
                    continue
                group = item.get("component_group") or ""
                for gen in item.get("generation_candidates") or []:
                    key = (item["series"], gen, "unspecified", group)
                    if pointer not in overlap[key]:
                        overlap[key].append(pointer)

    def annotate(path: Path) -> int:
        if not path.exists():
            return 0
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
            fields = list(rows[0].keys()) if rows else []
        for extra in ("linked_bulletin_count", "linked_bulletin_match", "example_linked_bulletin_ids"):
            if extra not in fields:
                fields.append(extra)
        linked = 0
        for row in rows:
            gens = candidates(row.get("generation") or "")
            badge = row.get("badge") or ""
            group = row.get("component_group") or ""
            series = row.get("series") or ""
            ids: list[str] = []
            match = ""
            if len(gens) == 1:
                key = (series, next(iter(gens)), badge, group)
                if exact.get(key):
                    ids = exact[key]
                    match = "exact"
                elif overlap.get(key):
                    ids = overlap[key]
                    match = "overlap"
            else:
                label = row.get("generation") or ""
                key = (series, label, badge, group)
                if exact.get(key):
                    ids = exact[key]
                    match = "exact"
            # Unspecified-badge bulletins apply across badges of that generation.
            if not ids and len(gens) == 1:
                generic = (series, next(iter(gens)), "unspecified", group)
                if overlap.get(generic):
                    ids = overlap[generic]
                    match = "series_level"
            row["linked_bulletin_count"] = str(len(ids))
            row["linked_bulletin_match"] = match
            row["example_linked_bulletin_ids"] = "|".join(ids[:8])
            if ids:
                linked += 1
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        return linked

    derived.mkdir(parents=True, exist_ok=True)
    link_path = derived / "failure_mode_bulletin_links.jsonl.gz"
    with gzip.open(link_path, "wt", encoding="utf-8") as handle:
        keys = set(exact) | set(overlap)
        for key in sorted(keys):
            handle.write(json.dumps({
                "series": key[0],
                "generation": key[1],
                "badge": key[2],
                "component_group": key[3],
                "exact_bulletin_ids": exact.get(key, []),
                "overlap_bulletin_ids": overlap.get(key, []),
            }, ensure_ascii=False) + "\n")
    notable = annotate(derived / "known_failure_modes_notable.csv")
    full = annotate(derived / "known_failure_modes.csv")
    return {
        "link_rows": len(set(exact) | set(overlap)),
        "notable_buckets_linked": notable,
        "failure_mode_rows_linked": full,
        "link_file": str(link_path.relative_to(dataset_dir())),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=Path("/tmp/nhtsa-pdfs"))
    parser.add_argument("--download-workers", type=int, default=12)
    parser.add_argument("--ocr-workers", type=int, default=8)
    args = parser.parse_args()
    root = dataset_dir()
    source = root / "data" / "normalized" / "manufacturer-communications.jsonl.gz"
    out_dir = root / "data" / "normalized" / "bulletin-text"
    coverage = root / "data" / "coverage"
    args.cache.mkdir(parents=True, exist_ok=True)
    # Refuse to park PDFs inside the repository.
    if root in args.cache.resolve().parents or args.cache.resolve() == root:
        raise SystemExit("Refusing to store PDFs inside the repository")
    docs = load_documents(source)
    print(f"unique pdfs {len(docs)}", flush=True)
    failures = []

    def fetch(url: str) -> tuple[str, str | None]:
        return url, download(url, cache_path(args.cache, url))

    done = 0
    with ThreadPoolExecutor(max_workers=args.download_workers) as pool:
        futures = [pool.submit(fetch, url) for url in docs]
        for fut in as_completed(futures):
            done += 1
            url, error = fut.result()
            if error:
                failures.append({
                    "document_url": url,
                    "nhtsa_ids": docs[url]["nhtsa_ids"],
                    "stage": "download",
                    "error": error,
                })
            if done % 200 == 0:
                print(f"downloaded {done}/{len(docs)} failures {len(failures)}", flush=True)
    print(f"download done failures {len(failures)}", flush=True)

    work = args.cache / "ocr"
    records_by_url: dict[str, dict] = {}
    ocr_count = 0
    empty_after = 0
    pending = [(url, cache_path(args.cache, url)) for url in docs if cache_path(args.cache, url).exists()]
    print(f"pdftotext {len(pending)}", flush=True)

    def run_text(item: tuple[str, Path]) -> tuple[str, dict]:
        url, path = item
        try:
            return url, pdftotext_one(path)
        except Exception as exc:  # noqa: BLE001
            return url, text_record(path, "", "pdftotext", 0, str(exc)[:300], 0)

    done = 0
    needs_ocr: list[tuple[str, Path]] = []
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(run_text, item) for item in pending]
        for fut in as_completed(futures):
            done += 1
            url, extracted = fut.result()
            records_by_url[url] = extracted
            if extracted["text_chars"] < TEXT_MIN:
                needs_ocr.append((url, cache_path(args.cache, url)))
            if done % 400 == 0:
                print(f"pdftotext {done}/{len(pending)} need_ocr {len(needs_ocr)}", flush=True)
    print(f"pdftotext done need_ocr {len(needs_ocr)}", flush=True)

    def run_ocr(item: tuple[str, Path]) -> tuple[str, dict]:
        url, path = item
        try:
            return url, ocr_one(path, work, records_by_url[url])
        except Exception as exc:  # noqa: BLE001
            prior = records_by_url[url]
            prior["extract_error"] = str(exc)[:300]
            return url, prior

    done = 0
    with ThreadPoolExecutor(max_workers=args.ocr_workers) as pool:
        futures = [pool.submit(run_ocr, item) for item in needs_ocr]
        for fut in as_completed(futures):
            done += 1
            url, extracted = fut.result()
            records_by_url[url] = extracted
            if done % 25 == 0:
                print(f"ocr {done}/{len(needs_ocr)}", flush=True)

    records = []
    for url, extracted in records_by_url.items():
        meta = docs[url]
        if extracted["extraction"] == "ocr":
            ocr_count += 1
        if extracted["text_chars"] < TEXT_MIN:
            empty_after += 1
            failures.append({
                "document_url": url,
                "nhtsa_ids": meta["nhtsa_ids"],
                "stage": "empty_text",
                "error": extracted.get("extract_error") or "text still below minimum after pdftotext/ocr",
                "text_chars": extracted["text_chars"],
                "extraction": extracted["extraction"],
            })
        records.append({
            "retrieved_date": RETRIEVED,
            "nhtsa_ids": meta["nhtsa_ids"],
            "tsb_document_ids": meta["tsb_document_ids"],
            "document_url": url,
            "file_name": meta["file_name"],
            "nhtsa_summary": meta["nhtsa_summaries"][0] if meta["nhtsa_summaries"] else "",
            "components": meta["components"],
            "component_groups": meta["component_groups"],
            "applicability": meta["applicability"],
            **extracted,
        })

    records.sort(key=lambda row: (row["nhtsa_ids"][0] if row["nhtsa_ids"] else "", row["document_url"]))
    shards = write_shards(records, out_dir)
    fail_path = coverage / "bulletin_extract_failures.jsonl"
    with fail_path.open("w", encoding="utf-8") as handle:
        for row in failures:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    links = link_bulletins(records, root / "data" / "derived")
    parsed_counts = {
        "with_symptoms": sum(1 for row in records if (row.get("parsed") or {}).get("symptoms")),
        "with_cause": sum(1 for row in records if (row.get("parsed") or {}).get("cause")),
        "with_procedure_steps": sum(1 for row in records if (row.get("parsed") or {}).get("procedure_steps")),
        "with_procedure_text": sum(1 for row in records if (row.get("parsed") or {}).get("procedure_text")),
        "with_part_numbers": sum(1 for row in records if (row.get("parsed") or {}).get("part_numbers")),
        "with_torque": sum(1 for row in records if (row.get("parsed") or {}).get("torque_values")),
        "with_labor": sum(1 for row in records if (row.get("parsed") or {}).get("labor_operations")),
        "with_fault_codes": sum(1 for row in records if (row.get("parsed") or {}).get("fault_codes")),
        "with_defect_codes": sum(1 for row in records if (row.get("parsed") or {}).get("defect_codes")),
    }
    summary = {
        "retrieved_date": RETRIEVED,
        "pdfs_listed": len(docs),
        "pdfs_extracted": len(records),
        "ocr_documents": ocr_count,
        "empty_after_ocr": empty_after,
        "failures": len(failures),
        "shards": shards,
        "parsed": parsed_counts,
        "links": links,
    }
    (coverage / "bulletin_extract_stats.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
