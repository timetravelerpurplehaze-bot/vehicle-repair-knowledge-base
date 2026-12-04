# BMW 3/5 Series research notes (fault codes, CBS, electrical, fluids)

Collected 2026-11-25. Every fact below is tied to a URL that was opened (HTTP 200 or a fetched page body) and a short verbatim snippet. Nothing here was inferred to fill a blank. Where a number, fuse rating, refrigerant mass, or code meaning was not printed, it is marked not stated.

Scope requested: 3 Series E21 E30 E36 E46 E90 F30 G20 and 5 Series E12 E28 E34 E39 E60 F10 G30 G60. Documents actually opened cover E46, E90, F30, G20, E39, G30, G60, plus MY2015 3/5/7 service booklet and MY2026 all-models maintenance booklet. E21, E30, E36, E12, E28, E34, E60, and F10 owner’s manuals were not opened (see Gaps).

## Counts

| Item | Count |
| --- | --- |
| Generic OBD-II codes with a printed description from a page that was opened | 14 (13 requested P-codes + U0100) |
| NHTSA-hosted sentences that name P0171 and P0420 | 2 (Toyota training notes inside an NHTSA PDF, not a BMW calibration) |
| BMW hex rows quoted from the mechanicalee table | 48 (includes 2A82, 2A87, 2EFE, 30FE, 30FF) |
| Additional hex definitions from other opened pages | 2A82, 2A87, 2A7C, 2A7A, 2D5A, 2D5B, 2D54, 2D55, 2D60 plus NHTSA SIB lists |
| 30FF wordings kept separate | 4 sources; electric-fan definition of 30FF was not found on any page opened |
| NHTSA TSB PDFs opened that name hex codes | 2 |
| Maintenance PDFs opened | 2 |
| Owner’s manuals opened | 7 (E46 2005, E39 2003, E90 2008, F30 2016, G20 2020, G30 2022, G60 2024) |
| Fuse amp/circuit rows printed in those manuals | 0 |
| Refrigerant type or charge mass printed in those manuals | 0 |

Output path: `/tmp/research-codes-electrical.md`

---

## 1A. Generic OBD-II codes

Source used for the standard wording: https://www.obd-codes.com/ (each code page opened). These pages state the codes are generic OBD-II powertrain (or network) codes. They are not BMW-only definitions. Causes are quoted only as that page prints them.

A second source, an NHTSA-hosted PDF, prints two of the same sentences. It is a Toyota/Lexus training attachment, not a BMW document: https://static.nhtsa.gov/odi/inv/2021/INRD-PE21005-17310.pdf

### P0300

- URL: https://www.obd-codes.com/p0300
- Printed technical description: “Random/Multiple Cylinder Misfire Detected”
- Causes as the page states: “Faulty spark plugs or wires”; “Faulty coil (pack)”; “Faulty oxygen sensor(s)”; “Faulty fuel injector(s)”; “Burned exhaust valve”; “Faulty catalytic converter(s)”; “Stuck/blocked/leaking EGR valve / passages”; “Faulty camshaft position sensor”; “Defective computer”
- Module: not stated (page says the car’s computer)

### P0301

- URL: https://www.obd-codes.com/p0301
- Printed technical description: “Cylinder #1 Misfire Detected”
- Causes as the page states: “Faulty spark plug or wire”; “Faulty coil (pack)”; “Faulty oxygen sensor(s)”; “Faulty fuel injector”; “Burned exhaust valve”; “Faulty catalytic converter(s)”; “Running out of fuel”; “Poor compression”; “Defective computer”

### P0171

- URL: https://www.obd-codes.com/p0171
- Printed technical description: “System Too Lean (Bank 1)”
- Causes as the page states: “The MAF (Mass Air Flow) Sensor is dirty or faulty”; “There could be a vacuum leak downstream of the MAF sensor”; “Possible cracked vacuum or PCV line/connection”; “Faulty or stuck open PCV valve”; “Failed or faulty oxygen sensor (bank 1, sensor 1)”; “Sticking/plugged or failed fuel injector”; “Low fuel pressure (possible plugged/dirty fuel filter!)”; “Exhaust leak between engine and first oxygen sensor”
- NHTSA PDF sentence (Toyota document, not BMW): “DTC P0171 – Fuel System Lean (Bank 1) will set with the engine ON when average fuel trim becomes higher than a predetermined value.”
  URL: https://static.nhtsa.gov/odi/inv/2021/INRD-PE21005-17310.pdf

### P0172

- URL: https://www.obd-codes.com/p0172
- Printed technical description: “System Too Rich (Bank 1)”
- Causes as the page states: “The MAF (Mass Air Flow) Sensor is dirty or faulty.”; “There could be a vacuum leak.”; “There could be a fuel pressure or delivery problem”

### P0420

- URL: https://www.obd-codes.com/p0420
- Printed technical description: “Catalyst System Efficiency Below Threshold (Bank 1)”
- Causes as the page states include: “A damaged or failed oxygen / O2 sensor”; “Damaged or leaking exhaust manifold / catalytic converter / muffler / exhaust pipe”; “Failed or underperforming catalytic converter (likely)”; “Cylinder misfire”; “Oil contamination”
- NHTSA PDF sentence (Toyota document, not BMW): “DTC P0420 – Catalyst System Efficiency Below Threshold (Bank 1) will set after the Catalyst Readiness Monitor Drive Pattern has been followed and the monitor completes testing.”
  URL: https://static.nhtsa.gov/odi/inv/2021/INRD-PE21005-17310.pdf

### P0430

- URL: https://www.obd-codes.com/p0430
- Printed technical description: “Catalyst System Efficiency Below Threshold (Bank 2)”
- Causes as the page states: “The catalytic converter is no longer functioning properly”; “An oxygen sensor is not reading (functioning) properly”; “There is an exhaust leak”

### P0442

- URL: https://www.obd-codes.com/p0442
- Printed technical description: “Evaporative Emission Control System Leak Detected (small leak)”
- Page names BMW among makes: “This code is found on many makes including but not limited to Ford, GMC, Jeep, Dodage, Toyota, BMW, Chrysler, Subaru, etc.”
- Causes as the page states: “A loose or improperly affixed gas cap”; “A non-conforming gas cap (i.e. not factory/original brand)”; “A small leak/hole in a fuel vapor hose/tube”; “Other small leak in EVAP system”; “Faulty vent o-ring seal”; “Defective vent valve”; “Defective purge valve”; “Defective leak detection pump”

### P0128

- URL: https://www.obd-codes.com/p0128
- Printed technical description: “Coolant Thermostat (Coolant Temperature Below Thermostat Regulating Temperature)”
- Causes as the page states: “Low engine coolant level”; “Leaking or stuck open thermostat (likely)”; “Faulty cooling fan (running too much)”; “Faulty coolant temperature (ECT) sensor”; “Faulty intake air temperature (IAT) sensor”

### P0456

- URL: https://www.obd-codes.com/p0456
- Printed technical description: “Evaporative Emissions System - Small leak detected”
- Causes as the page states: “Usually this P0456 code is caused by an incorrect or faulty gas cap.” Also: “A small leak in any of the EVAP hoses or fuel tank hoses”; “A small leak in the purge valve or vent valve”; “The EVAP Canister may be leaking”

### P0012

- URL: https://www.obd-codes.com/p0012
- Printed description: `"A" Camshaft Position - Timing Over-Retarded (Bank 1)`
- Causes as the page states: “Incorrect camshaft timing”; “Wiring problems (harness/wiring) in intake timing control valve control solenoid system”; “Continuous oil flow to VCT piston chamber”; “Failed timing valve control solenoid (stuck open)”

### P0015

- URL: https://www.obd-codes.com/p0015
- Printed description: `"B" Camshaft Position - Timing Over-Retarded (Bank 1)`
- Page also prints: `The "B" camshaft shall be either the "exhaust," "right," or "rear" camshaft.`
- Causes as the page states: “Incorrect camshaft timing”; “Wiring problems (harness/wiring) in intake timing control valve control solenoid system”; “Continuous oil flow to VCT piston chamber”; “Failed timing valve control solenoid (stuck open)”

### P0299

- URL: https://www.obd-codes.com/p0299
- Printed technical description: “Turbocharger/Supercharger A Underboost Condition”
- Page names BMW: “Brands of vehicles affected may include but are not limited to Ford, GMC, Chevy, VW, Audi, Dodge, Hyundai, BMW, Mercedes-Benz, Ram, Fiat, etc.”
- Causes as the page states include: “Intake (induction) air restriction or leak”; “Failed or damaged turbocharger (sticking, binding, etc.)”; “Faulty boost/charge pressure sensor”; “Faulty wastegate bypass regulator valve (VW)”; “Low oil pressure (Ford)”; “EGR system fault (Ford)”; “Variable geometry turbocharger (VGT) actuator (Ford)”; “VGT vanes sticking (Ford)”
- The Ford-only sentence on that page (“actual throttle intake pressure is less than the desired throttle intake pressure by 4 psi or more for 5 seconds”) is printed as applying “In the case of Ford vehicles.” It is not a BMW threshold.

### P0234

- URL: https://www.obd-codes.com/p0234
- Printed technical description: `Turbocharger / Supercharger "A" Overboost Condition`
- Causes as the page states: “The wastegate is either stuck closed causing the turbo to spin higher than normal, thus causing the overboost.”; “The rod from the wastegate actuator to the wastegate on the turbo is bent.”; “A hose came off the wastegate or boost controller.”; “A supply house to the boost controller or from the controller to the wastegate is clogged.”

### U0100 (network; opened because a U-code was requested)

- URL: https://www.obd-codes.com/u0100
- Printed technical description: `Lost Communication With ECM/PCM "A"`
- Causes as the page states: the page says the most likely failure in the author’s experience “is the ECM, PCM or transmission control module,” and also “A bent or pushed out pin terminal in one of the connectors or a loose ground to the computer will cause such a code.”

### B-codes and C-codes

No B-code or C-code page was opened. Not stated.

### Secondary wording on a BMW-oriented page (not used as the SAE text)

https://geparts-service.com/en/articles/bmw-kody-oshibok-2007-2022 was opened. It prints its own short meanings and says “P0/P2 and the listed U0 entries are generic codes. Controller and equipment determine support. The checks below are editorial diagnostic directions, not factory test plans.” Examples as printed:

- “P0300 — Random/multiple cylinder misfires” / “Meaning: Random/multiple cylinder misfires.”
- “P0301 — Cylinder 1 misfire”
- “P0171 — System too lean, bank 1”
- “P0172 — System too rich, bank 1”
- “P0442 — EVAP small leak”
- “P0456 — EVAP very small leak”
- “P0420 — Catalyst efficiency below threshold, bank 1”
- “P0430 — Catalyst efficiency below threshold, bank 2”
- “P0012 — Camshaft position A timing over-retarded, bank 1”
- “P0015 — Camshaft position B timing over-retarded, bank 1”
- “P0128 — Coolant thermostat temperature below regulating temperature”
- “P0299 — Turbo underboost”
- “P0234 — Turbo overboost”

Those geparts lines are editorial paraphrases. They are not merged with the obd-codes.com technical descriptions above.

---

## 1B. BMW hex DME codes

### Required table: mechanicalee.blogspot.com

URL opened: https://mechanicalee.blogspot.com/2014/03/bmw-fault-codes-hex-code.html

Page date line: “March 01, 2014”. Table headers as printed: “Fault Code” | “Fault Description”.

Page states models that “use these codes include” and names, among others, “316i, 316i, 320i, 318d, 320d, 323i, 325i, 328i, 330d, M3, 335d, 325d, 520i, 520d, 523i, 525i, 525d, 528i, 530i, 530d, 535i, 540i, M5, 550i”. Module column: not stated on these rows. Likely causes: not stated. Procedure URL: not stated.

Spelling below is exactly as printed, including typos.

| Hex | Description as printed |
| --- | --- |
| 29CC | Misfire, several cylinders |
| 29CD | misfiring, cylinder 1 |
| 29CE | misfiring, cylinder 2 |
| 29CF | misfiring, cylinder 3 |
| 29D0 | misfiring, cylinder 4 |
| 29D1 | misfiring, cylinder 5 |
| 29D2 | misfiring, cylinder 6 |
| 29D9 | misfiring in case of tank filling level too low |
| 29F4 | catalytic converter conversion |
| 29F5 | catalytic converter conversion 2 |
| 2A12 | DMTL diagnosis module tank leakage, magnetic valve, input signal |
| 2A15 | DMTL diagnosis module tank leakage, fine leakage |
| 2A16 | DMTL diagnosis module tank leakage, finest leakage |
| 2A19 | tank ventilation valvel, input signal |
| 2A1B | tank lid |
| 2A80 | inlet-Vanos variable cam control test, input signal |
| 2A82 | inlet-Vanos variable cam control test |
| 2A85 | outlet-VANOS variable cam control test |
| 2A87 | outlet-Vanos variable cam control test, mechanics |
| 2A98 | crank shaft - inlet camshaft, correlation |
| 2A99 | crank shaft - outlet camshaft, correlation |
| 2AAE | Fuel pump |
| 2AB2 | DME, internal error: RAM |
| 2ABC | charging pressure sensor, electrical |
| 2E81 | elctrical cooling pump:, speed deviation |
| 2E82 | elctrical cooling pump: switch off |
| 2E83 | elctrical cooling pump, low-power mode |
| 2E84 | elctrical cooling pump, communication |
| 2E85 | elctrical cooling pump, communication |
| 2E8B | intelligent battery sensor, signal |
| 2EE0 | coolant temperature sensor, Signal |
| 2EF4 | map thermostat, mechanics |
| 2EF5 | map thermostat, input signal |
| 2EF7 | DME MAP THERMOSTAT, ACTIVATION |
| 2EFE | electrical fan, input signal |
| 2EFF | electrical fan, self diagnosis |
| 2F71 | E-box-fan, input signal |
| 30A0 | ignition coil cylinder 1, input signal |
| 30AC | injection valve cylinder 1, input signal |
| 30C0 | motor oil pressure control, dynamically |
| 30C2 | oilpressure-controlvalve, activation |
| 30C3 | motor oil pressure sensor, signal |
| 30CF | Wastegate, input signal |
| 30D0 | Wastegate 2, input signal |
| 30FC | exhaust fume turbo charger, density |
| 30FE | exhaust fume turbo charger, high pressure side |
| 30FF | exhaust fume turbo charger, low pressure side |
| CD8B | local-CAN communication failure |

48 rows. The five required codes are in the table: 2A82, 2A87, 2EFE, 30FE, 30FF.

### Same German strings on a forum thread that was opened

URL: https://www.bimmerfest.com/threads/tool32-dme-fault-codes.676625/?tl=de

- “2A82 Einlass-Vanos variable Nockenwellensteuerungstest”
- “2A87 Auslass-Vanos variable Nockenwellensteuerungstest, Mechanik”
- “2EFE elektrischer Lüfter, Eingangssignal”
- “30FE Abgas-Turbolader, Hochdruckseite”
- “30FF Abgas-Turbolader, Niederdruckseite”

Module: not stated on these lines. Causes: not stated. This German 30FF line is the same “turbo, low-pressure side” wording as mechanicalee, not an electric-fan definition and not an underboost sentence.

### bimmerbench.com (opened)

URL: https://bimmerbench.com/fault-codes/2a82-2a87/

Table as printed:

| Code | Definition as printed | Source as printed |
| --- | --- | --- |
| 2A82 | VANOS intake: stiff, jammed mechanically (also "variable cam control test") | SI B11 02 08 (PDF) |
| 2A87 | VANOS exhaust: stiff, jammed mechanically | SI B11 02 08 (PDF) |
| 2A7C | VANOS, inlet, cold start | SI B12 14 12 (PDF) |
| 2A7A | VANOS, exhaust, cold start | SI B12 14 12 (PDF) |

Module as the page states: “These are BMW engine computer (DME) codes used on E- and F-series sixes.”

Causes as the page states (table “Usual causes on BMWs”):

- “Insufficient oil supply to the VANOS units” — “N51, N52, N52K, N54 (E82, E88, E90–E93, E85/E86) built 2005–2010” — “BMW's procedure: run the test plans, check the oil filter cap insert is present, then replace both VANOS solenoids and change the oil and filter.” Evidence column: “SI B11 02 08 (PDF)”
- “Sticking solenoid from debris” — “N52 in E60/E90 built 3/2005–6/2005”
- “Loose or broken VANOS gear bolts” — “N51, N52K, N52T, N55” — “Rattling, power loss, 2A7C/2A7A/2A82/2A87 and camshaft sensor codes. BMW replaces both VANOS gear assemblies.” Evidence: “SI B12 14 12 (PDF)”

The fetched page names the bulletins but does not print a raw PDF URL in the extracted text. The NHTSA copies that were downloaded are listed below.

### geparts-service.com (opened)

URL: https://geparts-service.com/en/articles/bmw-kody-oshibok-2007-2022

- “2A82 — VANOS intake: mechanical stiffness or jamming (applicable engines, SI B11 02 08)”
- “Meaning: VANOS intake: mechanical stiffness or jamming (applicable engines, SI B11 02 08).”
- “BMW context: DME N51/N52K/N52T/N55; chassis and production date strictly as listed on pp. 1–2 of SI B12 14 12.”
- “2A87 — VANOS exhaust: mechanical stiffness or jamming (applicable engines, SI B11 02 08)”
- “Meaning: VANOS exhaust: mechanical stiffness or jamming (applicable engines, SI B11 02 08).”
- “30FF — BMW definition not confirmed”
- “The consulted sources do not establish a definition for a specific BMW engine and controller. The previous unsupported meaning has been removed.”

Also printed on that page, with the same “BMW context: DME N51/N52K/N52T/N55” line: 2A7C “VANOS intake: cold-start fault”; 2A7A “VANOS exhaust: cold-start fault”; 2D5A “VANOS intake: camshaft sticking”; 2D5B “VANOS intake: target position not reached”; 2D54 “VANOS exhaust: cold-start control unavailable”; 2D55 “VANOS intake: cold-start control unavailable”; 2D60 “VANOS exhaust: camshaft sticking”. Causes beyond those bulletin citations: not stated. The page does not give a direct PDF URL.

### 30FF conflict (do not merge)

Four opened sources, four different treatments. No opened page defined 30FF as an electric fan. The electric-fan string on the mechanicalee table is a different code, 2EFE, “electrical fan, input signal”, and on bimmerfest “2EFE elektrischer Lüfter, Eingangssignal”.

1. Low-pressure side of the exhaust turbo (mechanicalee), not the phrase “insufficient boost”:
   - “30FF | exhaust fume turbo charger, low pressure side”
   - URL: https://mechanicalee.blogspot.com/2014/03/bmw-fault-codes-hex-code.html
   - Same idea in German on bimmerfest: “30FF Abgas-Turbolader, Niederdruckseite”
   - URL: https://www.bimmerfest.com/threads/tool32-dme-fault-codes.676625/?tl=de
   - Causes: not stated

2. Charge-air pressure too low / underboost (different sentence from “low pressure side”):
   - Automotive Tech Info, opened: https://automotivetechinfo.com/2021/08/curing-the-bmw-n54-30ff-fault-code/
   - Snippet: `BMW N54 engines have been setting a 30FF fault code ever since the vehicles hit the dealerships in 2006. “DME: Turbocharger, charge-air pressure too low.”`
   - Also: “On this specific 2009 BMW 535xi”
   - The article’s narrative causes (this is a shop article, not a factory test plan) include vacuum-line leaks, electric wastegate solenoids, and loose wastegate valves. One sentence: “If the line has a kink or pinch you could have the same issue as a leak (30FF fault).”
   - BMV.parts, opened: https://bmv.parts/codes/30ff-turbocharger-boost-pressure-too
   - Title: “BMW 30FF: Turbocharger boost pressure too low (underboost)”
   - Snippet: “30FF is logged when the turbocharger does not produce enough boost to meet the DME target. The monitoring runs above 1,900 RPM and the code sets when actual boost falls well below target while the wastegate is commanded closed.”
   - Causes as that page states: “Boost pressure leak from charge pipes, intercooler or hoses”; “Worn wastegate bushings letting the flap hang open”; “Cracked or disconnected vacuum lines to the wastegate”; “Faulty boost solenoid”; “Reduced turbocharger efficiency from age or damage”
   - Models as that page states: “N54 and N55 turbo engines, including 135i, 335i, 535i, Z4 35i and X5 35i”
   - The “1,900 RPM” figure is printed on bmv.parts. It was not confirmed from a BMW PDF in this pass.

3. Definition explicitly not confirmed:
   - “30FF — BMW definition not confirmed”
   - URL: https://geparts-service.com/en/articles/bmw-kody-oshibok-2007-2022

4. Electric fan: not found for 30FF. Do not assign 2EFE’s “electrical fan, input signal” to 30FF.

30FE, kept separate from 30FF:

- mechanicalee: “30FE | exhaust fume turbo charger, high pressure side”
- bimmerfest: “30FE Abgas-Turbolader, Hochdruckseite”
- Causes: not stated

### NHTSA manufacturer communications

API attempt: `https://api.nhtsa.gov/fits/get_vehicle_safety_profile?make=bmw&model=335i&modelYear=2009&data=manufacturerCommunications` returned HTTP 403. That endpoint was not readable.

`https://api.nhtsa.gov/recalls/recallsByVehicle?make=bmw&model=335i&modelYear=2009` returned HTTP 200. The four recall summaries (20V017000, 17V676000, 13V044000, 24V513000) do not name a hex DME code. No hex quote taken from them.

Two public TSB PDFs on static.nhtsa.gov were downloaded and text-extracted.

**SI B11 02 08, revision dated 2020-09-10**

URL: https://static.nhtsa.gov/odi/tsbs/2020/MC-10181214-9999.pdf

Module: DME, as printed: “The following faults are stored in the DME:”

Verbatim code lines:

- “2A82 VANOS intake – stiff; jammed mechanically”
- “2A87 VANOS exhaust – stiff; jammed mechanically”
- “130108 VANOS intake: control fault, position not reached”
- “130308 VANOS exhaust: control fault, position not reached”
- “120408 Charge-air pressure control, cut-out: Boost pressure accumulation blocked”
- “3100 Boost-pressure control, deactivation – boost-pressure buildup prohibited”

The last two are printed as “For the N54 engine, the following secondary faults may also be stored”.

Cause as printed: “The VANOS faults can be caused by an insufficient oil pressure supply to the inlet VANOS adjustment unit.”

Also printed: “A mechanical restriction or electrical failure of the VANOS solenoid and/or the electrical circuit can cause insufficient oil supply to the VANOS assemblies as well.”

Also printed: “The oil filter cap insert may have been inadvertently removed during the vehicle’s last oil service. If this insert is not installed, it will result in non-filtered engine oil being supplied to the engine, thus possibly clogging or damaging the VANOS solenoids.”

Procedure sentence: “3. Replace both VANOS solenoids, change the engine oil and filter, and reset the service data only when applicable, as outlined in the Warranty Information section.”

Models named in the MODEL block include E90/E91 with N52 produced 3/2005 to 6/2006; E90/E91/E92/E93 with N51, N52K and N54 produced 7/2006 to 1/2010; E60 and E61 with N52, N52K and N54 produced 3/2005 to 1/2010. F30, G20, G30, and G60 are not in this model list.

**SI B12 14 12, October 2014**

URL: https://static.nhtsa.gov/odi/tsbs/2014/SB-10045283-5967.pdf

Subject as printed: “N51, N52K, N52T and N55 Engine: Various Faults Stored in DME Related to VANOS and Camshaft Position”

Models named include “E90 (3 Series Sedan) Produced from 9/2009 to 04/2012” and “F10 (5 Series Sedan) Produced from 9/2009 to 08/2011”.

Code lines as extracted from the PDF text (quoted as extracted; not rewritten):

- “2A7C - VANOS, inlet, cold start”
- “2A82 - VANOS, intake, variable cam control test”
- “2A7A - VANOS, exhaust, cold start”
- “2A87 - VANOS, intake: control fault, camshaft sticking”
- “2D5A - VANOS, intake: control fault, camshaft sticking”
- “2D5B - VANOS, intake: control fault, position not reached”
- “2D54 - VANOS, exhaust, cold start: not controllable”
- “2D55 - VANOS, intake, cold start: not controllable”
- “2D60 - VANOS, exhaust: control fault, camshaft sticking”
- “2D61 - VANOS, exhaust: control fault, position not reached”

Conflict inside BMW bulletins, kept separate: SI B11 02 08 prints “2A87 VANOS exhaust – stiff; jammed mechanically”. The SI B12 14 12 text extraction prints “2A87 - VANOS, intake: control fault, camshaft sticking”. Those two sentences were not merged.

Cause as printed in B12 14 12: “One or both (intake and/or exhaust) of the VANOS gear assemblies may have faulty assembly bolts. One or more of the four assembly bolts have loosened or broken.”

Procedure sentence: “If the VANOS gear assembly bolts are found loose or broken, replace the affected VANOS gear assembly.” Repair instruction as printed: `Refer to Repair Instruction 11 36 046, “Removing and installing or replacing intake and exhaust camshaft units.”`

Part number printed for updated bolts: “P/N 11 36 8 602 263”.

---

## 2. Service intervals and CBS

### MY2026 booklet

URL: https://www.bmwusa.com/content/dam/bmw/marketUS/common/warranty-books/2026/BMW_MY26_All_Models_Maintenance_with_BEVs_2025-09-25_ADA.pdf

Downloaded HTTP 200, 947562 bytes. Title line: “MAINTENANCE” / “2026 BMW”.

CBS items as printed under “The BMW Maintenance System display”:

- “Engine oil (date and miles)*”
- “Vehicle check (date and miles)”
- “Front brake pads (miles)”
- “Rear brake pads (miles)”
- “Brake fluid (date)”
- “1200 Mile running-in service (date and miles) (Applicable to BMW M vehicles only)*”

The booklet says the system shows “either the future date (month/year), remaining miles or both”. It does not print one fixed mileage for engine oil or brake fluid. Those stay condition-based except where a later table prints an “approx.” tied to the Nth engine-oil service.

Printed “approx.” figures (these are printed; they are not a fixed oil-change interval):

- “At only the 2nd Engine Oil Service (approx. 20,000 mi)” and “Every 2nd engine oil service (approx. 20,000 mi)”: “Replace ventilation microfilter.” “Replace battery in remote control keys.” “Change transfer case oil.” on listed models (760i xDrive; X5 M60i, X6 M60i, X7 M60i in the extracted columns).
- “Every 3rd engine oil service (approx. 30,000 mi)”: “Replace air filter element (more often in dusty conditions).” “Replace spark plugs.” on the M2/M3/M4/M5 and X5 M/X6 M/XM columns as laid out.
- “Every 4th engine oil service (approx. 40,000 mi)”: air filter on some columns; “Replace battery in remote control keys.”
- “Every 5th engine oil service (approx. 50,000 mi)”: “Change fluid in the rear axle differential.” on M columns; “Change fluid in the transfer case.” on listed models.
- “Every 6th engine oil service (approx. 60,000 mi)”: “Replace spark plugs.” for “All” in the combustion table.
- “Replace transmission fluid at approx. 60,000 - 78,000 miles per instrument cluster indicator.” Columns in the extract: 2 Series Gran Coupe; X1, X2.
- “Oxygen sensor” “150,000 miles” “All”
- “Particulate filter” “150,000 miles” on 540i xDrive, 228, 228 xDrive Gran Coupe, X1, X2, X3 as the column layout printed.
- BEV section: “the basic time interval is 24 months with no mileage influence.”
- “White indicator: Within 3000 miles or 3 months” / “Yellow indicator: Within 1200 miles or 1 month” (when the next service shows in the cluster).
- Running-in, M models: “1200 mile running-in service” / “Change engine oil and oil filter.” / “Change rear axle differential oil.”
- “Scheduled Maintenance program for 36 months or 36,000 miles, whichever” (Ultimate Care sentence as extracted).

CBS work names that display, as printed: front brakes (“Replace brake pads…”), rear brakes, brake fluid (“Replace brake fluid.”), vehicle check (horn, lights, belts, wipers, tires, “12V Battery: Check state of charge and charge, if required.”).

Oil as printed: “2026 model year vehicles with internal-combustion engines are factory-filled with: BMW-approved fully synthetic oil for gasoline engines”. No viscosity, BMW Longlife grade, or part number is printed in this booklet. “please refer to the Owner’s Manual for the recommended engine oil”.

Long-term fluids as printed: “Engine cooling system (antifreeze/coolant)”; “Automatic (except X1, X2, and 2 Series Gran Coupe) and manual transmissions”; “All-wheel drive transfer cases (except when indicated by the vehicle)”. “fluid replacement is only necessary when repairs are being performed (unless otherwise noted)”.

### MY2015 3, 5, 7 Series booklet

URL: https://www.bmwusa.com/content/dam/bmw/marketUS/common/warranty-books/2015/2015-BMW-3Series-5Series-7Series-Service-Warranty-Information.pdf

Downloaded HTTP 200, 2025715 bytes, 75 pages.

Coverage sentence: “a 2015 3, 5 and 7 Series vehicle purchased from an authorized BMW center in the United States (including Puerto Rico) is covered by the BMW Maintenance Program for 48 months or 50,000 miles, whichever occurs first.”

CBS items as printed:

- “Engine oil”
- “Brakes - front and rear separately”
- “Brake fluid”
- “Vehicle check”
- “Required State Inspection(s)”

Oil spec and part numbers as printed:

- “All 2015 model year 3 (except 328d see below), 5 (except 535d see below) and 7 Series vehicles … are factory-filled with BMW High Performance Synthetic oils. We recommend BMW High Performance 5W-30 Synthetic Oil (BMW part number 07 51 0 017 866)”
- “We recommend BMW High Performance 5W-30 Diesel Synthetic Oil (BMW part number 07 51 0 037 195)” for “2015 model year 328d, 535d and 740Ld xDrive”
- Same gasoline P/N repeated as “P/N 07 51 0 017 866”

Connected services as printed (no separate CBS line):

- “After every 2nd Engine Oil Service: Ventilation microfilter”
- “After every 5th Engine Oil Service: Intake air cleaner: replace air filter element”
- “328d, 535d and 740Ld xDrive: At every 4th Engine Oil Service: replace diesel fuel filter.”
- “ActiveHybrid 3, ActiveHybrid 5 and ActiveHybrid 7: At every 3rd Engine Oil Service: replace the automatic transmission fluid.”
- “Replace spark plugs at every 6th Engine Oil Service (approximately 60,000; all models except diesels)” and later “Spark plugs … At every 6th Engine Oil Service (approximately 60,000 miles)”
- “Engine oil … As specified by CBS”
- “Engine oil filter … As specified by CBS”
- Oxygen sensor “120,000 miles” and, for a printed list of 320i/328i/335i/528i/535i and SULEV (PZEV), “150,000 miles”

Brake fluid work: “Replace brake fluid.” No month or mile figure is printed next to that line in the maintenance summary. The intervals section says time-based maintenance such as brake fluid is interrupted if the battery is disconnected. A fixed “every 2 years” for brake fluid is not in this 2015 booklet (it is in the older owner’s manuals below).

---

## 3. Electrical (owner’s manuals that opened)

None of the opened owner’s manuals print a fuse-number / amp / circuit chart. They say the assignment is on a cover, a sheet in the box, or fusecard.bmw.com. Amp ratings are therefore not stated from these manuals. Third-party fuse websites were not used.

### E46 — 2005 3 Series manual

URL: https://www.carmanualdb.com/files/BMW%203%20Series%202005%20%28E46%29%20Owners%20Manual.pdf

Identity: “Online Edition for Part-No. 01 41 0 157 605 - © 09/03 BMW AG”. pdfinfo: 178 pages.

Fuse location: “You will find the fuses and information on their respective allocation in the glove compartment behind a panel with two snap clips.”

Fuse number / amps / circuit: not stated. Warning only: “Do not attempt to repair a blown fuse or replace it with a fuse having a different color or amperage rating.”

Battery type AGM vs flooded: not stated. “The battery is absolutely maintenance-free, that is, the original electrolyte will normally last for the service life of the battery under moderate climatic conditions.” Registration required: not stated.

Wheel torque: the index points at a lug-wrench check, but a numeric lb-ft value was not captured as a clean sentence in the extract. Not stated here.

### E39 — 2003 5 Series manual

URL: https://www.carmanualdb.com/files/BMW%205%20Series%202003%20%28E39%29%20Owners%20Manual.pdf

Identity: “Online Edition for Part No. 01 41 0 156 818 - © 07/02 BMW AG”.

Fuse locations:

- “In the glove compartment” / “Open the glove compartment and turn the two white quick-release fasteners to the left.”
- “In the luggage compartment” / “Use the handle to pull down the trim on the right wall.”
- “In the cargo area – sport wagon” / “Open the right access door by pressing the button and pull the trim panel to the side.”

Fuse number / amps / circuit: not stated. “Do not attempt to repair a burned fuse or replace it with a fuse having a different color or ampere rating.”

Battery: “The battery is maintenance-free”. “Do not disconnect the battery when the engine is running”. AGM vs flooded: not stated. Registration: not stated.

### E90 — 2008 3 Series manual

URL: https://www.carmanualdb.com/files/BMW%203%20Series%202008%20%28E90%29%20Owners%20Manual.pdf

Identity: “Online Edition for Part no. 01 41 0 014 254 - © 08/07 BMW AG”. pdfinfo: 274 pages.

Fuse location: “Open the cover in the glove compartment and remove it.” “Spare fuses and a pair of plastic forceps are set in holders on the distributor box.” “See the rear of the cover for information on fuse assignment.”

Fuse number / amps / circuit: not stated.

CBS is named: “Condition Based Service CBS”. Battery registration: not stated in the lines read.

### F30 — 2016 3 Series manual (addendum text is part of this PDF)

URL: https://www.carmanualdb.com/files/BMW%203%20Series%202016%20%28F30%29%20Owners%20Manual.pdf

Identity: “Online Edition for Part no. 01 40 2 960 440 - II/15”. pdfinfo: 257 pages.

Battery registration, addendum, as printed: “After a battery replacement, the manufacturer of your vehicle recommends that you have the battery registered on your vehicle by a service center to ensure that all comfort functions are fully available, and that any “check control” messages of these comfort functions are no longer displayed.”

AGM vs flooded: not stated. The addendum says “Use of recommended vehicle batteries” and “use vehicle batteries that it has tested and recommends”.

Fuse locations:

- “Plastic tweezers and information on the fuse types and locations are stored in the fuse box in the trunk.”
- “In the engine compartment” with cover screws.
- “In the trunk” / “Fold up the cargo floor panel.” “Information on the fuse types and locations is found on a separate sheet.”
- Index also lists “Engine compartment fuse box”.

Fuse number / amps / circuit: not stated.

### G20 — 2020 3 Series manual

URL: https://www.carmanualdb.com/files/BMW%203%20Series%202020%20%28G20%29%20Owners%20Manual.pdf

Identity: “Online Edition for Part no. 01402913427 - X/19”. pdfinfo: 342 pages.

Fuse locations: “The fuses are located in the car's interior in the front passenger floor area behind a cover.” “The fuse box is located on the front right.” “The fuses are located in the cargo area on the right side behind a cover.” “Information on the fuse types and locations, as well as the positions of any other fuse boxes, is available on the Internet: www.bmw.com/fusecard.” “Where applicable, information on the fuse types and locations is also found on a separate sheet in the fuse box.”

Fuse number / amps / circuit: not stated. The fusecard site was not opened (it asks for a vehicle; no VIN was used).

Battery registration: “The manufacturer of the vehicle recommends that you have a service center or another qualified service center or repair shop register the vehicle battery to the vehicle after the battery has been replaced.”

A magic-eye sentence is printed: “When the inspection glass on the top of the battery is black.” The page does not say AGM or flooded.

Wheel torque: “The tightening torque is 101 lbs ft/140 Nm.”

### G30 — 2022 5 Series manual

URL: https://www.carmanualdb.com/files/BMW%205%20Series%202022%20%28G30%29%20Owners%20Manual.pdf

HTTP 200, 6976851 bytes, 408 pages. Identity on the oil page: “Online Edition for Part no. 01405A37F46 - VI/21”. The file’s own title block in the index area is the 5 Series sedan manual (capacities headed “BMW 5er Sedan”, models 530i, 540i, 530i xDrive, 540i xDrive, M550i xDrive).

Fuse locations: “The fuses are located in the car's interior in the front passenger floor area behind a cover.” “The fuse box is located on the front right.” “The fuses are located in the cargo area on the right side behind a cover.” “Information on the fuse layout, as well as the positions of any other fuse boxes, is available on the Internet: www.bmw.com/fusecard.”

Fuse number / amps / circuit: not stated.

Battery: “The battery is maintenance-free.” Registration: “The manufacturer of the vehicle recommends that you have a service center or another qualified service center or repair shop register the vehicle battery to the vehicle after the battery has been replaced.”

Mild hybrid: “Part of the Mild Hybrid technology is a battery that works with a voltage of 48 volts.” “The battery for the Mild-Hybrid technology is located under a cover in the engine compartment on the front passenger side.” “Do not replace or work on the battery for the Mild Hybrid technology.” AGM vs flooded for the 12 V battery: not stated.

Wheel torque: “The tightening torque is 101 lbs ft/140 Nm.” (printed twice, lug lock and after the wheel change).

### G60 — 2024 5 Series manual

URL: https://www.carmanualdb.com/files/BMW%205%20Series%202024%20%28G60%29%20Owners%20Manual.pdf

Identity: “Online Edition for Part no. 01405A8A5A2 - VI/23”. pdfinfo: 392 pages.

Fuses: “The fuses are located at different places in the vehicle.” “Information on the fuse layout and the positions of the fuse boxes is available on the Internet: fusecard.bmw.com.” No interior/cargo location sentence was extracted. Fuse number / amps / circuit: not stated.

Battery: “The battery is maintenance-free.” Registration heading: “Registering the battery to the vehicle” and “register the vehicle battery to the vehicle after the battery has been changed.”

Wheel torque: “The tightening torque is 101 lbs ft/140 Nm.”

### Refrigerant

R134a, R1234yf, and any charge mass: not stated in any manual text-extracted in this pass. A search of the extracted text for “R134” and “R1234” returned no hits.

### URLs that did not open

- https://www.carmanualdb.com/files/BMW%205%20Series%202010%20%28E60%29%20Owners%20Manual.pdf — HTTP 404
- https://www.carmanualdb.com/files/BMW%205%20Series%202014%20%28F10%29%20Owners%20Manual.pdf — HTTP 404

---

## 4. Fluids printed in the manuals and booklets that were opened

### Engine oil

E46 capacities page: “Engine oil and filter change … quarts/liters 325i: approx. 6.9/6.5” and “325xi: approx. 7.9/7.5” “BMW High Performance Synthetic Oil”. Viscosity: “Approved oils are in SAE classes 5W-40 and 5W-30.” Top-up between marks: “approx. 1.1 US quarts/1 liter.” If BMW oil is unavailable: “Use only oils with the specification API SH or higher.”

E39 capacities page: “Engine oil and filter change … quarts (liters) 6.9 (6.5) – BMW 525i, 530i” and “7.9 (7.5) – BMW 540i” with “BMW High Performance Synthetic Oil.” Viscosity line on the oil page: “5W-40 and 5W-30.” Between marks: “1.1 US quarts (1 liter).”

E90: no engine-oil fill capacity was found in the capacities extract. Washer fluid is “approx. 6.3/6.0” US quarts/liters, which is not engine oil. Oil spec: “Only use approved BMW High Performance Synthetic Oil.” If unavailable: “Only use oils with the API SM specification or higher.” Add no more than “1 US quart/1 liter” when the level message says so.

F30: “BMW Longlife-01.” “BMW Longlife-01 FE.” Diesel: “BMW Longlife-04.” and “API CJ-4.” Viscosity: “SAE 0W-40, SAE 0W-30, SAE 5W-40, and SAE 5W-30”. Alternative gasoline: “API SM or superior oil rating.” Top-up limit: “up to 1 US quart/liter”. Fill capacity: not stated in the lines read.

G20: “BMW Longlife-01 FE.” “BMW Longlife-14 FE+.” “BMW Longlife-17 FE+.” Viscosity: “SAE 0W-20.” “SAE 0W-30.” Alternative: “API SL.” “API SM.” “API SN.” “up to 1 US quart/liter”. Fill capacity: not stated. Fuel tank: “Fuel tank, approx. … US gal/liters … 15.6/59.0” (fuel, not oil).

G30: “BMW Longlife-01 FE.” “BMW Longlife-14 FE+.” “BMW Longlife-17 FE+.” “SAE 0W-20.” “SAE 0W-30.” Alternative “API SL.” “API SM.” “API SN.” “up to 1 US quart/liter”. Engine-oil fill capacity: not stated. Fuel tank: “Fuel tank, approx. … US gal/liters … 18.0/68.0”.

G60: “BMW Longlife-22 FE++.” Alternative “API SL.” “API SM.” “API SN.” “up to 1 US quart/liter”. Fill capacity: not stated. Fuel tank: “Fuel tank, approx. … US gal/liters … 15.8/60.0”.

2015 booklet part numbers: gasoline “BMW High Performance 5W-30 Synthetic Oil (BMW part number 07 51 0 017 866)”; diesel “BMW High Performance 5W-30 Diesel Synthetic Oil (BMW part number 07 51 0 037 195)”.

2026 booklet: “BMW-approved fully synthetic oil for gasoline engines”. No part number.

### Coolant

E46: level checked “when the engine is cold, approx. 68 7/+206” (degree glyphs did not survive text extraction cleanly). Additive ratio and capacity: not stated in the lines read. Do not add coolant when the engine is hot.

E39 capacities: “Cooling system including heater circuit … quarts (liters) 11.1 (10.5) – BMW 525i, 530i” and “12.7 (12.0) – BMW 540i”. “Extended-duty antifreeze with corrosion inhibitor contains the inflammable substance ethylene-glycol.”

E90: “Coolant consists of half water and half additive.”

F30: coolant chapter exists (page “Coolant … Mobility”). A numeric capacity was not extracted. Not stated here.

G30: “Coolant consists of water and coolant additive.” “Observe the water - additive mixture ratio of 50:50.” Capacity: not stated.

G20: the same 50:50 style of instruction was not re-read as a clean capacity. Capacity: not stated.

G60: “The vehicle manufacturer recommends using coolant with the BMW LC-18 specification.” “Use a 50:50 mixing ratio of water to coolant additive.” A washer/coolant quantity “gal/2 liters” appears in the extract near the max mark; it was not a clean engine-coolant capacity sentence, so no capacity is recorded for G60 coolant.

### Brake fluid

E46: “have the brake fluid changed every two years by a BMW center.” “factory-approved brake fluids – DOT 4.”

E39: “have the brake fluid changed every two years by a BMW center.” “factory-approved brake fluids (DOT 4).”

E90, F30, G20, G30, G60: a DOT grade was not found in the extracts. 2015 and 2026 booklets say “Replace brake fluid” under CBS and do not print DOT or a fixed interval in the summary tables.

### Differential

E46: additives “could lead to damage … the differential, and the power steering system.” No differential oil grade or capacity was extracted.

E39 capacities: “Manual transmission, automatic transmission and differential … Lifetime fluid, no fluid change required”.

G30: “Active M Sport differential” is named in the index. Oil grade and capacity: not stated.

2026 booklet, M running-in: “Change rear axle differential oil.” At “Every 5th engine oil service (approx. 50,000 mi)”: “Change fluid in the rear axle differential.” Grade: not stated.

### Power steering

E46: “This also applies to the manual transmission, the automatic transmission, the differential, and the power steering system.” No fluid spec or capacity.

E39: the same “do not use additives” sentence covers “the power steering system.” Spec: not stated.

2015 booklet, vehicle check: “Power steering reservoir: Check fluid level (7 Series only).” 3 Series and 5 Series are not given a power-steering fill spec in that sentence.

F30/G20/G30/G60: electric steering is not given a hydraulic fluid spec in the lines read. Not stated.

---

## Major gaps

- No owner’s manual opened for E21, E30, E36, E12, E28, E34, E60, or F10. The guessed E60 2010 and F10 2014 carmanualdb URLs returned 404.
- No fuse number, amp rating, or circuit name was printed in any opened owner’s manual. fusecard.bmw.com was named but not opened.
- Refrigerant type (R134a vs R1234yf) and charge mass: not printed in the opened manuals.
- AGM versus flooded: not printed. G20 mentions an “inspection glass” that is black when discharged; that was not labeled AGM or flooded by the page.
- Engine-oil fill capacities: printed for E46 325i/325xi and E39 525i/530i/540i only. Not found for E90, F30, G20, G30, or G60.
- CBS oil and brake-fluid intervals are condition-based. The 2026 booklet’s “approx. 20,000 mi” figures are tied to the 2nd, 3rd, 4th, 5th, and 6th engine-oil service, not to a fixed oil-change rule. No single oil-change mileage was invented.
- 30FF as “electric fan” was not found on any page opened. 2EFE is the electric-fan code on the mechanicalee table. 30FF remains three conflicting treatments: “low pressure side”, “charge-air pressure too low / underboost”, and “BMW definition not confirmed”.
- SI B12 14 12’s extracted line for 2A87 says “intake: control fault, camshaft sticking”, which conflicts with SI B11 02 08’s “VANOS exhaust”. Left unresolved.
- `api.nhtsa.gov` manufacturer-communications query returned HTTP 403. Recalls API worked and did not name hex codes. Only the two static.nhtsa.gov TSB PDFs above were quoted.
- No B-code or C-code page was opened.
- Differential and power-steering fluid grades for the later chassis (F30, G20, G30, G60) were not in the pages read.
- The bmv.parts “above 1,900 RPM” trigger for 30FF is that site’s wording, not a quote from a BMW PDF.
