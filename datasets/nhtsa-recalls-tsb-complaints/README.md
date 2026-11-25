# NHTSA recalls, TSBs, complaints, investigations, and safety ratings

US government safety records for BMW 3 Series and 5 Series, plus the public recall extracts from Transport Canada, the UK DVSA file, and the German KBA citizen export. Retrieved **2026-11-25**.

This directory is self-contained. Generation windows and engine-code candidates are read from `makes/bmw/{3,5}-series/*/generation.yaml` at build time. Those catalog files are not modified here.

## What was pulled

| Set | Rows | Distinct IDs | Source retrieved 2026-11-25 |
| --- | ---: | ---: | --- |
| US recalls | 2,030 model/component rows | 197 NHTSA campaigns | `FLAT_RCL_PRE_2010.zip` and `FLAT_RCL_POST_2010.zip` |
| US recalls, API | 1,296 rows | 174 campaigns, all of which are also in the flat file | `recallsByVehicle` for 751 model years |
| US complaints | 21,237 component rows | 15,268 ODI numbers | `FLAT_CMPL.zip` |
| US complaints, API | 23,221 rows | 14,968 ODI numbers | `complaintsByVehicle` for the same 751 model years |
| Manufacturer communications | 52,892 model-year rows | 3,384 NHTSA IDs, 2,537 manufacturer document IDs | `TSBS_RECEIVED_*.zip` for 1995–2026 |
| Investigations | 8,954 model/year/component rows | 32 NHTSA action numbers | `FLAT_INV.zip` |
| Safety ratings | 308 variants | 176 on 3 Series, 132 on 5 Series | `SafetyRatings` API |
| Transport Canada | 728 | recall-number rows whose model is `3 SERIES`, `5 SERIES`, or `i5` | monthly VRDB CSV |
| UK DVSA | 262 | 131 3 Series and 131 5 Series | `RecallsFile.csv` |
| KBA | 97 | 11 3 Series only, 6 5 Series only, 80 multi-series cells that include a 3 or a 5 | citizen CSV `type=cars` |

No output file is over 50 MB. The largest is `complaints-api.jsonl.gz` at about 5.2 MB.

## Layout

- `data/normalized/*.jsonl.gz` — one record per source row, gzip JSONL.
- `data/derived/known_failure_modes.csv` — complaint, recall, TSB, and investigation counts by series, generation, badge, fuel, cylinders, and NHTSA component group. 4,964 rows.
- `data/derived/known_failure_modes_notable.csv` — the 1,143 rows with at least 5 complaint ODI numbers, or at least one recall campaign, or at least one investigation.
- `data/derived/generation_totals.csv` — each complaint ODI and each recall campaign counted once per generation label.
- `data/coverage/stats.json` — row counts, SHA-256 of the source archives, and the API-versus-flat comparison.
- `data/coverage/api_vs_flat.json` — campaign and ODI overlap.
- `data/coverage/model_audit_*.json` — every BMW model string seen in the flat files, and whether it was kept.
- `data/dictionaries/` — the NHTSA field layouts downloaded with the flat files.
- `scripts/build_dataset.py` — download, filter, normalize, and derive. Cache defaults to `/tmp/nhtsa-raw`.
- `scripts/bmw_series.py` — model classifier and generation assignment.

## Record fields

Every normalized record has `record_type`, `jurisdiction`, `source`, `source_url`, `source_file`, `retrieved_date`, `make`, `model`, `model_year`, `series` (`3-series`, `5-series`, or `multi`), `badge`, `fuel_hint`, `generation`, `generation_candidates`, `generation_resolution`, `chassis_codes`, `engine_code_candidates`, `component`, `component_group`, `summary`, `consequence`, `remedy`, `nhtsa_campaign_number`, `manufacturer_campaign_number`, `nhtsa_id`, and `tsb_document_id`. Source-specific columns are under `details`.

`generation_resolution` is `unique`, `ambiguous` (production windows overlap and the badge matches more than one), `chassis_code_in_model` (the model text is a chassis code such as `E46`), `unknown_year`, `spans_production_range` (KBA), or `multi_series`.

Engine codes are candidates copied from the matching variant in the catalog generation file. They are not a VIN decode. A 328i that resolves only to E90 carries `N52KP` and `N51` because that is what `makes/bmw/3-series/e90/generation.yaml` lists for the 2007–2011 328i. An ambiguous 2012 328i keeps both the E90 pair and the F30 `N20`/`N26` pair.

Complaint fuel and cylinder count come from the flat-file `FUEL_TYPE` and `NUM_CYLS` fields when those are populated. The flat file caps the narrative at 2,048 characters (`CDESCR` in `CMPL.txt`).

Manufacturer-communication rows collapse the flat-file explosion of one bulletin across several components. `details.nhtsa_document_urls` is the PDF URL returned by `https://api.nhtsa.gov/safetyIssues/byNhtsaId` when NHTSA has one. 2,556 of 3,384 IDs had at least one URL (2,625 URLs). 828 did not.

`data/normalized/bulletin-text/part-*.jsonl.gz` is the extracted text of those PDFs (seven shards, each under 2 MB). Raw PDFs are not committed. Of 2,625 URLs, 2,590 returned a PDF body: 2,570 had a text layer (`pdftotext`) and 20 were OCR'd with Tesseract after an empty text layer. 35 URLs returned an Oracle WebCenter error body instead of a PDF, and 2 PDFs had no trailer so neither tool produced text. See `GAPS.md` and `data/coverage/bulletin_extract_failures.jsonl`.

Each text record has the NHTSA ID, the BMW SI/bulletin number, the model/year rows that pointed at that URL, the NHTSA components, the full extracted text, and parsed sections where the bulletin actually had them (`SITUATION`/`COMPLAINT`, `CAUSE`, `PROCEDURE`/`CORRECTION`, part numbers, torque, labor operations, defect codes, fault codes).

`known_failure_modes.csv` and `known_failure_modes_notable.csv` gained `linked_bulletin_count`, `linked_bulletin_match` (`exact`, `overlap`, or `series_level`), and `example_linked_bulletin_ids`. The join is series + generation + badge + component group. 2,962 of 4,964 failure-mode rows have at least one bulletin. The full ID lists are in `data/derived/failure_mode_bulletin_links.jsonl.gz`. The E90-only 328i gasoline electrical bucket (361 complaints) has 21 exact bulletin links, including NHTSA IDs `10136745` and `10146659`.

## How a model becomes a generation

NHTSA model text is classified in `bmw_series.py`. Kept names include the badges NHTSA stores separately (`328I`, `328I XDRIVE`, `335I XDRIVE GT`, `530E`, `M340I`, `M3`, `M5`, `I5`, `ACTIVE HYBRID 3`, `5-SERIES GRAN TURISMO`, chassis labels such as `E46` and `E 36 SERIES`). Excluded names include 1/2/4/6/7/8 Series, X and Z models, i3/i4/i7/i8/iX, motorcycles, and MINI. The audit files list every BMW string that was seen.

The model year is then compared with `production.start_year` and `production.end_year` in the catalog generation files. Those are production spans, not US model-year boundaries, so transition years stay ambiguous instead of being forced onto one chassis. A badge narrows the candidates only when the other generation's variant list and notes do not name that badge. Gran Turismo text is mapped to F34 (3 Series) or F07 (5 Series), which are the chassis codes those generation files assign to that body. `i5` is mapped to G60 because that generation file is the one that lists it.

## Known failure modes

`known_failure_modes.csv` is the frequency table. Inside one row, `complaint_odi_count` is distinct ODI numbers and `recall_campaign_count` is distinct NHTSA campaign numbers. The same ODI is counted again in a second row when the complaint names a second component, or when cylinder count was filled on only some of its component rows. Do not add the component rows together and call the sum a count of cars. Use `generation_totals.csv` for a distinct ODI count per generation label.

The largest single bucket in the component table, for records whose year resolves only to E90, is badge `328i`, fuel `gasoline`, cylinders blank, component group `ELECTRICAL SYSTEM`: 361 ODI numbers, 60 of them marked fire, and campaigns `13V044000`, `17V676000`, and `19V472000`. The same generation label `e90` with resolution `unique` has 2,540 distinct complaint ODI numbers and 15 distinct campaigns across every badge and component. Overlap labels are separate: `e90|f30` has 1,506 ODI numbers and 20 campaigns, mostly 328i rows whose year sits in both production windows.

Complaint totals are thin before the mid-1990s because `FLAT_CMPL` contains complaints NHTSA has received since 1995. E12, E21, and E28 therefore show single-digit ODI counts even though the recall flat file goes back to the 1970s.

## API versus flat file

`recallsByVehicle` and `complaintsByVehicle` were called for every 3 Series and 5 Series model name returned by the NHTSA products API (`issueType` `r` and `c`) or by vPIC `GetModelsForMakeYear`, for model years 1967–2027 (vPIC from 1972). That was 751 model years and 1,502 calls. Responses are cached under the build cache and stored in `recalls-api.jsonl.gz` and `complaints-api.jsonl.gz`. The same ODI can appear more than once in the API file when two model names return it.

The flat files are the canonical US corpora. Every API recall campaign is already in the flat file. Twenty-three flat-file campaigns were not returned for the catalog model names, including filings whose model text is `E46`, `I5 M60 XDRIVE`, or a 1975 `530`. Twenty-five API complaint ODI numbers are absent from the filtered flat extract. Spot checks show the flat file assigns some of those numbers to a different BMW product: ODI `10000019` is model `M ROADSTER` in `FLAT_CMPL` and `M3 COUPE` in the API; ODI `10004133` is `M COUPE` in the flat file. The failure-mode table follows the flat-file model text.

## Other countries

Canada, the UK, and Germany are stored as recall records with `jurisdiction` `CA`, `UK`, and `DE`. They are not mixed into the US failure-mode counts.

- Canada names these cars `3 SERIES`, `5 SERIES`, or `i5`. There is no 328i-style badge in the monthly file.
- The UK file has a model string and a build-date range, not a US model year. The build-start year is what gets mapped onto a generation.
- KBA `Modell` is often a comma-separated list of series (`3, M3` or `X5, X3, 7, 5, 1, X6`). A cell that also names another series is `series: multi` and is not given a single chassis. The production-date span can cover several generations; those rows use `spans_production_range`.

## What was left out of the complaint records

`FLAT_CMPL` publishes the consumer's city, the dealer name and telephone, and a vehicle-operator name. Those fields are not copied into this dataset. State codes, the 11-character VIN descriptor (positions 1–11, which do not include the serial), mileage, and the narrative are kept. The NHTSA dictionary itself is in `data/dictionaries/CMPL.txt`.

## Licence and provenance

NHTSA flat files, dictionaries, and APIs are US government works. The dataset page is `https://www.nhtsa.gov/nhtsa-datasets-and-apis`. Field layouts: `RCL.txt`, `CMPL.txt`, `INV.txt`, and `TSBS.txt` under `https://static.nhtsa.gov/odi/ffdd/`. `CMPL.txt`, dated in the file as last updated 30 April 2026, says the complaints extract changed after a system update on 16–17 May 2021 and that NHTSA was still describing discrepancies at that writing.

The Canada CSV is `https://opendatatc.tc.canada.ca/vrdb_full_monthly.csv` (204,132,096 bytes, `last-modified` Wed, 25 Nov 2026 12:52:59 GMT). The catalogue record `https://open.canada.ca/data/en/dataset/1ec92326-47ef-4110-b7ca-959fab03f96d` lists the Open Government Licence - Canada. A direct HTML fetch of that page from this environment was rejected, so the licence line was taken from the catalogue extract retrieved the same day, not re-read from the live HTML.

The UK file is `https://www.check-vehicle-recalls.service.gov.uk/documents/RecallsFile.csv` (7,772,250 bytes, `last-modified` Tue, 24 Nov 2026 03:02:28 GMT). The CSV has no licence line in its header.

The KBA file is `https://www.kba-online.de/rrdb/buerger/api/rueckruf/export?format=csv&type=cars` (3,530,830 bytes, attachment name `export-fahrzeuge-2026-11-25.csv`). The portal page is `https://www.kba-online.de/rrdb/buerger/`. Neither the CSV header nor the portal HTML stated a licence. See `GAPS.md`.

SHA-256 of each downloaded source file is in `data/coverage/stats.json`.

## Rebuild

```bash
python3 datasets/nhtsa-recalls-tsb-complaints/scripts/build_dataset.py --cache /tmp/nhtsa-raw
python3 datasets/nhtsa-recalls-tsb-complaints/scripts/extract_bulletins.py --cache /tmp/nhtsa-pdfs
```

Requires Python 3 and PyYAML (`scripts/requirements.txt`). Raw zip files stay in the cache directory and are not committed. `--skip-documents` skips the per-ID `safetyIssues/byNhtsaId` lookup. `--skip-api` skips `recallsByVehicle`, `complaintsByVehicle`, and `SafetyRatings`.
