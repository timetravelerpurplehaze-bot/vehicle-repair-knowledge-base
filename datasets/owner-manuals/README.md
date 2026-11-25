# BMW owner's manuals

**Internal use only, do not redistribute.**

This folder is a catalog of BMW owner's manuals, Driver's Guides, and the one maintenance booklet URL found for the 3 Series and 5 Series. It stores the citation for each book and the specification rows that were read out of it: fluid capacities, bulb watts, tire pressures, fuse locations, and maintenance statements, each with a printed page when one was read.

The PDF files and the page-by-page text stay out of git. BMW AG holds the copyright in the books. A private repository does not change that, and GitHub's file limits are a separate constraint. `scripts/build_catalog.py` reprints the tables already in this folder. It does not download the books.

Every row was retrieved on **2026-11-25**.

Warning-lamp headings already extracted from these books are in `datasets/vision-and-vin/vision/warning_lamp_icons.jsonl`. This folder does not copy those headings again.

## Layout

| Path | What it is |
| --- | --- |
| `manuals.jsonl` | 29 owner's manuals, 2 navigation supplements, 3 official portals, and 1 US maintenance booklet |
| `specs.jsonl` | Structured capacities, bulbs, pressures, fuse locations, and maintenance statements |
| `sections.jsonl` | Section title and printed page. The section body is not stored |
| `GAPS.md` | Generations, years, markets, and tables that are still missing |
| `scripts/build_catalog.py` | Rewrites the three JSONL files from the rows in the script |
| `scripts/check_catalog.py` | Checks JSON, unique ids, and that every spec points at a manual |

## What was found

Counts are books, not model years. A host filename year is often later than the printed edition.

| Chassis | Books | What the edition line says |
| --- | --- | --- |
| E21 | 1 | European English handbook, 320 and 323. No part number |
| E30 | 2 | English 325i/325is scan, no part number. German 1991, Bestell-Nr. 01 40 9 786 010 |
| E36 | 1 | US, part 01 41 9 790 377, PDF footer © 07/98. An HTML copy of the same number says US VIII/97 |
| E46 | 3 | 325Ci/330Ci © 08/00. 320i–330xi © 09/03, part 01 41 0 157 602. 325i/325xi © 09/03, part 01 41 0 157 605 |
| E90, E91 | 1 | US © 10/08, part 01 41 2 602 099. Sports Wagon procedures are in the same book |
| E92, E93 | 2 | US iDrive books, part 01 41 2 600 967 (09/08) and part 01 41 2 603 085 (© 08/09). Downloads returned HTTP 403 |
| F30 | 1 | 2016 sedan viewer, part 01 40 2 960 440, II/15. Two lamp pages were read |
| F31 | 1 | UK Touring handbook, part 01 40 2 927 924, VI/14. Download returned HTTP 403 |
| F34 | 1 | 2015 Gran Turismo handbook, part 01402964174, index row only |
| G20 | 1 | 3 Series sedan, part 01405A38F56, VI/21 |
| G21 | 0 | No Touring owner's manual. A 2020 Navigation, Entertainment, Communication handbook, part 01402914002, lists G20 and G21 |
| E12 | 1 | 1977 Italian user's manual listed for 518, 520, 525, and 528i. No part number, PDF not retrieved |
| E28 | 1 | 528e/535i/M5, order 01 47 9 699 397, 1st edition 30 VIII/86. Scan |
| E34 | 1 | Archive scan titled 1994. Capacity pages name 518i through 540i. No part number |
| E39 | 4 | German © 02/98. US 2000 sedan/wagon URL. M5 © 09/00, part 01 41 0 155 429. US 2003, order 01 41 0 156 818 |
| E60, E61 | 2 | UK handbook © 09/05, part 01 41 0 159 725. US © 08/08, part 01 41 2 600 721 |
| F07 | 2 | UK handbook part 01 40 2 954 261, II/15, download HTTP 403. US handbook part 01 40 2 954 285, II/15, HEAD HTTP 200, 5,307,119 bytes |
| F10 | 1 | 5 Series sedan, part 01 40 2 972 586, VI/16 |
| F11 | 0 | No Touring handbook found |
| G30 | 2 | US sedan part 01405A37F46, VI/21. UK Saloon handbook part 01402722603, VI/18 |
| G31 | 0 | The 2018 handbook filed under G30/G31 is titled Saloon |
| G60 | 0 | No sedan handbook found |
| G61 | 1 | UK Touring handbook, part 01405B491C1, VI/24. Download returned HTTP 403 |

Two navigation supplements are cataloged. Part 01402914002, X/19, lists the G20 and G21. Part 01402978812, II/17, is a US English Navigation, Entertainment, Communication book whose chassis is not printed in the edition line. The E36 and E46 title pages say a quick reference guide is bound into the owner's manual.

The MY2026 maintenance booklet is 32 pages and 947,562 bytes. Interval rows for the 3 Series and 5 Series are in `specs.jsonl`. The PDF is not in this folder. Stored PDF count: 0. Stored full-text pages: 0.

## Regenerate and check

From the repository root:

```bash
python3 datasets/owner-manuals/scripts/build_catalog.py
python3 datasets/owner-manuals/scripts/check_catalog.py
```
