"""Shared paths, catalog loaders, and HTTP helpers for the transcript dataset."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import yaml

DIR = Path(__file__).resolve().parents[1]
REPO = DIR.parents[1]
CACHE = DIR / "cache"
TODAY = date.today().isoformat()

UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

ENGINE_CODE_RE = re.compile(r"^[A-Z]\d{2}[A-Z0-9/]{0,8}$")
VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
WATCH_RE = re.compile(r"(?:v=|youtu\.be/|shorts/)([A-Za-z0-9_-]{11})")


def ensure_dirs() -> None:
    for path in (
        CACHE / "search",
        CACHE / "oembed",
        CACHE / "transcripts",
        DIR / "data",
        DIR / "transcripts",
        DIR / "steps",
        DIR / "coverage",
    ):
        path.mkdir(parents=True, exist_ok=True)


def http_get(url: str, timeout: int = 40, headers: dict | None = None, retries: int = 4) -> bytes:
    hdrs = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"}
    if headers:
        hdrs.update(headers)
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=hdrs)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            body = exc.read()
            last = exc
            if exc.code in (429, 500, 502, 503, 504) and attempt + 1 < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            err = urllib.error.HTTPError(exc.url, exc.code, exc.msg, exc.headers, None)
            err.body = body
            raise err
        except (urllib.error.URLError, TimeoutError) as exc:
            last = exc
            if attempt + 1 < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
    raise last


def http_json(url: str, timeout: int = 40) -> dict:
    raw = http_get(url, timeout=timeout, headers={"Accept": "application/json"})
    return json.loads(raw.decode("utf-8"))


def video_id_from_url(url: str) -> str | None:
    match = WATCH_RE.search(url or "")
    if match and VIDEO_ID_RE.match(match.group(1)):
        return match.group(1)
    return None


def watch_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"


def oembed_url(video_id: str) -> str:
    return (
        "https://www.youtube.com/oembed?format=json&url="
        + urllib.parse.quote(watch_url(video_id), safe="")
    )


def norm_channel(name: str) -> str:
    name = (name or "").lower().replace("’", "'").replace("`", "'")
    name = re.sub(r"[^a-z0-9]+", " ", name)
    return re.sub(r"\s+", " ", name).strip()


def load_generations() -> list[dict]:
    rows = []
    for path in sorted((REPO / "makes" / "bmw").glob("**/generation.yaml")):
        data = yaml.safe_load(path.read_text())
        rel = path.relative_to(REPO).as_posix()
        parts = rel.split("/")
        series = "3" if "3-series" in parts else "5" if "5-series" in parts else ""
        engines = []
        for engine in data.get("engines") or []:
            code = engine.get("engine_code")
            if isinstance(code, str) and ENGINE_CODE_RE.match(code):
                engines.append(code)
        rows.append(
            {
                "file": rel,
                "folder": data.get("generation_code") or path.parent.name,
                "series": series,
                "chassis_codes": list(data.get("chassis_codes") or []),
                "engines": engines,
            }
        )
    return rows


def load_catalog_videos() -> list[dict]:
    rows = []
    for path in sorted((REPO / "makes" / "bmw").glob("**/videos.yaml")):
        data = yaml.safe_load(path.read_text()) or {}
        rel = path.relative_to(REPO).as_posix()
        for video in data.get("videos") or []:
            url = video.get("url") or ""
            vid = video_id_from_url(url)
            rows.append(
                {
                    "catalog_id": video.get("id"),
                    "catalog_file": rel,
                    "title": video.get("title"),
                    "url": url,
                    "video_id": vid,
                    "channel": video.get("channel"),
                    "tier": video.get("tier"),
                    "tier_rationale": video.get("tier_rationale"),
                    "procedure_tags": list(video.get("procedure_tags") or []),
                    "summary": video.get("summary"),
                    "applies_to": video.get("applies_to") or {},
                    "accessed": video.get("accessed"),
                    "scope": data.get("scope"),
                    "model": data.get("model"),
                }
            )
    return rows


def load_torque_specs() -> list[dict]:
    specs = []
    for path in sorted((REPO / "makes" / "bmw").glob("**/procedures.yaml")):
        data = yaml.safe_load(path.read_text()) or {}
        rel = path.relative_to(REPO).as_posix()
        for procedure in data.get("procedures") or []:
            applies = procedure.get("applies_to") or {}
            for spec in procedure.get("torque_specs") or []:
                if spec.get("value") is None or not spec.get("unit"):
                    continue
                specs.append(
                    {
                        "procedure_id": procedure.get("id"),
                        "procedure_name": procedure.get("name"),
                        "fastener": spec.get("fastener"),
                        "value": spec.get("value"),
                        "unit": spec.get("unit"),
                        "source_id": spec.get("source_id"),
                        "notes": spec.get("notes"),
                        "source_file": rel,
                        "chassis_codes": list(applies.get("chassis_codes") or []),
                        "engines": list(applies.get("engines") or []),
                    }
                )
    return specs


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows
