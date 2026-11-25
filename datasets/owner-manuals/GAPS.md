# Gaps in the owner's-manual catalog

Retrieved 2026-11-25. A row is listed here when a generation, market, year, or requested table is still missing.

The books are copyrighted BMW AG works. This folder keeps citations and the specification rows that were read. It does not keep the PDFs or a page-by-page transcript, so a full-text JSONL by section is one of the gaps below.

## Books that were not found

| Chassis | What is missing |
| --- | --- |
| E12 | No owner's manual, Driver's Guide, or Betriebsanleitung. Archive.org searches for an E12 owner's manual and for an E12 Betriebsanleitung returned nothing. A translated starting note names two lamps and is filed under vision-and-vin, not as a manual. |
| E92, E93 | The US 10/08 book covers the sedan and the Sports Wagon (E90/E91). No coupe or convertible book was found. |
| F31, F34 | Only a 2016 F30 sedan viewer was found. No Touring and no Gran Turismo book. |
| F07, F11 | Only a VI/16 F10 sedan book was found. No Gran Turismo and no Touring book. |
| G21, G31 | The VI/21 books are sedan only. No Touring book. |
| G60, G61 | Archive.org search for a G60 owner's manual returned nothing. The US portal is VIN-gated and was not bulk-downloaded. |
| Navigation, iDrive, quick reference as separate files | No supplement PDF was found. Where a quick reference exists, it is a section of the owner's manual. |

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
- Maintenance schedules. The books that were read describe the BMW Maintenance System or Condition Based Service and, for US cars, point to a separate Maintenance Booklet. Fixed-mileage charts were not in those chapters. The BMW USA MY2026 maintenance booklet URL is in `manuals.jsonl`. Its HEAD timed out, so its interval tables were not read. The E39 M5 book does state a 1,200 mile oil service for the manual transmission and differential, and several books state that the transmission fluid is a lifetime fill. Those statements are in `specs.jsonl`.
- Fluid capacities. Present for the books marked `specs_extracted` in `manuals.jsonl`. Missing for the E30 English scan, the E28 scan, the F30 viewer, the E39 2000 and 2003 US books, and the G20/G30 oil fill quantity.
- Fuse charts. Locations and page numbers are stored where they were read. Amp ratings are printed as a diagram or published at www.bmw.com/fusecard. Neither chart was copied.
- Bulb specs. Stored for E30 German, E36, one E46 book, E90, and the US E60 book. Other books were not given a bulb table on this pass.
- Tire pressures. Stored for one E46 book, in printed order, and for one G20 330i row. Other grids were located and then left untranscribed when the columns could not be assigned.

## Official sources that do not yield a file

- https://www.bmwusa.com/owners-manuals.html asks for a VIN and offers selected years only.
- https://baonline.bmw.com/ and https://baonline-int.bmw.com/ are the Driver's Guide. The public page is a language picker.
- https://faq.bmwusa.com/s/article/Digital-Owners-Manuals-BMW-USA-eb22L describes the My BMW app and the Driver's Guide. It does not list PDF files.
- A datacenter client received HTTP 403 from cdn.dealereprocess.org for a 2007 3 Series file. That file was not identified and is not in the catalog.
