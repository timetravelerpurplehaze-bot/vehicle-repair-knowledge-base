"""Build the video-transcript dataset.

Run from this directory's parent scripts folder:

    python datasets/video-transcripts/scripts/run_all.py

No video or audio files are downloaded.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import CACHE, DIR, TODAY, ensure_dirs, load_generations, load_torque_specs, write_jsonl
from discover import chassis_pattern, discover, engine_pattern, procedure_tags
from fetch_transcripts import fetch_all, probe_direct
from report import build_report
from segment import segment_video

MAX_SHARD_BYTES = 8_000_000


def shard_rows(directory: Path, prefix: str, rows: list[dict]) -> list[str]:
    directory.mkdir(parents=True, exist_ok=True)
    for old in directory.glob(f"{prefix}-*.jsonl"):
        old.unlink()
    shards = []
    current = []
    size = 0
    index = 0

    def flush():
        nonlocal current, size, index
        if not current:
            return
        path = directory / f"{prefix}-{index:03d}.jsonl"
        write_jsonl(path, current)
        shards.append(path.relative_to(DIR).as_posix())
        index += 1
        current = []
        size = 0

    for row in rows:
        encoded = json.dumps(row, ensure_ascii=False, separators=(",", ":"))
        if current and size + len(encoded) + 1 > MAX_SHARD_BYTES:
            flush()
        current.append(row)
        size += len(encoded) + 1
    flush()
    return shards


def public_video(video: dict, transcript: dict | None) -> dict:
    row = {
        "video_id": video["video_id"],
        "url": video["url"],
        "title": video["title"],
        "channel": video["channel"],
        "channel_url": video.get("channel_url"),
        "tier": video["tier"],
        "tier_rationale": video.get("tier_rationale"),
        "origin": video["origin"],
        "accept_reason": video.get("accept_reason"),
        "catalog_ids": video.get("catalog_ids") or [],
        "catalog_files": video.get("catalog_files") or [],
        "procedure_tags": video.get("procedure_tags") or [],
        "applicability_from_title": video.get("applicability_from_title") or {},
        "catalog_applies_to": video.get("catalog_applies_to") or [],
        "discovery_queries": video.get("discovery_queries") or [],
        "search_duration_seconds": video.get("search_duration_seconds"),
        "search_duration_text": video.get("search_duration_text"),
        "oembed": video.get("oembed"),
        "retrieved": TODAY,
        "transcript_status": (transcript or {}).get("status") or "not_fetched",
        "transcript_language": (transcript or {}).get("language"),
        "transcript_auto_generated": (transcript or {}).get("auto_generated"),
        "transcript_provider": (transcript or {}).get("provider"),
        "transcript_request_url": (transcript or {}).get("request_url"),
        "transcript_cue_count": (transcript or {}).get("cue_count"),
        "transcript_error": (transcript or {}).get("error"),
        "license": {
            "status": "internal_research_index",
            "note": (
                "Watch URL and oEmbed title/channel are public YouTube metadata. "
                "Timed captions, when present, are stored for internal research indexing only. "
                "The captions remain the copyright of the creator and YouTube. "
                "No video or audio file is stored."
            ),
        },
    }
    return row


def public_transcript(video: dict, transcript: dict) -> dict:
    return {
        "video_id": video["video_id"],
        "url": video["url"],
        "title": video["title"],
        "channel": video["channel"],
        "catalog_ids": video.get("catalog_ids") or [],
        "language": transcript.get("language"),
        "auto_generated": transcript.get("auto_generated"),
        "status": transcript.get("status"),
        "cue_count": transcript.get("cue_count"),
        "provider": transcript.get("provider"),
        "request_url": transcript.get("request_url"),
        "provider_title": transcript.get("provider_title"),
        "provider_author": transcript.get("provider_author"),
        "retrieved": transcript.get("retrieved"),
        "direct_youtube_caption_fetch": "blocked_datacenter_ip",
        "license": {
            "status": "internal_research_index",
            "note": (
                "Timed caption cues for internal research indexing. "
                "Not a license to republish the caption text."
            ),
        },
        "cues": sorted(transcript.get("cues") or [], key=lambda cue: (cue["start"], cue["end"])),
    }


def validate(videos: list[dict], transcripts: list[dict], steps: list[dict]) -> None:
    video_ids = {row["video_id"] for row in videos}
    transcript_ids = {row["video_id"] for row in transcripts}
    problems = []
    if len(video_ids) != len(videos):
        problems.append("duplicate video ids in videos.jsonl")
    for row in transcripts:
        if row["video_id"] not in video_ids:
            problems.append(f"transcript without video {row['video_id']}")
        cues = row.get("cues") or []
        last = -1.0
        for cue in cues:
            if cue["start"] < last - 0.05:
                problems.append(f"cues out of order {row['video_id']}")
                break
            if cue["end"] < cue["start"]:
                problems.append(f"cue end before start {row['video_id']}")
                break
            last = cue["start"]
    for row in steps:
        if row["video_id"] not in transcript_ids:
            problems.append(f"steps without transcript {row['video_id']}")
        last_end = -1.0
        for step in row.get("steps") or []:
            if step["start"] < last_end - 0.05:
                problems.append(f"steps out of order {row['video_id']}")
                break
            if step["end"] < step["start"]:
                problems.append(f"step end before start {row['video_id']}")
                break
            last_end = step["start"]
            for torque in step.get("torque_values") or []:
                spoken = str(torque.get("spoken_text") or "").lower()
                evidence = str(torque.get("evidence") or "").lower()
                if spoken and spoken not in evidence:
                    problems.append(f"torque not in evidence {row['video_id']} {spoken}")
                    break
            if step["spoken_label"] and step["spoken_text"] and not step["spoken_text"].startswith(step["spoken_label"][:40]):
                # Truncated labels end with an ellipsis; the prefix must still match.
                prefix = step["spoken_label"][:40].rstrip(".")
                if prefix and not step["spoken_text"].startswith(prefix):
                    problems.append(f"label is not a quote {row['video_id']}")
                    break
    for path in list((DIR / "transcripts").glob("*.jsonl")) + list((DIR / "steps").glob("*.jsonl")):
        if path.stat().st_size > 45_000_000:
            problems.append(f"shard too large {path.name} {path.stat().st_size}")
    if problems:
        raise SystemExit("validation failed:\n" + "\n".join(problems[:40]))


def rebuild() -> None:
    """Resegment stored captions. Does not call YouTube or the caption API."""
    from common import read_jsonl

    ensure_dirs()
    videos = read_jsonl(DIR / "data" / "videos.jsonl")
    for video in videos:
        video["procedure_tags"] = sorted(set(video.get("procedure_tags") or []) | set(procedure_tags(video.get("title") or "")))
    transcripts = []
    for path in sorted((DIR / "transcripts").glob("transcripts-*.jsonl")):
        transcripts.extend(read_jsonl(path))
    by_transcript = {row["video_id"]: row for row in transcripts}
    generations = load_generations()
    chassis_re = chassis_pattern(generations)
    engine_re = engine_pattern(generations)
    specs = load_torque_specs()
    step_rows = []
    for video in videos:
        transcript = by_transcript.get(video["video_id"])
        if not transcript or transcript.get("status") != "ok":
            continue
        # public transcript rows use cues; segment_video expects that shape.
        step_rows.append(segment_video(video, transcript, specs, chassis_re, engine_re))
    shard_rows(DIR / "steps", "steps", step_rows)
    write_jsonl(DIR / "data" / "videos.jsonl", videos)
    probe = json.loads((DIR / "data" / "direct_fetch_probe.json").read_text())
    failures = read_jsonl(DIR / "data" / "search_failures.jsonl")
    reasons = json.loads((DIR / "data" / "reject_reason_counts.json").read_text())
    validate(videos, transcripts, step_rows)
    stats = build_report(videos, step_rows, probe, failures, reasons)
    (DIR / "coverage" / "stats.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps({
        "videos": stats["videos"],
        "quality_videos_english_and_3_steps": stats["quality_videos_english_and_3_steps"],
        "quality_by_generation": stats["quality_by_generation"],
        "spoken_torques_matching_cited_spec": stats["spoken_torques_matching_cited_spec"],
        "spoken_torques_unverified": stats["spoken_torques_unverified"],
        "thin_generations": stats["thin_generations"],
        "empty_cells": stats["procedure_cells_without_quality_video"],
    }, indent=2))


def main() -> None:
    if "--rebuild" in sys.argv:
        rebuild()
        return
    ensure_dirs()
    query_limit = None
    video_limit = None
    args = sys.argv[1:]
    if "--query-limit" in args:
        query_limit = int(args[args.index("--query-limit") + 1])
    if "--video-limit" in args:
        video_limit = int(args[args.index("--video-limit") + 1])

    print("probing direct caption clients", flush=True)
    probe = probe_direct()
    (DIR / "data" / "direct_fetch_probe.json").write_text(json.dumps(probe, indent=2))

    print("discovering videos", flush=True)
    found = discover(query_limit=query_limit)
    accepted = found["accepted"]
    # Catalog videos first, then discovered, so a limit still covers the catalog.
    accepted.sort(key=lambda row: (row["origin"] != "catalog", row["video_id"]))
    if video_limit:
        accepted = accepted[:video_limit]
    print(f"fetching transcripts for {len(accepted)} videos", flush=True)
    transcripts_by_id = fetch_all([row["video_id"] for row in accepted])

    videos = [public_video(row, transcripts_by_id.get(row["video_id"])) for row in accepted]
    write_jsonl(DIR / "data" / "videos.jsonl", videos)
    (DIR / "data" / "reject_reason_counts.json").write_text(json.dumps(found["rejected_sample_counts"], indent=2))
    write_jsonl(DIR / "data" / "search_failures.jsonl", found["search_failures"])

    transcript_rows = []
    for video in accepted:
        transcript = transcripts_by_id.get(video["video_id"]) or {}
        if transcript.get("status") in {"ok", "not_english"} and transcript.get("cues"):
            transcript_rows.append(public_transcript(video, transcript))
    transcript_shards = shard_rows(DIR / "transcripts", "transcripts", transcript_rows)

    generations = load_generations()
    chassis_re = chassis_pattern(generations)
    engine_re = engine_pattern(generations)
    specs = load_torque_specs()
    write_jsonl(DIR / "data" / "cited_torque_specs.jsonl", specs)

    step_rows = []
    for video in accepted:
        transcript = transcripts_by_id.get(video["video_id"]) or {}
        if transcript.get("status") != "ok" or not transcript.get("cues"):
            continue
        step_rows.append(segment_video(video, transcript, specs, chassis_re, engine_re))
    step_shards = shard_rows(DIR / "steps", "steps", step_rows)

    print("validating", flush=True)
    validate(videos, transcript_rows, step_rows)
    stats = build_report(videos, step_rows, probe, found["search_failures"], found["rejected_sample_counts"])
    stats["transcript_shards"] = transcript_shards
    stats["step_shards"] = step_shards
    (DIR / "coverage" / "stats.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps({key: stats[key] for key in ("videos", "by_transcript_status", "quality_videos_english_and_3_steps", "quality_by_generation")}, indent=2))


if __name__ == "__main__":
    main()
