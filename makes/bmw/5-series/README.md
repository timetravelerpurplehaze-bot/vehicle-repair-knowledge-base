# BMW 5 Series data catalog

Curated links and metadata for a vision and voice repair guide. This tree does not copy workshop-manual text, wiring diagrams, or video files.

Records follow catalog schema `1.0.0` from the 3 Series branch (`schema/` and `scripts/validate_catalog.py`). Those shared files are not modified here. Folder names are a single chassis code because `generation_code` must match the folder and may not contain a hyphen. The other chassis codes for that generation stay in `chassis_codes`.

| Folder | Chassis covered |
| --- | --- |
| `e12/` | E12 |
| `e28/` | E28, including the first M5 |
| `e34/` | E34 sedan and Touring, including both M5 engines |
| `e39/` | E39 sedan and Touring, including the S62 M5 |
| `e60/` | E60 sedan and E61 Touring, including the S85 M5 |
| `f10/` | F10 sedan, F11 Touring, F07 Gran Turismo. F18 was not printed on a page used here |
| `g30/` | G30 sedan and the F90 M5. G31 and G38 were not printed on the pages used for facts |
| `g60/` | Eighth-generation sedan and Touring, i5, and the G90/G99 plug-in-hybrid M5 |

`scripts/validate_catalog.py` reported: validated 40 files, 272 records, after the field rewrite.

## Counts

| Folder | Sources | Videos | Warning lights | Procedures |
| --- | ---: | ---: | ---: | ---: |
| e12 | 4 | 0 | 0 | 0 |
| e28 | 7 | 1 | 0 | 1 |
| e34 | 8 | 1 | 0 | 1 |
| e39 | 17 | 13 | 0 | 7 |
| e60 | 19 | 18 | 8 | 8 |
| f10 | 21 | 18 | 11 | 9 |
| g30 | 21 | 17 | 19 | 5 |
| g60 | 19 | 0 | 7 | 4 |
| **Total** | **116** | **68** | **45** | **35** |

E60 has 18 videos, all from FCP Euro, ShopLifeTV, or E39Source. F10 has 18 videos, 17 from FCP Euro, ECS Tuning, or Kies Motorsports, plus one community F11 air-suspension film. G30 has 17 videos, 15 from FCP Euro, ECS Tuning, or Kies Motorsports, plus two community cabin-filter and oil films. Titles and channels were checked with YouTube oEmbed on 2026-11-25. No G60 or i5 repair video from those channels was found.

Warning lights for E60, F10, and G30 now include paraphrases from the US owner's manuals hosted at CarManualDB:

- E60: online edition part `01 41 2 600 721` (08/08), 528i, 535i, 550i, and xDrive.
- F10: 2016 sedan online edition part `01 40 2 972 586` (VI/16).
- G30: sedan online edition part `01405A37F46` (VI/21).

E60 also keeps the earlier Pelican CBS and parking-brake notes. G30 also keeps the NHTSA Check Control bulletins.

## Gaps

- E12 still has no engine codes, torques, or repair video on the pages opened.
- E39 still has no generation-specific Check Control list. A 5 Series manual of that era was not opened for lamps.
- F18, G31, and G38 are not documented from a page that prints those codes.
- G60 and i5 have press specifications, charging and parking-brake FAQs, and NHTSA bulletins, and no specialist repair video.
- S68 is still not printed on the M5 pages that were opened.
- No free wiring diagrams. Official wiring remains BMW TIS/ISTA/AIR.
