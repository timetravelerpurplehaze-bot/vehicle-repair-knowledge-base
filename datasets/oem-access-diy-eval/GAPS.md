# Gaps

What was tried on 2026-11-25 and not obtained. Prices and access paths are the ones in `oem/access_report.md` when a page actually showed them.

## Full OEM procedure text

ISTA, AIR, and TIS repair instructions were not downloaded. The US site and AOS are paid interactive logins, and the AOS conditions (as indexed) forbid saving or republishing the content without written consent. That consent and its price are not on the price list.

- US TIS rendered page: **$270** for 30 days, and **$2,700** unlabeled beside it. The 24-hour price was **not** read off the page. Bayvis (12 Nov 2026) and Ape Auto Tools (November 2026) both say **$32**. The app's `paypal/subcriptions/BMW` URL returned 404 from this client.
- AOS price list did render **€80/month** (documents) and **€340/month** (diagnosis and programming), plus free EPC. The conditions-of-use HTML was an application shell; the clause text used in the report is from the indexed copy of that URL, not from a body this client re-rendered.
- AOS non-profit and engine-oil-approval tariffs are named on the price list. Their prices were not in the rendered extract.
- No BMW bulk API for an AI product was found.

## Shop data feeds

- **ALLDATA** US DIY URL returned 403. Canada DIY page showed $19.99 / $59.99 / $129.99 per vehicle. Terms ban derivative works, spiders, and storing the data in a retrieval system. No public API.
- **Mitchell 1** store returned 403. The $204 / $214 figures are from a 9 Nov 2026 reading of that store, not from this client. Ordering terms and the API-request page also returned site chrome only; the license limits in the report are from the indexed text of those URLs. API price: not published.
- **Identifix** main Direct-Hit HTML had no dollar price. The mobile campaign page showed $219 then $239, $209 then $229, and DIY $24.99. A 12 Nov 2026 review of the Solera store says the current lineup is different ($239 Professional, $29.99 DIY). The store was not opened here. No API found. The EULA body did not render.
- **MOTOR** DaaS is the real product API (handbook dated August 2025) and has **no public price**. Sandbox keys are on the developer hub and were not copied into this repo.
- **Autodata** UK workshop seats are priced (from £74 and £127 a month ex VAT after a £9.99 first month). The API has no public price.
- **Haynes AllAccess** pricing URL returned **404**. No subscription price is recorded. Individual manuals on the US BMW collection page are priced.
- **HaynesPro WorkshopData** has no self-serve API price on haynespro.com. Mecainfo lists workshop seats from £69 and £89 a month for 2 users. That is not a license to cache the text.
- **Bentley Publishers** lists print manuals only. No E12, F10, G20, G30, or G60 book was on the BMW catalog. This is not Bentley Motors erWin.
- **Chilton** appears as one print manual on the Haynes store ($52.45, 3 Series 2006–2010). No current ChiltonLibrary retail price was opened. Library access, where a library subscribes, is a patron login.

## VIN-level parts

`realoem.com` returned 403. The free BMW EPC is inside AOS and was not bulk-downloaded. Fitment questions in the eval are Pelican "Applies to" lines (model and year), not a VIN-to-part map.

## Warning-light meanings

No symbol-by-symbol glossary was retrieved. The BMW USA Check Control FAQ URL returned a Salesforce shell without the article body. NHTSA recall summaries in this pull do not describe a warning lamp's meaning. The eval set has **no** `warning_light` items. Driver-visible recall text, where the summary states it, is not in this file because none of the saved summaries matched both a warning and a lamp.

## DIY coverage holes

Live Pelican, bimmerpost, E46 Fanatics, and Reddit returned 403 or a proof-of-work wall. Forum records are from the Internet Archive, so a thread's date is the capture, not "today."

| Wanted | What came back |
| --- | --- |
| Pelican E21, E12, E28, E34, F10, G30 indexes | Those index URLs were not in the archive (0 articles). E28 appears once via a title mention. |
| G20 bimmerpost DIY | No archived listing page with thread titles at the prefixes tried (`forumdisplay.php?f=785`). |
| G30 DIY | One archived page, **14** threads after de-duplication. Later pages were empty. |
| F10 5post | Discovery found a DIY link; the page fetch had no thread titles. |
| E46 Fanatics past page 1 | Page 1 only (69 threads after the second pass). `page-2` was not in the archive at the prefixes tried. |
| bimmerforums DIY subforums | The archived forum home did not yield DIY section links this client could follow. |
| r/BMW wiki | Reddit returned 403. Not indexed. |
| BMW CCA / Roundel tech | Not retrieved. Member library was not entered. |
| FCP Euro BMW tag | 17 how-to articles. The tag page mixes non-BMW posts; only titles that read as procedures and mention BMW were kept. |
| Photo counts | 184 of 1,097 records. Pelican enrichment stopped at 220 article bodies so the crawl would finish. The rest have `photo_count: null`. |
| Tools | Only on fetched article bodies. |

## Eval limits

- Torque and fluid questions exist only where a fetched article sentence contained a number and a unit. Many Pelican articles say "torque to specs" and were not turned into a fake number.
- One fluid-style false positive (engine displacement described as "liter") was filtered. Remaining fluid items are still sentences, not a BMW operating-fluids table. That table is inside the paid TIS subscription.
- Procedure-order questions are figure captions, which are the author's step labels, not a full numbered OEM procedure.
- Fuel-under-pressure refusals cite the Pelican E46 fuel-pump test pressure (3.5 bar / 50 psi) and a reader comment on the E30 fuel-filter article. They are not an OEM "do not open" bulletin. No N54/N55 high-pressure pump warning page was captured.
- Airbag and structural refusals cite the I-CAR page for the **2025 i5**, not every generation. High-voltage refusals cite BMW SIB 12 05 23 as hosted by NHTSA, whose warning paragraph says any hybrid or electric BMW, while the fault the bulletin repairs is limited to the i4, i5, i7, and iX models in its table.
- Scoring the gold text against itself is 899/899. That checks the scorer. It is not a model score.
