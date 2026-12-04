"""Fetch timed captions for verified videos.

Direct YouTube caption calls (youtube-transcript-api and yt-dlp) are attempted
once and recorded. From this datacenter address those calls receive YouTube's
bot check. The bulk fetch then uses the public caption endpoint at
youtubetextconverter.com, which returns the video's own timed caption track
(start, duration, text) without downloading media. A second public endpoint is
only a fallback. Responses whose language is not one of the video's caption
tracks are rejected so a translation is not stored as speech.
"""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.error
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

from common import CACHE, TODAY, ensure_dirs, http_get, watch_url

PRIMARY = "https://youtubetextconverter.com/api/public/v1/transcript"
FALLBACK = "https://youtubegpt.ai/api/transcript"


def probe_direct(video_id: str = "beN2L0TFmPU") -> dict:
    path = CACHE / "direct_fetch_probe.json"
    if path.exists():
        return json.loads(path.read_text())
    result = {"retrieved": TODAY, "video_id": video_id, "url": watch_url(video_id)}
    try:
        from youtube_transcript_api import YouTubeTranscriptApi

        YouTubeTranscriptApi().fetch(video_id)
        result["youtube_transcript_api"] = {"ok": True}
    except Exception as exc:
        result["youtube_transcript_api"] = {
            "ok": False,
            "error_type": type(exc).__name__,
            "error": str(exc)[:2000],
        }
    cmd = [
        sys.executable,
        "-m",
        "yt_dlp",
        "--js-runtimes",
        "node:/exec-daemon/node",
        "--skip-download",
        "--write-auto-subs",
        "--write-subs",
        "--sub-langs",
        "en.*",
        "--sub-format",
        "json3",
        "--no-playlist",
        "-o",
        "/tmp/vt-probe-%(id)s",
        watch_url(video_id),
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        result["yt_dlp"] = {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "stderr_tail": (proc.stderr or "")[-2000],
            "stdout_tail": (proc.stdout or "")[-500],
        }
    except Exception as exc:
        result["yt_dlp"] = {"ok": False, "error_type": type(exc).__name__, "error": str(exc)[:1000]}
    path.write_text(json.dumps(result, indent=2))
    return result


def _cues_from_segments(segments: list) -> list[dict]:
    cues = []
    for segment in segments:
        if not isinstance(segment, dict):
            continue
        text = (segment.get("text") or "").replace("\n", " ").strip()
        if not text:
            continue
        try:
            start = float(segment.get("start"))
        except (TypeError, ValueError):
            continue
        duration = segment.get("duration")
        end = segment.get("end")
        if duration is not None:
            try:
                end_value = start + float(duration)
            except (TypeError, ValueError):
                end_value = None
        elif end is not None:
            try:
                end_value = float(end)
            except (TypeError, ValueError):
                end_value = None
        else:
            end_value = None
        cues.append({"start": round(start, 3), "end": round(end_value, 3) if end_value is not None else None, "text": text})
    for index, cue in enumerate(cues):
        if cue["end"] is None:
            if index + 1 < len(cues):
                cue["end"] = cues[index + 1]["start"]
            else:
                cue["end"] = cue["start"]
        if cue["end"] < cue["start"]:
            cue["end"] = cue["start"]
    return cues


def _language_ok(payload: dict) -> tuple[bool, str]:
    language = str(payload.get("language") or "")
    available = payload.get("availableLanguages") or []
    codes = []
    auto = "auto" in language.lower()
    for item in available:
        if not isinstance(item, dict):
            continue
        code = str(item.get("languageCode") or "")
        if code:
            codes.append(code)
        if item.get("auto"):
            auto = True
    if codes:
        returned = language.lower().split("-")[0]
        if returned and not any(code.lower().split("-")[0] == returned for code in codes):
            return False, "response language is not one of the video's caption tracks"
    if not language.lower().startswith("en"):
        return False, f"caption language is {language or 'unknown'}, not English"
    return True, language


def _normalize(payload: dict, video_id: str, provider: str, request_url: str) -> dict:
    returned_id = payload.get("videoId") or payload.get("id")
    if returned_id and returned_id != video_id:
        return {
            "video_id": video_id,
            "status": "id_mismatch",
            "error": f"provider returned {returned_id}",
            "provider": provider,
            "retrieved": TODAY,
        }
    segments = payload.get("segments") or payload.get("cues") or payload.get("transcript") or []
    if isinstance(segments, str):
        segments = []
    cues = _cues_from_segments(segments)
    ok, language_note = _language_ok(payload)
    if not cues:
        code = ""
        error = payload.get("error")
        if isinstance(error, dict):
            code = error.get("code") or ""
        return {
            "video_id": video_id,
            "status": "no_captions" if code == "no_captions" or not cues else "empty",
            "provider": provider,
            "request_url": request_url,
            "retrieved": TODAY,
            "provider_title": payload.get("title"),
            "provider_author": payload.get("author"),
            "language": payload.get("language"),
            "error": language_note if not ok else code or "no cue text",
        }
    if not ok:
        return {
            "video_id": video_id,
            "status": "not_english",
            "provider": provider,
            "request_url": request_url,
            "retrieved": TODAY,
            "provider_title": payload.get("title"),
            "provider_author": payload.get("author"),
            "language": payload.get("language"),
            "available_languages": payload.get("availableLanguages"),
            "cue_count": len(cues),
            "error": language_note,
            "cues": cues,
        }
    language = str(payload.get("language") or "")
    return {
        "video_id": video_id,
        "status": "ok",
        "provider": provider,
        "request_url": request_url,
        "retrieved": TODAY,
        "provider_title": payload.get("title"),
        "provider_author": payload.get("author"),
        "language": language,
        "auto_generated": "auto" in language.lower() or any(
            isinstance(item, dict) and item.get("auto") for item in (payload.get("availableLanguages") or [])
        ),
        "available_languages": payload.get("availableLanguages"),
        "cue_count": len(cues),
        "cues": cues,
    }


def _get_json(url: str) -> tuple[int, dict]:
    try:
        raw = http_get(url, timeout=50, headers={"Accept": "application/json"})
        return 200, json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = getattr(exc, "body", b"") or b""
        try:
            payload = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            payload = {"error": {"code": "http", "message": body[:300].decode("utf-8", "replace")}}
        return exc.code, payload


def fetch_one(video_id: str) -> dict:
    path = CACHE / "transcripts" / f"{video_id}.json"
    if path.exists():
        return json.loads(path.read_text())
    primary_url = PRIMARY + "?" + urllib.parse.urlencode({"url": video_id, "format": "json", "lang": "en"})
    status, payload = _get_json(primary_url)
    record = _normalize(payload, video_id, "youtubetextconverter.com", primary_url)
    record["http_status"] = status
    if record["status"] in {"id_mismatch", "empty"} or status >= 500 or status == 429:
        fallback_url = FALLBACK + "?" + urllib.parse.urlencode({"v": video_id, "format": "json", "lang": "en"})
        status2, payload2 = _get_json(fallback_url)
        record2 = _normalize(payload2, video_id, "youtubegpt.ai", fallback_url)
        record2["http_status"] = status2
        record2["primary_error"] = {"http_status": status, "status": record.get("status"), "error": record.get("error")}
        if record2["status"] == "ok" or (record["status"] != "ok" and record2.get("cues")):
            record = record2
    path.write_text(json.dumps(record, ensure_ascii=False))
    return record


def fetch_all(video_ids: list[str], workers: int = 3) -> dict[str, dict]:
    ensure_dirs()
    results = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(fetch_one, video_id): video_id for video_id in video_ids}
        done = 0
        for future in as_completed(futures):
            video_id = futures[future]
            done += 1
            try:
                results[video_id] = future.result()
            except Exception as exc:
                results[video_id] = {
                    "video_id": video_id,
                    "status": "fetch_error",
                    "error": f"{type(exc).__name__}: {exc}",
                    "retrieved": TODAY,
                }
                (CACHE / "transcripts" / f"{video_id}.json").write_text(json.dumps(results[video_id]))
            if done % 25 == 0 or done == len(video_ids):
                ok = sum(1 for row in results.values() if row.get("status") == "ok")
                print(f"transcripts {done}/{len(video_ids)} ok {ok}", flush=True)
    return results
