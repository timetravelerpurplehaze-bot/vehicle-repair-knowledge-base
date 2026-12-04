# BMW 3 Series and 5 Series torque specifications (public pages only)

Collected 25 Nov 2026. Every number below was copied from a page opened in this session (WebFetch, curl, or a full-page retrieval saved from that URL). Nothing was filled in from memory. Snippets are trimmed to the words that contain the number. Bentley full-text mirrors on archive.org were not copied. Chassis codes are recorded only when the page prints them.

Tiers used: `official_oem` = owner-manual wording on a public host; `specialist` = TIS-style tightening page on a third-party host; `professional` = Pelican Parts, FCP Euro, or ECS Tuning; `community` = forum, compiled sheet, or aggregator.

Torque-to-yield / replace-bolt is `not stated` unless the snippet says otherwise.

---

## Conflicts resolved by opening the pages

### 1. F30 wheel bolts: 140 Nm vs 120 Nm vs 115 Nm — CONFLICT

The carmanualsclub PDF named `Tightening Torques Wheels with tyres.pdf` prints **140 Nm** for an **M14x1.25 wheel bolt** on **F20/F21/F22/F23/F30/F31/F32/F33/F34/F35/F36**. It also prints “Wheel bolts must not be oiled!” F80 is not in that type list.

Lemon Manuals for a 2014 335i xDrive prints the same 140 Nm and the same chassis list. Those two agree.

FCP Euro’s F30 rear-brake article prints **120Nm or 89 ft-lbs**. Department Six repeats **120 Nm / 89 ft-lb** and cites FCP Euro. Those agree with each other and conflict with the 140 Nm pages.

FCP Euro’s F30 M-Sport front-brake article prints **115Nm or 85 ft-lbs** in the spec list and “Torque the lug bolts to 85 ft-lbs” in the steps. That conflicts with both 140 Nm and 120 Nm.

An FCP product page that prints 120 Nm is for an **M12x1.5** lug bolt (listing includes 128i, 135i, 318i). It was not used as an F30 M14 figure.

### 2. E60 2005 530i owner’s manual — verified, 88.5 lb ft/120 Nm

`https://www.carmanualsonline.info/bmw-530i-2005-owners-manual/?srch=torque` returned **HTTP 403** (Cloudflare). The same manual text was opened at autoguidegalaxy, page 187 of 221. It prints **88.5 lb ft/120 Nm**. A 5series.net post quotes that same sentence. They agree. The forum is a quotation of the manual, not a separate measurement.

### 3. E92 / E90 M12x1.5 wheel bolt — verified, 120 Nm, sources agree

Lemon Manuals (2012 335is 2D coupe, section titled E92) prints **120 Nm** for wheel bolt type **E81, E82, E87, E88, E90, E91, E92, E93, E84**, thread **M12x1.5**. workshop-manuals.com for an E92 323i (N52K), labeled BMW AG - TIS, issue status (12/2007), prints **120 Nm** for **E81–E93**, thread **M12x1.5**. They agree. The Lemon page’s type list includes E84; the workshop-manuals page’s type list stops at E93.

### 4. Other conflicts (not the three named checks)

- FCP F30 rear guide pins: the same line prints **28Nm or 12 ft-lbs**. 28 Nm and 12 ft-lb are not the same quantity. Internal conflict on that page. Department Six prints **28 Nm / 21 ft-lb** for the same job and cites FCP. The Nm matches FCP; the ft-lb does not.
- E28 535i compiled sheet: **17 mm engine oil drain plug 33±3 Nm**. The 1997 BMW tightening-torque extract prints **Oil drain plug / All / M12 x 1.5 / 25 Nm**. Pelican’s E30/E36 article prints **25 Nm (18 ft-lbs) for the 17mm**. Those 25 Nm pages conflict with 33±3 Nm. The E28 sheet does not say the 17 mm plug is M12.
- E46 wheels: ECS E46 M3 big-brake-kit instructions print **Wheels 130 Nm (96 Ft-lbs)**. Bimmer Guides puts E46 in a **120+10 Nm** group. They conflict. No E46 owner-manual sentence was opened.
- Bimmer Guides puts **E60/E61** in **120+10 Nm or 88.5+7.37 Ft-lb**. The 2005 530i manual prints **88.5 lb ft/120 Nm** with no “+10”. Tolerance conflict.

---

## Wheel bolts

### R1 — F30-family M14 wheel bolt, 140 Nm

- Generation/engine: page type list F20/F21/F22/F23/F30/F31/F32/F33/F34/F35/F36. No engine.
- Fastener: “1AZ Wheel bolt”
- Value: 140 Nm. Second block: “M14 140Nm” and “M14/AF 17 … Tightening torque 140Nm”
- TTY/replace: not stated. Page says wheel bolts must not be oiled.
- Source: carmanualsclub PDF (content-disposition filename “Tightening Torques Wheels with tyres.pdf”). URL https://carmanualsclub.com/files/e809315049d81673f11308b227228687e034daae09804e715d580da2f233588f.pdf . Publisher carmanualsclub. Tier specialist.
- Snippet: `1AZ Wheel bolt F20 / F21 / F22 / F23 / F30 / F31 / F32 / F33 / F34 / F35 / F36 M14x1.25 ... 140 Nm`
- Second URL: https://lemon-manuals.gy/BMW/2014/335i%20xDrive%20Standard%20Trans/Repair%20and%20Diagnosis/Suspension/Wheels%20%26%20Tire%20System/Wheel%20And%20Tires%20-%20Tightening%20Torques%20-%20F30/Wheels/36%2010%20Wheels/ — **agree** (140 Nm, same chassis list, same M14x1.25).

### R2 — F30 lug bolts, 120 Nm / 89 ft-lbs

- Generation: “BMW F30”. Article also says the DIY includes 2-series, 3-series, and 4-series. No engine.
- Fastener: “BMW Lug Bolt Torque”
- Value: “120Nm or 89 ft-lbs, of torque”. Step text: “Torque the bolts to 120Nm.”
- TTY/replace: not stated
- Source: “How To Replace BMW F30 Rear Brake Pads & Rotors”, Christian Schaefer, 05/13/2021. https://www.fcpeuro.com/blog/how-to-replace-bmw-f30-rear-brake-pads-rotors . FCP Euro. professional.
- Snippet: `BMW Lug Bolt Torque = 120Nm or 89 ft-lbs, of torque`
- Second URL: https://www.departmentsix.com/articles/bmw-f30-f31-f34-torque-specs — **agree** with 120 Nm / 89 ft-lb, and **conflict** with R1.

### R3 — F30 M-Sport lug bolts, 115 Nm or 85 ft-lbs

- Generation: “F30/F31/F34 BMW 3-Series with M-Sport Package” (also F32/F33/F36 and F22/F23 with M-Sport). No engine.
- Fastener: “BMW Lug Bolts”
- Value: “115Nm or 85 ft-lbs, of torque”. Step text: “Torque the lug bolts to 85 ft-lbs.”
- TTY/replace: not stated. Caliper bolts on the same page: “If you replace the bolts as BMW tells you to”
- Source: “How To Replace BMW F30 M-Sport Front Brake Pads & Rotors”, Christian Schaefer, 04/07/2021. https://www.fcpeuro.com/blog/how-to-replace-bmw-f30-m-sport-front-brake-pads-rotors . FCP Euro. professional.
- Snippet: `BMW Lug Bolts = 115Nm or 85 ft-lbs, of torque`
- Second URL: none for 115 Nm. **single_source**. **Conflict** with R1 and R2.

### R4 — E81–E93 (and E84 on one page) M12x1.5 wheel bolt, 120 Nm

- Generation: Lemon type list “E81, E82, E87, E88, E90, E91, E92, E93, E84”. Page is filed under 2012 335is 2D Coupe. No engine on the torque row.
- Fastener: “1AZ Wheel bolt”
- Value: 120 Nm
- TTY/replace: not stated on 1AZ
- Source: Lemon Manuals. https://lemon-manuals.la/BMW/2012/335is%202D%20Coupe/Repair%20and%20Diagnosis/Suspension/Wheels%20%26%20Tire%20System/Wheel%20And%20Tires%20-%20Tightening%20Torques%20-%20E92/Wheels%20With%20Tires/Wheels/ . specialist.
- Snippet: `1AZ Wheel bolt E81, E82, E87, E88, E90, E91, E92, E93, E84 M12x1.5 ... 120 Nm`
- Second URL: https://workshop-manuals.com/bmw/3_series_e92/323i_n52k_coupe/4_tightening_torques/36__wheels_with_tyres/10__wheels/1_azd__wheels/ — **agree** on 120 Nm and M12x1.5 for E81–E93. That page’s model line is “3 Series E92 323i (N52K) COUPE” and it does not list E84. Footer: “BMW AG - TIS … Issue status (12/2007)”.

### R5 — E92 M3 GTS wheel lug studs, 80 Nm

- Generation: “E92 M3 GTS”
- Fastener: “2AZ Wheel lug studs to wheel hub”
- Value: 80 Nm
- TTY/replace: “Replace loose wheel lug studs”
- Source: same Lemon URL as R4. specialist.
- Snippet: `2AZ Wheel lug studs to wheel hub E92 M3 GTS Replace loose wheel lug studs 80 Nm`
- Second URL: none. **single_source**. Same page also prints `3AZ Wheel bolt E92 M3 GTS/E90 M3 CTR 120 Nm`.

### R6 — 2005 530i (E60 manual host) lug bolts, 88.5 lb ft/120 Nm

- Generation: the page title is “2005 BMW 530I”. The opened page does not print “E60” in the torque paragraph. A sister host titles a copy “530I SEDAN 2005 E60”; that host returned 403 here, so E60 is not taken from the opened page.
- Fastener: “lug bolts”
- Value: “88.5 lb ft/120 Nm”
- TTY/replace: not stated
- Source: “2005 BMW 530I torque”, page 187 of 221. https://www.autoguidegalaxy.com/2005-bmw-530i-owners-manual/?srch=torque . official_oem (third-party host of the owner’s manual).
- Snippet: `The tightening torque is 88.5 lb ft/120 Nm.`
- Second URL: https://5series.net/forums/e60-e61-parts-accessories-mods-22/torquing-wheel-bolts-56462/ — **agree**. The post says “Direct from the 5 series manual” and quotes the same sentence. community.

### R7 — 2010 528i xDrive / 5 Series owner’s manual, 88.5 lb ft/120 Nm

- Generation: manualsdir title covers “528I XDRIVE” and “2010 5 SERIES”. No engine in the torque paragraph.
- Fastener: “lug bolts”
- Value: “88.5 lb ft/120 Nm”
- TTY/replace: not stated
- Source: “Replacing components”, page 230. https://www.manualsdir.com/manuals/55741/bmw-528i-xdrive-550i-535i-xdrive-535i-xdrive-sports-wagon-2010-550i-sedan-2010-535i-xdrive-sedan-2010-535i-sedan-2010-528i-xdrive-sedan-2010-528i-sedan-2010-2010-5-series.html?page=230 . official_oem (manual host).
- Snippet: `The tightening torque is 88.5 lb ft/120 Nm.`
- Second URL: none that is a different manual. The 2005 530i sentence matches. **single_source** for this 2010 manual. This is the F10-era 2010 5 Series manual as titled; the page does not print “F10”.

### R8 — G30-site 5 Series lug bolts, 101 lbs ft/140 Nm and lock bolt 140 Nm

- Generation: site is bmw5g30.com, page title “BMW 5 Series: Changing wheels/tires”. The opened page does not print “G30” in the torque sentences.
- Fastener: “lug bolts” and “lug bolt” (lock)
- Value: “101 lbs ft/140 Nm” after the wheel change. Lock: “The tightening torque is 140 Nm.”
- TTY/replace: not stated
- Source: https://www.bmw5g30.com/changing_wheels_tires-1714.html . official_oem (manual host).
- Snippet: `Tighten the lug bolts crosswise. The tightening torque is 101 lbs ft/140 Nm.`
- Second URL: https://bimmerguides.com/bmw-wheel-tightening-torque-specifications/ lists “G30/G31” under “140 Nm or 103.2 Ft-lb”. **agree** on 140 Nm. Bimmer Guides does not print “101 lbs ft”. community.

### R9 — G20-site 3 Series lug bolts, 101 lbs ft/140 Nm

- Generation: site is bmw3g20.com, title “BMW 3: Jacking points for the vehicle jack”. The torque sentence does not print “G20”.
- Fastener: “lug bolts”
- Value: “101 lbs ft/140 Nm”
- TTY/replace: not stated
- Source: https://www.bmw3g20.com/jacking_points_for_the_vehicle_jack-3144.html . official_oem (manual host).
- Snippet: `Tighten the lug bolts crosswise. The tightening torque is 101 lbs ft/140 Nm.`
- Second URL: Bimmer Guides lists “G20/G21/G28” under “140 Nm or 103.2 Ft-lb”. **agree** on 140 Nm.

### R10 — Bimmer Guides wheel groups (aggregator)

- Page: https://bimmerguides.com/bmw-wheel-tightening-torque-specifications/ . “This data comes from the BMW Service Manual.” community. The service manual itself was not opened for these rows.
- “120 Nm or 88.5 Ft-lb” includes “E90/E91/E92/E93 (2005-2011)”. **agree** with R4 on 120 Nm.
- “120+10 Nm or 88.5+7.37 Ft-lb” includes “E30 (1982-1994)” and the line “E31/E32/E34/E36/E38/E39/E46/E52/E60/E61/E63/E64/E85/E86”. **Conflict** with R6 on the “+10” for E60. **single_source** for the E30/E34/E36/E39/E46 “+10” figure.
- “140 Nm or 103.2 Ft-lb” includes “F30/F31/F34/F35 (2011-2019)” and “F32/F33/F36/F80/F82”. **agree** with R1 on 140 Nm for F30/F31/F34. F80 appears only on this aggregator, not on the carmanualsclub PDF type list.
- Same 140 Nm heading also lists “G20/G21/G28” and “G30/G31”. **agree** with R8 and R9.
- TTY/replace: not stated.
- Snippet: `F30/F31/F34/F35 (2011-2019)- 316i, 318i, 320i, 328i, 330i, 335i, 340i, 316d, 318d, 320d, 325d, 330d, 335d` under the heading `140 Nm or 103.2 Ft-lb`.

### R11 — E28 535i wheel lug bolts, 100±10 Nm

- Generation/engine: “DATA SHEETS FOR 535i MODELS ONLY (E28M30)” and “DATA FOR 535i MODELS ONLY (E28M30B34)”.
- Fastener: “wheel lug bolts”
- Value: “100±10 Nm”
- TTY/replace: not stated
- Source: “Data Sheets”, compiled by Jakub Marciniec. http://e28-535i.com/upload/Data_Sheets_1.pdf . The sheet’s own source line names Bentley, “BMW repair manual 01 51 9 750 137 En”, and “BMW N 600 02.0”. community (compiled sheet).
- Snippet: `wheel lug bolts 100±10 Nm`
- Second URL: none opened. **single_source**.

### R12 — ECS E46 M3 big-brake kit, wheels 130 Nm (96 Ft-lbs)

- Generation: “BMW E46 M3 Big Brake Kit”. No further engine code on the torque page.
- Fastener: “Wheels”
- Value: “130 Nm (96 Ft-lbs)”
- TTY/replace: not stated on that line
- Source: ECS Tuning installation PDF. https://assets.ecstuning.com/edoc/PDF_5858_BMW_E46_M3_Big_Brake_Kit.pdf . professional (aftermarket kit, not a factory wheel spec).
- Snippet: `Wheels............................................................................................ 130 Nm (96 Ft-lbs)`
- Second URL: Bimmer Guides R10 “120+10 Nm” group includes E46. **conflict**.

---

## Engine oil drain plug

### R13 — E30/E36 Pelican, 17 mm 25 Nm (18 ft-lbs); 19 mm 60 Nm (44 ft-lbs)

- Generation: “Applicable Models: BMW E30 3-Series (1984-93); BMW E36 3-Series (1992-99); BMW Z3 (1996-99)”. No engine.
- Fastener: “drain plug” / “the 17mm” and “the 19mm drain plug”
- Value: “25 Nm (18 ft-lbs) for the 17mm or 60 Nm (44 ft-lbs) for the 19mm drain plug”
- TTY/replace: not stated. Page says use new metal gaskets.
- Source: “BMW E30/E36 Oil Change”, Pelican Parts. https://www.pelicanparts.com/BMW/techarticles/E36-Oil-Change/E36-Oil-Change.htm . professional.
- Snippet: `Torque the two plugs to 25 Nm (18 ft-lbs) for the 17mm or 60 Nm (44 ft-lbs) for the 19mm drain plug.`
- Second URL: 1997 tightening-torque extract R14 prints 25 Nm for M12 x 1.5 and 60 Nm for M22 x 1.5, type “All”. **partially agree** (same two numbers; the 1997 page does not say 17 mm or 19 mm). A Pelican staff comment on the same article says the factory documentation matches those two numbers.

### R14 — 1997 BMW tightening-torque extract, oil drain plug

- Document header: “Tightening Torques”, “AZD00-01.frb 20/10/97”, “Extract from company standard BMW N 600 02.0”. Type column is “All” unless noted. This is not a single chassis.
- Fastener: “1AZ Oil drain plug”
- Value: “All M12 x 1.5 25 Nm” and “All M22 x 1.5 60 Nm”
- TTY/replace: not stated on this row
- Source: http://www.e38.org/bmw_torq.pdf . Full text was retrieved in this session. A later direct curl of that URL returned HTTP 502. A parallel copy was retrieved at https://www.shiftbmw.com/wp-content/uploads/2017/01/BMW-Torque-Specs.pdf with the same “1AZ Oil drain plug All M12 x 1.5 25 Nm”. specialist (BMW document on a third-party host).
- Snippet: `1AZ Oil drain plug All M12 x 1.5 25 Nm / All M22 x 1.5 60 Nm`
- Second URL: shiftbmw copy. **agree**.

### R15 — E46 330i Touring (M54) oil drain plug, three threads

- Generation/engine: “3 Series E46 330i (M54) TOUR”
- Fastener: “1AZ Oil drain plug”
- Value: “M12 x 1.5 25 Nm”; “M18 x 1.5 35 Nm”; “M22 x 1.5 60 Nm”
- TTY/replace: not stated on the drain-plug rows. Later on the same page, some oil-pan screws say “Replace screws”.
- Source: workshop-manuals.com, “BMW AG - TIS”, “16.02.2013”, “Issue status (12/2007)”. https://workshop-manuals.com/bmw/3_series_e46/330i_m54_tour/4_tightening_torques/11__engine_(m54)/13__oil_sump/2_azd__oil_pan/ . specialist.
- Snippet: `1AZ Oil drain plug M12 x 1.5 25 Nm M18 x 1.5 35 Nm M22 x 1.5 60 Nm`
- Second URL: R14. **agree** on M12 25 Nm and M22 60 Nm. M18 35 Nm is **single_source** relative to R14 (not in the 1997 extract that was read).

### R16 — E28 535i drain plugs, 33±3 Nm and 59–64 Nm

- Generation/engine: “E28M30” / “E28M30B34”
- Fastener: “engine oil drain plug 17mm” and “engine oil drain plug 19mm”
- Value: “33±3 Nm” and “59-64 Nm”
- TTY/replace: not stated
- Source: http://e28-535i.com/upload/Data_Sheets_1.pdf . community.
- Snippet: `engine oil drain plug 17mm 33±3 Nm` and `engine oil drain plug 19mm 59-64 Nm`
- Second URL: R13/R14. **conflict** on the 17 mm / M12-class plug (33±3 vs 25). **partially agree** on the larger plug (59–64 vs 60).

### R17 — E90 Pelican oil drain plug, 25 Nm (18 ft-lb)

- Generation: article title “BMW E90 Oil Change Procedure | E91, E92, E93”. Applicable models listed include 2006 325i, 2006 330i, 2007–13 328i and 335i variants. No single engine code in the torque sentence.
- Fastener: “oil drain plug”
- Value: “25 Nm (18 ft-lb)”
- TTY/replace: not stated. “new sealing washer”
- Source: https://www.pelicanparts.com/BMW/techarticles/BMW-3-Series-E90/BASICS-Changing_Engine_Oil/BASICS-Changing_Engine_Oil.htm . professional.
- Snippet: `Install oil drain plug with new sealing washer and torque to 25 Nm (18 ft-lb).`
- Second URL: R18 N52K row. **agree** on 25 Nm. Pelican does not name N52K.

### R18 — N52K and N51 oil drain plug, 25 Nm

- Generation: Lemon warning says the page is linked from a 2009 128i (N51) but “does not describe the selected car” and names 328i/328xi years. The table type is N52K and N51. The section title in the URL is “E92/E93 (N51/N52)”.
- Fastener: “1AZ Plug (1 x) Oil drain to oil sump” (N52K) and “1AZ Oil drain plug” (N51)
- Value: 25 Nm both. Thread “M12 x 1.5” both.
- TTY/replace: N52K row says “Replace sealing ring.” N51 drain-plug row does not say replace. Other rows on the page say “Replace screw” and give jointing torque plus torque angle for oil-sump screws (not the drain plug).
- Source: https://lemon-manuals.org.ua/BMW/2009/128i%202D%20Coupe%2C%20N51%2C%20Standard/Repair%20and%20Diagnosis/External%20Pages/Different%20car/Section%20751%20%28Engine%20-%20Tightening%20Torques%20-%20E92%2FE93%20%28N51%2FN52%29%29/13%20oil%20sump/11%2013%20Oil%20Pan/ . specialist.
- Snippet: `1AZ Plug (1 x) Oil drain to oil sump N52K M12 x 1.5 Replace sealing ring. 25 Nm`
- Second URL: R17. **agree** on 25 Nm.

### R19 — E90/E92/E93 M3 (S65 context) drain plugs and filter cap, 25 Nm

- Generation: “How to Perform an Oil Change on an E90/E92/E93 M3”. Two drain plugs, “forward sump” and “rearward sump”.
- Fastener: “drain plugs” and “cap” (oil filter housing cap)
- Value: “Torque the drain plugs to 25Nm of torque.” and “Torque the cap to 25Nm.”
- TTY/replace: not stated. “new crush washers”
- Source: Gareth Foley, 08/01/2017, FCP Euro. https://www.fcpeuro.com/blog/2017/08/01/how-to-perform-an-oil-change-on-an-e9x-m3 . professional.
- Snippet: `Torque the drain plugs to 25Nm of torque.`
- Second URL: none for the S65 dual-sump plugs. **single_source**.

### R20 — B58B30M1/B58B30O1 oil drain plug, 25 Nm, M12x16

- Generation: the opened procedure names engines “B58B30M1/B58B30O1”. It does not name F30, G20, or G30.
- Fastener: “Oil drain plug”
- Value: “M12x16 Replace sealing ring. Tightening torque 25 Nm”
- TTY/replace: “Replace sealing ring.” The word “torque-to-yield” is not used for this plug.
- Source: “00 00 252 BMW engine oil service without supplementary service”. https://s02a90e449dffcb0f.jimcontent.com/download/version/1762425433/module/12331713594/name/engine%20oil%20service.pdf . specialist (procedure PDF on a third-party host).
- Snippet: `M12x16 Replace sealing ring. Tightening torque 25 Nm`
- Second URL: Department Six https://www.departmentsix.com/articles/bmw-f30-f31-f34-torque-specs says “For the F30 340i, BMW specifies 25 Nm / 18 ft-lb for the drain plug” and cites “BMW of North America SI B11 01 15”, which was **not** opened. **partially agree** (25 Nm matches; Department Six adds F30 340i, which this PDF does not say).

### R21 — Department Six F30 N20/N26 drain plug, 8 Nm and 25 Nm

- Generation/engine: “rear-wheel-drive N20/N26 F30-family” and “xDrive N20/N26”. Also “B58 RWD/xDrive” 25 Nm and “N47 diesel RWD/xDrive” 25 Nm, as Department Six states it.
- Fastener: “Drain plug”
- Value: “8 Nm / 71 in-lb” for N20/N26 RWD; “25 Nm / 18 ft-lb” for N20/N26 xDrive
- TTY/replace: not stated. Page says RWD cars “commonly use a plastic oil pan and plastic drain plug.”
- Source: Department Six, published September 22, 2026. https://www.departmentsix.com/articles/bmw-f30-f31-f34-torque-specs . community (aggregator). Cited SI B11 01 15 was not opened.
- Snippet: `Drain plug 8 Nm / 71 in-lb N20/N26 RWD` and `Drain plug 25 Nm / 18 ft-lb N20/N26 xDrive`
- Second URL: none opened for 8 Nm. **single_source**.

### R22 — E28 oil filter housing bolt, 30±3 Nm

- Generation/engine: E28M30
- Fastener: “engine oil filter housing bolt”
- Value: “30± 3 Nm”
- TTY/replace: not stated
- Source: http://e28-535i.com/upload/Data_Sheets_1.pdf . community.
- Snippet: `engine oil filter housing bolt 30± 3 Nm`
- Second URL: none. **single_source**.

---

## Oil filter housing / cover

### R23 — E36 canister top, 25 Nm (18 ft-lb)

- Generation: “For the E36 cars” inside the E30/E36 oil-change article.
- Fastener: “the top of the canister”
- Value: “25 Nm (18 ft-lb)”
- TTY/replace: not stated
- Source: same Pelican URL as R13. professional.
- Snippet: `Tighten the top of the canister to 25 Nm (18 ft-lb).`
- Second URL: R14 “Screwed-on cover All 25 Nm”. **agree** on 25 Nm. The 1997 page also prints “2AZ Full flow oil filter (cover) All M8 22 Nm / All M10 33 Nm / All M12 33 Nm”.

### R24 — 1997 extract, oil filter cover and housing

- Fastener names as printed: “2AZ Full flow oil filter (cover)”; “Screwed-on cover”; “3AZ Oil filter housing and lines on crankcase”
- Value: cover “All M8 22 Nm”, “All M10 33 Nm”, “All M12 33 Nm”, “Screwed-on cover All 25 Nm”. Housing “All M8 22 Nm”, “All M20 x 1.5 40 Nm”.
- TTY/replace: not stated
- Source: e38.org / shiftbmw PDF, section “11 42 Oil Filter and Pipes”, sheet date “AZD11-24.frb 20/10/97”. specialist.
- Snippet: `2AZ Full flow oil filter (cover) All M8 22 Nm All M10 33 Nm All M12 33 Nm Screwed-on cover All 25 Nm`
- Second URL: shiftbmw copy. **agree**.

### R25 — E90 oil filter cover, 25 Nm (18 ft-lb)

- Generation: same Pelican E90 article as R17.
- Fastener: “oil filter cover”
- Value: “25 Nm (18 ft-lb)”
- TTY/replace: not stated. “new O-ring”
- Source: Pelican E90 oil article. professional.
- Snippet: `Then torque oil filter cover to 25 Nm (18 ft-lb).`
- Second URL: R19 filter cap 25 Nm. **agree** on 25 Nm. R20 B58 “Oil filter cover to oil filter module … 25 Nm” and “O-ring lightly oiled.” **agree** on 25 Nm; different engine.

### R26 — Department Six F30 oil-filter cap and N20 housing

- Fastener: “Oil-filter cap” 25 Nm / 18 ft-lb for “N20/N26; B58”. “N20/N26 oil-filter housing” “Housing to engine” “22 Nm / 16 ft-lb”.
- TTY/replace: “Do not add an angle unless the BMW procedure for your exact hardware calls for one.” The 22 Nm row itself is not labeled torque-to-yield.
- Source: Department Six F30 article. community. It cites FCP Euro pages that were not all opened. The N20 timing-chain FCP article that was retrieved (below) does not contain the 22 Nm housing figure.
- Snippet: `N20/N26 oil-filter housing 22 Nm / 16 ft-lb Housing to engine`
- Second URL for the cap: R25. **agree** on 25 Nm. Housing 22 Nm: **single_source** in this set (1997 extract also has M8 housing bolts at 22 Nm, type “All”, which is a different description).

---

## Spark plugs

### R27 — 1997 extract, spark plugs ungreased

- Fastener: “1AZ Spark plugs (ungreased)”
- Value: “All M12x1.25 23 ± 3 Nm” and “All M14x1.25 30 ± 3 Nm”
- TTY/replace: not stated. “ungreased”
- Source: e38.org PDF, section “12 12 Spark plugs”. specialist.
- Snippet: `1AZ Spark plugs (ungreased) All M12x1.25 23 ± 3 Nm All M14x1.25 30 ± 3 Nm`
- Second URL: shiftbmw copy. **agree**.

### R28 — E30/E36 Pelican spark plugs, 25 Nm (18.4 ft-lbs)

- Generation: “BMW E30 3-Series (1984-93)” and “BMW E36 3-Series (1992-99)”. No engine. No thread size.
- Fastener: “spark plugs”
- Value: “25 Nm (18.4 ft-lbs)”
- TTY/replace: not stated. “without using any anti-seize compound”
- Source: https://www.pelicanparts.com/BMW/techarticles/E36-Spark-Plugs/E36-Spark-Plugs.htm . professional.
- Snippet: `Torque the spark plugs to 25 Nm (18.4 ft-lbs).`
- Second URL: R27. **partially agree**: 25 Nm sits inside “23 ± 3 Nm” and outside “30 ± 3 Nm”. The Pelican page does not say which thread.

### R29 — E90 Pelican spark plugs, 23 Nm (18 ft-lb)

- Generation: same E90 model list as the oil article. Figure text says turbocharged models need a 12-point socket. The torque sentence is not split by engine.
- Fastener: “spark plugs”
- Value: “23 Nm (18 ft-lb)”
- TTY/replace: not stated
- Source: https://www.pelicanparts.com/BMW/techarticles/BMW-3-Series-E90/ENGINE-Spark_Plug_Coil_Replacement/ENGINE-Spark_Plug_Coil_Replacement.htm . professional.
- Snippet: `Torque spark plugs to 23 Nm (18 ft-lb).`
- Second URL: FCP Euro https://www.fcpeuro.com/blog/bmw-e90-spark-plug-replacement-diy-video prints “23N•m” for “E90, E60, X3, X5, Z4” and does not print ft-lb. **agree** on 23 Nm. **partially agree** if compared with FCP’s other page that prints “23 N m or 17 lb-ft” (R30): Nm agrees, Pelican’s “18 ft-lb” does not match “17 lb-ft”.

### R30 — N20 spark plugs, 23 N m or 17 lb-ft

- Generation/engine: FCP page “BMW models and years applicable” includes “2012-2016 BMW 328i” and “2012-2016 BMW 528i” and other N20 cars. It does not print F30 or F10.
- Fastener: “BMW Spark Plugs”
- Value: “23 N m or 17 lb-ft of torque”. Body text: “tighten them to 23 N m.”
- TTY/replace: not stated
- Source: “How To Replace The BMW N20 Timing Chain (Part 2 - Reassembly)”, Christian Schaefer, 09/10/2020. https://www.fcpeuro.com/blog/how-to-replace-the-bmw-n20-timing-chain-part-2-reassembly . professional.
- Snippet: `BMW Spark Plugs = 23 N m or 17 lb-ft of torque`
- Second URL: R29. **agree** on 23 Nm. ft-lb **conflict** with Pelican’s “18 ft-lb”.

### R31 — E28 spark plugs to head, 20–30 Nm

- Generation/engine: E28M30 / E28M30B34
- Fastener: “spark plugs to head”
- Value: “20-30 Nm”
- TTY/replace: not stated
- Source: e28-535i.com data sheet. community.
- Snippet: `spark plugs to head 20-30 Nm`
- Second URL: R27. **partially agree** (the range covers both 23±3 and the low end of 30±3; it is not one of those two cells).

### R32 — Department Six N55 spark plugs, 23 Nm / 17 ft-lb

- Generation/engine: “N55”, in an F30/F31/F34 article. The dedicated FCP N55 spark-plug article was not opened.
- Fastener: “Spark plugs”
- Value: “23 Nm / 17 ft-lb”
- TTY/replace: not stated. “no anti-seize on the plated replacement plugs”
- Source: Department Six F30 article, citing FCP Euro. community.
- Snippet: `Spark plugs 23 Nm / 17 ft-lb N55`
- Second URL: R29/R30 print 23 Nm for other engines, not labeled N55. Treat N55 attribution as **single_source**.

---

## Ignition coils

### R33 — Pencil coils: no coil fastener torque on the opened E90 page

- Pelican E90 spark/coil article: “This style coil no longer uses fasteners to hold it down in cylinder head, instead using a friction fit.” No Nm for the coil.
- FCP N20 article: “insert the ignition coils over the plugs and press them down to seat them.” No coil Nm. The same spec list gives valve-cover and spark-plug Nm, not coil Nm.
- 1997 extract “12 13 Ignition Coil” does print terminal torques, not coil-over-plug hold-down: “Terminal 1 All 3.0 Nm (ft. lbs.)” and “Terminal 15 All 4.5 Nm (ft. lbs.)”; “2AZ Ignition coil on wheel arch / end wall M42/M43/M44 5 Nm (ft. lbs.)”; “3AZ Ignition coil on wheel arch M40 16 Nm (ft. lbs.)”. Those engines are not assigned to a chassis on that page.
- TTY/replace: not stated
- Second source for “friction fit / no fastener”: FCP N20 press-in description. **agree** that those coil-over-plug procedures give no coil torque.

---

## Valve cover

### R34 — 1997 extract, cylinder head cover

- Fastener: “11AZ Cylinder head cover”
- Value: “All M6 10 Nm”; “All M7 15 Nm”; “M21 M8 15 Nm”
- TTY/replace: not stated
- Source: e38.org PDF, “11 12 Cylinder Head and Cover”. specialist.
- Snippet: `11AZ Cylinder head cover All M6 10 Nm All M7 15 Nm M21 M8 15 Nm`
- Second URL: Pelican E30/E36 valve-cover article. **agree** on 10 Nm for the nuts it describes (R35).

### R35 — Pelican valve-cover nuts, 89 in-lb (10 Nm)

- Generation: applicable-model list on the page includes E30 325i, E36 323/325/328, E34 525i, E39 525/528/530, E46 323/325/328/330. The torque sentence is not split by chassis.
- Fastener: “the nuts on the cover”
- Value: “89 in-lb (10 Nm)”
- TTY/replace: not stated. “replace the rubber washers/bumpers”
- Source: https://www.pelicanparts.com/BMW/techarticles/E36-valve-cover/E36-Valve-Cover.htm . professional.
- Snippet: `Using a torque wrench, tighten the nuts down to 89 in-lb (10 Nm).`
- Second URL: R34. **agree** on 10 Nm.

### R36 — E28 cylinder head cover acorn nuts, 9±1 Nm

- Generation/engine: E28M30
- Fastener: “cylinder head cover mounting 'acorn' nuts”
- Value: “9±1 Nm”
- TTY/replace: not stated
- Source: e28 data sheet. community.
- Snippet: `cylinder head cover mounting 'acorn' nuts 9±1 Nm`
- Second URL: R34/R35 at 10 Nm. **partially agree** (9±1 overlaps 10).

### R37 — N52 plastic cover 8.5 Nm, and a different N52 aluminum cover spec 7 Nm + 90°

- These are two different replies/rows on the Pelican E90 valve-cover page. They are not the same fastener.
- Plastic: a Pelican staff reply, Nick,  about an “N52b25 with a plastic valve cover”: “Should be 8.5 Nm, no additional rotation needed.”
- Aluminum, in a later staff paste of a tightening table: “4AZ cylinder head cover to cylinder head Aluminum bolts are marked in blue. N52 M7x33, 5 M7x43, 5 Replace screws … Tightening Torque 7 Nm Torque angle 90 A”
- TTY/replace: plastic reply says no additional rotation. Aluminum row says “Replace screws” and a torque angle.
- Source: https://www.pelicanparts.com/BMW/techarticles/BMW-3-Series-E90/ENGINE-Valve_Cover_Replacement/ENGINE-Valve_Cover_Replacement.htm . professional. The pasted table is a comment, not the article body.
- Snippet: `Should be 8.5 Nm, no additional rotation needed. - Nick at Pelican Parts`
- Second URL for 8.5 Nm: FCP N55 article (R38) uses 8.5 Nm on a different engine. **partially agree** (same number, different engine name). The 7 Nm + 90° N52 aluminum row is **single_source**.

### R38 — N55 valve cover bolts, 8.5 Nm / 6 lb-ft

- Generation/engine: “BMW N55”. The model list includes “2011-2015 BMW 335i” and “2011-2016 BMW 535i” among many other N55 cars. “There are 24 E12 bolts”.
- Fastener: “All 24 valve cover bolts”
- Value: “8.5Nm / 6 lb-ft” and “The torque spec is 8.5Nm or 6lb-ft.”
- TTY/replace: “As these are aluminum bolts”. The spec line does not say replace or angle. Same article: valvetronic seal bolts “will be replaced with new ones. The seal itself is one-time-use”.
- Source: https://www.fcpeuro.com/blog/how-to-replace-valve-cover-bmw-n55-engine-x5-x3-335i . professional.
- Snippet: `All 24 valve cover bolts: 8.5Nm / 6 lb-ft`
- Second URL: Department Six F30 article prints “N55 valve-cover bolts 8.5 Nm / 75 in-lb”. **agree** on 8.5 Nm. “6 lb-ft” and “75 in-lb” are the same if 6×12.5 is not required; 6 lb-ft is 72 in-lb, so the in-lb labels are not identical. Nm **agree**.

### R39 — N20 valve cover bolts, 9 N m or 6.6 lb-ft

- Generation: model list includes 2012–2016 328i and 2012–2016 528i. Engine N20. “E12 socket”.
- Fastener: “BMW Valve Cover Bolts”
- Value: “9 N m or 6.6 lb-ft of torque”
- TTY/replace: not stated
- Source: FCP N20 timing-chain part 2. professional.
- Snippet: `BMW Valve Cover Bolts = 9 N m or 6.6 lb-ft of torque`
- Second URL: Department Six prints “N20/N26 valve-cover bolts 9 Nm / 80 in-lb”. **agree** on 9 Nm. 6.6 lb-ft is about 79 in-lb; Department Six prints 80 in-lb. **partially agree** on the in-lb rounding.

Same FCP N55 page also prints, not requested as primary groups but present: “Intake manifold nuts and bolts: 15Nm / 11 lb-ft”. 1997 extract “1AZ Intake manifold on cylinder head All M8 22 Nm / All M7 15 Nm / All M6 10 Nm”. **partially agree** only on the 15 Nm cell, and the 1997 page does not say N55.

---

## Intake manifold and exhaust manifold / downpipe

### R40 — 1997 extract, intake manifold

- Fastener: “1AZ Intake manifold on cylinder head”
- Value: “All M8 22 Nm”; “All M7 15 Nm”; “All M6 10 Nm”
- TTY/replace: not stated
- Source: e38.org PDF, “11 61 Intake manifold”, “AZD11-30.frb 20/10/97”. specialist.
- Snippet: `1AZ Intake manifold on cylinder head All M8 22 Nm All M7 15 Nm All M6 10 Nm`
- Second URL: FCP N55 “Intake manifold nuts and bolts: 15Nm / 11 lb-ft”. **partially agree** (one of three “All” values).

### R41 — 1997 extract, exhaust manifold to cylinder head

- Fastener: “1AZ Exhaust manifold to cylinder head”
- Notes on the page: “Screw connections on exhaust with Molykote HSC compound coat”
- Value as printed: “All M6 10 Nm”; “M50/M52/S52/S50 US M7 20 Nm”; “All others M7 15 Nm”; “Upper row of staybolts installed with bolt cement All M8 22 Nm”; “Retorque after 2000 km Loosen bolt first”; “M21 M8 12 Nm”
- A second block, “2AZ”, “M30 Turbo M10”: “When mounting on new cylinder head or with new studs 28 Nm”; “Subsequent mounting 15 Nm”
- TTY/replace: not called torque-to-yield. “Retorque after 2000 km” is printed.
- Source: e38.org PDF, “11 62 Exhaust manifold”. specialist.
- Snippet: `M50/M52/S52/S50 US M7 20 Nm` and `All others M7 15 Nm`
- Second URL: shiftbmw copy of the same extract. **agree**. No Pelican/FCP exhaust-manifold Nm was opened for these engines.

### R42 — 1997 extract, exhaust pipe to exhaust manifold, S50

- Fastener: “1AZ Exhaust pipe to exhaust manifold or turbocharger”
- Value: “Version without compression springs S50 M10 30 Nm”. A compression-spring version prints “M30/M70 10 Nm” and a preload of “27 ± 1 mm” for M51.
- TTY/replace: not stated
- Source: e38.org PDF, “18 00 Exhaust Assembly”. specialist.
- Snippet: `Version without compression springs S50 M10 30 Nm`
- Second URL: none. **single_source**.

No opened page gave a downpipe Nm for E90, F30, G20, G30, F10, or G60.

---

## Brake caliper bracket, guide pin, rotor screw

### R43 — TIS front brake table (opened on the E46 325i M54 saloon page)

- Page model line: “3 Series E46 325i (M54) SAL”. The type column names many chassis. Footer: “BMW AG - TIS”, “18.02.2013”, “Issue status (12/2007)”.
- URL: https://workshop-manuals.com/bmw/3_series_e46/325i_m54_sal/4_tightening_torques/34__brakes/11__front_brakes/1_azd__front_brake/ . specialist.
- “1AZ Brake disk to wheel hub” (contact faces cleaned and grease-free): type list includes E39/E38/E46/E60/E61 and others. Value **16 Nm**.
- “2AZ Brake caliper to steering knuckle” “(screws lightly oiled, contact surfaces … cleaned and grease-free)”: type list includes “E34 / E36 / … E38 / E39 / E46 / … E60 / E61 / E63 / E64” and also the broken line “E65, E30 / 325iX”. Value **110 Nm**.
- “2AZ with aluminum brake caliper”: “E31 115 Nm”; “E12 / E21 / E23 / E24 to 5.82 95 Nm”; “E28 / E30 / E24 / from 5.82 123 Nm”.
- “3AZ Guide bolt”: type list includes E39/E46/E60/E61 and others, “wrench size 7 mm”, measure cell printed **“30 - 5”** with no unit on that cell. This is not recorded as 30 Nm. The HTML render looks truncated.
- “4AZ Bolts to guide pin (always replace) E30 35 Nm”.
- TTY/replace: “always replace” is printed only on the E30 guide-pin row. Caliper row says “screws lightly oiled”, not stretch.
- Snippet: `E28 / E30 / E24 / from 5.82 123 Nm` and `E12 / E21 / E23 / E24 to 5.82 95 Nm` and `4AZ Bolts to guide pin (always replace) E30 35 Nm`
- Second URL: the same table text appeared in search results for E39 540i (M62), E39 520d (M47), and E39 525i (M54) URLs. Only the E46 325i URL was opened with WebFetch. Those other URLs are **not** counted as a second opened source.

### R44 — E28 compiled sheet, caliper and guide bolts

- Generation: E28 535i only, as the sheet header says.
- Values: “front brake caliper to steering knuckle bolt 110-123 Nm”; “front brake caliper to brake pad carrier guide bolt 30-35 Nm”; “rear brake caliper to brake pad carrier guide bolt 30-35 Nm”; “rear brake pad carrier to trailing arm bolt 60-67 Nm”.
- TTY/replace: not stated
- Source: e28 data sheet. community.
- Snippet: `front brake caliper to steering knuckle bolt 110-123 Nm`
- Second URL: R43. **partially agree**: R43’s E28/E30-from-5.82 cell is 123 Nm, which is the top of this range, not the whole range. Guide bolts 30–35 Nm cannot be checked against the truncated “30 - 5” cell. The E30 “35 Nm” “always replace” row is a different chassis.

### R45 — ECS E46 M3 big-brake kit (aftermarket)

- Generation: “BMW E46 M3”
- Values printed in the torque table: “Caliper Guide Pins 30 Nm (22 Ft-lbs)”; “Caliper Carrier Bolts 110 Nm (81 Ft-lbs)”; “Rotor Set Screws 16 Nm (12 Ft-lbs)”; “Caliper Mounting Bolts 110 Nm (81 Ft-lbs)”; “Wheels 130 Nm (96 Ft-lbs)” (R12).
- TTY/replace: not stated in those lines
- Source: ECS PDF cited in R12. professional, aftermarket kit.
- Snippet: `Rotor Set Screws 16 Nm (12 Ft-lbs)` and `Caliper Carrier Bolts 110 Nm (81 Ft-lbs)`
- Second URL: R43 brake disk 16 Nm and caliper-to-knuckle 110 Nm. **agree** on 16 Nm and 110 Nm for those two names. The kit’s “Caliper Mounting Bolts 110 Nm” is a second 110 Nm on the same kit page. Wheels **conflict** (R12).

### R46 — F30 rear sliding caliper

- Generation: “BMW F30”. Article says it also includes 2-series, 3-series, and 4-series.
- Fastener: “BMW Caliper Bracket Bolts”; “BMW Caliper Guide Pins”
- Value: “50Nm or 37 ft-lbs, of torque plus 90°”; “28Nm or 12 ft-lbs, of torque”
- TTY/replace: the bracket line includes “plus 90°”. The page does not say “replace” or “torque-to-yield” on these two lines. The 28 Nm vs 12 ft-lb pair **conflicts inside the line**.
- Source: FCP F30 rear brake article (R2). professional.
- Snippet: `BMW Caliper Bracket Bolts = 50Nm or 37 ft-lbs, of torque plus 90°` and `BMW Caliper Guide Pins = 28Nm or 12 ft-lbs, of torque`
- Second URL: Department Six prints “Standard caliper guide pins 28 Nm / 21 ft-lb” and “Standard caliper bracket 50 Nm / 37 ft-lb + 90°”. **agree** on 50 Nm + 90° and on 28 Nm. **conflict** on the guide-pin ft-lb (12 vs 21).

### R47 — F30 M-Sport front caliper bolts, 110 Nm or 81.1 ft-lbs

- Generation: F30/F31/F34 with M-Sport package, as R3.
- Fastener: “BMW Caliper Bolts”
- Value: “110Nm or 81.1 ft-lbs, of torque”. Step text: “torque them to 110Nm.”
- TTY/replace: “If you replace the bolts as BMW tells you to, the new bolts require an E16 socket.” Not called stretch.
- Source: FCP M-Sport front article (R3). professional.
- Snippet: `BMW Caliper Bolts = 110Nm or 81.1 ft-lbs, of torque`
- Second URL: none for this M-Sport fixed caliper. **single_source**. Do not merge with R43’s 110 Nm, which is a different type list (through E64) and a different fastener name.

No opened page gave a factory brake-rotor set-screw Nm for F30, G20, G30, or G60. The F30 M-Sport article says to tighten the rotor set screw with a 6 mm hex and does not give a torque.

---

## Control arm, strut/shock mount, subframe

### R48 — TIS control arm rows (E46 325i M54 touring page, page 2 of 3)

- Page model: “3 Series E46 325i (M54) TOUR”. URL: https://workshop-manuals.com/bmw/3_series_e46/325i_m54_tour/4_tightening_torques/31__front_axle/12__struts_w.rubber_mounts/1_azd__control_arms_and_struts/page_4011/ . “BMW AG - TIS”, “14.02.2013”, “Issue status (12/2007)”. specialist.
- “4AZ Control arm to spring strut / E21, E30 / 65 Nm”
- “6AZ Control arm on steering knuckle/swivel bearing / E36, E46, E85, E86 / Use of impact screwdriver not permitted! / Replace nut / 65 Nm”
- “7AZ Bracket for control arm to engine carrier / E46 / Replace screws / 59 Nm”; “E36 47 Nm”; “E30 42 Nm”
- “E39 … E60 / Four Wheel Drive … / Replace nut / 80 Nm” on the 6AZ block (the HTML splits the type list across lines)
- “E60 / REAR END, E61 / REAR END, E63, E64, E65, E66 / Replace nut / 165 Nm”
- TTY/replace: “Replace nut” and “Replace screws” as printed. Not labeled torque-angle on these rows.
- Snippet: `4AZ Control arm to spring strut E21, E30 65 Nm` and `E36, E46, E85, E86 Use of impact screwdriver not permitted! Replace nut 65 Nm`
- Second URL: none opened. **single_source** for these cells.

### R49 — TIS front axle carrier / subframe (E46 M3 S54 convertible page)

- Page model: “3 Series E46 M3 (S54) CONVER”. The type column is multi-chassis. URL: https://workshop-manuals.com/bmw/3_series_e46/m3_s54_conver/4_tightening_torques/31__front_axle/10__front_axle_suspension/1_azd__front_axle_suspension/ . specialist. “Issue status (12/2007)”.
- Fastener: “1AZ Front axle carrier to engine carrier”
- Values:
  - “E30, E31, E32, E34 / M10 8.8 / Replace screws (E30 AWD insert with Loctite) / 42 Nm”
  - “E30, E31, E32, E34 / M10 9.8 / Replace screws / 47 Nm”
  - “E36 / M12 12.9 / Replace screws / 105 Nm”
  - “E36, E46 / M12 10.9 / Replace screws / 110 Nm”
  - “E38, E39 / M12 8.8 / Replace screws / 77 Nm”
  - “E53, E60 / REAR END, E61 / REAR END, E63, E64, E65, E66, E67, E85, E86 / M12 10.9 / Observe repair instruction. / 100 Nm”
  - “E60 / Four Wheel Drive, E61 / Four Wheel Drive / M12 10.9 / Observe repair instruction. / Replace screws / Jointing torque 100 Nm / Torque angle 90”
- TTY/replace: “Replace screws” is printed on the rows that say it. The xDrive row has a torque angle. The page does not use the words “torque-to-yield” or “stretch”.
- Snippet: `E36, E46 M12 10.9 Replace screws 110 Nm` and `E60 / Four Wheel Drive, E61 / Four Wheel Drive M12 10.9 … Jointing torque 100 Nm Torque angle 90`
- Second URL: none opened. **single_source**. The angle cell was rendered “90” without a degree symbol.

### R50 — TIS spring strut support bearing and shock piston rod

- Page model: “3 Series E36 316i (M43TU) COMP”. URL: https://workshop-manuals.com/bmw/3_series_e36/316i_m43tu_comp/4_tightening_torques/31__front_axle/31__spring_strut/1_azd__spring_struts/ . specialist. “BMW AG - TIS”, “21.01.2013”, “Issue status (12/2007)”.
- Fastener: “1AZ Spring strut support bearing / adapter for rough road package to wheel arch”
  - “E28, E30, E31, E32, E34, E36 / S50 / S52, E38, E39 / Hexagon flange nut dia. 18 mm / Replace nuts / 24 Nm”
  - “E36 / S50 / S52 / Flanged hexagon nut dia. 21 mm / Replace nuts and secure with Loctite 242 / 27 Nm”
  - “E32, E34, E36, E46, E53 / Flanged hexagon nut dia. 21 mm / Replace nuts / 34 Nm”
  - “E60, E61, E63, E64, E65, E66, E67, E83, E85, E86 / Flanged hexagon nut / Replace nuts / 34 Nm”
- Fastener: “2AZ Shock absorber piston rod on thrust”
  - “E12, E21, E23, E24 / until 5.82 / 80 Nm”
  - “E24 / from 5.82, E30, E31, E32, E34 / M12 (with external hexagon piston rod) / 64 Nm”
  - “E24 / from 5.82, E30, E31, E32, E34 / M12 (with internal hexagon piston rod) / 44 Nm”
  - “E36, E38, E39, E46, E52, E53, E60, E61, E63, E64, E65, E66, E67, E83, E85, E86 / Replace nut / 64 Nm”
- TTY/replace: “Replace nuts” / “Replace nut” as printed. Not called stretch.
- Snippet: `E12, E21, E23, E24 / until 5.82 80 Nm` and `E36, E38, E39, E46 … E60, E61 … Replace nut 64 Nm`
- Second URL: none opened. **single_source**.

### R51 — Department Six F30 suspension (FCP cited, FCP control-arm article not opened)

- Opened page: Department Six F30 article. It attributes these to FCP Euro. The FCP rear-control-arm URL was seen in search and was **not** opened, so these stay on Department Six only.
- “Front strut-to-knuckle pinch bolt 44 Nm / 32 ft-lb + 90°”
- “Front thrust-arm chassis bolt 100 Nm / 74 ft-lb”
- “Front control-arm chassis bolt 100 Nm / 74 ft-lb”
- “Rear shock upper mount 28 Nm / 21 ft-lb”
- “Rear shock lower bolt 100 Nm / 74 ft-lb”
- “Toe-link outer 100 Nm / 74 ft-lb + 90°” with note “One-time-use aluminum hardware in referenced procedure”
- “Upper-control-arm outer 100 Nm / 74 ft-lb + 90°” with the same one-time-use note
- TTY/replace: angle and “One-time-use aluminum hardware” where the page says so. Page also says “BMW commonly calls for replacement hardware with torque-angle fasteners”.
- Snippet: `Front strut-to-knuckle pinch bolt 44 Nm / 32 ft-lb + 90°` and `Toe-link outer 100 Nm / 74 ft-lb + 90° One-time-use aluminum hardware`
- Second URL: not opened. **single_source**.

### R52 — FCP N55 strut bar (not the shock mount)

- Same N55 valve-cover article. “Strut bar center: 100Nm / 74 lb-ft” and “Strut bar to shock tower: 34Nm / 25 lb-ft”.
- TTY/replace: not stated
- **single_source**
- Snippet: `Strut bar to shock tower: 34Nm / 25 lb-ft`

No opened page gave a G20, G30, G60, F10 (except the E60-labeled TIS cells above), or F80 subframe Nm.

---

## Coolant drain, thermostat, water pump

### R53 — 1997 extract

- “5AZ Drain plug for coolant on engine block All M14 x 1.5 25 Nm” (section 11 11 Crankcase)
- “1AZ Water pump to crankcase All M8 22 Nm All M6 10 Nm” (11 51)
- “1AZ Thermostat housing All M6 10 Nm” and “2AZ Bleeder screw All M8 8 Nm” (11 53)
- “2AZ Bleeder screw (8 mm wrench size) on thermostat housing All 8 Nm” (17 00 Coolant)
- “2AZ Drain plug on radiator All 2.5 Nm” (17 11)
- TTY/replace: not stated
- Source: e38.org PDF. specialist.
- Snippet: `5AZ Drain plug for coolant on engine block All M14 x 1.5 25 Nm` and `1AZ Water pump to crankcase All M8 22 Nm All M6 10 Nm` and `1AZ Thermostat housing All M6 10 Nm`
- Second URL: E28 sheet “drain plug on engine block 25 Nm” under the Coolant heading. **agree** on 25 Nm. The E28 sheet does not say M14 x 1.5. Water pump and thermostat housing: **single_source**.

### R54 — E28 coolant drain plug on engine block, 25 Nm

- Source: e28 data sheet, “DATA FOR 535i MODELS ONLY (E28M30B34)”. community.
- Snippet: `drain plug on engine block 25 Nm`
- Second URL: R53. **agree** on 25 Nm.

No opened page gave a G20, G30, F30, or G60 thermostat or water-pump bolt Nm.

---

## BMW technical-training PDFs that were opened and had no usable fastener torque

- https://ia600902.us.archive.org/26/items/BMWTechnicalTrainingDocuments/ST1505%20B58%20Engine/B58%20Engine_djvu.txt — says the specified torques for the oil drain plug and oil filter cover must be observed, and that both O-rings must be replaced. It does not print a Nm value.
- https://ia600902.us.archive.org/26/items/BMWTechnicalTrainingDocuments/ST501%20New%20Engine%20Technology/04_Engine%20Mechanical.pdf — says to use the torque/tightening angle sequence in TIS. No Nm for the requested fasteners.
- https://ia600902.us.archive.org/26/items/BMWTechnicalTrainingDocuments/ST050%20Technical%20Systems/01_Introduction%20to%20BMW.pdf — chassis-year table only. No torque.

The archive.org full text of the Bentley E34 service manual was located and was not copied.

---

## Pages opened that did not yield a usable torque for this list

- https://www.carmanualsonline.info/bmw-530i-2005-owners-manual/?srch=torque — HTTP 403 from both WebFetch and curl.
- https://www.bmwusa.com/content/dam/bmw/marketUS/common/warranty-books/2026/BMW_MY26_NWLW%20Post_2025-09-11_ADA.pdf and the 2025 warranty PDF — model lists only, no lug-bolt torque.
- http://www.e38.org/bmw_torq.pdf — a later curl returned HTTP 502. The PDF text had already been retrieved earlier in the session and is cited above. It stops before groups 31/34/36 in the extracted text that was read, so it has no wheel-bolt section.
- B58 training text above — no number.
- F30 M-Sport FCP article — rotor set screw is tightened, no Nm.
- Pelican E90 coil article — coil is a friction fit, no Nm.

---

## Generations with little or no public factory number in this pass

Almost nothing that is an owner’s manual was found for **E21, E12, or E28**. What was opened:

- E12 and E21 appear on the TIS front-brake page as “E12 / E21 / E23 / E24 to 5.82” **95 Nm** for “Brake caliper to steering knuckle” (R43), and on the spring-strut page as “E12, E21 … until 5.82” **80 Nm** for “Shock absorber piston rod” (R50), and E21 with E30 at **65 Nm** for “Control arm to spring strut” (R48).
- E28 appears on that same brake page as “E28 / E30 / E24 / from 5.82” **123 Nm**, on the strut page at **24 Nm** for one support-bearing nut, and on the compiled E28 535i sheet (wheels, oil, spark plugs, calipers, coolant). That sheet is not an owner’s manual. No E12 or E21 oil-drain, spark-plug, or wheel-bolt sentence was opened.

**E30** oil, spark plugs, and valve cover are on the Pelican articles. Wheel-bolt Nm for E30 was not on an owner’s manual that was opened. Bimmer Guides puts E30 in “120+10 Nm” without a quoted manual sentence. TIS brake and subframe cells name E30 (R43, R49, R50).

**E34** appears inside multi-chassis TIS cells (caliper 110 Nm, front axle carrier 42/47 Nm, strut nuts) and on the Pelican valve-cover model list (10 Nm, not split out). No E34 wheel-bolt owner’s-manual sentence was opened.

**E36** oil, spark plugs, and valve cover are on Pelican. TIS cells name E36 for caliper 110 Nm, control arm 65 Nm, front axle carrier 105 Nm (M12 12.9) and 110 Nm (M12 10.9), and shock rod 64 Nm replace nut. No E36 wheel-bolt owner’s-manual sentence was opened.

**E39** is on the Pelican valve-cover model list and in TIS cells (caliper 110 Nm, brake disk 16 Nm, front axle carrier 77 Nm, shock rod 64 Nm replace nut, strut support bearing 24 Nm). No E39 wheel or oil-drain page specific to E39 was opened beyond the “All” 1997 drain-plug row.

**E46** oil-pan TIS page, brake TIS page, control-arm TIS page, and subframe TIS page were opened. ECS kit wheels are 130 Nm and conflict with Bimmer Guides. No owner’s-manual wheel sentence was opened.

**E60/E61** wheel torque is the 2005 530i manual (R6). TIS cells name E60/E61 for brake disk 16 Nm, caliper 110 Nm, and front axle carrier 100 Nm or 100 Nm + 90° on xDrive. FCP’s spark-plug article names E60 and prints 23 N·m without an engine.

**E90/E91/E92/E93** wheel bolt 120 Nm (R4), oil and spark plugs on Pelican, N52/N51 drain plug on Lemon, S65 oil on FCP. Subframe and caliper for non-M E90 were not on an opened page. The TIS front-brake type lists that were opened stop at E60/E63/E64 and do not include E90.

**F10/F11/F07** — the 2010 5 Series manual page prints 88.5 lb ft/120 Nm (R7) and does not print the F-code. No F10 oil, spark-plug, or caliper page was opened. N20 FCP model list includes 2012–2016 528i for valve cover 9 N m and spark plugs 23 N m.

**F30/F31/F34/F80** — wheel conflict above. F80 is on Bimmer Guides’ 140 Nm list and is absent from the carmanualsclub M14 type list that was extracted. Department Six says “The F80 M3 is not included.” N20/N55/B58 figures are engine-specific as cited. No F30 subframe TIS page was opened.

**G20/G21/G80** — only the bmw3g20.com lug sentence (101 lbs ft/140 Nm) and Bimmer Guides’ G20/G21/G28 140 Nm line. No G80-specific line was opened. No oil, spark, brake, or subframe page for G20 was opened.

**G30/G31/F90** — bmw5g30.com lug sentence and Bimmer Guides G30/G31 140 Nm line, which includes “M5” in that G30/G31 model list as Bimmer Guides wrote it. No F90-specific torque page was opened. No oil or brake page for G30 was opened.

**G60/G61/G90** — no page with a torque for these chassis was opened.

---

## Counts

- Torque rows recorded: **54** (R1–R54). R10, R14, R24, R27, R33, R40, R41, R43, R48, R49, R50, and R53 each contain more than one printed value; they are one row per opened table, not one row per number.
- Conflict clusters: **6**
  1. F30 wheel bolt 140 Nm vs 120 Nm vs 115 Nm / 85 ft-lb
  2. FCP F30 guide pin 28 Nm vs 12 ft-lb on the same line (Department Six’s 21 ft-lb matches 28 Nm, not 12)
  3. E28 sheet 17 mm oil drain 33±3 Nm vs 25 Nm on the 1997 M12 “All” row and the Pelican 17 mm row
  4. E46 wheels: ECS kit 130 Nm vs Bimmer Guides 120+10 Nm
  5. E60: owner’s manual 88.5 lb ft/120 Nm vs Bimmer Guides 120+10 Nm
  6. Spark-plug ft-lb: Pelican E90 “23 Nm (18 ft-lb)” vs FCP “23 N m or 17 lb-ft” (Nm agrees)
- File: `/tmp/research-torque.md`
