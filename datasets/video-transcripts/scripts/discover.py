"""Find BMW 3/5 Series repair videos and verify each one with YouTube oEmbed.

Search uses the public YouTube results HTML (ytInitialData). That page still
returns titles, channels, and durations from this environment. Player and
caption endpoints do not; see fetch_transcripts.py.
"""

from __future__ import annotations

import json
import re
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

from common import (
    CACHE,
    TODAY,
    VIDEO_ID_RE,
    ensure_dirs,
    http_get,
    http_json,
    load_catalog_videos,
    load_generations,
    norm_channel,
    oembed_url,
    watch_url,
)

# Parts-specialist and shop channels already used as `specialist` in makes/bmw,
# plus the same publishers under the channel name oEmbed returns.
SPECIALIST_CHANNELS = {
    "fcp euro",
    "fcp euro media",
    "pelican parts",
    "ecs tuning",
    "kies motorsports",
    "shoplifetv",
    "shop life tv",
    "trq",
    "m539 restorations",
    "obsessed garage",
    "e39source",
    "de euroworks",
    "carmine s import service",
    "turner motorsport",
    "bimmerworld",
    "deutsche auto parts",
    "bavarian autosport",
}

OFFICIAL_CHANNELS = {
    "bmw",
    "bmw usa",
    "bmw group",
    "bmw classic",
    "bmw m",
    "bmw north america",
    "bmw of north america",
}

HARD_EXCLUDE_RE = re.compile(
    r"\b("
    r"for sale|reaction|compilation|lego|forza|beamng|gta|asmr|music video|"
    r"shorts|unboxing|test drive|\bpov\b|exhaust note|startup sound|cold start|"
    r"0-60|drag race|track day|car wash|detailing|wrap\b|top 10|top 5"
    r")\b",
    re.I,
)
PROCEDURE_RE = re.compile(
    r"\b("
    r"how to|diy|replacement|replace|replacing|install|installation|removal|"
    r"remove|removing|overhaul|rebuild|tutorial|walkthrough|guide|service|"
    r"change|changing|swap|repair|bleed|bleeding|flush|adjust|adjustment|"
    r"overhaul|rebuilt|fix"
    r")\b",
    re.I,
)
STRONG_PROCEDURE_RE = re.compile(
    r"\b(how to|diy|replacement|replace|install|removal|overhaul|rebuild|walkthrough|tutorial)\b",
    re.I,
)
NON_TARGET_RE = re.compile(
    r"\b("
    r"x1|x3|x4|x5|x6|x7|1[\s-]?series|2[\s-]?series|4[\s-]?series|6[\s-]?series|"
    r"7[\s-]?series|8[\s-]?series|z3|z4|z8|"
    r"e24|e31|e32|e38|e53|e63|e64|e65|e66|e70|e71|e72|e82|e83|e84|e85|e86|e87|e88|e89|"
    r"f01|f02|f06|f12|f13|f15|f16|f20|f22|f23|f25|f26|f32|f33|f36|"
    r"g01|g02|g05|g06|g07|g11|g12|g14|g15|g16|g22|g23|g26|g29|g42"
    r")\b",
    re.I,
)
# F07, F10, F11, and F18 stay out of this list: generation.yaml files them as
# 5 Series. G30, G31, G38, F90, G60, G61, G90, and G99 are targets as well.

BMW_RE = re.compile(r"\bbmw\b", re.I)
SERIES_RE = re.compile(r"\b([35])\s*-?\s*series\b", re.I)
MODEL_RE = re.compile(
    r"\b(?:m3|m5|i5|m340i|m550i|"
    r"3(?:1[6-8]|2[0-8]|3[0-5]|4[0])[a-z]{0,3}|"
    r"5(?:1[8]|2[0-8]|3[0-5]|4[05]|5[05])[a-z]{0,3})\b",
    re.I,
)


def generation_index(generations: list[dict]) -> dict:
    chassis_to_gen = {}
    engines = []
    for gen in generations:
        for code in gen["chassis_codes"]:
            chassis_to_gen[code.upper()] = gen
        for code in gen["engines"]:
            engines.append((code, gen))
    engines.sort(key=lambda item: len(item[0]), reverse=True)
    return {"chassis": chassis_to_gen, "engines": engines}


def chassis_pattern(generations: list[dict]) -> re.Pattern:
    codes = sorted({c.upper() for g in generations for c in g["chassis_codes"]}, key=len, reverse=True)
    return re.compile(r"\b(" + "|".join(codes) + r")\b", re.I)


def engine_pattern(generations: list[dict]) -> re.Pattern:
    # Match catalog codes and the family prefix (letter + two digits) so a
    # title that says "N55" still hits the N55 entry. Longer codes win later
    # because finditer is scanned longest-first by the caller.
    families = set()
    for gen in generations:
        for code in gen["engines"]:
            families.add(code.upper())
            match = re.match(r"^[A-Z]\d{2}", code.upper())
            if match:
                families.add(match.group(0))
    codes = sorted(families, key=len, reverse=True)
    return re.compile(r"\b(" + "|".join(codes) + r")\b", re.I)


def parse_duration(text: str | None) -> int | None:
    if not text or not re.fullmatch(r"\d{1,2}:\d{2}(?::\d{2})?", text.strip()):
        return None
    parts = [int(part) for part in text.strip().split(":")]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return None


def extract_yt_initial_data(html: str) -> dict | None:
    marker = "ytInitialData"
    pos = html.find(marker)
    if pos < 0:
        return None
    start = html.find("{", pos)
    if start < 0:
        return None
    depth = 0
    for index, char in enumerate(html[start:], start):
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(html[start : index + 1])
                except json.JSONDecodeError:
                    return None
    return None


def iter_video_renderers(node):
    if isinstance(node, dict):
        if "videoRenderer" in node and isinstance(node["videoRenderer"], dict):
            yield node["videoRenderer"]
        for value in node.values():
            yield from iter_video_renderers(value)
    elif isinstance(node, list):
        for value in node:
            yield from iter_video_renderers(value)


def renderer_title(renderer: dict) -> str:
    title = renderer.get("title") or {}
    if "runs" in title:
        return "".join(part.get("text") or "" for part in title["runs"])
    return title.get("simpleText") or ""


def renderer_owner(renderer: dict) -> str:
    owner = renderer.get("ownerText") or {}
    if "runs" in owner:
        return "".join(part.get("text") or "" for part in owner["runs"])
    return owner.get("simpleText") or ""


def search_query(query: str) -> list[dict]:
    cache_path = CACHE / "search" / (re.sub(r"[^a-z0-9]+", "-", query.lower()).strip("-")[:120] + ".json")
    if cache_path.exists():
        return json.loads(cache_path.read_text())
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
    html = http_get(url, timeout=40).decode("utf-8", "replace")
    data = extract_yt_initial_data(html)
    found = []
    seen = set()
    if data:
        for renderer in iter_video_renderers(data):
            video_id = renderer.get("videoId")
            if not isinstance(video_id, str) or not VIDEO_ID_RE.match(video_id) or video_id in seen:
                continue
            seen.add(video_id)
            length = (renderer.get("lengthText") or {}).get("simpleText")
            found.append(
                {
                    "video_id": video_id,
                    "search_title": renderer_title(renderer),
                    "search_channel": renderer_owner(renderer),
                    "duration_text": length,
                    "duration_seconds": parse_duration(length),
                    "query": query,
                    "search_url": url,
                }
            )
    cache_path.write_text(json.dumps(found))
    return found


def build_queries(generations: list[dict]) -> list[str]:
    procedures = {
        "e21": ["oil change", "valve adjustment", "brake job", "water pump", "clutch replacement", "cooling system", "suspension", "fuel pump", "timing chain", "carburetor", "distributor", "wheel bearing"],
        "e30": ["oil change", "timing belt", "water pump", "valve cover gasket", "cooling system", "brake job", "clutch", "window regulator", "suspension", "differential fluid", "fuel pump", "head gasket"],
        "e36": ["cooling system", "water pump", "vanos", "oil change", "valve cover gasket", "brakes", "window regulator", "rear trailing arm bushings", "clutch", "suspension", "differential", "radiator"],
        "e46": ["oil change", "valve cover gasket", "cooling system", "expansion tank", "vanos", "disa", "control arm", "brakes", "window regulator", "ccv", "subframe reinforcement", "spark plugs"],
        "e90": ["oil change", "oil filter housing gasket", "valve cover gasket", "water pump", "vanos solenoid", "injector", "hpfp", "ignition coil", "battery registration", "brakes", "charge pipe", "eccentric shaft sensor"],
        "f30": ["oil change", "oil filter housing gasket", "valve cover gasket", "timing chain", "water pump", "charge pipe", "brakes", "battery", "spark plugs", "coolant", "ignition coil", "front control arm"],
        "g20": ["oil change", "brake job", "spark plugs", "battery", "oil filter housing", "valve cover gasket", "coolant", "transmission service", "differential fluid", "cabin filter", "b58", "charge pipe"],
        "e12": ["oil change", "brake job", "cooling system", "clutch", "suspension", "valve adjustment", "water pump", "fuel pump", "timing chain", "carburetor", "wheel bearing", "distributor"],
        "e28": ["oil change", "timing belt", "brake job", "cooling system", "valve adjustment", "suspension", "clutch", "differential", "water pump", "fuel system", "m5", "wheel bearing"],
        "e34": ["oil change", "cooling system", "vanos", "valve cover gasket", "water pump", "brakes", "window regulator", "suspension", "timing chain", "differential", "radiator", "clutch"],
        "e39": ["oil change", "cooling system", "valve cover gasket", "vanos", "disa", "window regulator", "brakes", "expansion tank", "control arm", "fan clutch", "ccv", "subframe"],
        "e60": ["oil change", "valve cover gasket", "oil filter housing gasket", "disa", "water pump", "brakes", "battery", "transmission mechatronic", "alternator", "parking brake", "vanos", "rod bearings"],
        "f10": ["oil change", "oil filter housing gasket", "valve cover gasket", "timing chain", "water pump", "brakes", "battery registration", "coolant", "charge pipe", "valve stem seals", "air suspension", "spark plugs"],
        "g30": ["oil change", "oil filter housing gasket", "coolant", "brakes", "battery", "spark plugs", "transfer case", "differential", "transmission fluid", "charge pipe", "valve cover", "b58"],
        "g60": ["oil change", "brake service", "12v battery", "coolant", "cabin filter", "warning light", "parking brake", "service", "hybrid", "wiper blades", "tire change", "software update"],
    }
    engine_queries = [
        "BMW M20 timing belt",
        "BMW M30 timing chain",
        "BMW M50 vanos",
        "BMW M52 valve cover gasket",
        "BMW M54 oil change DIY",
        "BMW M54 DISA valve",
        "BMW M62 valley pan",
        "BMW S54 rod bearing",
        "BMW S62 valve cover",
        "BMW N52 valve cover gasket",
        "BMW N54 HPFP replacement",
        "BMW N54 injector replacement",
        "BMW N55 oil filter housing gasket",
        "BMW N55 valve cover gasket",
        "BMW N20 timing chain",
        "BMW N26 valve cover",
        "BMW N62 valve cover gasket",
        "BMW N63 valve stem seals",
        "BMW B46 oil change",
        "BMW B48 oil filter housing",
        "BMW B58 oil filter housing gasket",
        "BMW B58 spark plugs",
        "BMW S55 charge pipe",
        "BMW S58 oil change",
        "BMW S85 rod bearings",
        "BMW S65 rod bearings",
        "BMW M57 glow plug",
        "BMW N47 timing chain",
    ]
    queries = []
    for gen in generations:
        folder = gen["folder"]
        primary = gen["chassis_codes"][0] if gen["chassis_codes"] else folder.upper()
        for procedure in procedures.get(folder, []):
            queries.append(f"BMW {primary} {procedure}")
        queries.append(f"FCP Euro BMW {primary}")
        queries.append(f"Pelican Parts BMW {primary}")
        if folder in {"e46", "e90", "e39", "e60", "f30", "f10", "g20", "g30"}:
            queries.append(f"ECS Tuning BMW {primary}")
            queries.append(f"ShopLifeTV BMW {primary}")
    queries.extend(engine_queries)
    # Preserve order, drop duplicates.
    seen = set()
    unique = []
    for query in queries:
        key = query.lower()
        if key not in seen:
            seen.add(key)
            unique.append(query)
    return unique


def _e12_cue_is_chassis(text: str) -> bool:
    """E12 is both the 1972–1981 5 Series and a common external-Torx size.

    Count it as a chassis only when the same cue also names the car. Tool
    talk ("an E12 socket", "E12 and E14") does not.
    """
    car = re.search(r"\bbmw\b|5[\s-]?series|\b5(?:18|20|25|28|30)i?\b|\bchassis\b|\bsedan\b", text or "", re.I)
    return bool(car)


def mentions_target_chassis(text: str, chassis_re: re.Pattern) -> list[str]:
    found = []
    for match in chassis_re.finditer(text or ""):
        code = match.group(1).upper()
        if code == "E12" and not _e12_cue_is_chassis(text or ""):
            continue
        tail = (text or "")[match.end() : match.end() + 18]
        if re.match(r"\s*(?:torx|socket|bit|bolt|wrench|external|screw)", tail, re.I):
            continue
        if code not in found:
            found.append(code)
    return sorted(found)


def mentions_engines(text: str, engine_re: re.Pattern) -> list[str]:
    found = []
    for match in engine_re.finditer(text or ""):
        code = match.group(1).upper()
        if code not in found:
            found.append(code)
    return found


def title_is_repair(title: str, chassis_re: re.Pattern, engine_re: re.Pattern) -> tuple[bool, str]:
    if not title or len(title) < 8:
        return False, "title too short"
    if HARD_EXCLUDE_RE.search(title):
        return False, "excluded topic in title"
    if not PROCEDURE_RE.search(title) and not STRONG_PROCEDURE_RE.search(title):
        # FCP/Pelican channel searches sometimes title a job without those words
        # ("BMW E46 Front End"). Require a procedure word for inclusion.
        return False, "no repair procedure word in title"
    chassis = mentions_target_chassis(title, chassis_re)
    engines = mentions_engines(title, engine_re)
    series = SERIES_RE.search(title)
    model = MODEL_RE.search(title)
    bmw = BMW_RE.search(title)
    non_target = NON_TARGET_RE.search(title)
    if non_target and not chassis:
        return False, "title names a chassis outside the 3/5 Series"
    # F10/F11/F07 are targets but the regex above does not treat them as
    # non-target. G30 etc. neither.
    if chassis:
        return True, "title names a catalog chassis and a procedure"
    if series and (bmw or model):
        return True, "title names the 3 or 5 Series and a procedure"
    if model and bmw:
        return True, "title names a 3/5 Series model and a procedure"
    if engines and bmw:
        return True, "title names a catalog engine family and a procedure"
    return False, "title does not tie the procedure to a 3/5 Series chassis, model, or catalog engine"


def channel_tier(channel: str, catalog_tiers: dict[str, str]) -> tuple[str, str]:
    key = norm_channel(channel)
    if key in OFFICIAL_CHANNELS:
        return "official_oem", "oEmbed author_name matches a BMW Group channel name."
    if key in catalog_tiers:
        tier = catalog_tiers[key]
        return tier, f"Channel already filed as {tier} in makes/bmw videos.yaml."
    if key in SPECIALIST_CHANNELS:
        return "specialist", "Channel name is a BMW parts specialist or shop publisher."
    return "community", "Independent channel. Kept because the oEmbed title names a 3/5 Series repair procedure."


def passes_duration(tier: str, duration: int | None) -> bool:
    if duration is None:
        return False
    if duration > 4 * 3600:
        return False
    if tier in {"specialist", "official_oem"}:
        return duration >= 90
    return duration >= 240


def fetch_oembed(video_id: str) -> dict:
    path = CACHE / "oembed" / f"{video_id}.json"
    if path.exists():
        return json.loads(path.read_text())
    url = oembed_url(video_id)
    try:
        payload = http_json(url, timeout=30)
        record = {
            "ok": True,
            "video_id": video_id,
            "title": payload.get("title"),
            "author_name": payload.get("author_name"),
            "author_url": payload.get("author_url"),
            "thumbnail_url": payload.get("thumbnail_url"),
            "endpoint": url,
            "retrieved": TODAY,
        }
    except Exception as exc:
        body = getattr(exc, "body", b"")
        code = getattr(exc, "code", None)
        record = {
            "ok": False,
            "video_id": video_id,
            "endpoint": url,
            "retrieved": TODAY,
            "error": f"{type(exc).__name__}:{code}:{exc}",
            "body_excerpt": (body or b"")[:300].decode("utf-8", "replace"),
        }
    path.write_text(json.dumps(record))
    return record


def procedure_tags(title: str) -> list[str]:
    rules = [
        ("oil-change", r"oil change|oil service|engine oil"),
        ("ofhg", r"oil filter housing|ofhg"),
        ("valve-cover", r"valve cover"),
        ("cooling", r"cooling system|coolant|water pump|thermostat|radiator|expansion tank|fan clutch"),
        ("water-pump", r"water pump"),
        ("thermostat", r"thermostat"),
        ("radiator", r"radiator"),
        ("brakes", r"brake"),
        ("spark-plugs", r"spark plugs?"),
        ("ignition", r"ignition coil|coil pack"),
        ("battery", r"battery"),
        ("vanos", r"vanos"),
        ("disa", r"\bdisa\b"),
        ("control-arms", r"control arm"),
        ("suspension", r"suspension|strut|shock|bushing|trailing arm|ball joint|tie rod|end link|sway bar"),
        ("window-regulator", r"window regulator"),
        ("belt", r"serpentine|drive belt|accessory belt"),
        ("alternator", r"alternator"),
        ("starter", r"starter"),
        ("timing", r"timing belt|timing chain"),
        ("rod-bearings", r"rod bearing"),
        ("hpfp", r"hpfp|high pressure fuel"),
        ("injectors", r"injector"),
        ("differential", r"differential|diff fluid"),
        ("transmission", r"transmission|gearbox|mechatronic"),
        ("wheel-bearing", r"wheel bearing"),
        ("o2-sensor", r"oxygen sensor|o2 sensor"),
        ("driveshaft", r"guibo|flex disc|driveshaft"),
        ("motor-mount", r"motor mount|engine mount"),
        ("parking-brake", r"parking brake"),
        ("valvetronic", r"valvetronic|eccentric shaft"),
        ("charge-pipe", r"charge pipe"),
        ("intake-cleaning", r"walnut"),
        ("subframe", r"subframe"),
        ("ccv", r"\bccv\b|crankcase|pcv"),
        ("clutch", r"clutch"),
        ("fuel", r"fuel pump|carburetor"),
        ("valve-adjustment", r"valve adjustment"),
        ("air-suspension", r"air suspension|air spring"),
        ("valve-seals", r"valve stem seal"),
        ("cabin-filter", r"cabin filter|cabin air|micro[\s-]?filter|pollen filter|a/?c filter"),
        ("transfer-case", r"transfer case"),
    ]
    tags = []
    low = title.lower()
    for tag, pattern in rules:
        if re.search(pattern, low, re.I):
            tags.append(tag)
    return tags or ["repair"]


def applicability_from_title(title: str, chassis_re: re.Pattern, engine_re: re.Pattern, generations: list[dict]) -> dict:
    chassis = mentions_target_chassis(title, chassis_re)
    engines = mentions_engines(title, engine_re)
    series = sorted({match.group(1) for match in SERIES_RE.finditer(title or "")})
    index = generation_index(generations)
    folders = []
    for code in chassis:
        gen = index["chassis"].get(code)
        if gen and gen["folder"] not in folders:
            folders.append(gen["folder"])
            if gen["series"] not in series:
                series.append(gen["series"])
    return {
        "series": series,
        "generation_folders": folders,
        "chassis_codes": chassis,
        "engines": engines,
    }


def discover(query_limit: int | None = None, workers: int = 6) -> dict:
    ensure_dirs()
    generations = load_generations()
    catalog = load_catalog_videos()
    chassis_re = chassis_pattern(generations)
    engine_re = engine_pattern(generations)
    catalog_tiers: dict[str, str] = {}
    for video in catalog:
        catalog_tiers[norm_channel(video["channel"])] = video["tier"]

    queries = build_queries(generations)
    if query_limit:
        queries = queries[:query_limit]

    search_rows = []
    failures = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(search_query, query): query for query in queries}
        done = 0
        for future in as_completed(futures):
            query = futures[future]
            done += 1
            try:
                rows = future.result()
                search_rows.extend(rows)
            except Exception as exc:
                failures.append({"query": query, "error": f"{type(exc).__name__}: {exc}"})
            if done % 25 == 0 or done == len(queries):
                print(f"search {done}/{len(queries)} hits {len(search_rows)} failures {len(failures)}", flush=True)

    by_id: dict[str, dict] = {}
    for row in search_rows:
        slot = by_id.setdefault(
            row["video_id"],
            {
                "video_id": row["video_id"],
                "search_title": row["search_title"],
                "search_channel": row["search_channel"],
                "duration_text": row["duration_text"],
                "duration_seconds": row["duration_seconds"],
                "queries": [],
            },
        )
        if row["query"] not in slot["queries"]:
            slot["queries"].append(row["query"])
        if slot.get("duration_seconds") is None and row.get("duration_seconds"):
            slot["duration_seconds"] = row["duration_seconds"]
            slot["duration_text"] = row["duration_text"]

    # Catalog ids are always candidates, even when search did not return them.
    catalog_by_video: dict[str, list] = {}
    for video in catalog:
        if not video["video_id"]:
            continue
        catalog_by_video.setdefault(video["video_id"], []).append(video)
        by_id.setdefault(
            video["video_id"],
            {
                "video_id": video["video_id"],
                "search_title": video["title"],
                "search_channel": video["channel"],
                "duration_text": None,
                "duration_seconds": None,
                "queries": [],
            },
        )

    print(f"unique candidates {len(by_id)}", flush=True)
    oembeds = {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = {pool.submit(fetch_oembed, video_id): video_id for video_id in by_id}
        done = 0
        for future in as_completed(futures):
            video_id = futures[future]
            done += 1
            try:
                oembeds[video_id] = future.result()
            except Exception as exc:
                oembeds[video_id] = {"ok": False, "video_id": video_id, "error": str(exc), "retrieved": TODAY}
            if done % 100 == 0 or done == len(by_id):
                print(f"oembed {done}/{len(by_id)}", flush=True)

    accepted = []
    rejected = []
    for video_id, candidate in by_id.items():
        oembed = oembeds.get(video_id) or {}
        catalog_rows = catalog_by_video.get(video_id, [])
        record_base = {
            "video_id": video_id,
            "url": watch_url(video_id),
            "catalog_ids": [row["catalog_id"] for row in catalog_rows],
            "catalog_files": [row["catalog_file"] for row in catalog_rows],
            "catalog_procedure_tags": sorted({tag for row in catalog_rows for tag in row["procedure_tags"]}),
            "catalog_applies_to": [row["applies_to"] for row in catalog_rows if row.get("applies_to")],
            "catalog_tiers": sorted({row["tier"] for row in catalog_rows}),
            "discovery_queries": candidate["queries"],
            "search_duration_seconds": candidate.get("duration_seconds"),
            "search_duration_text": candidate.get("duration_text"),
            "oembed": {
                "ok": bool(oembed.get("ok")),
                "title": oembed.get("title"),
                "author_name": oembed.get("author_name"),
                "author_url": oembed.get("author_url"),
                "endpoint": oembed.get("endpoint") or oembed_url(video_id),
                "retrieved": oembed.get("retrieved") or TODAY,
                "error": oembed.get("error"),
            },
        }
        if catalog_rows and not oembed.get("ok"):
            # The catalog record was oEmbed-checked on 2026-11-25. Keep the
            # catalog title and channel if a fresh oEmbed call fails.
            title = catalog_rows[0]["title"]
            channel = catalog_rows[0]["channel"]
            tier = catalog_rows[0]["tier"]
            rationale = "Fresh oEmbed failed. Title and channel are the values already stored in videos.yaml."
        elif not oembed.get("ok") or not oembed.get("title") or not oembed.get("author_name"):
            rejected.append({**record_base, "reason": "oembed failed"})
            continue
        else:
            title = oembed["title"]
            channel = oembed["author_name"]
            tier, rationale = channel_tier(channel, catalog_tiers)

        if not catalog_rows:
            ok, why = title_is_repair(title, chassis_re, engine_re)
            if not ok:
                rejected.append({**record_base, "reason": why})
                continue
            if not passes_duration(tier, candidate.get("duration_seconds")):
                rejected.append({**record_base, "reason": f"duration {candidate.get('duration_seconds')} outside tier rule"})
                continue
            if tier == "community":
                chassis = mentions_target_chassis(title, chassis_re)
                engines = mentions_engines(title, engine_re)
                anchored = bool(
                    chassis
                    or (
                        STRONG_PROCEDURE_RE.search(title)
                        and (engines or MODEL_RE.search(title) or SERIES_RE.search(title))
                    )
                )
                if not anchored:
                    rejected.append({**record_base, "reason": "community video is not anchored to a chassis, model, or engine"})
                    continue
        else:
            why = "already catalogued in makes/bmw videos.yaml"
            tier = catalog_rows[0]["tier"]
            rationale = catalog_rows[0].get("tier_rationale") or rationale

        applies = applicability_from_title(title, chassis_re, engine_re, generations)
        for row in catalog_rows:
            extra = row.get("applies_to") or {}
            for code in extra.get("chassis_codes") or []:
                if code not in applies["chassis_codes"]:
                    applies["chassis_codes"].append(code)
            for code in extra.get("engines") or []:
                if code not in applies["engines"]:
                    applies["engines"].append(code)
        tags = sorted(set(record_base["catalog_procedure_tags"]) | set(procedure_tags(title)))
        accepted.append(
            {
                **record_base,
                "origin": "catalog" if catalog_rows else "discovered",
                "title": title,
                "channel": channel,
                "channel_url": oembed.get("author_url"),
                "tier": tier,
                "tier_rationale": rationale,
                "accept_reason": why,
                "procedure_tags": tags,
                "applicability_from_title": applies,
                "retrieved": TODAY,
            }
        )

    accepted.sort(key=lambda row: (row["origin"] != "catalog", row["title"].lower()))
    print(
        f"accepted {len(accepted)} catalog {sum(1 for r in accepted if r['origin']=='catalog')} "
        f"discovered {sum(1 for r in accepted if r['origin']=='discovered')} rejected {len(rejected)}",
        flush=True,
    )
    return {
        "queries": queries,
        "search_failures": failures,
        "accepted": accepted,
        "rejected_sample_counts": _reject_counts(rejected),
        "rejected": rejected,
    }


def _reject_counts(rejected: list[dict]) -> dict:
    counts = {}
    for row in rejected:
        counts[row["reason"]] = counts.get(row["reason"], 0) + 1
    return counts
