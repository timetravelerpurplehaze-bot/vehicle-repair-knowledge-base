# Gaps in the owner's-manual catalog

Retrieved 2026-11-25. A row is listed here when a generation, market, year, or requested table is still missing.

The books are copyrighted BMW AG works. This folder keeps citations and the specification rows that were read. It does not keep the PDFs or a page-by-page transcript, so a full-text JSONL by section is one of the gaps below.

## Books that were not found

| Chassis | What is missing |
| --- | --- |
| E12 | A 1977 Italian user's manual for the 518, 520, 525, and 528i is listed at bmw-club.cz. The PDF was not retrieved, and the index row has no part number. German paper handbooks from 1975 and 08/1976 are sold as print copies. Archive.org still has no E12 owner's manual. |
| F11 | No 5 Series Touring handbook was found. |
| G21 | No Touring owner's manual. The X/19 navigation handbook, part 01402914002, lists G20 and G21 together. |
| G31 | No Touring handbook. A VI/18 file grouped by the host under G30/G31 is titled 5 Series Saloon, part 01402722603. |
| G60 | No sedan handbook. The VI/24 file part 01405B491C1 is titled 5 Series Touring. |
| Australia, Canada | No AU or CA handbook was identified on this pass. A Canadian French F30 part number, 01 40 2 608 634, is listed in the BMW ETK mirror at bmwfans.info and was not retrieved as a file. |

Official BMW USA and Driver's Guide pages still ask for a VIN. They did not yield a per-model PDF.

Year coverage is one or a few editions per chassis. It is not one official book for every model year and every market.

## Books found, with a hole in the file

- E21. One European English handbook. No part number, no US edition, and no tire-pressure table was read.
- E30 English scan. The PDF has no text layer. Lamp headings came from OCR. Capacities, fuses, bulbs, and tire pressures were not read from it.
- E30 German 1991 book. Bulb watts were read from the Check Control remedy list. The capacity table was not read.
- E28. The 1986 scan has no text layer. On 2026-11-25 the published URL returned HTML instead of the PDF, so the scan could not be re-fetched. Lamp headings from the earlier OCR remain in vision-and-vin. Capacities and tire pressures were not read.
- E34. The 1994 scan is OCR. The low-fuel telltale and washer capacities were read. The full fuel-tank capacity and a tire-pressure table were not. Model names on the washer page are damaged in the OCR, and the 8.5 liter row's model list is a reading of that OCR.
- E36. One US edition. The PDF footer says © 07/98 and an HTML copy of the same part number says US VIII/97. Other markets and later printings were not found. Several bulb watts in the two-column chapter were left out because the function and the wattage were not on the same line.
- E39 US 2000 sedan/wagon. The URL timed out on 2026-11-25. No specifications were read.
- E39 US 2003. Lamp headings were read earlier the same day. The capacities page was not read, and a HEAD of the URL timed out.
- F30. The host is an HTML viewer for part 01 40 2 960 440, II/15. Printed pages 78 and 80 were read for lamps. The page between them, which is where ABS, DSC, and the tire lamps sit, was not in the retrieved text. Capacities, fuses, bulbs, and tire pressures were not read. A 2012 F30 file named on bmw-club.cz returned HTTP 403.
- G20 and G30. Oil fill quantity is not a fixed number in the passages that were read. The tire grids run for many pages in two columns. One G20 330i row was read with word positions. The rest of the G20 grid and the G30 grid were not transcribed. Both books send the fuse chart to www.bmw.com/fusecard, and that chart was not copied.
- F10. The tire-pressure numbers are in a two-column table. The axle for each pair was not clear enough to store. The door-pillar label is recorded. Fuse amps were not in the extracted text.
- E46 part 01 41 0 157 605. The tire table on printed page 27 has four pressure columns and does not label them. The values are stored left to right. Sizes that share a block without their own figures were not given the neighboring size's pressures.
- E90. Tire tables start at printed page 196 and continue for several models, including a Canada-only 323i table. The six columns were not labeled clearly enough to store as front, rear, and load. Bulb rows whose heading and wattage were on different columns were left out.

## Tables the request asked for

- Warning lamps. Headings and colors are in `datasets/vision-and-vin/vision/warning_lamp_icons.jsonl`. E12 has no lamp glossary. The F30 list is missing the page between 78 and 80. E30 and E28 headings are OCR.
- Maintenance schedules. Owner's manuals that were read describe Condition Based Service and point US cars to a separate booklet. The MY2026 booklet downloaded on 2026-11-25 (32 pages, 947,562 bytes). Interval rows for the 3 Series and 5 Series are in `specs.jsonl`: oil and filter at each oil service, microfilter and key battery about every 20,000 miles, air filter about every 30,000 miles, spark plugs about every 60,000 miles, oxygen sensor at 150,000 miles, and a 1,200 mile running-in service for the M5. Brake fluid stays on Condition Based Service with no fixed mileage in that row. The booklet PDF is not in the repository. The full task checklist for every model column was not copied.
- Fluid capacities. Present for the books marked `specs_extracted` in `manuals.jsonl`. Missing for the E30 English scan, the E28 scan, the F30 viewer, the E39 2000 and 2003 US books, and the G20/G30 oil fill quantity.
- Fuse charts. Locations and page numbers are stored where they were read. Amp ratings are printed as a diagram or published at www.bmw.com/fusecard. Neither chart was copied.
- Bulb specs. Stored for E30 German, E36, one E46 book, E90, and the US E60 book. Other books were not given a bulb table on this pass.
- Tire pressures. Stored for one E46 book, in printed order, and for one G20 330i row. Other grids were located and then left untranscribed when the columns could not be assigned.

## Official sources that do not yield a file

- https://www.bmwusa.com/owners-manuals.html asks for a VIN and offers selected years only.
- https://baonline.bmw.com/ and https://baonline-int.bmw.com/ are the Driver's Guide. The public page is a language picker.
- https://faq.bmwusa.com/s/article/Digital-Owners-Manuals-BMW-USA-eb22L describes the My BMW app and the Driver's Guide. It does not list PDF files.
- A datacenter client received HTTP 403 from cdn.dealereprocess.org for a 2007 3 Series file. That file was not identified and is not in the catalog.
