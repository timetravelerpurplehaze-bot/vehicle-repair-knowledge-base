# How to legally get full BMW 3 Series and 5 Series repair data

Retrieved 2026-11-25. Prices are what the cited page showed that day, in the currency on the page. Machine-readable copy: `providers.jsonl`. Anything this client could not open is in `../GAPS.md` and is not given a price here.

The only place the full BMW repair instructions, wiring, labor times and programming live is BMW's own portal. Everyone else either resells a narrower dataset under a contract, or sells a book you may read but not ingest.

## What an AI product can actually license

| Path | Can you call it from a product? | Public price |
| --- | --- | --- |
| MOTOR Data as a Service | Yes. REST API, US light-duty datasets (fluids, specs, procedures, labor, parts, VIN). Not a verbatim ISTA feed. | Quote only. `accountservices@motor.com` |
| Autodata API (Solera) | Yes. Modules such as service schedules, repair times, engine oil, wiring. | Quote only. Workshop seats are a different product. |
| HaynesPro WorkshopData | Yes, through a distributor or an embedded-data contract. Not the same company product as a Haynes DIY manual. | UK reseller seats from £69 or £89 per month for 2 users. That seat price is not an API price. |
| Mitchell 1 data licensing | Only after they approve a commercial integration. Shops and hobby projects are turned away. | Signup fee not published. |
| BMW AOS / US TIS, ALLDATA, Identifix, Haynes manuals, Bentley books | No. Interactive or print licences. Written consent would be a separate deal, and none of these pages offered one. | See below. |

## 1. BMW, the OEM source

Two front doors, split by where you are.

**United States and Canada.** [bmwtechinfo.bmwgroup.com](https://bmwtechinfo.bmwgroup.com/tisUI/). MINI and Rolls-Royce are separate sites and separate subscriptions. The rendered page on this date showed **$270** for a **BMWTIS 1-month (30-day)** subscription and **$2,700** next to it. The $2,700 figure was not labeled in the extract this client captured. Two November 2026 write-ups that say they read the same portal call the trio **$32 for 24 hours, $270 for 30 days, $2,700 for a year**. This client could not read the 24-hour price off the page: the app loads prices from `paypal/subcriptions/BMW`, and that URL returned 404 from here. Treat $32 as secondary until you see it in the dropdown.

The [site guide PDF](https://bmwtechinfo.bmwgroup.com/tisUI/assets/site_information.pdf) (copyright BMW of North America LLC 2026) says a subscription includes service bulletins, generic OBD, limited pre-2000 legacy repair information, special tools and videos, plus the AOS applications:

- **ISTA** — fault diagnosis, test plans, repair instructions from the E30 up, technical data, wiring diagrams, P-code lookup. Programming for F and G series is in ISTA.
- **ISTA/P** — programming for E series.
- **AIR** — repair instructions, labor times, parts.

Key codes are not on the site, except California locksmiths, who email CKL_CIC@bmwna.com. Motorcycles are not on it. Accounts must be created from the US or Canada; the guide says a falsified location gets the account terminated. The TIS search box searches bulletins, not repair instructions. Those are inside ISTA or AIR. A programming session that has already started keeps running if the subscription clock expires.

**Everywhere else.** [aos.bmwgroup.com/price-list](https://aos.bmwgroup.com/price-list). The US site sends other countries here. Rendered tariffs for passenger cars and motorcycles:

- **Free:** KeyReader service data, digital service history, the original EPC, and COMPASS.
- **Information research, €80 per month:** original technical documents, inspection sheets, repair instructions, flat rates, wiring diagrams, PTI information, digital tyre diagnosis.
- **Electrical diagnosis and programming, €340 per month:** BMW diagnostic software, remote diagnosis, and theft-relevant information under the SERMI scheme.

Connected remote services need the customer to consent. The page also lists tariff categories for engine-oil approval and for non-profits; those prices were not in the rendered extract.

The [conditions of use](https://aos.bmwgroup.com/conditions-of-use) load as an application shell, so this client did not get the clause text in the HTML. The public text of that same URL says the licence is for independent operators under the Euro 5/6 repair-information rules (and comparable rules), in the EEA or Switzerland, and that content is for professional repair inside that organisation. It says you do not pass the content to third parties, including your other workshops, and you do not save, publish or reproduce it without BMW's written consent.

**EU rule behind the €80 / €340 tariffs.** [Regulation (EU) 2018/858](https://eur-lex.europa.eu/eli/reg/2018/858/oj/eng) requires manufacturers to offer repair and maintenance information on hourly, daily, monthly and yearly terms. Fees have to be reasonable and proportionate and must not scare independent operators off; they are supposed to reflect how much that operator actually uses the data. [SERMI](https://vehiclesermi.eu/faq.html) is only the extra certificate for anti-theft information. Ordinary repair data does not need it. [Delegated Regulation (EU) 2021/1244](https://eur-lex.europa.eu/eli/reg_del/2021/1244/oj/eng) says a fee for security-related access has to be proportionate and printed on the manufacturer's site. A publisher of technical information is not in the same legal bucket as a workshop (Court of Justice, C-390/21), so an AI product should expect a negotiated licence, not the workshop month.

**US rule behind the TIS site.** The [15 January 2014 memorandum](https://etools.org/wp-content/uploads/2024/07/R2R-MOU-and-Agreement-SIGNED-1.15.14.pdf) says manufacturers sell owners and independent shops the same diagnostic and repair information dealers get, for model year 2002 on, as daily, monthly and yearly subscriptions, on fair and reasonable terms. The [Auto Care FAQ](https://www.autocare.org/docs/default-source/government-affairs/mou_faq.pdf) describes it as an agreement that does not, by itself, give a shop outside Massachusetts a claim against a carmaker. It is a right to buy access. It is not a right to republish the text.

## 2. Shop aggregators

**ALLDATA Repair** — [$209 a month or $2,508 a year](https://www.alldata.com/us/en/repair). OEM mechanical information the company says it does not rewrite. The [2026 terms](https://www.alldata.com/us/en/terms-and-conditions-2026) limit use to your own professional or personal work, ban derivative works, ban spiders and hand-copying into another system, and ban storing the material in a retrieval system without written permission. **ALLDATAdiy** on the [Canada page](https://www.alldata.com/diy-ca/en) is one vehicle at $19.99 (month), $59.99 (year) or $129.99 (three years). The US DIY URL returned 403 here. There is no public API.

**Mitchell 1 ProDemand.** The public store returned 403 here. A 9 November 2026 reading of that store put a new-customer Repair lease at $204 a month and Repair plus Estimator at $214, both 12 months, $0 activation. Call Mitchell before renewing; the store says the advertised price is for new customers. Indexed ordering terms describe a personal non-transferable licence for mechanical work, estimating and shop management, one location, 12 or 24 months. The [API request form](https://mitchell1.com/resources/api-request/) is for commercial software companies. Indexed text says hobby projects and single-shop software are not approved, review takes about two weeks, and fees are quoted per client. The HTML this client received was only the site chrome, so those sentences come from the indexed page, not from a body this client re-rendered.

**Identifix Direct-Hit.** The [mobile campaign page](https://www.identifix.com/direct-hit/identifix-direct-hit-mobile-app-form/) showed, on this date, $219 for two months then $239 (training plus mobile), $209 then $229 (information plus mobile), and DIY at $24.99 for one vehicle. A 12 November 2026 review of Solera's store says the live lineup is Professional at $239 after $219, Master at $298 after $278, and DIY at $29.99, and that Identifix's own pages still show the older numbers. This client did not open the store, so both sets are recorded and they disagree. The terms URL did not render the EULA body; the indexed EULA forbids database copies except a one-vehicle personal lookup, and forbids derivative works and resale. No API.

## 3. Books

**Haynes / Chilton**, [US BMW collection](https://us.haynes.com/collections/bmw-car-manuals), one manual each:

- Many 3 Series titles from $37.95
- 3 and 5 Series, 1981–91, $39.95
- 5 Series six-cylinder petrol, April 1996–August 2003, $43.45
- 5 Series diesel, September 2003–2010, $43.45
- 320i four-cylinder, 1975–83, online, $37.95
- Chilton 3 Series 2006–2010, $52.45

The [online EULA](https://us.haynes.com/pages/end-user-license-agreement) is non-commercial. You may print the one procedure you are doing. You may not copy the manual into a product. The AllAccess pricing URL returned 404, so no subscription price is stated. These books do not cover every generation in scope. G20, G30 and G60 are not in this list.

**Bentley Publishers** (the book company, not Bentley Motors), [BMW catalog](https://bentleypubs.com/bmw/), print only, no API:

| Manual | Price | Pages |
| --- | --- | --- |
| E30 1984–1990 (B390) | $99.95 | 560 |
| E36 1992–1998 (B398) | $119.95 | 760 |
| E46 1999–2005 (B305) | $189.95 | 1,424 |
| E90 2006–2011 (B311) | $199.95 | 1,424 |
| F30/F31/F34 2012–2015 (B315) | $189.95 | 1,078 |
| E28 1982–1988 (B588) | $124.95 | 548 |
| E34 1989–1995 (B595) | $124.95 | 672 |
| E39 1997–2003 (B503, two volumes) | $249.95 | 2,080 |
| E60/E61 2004–2010 (B510) | $249.95 | 1,760 |

No E12, F10, G30, G20 or G60 book was on that page.

## 4. Workshop data products with an API, or a path to one

**MOTOR** is the one built for a software product. The [August 2025 handbook](https://www.motor.com/wp-content/uploads/2025/08/MOTOR_-DaaS_Data_as_a_Service_Development_Handbook.pdf) describes REST services, a public/private key pair, and datasets for fluids, specifications, service procedures, estimated work times, parts, maintenance, DTCs, TSBs, wiring and VIN. The [developer hub](https://www.motor.com/developer-hub/) has a sandbox. There is no public price. Keys come from MOTOR sales.

**Autodata UK**, [buy page](https://www.autodata-group.com/uk/buy-autodata/), prices ex VAT. £9.99 first month, then a 12-month term, one address. Diagnostics & Repair from £127 / £144 / £175 a month for 1 / 2 / 5 users. Service & Maintenance from £74 a month (1 user) to £105 (5 users). The [API](https://developer.autodata-group.com/) is a separate product (schedules, repair times, oil, wiring, registration lookup) with no public price. Do not confuse the workshop seat with the API.

**HaynesPro WorkshopData**, not Haynes manuals. [haynespro.com](https://www.haynespro.com/) sells to distributors. A UK reseller, [Mecainfo](https://www.mecainfo.co.uk/haynespro/), lists WorkshopData Electronics from £69 a month and the Full pack from £89, both for 2 users, plus a 7-day trial. That is a workshop seat. An AI product needs HaynesPro's own distribution contract.

## Bottom line for this project

To *read* full 3 Series and 5 Series procedures while fixing a car: subscribe to BMW TIS in the US or Canada ($270 for 30 days on the page this client rendered) or AOS elsewhere (€80 a month for the documents, €340 if you also need ISTA programming). ALLDATA, ProDemand, Identifix, Autodata and HaynesPro are legal shop lookups with the same kind of "do not copy this into another system" terms.

To *ship* an AI repair product: start with MOTOR DaaS and, if you need European labor and service schedules, Autodata's API or HaynesPro. Budget a quote, not the workshop monthly price. Do not train on ISTA, AIR, ALLDATA, Identifix, Haynes or Bentley text. Those terms do not allow it, and no public exception for AI was found.
