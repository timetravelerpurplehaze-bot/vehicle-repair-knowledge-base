# Gaps

Retrieved 2026-11-25. A gap is a value the task asked for that was not printed on a page that was opened. Nothing below was filled from memory.

## Where the missing workshop numbers live

BMW's repair instructions, technical data (torque and fill quantities), wiring diagrams, and P-code lookup for cars from the E30 upward are in ISTA. AIR has labor times and parts. Both are behind the Aftersales Online System.

- United States and Canada: <https://bmwtechinfo.bmwgroup.com/tisUI/>. The official site-information PDF (<https://bmwtechinfo.bmwgroup.com/tisUI/assets/site_information.pdf>, retrieved 2026-11-25) says a subscription includes ISTA fault-code diagnosis, test plans, repair instructions from the E30 upward, technical data, wiring diagrams, and P-code lookup, plus AIR. The static HTML of the TIS homepage did not include a price; the page is a JavaScript app.
- A third-party guide that says its BMW prices were checked in November 2026 prints BMWTIS as **$32 for 24 hours, $270 for 30 days, and $2,700 for one year**: <https://apeautotools.com/pages/oem-software-guide-european-manufacturers>. That is not BMW's own price page. A 2024 forum post quoted $36 / 24 hours and $3,600 / year; that post was not used as the current price.
- Outside the US and Canada the same PDF sends readers to <https://aos.bmwgroup.com>. No public price was opened for AOS.
- The old public mirror newTIS is closed. It was not used.
- Pre-2000 "Legacy" repair information is named on the TIS guide as part of the subscription. It was not opened, so E21/E12 workshop torque is still missing even though TIS claims some pre-2000 material.

Bentley prints the per-fastener tables this catalog does not have. The public product page for **B311**, BMW 3 Series (E90, E91, E92, E93) 2006–2011, ISBN-13 **978-0-8376-1723-7**, 1,424 pages, was **$199.95** at <https://bentleypubs.com/product/b311/> on 2026-11-25. The page says the book contains factory tolerances and tightening torques, BMW OBD II codes, and SAE P-codes. It does not print those tables. Other Bentley 3 Series books are listed from the publisher (E30, E36, E46, F30 2012–2015). Their prices were not all re-fetched in this pass. No Bentley G20, G30, or G60 service manual was found on the publisher pages that were opened. The archive.org full text of a Bentley E34 manual was located and was **not** copied.

Operating-fluids PDFs used here point at further BMW bulletins that were not opened: engine-oil capacities in **SI B 11 11 90**, engine oils in **SI B 11 08 98**, oil-level check in **SI B 11 04 00**. Those bulletins are the capacity tables. They were not found as public PDFs in this pass.

## Torque still missing

Public pages did not print a usable factory number for these, so they are absent rather than estimated:

- **E21, E12:** no oil-drain, spark-plug, wheel-bolt, valve-cover, or intake sentence. The only cells that name them are multi-chassis TIS lines: brake caliper to steering knuckle **95 Nm** "E12 / E21 / E23 / E24 to 5.82", shock-absorber piston rod **80 Nm** "until 5.82", and E21/E30 control arm to spring strut **65 Nm**.
- **E30, E36, E34, E39:** no owner's-manual wheel-bolt sentence. An aggregator puts several of these in "120+10 Nm". That aggregator was not treated as the manual.
- **E46 wheel bolt:** ECS kit page 130 Nm vs aggregator 120+10 Nm. No owner's-manual figure.
- **E90/E92/E93 subframe and non-M caliper** were not on an opened page. Wheel bolts were: M12x1.5, 120 Nm.
- **F10:** the 2010 5 Series manual page prints 88.5 lb ft / 120 Nm and does not print the chassis code "F10". No F10 oil-drain, caliper, or subframe page was opened. N20 valve-cover and spark-plug figures that list a 2012–2016 528i are engine rows, not an F10 chassis row.
- **F80 / G80 / F90 / G90:** no chassis-specific torque page. Bimmer Guides lists F80 with the 140 Nm F3x group; the carmanualsclub M14 sheet that was extracted does not list F80. Department Six says the F80 M3 is not in its F30 table.
- **G60 / G61:** no torque page at all.
- **Downpipe** torque for E90, F30, G20, G30, F10, and G60: none opened.
- **Ignition-coil hold-down** on the E90 and N20 coil-over-plug procedures: the pages say the coil is a press or friction fit and print no nut torque. The 1997 extract prints terminal torques (3.0 Nm and 4.5 Nm) and coil-on-wheel-arch torques for M40/M42/M43/M44 only.
- **Water-pump and thermostat bolts** for F30, G20, G30, G60: none. The 1997 extract has "All" cells (water pump M8 22 Nm / M6 10 Nm, thermostat housing M6 10 Nm) and does not assign them to those chassis.
- **Stretch vs reusable** is "not stated" unless the page says replace, torque-angle, or single-use. Most oil-drain and spark-plug lines do not say. E60 aluminum and torque-to-yield fasteners are described as single-use on a Pelican article without a list of every bolt.

BMW technical-training text that was opened and did **not** contain a number: B58 engine training (says to observe the oil-drain and filter-cover torque, does not print it), ST501 engine mechanical (says to use the TIS angle sequence), ST050 introduction (chassis years only).

## Fluids and capacities still missing

- **Engine-oil fill volume per engine** for E21, E12, E28, E34, E36, E60, E90, F30, F10, G20, G30, and G60. Printed volumes that were kept: E46 325i 6.5 L and 325xi 7.5 L; E39 525i/530i 6.5 L and 540i 7.5 L. The operating-fluids file defers capacities to SI B 11 11 90.
- **Coolant volume** except E39 (525i/530i 10.5 L, 540i 12.0 L). The mix ratio (50/50, do not exceed 60 percent, BMW coolant `82 14 1 467 704`) is in the catalog. G60 names **BMW LC-18** and does not give liters.
- **LL-01 / LL-04 / LL-17 FE+ by engine**, as a BMW approval matrix. What was printed: F30 manual names LL-01, LL-01 FE, and LL-04 (diesel); G20 and G30 manuals name LL-01 FE, LL-14 FE+, and LL-17 FE+ with SAE 0W-20 and 0W-30; G60 manual names **LL-22 FE++**. A dealer page that claims to reproduce BMW's June 2020 oil table returned HTTP 403 to a direct download and was not transcribed from the search snippet. The 2008 operating-fluids edition is older than LL-17 FE+ and still specifies API SJ/SH language and the 5W-30 part number `07 51 0 017 866`.
- **Transmission fill quantity and the fill procedure** (level at temperature, pan torque). ZF states the fluid and a 150,000 km recommendation. It does not print BMW liters. BMW's fill procedure is in ISTA/ZF repair instructions that were not opened.
- **Which 6HP/8HP** is in which 3 Series and 5 Series car. ZF lists product groups, not a BMW chassis map. The BMW part number in a TE-ML column is an OEM cross-reference in a two-column PDF, not a proof that every BMW 8HP takes `83225A12A00`.
- **Differential capacity and the fluid for open diffs on F/G cars**, and for xDrive transfer cases except the 2026 booklet's "about every 2nd or 5th oil service" lines, which do not name the oil.
- **Power-steering fluid on F30, G20, G30, G60.** The 2007 Group 32 section is hydraulic (Dexron III, CHF 7.1, CHF 11S). Electric steering is not given a fluid there.
- **Refrigerant type and charge for F10, F30, G20, G30, G60, and any R1234yf car.** The March 2008 Group 64 chart stops at E60/E61 (R134a, 810 ± 10 g including the E60 M5) and has no R1234yf row. Owner's manuals that were text-searched (E46, E39, E90, F30, G20, G30, G60) contained no "R134" or "R1234" hit. The under-hood label is the fill authority the Group 64 text itself mentions, and those labels were not photographed.
- **PAG oil quantity** on later R134a rows is "refer to repair instruction 64 52 …", which was not opened.

## Service intervals still missing

CBS on the 2015 and 2026 US booklets is condition-based. The catalogs do not invent a 10,000-mile or 15,000-mile oil rule for F/G cars. The 1999 operating-fluids line of about 15,000 miles is kept as that edition's introduction figure, and the later booklets do not repeat it.

Not found:

- Inspection I / II checklists for E21, E12, E28, E30, E34, E36 as a mileage table beyond the pre-indicator oil miles (7,500 / 6,500 / 4,000) and the final-drive miles in Group 33.
- A fixed brake-fluid month count inside the 2015 and 2026 CBS summaries. "Every 2 years" is in the 2007 operating-fluids sheet and in the E46 and E39 owner's manuals. It was not printed next to the CBS brake-fluid line in the later booklets.
- CBS reset procedure steps. Bentley and the booklets say the display exists. The button sequence was not copied.

## Parts still missing

RealOEM diagrams that were opened, one per generation, are mostly oil-filter or maintenance-service drawings. These categories were **not** on an opened page, so they have no part number here:

- Front brake rotors, wheel bearings, control arms, strut mounts, expansion tanks, oxygen sensors, thermostats
- Water pumps except Pelican `11517527799` (E36/E34/E39 fitment text)
- Ignition coils except G60 EUR 520i `12139453463`
- Brake pads except E46
- A part whose title is exactly "oil filter housing gasket". Opened diagrams print "Gasket" `11421719855` (E46 320i and E39 528i) and "Gasket set" `11429886567` (G30). FCP kit `11428637821KT1` prints that number as an OE number for an N52 housing-gasket kit; it is a kit SKU, not a single BMW part
- Engine families with no opened RealOEM diagram of their own: M20, N52, N54, N55, N20, B48, B58, M62, N62, N63, S54, S55, S58. Vendor fitment text does name M52, M54, N54, and N20B20A on other products. The US G30 530i group page prints engine **B46** and no part number. G60 numbers are from EUR 520i `11FJ-EUR-03-2025-G60-BMW-520i`, not from the USA 530i index, which did not yield a diagram URL

RealOEM blocked plain `curl` with a Cloudflare page (HTTP 403). Diagram URLs were opened through a fetch path that returned the part table. A later re-fetch confirmed the E21 table only.

## Fault codes still missing

- **SAE J2012 full text** was not copied. Generic descriptions that were opened are P0300 (re-fetched) and, in the provenance note only, P0301, P0171, P0172, P0420, P0430, P0442, P0128, P0456, P0012, P0015, P0299, P0234, and U0100 from obd-codes.com. No B-code or C-code page was opened.
- The 1,488 hex rows are one community table from 2014. They have a description and no module, no cause, and no test plan, except where a separate record says otherwise.
- **`2A82` / `2A87`:** NHTSA's copy of SI B11 02 08 was re-opened and quoted. SI B12 14 12 was opened in the research pass; its extracted `2A87` wording conflicts with B11 02 08 and was not merged. The B12 PDF was not run through `pdftotext` again in the compiling shell.
- **`30FF`:** three wordings, none of them "electric fan". ISTA's text for a given DME was not opened, so the catalog does not pick a winner.
- NHTSA's manufacturer-communications API returned HTTP 403. The recalls API for a 2009 335i returned campaigns that do not name a hex code. Only the static NHTSA PDF of SI B11 02 08 was re-read locally.
- Hex codes for diesels (DDE), DSC, and IHKA were not separated. The 2014 table does not name the module.

## Tools still missing

No BMW special-tool catalog was opened. ISTA's tool information is inside the TIS subscription described above. Numbers that were printed and kept: `83 30 0 491 074` (ECS, also Special Tool #117020), `83 30 0 495 751` (N54 injector-ground socket), `83 30 2 318 117` and `83 30 2 212 825` (FCP, comparable factory numbers for an N20/N26 balance-shaft tool), `83 30 0 495 560` (Pelican, 12-point spark-plug socket). Formats such as `11 4 280` were not on any opened page. A Pelican comment that prints `83 30 0 490 7522 pieces` was rejected because the digits run into the quantity.

## Electrical still missing

Owner's manuals that were opened (E46 2005, E39 2003, E90 2008, F30 2016, G20 2020, G30 2022, G60 2024) describe where the fuse box is and then point at a cover, a loose sheet, or `www.bmw.com/fusecard` / `fusecard.bmw.com`. **No fuse number, amp rating, or circuit name** was printed in the manual text that was extracted. The fusecard site asks for a vehicle and was not queried.

Not opened at all, so there is no fuse location row: **E21, E30, E36, E12, E28, E34, E60, F10**. Guessed carmanualdb URLs for a 2010 E60 manual and a 2014 F10 manual returned HTTP 404.

**Battery:** F30, G20, G30, and G60 manuals say to register a new battery. They do not say AGM or flooded. E46, E39, and E90 say the battery is maintenance-free and do not mention registration in the lines that were read. G30 also describes a 48-volt mild-hybrid battery that the manual says not to service. No Ah rating was printed.

## Pages that failed or were refused

- `bmwusa.com` maintenance PDF: this shell's download received no bytes before it was stopped. See the README note on the same-day retrieval.
- `bmw.ca` oil page: timed out with 0 bytes.
- `koedbmw.com` engine-oil page: HTTP 403.
- RealOEM, Pelican, ECS, bimmerbench, and `api.nhtsa.gov` manufacturer communications: HTTP 403 to plain `curl`. Pelican and RealOEM pages used above were opened by a fetch path that returned the article or the part table.
- `obd-codes.com` returned HTTP 403 to `curl`. P0300 was then fetched successfully and the technical description matched the note.
