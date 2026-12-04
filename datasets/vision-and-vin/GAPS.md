# Gaps

Retrieved 2026-11-25. These are the searches that did not produce data this catalog can train or key guidance on.

## No public BMW-specific labeled engine-bay dataset

Nothing found on Roboflow Universe, Kaggle, Hugging Face, Papers with Code, Open Images, or the academic part-segmentation sets is a labeled photo set of BMW 3 Series or 5 Series engine bays.

What does exist, and why it is not a substitute:

- Roboflow `under_the_hood` (515 images), `enginepartsdetection` (about 1.5k), and `car_engine _bay part` (8.7k images) box generic batteries, radiators, and reservoirs. None has a BMW or chassis field. Licenses are not stated on the project pages. `enginepartsdetection` includes pistons and crankshafts, which are not visible in a normal bay.
- A Chinese marketplace listing describes 622 images and 25 under-hood classes. It is a sales page, not an open dataset, and no license or price was confirmed.
- CompCars has 27,618 part images (headlight, taillight, fog light, air intake, console, steering wheel, dashboard, gear lever). Those are exterior and cabin details. The release is non-commercial and forbids redistribution.
- Open Images V7's 601 boxable classes include Car, Wheel, Tire, and Vehicle registration plate. They do not include an engine bay, a coolant reservoir, or a warning lamp. Broader image-level names such as Hood (Vehicle Part), Oil filter, and Automotive alternator exist, without per-class counts in this catalog and without a BMW label.
- BMW PressClub / Newsroom has engine and powertrain photos (B47, B48, a 2005 3.0 litre six, a 2014 inline-six, and a 2005 suspension-and-powertrain frame). See `vision/press_image_sources.jsonl`. They are unlabeled reference frames under editorial terms, not a detection dataset. Many are studio engine shots rather than a bay with the reservoirs in place.

## Custom capture is required

A guidance model that has to point at the oil cap, coolant tank, brake-fluid reservoir, or cabin filter on an E46, E90, F30, G20, E39, F10, or G30 cannot be trained from the public sets above. Those parts move between generations, and plastic covers hide them on the F and G cars.

Capture that would actually close the gap:

- One hood-open set per generation in this catalog (E21, E30, E36, E46, E90, F30, G20, E12, E28, E34, E39, E60, F10, G30, G60), with the engine code in the filename, because an N52 bay and an N54 bay in the same E90 chassis are different.
- Boxes or polygons for the parts a procedure names: oil fill, dipstick, oil filter housing, coolant reservoir, radiator cap, brake-fluid reservoir, power-steering reservoir where fitted, fuse box, battery, cabin-filter housing, and the engine cover itself.
- The same views with the cover on and the cover off.
- Dash crops of the real telltales, per cluster generation, because the public icon sets are generic symbols photographed from many brands.

Press photos can be a style reference for an illustrator. They are not a training set, and the Newsroom terms prohibit commercial reuse.

## Licensing limits

| Source | Limit |
| --- | --- |
| BMW owner's manuals | Copyright BMW AG. This catalog stores headings, color groups, and page numbers. Icon art and procedure text were not copied. The PDFs used for E46, E90, G20, E60, F10, and G30 are on a third-party host, not on bmwusa.com. BMW USA's owner's-manual page asks for a 17-character VIN and says digital manuals exist only for selected model years. |
| Newsroom and PressClub photos | Press use only, as of the legal notice last updated 6 August 2026. Commercial copying is prohibited. PressClub was scheduled to be replaced by the Newsroom on 29 October 2026. MediaPool requires written permission for any use beyond the agreed purpose. |
| CompCars | Non-commercial research. No redistribution. Images are not owned by CUHK. |
| CarDD | Prior consent for research. Commercial use and redistribution need PIC Lab authorization. Image copyright stays with Flickr and Shutterstock. |
| DVM-CAR | CC BY-NC. |
| BoxCars116k | Code README says research only. No SPDX license for the images was stated. |
| Ego4D | Signed Bristol license. Raw video may not be redistributed or shown inside a product. Credentials expire in 14 days. |
| COIN | Signed license. Videos remain on YouTube. |
| EPIC-KITCHENS-100 | Research download is public. A commercial license starts at £7,000, £19,000, or £49,000 excluding VAT depending on organisation size. It is a kitchen dataset. |
| ADE20K | Registration and a terms-of-use agreement. |
| UDA-Part | Commercial use requires the author and Johns Hopkins. The license name did not render on the fetched page. |
| Kaggle `Car_parts_dataset` | License listed as Unknown. |
| Roboflow Universe projects in `vision/datasets.jsonl` | No license text on the pages retrieved. Do not assume they are free to ship in a product. |
| Humans in the Loop parts and damage set | CC0 on the publisher page. The Hugging Face card `DrBimmer/car-parts-and-damage-dataset` says MIT. Use the publisher's CC0 statement. |
| Stanford Cars | The original download URL is documented by torchvision as gone. A GitHub rehost puts MIT on its own repository, which is not a license for the photographs. |
| SA codes (ziegler-eu.de) and Entwicklungscodes (bimmerarchiv.de) | No open license. Stored as cited code-and-description rows. |
| BimmerBench US order-guide codes | No open license. Cloudflare blocked a direct refetch from this environment (`cf-mitigated: challenge`, HTTP 403). The 1,100 rows are from the page retrieved on 2026-11-25. The page itself says years and chassis only cover the guides they obtained, and 171 chassis cells are the page's own "+N more" truncation. |
| Wikipedia engine infoboxes | CC BY-SA 4.0. They are not an OEM specification. Link targets and template names are still visible in some engine strings. |

## VIN and configuration gaps

- vPIC does not decode paint, upholstery, or SA / SALAPA options. BimmerBench says the same thing about the public decoder. A window sticker or the vehicle order is required for the option list.
- vPIC rarely stores a BMW engine code. Most 3/5 Series patterns decode to displacement and cylinder count. `Engine Model` is empty on many schemas, and on some 1990s schemas it is the literal `4-Value`. The M/N/B/S family is not in the pattern table.
- `vin/engine_by_model.jsonl` joins a decoded model name and model year to the engine family on BimmerWorld's public chassis table (114 rows for the 3 Series and 5 Series). That is a specialist compilation, not an OEM filing. A model row with no year of its own inherits the generation header, so the span can be wider than the years that model was actually sold. The E34 535i row is stored as printed: short code M30 and long code M50B35.
- mdecoder and bimmer.work advertise a VIN-to-options and production-date lookup. Neither publishes the mapping table. bimmer.work sits behind a captcha. They were not used as a source of codes. NHTSA's 565 decipherment PDFs, such as the model-year 2027 filing, list positions 4-8 with displacement, cylinders, and horsepower. They do not print the BMW family code.
- The calendar production date is still not in the VIN. 49 CFR 565.15 makes position 10 the model year and positions 12-17 a serial. The build month is on the driver's door certification label. No public table mapping the BMW serial to a build date was found.
- `GetModelsForMakeIdYear` only accepts years after 1995. Schemas in the dump do go back to 1981. NHTSA's About page says vPIC is for model years 1981 and forward, so E21 cars built 1975-1980 and E12 cars built 1972-1980 are outside it. Those cars also predate the 17-character VIN.
- Position 10 is the model year. Positions 12-17 are a serial. 49 CFR 565.15 does not define a production month. No public BMW table mapping that serial to a calendar build date was found.
- US submissions dominate the model names. `520i` does not appear in the extracted 3/5 Series decoding rows. European diesels are sparse (`328d`, `335d`, `530e`, `535d`, `540d`, `550e` do appear; many other diesel badges do not).
- Plant city is filled only when that schema has a plant pattern compatible with the model key. Many year-schemas have no plant row, so the decoder returns an empty plant even though the car was built in Munich, Dingolfing, Regensburg, or Spartanburg.
- The M3 and M5 Wikipedia infoboxes have no engine field. Engine codes for those cars are inside the generation rows (S14, S50, S54, S62, S85, and so on) only where the 3 Series or 5 Series infobox mentioned them.
- The Entwicklungscode filter keeps rows whose German description contains `3er`, `5er`, `M3`, or `M5`. The Baur E36/4Cab row is described only as a Topcabriolet and was not included. Z3 rows that use an E36 code were excluded on purpose.

## Manuals and icons that are still incomplete

These generations now have lamp headings in `vision/warning_lamp_icons.jsonl`. The limits of each source are below.

| Chassis | What was found | What is still missing |
| --- | --- | --- |
| E21 | European owner's handbook (320 and 323) linked by Beemer Lab. Eight telltales from the instrument-cluster list, with the colors printed next to them. | No part number was legible. US-market lamp differences were not in this handbook. |
| E30 | Scanned 325i/325is manual at billswebspace.com. Headings from OCR of the indicator-lamp pages. | The PDF has no text layer. A heading the OCR could not read is not listed. No part number. |
| E36 | US manual Order-No. 01 41 9 790 377, VIII/97, via an HTML conversion. Pages 20-21. | The HTML conversion jumbles the two columns, so a color that was not printed next to the heading was left blank. |
| F30 | 2016 sedan manual, part no. 01 40 2 960 440, II/15, on carmanualsonline.info. Printed pages 78 and 80. | The page between them was not in the retrieved extract, so ABS, DSC, and the tire lamps on that page are not listed. A direct PDF download from bmw-club.cz returned HTTP 403. The five-page file previously linked for F30 is not the owner's manual. |
| E28 | 1986 scan, Order No. 01 47 9 699 397, 528e/535i/M5, hosted by ShiftBMW. OCR of the telltale pages. | Same OCR limit as the E30 scan. |
| E34 | Internet Archive item `BMWE34Manual`, a 1994 scan. Telltale chapter, printed pages 35-37. | The text layer is OCR. An airbag heading was not readable in that chapter. |
| E39 | 2003 sedan and sport wagon PDF, Order No. 01 41 0 156 818, 525i/530i/540i, pages 18-22. | This is one late E39 book. Earlier E39 clusters are not a separate file. |
| E12 | No owner's manual was found on archive.org, BMW Classic, or the manual hosts that were checked. | Only two names, oil pressure and battery charge, appear in a translated 520i starting note on bmwman.ru. That is not a lamp glossary. |

E90 and E60 still do not print a full color-grouped icon glossary; they point at Check Control text.

G20, G30, and F10 manuals are two-column. `pdftotext` interleaves the columns, so a heading can be assigned to the previous color group. `Front fog lights` in the G20 extract was moved to green because the following sentence says the lamps are switched on and the next heading is `Green lights`. Other color groups in those three manuals can still be off by one heading. The E46 list was read from pages 18-21 of the 09/03 edition and is the clean one. Parenthetical words on a few E46 names, such as "while driving", are the condition printed next to a repeated heading, not a second icon title.

Official maintenance booklets describe CBS status (no service due, deadline approaching, deadline passed) and, for battery-electric models, a white indicator inside 3,000 miles or 3 months and a yellow indicator inside 1,200 miles or 1 month. They do not publish the telltale artwork. The MY2026 booklet is at `https://www.bmwusa.com/content/dam/bmw/marketUS/common/warranty-books/2026/BMW_MY26_All_Models_Maintenance_with_BEVs_2025-09-25_ADA.pdf`.

## Procedural video

- Ego4D recruited some mechanics and mentions "getting car fixed" as an example errand. It does not publish a labeled BMW repair subset.
- Ego-Exo4D's procedural domains are cooking, bike repair, and health care. No car maintenance scenario.
- EPIC-KITCHENS is kitchens.
- COIN's vehicle tasks in the public taxonomy excerpt are `ChangeCarTire` and `InstallLicensePlateFrame`. No engine-bay repair task was found.
- Firsthand advertises egocentric oil, filter, battery, and brake clips as a paid collection. It is not a public download and it is not BMW-labeled.
- LSCP (84,162 images, 12 part types) and VehicleSeg10K (11,665 images) are described in papers. A public download was not available from the pages checked. VehicleSeg10K's paper says the data will be released.

## Access that failed or is paywalled

- `ecfr.gov` returned a "Request Access" interstitial. Table VII was read from the govinfo XML for the 2024 edition of 49 CFR 565.15 instead.
- `bimmerbench.com` returned HTTP 403 with a Cloudflare challenge to this client.
- BMW TIS, ISTA, AIR, and the electronic parts catalog are paid aftersales products. They are the place a complete, chassis-correct engine-bay diagram and the official SA list actually live. They were not accessed.
- CarDD, CompCars, Ego4D, and COIN each require a signed form before download.
