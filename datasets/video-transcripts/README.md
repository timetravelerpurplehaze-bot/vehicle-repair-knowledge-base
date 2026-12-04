# Video transcripts

Timed captions and procedure steps for BMW 3 Series and 5 Series repair videos. This is the speech side of the repair guide: each step is a quote from a caption track, with the tools, parts, safety lines, and torque numbers that track actually says.

Retrieved 2026-11-25. Counts below are from `coverage/stats.json`.

## License

Captions are stored for internal research indexing. They are not a license to republish the words. The video stays on YouTube. No video or audio file is in this directory.

`license.status` on every row is `internal_research_index`.

## What is here

| Path | What it is |
| --- | --- |
| `data/videos.jsonl` | One row per verified video: oEmbed title and channel, tier, catalog ids, procedure tags, transcript status |
| `data/cited_torque_specs.jsonl` | The torque rows already cited in `makes/bmw/**/procedures.yaml`, copied so a match can point at `source_id` |
| `data/direct_fetch_probe.json` | The blocked youtube-transcript-api and yt-dlp attempts |
| `transcripts/transcripts-NNN.jsonl` | Timed cues (`start`, `end`, `text`). Shards stay under 8 MB |
| `steps/steps-NNN.jsonl` | Ordered steps for each English transcript |
| `coverage/coverage.json` | Counts, the generation-by-procedure matrix, and the no-caption list |
| `coverage/matrix.csv` | The same matrix |
| `GAPS.md` | Missing captions, thin generations, and procedures with no quality video |
| `schema/` | Shapes for a transcript row and a step row |
| `scripts/` | Search, oEmbed check, caption fetch, segmentation, and the gap report |

## Coverage

- 1,648 videos. 155 of them are the unique watch URLs already in `makes/bmw/**/videos.yaml` (158 catalog ids; three URLs are shared across two generations). 1,493 were found by YouTube search and confirmed with oEmbed on 2026-11-25.
- 326 specialist, 1,322 community. No BMW Group channel how-to passed the title filter.
- 1,515 English caption tracks. 118 videos have no caption track. 15 have a track that is not English (stored, not segmented).
- 1,267 quality videos: English captions and at least three procedure steps.
- Quality videos by generation folder: E46 194, E90 177, F30 148, E30 142, E36 137, E39 117, F10 110, E60 86, G20 78, G30 64, E34 59, E28 44, E21 22, E12 6, G60 2.
- Engine codes that show up on those quality videos include N55, N54, N52, M54, N20, B58, B48, M52, N26, B46, M20, S54, M50, S85, S63, M30, N47, M10, M62, S52, N63, S55, N51, S62, and M52TU. The full tally is `engines_mentioned_on_quality_videos` in `coverage/stats.json`.
- Spoken torques: 1,148 `spoken_unverified`, 5 `matches_cited_spec`. A match requires the same number (within 5 percent after converting ft-lb or in-lb to Nm), the fastener words in the same caption cue, and a chassis code the cited procedure already lists.

## How a video got in

Catalog rows are included because they are already in `videos.yaml`.

A discovered video is included only when all of these are true:

1. YouTube oEmbed returned a title and channel on 2026-11-25.
2. The oEmbed title is a repair (replace, DIY, install, rebuild, and the other procedure words in `scripts/discover.py`) on a 3 Series or 5 Series chassis, model, or an engine code printed in `generation.yaml`.
3. The title is not a review, test drive, or a chassis outside the 3 Series and 5 Series.
4. Search `lengthText` is at least 90 seconds for a specialist channel and 240 seconds for a community channel, and under 4 hours.
5. A community title also names a chassis code, or it names a model or catalog engine and uses a strong procedure word (`how to`, `DIY`, `replacement`, `install`, `rebuild`, and the rest of that list).

Tier follows the channel's tier in `videos.yaml` when the channel is already catalogued. Parts-specialist names (FCP Euro, Pelican Parts, ECS Tuning, and the others in `SPECIALIST_CHANNELS`) are `specialist`. Everyone else who passes the title rules is `community`.

## How the captions were fetched

`youtube-transcript-api` returned `RequestBlocked` for `https://www.youtube.com/watch?v=beN2L0TFmPU`. `yt-dlp --skip-download --write-auto-subs` exited 1 with `Sign in to confirm you’re not a bot`. oEmbed and the YouTube results page still responded.

Timed cues were then read from `https://youtubetextconverter.com/api/public/v1/transcript` (`format=json`, `lang=en`). Each row keeps `provider`, `request_url`, `language`, and `auto_generated`. A response is kept only when its language is one of that video's caption tracks. English tracks are segmented. Any other language is stored as `not_english` and skipped.

## How a step is cut

`scripts/segment.py` joins cues into sentences, then cuts a new step on words such as "next", "then", and "remove", or after about 85 seconds. `spoken_label` and `spoken_text` are the caption text, not a paraphrase. `kind` is `intro`, `step`, or `outro`.

Tools, parts, and safety lines are lexicon hits on those cues. Each hit stores the cue it came from. `E12` is counted as a chassis only when the same cue also names the car, because `E12` is also an external Torx size.

## Run it again

```bash
python -m pip install -r datasets/video-transcripts/scripts/requirements.txt
python datasets/video-transcripts/scripts/run_all.py
```

`--query-limit` and `--video-limit` shorten a test run. `--rebuild` resegments the captions already in `transcripts/` and rewrites `steps/`, `GAPS.md`, and `coverage/` without calling YouTube. Fetched pages are cached under `cache/`, which is gitignored.
