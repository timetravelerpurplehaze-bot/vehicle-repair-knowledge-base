# Vehicle repair knowledge base

Curated catalog of publicly available repair, specification, warning-light, and video references for a vision and voice system that guides people working on their cars. The first populated model is the **BMW 3 Series**. The same layout is how a BMW 5 Series catalog (or any other make) is added.

This repository stores **links, citations, and short original summaries**. It does not copy owner's manuals, Bentley/Haynes procedure text, wiring diagrams, or video files.

## How the catalog is organized

```
schema/                         JSON Schemas (shared by every make)
scripts/                        validate, link-check, export
catalog/index.jsonl             flat export for ingestion
catalog/index.csv
makes/<make>/common/            brand-wide records (tools, CBS, shared lamps)
makes/<make>/<model>/           series-level records shared by generations
makes/<make>/<model>/<generation>/
    generation.yaml
    sources.yaml
    videos.yaml
    warning_lights.yaml
    procedures.yaml
```

Slugs are lowercase. `make` is `bmw`. `model` is `3-series` or `5-series`. `generation` is the primary chassis code for that generation (`e90` covers E90/E91/E92/E93, `f30` covers F30/F31/F34/F80, `g20` covers G20/G21/G80 and the China G28 where a source names it).

| File | Schema | What a record is |
| --- | --- | --- |
| `generation.yaml` | `schema/generation.schema.json` | Years, body styles, variants, engines, transmissions |
| `sources.yaml` | `schema/source.schema.json` | Manuals, press kits, parts catalogs, articles, forums |
| `videos.yaml` | `schema/video.schema.json` | Repair videos (URL and metadata only) |
| `warning_lights.yaml` | `schema/warning_light.schema.json` | Lamps, Check Control messages, CBS indicators |
| `procedures.yaml` | `schema/procedure.schema.json` | A repair task linked to sources and videos |

Shared types (ids, source tiers, license, applicability) live in `schema/common.defs.json`. Document `schema_version` is `1.0.0`.

Ids are globally unique and look like `bmw.3.e90.oil-change`. A procedure in one folder may reference a source or video id defined in another folder.

`inherits` lists repo-relative YAML files whose records also apply (for example a generation warning-light file that adds only the lamps that differ from `makes/bmw/common/warning_lights.yaml`).

## Source-quality tiers

Every source and video has one tier:

| Tier | Use it for |
| --- | --- |
| `official_oem` | BMW Group, BMW Classic, BMW M, BMW NA owner's manuals, maintenance booklets, PressClub / Newsroom, and the official TIS/AOS portals |
| `professional_publisher` | Bentley, Haynes, and Chilton listings. Cite the publisher page. Do not mirror the book |
| `specialist` | Parts specialists and independent shops that publish their own repair articles or videos (Pelican Parts, FCP Euro, and similar) |
| `community` | Forums (Bimmerforums, E90Post, F30Post, G20 Bimmerpost), club pointers, and independent YouTube channels |

Videos also carry `tier_rationale`: why that channel is in that tier, including when a video was filmed on a related chassis that shares the engine.

## How to add a make or model

1. Create `makes/<make>/<model>/<generation>/` using the five filenames above. Put brand-wide material in `makes/<make>/common/`.
2. Keep `schema_version: "1.0.0"`. Set `scope` to the folder name (`e90`, `common`, `3-series`). Set `generation_code` to that same folder name.
3. Cite a real URL you have opened. Do not invent titles, dates, torque values, or capacities. If a number is included, put the `source_id` of the page that states it.
4. Write a short original summary. Link out for the procedure steps.
5. Tag applicability (`chassis_codes`, `engines`, years, markets) whenever a record is not universal for that folder.
6. Run:

```bash
python -m pip install -r scripts/requirements.txt
python scripts/validate_catalog.py
python scripts/export_index.py
python scripts/check_links.py
```

GitHub Actions (`.github/workflows/validate-catalog.yml`) runs validation, checks that `catalog/index.jsonl`, `catalog/index.csv`, and `catalog/stats.json` match a fresh export, and fails on HTTP 404/410. Sites that answer 401/403/429 to datacenter clients are reported as blocked rather than treated as missing.

## Licensing

BMW workshop literature, Bentley and Haynes manuals, and owner's handbooks are copyrighted. Official TIS, ISTA, AIR, and wiring diagrams are paid BMW Group aftersales products. [newTIS](https://www.newtis.info/tisv2/a/en/) is closed at BMW AG's request; the catalog records that closure and points at the official portals instead of a mirror.

YouTube videos remain on YouTube. Forum posts remain on the forum. Roundel is BMW CCA member content.

A record may store a part number, a torque, or a fill quantity only when the cited public page states it, plus a one-line note of what the job is. That is an index for later guidance, not a substitute for the manual.

## What this catalog is for

Downstream training or retrieval can read `catalog/index.jsonl` (one record per line, with the full object) or `catalog/index.csv` (a flat subset). Generations, sources, videos, warning lights, and procedures are separate `record_type` values. Prefer the YAML as the editable source and regenerate the index after every change.
