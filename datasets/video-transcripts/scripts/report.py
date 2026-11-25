"""Write coverage stats and GAPS.md from the indexed videos and steps."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from common import DIR, REPO, TODAY, load_generations, write_jsonl

TOP_PROCEDURES = {
    "e21": ["oil-change", "brakes", "cooling", "clutch", "suspension", "fuel", "timing"],
    "e30": ["oil-change", "timing", "cooling", "valve-cover", "brakes", "clutch", "window-regulator"],
    "e36": ["cooling", "water-pump", "vanos", "oil-change", "valve-cover", "brakes", "suspension"],
    "e46": ["oil-change", "valve-cover", "cooling", "vanos", "disa", "control-arms", "brakes", "ccv"],
    "e90": ["oil-change", "ofhg", "valve-cover", "water-pump", "vanos", "injectors", "hpfp", "ignition", "battery", "brakes"],
    "f30": ["oil-change", "ofhg", "valve-cover", "timing", "water-pump", "brakes", "battery", "spark-plugs"],
    "g20": ["oil-change", "brakes", "spark-plugs", "battery", "ofhg", "valve-cover", "cooling", "transmission"],
    "e12": ["oil-change", "brakes", "cooling", "clutch", "suspension", "fuel", "timing"],
    "e28": ["oil-change", "timing", "brakes", "cooling", "suspension", "clutch"],
    "e34": ["oil-change", "cooling", "vanos", "valve-cover", "water-pump", "brakes", "suspension"],
    "e39": ["oil-change", "cooling", "valve-cover", "vanos", "disa", "window-regulator", "brakes", "control-arms"],
    "e60": ["oil-change", "valve-cover", "ofhg", "disa", "water-pump", "brakes", "battery", "transmission", "rod-bearings"],
    "f10": ["oil-change", "ofhg", "valve-cover", "timing", "water-pump", "brakes", "battery", "cooling", "valve-seals"],
    "g30": ["oil-change", "ofhg", "cooling", "brakes", "battery", "spark-plugs", "transfer-case", "transmission"],
    "g60": ["oil-change", "brakes", "battery", "cooling", "cabin-filter", "parking-brake"],
}


def _chassis_map(generations: list[dict]) -> dict[str, str]:
    mapping = {}
    for gen in generations:
        for code in gen["chassis_codes"]:
            mapping[code.upper()] = gen["folder"]
    return mapping


def video_folders(video: dict, steps_by_id: dict, chassis_map: dict[str, str]) -> set[str]:
    folders = set()
    title_apply = video.get("applicability_from_title") or {}
    for folder in title_apply.get("generation_folders") or []:
        folders.add(folder)
    for code in title_apply.get("chassis_codes") or []:
        folder = chassis_map.get(str(code).upper())
        if folder:
            folders.add(folder)
    for path in video.get("catalog_files") or []:
        for folder in chassis_map.values():
            if f"/{folder}/" in f"/{path}":
                folders.add(folder)
    steps = steps_by_id.get(video["video_id"]) or {}
    for item in (steps.get("applicability") or {}).get("spoken_chassis") or []:
        folder = chassis_map.get(str(item.get("code", "")).upper())
        if folder:
            folders.add(folder)
    return folders


def build_report(videos: list[dict], steps: list[dict], probe: dict, search_failures: list[dict], reject_counts: dict) -> dict:
    generations = load_generations()
    chassis_map = _chassis_map(generations)
    steps_by_id = {row["video_id"]: row for row in steps}
    quality_ids = set()
    for video in videos:
        step_row = steps_by_id.get(video["video_id"])
        if video.get("transcript_status") == "ok" and step_row and step_row.get("procedure_step_count", 0) >= 3:
            quality_ids.add(video["video_id"])

    by_status = Counter(video.get("transcript_status") or "missing" for video in videos)
    by_origin = Counter(video.get("origin") for video in videos)
    by_tier = Counter(video.get("tier") for video in videos)
    by_folder = Counter()
    matrix = defaultdict(Counter)
    indexed_matrix = defaultdict(Counter)
    engine_counts = Counter()
    for video in videos:
        folders = video_folders(video, steps_by_id, chassis_map)
        tags = video.get("procedure_tags") or ["repair"]
        for folder in folders:
            for tag in tags:
                indexed_matrix[folder][tag] += 1
        if video["video_id"] not in quality_ids:
            continue
        for folder in folders:
            by_folder[folder] += 1
            for tag in tags:
                matrix[folder][tag] += 1
        title_engines = (video.get("applicability_from_title") or {}).get("engines") or []
        spoken = (steps_by_id.get(video["video_id"]) or {}).get("applicability", {}).get("spoken_engines") or []
        for code in list(title_engines) + [item.get("code") for item in spoken]:
            if code:
                engine_counts[str(code).upper()] += 1

    thin = []
    missing_cells = []
    for gen in generations:
        folder = gen["folder"]
        count = by_folder.get(folder, 0)
        if count < 3:
            thin.append({"generation": folder, "series": gen["series"], "chassis_codes": gen["chassis_codes"], "quality_videos": count})
        for tag in TOP_PROCEDURES.get(folder, []):
            if matrix[folder][tag] == 0:
                missing_cells.append(
                    {
                        "generation": folder,
                        "procedure_tag": tag,
                        "quality_videos": 0,
                        "indexed_videos": indexed_matrix[folder][tag],
                    }
                )

    no_caption = [ _brief(video) for video in videos if video.get("transcript_status") == "no_captions"]
    not_english = [ _brief(video) for video in videos if video.get("transcript_status") == "not_english"]
    fetch_errors = [ _brief(video) | {"error": video.get("transcript_error")} for video in videos if video.get("transcript_status") not in {"ok", "no_captions", "not_english"}]

    torque_matched = 0
    torque_unverified = 0
    for row in steps:
        for step in row.get("steps") or []:
            for torque in step.get("torque_values") or []:
                if torque.get("status") == "matches_cited_spec":
                    torque_matched += 1
                else:
                    torque_unverified += 1

    stats = {
        "retrieved": TODAY,
        "videos": len(videos),
        "catalog_videos_in_index": sum(1 for video in videos if video.get("origin") == "catalog"),
        "discovered_videos": sum(1 for video in videos if video.get("origin") == "discovered"),
        "by_origin": dict(by_origin),
        "by_tier": dict(by_tier),
        "by_transcript_status": dict(by_status),
        "quality_videos_english_and_3_steps": len(quality_ids),
        "quality_by_generation": dict(by_folder),
        "engines_mentioned_on_quality_videos": dict(engine_counts.most_common()),
        "spoken_torques_matching_cited_spec": torque_matched,
        "spoken_torques_unverified": torque_unverified,
        "search_failures": len(search_failures),
        "reject_reason_counts": reject_counts,
        "thin_generations": thin,
        "procedure_cells_without_quality_video": missing_cells,
    }
    coverage = {
        "stats": stats,
        "matrix": {folder: dict(counts) for folder, counts in matrix.items()},
        "no_captions": no_caption,
        "not_english": not_english,
        "fetch_errors": fetch_errors,
        "direct_fetch_probe": probe,
    }
    (DIR / "coverage").mkdir(parents=True, exist_ok=True)
    (DIR / "coverage" / "coverage.json").write_text(json.dumps(coverage, indent=2, ensure_ascii=False))
    _write_matrix_csv(DIR / "coverage" / "matrix.csv", matrix)
    _write_gaps(DIR / "GAPS.md", stats, no_caption, not_english, fetch_errors, probe, search_failures)
    write_jsonl(DIR / "data" / "no_captions.jsonl", no_caption)
    write_jsonl(DIR / "data" / "not_english.jsonl", not_english)
    write_jsonl(DIR / "data" / "fetch_errors.jsonl", fetch_errors)
    return stats


def _brief(video: dict) -> dict:
    return {
        "video_id": video.get("video_id"),
        "url": video.get("url"),
        "title": video.get("title"),
        "channel": video.get("channel"),
        "origin": video.get("origin"),
        "tier": video.get("tier"),
        "catalog_ids": video.get("catalog_ids") or [],
        "language": video.get("transcript_language"),
    }


def _write_matrix_csv(path: Path, matrix: dict) -> None:
    tags = sorted({tag for counts in matrix.values() for tag in counts})
    folders = sorted(matrix)
    lines = [",".join(["generation", *tags])]
    for folder in folders:
        lines.append(",".join([folder, *[str(matrix[folder].get(tag, 0)) for tag in tags]]))
    path.write_text("\n".join(lines) + "\n")


def _write_gaps(path: Path, stats: dict, no_caption: list, not_english: list, fetch_errors: list, probe: dict, search_failures: list) -> None:
    api = probe.get("youtube_transcript_api") or {}
    ytdlp = probe.get("yt_dlp") or {}
    lines = [
        "# Gaps",
        "",
        f"Retrieved {stats['retrieved']}. Counts below are computed from this directory, not estimated.",
        "",
        "## Direct caption fetch is blocked",
        "",
        "youtube-transcript-api and yt-dlp were both tried against a public catalog video and did not return captions. YouTube answered the player request with a bot check from this datacenter address. oEmbed and the YouTube search HTML page still worked.",
        "",
        f"- Probe video: `{probe.get('url')}`",
        f"- youtube-transcript-api: `{api.get('error_type', 'ok' if api.get('ok') else 'not run')}`",
        f"- yt-dlp return code: `{ytdlp.get('returncode', ytdlp.get('error_type', 'not run'))}`"
        + (f" — `{ytdlp['stderr_tail'].split('ERROR:', 1)[-1].strip()[:180]}`" if ytdlp.get("stderr_tail") else ""),
        "",
        "Timed cues in `transcripts/` came from the public caption endpoint `https://youtubetextconverter.com/api/public/v1/transcript` (YouTube's own timed caption track: start, duration, text). A video is stored only when the returned language is one of that video's caption tracks and is English. Non-English tracks are listed below and are not segmented.",
        "",
        "## Videos with no caption track",
        "",
        f"{len(no_caption)} indexed videos returned `no_captions`.",
        "",
    ]
    lines.extend(_bullet_videos(no_caption))
    lines.extend(["", "## Captions that are not English", "", f"{len(not_english)} indexed videos have a caption track that is not English. Those cues are stored and flagged `not_english`. They were not segmented.", ""])
    lines.extend(_bullet_videos(not_english))
    lines.extend(["", "## Blocked or failed fetches", "", f"{len(fetch_errors)} indexed videos failed for a reason other than a missing English track.", ""])
    lines.extend(_bullet_videos(fetch_errors, with_error=True))
    if search_failures:
        lines.extend(["", "## YouTube search queries that failed", ""])
        for failure in search_failures:
            lines.append(f"- `{failure.get('query')}`: {failure.get('error')}")
    lines.extend(["", "## Generations with fewer than 3 quality videos", "", "A quality video has an English transcript and at least 3 procedure steps. A video counts for a generation when its title, catalog record, or caption text names that generation's chassis.", ""])
    if not stats["thin_generations"]:
        lines.append("- None.")
    for row in stats["thin_generations"]:
        lines.append(
            f"- `{row['generation']}` ({', '.join(row['chassis_codes']) or 'no chassis codes in generation.yaml'}): {row['quality_videos']} quality videos."
        )
    lines.extend(["", "## Top procedures with no quality video", "", "The tag is taken from the video title. A cell is empty when no quality video both names that generation and carries that tag.", ""])
    if not stats["procedure_cells_without_quality_video"]:
        lines.append("- None.")
    current = None
    for row in stats["procedure_cells_without_quality_video"]:
        if row["generation"] == current:
            continue
        current = row["generation"]
        cells = [item for item in stats["procedure_cells_without_quality_video"] if item["generation"] == current]
        bits = []
        for item in cells:
            indexed = item.get("indexed_videos") or 0
            if indexed:
                bits.append(f"{item['procedure_tag']} (0 quality, {indexed} indexed with too few English steps)")
            else:
                bits.append(f"{item['procedure_tag']} (no indexed video)")
        lines.append(f"- `{current}`: " + "; ".join(bits))
    lines.extend([
        "",
        "## What this pass did not collect",
        "",
        "- Official BMW TIS / ISTA / AIR repair instructions and torque tables. Those are paid BMW Group aftersales products. Spoken torques in these transcripts stay `spoken_unverified` unless they match a torque already cited in `makes/bmw/**/procedures.yaml`.",
        "- Videos whose titles are reviews, test drives, or about a chassis outside the 3 Series and 5 Series. The discovery filter drops them. Reject-reason counts are in `coverage/coverage.json`.",
        "- Audio transcription of videos that have no caption track. This pass does not download video or audio.",
        "- Generator-side proof that every community channel is a working shop. Community videos are included only when oEmbed confirms the title and the title names a 3/5 Series repair.",
        "",
    ])
    path.write_text("\n".join(lines))


def _bullet_videos(rows: list[dict], with_error: bool = False) -> list[str]:
    if not rows:
        return ["- None."]
    lines = []
    for row in rows:
        extra = f" — {row.get('error')}" if with_error and row.get("error") else ""
        lang = f" [{row['language']}]" if row.get("language") else ""
        origin = row.get("origin") or ""
        lines.append(f"- [{origin}] {row.get('title')} — {row.get('channel')} — {row.get('url')}{lang}{extra}")
    return lines
