# BMW 5 Series data catalog

Curated links and metadata for a vision and voice repair guide. This tree does not copy workshop-manual text, wiring diagrams, or video files. Each generation folder is self-contained so it can be read without the shared BMW files.

The parallel 3 Series catalog owns `README` at the repo root, `schema/`, `scripts/`, `makes/bmw/common/`, and CI. This directory stays inside `makes/bmw/5-series/` so the two branches can merge.

## Layout

| Folder | Chassis | What the opened pages support |
| --- | --- | --- |
| `e12/` | E12 | First 5 Series sedan, 06/1972–07/1981 |
| `e28/` | E28 | Sedan only, 04/1981–12/1987, including the first M5 |
| `e34/` | E34 | Sedan and the first Touring, 11/1987–06/1996, including both M5 engines |
| `e39/` | E39 | Sedan and Touring, 04/1995–05/2004, including the S62 M5 |
| `e60-e61/` | E60 sedan, E61 Touring | Fifth generation, 2003–2010, including the S85 M5 |
| `f10-f11-f07-f18/` | F10 sedan, F11 Touring, F07 Gran Turismo, F18 | Sixth generation. F18 was not printed on any page opened here |
| `g30-g31-g38/` | G30 sedan, G31 Touring, G38, F90 M5 | Seventh generation, market launch February 2017. G31 and G38 were not printed on the pages used for facts. F90 is printed by ECS Tuning and by a Kies Motorsports title |
| `g60-g61-g90/` | G60, G61, G90 M5, G99 M5 Touring | Eighth generation, launch October 2023, plus the plug-in-hybrid M5. G60 and G61 were not printed on the English pages. G90 and G99 are printed on the Italy price list |

M5 variants sit inside the generation that spawned them. They are not separate folders.

## Field conventions

`generation.yaml` is one mapping: `chassis_codes`, `name`, `years`, `body_styles`, `model_variants`, `engine_codes`, `transmissions`, `xdrive`, `market_notes`.

The other files are mappings whose main key is a list:

- `sources.yaml` → `sources`
- `videos.yaml` → `videos`
- `warning_lights.yaml` → `warning_lights`
- `procedures.yaml` → `procedures`

Source fields are `id`, `title`, `url`, `publisher`, `type`, `applies_to`, `tier`, `access`, `license_note`, `verified_at`.

`type` is one of `owner_manual`, `press_kit`, `technical_training`, `wiring`, `parts_catalog`, `repair_manual`, `diy_writeup`, `forum`, `spec_sheet`.

`tier` is one of `oem`, `professional_publisher`, `specialist`, `community`.

`access` is one of `free`, `paid`, `registration`.

`applies_to` always has `generation`, `years`, `models`, and `engines`. Empty lists mean the page did not name that dimension.

Video fields add `channel`, `duration`, `procedure_tags`, and `trust_rationale`. Duration is the clock time captured from the watch page. YouTube oEmbed confirms the title and channel and does not return duration.

Warning-light `severity` is `stop_now`, `service_soon`, or `info`. Only 5 Series messages, or messages whose bulletin names a 5 Series chassis, are stored here. Generic oil, battery, ABS, and airbag lamps belong in `makes/bmw/common/`.

Procedure `torque_specs` entries are public figures with a `source_id` in the same folder. If a page did not print a torque, the list is empty.

`verified_at` is 2026-11-25.

## Counts

| Folder | Sources | Videos | Warning lights | Procedures |
| --- | ---: | ---: | ---: | ---: |
| e12 | 4 | 0 | 0 | 0 |
| e28 | 7 | 1 | 0 | 1 |
| e34 | 8 | 1 | 0 | 1 |
| e39 | 17 | 13 | 0 | 7 |
| e60-e61 | 18 | 5 | 2 | 8 |
| f10-f11-f07-f18 | 20 | 11 | 0 | 9 |
| g30-g31-g38 | 20 | 7 | 6 | 5 |
| g60-g61-g90 | 19 | 0 | 7 | 4 |
| **Total** | **113** | **38** | **15** | **35** |

## How the links were checked

Every URL was requested on 2026-11-25. PressClub, BMW Group Classic, Bentley, Haynes, FCP Euro, NHTSA, BMW USA FAQ, BMW TIS, and YouTube oEmbed returned HTTP 200 from this environment. All 38 video titles and channel names match YouTube oEmbed.

Pelican Parts, RealOEM, Bimmerforums, and one ECS Tuning product page return HTTP 403 to this datacenter address. Those same URLs returned the article or catalog body through a normal browser fetch the same day, so they stay in the catalog. Treat a later 403 from a script as a block, and confirm in a browser before deleting the row.

## Depth and gaps

E39, E60/E61, F10/F07, and G30 are the deep folders: official dates where a page states them, Bentley or Haynes product pages, RealOEM samples, NHTSA bulletins, and specialist DIYs with the torques those DIYs actually print.

Thin on purpose, because the opened public record is thin:

- E12 has no engine codes, no gearbox list, no repair procedure, and no trustworthy repair video from the channels searched.
- E28 and E34 have Bentley and Haynes product pages. The sales pages do not print torques, so the procedure entries point at the books instead of inventing numbers.
- E39 has no generation-specific Check Control sentence on a legitimate page that was opened. Cooling-system, window-regulator, and oil procedures are covered. Rear subframe and trailing-arm bushings were not found as a cited article.
- E60 Active Steering, Dynamic Drive, and SMG are described in BMW history as systems. No public page that was opened describes their fault icons. The parking-brake entry is the mechanical lever.
- F11 and F07 air suspension has one community video and no factory procedure page. F18 long-wheelbase content was not found.
- G31 Touring specifications and G38 long-wheelbase content were not established from a page used here.
- G60, i5, and G90/G99 have press specifications, charging and parking-brake owner FAQs, and NHTSA bulletins. No FCP Euro, Pelican, or specialist repair video for those cars was found. The engine code S68 is not printed on the M5 pages, so it is not listed.
- Free wiring diagrams were not catalogued. Bentley’s E39 and E60 books advertise a wiring section. The official system is BMW TIS / ISTA / AIR (`bmwtechinfo.bmwgroup.com` and `aos.bmwgroup.com`).
- `f10.5post.com`, `e60.5post.com`, and `g30.bimmerpost.com` did not return a readable page. Bimmerforums is the forum index that did.
- Internet Archive copies of BMW training books were not linked. They are third-party uploads of copyrighted training material. Use TIS.

Facts in `generation.yaml` are limited to what a cited page states. Where a chassis code is missing from the press release, the note says so.
