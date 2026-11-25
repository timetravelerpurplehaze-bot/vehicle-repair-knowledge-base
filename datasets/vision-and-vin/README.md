# Vision and VIN data for BMW 3 Series and 5 Series

This directory is a catalog of public image and video datasets, dashboard-icon references, press photos, and the configuration data needed to key repair guidance to a specific BMW. It stores metadata, citations, and small derived tables. It does not store dataset binaries, owner's-manual PDFs, or icon artwork.

Every factual row has a `source_url` (or a source field that names the NHTSA file) and was retrieved on **2026-11-25**.

## Layout

| Path | What it is |
| --- | --- |
| `vision/datasets.jsonl` | 28 public datasets: parts, damage, dash icons, engine-bay attempts, fine-grained cars, and procedural video |
| `vision/open_images_vehicle_classes.jsonl` | Vehicle-related class names that actually appear in the Open Images lists |
| `vision/stanford_cars_bmw_classes.jsonl` | The 13 BMW class names in Stanford Cars |
| `vision/warning_lamp_icons.jsonl` | 138 lamp headings, color groups, and pages from BMW owner's manuals |
| `vision/press_image_sources.jsonl` | BMW Newsroom / PressClub usage terms and engine or powertrain photo pages |
| `vin/vpic/` | NHTSA vPIC patterns for BMW 3 Series and 5 Series |
| `vin/models_by_year.jsonl` | BMW model names NHTSA lists for 1996-2026, filtered to 3 Series and 5 Series |
| `vin/model_year_codes.jsonl` | VIN position 10, from `vpic.fvinmodelyear2`, checked against 49 CFR 565.15 Table VII |
| `vin/production_date.json` | Why the VIN does not contain a build month |
| `vin/engine_by_model.jsonl` | 3 Series and 5 Series rows from the BimmerWorld engine-code table, joined to a decoded model and year |
| `vin/type_codes.jsonl` | Entwicklungscodes whose bimmerarchiv description is a 3er, 5er, M3, or M5 |
| `vin/engines_by_generation.jsonl` | Wikipedia infobox production years and engine families |
| `vin/sa_codes.jsonl` | Community SA / SALAPA code list |
| `vin/us_order_guide_codes.jsonl` | US ordering-guide paint and option codes as published by BimmerBench |
| `scripts/` | Re-runnable fetch and extract scripts |
| `vin/tests/test_decode_bmw_vin.py` | Decoder checks against saved NHTSA API results |

## Coverage counts

Counted from the files in this directory:

| Table | Rows |
| --- | --- |
| Vision datasets | 28 |
| Open Images vehicle-related class rows | 50 (boxable list plus the broader V7 name list; some names appear in both) |
| Stanford Cars BMW classes | 13, of which 5 are 3 Series or 5 Series |
| Warning-lamp references | 247, from the six manuals in the first pass plus E21, E30, E36, F30, E28, E34, E39, and the two E12 names that a starting note actually states |
| Press photo and terms records | 9 |
| vPIC WMIs kept for BMW cars | 12 |
| vPIC schema links for those WMIs | 230 |
| vPIC pattern rows tied to a 3/5 Series model schema | 16,979 |
| Decoding rows (model pattern x WMI x year range) | 1,231 |
| Distinct vPIC model names in those rows | 60 |
| NHTSA model-by-year rows, 1996-2026, 3/5 Series names only | 315 |
| Position-10 year codes | 30 |
| Entwicklungscode rows | 86 |
| Wikipedia generation infoboxes | 17 |
| Engine family rows, 3 Series and 5 Series | 114, from the BimmerWorld chassis table, joined by model name and year |
| SA codes | 5,194 |
| US order-guide paint and option rows | 1,100 (188 paint, and the page's other sections sum to the 912 options it advertises) |

vPIC model names run from 1981 through a 2027 i5 schema. The names are the ones BMW submitted to NHTSA (318i, 328i, 330i, 340i, 525i, 530i, 540i, 550i, M3, M5, ActiveHybrid 3, ActiveHybrid 5, i5, and the rest in `vin/vpic/extract_summary.json`). A European-market name such as 520i is not among them.

## Vision

`vision/datasets.jsonl` is the index. Priority was anything that can recognize parts, an engine bay, a component, a dash telltale, or damage, with BMW called out when the source actually names BMW.

What is usable today:

- Exterior part segmentation exists (Humans in the Loop CC0, DSMLR's 500 images, PASCAL-Part, several Roboflow sets). None of them label the make.
- Damage segmentation exists (CarDD, and the damage half of the CC0 set). Not BMW-specific.
- Generic dash-icon photos exist (the Kaggle 554-image set under the Open Data Commons license line, plus Roboflow boxes). They are not BMW Check Control icons.
- A few Roboflow projects box batteries, fuse boxes, and reservoirs under an open hood. Licenses are unstated, class names are rough, and none are BMW.
- Stanford Cars and CompCars can tell a 2012 3 Series sedan from other cars. They do not show the bay.

The BMW owner's manuals are the icon reference for a dash set that still has to be drawn or photographed. Records keep the heading, the color group, the page, and the printed part number. They do not keep the icon or the manual's instructions. Editions used:

| Manual id | Printed edition | Chassis |
| --- | --- | --- |
| `bmw.3.e46.om-01410157605` | Part-No. 01 41 0 157 605, © 09/03 BMW AG. Title page names 325i and 325xi. | E46 |
| `bmw.3.e90.om-01412602099` | Part no. 01 41 2 602 099, © 10/08 BMW AG | E90 / E91 |
| `bmw.3.g20.om-01405A38F56` | Part no. 01405A38F56, VI/21 | G20 |
| `bmw.5.e60.om-01412600721` | Part no. 01 41 2 600 721, © 08/08 BMW AG. Title page names 528i, 535i, 550i and xDrive variants. | E60 |
| `bmw.5.f10.om-01402972586` | Part no. 01 40 2 972 586, VI/16 | F10 |
| `bmw.5.g30.om-01405A37F46` | Part no. 01405A37F46, VI/21 | G30 |

The host filenames on carmanualdb say "2005" and "2009". The edition dates printed in the PDFs are the ones in the table. E90 and E60 explain most lamps with Check Control text rather than a printed icon glossary, so those two files only have the short "indicator lamps without text messages" list.

Press photos of engines are listed in `vision/press_image_sources.jsonl`. The Newsroom legal notice (updated 6 August 2026) limits that material to press use.

## VIN and configuration

The decoding tables come from the public NHTSA PostgreSQL dump `vPICList_lite_2026_11` (updated 14 November 2026, plain zip 72.8 MB on the downloads page). Pattern keys follow `vpic.spvindecode_core`: VIN positions 4-8, a `|`, then positions 10-17. `*` is one character. `[AB]` is a character class.

`scripts/decode_bmw_vin.py` reads those rows. For a partial VIN and a model year it returns the model, the positions 4-8 type code, series text, body, drive, displacement, cylinders, fuel, and plant when a matching pattern exists. It then joins `vin/engine_by_model.jsonl`: the BMW engine-family code for that model name and year, from the BimmerWorld 3 Series and 5 Series tables. Several families can match one name. A 2011 328i comes back as both the N52 and the N51, which is what that table lists for the E90-generation 328i. It does not reimplement NHTSA's cubic-inch-to-liters formula, so a car whose only displacement pattern is in cubic inches comes back without `displacement_l`. The November 2026 dump often stores BMW engines as displacement and cylinder count. The string `4-Value` is stored because that is the Engine Model value NHTSA recorded for some 1990s cars. It is not a BMW engine code.

WMIs kept, after `DecodeWMI` named the make BMW, are `WBA`, `WBS`, `4US`, `5UM`, `WBY`, `WAP`, `3MW`, `3MF`, `WBX`, `5UX`, `5YM`, and `WB5`. Mini (`WMW`, `WMZ`) and the Toyota-badged `WZ1` row are not used as 3/5 Series patterns. Motorcycle WMIs `WB1`, `WB3`, and `WB4` are not either.

Position 10 is the model year, not the build date. See `vin/production_date.json`.

Option codes are not in vPIC. Two public compilations are included, each with its own license note:

- `vin/sa_codes.jsonl` from [Ziegler's SA-code page](https://www.ziegler-eu.de/bmw-sa-codes/). German descriptions. No open license on the page.
- `vin/us_order_guide_codes.jsonl` from [BimmerBench](https://bimmerbench.com/codes/), which says it read 36 BMW of North America ordering guides, 2009-2026. Chassis cells that contain `+` are truncated on that page and are stored as truncated.

Entwicklungscodes are from [bimmerarchiv.de](https://www.bimmerarchiv.de/e-code/). Engine families by generation are Wikipedia infoboxes (CC BY-SA 4.0), not BMW workshop literature. The M3 and M5 infoboxes do not include an engine field.

## Licenses

| Data | License |
| --- | --- |
| NHTSA vPIC dump, vPIC API, 49 CFR 565.15 | U.S. government work |
| Open Images images | CC BY 2.0 |
| Humans in the Loop parts and damage set | CC0 1.0 on the publisher page. A Hugging Face mirror card says MIT; that tag disagrees with the publisher. |
| Wikipedia infoboxes | CC BY-SA 4.0 |
| CompCars, CarDD, DVM-CAR, BoxCars, Ego4D, COIN | Research or signed-license terms. Not a training-data grant. See each row. |
| Kaggle dashboard icons | Open Data Commons line as shown by Kaggle |
| BMW manuals, Newsroom photos, MediaPool | BMW AG copyright. Editorial or owner use only. Not redistributed here. |
| SA codes, Entwicklungscodes, BimmerBench codes | Community or specialist compilations with no open license stated. Cited indexes only. |
| Most Roboflow Universe projects in the catalog | License not stated on the page retrieved 2026-11-25 |

## Regenerate

Scripts read the network or a local cache and write only this directory. They do not download image zip files.

```bash
# NHTSA patterns. The plain SQL dump is about 322 MB unzipped; keep it outside the repo.
curl -fL -o /tmp/vPICList_lite_2026_11.plain.zip \
  https://vpic.nhtsa.dot.gov/downloads/vPICList_lite_2026_11.plain.zip
unzip -o /tmp/vPICList_lite_2026_11.plain.zip -d /tmp
python3 scripts/extract_vpic_bmw.py /tmp/vPICList_lite_2026_11.sql --out vin/vpic

# SA codes, type codes, model years, Wikipedia infoboxes, Open Images class names, Stanford class names.
python3 scripts/build_configuration.py --cache /tmp/vrkb-fetch --out vin

# Lamp headings. Needs pdftotext. PDFs are cached under /tmp and are not committed.
python3 scripts/extract_warning_lamps.py --out vision/warning_lamp_icons.jsonl
python3 scripts/add_manual_lamps.py --out vision/warning_lamp_icons.jsonl
python3 scripts/build_engine_map.py --out vin/engine_by_model.jsonl

python3 -m unittest vin/tests/test_decode_bmw_vin.py
python3 scripts/decode_bmw_vin.py WBA8B3G5********* --year 2016
```

`build_configuration.py` will call the vPIC models-by-year API if `bmw_models_by_year.json` is not already in the cache. `GetModelsForMakeIdYear` only accepts model years after 1995, which is why that file starts at 1996. Older cars are in the vPIC pattern dump when BMW submitted a schema.

## Tests

`vin/tests/test_decode_bmw_vin.py` checks six partial VINs against the models, bodies, cylinder counts, fuels, and drive types returned by `DecodeVinValues` on 2026-11-25, and checks the position-10 table against 49 CFR 565.15 Table VII (2024 edition). The tests do not call the network.
