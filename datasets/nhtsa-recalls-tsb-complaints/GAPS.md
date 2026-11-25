# Gaps

What was tried on 2026-11-25 and not obtained, or obtained only in a form that cannot be pinned to one chassis and engine. Costs are stated only where a public page gave them. No price was invented.

## BMW dealer TSB text

NHTSA's flat file stores a summary (the `Summary` field in `TSBS.txt`, up to 4,000 characters) and the manufacturer document ID, such as `B011219`. It does not store the procedure.

`safetyIssues/byNhtsaId` returned at least one `associatedDocuments` PDF URL for 2,556 of 3,384 NHTSA IDs. Some IDs have more than one file, so the URL list is 2,625. URLs were taken only from that API. Guessed paths (`MC-{id}-0001.pdf`, `{id}.pdf`) returned HTTP 404 on the samples checked earlier.

Text extraction on 2026-11-25, with poppler `pdftotext` 24.02.0 and Tesseract 5.3.4:

| Outcome | Count |
| --- | ---: |
| Unique PDF URLs | 2,625 |
| NHTSA IDs those URLs belong to | 2,556 |
| Files whose body was a PDF and was extracted | 2,590 |
| Text layer via `pdftotext` | 2,570 |
| Text layer empty, text from OCR | 20 |
| NHTSA IDs with at least one stored text | 2,521 |
| Download body was not a PDF | 35 |
| PDF saved but no trailer, no text from `pdftotext` or OCR | 2 |

The 35 non-PDF responses were HTTP 200 with `content-type: application/pdf`, but the body is an Oracle WebCenter Content error (`<?hda`, `StatusCode=-16`), about 1.2 KB. Example: `https://static.nhtsa.gov/odi/tsbs/2013/MC-10150070-9999.pdf` for NHTSA ID `10150070`. Those 35 IDs have no stored text. The per-URL list is `data/coverage/bulletin_extract_failures.jsonl`.

The two unreadable PDFs are `https://static.nhtsa.gov/odi/tsbs/2013/MC-10150032-9999.pdf` (183 bytes, starts with `%PDF-1.5`) and `https://static.nhtsa.gov/odi/tsbs/2016/MC-10151363-9999.pdf` (9,299 bytes). `pdftotext` reported `Couldn't find trailer dictionary` / `Couldn't read xref table`. `pdftoppm` failed on the same files, so OCR never saw a page.

OCR text is noisy. NHTSA ID `10016620`, file `SB-10016620-6785.PDF`, OCR'd as one page and begins `lOSILG 22 Chage 1 of 1` rather than the printed page header. The OCR string is stored. Section headers on those 20 files often do not match, so `parsed.symptoms` and `parsed.procedure_steps` are empty even when the words are in the OCR text. Counts of parsed fields below are only where the header or pattern matched:

| Parsed field present | Documents |
| --- | ---: |
| Symptoms (`SITUATION` or `COMPLAINT`) | 2,230 |
| Cause | 1,868 |
| Procedure text | 2,148 |
| Numbered procedure steps | 1,214 |
| Part numbers | 907 |
| Labor operations | 1,834 |
| Defect codes | 1,503 |
| Fault codes | 296 |
| Torque values | 134 |

A field left blank means that marker was not in the extracted text. It was not filled from the NHTSA summary or from another bulletin.

828 of the 3,384 communication IDs never had a document URL. They still have only the flat-file summary.

The PDF bytes are not in the repo. Each stored text record keeps `document_url`.

BMW AIR/ISTA/TIS is still a separate library: procedures and bulletins that were never filed with NHTSA, and the live copy after a supersession. This pull did not log into it. No public subscription price was on the pages opened for this dataset. The BMW UK VIN check and the German FIN check answer for one vehicle, not a model-year dump.

## NHTSA coverage holes

- `https://api.nhtsa.gov/products/vehicle/modelYears?issueType=r` and `issueType=c` each returned `count: 20` and only years 1949–1968. Model discovery therefore walked years 1967–2027 directly.
- `complaintsByVehicle` returns HTTP 400 with body `{"count":0,"message":"Results returned successfully","results":[]}` when that model year has no rows. Empty responses were treated as empty, not as failures.
- Complaints and recalls use different model strings for the same car. A 2010 complaint query has to use `3 SERIES`; `328I` for 2010 returns the empty 400 body. Recalls for 2011 `328I` return campaigns. Both shapes were queried when the products API or vPIC listed them.
- `FLAT_CMPL` starts with complaints received since 1 January 1995 (`CMPL.txt`). E12, E21, and E28 have recall rows and almost no complaints. The same dictionary says the extract changed after the 16–17 May 2021 system update and that discrepancies with the pre-update file were still being described as of the 30 April 2026 dictionary text.
- The complaints narrative field is `CHAR(2048)`. Longer owner narratives are cut off in the flat file. The API summary was compared and was not longer than the flat-file summary for these IDs, so no summary was replaced.
- `Safercar_data.csv` is named on `https://www.nhtsa.gov/nhtsa-datasets-and-apis`. The HTML fetched for that page was a 402-byte shell with no file href. These paths returned HTTP 404: `https://static.nhtsa.gov/ncap/Safercar_data.csv`, `https://static.nhtsa.gov/odi/ffdd/ncap/Safercar_data.csv`, `https://static.nhtsa.gov/Safercar/Safercar_data.csv`. Ratings in this dataset are from `https://api.nhtsa.gov/SafetyRatings`. Of 308 BMW 3 Series and 5 Series variants, `OverallRating` was `5` on 118 and `Not Rated` on 190. The full rating object from the API is stored on each row.
- Twenty-three recall campaigns in the flat file were not returned by `recallsByVehicle` for any catalog model name queried. The list is in `data/coverage/api_vs_flat.json`. Examples are campaigns filed under model text `E46`, `I5 M60 XDRIVE`, and `530` (1975). The flat-file rows are in `recalls.jsonl.gz`.
- Investigation `EA15001` accounts for 7,760 of 8,954 investigation rows because the flat file repeats the action once per model, year, and component. Distinct action numbers: 32.
- Consumer city, dealer name, dealer telephone, dealer address, and vehicle-operator name from `FLAT_CMPL` were not stored.

## Generation and engine

Catalog production spans overlap (E30 through 1994 and E36 from 1990, E46 through 2006 and E90 from 2004, E90 through 2013 and F30 from 2011, F30 through 2021 and G20 from 2018, and the same pattern on the 5 Series). A 2012 `328I` stays `e90|f30`. The failure-mode table does not split those rows onto one chassis.

NHTSA's published VIN is 11 characters. That is not enough to call vPIC and get the chassis and engine of a specific car. Cylinder count on a complaint is the only per-vehicle engine discriminator stored, and it is blank on many rows. Where the catalog variant has several engine codes (`N54` and `N55` on the E90 335i, `N20` and `N26` on the F30 328i), both are kept. Several catalog variants have an empty `engine_codes` list, including the E90 M3 and the G60 M5, so those badges resolve to a generation with no engine code.

`3 SERIES` and `5 SERIES` filings have no badge. They use `badge: unspecified` and only the year window.

## Transport Canada

The caRecall package documentation retrieved the same day (`https://wraysmith.github.io/caRecall/`) says the Vehicle Recalls Database API requires a key from `https://tc.api.canada.ca/en/detail?api=VRDB`, and its tests call `https://vrdb-tc-apicast-production.api.canada.ca/eng/vehicle-recall-database/v1/`. No key was available. The keyless monthly CSV linked from the open.canada.ca dataset record was used instead. It does not carry a badge, a component-level parts description beyond `SYSTEM_TYPE_ETXT`, or a remedy field. French text is kept beside the English comment. Models other than `3 SERIES`, `5 SERIES`, and `i5` were not 3 Series or 5 Series names in this file (`K1600 Grand America` and the X models were left out).

## United Kingdom

`https://www.check-vehicle-recalls.service.gov.uk/recall-type/vehicle/make/` returned HTTP 403 to a plain HTTP client. The CSV linked from that service, `https://www.check-vehicle-recalls.service.gov.uk/documents/RecallsFile.csv`, returned HTTP 200. The DVSA MOT recalls API (the mock described at `https://github.com/dvsa/recalls-mock-api`) is VIN-level and needs a JWT and an `x-api-key`. It was not called. The archived `dvsa/vehicle-recalls-api` repository describes `GET /recalls?make=&vin=` and is not a model catalog. BMW was not in the July 2023 DVSA list of manufacturers sending daily recall feeds (`https://content.govdelivery.com/accounts/UKDVSA/bulletins/3653be7`); that bulletin does not say the monthly SMMT file stopped covering BMW. The CSV that was downloaded does contain BMW 3 Series and 5 Series rows.

The UK file has no model year. Generation uses the build-start year when the date is present, so many rows stay unresolved or ambiguous. MINI rows filed under make `BMW` were dropped.

## Germany (KBA)

`https://www.kba-online.de/rrdb/buerger/api/rueckruf/export?format=csv&type=vehicles` and `type=vehicle` returned HTTP 400. The portal bundle `assets/index-BjbYRKRX.js` links `api/rueckruf/export?format=csv&type=cars`, which returned HTTP 200 and `export-fahrzeuge-2026-11-25.csv`. A GovData fetch for the same dataset did not return a page, so a Datenlizenz Deutschland statement was not confirmed from an official page and is not claimed here.

The KBA's own description, on `https://www.kba.de/DE/Themen/Marktueberwachung/Rueckrufe/Rueckrufdatenbank/rueckrufdatenbank_inhalt.html`, says the database is successive measures since 1 May 2004 and is not every manufacturer action. The `Modell` cell is often several series at once. Eighty of the 97 kept rows are `multi` for that reason. A multi-series row is a recall that names a 3 or a 5 among other BMWs. It is not evidence that every listed series has the defect, and it is not given one chassis code.

KBA does not publish BMW TSB or service-bulletin text.

## Not in any of these sources

Warranty-claim rates, the BMW technical service bulletin index inside ISTA, and per-VIN open-campaign status for a specific car are not in the files above. NHTSA early-warning (TREAD) aggregate reports were not part of this pull.
