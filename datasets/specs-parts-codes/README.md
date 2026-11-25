# Specs, parts, and codes

Sourced torque, fluid, service, parts, fault-code, tool, and electrical facts for the BMW 3 Series (E21, E30, E36, E46, E90, F30, G20) and 5 Series (E12, E28, E34, E39, E60, F10, G30, G60). Retrieved **2026-11-25**.

This directory is independent of `schema/` and `makes/`. It does not copy workshop-manual chapters. Each JSONL row is one fact, a short snippet, a source URL, a tier, and an agreement flag (`agree`, `partial`, `conflict`, `single_source`).

## What is here

| File | Rows | What it holds |
| --- | ---: | --- |
| `data/torque.jsonl` | 56 | Fastener values that were printed on a page opened that day, including conflicts |
| `data/fluids.jsonl` | 32 | Oil approvals and the capacities that were actually printed, coolant mix, brake fluid, ZF 6HP/8HP fluid, differential oil, R12/R134a charges through E60/E61 |
| `data/service_intervals.jsonl` | 4 | Pre-CBS mileages, the 1999 ~15,000-mile introduction, and 2015 / 2026 CBS booklets |
| `data/parts.jsonl` | 77 | OEM numbers from RealOEM diagrams (one opened diagram per generation) plus FCP, Pelican, and ECS listings for oil filter `11427512300` and one water pump |
| `data/fault_codes.jsonl` | 1,492 | 1,488 hex rows from a 2014 public BMW hex table, plus P0300, the P/B/C/U structure, the NHTSA text of SI B11 02 08 for `2A82`/`2A87`, and the unresolved `30FF` conflict |
| `data/tools.jsonl` | 5 | BMW tool numbers that a product or procedure page printed |
| `data/electrical.jsonl` | 7 | Fuse-box locations and battery-registration sentences from owner's manuals. No amp/circuit chart was in those manuals |
| `data/access.jsonl` | 1 | Where ISTA/TIS/AOS and Bentley sit, and what they cost when a public page printed a price |
| `data/sources.jsonl` | 96 | One row per URL used above |
| `data/coverage.json` | | Counts by type, agreement, and generation |

Agreement across the fact rows (the source index excluded): **28 agree, 16 partial, 8 conflict, 1,622 single_source**. Almost all of the single-source count is the hex-code table. Torque and fluids were cross-checked where a second page existed. If only one page printed the number, the row stays `single_source` instead of being stretched to a second chassis.

## How a row is scoped

`generation` is set only when the opened page names that chassis. A 1997 "type: All" tightening cell is not labeled as every 3 Series and 5 Series. Engine codes are stored only when the page prints them. The E21 RealOEM oil-filter diagram (`diagId=11_0492`, chassis `2934-USA-08-1977-E21-BMW-320i`) was fetched a second time while compiling; part numbers `11421258038`, `11421276850`, `11421312607`, and `11421261475` matched the note.

## Provenance and license

`provenance/` holds the extraction notes and `mechanicalee-hex-codes.tsv` (code and the description cell only). Those notes are not BMW text. PDFs were not committed.

Tiers:

- `official_oem` — BMW operating-fluids sheets, BMW owner's manuals, ZF lubricant documents, BMW TIS site guide
- `government` — NHTSA-hosted service bulletin PDF
- `professional` — Pelican Parts, FCP Euro, ECS Tuning, Bentley product page
- `specialist` — RealOEM, TIS mirrors that quote a tightening cell, obd-codes.com
- `community` — the 2014 hex table, forums, compiled sheets, aggregators

BMW, ZF, and Bentley documents are copyrighted. This catalog keeps the URL, a short snippet, and the value. It does not keep the manual. SAE J2012 was not copied.

`scripts/compile_catalog.py` rebuilds `data/` from `provenance/` plus the curated rows in that script. `scripts/fetch_public_sources.py` re-downloads the public PDFs into `/tmp/bmw-specs-fetch` and does not write new numbers by itself.

## Checked again in the compiling session

These snippets were present in files or pages fetched again on 2026-11-25:

- ZF LifeguardFluid 6 exceptions `6HP19A`, `6HP19X`, `6HP26A61`, `6HP28AF`, and the 150,000 km recommendation
- ZF TE-ML 11 edition 01.10.2026, including BMW oil number `8322 0142516` in the LifeguardFluid 6 column and `BMW ATF 3+` / `83225A12A00` in an 8HP column
- Operating-fluids brake-fluid line "every 2 years", DOT 4 part numbers, coolant 50/50, and the March 2008 refrigerant chart
- NHTSA SI B11 02 08: `2A82 VANOS intake – stiff; jammed mechanically`
- obd-codes.com P0300: `Random/Multiple Cylinder Misfire Detected`
- FCP Euro kit `11428637821KT1`: oil-filter-housing bolts 22 Nm on the N52
- Bentley B311: ISBN-13 978-0-8376-1723-7, $199.95, 1,424 pages; the product page says the book contains tightening torques and does not print them
- RealOEM E21 oil-filter diagram, numbers above

The US maintenance-booklet downloads from this shell to `bmwusa.com` did not finish. The 2015 and 2026 CBS sentences are taken from a same-day retrieval that recorded HTTP 200 and the file sizes, logged in `provenance/research-codes-electrical.md`. They match the booklet URLs already cited elsewhere in this repository. Treat those two booklet rows as sourced from that retrieval, not from a second local `pdftotext` in the compiling shell.

## Conflicts left in the data

- F30 wheel bolts: 140 Nm (M14x1.25 tightening sheet) vs 120 Nm (FCP rear-brake article) vs 115 Nm (FCP M-Sport front-brake article)
- FCP F30 caliper guide pin: the same line prints 28 Nm and 12 ft-lb, which are not equal
- E28 17 mm oil-drain plug 33±3 Nm on a compiled sheet vs 25 Nm on the 1997 M12 "All" cell and a Pelican 17 mm instruction
- E46 wheels: an ECS big-brake-kit page prints 130 Nm; an aggregator puts E46 in a 120+10 Nm group. No E46 owner's-manual sentence was opened
- E60: the 2005 530i owner's manual prints 88.5 lb ft / 120 Nm; an aggregator prints 120+10 Nm
- Spark plugs: Pelican prints 23 Nm (18 ft-lb) on an E90 article; FCP prints 23 Nm or 17 lb-ft. The newton-metre figure agrees. The pound-foot conversion does not
- `30FF`: "turbocharger, low pressure side" vs "charge-air pressure too low" vs "BMW definition not confirmed". It is not the electric-fan code. That string belongs to `2EFE` on the 2014 table
- SI B12 14 12's extracted `2A87` line does not match SI B11 02 08's "VANOS exhaust". Both wordings are kept apart in the provenance note. Only B11 02 08 was re-opened as a PDF here

## Coverage by generation

Counts below use the `generation` field only. Chassis-wide rows (DOT 4, ZF fluid, the hex table) are not repeated into every generation.

| Generation | Torque | Fluid | Parts | Electrical |
| --- | ---: | ---: | ---: | ---: |
| E21 | 4 | 1 | 4 | 0 |
| E30 | 12 | 3 | 3 | 0 |
| E36 | 11 | 2 | 8 | 0 |
| E46 | 10 | 2 | 13 | 1 |
| E90 | 11 | 4 | 5 | 1 |
| F30 | 16 | 1 | 6 | 1 |
| G20 | 6 | 1 | 5 | 1 |
| E12 | 4 | 1 | 6 | 0 |
| E28 | 9 | 3 | 2 | 0 |
| E34 | 4 | 5 | 4 | 0 |
| E39 | 5 | 3 | 6 | 1 |
| E60 | 7 | 1 | 7 | 0 |
| F10 | 4 | 0 | 4 | 0 |
| G30 | 5 | 1 | 8 | 1 |
| G60 | 3 | 1 | 7 | 1 |

What is still missing, and where it actually lives, is `GAPS.md`.
