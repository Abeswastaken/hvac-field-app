# Trane add-on: Packaged rooftop unit, gas heat / electric cooling

Overlay `rtu-gas-electric--trane` v1.0.0, extends `rtu-gas-electric@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Trane add-on for Packaged rooftop unit, gas heat / electric cooling: 35 entries read in Trane documents (33 verified, 1 secondary, 1 conflicting). Known issues apply only to the models named in their scope.

**Matches make:** Trane (also: Trane Technologies, Trane Commercial).

**Controllers with entries:** ReliaTel Ignition Control (IGN); Electromechanical ignition board; ReliaTel RTRM; ReliaTel RTRM J6 outputs; Economizer Actuator Module (RTEM); RTOM / RTVM / RTAM; Modulating heat board (CFMB); ReliaTel; ReliaTel RTOM; ReliaTel RTRM J6-1/J6-2; ReliaTel RTRM J6-3/J6-5/J6-4; Symbio 700 + ignition module (IGN1); Symbio 700 IGN; Symbio 700; Ignition board green system LED; VB1285 ignition module (with 1287 split-manifold board); Symbio 700 firmware v7.02 or older; Symbio 700 (fixed in v7.02.0020, further in v7.03.0017); Symbio 700 unit controller; ReliaTel RTRM J6; RTEM; ReliaTel RTRM J6-11/J6-12.

**Scope:** Families the research looked at for Trane: Precedent (3-10 T; large 12.5-25 T); Voyager II / Voyager 3 (12.5-25 T); Odyssey split (6-25 T); Foundation (3-25 T); Residential split heat pumps 4TWR4 / 4TWR5 / 4TWA4 (3 ph); Trane Link / ComfortLink II variable speed; Residential gas furnaces. Each entry carries its own model scope; an entry applies only to the models its source covers. American Standard is a separate overlay; shared Trane / American Standard documents are listed in both where the research read them for both.

## Coverage

- **sourced:** This overlay: 35 items from 18 document(s): 16 fault / alarm codes, 8 tables, 3 known issues, 4 manufacturer checks, 4 setpoints, specs, parameters and notes.
- **sourced:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Commercial RTU (Precedent/Voyager II/Odyssey ReliaTel): IGN flash codes 1-6 with checks, electromechanical board codes, RTRM/RTOM/RTVM/RTAM/RTEM LEDs, RTRM J6 outputs and voltages, HPC/DTL settings and trip/lockout logic, LPC logic, FOS/COF, compressor proving (coil 5-12 ohm, RTRM current switch test), zone sensor temp/setpoint/mode tables, ReliaTel 'all sensors' resistance table -20..100 F, RTEM economizer/DCV checks, PZS comm check. Symbio 700: staged gas IGN 1-10 flash codes, flame current 4.5/1.2 uA, VB1285 modulating gas codes, Odyssey demand defrost, supply fan ERM fault, 3 service alerts (known issues with firmware/serial scope). High-altitude kit FIAHALT001-003 with orifice table (secondary). Residential: 4TWR4/4TWR5/4TWA4 demand defrost board codes, quick specs, thermistor table, HP charging rules; Trane Link VS drive codes; ComfortLink II defrost enable + LEDs; coil sensor relocation kit (ice banding). Furnaces: UD2/DD2 pressures and LED codes (LED colour unclear, secondary), S9X/S9V2 pressures, orifices, altitude kits, 4%/1,000 ft derate (conflicting phrasings).
- **unverified:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included.
- **missing:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): ReliaTel heat pump demand defrost parameters for Precedent/Voyager HP (in RT-SVD03N p.141 and RT-SVX23R p.42+, beyond readable text); ReliaTel IGN ignition timings and flame current; RTRM 'Failure and Protection Conditions' / error code list (RT-SVD03N pp.79-82); ReliaTel economizer changeover defaults; Voyager 3 and Foundation (small) specifics; Symbio 700 full alarm list; LPC setpoints (Trane says look up by serial); S9V2/S9X2/S8X2 7-segment E-code table (pairing unreadable); RTU igniter resistance; commercial RTU high-altitude derate %; Odyssey air handler items; manifold/flame current for ReliaTel units; split AC (4TTR) known issues; RTU service bulletins with serial ranges beyond the three Symbio alerts.
- **blocked:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Fetch tool truncates large Trane PDFs at roughly 90-100k characters (about pp. 23-45 depending on tables): RT-SVD03N-EN (https://support.trane.com/hc/en-us/article_attachments/28249817280525 and .../27650142151437) readable only to p. 43; RT-SVX23R-EN to p. 38; S9V2-SVX001-1B to p. 23; FNR-SVX001A to p. 32; FNR-SVX002A (S9X1/S9X2/S9B1, Feb 2026) to p. 32 (no gas/codes). Support articles 43569569498509 (Staged Gas Heat Troubleshooting, Precedent/Foundation electromechanical) and 12588925977101 (Precedent Symbio 700 IGN diagnostics) returned client_error. Foundation Medium Main Board error code article (40468312560397) loaded without its table. Web search budget for the session ran out late in the run, so no further documents could be located.

Documents read:
- Staged Gas Heat Troubleshooting for Precedent & Voyager II Units with ReliaTel Controls, Trane support KB article 40432033747341, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/40432033747341-Staged-Gas-Heat-Troubleshooting-for-Precedent-Voyager-II-Units-with-ReliaTel-Controls>
- List of Light Commercial LED Codes (LED Blink Codes), Trane support KB article 360060172532 / 360045062271, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/360060172532-List-of-Light-Commercial-LED-Codes>
- Cooling Troubleshooting for Precedent, Odyssey & Voyager II Units with ReliaTel Controls, Trane support KB article 40725112957325, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/40725112957325-Cooling-Troubleshooting-for-Precedent-Odyssey-Voyager-II-Units-with-ReliaTel-Controls>
- Zone Sensor Module (ZSM) Testing - Mechanical Zone Sensor Module, Trane support KB article 360037713711, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/360037713711-How-do-I-test-a-Mechanical-Zone-Sensor>
- RTRM Compressor Proving Information, Trane support KB article 42150041579533, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/42150041579533>
- Staged Gas Heat Troubleshooting for Precedent & Large Foundation Units with Symbio 700 Controls, Trane support KB article 40080574995981, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/40080574995981-Staged-Gas-Heat-Troubleshooting-for-Precedent-Large-Foundation-Units-with-Symbio-700-Controls>
- Gas Heat Sooting - Troubleshooting Flowchart, Trane support attachment 5201836790541, 2019-12-13, support.trane.com (attachment) <https://support.trane.com/hc/en-us/article_attachments/5201836790541>
- Precedent with Symbio 700 High Altitude Conversion Kit for 2-Stage Gas Heat, Trane support KB article 12557353701773, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/12557353701773-Precedent-with-Symbio-700-High-Altitude-Conversion-Kit-for-2-Stage-Gas-Heat>
- What are the gas heat fault codes for Precedent units?, Trane support KB article 360038604571, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/360038604571-What-are-the-gas-heat-fault-codes-for-Precedent-units>
- High Altitude Conversion Kit, Precedent Packaged Rooftop Units 3-25 tons two-stage gas, ACC-SVN230C-EN, Sept 2024, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/commercial-hvac/Literature/Installation/ACC-SVN230C-EN_09152024.pdf>
- Modulating Gas Heat Error codes, Trane support KB article 32018301353869, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/32018301353869-Modulating-Gas-Heat-Error-codes>
- Resolved Service Alert: Voyager 3/Precedent Symbio 700 Nuisance Alarming for Invalid ID or Config Invalid Diagnostics on Modulating Gas Heat Units, Trane support KB article 41559758408333, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/41559758408333-Resolved-Service-Alert-Voyager-3-Precedent-Symbio-700-Nuisance-Alarming-for-Invalid-ID-or-Config-Invalid-Diagnostics-on-Modulating-Gas-Heat-Units>
- Resolved Service Alert: Precedent/Voyager 3 Symbio 700 Duct Static Pressure Local Trip or Lockout, Trane support KB article 36642132501901, 2025 (firmware dates in text), support.trane.com <https://support.trane.com/hc/en-us/articles/36642132501901-Resolved-Service-Alert-Precedent-Voyager-3-Symbio-700-Duct-Static-Pressure-Local-Trip-or-Lockout>
- Service Alert: Symbio 700 Board Failures No Fault Found - Troubleshoot before considering return, Trane support KB article 36458690055821, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/36458690055821-Service-Alert-Symbio-700-Board-Failures-No-Fault-Found-Troubleshoot-before-considering-return>
- ReliaTel RTRM LED2 Diagnostic Testing, Trane support KB article 9048856786061, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/9048856786061-ReliaTel-RTRM-LED2-Diagnostic-Testing>
- Precedent Symbio Supply Fan ERM fault, Trane support KB article 35264421572493, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/35264421572493-Precedent-Symbio-Supply-Fan-ERM-fault>
- DCV Quick Set-up for Constant Volume and Multi-Zone VAV Light Commercial Units, Trane support KB article 360044359351, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/360044359351-DCV-Quick-Set-up-for-Constant-Volume-and-Multi-Zone-VAV-Light-Commercial-Units>
- Zone Sensor Testing - Programmable Zone Sensor (PZS), Trane support KB article 5123788263437, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/5123788263437-Troubleshooting-BAYSENS119-Programmable-Zone-Sensor>

## Known issues (only on the models named)

### Nuisance 'Modulating Gas Invalid ID Plug Manifold 1' / 'Gas Heat Lockout Manifold 1' alarms

- **Applies to:** Known issue on the listed Voyager 3/Precedent modulating gas units with Symbio 700 firmware 7.02 or older (per Trane resolved service alert); not reported for other units. No serial range given.
- **What:** Symbio 700 mishandled routine reboots of the VB1285 ignition controller Trane: no service bulletin expected; WMS claims not allowed. Models as printed: Voyager 3 built in Clarksville TN; Precedent built in Clarksville TN and Lynn Haven FL; modulating gas heat (model digit 10 = B).
- **Checks:** 1) Update Symbio 700 firmware to the latest version
- **Status:** verified. **Source:** P2-TRAN-TRN-039, service alert

### Repeat duct static pressure trips/lockout when reading below -0.10 in. w.c.

- **Applies to:** Resolved service alert names Precedent/Voyager 3 Symbio 700; affected serial ranges not listed.
- **What:** -0.10 in. w.c. trip WMS claims allowed per page. Models as printed: Precedent with Symbio 700; Voyager 3 with Symbio 700.
- **Checks:** 1) Update Symbio 700 firmware: v7.02.0020 (4/22/2025) ignores out-of-range readings while off, alarms 10 s after fan runs; v7.03.0017 (Sept 2025) delays to 40 s (Voyager III)
- **Status:** verified. **Source:** P2-TRAN-TRN-040, service alert

### Compressor Proving Faults: high rate of Symbio 700 boards returned 'no fault found' - troubleshoot harness first

- **Applies to:** Service alert lists serial ranges e.g. C23A***** to C26A00138 (Voyager 3), 2020****YA to 26053162YA (single condenser fan Odyssey condensing units), plus others on the page (not all captured). Steps given only for Voyager 3; Odyssey/Precedent sections blank (contact Trane support). Models: ODYSSEY.
- **What:** Created when unit calls for a compressor contactor and proving fails; common causes are poor harness connections (2-pin HPC, DTL and contactor coil connectors), tripped transformer, bad aux switch Models as printed: NextGen Voyager 3; Large and Small Precedent; Large Foundation (A2L); prefixes YSJ, YHJ, YSK, YHK, YZJ, YZK, TSJ, THJ, TSK, THK, TZJ, TZK and others.
- **Checks:** 1) Voyager 3: power down; verify no voltage on contactors 2) Remove compressor/load fuses to the contactor under test 3) Jumper P8 pins 4 and 5 (orange and yellow) for CC1 4) Power on: CC1 should pull in and 24 VAC present on P8 pin 3 (blue) 5) CC1/CC2 power from transformer on Adapter Board J25; CC3 from transformer on J8 6) Repeat with P9 (CC2) and P10 (CC3) 7) Update firmware to latest
- **Status:** verified. **Source:** P2-TRAN-TRN-041, service alert

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| IGN LED 2 flash | IGN 2 flash: system lockout, failure to sense flame: system lockout - failure to sense flame | Verify gas is on and inlet/line pressure at gas valve is 4.5-14 in. w.c. / Verify gas valve opens and manifold pressures match the IOM (Voyager II staged gas: manifold is negative, set to -0.20 in. +/- 0.15 in.) / Verify igniter works and there is gas flow / Check flame sensor signal | ReliaTel Ignition Control (IGN) | ReliaTel light commercial RTUs. models as printed: Precedent Y*C (gas/electric); Voyager Y*D/Y*H gas/electric with ReliaTel. Source scope: Trane support article covers ReliaTel IGN on Precedent and Voyager II staged gas heat; other gas boards (electromechanical, Voyager 2 modulating CFMB, Symbio units) differ. | verified | P2-TRAN-TRN-001, section 'Two Flash Diagnostic on LED1' |
| IGN LED 3 flash | IGN 3 flash: pressure switch failed to close or stay closed: pressure switch failure to close when CBM [combustion blower motor] starts or open when CBM stops (TRN-S1 text reversed, see notes) The source also lists the case where the switch opened while the unit was heating. | Check pressure switch tube and port are clear / Check switch has 24 VAC from LTB1-3 / Switch trips (closes) at 0.15 in. w.c. +/- 0.07 in. w.c. and opens at about 0 in. w.c. / Check combustion fan runs in both speeds / If switch is closed with no call for heat, check for jumpers; replace switch if it reads closed with wires removed | ReliaTel Ignition Control (IGN) | ReliaTel light commercial RTUs. models as printed: Precedent Y*C gas/electric. Source scope: Support article: only Precedent units use a pressure switch on ReliaTel IGN staged gas;  (Voyager). | verified | P2-TRAN-TRN-002, section 'Three Flash Diagnostic on LED1' |
| IGN LED 4 flash | IGN 4 flash: high limit (TCO) circuit open: TCO circuit open (one or both TCOs open during call for heat); TCOs auto reset | Verify 24 VAC on both sides of TCO1, then follow to TCO2 / Usual causes: low airflow, damaged TCO wiring/switch/mounting / On a trip the supply fan stays on and combustion fan runs high speed / TCO1 is in burner section; TCO2 on side of indoor fan housing (or fan mounting frame on 6-10 T Precedent plenum fan) | ReliaTel Ignition Control (IGN) | ReliaTel light commercial RTUs. models as printed: Precedent Y*C; Voyager II Y* gas/electric. Source scope: Precedent and Voyager II with ReliaTel IGN. | verified | P2-TRAN-TRN-003, section 'Four Flash Diagnostic on LED1' |
| IGN LED 5 flash | IGN 5 flash: flame sensed with gas valve not energized: Flame being sensed yet gas valve not energized (or flame sensed with no call for heat); combustion fan runs high speed | Check flame sensor signal / If gas valve is not closing, immediately isolate/close the gas valve / Stray voltage with no call = replace board; lock out gas valve until replaced | ReliaTel Ignition Control (IGN) | ReliaTel light commercial RTUs. models as printed: Precedent Y*C; Voyager II Y* gas/electric. Source scope: Precedent and Voyager II with ReliaTel IGN. | verified | P2-TRAN-TRN-004, section 'Five Flash Diagnostic on LED1' |
| IGN LED 6 flash | IGN 6 flash: flame rollout switch open (Precedent only): Flame Rollout (FR) circuit open; not applicable to 12.5-25 tons; rollout requires manual reset | Check for heat exchanger cracks or dirty/blocked heat exchanger / Check gas pressure (set too high is a common cause) / Check combustion fan runs both speeds and stays on / If switch, wiring or burner compromised, close and lock out gas valve | ReliaTel Ignition Control (IGN) | ReliaTel light commercial RTUs. models as printed: Precedent Y*C gas/electric. Source scope: Precedent only (per article). | verified | P2-TRAN-TRN-005, section 'Six Flash Diagnostic on LED1' |
| IGN LED 1 flash (support article) / status LED fast flash (LED list) | IGN 1 flash / fast flash: no communication with RTRM: Module has power but is not communicating with RTRM; RTRM also shows 2 flash on LED2 | Measure J5-4 (+) to J5-3 (-): 9.6-10.7 VDC pulsing about every 15-20 s when connected to a good IGN / Disconnected: 10.5-11.2 VDC pulsing about every 15-20 s | ReliaTel Ignition Control (IGN) | ReliaTel light commercial RTUs. models as printed: Precedent Y*C; Voyager II. Source scope: Precedent/Voyager II ReliaTel IGN. Status LED: solid green = no call; slow flash = call for heat; fast flash = not communicating with RTRM (TRN-S1). | verified | P2-TRAN-TRN-006, section 'One Flash Diagnostic on LED1' |
| 2-7 flash | Electromechanical ignition board flash codes: 2 = 1 hour lockout; 3 = pressure switch; 4 = TCO open; 5 = flame without gas; 6 = rollout switch open; 7 = W1/W2 swapped (W2 calling before W1) | LED off = no power or bad board if 24 VAC measured R to B / LED on = normal, no call; steady flash = call for heat / Board tries 3 times to prove flame, then locks out with 2 flash (1 h lockout) / Flame rod circuit voltage drops to 90 VAC on trial for ignition / 5 flash with indoor fan not on, or with no flame present = bad board | Electromechanical ignition board | Electromechanical (non-ReliaTel) gas RTUs. models as printed: Precedent with electromechanical controls. Source scope: LED list (TRN-S1) names no models; 'Precedent Electromechanical Ignition Board Info and Troubleshooting Tips' (TRN-S11) gives the same codes for Precedent electromechanical units. | verified | P2-TRAN-TRN-007, section 'Electromechanical ignition board' |
| | table: 2 / 1 Hour Lockout; 3 / Pressure Switch; 4 / TCO Open; 5 / Flame W/O Gas; 6 / Rollout Switch Open; 7 / W1 / W2 Swapped (W2 calling before W1) | | | | | |
| RTRM LEDs | RTRM LED states (Transmit, Receive, System LED2): System LED2: on = normal (slight flicker normal); off = no power/board failure; 1 blink = emergency stop open when attempting test mode; 2 flashes every 2 s = diagnostic present; continuous 1/4 s blink = test mode. Green transmit: very fast flash = normal; off = system failure. Yellow receive: 1/4 s wink every 2 s = not communicating with any other module; off = board failure. | On LED2 2-flash, read J6-6 (common) to J6-7 Heat, J6-8 Cool, J6-9 System, J6-10 Service with DC voltmeter; allow 2-3 s to stabilize; each is On, Off or Pulsing | ReliaTel RTRM | models PRECEDENT, VOYAGER; ReliaTel light commercial RTUs. models as printed: Odyssey with ReliaTel. Source scope: ReliaTel RTRM (all ReliaTel light commercial). | verified | P2-TRAN-TRN-008, section 'ReliaTel Refrigeration Module (RTRM), LED codes' |
| J6-7 Heat / J6-8 Cool / J6-9 System / J6-10 Service | RTRM J6 diagnostic outputs (measure from J6-6): see table |  | ReliaTel RTRM J6 outputs | models PRECEDENT, VOYAGER; ReliaTel light commercial RTUs. models as printed: Odyssey with ReliaTel. Source scope: Combined codes: Cool+Service = static pressure transducer output at RTAM J1-3 < 0.25 VDC; Heat+Cool+Service = high duct static trip (exceeded 3.5 in. w.c. three consecutive times) (VAV units). | verified | P2-TRAN-TRN-009, section 'RTRM output indicators' and 'VAV Additional Codes' |
| | table: Heat J6-7 / System actively heating / Not actively heating / Gas heat failure (loss of flame, limit trip, flame rollout etc.); VAV/YC: supply air temp sensor failed if configured for modulating heat; Cool J6-8 / Cooling mode and actively cooling / Not actively cooling / CC1 or CC2 opens during cooling, or is open when a call for compressor occurs (HPC/LPC circuit); VAV: discharge air sensor open/shorted; System J6-9 / Powered up (should match green RTRM System LED) / 0 VDC: no power, output wiring shorted, or internal failure / Unit in TEST mode; Service J6-10 / Clogged filter switch closed at least 2 min / Filter switch open or none installed / Fan proving switch (FFS) failed to open (3-25 ton) before 40 s | | | | | |
| RTEM flashes (1/2 s on, 1/4 s off) | RTEM economizer LED status and error codes: see table | RTEM off: check 24 VAC on MBUS/24 VAC connection; unplug all but power - LED on = wiring fault, still off = replace RTEM / 1 flash: put unit in Test Mode step 2, read VDC at RTEM 2-10 VDC damper terminals; if position/feedback don't match command, check linkage bind and actuator / 8 flash: confirm mixed air sensor installed and plugged into RTEM MAT input; unplug and ohm across the two pins - open or near-zero = replace sensor; if no MA sensor fitted, article says ignore 8 flash / Blink: check RTEM MBUS comm link and wiring at all controllers, else replace RTEM | Economizer Actuator Module (RTEM) | models PRECEDENT; ReliaTel light commercial RTUs. models as printed: Voyager with ReliaTel RTEM economizer. Source scope: RTEM only (not Honeywell JADE or other economizer controllers). | verified | P2-TRAN-TRN-010, section 'Economizer Actuator Module (RTEM)' |
| | table: On / OK to economize; Slow flash / Not OK to economize; Fast flash / Not communicating with RTRM; Off / No power or system failure; 1/2 s on, 2 s off / No communication; 1 flash / Actuator fault; 2 flash / CO2 sensor; 3 flash / RA humidity sensor; 4 flash / RA temp sensor; 6 flash / OA humidity sensor; 7 flash / No communication with RTRM or OAT sensor has failed; 8 flash / MA temp sensor; 9-11 flash / Internal fault | | | | | |
| System LED | RTOM, RTVM, RTAM system LED: On = normal communication with RTRM; 1/4 s on, 2 s off = no communication; Off = no power or board failure |  | RTOM / RTVM / RTAM | models PRECEDENT; ReliaTel light commercial RTUs. models as printed: Voyager with ReliaTel option modules. Source scope: RTOM LED3, RTVM LED3, RTAM LED1. | verified | P2-TRAN-TRN-011, RTOM/RTVM/RTAM sections |
| CFMB 2-5 flashes | Voyager 2 modulating heat board (CFMB) fault LED: 2 = under voltage; 3 = over voltage (board limit approx. 270 V); 4 = over temperature (board not connected to temp/safety switches, should not occur); 5 = over current. 1/4 s on/off per count, 2 s between codes, 5 s before repeat. | 2 or 3 flash: should have 208-230 V from heat transformer, range +/- 10%; measure voltage at the board and at the combustion fan motor | Modulating heat board (CFMB) | Voyager II. models as printed: Voyager 2 with modulating gas heat. Source scope: Voyager 2 modulating heat only. | verified | P2-TRAN-TRN-012, section 'Voyager 2 Modulating Heat Board (CFMB)' |
| IGN LED1 1-10 flash | Symbio 700 staged gas IGN LED1 flash codes and matching Symbio diagnostics: see table; blink = 1/4 s on, 1/4 s off, 2 s pause; solid green = no heat call; slow pulse (3/4 on, 1/4 off) = heat call; LED out = no power to IGN (24 VAC on J8, 3 A blade fuse) |  | Symbio 700 + ignition module (IGN1) | Symbio 700 light commercial RTUs. models as printed: Precedent with Symbio 700; Large Foundation with Symbio 700. Source scope: Trane article 'Staged Gas Heat Troubleshooting for Precedent & Large Foundation Units with Symbio 700 Controls'. Not for ReliaTel IGN (see TRN-001..006). | verified | P2-TRAN-TRN-022, flash code sections |
| | table: 1 / IGN has power, no Modbus communication / Heat Failure; Gas Heat Ignition Module 1 Communication Status; 2 / System lockout: failed to detect or sustain flame / Heat Failure; IGN1 Module Lockout; IGN1 No Flame Sensed on Ignition; 3 / Pressure switch failed to close or stay closed / Heat Failure; IGN1 Inducer Proving Switch Fail Open (Fail Closed if closed with no call); 4 / High limit (TCO) open / Heat Failure; IGN1 Heating High Temp Limit Open; 5 / Flame sensed and gas valve not energized, or flame with no call for heat / Heat Failure; IGN1 Flame Sensed w/Gas Valve Off; 6 / Flame rollout switch open / Heat Failure; IGN1 Flame Rollout Switch Open; 7 / Weak flame sensed (warning only) / IGN1 Weak Flame; 8 / Internal error - replace board / Heat Failure; IGN1 Module Failure; 9 / Gas valve on error (valve on when it should be off) - isolate gas valve immediately / Heat Failure; IGN1 Gas Valve Error; 10 / Low NOx temperature limit lockout (LoNOx units only); heat locked out at least 1 h if tripped while heating / IGN1 Low Ambient Lockout | | | | | |
| IGN 2-7 flash | Precedent gas heat fault codes with field checks: 2 = lockout flame not sensed; 3 = pressure switch didn't open/close at right time; 4 = high limit TCO-1 or TCO-2 open; 5 = flame sensed, gas valve not energized; 6 = flame rollout open; 7 = W2 before W1 (electromechanical only). Off = no power/board; solid = normal no call; slow flash = call; fast flash = no comm with RTRM. | 2 flash: check low-voltage blue wire and 'B' terminal grounding; 24 V to gas valve; flame sensor and wiring; rusted/restricted burner crossovers; then board / 3 flash: switch contacts, hoses (restricted/loose/leaking), flue box fitting, blocked airflow; then board or combustion blower / 4 flash: corroded terminals, broken wires, low airflow (high static, dirty filter), ID blower running, stuck-open switch / 5 flash: valve stuck open or still energized after heat satisfied; then board / 6 flash: restricted combustion air, flue debris, cracked HX tube, flame blowback, misaligned orifice spuds, intermittent combustion motor, broken turbulator / 7 flash: thermostat/unit LV wiring and splices, W1/W2 swapped / Reset: thermostat mode Off ~30 s; or disconnect off/on; or auto reset after 1 h lockout | Ignition board green system LED | Precedent. models as printed: Precedent gas/electric (ReliaTel IGN and electromechanical). Source scope: Trane article 'What are the gas heat fault codes for Precedent units?' - no model/serial ranges stated beyond Precedent. | verified | P2-TRAN-TRN-028, Table 1 Fault Codes |
| 888, A01-A15, E01-E18, E id | Modulating gas heat (VB1285) display codes: see table; A-codes are alerts, E-codes lockouts |  | VB1285 ignition module (with 1287 split-manifold board) | Precedent Symbio 700. models as printed: Precedent with Symbio 700 modulating gas heat (VB1285 ignition controller). Source scope: Trane article 'Modulating Gas Heat Error codes' (Precedent Symbio modulating gas heat, H-A Heatco model series, 5:1 or 10:1 turndown). Codes not listed on the page (A06, A09, E06, etc.) are unknown. | verified | P2-TRAN-TRN-038, code table |
| | table: 888 / 10 s L/O / Board failure at power-up (up to 10 s); check 24 VAC input at J6; OFF / Pur / IGn / HEA / run / Status / Burner off / purge / ignition / warm-up / normal run; rEt / Status / Retry delay after failed ignition or flame loss; A01 / Alert / Failed ignition attempt; A02 / Alert / Flame lost after successful ignition; A03 / Alert / Insufficient combustion air (actuator derated >20% from FRI setting); check for blocked vent; A04 / Alert / Low-fire turndown limited after lost-flame auto-adaptation; A05 / Alert / Flame signal < 1.5 uA = aged flame rod; inspect/replace; A07 / Alert / Loss of inducer motor control; pressure not dropping at minimum drive; A08 / Alert / Air sensor zero reading out of tolerance; A11 / Alert / Failed ignition on split manifold burner, retries exhausted; A15 / Alert / Weak flame signal on one or more split-manifold staged burners; E01 / 1 h L/O / Four failed ignition attempts; E02 / 10 s L/O / Primary limit failure; check primary limit input J8 and fuse F1; E03 / 10 s L/O / Modulation valve did not reach park or full-on; E04 / 30 s L/O / Air sensor pressure low (blocked vent, or air switch failed to open in pre-purge check); E05 / 30 s L/O / Air sensor pressure high (air switch failed to close in pre-purge check); E08 / 10 s L/O / Improper flame; E09 / 0 s L/O / No R-W enable; open R-W circuit; E11 / 10 s L/O / 1287 lockout causes 1285 lockout; check 1287 board LED; E13 / 10 s L/O / Open fuse; E18 / 10 s L/O / Unexpected/improper flame on split manifold burner (1287); E id / 10 s L/O / Invalid I.D. plug installed | | | | | |
| Supply Fan ERM fault | Supply fan ERM fault: usually motor high-voltage loss at connectors: Most often motor high-voltage loss (connection problems); less often voltage imbalance > 2% phase to phase | Inspect black high-voltage connectors PPM/PPF151 and PPM/PPF161 (white connectors are Modbus) / Damaged/poorly seating Molex: cut out and splice with rated connectors; EBM motor pigtail assembly WIR14430 avoids replacing the motor / Measure phase-to-phase voltage each leg within nameplate utilization range; imbalance max 2% (phase 1 already covers the calc) | Symbio 700 | Precedent Symbio 700. models as printed: Precedent with Symbio 700 (EBM Papst supply fan; a few with Mitsubishi VFD). Source scope: Trane article 'Precedent Symbio Supply Fan ERM fault'. | verified | P2-TRAN-TRN-047, article |

## Tables

### High pressure cutout (HPC) open/close

Kind setpoints. Scope: models PRECEDENT, ODYSSEY; ReliaTel light commercial RTUs. models as printed: Voyager II with ReliaTel. Source scope: Trane cooling troubleshooting article for Precedent/Odyssey/Voyager II with ReliaTel. HPC is normally closed on the discharge line of every compressor (standard on R410A, optional on older R22). R-454B units not stated.. Status verified. Source P2-TRAN-TRN-013, section 'High Pressure Cutout (HPC) and Discharge Temp Limit (DTL)'.

| Refrigerant | Open (psi) | Close (psi) |
|---|---|---|
| R22 | 425 | 345 |
| R410 | 650 | 550 |

Read twice, consistent. value_num: max=open, min=close for R-410A. Value as printed: R22: open 425 psi / close 345 psi; R410: open 650 psi / close 550 psi.

### Zone temperature sensor (mechanical ZSM) resistance and voltage vs temp

Kind sensor_resistance. Scope: models PRECEDENT, VOYAGER; ReliaTel light commercial RTUs. models as printed: Odyssey with ReliaTel and mechanical zone sensor. Source scope: Trane 'Zone Sensor Module (ZSM) Testing' article, Table 1 (40-95 F). 10k-type NTC.. Status verified. Source P2-TRAN-TRN-018, Table 1 Temperature input.

| Temp (F) | Resistance (kohm) | DC Volts |
|---|---|---|
| 40 | 26.097 | 3.613 |
| 41 | 25.383 | 3.585 |
| 42 | 24.69 | 3.557 |
| 43 | 24.018 | 3.528 |
| 44 | 23.367 | 3.5 |
| 45 | 22.736 | 3.471 |
| 46 | 22.123 | 3.442 |
| 47 | 21.53 | 3.412 |
| 48 | 20.953 | 3.383 |
| 49 | 20.396 | 3.353 |
| 50 | 19.854 | 3.324 |
| 51 | 19.33 | 3.294 |
| 52 | 18.821 | 3.264 |
| 53 | 18.327 | 3.233 |
| 54 | 17.847 | 3.203 |
| 55 | 17.382 | 3.173 |
| 56 | 16.93 | 3.142 |
| 57 | 16.491 | 3.111 |
| 58 | 16.066 | 3.08 |
| 59 | 15.654 | 3.05 |
| 60 | 15.253 | 3.019 |
| 61 | 14.864 | 2.988 |
| 62 | 14.486 | 2.957 |
| 63 | 14.119 | 2.926 |
| 64 | 13.762 | 2.895 |
| 65 | 13.416 | 2.864 |
| 66 | 13.078 | 2.832 |
| 67 | 12.752 | 2.801 |
| 68 | 12.435 | 2.77 |
| 69 | 12.126 | 2.739 |
| 70 | 11.827 | 2.708 |
| 71 | 11.535 | 2.677 |
| 72 | 11.252 | 2.646 |
| 73 | 10.977 | 2.616 |
| 74 | 10.709 | 2.58 |
| 75 | 10.448 | 2.554 |
| 76 | 10.194 | 2.523 |
| 77 | 9.949 | 2.493 |
| 78 | 9.71 | 2.462 |
| 79 | 9.477 | 2.432 |
| 80 | 9.25 | 2.402 |
| 81 | 9.03 | 2.372 |
| 82 | 8.815 | 2.342 |
| 83 | 8.607 | 2.312 |
| 84 | 8.404 | 2.283 |
| 85 | 8.206 | 2.253 |
| 86 | 8.014 | 2.224 |
| 87 | 7.827 | 2.195 |
| 88 | 7.645 | 2.166 |
| 89 | 7.468 | 2.137 |
| 90 | 7.295 | 2.109 |
| 91 | 7.127 | 2.08 |
| 92 | 6.963 | 2.052 |
| 93 | 6.803 | 2.024 |
| 94 | 6.648 | 1.996 |
| 95 | 6.497 | 1.969 |

Full table read once as CSV; 13 spot rows (40,50,55,60,65,70,72,74,75,80,85,90,95) re-read and matched; 40/70/95 matched in a third read. Compare TRN-020 (RT-SVX23R nominal table) which differs by <1% (e.g., 70 F 11.89 k vs 11.827 k) - different Trane documents; either is fine for a pass/fail check.

### Zone sensor setpoint and mode switch resistance/voltage

Kind sensor_resistance. Scope: models PRECEDENT, VOYAGER; ReliaTel light commercial RTUs. models as printed: Odyssey with ReliaTel and mechanical zone sensor. Source scope: Same article as TRN-018 (Tables 3 and 4). Setpoint rows shown every 5 F; source has every 1 F from 40-90 F.. Status verified. Source P2-TRAN-TRN-019, Tables 3 and 4.

| Item | Setting | Resistance (kohm) | DC Volts |
|---|---|---|---|
| Setpoint | open | open circuit | 5.0 |
| Setpoint | 40 F | 1.0841 | 2.601 |
| Setpoint | 45 F | 0.9918 | 2.49 |
| Setpoint | 50 F | 0.8994 | 2.368 |
| Setpoint | 55 F | 0.7958 | 2.216 |
| Setpoint | 60 F | 0.6948 | 2.05 |
| Setpoint | 65 F | 0.5974 | 1.87 |
| Setpoint | 70 F | 0.5 | 1.667 |
| Setpoint | 75 F | 0.4026 | 1.435 |
| Setpoint | 80 F | 0.3053 | 1.169 |
| Setpoint | 85 F | 0.2079 | 0.86 |
| Setpoint | 90 F | 0.1106 | 0.498 |
| Setpoint | shorted/no power | 0 | 0 |
| Mode | Short to common | 0 | 0 |
| Mode | OFF / fan AUTO | 2.32 | 0.94 |
| Mode | COOL / AUTO | 4.87 | 1.64 |
| Mode | AUTO / AUTO | 7.68 | 2.17 |
| Mode | OFF / ON | 10.77 | 2.59 |
| Mode | COOL / ON | 13.32 | 2.85 |
| Mode | AUTO / ON | 16.13 | 3.08 |
| Mode | HEAT / AUTO | 19.48 | 3.3 |
| Mode | HEAT / ON | 27.93 | 3.68 |
| Mode | EM HEAT / AUTO | 35 | 3.88 |
| Mode | EM HEAT / ON | 43.45 | 4.06 |
| Mode | Open circuit |  | 5.0 |

Setpoint table: full table read once; 40/70/90 F rows matched in a separate read. Source's 43 F row prints 1.287 kohm, out of sequence (likely a typo) - omitted here. Mode table: full table read once; 4 rows (OFF/AUTO, AUTO/AUTO, HEAT/ON, EM HEAT/ON) matched in separate read; mode volts tolerance +/-5% per source column heading.

### Gas supply and manifold pressures (sooting flowchart)

Kind setpoints. Scope: models FOUNDATION; Light commercial gas RTUs. models as printed: Precedent (NG/LP staged gas); Voyager 2 modulating; Voyager 2 staged. Source scope: Trane 'Gas Heat Sooting - Troubleshooting Flowchart' dated 2019-12-13.. Status conflicting. Source P2-TRAN-TRN-026, p. 1.

| Product | Fuel | Supply (in. w.c.) | Manifold high (in. w.c.) | Manifold low (in. w.c.) |
|---|---|---|---|---|
| Foundation/Precedent | NG | 4.0-14 | 3.5 | ~1.8 |
| Foundation/Precedent | LP | 11-14 | 10 | 4.8 |
| Voyager 2 modulating | NG only | 4.0-14 | -0.2 +/- 0.15 | - |
| Voyager 2 staged | NG or LP | 4.0-14 | 0.1 (0.05-0.3) | - |

Read twice, consistent within this flowchart. CONFLICTS: (1) Voyager II staged manifold: flowchart 0.1 (0.05-0.3) vs Staged Gas Heat Troubleshooting article (TRN-S2) '-0.20" +/- 0.15"' for Voyager II staged gas; the flowchart gives -0.2 +/- 0.15 for Voyager 2 MODULATING, so TRN-S2 may have mixed them up - use unit nameplate/IOM. (2) NG minimum supply: 4.0 here vs 4.5 in TRN-S2/TRN-S9 and phase 1 C13 (Trane Precedent staged article). (3) LP low fire 4.8 here vs 4.6 in phase 1 Precedent staged-gas article. Use the unit's own IOM/nameplate. Value as printed: Foundation/Precedent NG: supply 4.0-14, manifold high 3.5, low ~1.8 in. w.c.; LP: supply 11-14, high 10, low 4.8. Voyager 2 modulating NG: supply 4.0-14, manifold -0.2 +/- 0.15. Voyager 2 staged NG/LP: supply 4.0-14, manifold 0.1 (range 0.05-0.3) in. w.c..

### High-altitude conversion kit required: FIAHALT001/002/003 by model (Precedent Symbio 700 2-stage gas)

Kind other. Scope: Precedent with Symbio 700 (2-stage gas). models as printed: (Y,D)**(036-060)A** -> FIAHALT001*; (Y,D)**(072-120)A**, YS*150A** -> FIAHALT002*; YS*(180-300)A**, Y(H,Z)*(150-300)A**, D(S,H)*(150-300)A** -> FIAHALT003*. Source scope: Precedent with Symbio 700, 2-stage gas heat only. Altitude threshold and derate not on the page.. Status verified. Source P2-TRAN-TRN-027, model table.

| Kit | Used with |
|---|---|
| FIAHALT001* | (Y,D)**(036-060)A**(0,A)(L,M,H) |
| FIAHALT002* | (Y,D)**(072-120)A**(0,A)(L,M,H) YS*150A**(0,A)(L,M,H) |
| FIAHALT003* | YS*(180-300)A**(0,A)(L,M,H) Y(H,Z)*(150-300)A**(0,A)(L,M,H) D(S,H)*(150-300)A**(0,A)(L,M,H) |

Read once (table is short); kit instruction PDF link not exposed on page. Derate % for Trane commercial RTUs NOT found. Value as printed: Converts gas package units from sea-level to high-altitude operation.

### High altitude conversion: verify high-altitude orifices and kit nameplate label installed; inlet 4.5-14 in. w.c.; manifold to nameplate

Kind other. Scope: Precedent 3-25 ton. models as printed: Precedent YS/YH/YZ/DS/DH 036-300 two-stage gas (FIAHALT001*/002*/003*). Source scope: ACC-SVN230C-EN covers Precedent two-stage gas 3-25 T with kits FIAHALT001-003. DS/DH rows (same sizes) and 12.5-25 T rows exist in source but omitted here. No altitude threshold or derate % in the document.. Status secondary. Source P2-TRAN-TRN-033, Tables 4-5; installation steps.

| Unit model | Heat input (MBH) | High altitude orifice (drill) |
|---|---|---|
| Y(S,H)*036A**(0,A)L | 80 | #33 |
| Y(S,H)*036A**(0,A)M | 100 | #38 |
| Y(S,H)*036A**(0,A)H | 120 | #40 |
| YZ*036A**(0,A)L | 80 | #43 |
| YZ*036A**(0,A)M | 100 | #43 |
| YZ*036A**(0,A)H | 120 | #44 |
| YS*048A**(0,A)L | 80 | #33 |
| YS*048A**(0,A)M | 100 | #38 |
| YS*048A**(0,A)H | 130 | #38 |
| Y(H,Z)*048A**(0,A)L | 80 | #43 |
| Y(H,Z)*048A**(0,A)M | 100 | #43 |
| Y(H,Z)*048A**(0,A)H | 130 | #43 |
| YS*060A**(0,A)L | 80 | #33 |
| YS*060A**(0,A)M | 100 | #38 |
| YS*060A**(0,A)H | 150 | #35 |
| Y(H,Z)*060A**(0,A)L | 80 | #43 |
| Y(H,Z)*060A**(0,A)M | 100 | #43 |
| Y(H,Z)*060A**(0,A)H | 150 | #40 |
| Y(S,H,Z)*072A**(0,A)L | 80 | #43 |
| Y(S,H,Z)*072A**(0,A)M | 120 | #35 |
| Y(S,H,Z)*072A**(0,A)H | 150 | #35 |
| Y(S,H,Z)*090A**(0,A)L | 120 | #35 |
| Y(S,H,Z)*090A**(0,A)M | 150 | #35 |
| Y(S,H,Z)*090A**(0,A)H | 200 | #38 |
| Y(S,H,Z)*102A**(0,A)L | 120 | #35 |
| Y(S,H,Z)*102A**(0,A)M | 150 | #35 |
| Y(S,H,Z)*102A**(0,A)H | 200 | #38 |
| Y(S,H)*120A**(0,A)L | 150 | #35 |
| Y(S,H)*120A**(0,A)M | 200 | #38 |
| Y(S,H)*120A**(0,A)H | 240 | #35 |
| YZ*120A**(0,A)L | 150 | #35 |
| YZ*120A**(0,A)M | 200 | #32 |
| YZ*120A**(0,A)H | 250 | #33 |
| YS*150A**(0,A)L | 150 | #35 |
| YS*150A**(0,A)M | 200 | #32 |
| YS*150A**(0,A)H | 250 | #33 |

Table read once in full; only the 036 L and 180 L rows re-checked. Some rows look irregular (e.g., 120 H 240 MBH #35 vs 120 M #38) - as printed; verify against kit label before drilling/replacing orifices. Kit is for natural gas units (procedure removes natural gas orifices; LP not mentioned). The FIAHALT003 '10 in. w.c.' manifold instruction looks inconsistent with NG staged-gas manifold values elsewhere (3.5 in.) - treat with caution, follow rating plate. Value as printed: See orifice table (spot-checked only).

### RTRM J6 output voltages (J6-6 common to J6-7..10): ON / OFF / PULSING by zone sensor type

Kind specs. Scope: models PRECEDENT, VOYAGER; ReliaTel light commercial RTUs. models as printed: Odyssey with ReliaTel. Source scope: Trane article 'ReliaTel RTRM LED2 Diagnostic Testing'.. Status verified. Source P2-TRAN-TRN-042, 'What the Readings Mean'.

| Zone sensor type | ON | OFF | PULSING |
|---|---|---|---|
| Thermostat, mechanical ZSM without indicators, or no sensor | 32 VDC +/-10% | 0.75 VDC +/-10% | 20-30 VDC |
| Programmable ZSM with indicators (BAYSENS119) | 26 VDC +/-10% | 0.75 VDC +/-10% | 14-30 VDC |
| Mechanical ZSM with indicators | 2.0 VDC +/-10% | 0.75 VDC +/-10% | 14-30 VDC |

Read twice, consistent.

### DCV quick set-up on RTEM: pot start positions and CO2 ranges

Kind setpoints. Scope: ReliaTel light commercial RTUs. models as printed: CV and MZVAV light commercial units with RTEM economizer. Source scope: Trane article 'DCV Quick Set-up for Constant Volume and Multi-Zone VAV Light Commercial Units' (RTEM only).. Status verified. Source P2-TRAN-TRN-049, article.

| Pot | Range (ppm) | 9 o'clock | 12 o'clock | 3 o'clock |
|---|---|---|---|---|
| LL | 300-1900 | ~600 | ~1150 | ~1850 |
| UL | 500-2000 | ~1200 | ~1550 | ~1950 |

Read twice, consistent. Value as printed: LL 300-1900 ppm (9 o'clock ~600, 12 ~1150, 3 ~1850); UL 500-2000 ppm (9 ~1200, 12 ~1550, 3 ~1950); damper starts opening ~600 ppm, 50% (full DCV open) at ~1550 ppm.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Discharge temperature limit (DTL) open/close | R22 and R410: open 230 deg / close 180 deg | models PRECEDENT, ODYSSEY; ReliaTel light commercial RTUs. models as printed: Voyager II with ReliaTel. Source scope: As TRN-013. DTL wired in series with HPC and compressor contactor 24 VAC. | verified | P2-TRAN-TRN-014, section 'High Pressure Cutout (HPC) and Discharge Temp Limit (DTL)' |
| note | Frostat (FOS) and condensate overflow (COF) behavior | COF: 3rd trip within 72 h locks out | models PRECEDENT, ODYSSEY; ReliaTel light commercial RTUs. models as printed: Voyager II with ReliaTel. Source scope: Precedent/Odyssey/Voyager II ReliaTel. No FOS open/close temperature given. | verified | P2-TRAN-TRN-017, sections 'Frostat (FOS)', 'Condensate Overflow' |
| spec | Flame signal: nominal 4.5 uA within 30 s of flame; minimum valid 1.2 uA | Nominal 4.5 uA; minimum 1.2 uA | Symbio 700 light commercial RTUs. models as printed: Precedent with Symbio 700; Large Foundation with Symbio 700. Source scope: Stated for Symbio 700 staged gas (Precedent/Large Foundation); ReliaTel IGN flame current not found in sources read. | verified | P2-TRAN-TRN-023, section 'Two Flash Diagnostic' |
| spec | Staged gas IGN electrical checks: inlet gas 4.5-14 in. w.c.; pressure switch 0.15 +/- 0.07 in. w.c.; combustion fan 208-230 V 1 ph 2-speed; Modbus wire volts |  | Symbio 700 light commercial RTUs. models as printed: Precedent with Symbio 700; Large Foundation with Symbio 700. Source scope: As TRN-022. | verified | P2-TRAN-TRN-024, sections 'No Communications', 'Combustion Fan', 'Three Flash', 'Ten Flash' |

## Checklist items added

### Trane: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **HPC/DTL trip: 15 min off, auto reset up to 3 times; 4th trip = Compressor Proving Lockout (manual reset)** (verified; P2-TRAN-TRN-015). Value: 15 min off; lockout on 4th trip. Steps: 1) Comp 1 circuit = RTRM J1-10 (24 VAC out when calling) and J1-9 (CC1 common / proving). 2) Comp 2 circuit = RTRM J3-4 (24 VAC out) and J3-3 (CC2 common / proving). 3) Condenser fan 1 runs whenever a compressor runs; Voyager II fan 2: disabled OAT < 60 F, enabled OAT > 65 F. 4) Variable speed condenser fan PWM signal from VSM: valid 4-17.5 VDC. Controller: ReliaTel. Applies to: ReliaTel light commercial RTUs. models as printed: Voyager II with ReliaTel. Source scope: Precedent/Odyssey/Voyager II ReliaTel. Source: sections 'HPC and DTL', 'HPC/DTL Troubleshooting'.
- [ ] **LPC trip: 3 min off, auto reset up to 3 times; 4th trip = Compressor x LPC Lockout (manual reset)** (verified; P2-TRAN-TRN-016). Value: 3 min off; lockout on 4th trip. Steps: 1) LPC setpoints vary by model, type (HP or cooling only) and refrigerant: look up by serial number (article points to tranesupply.com). Controller: ReliaTel. Applies to: ReliaTel light commercial RTUs. models as printed: Voyager II with ReliaTel. Source scope: Precedent/Odyssey/Voyager II ReliaTel. No universal LPC setpoint published in the article. Source: section 'Low Pressure Cutout (LPC)'.
- [ ] **Compressor contactor coil resistance 5-12 ohm (coil wires disconnected) for RTRM compressor proving current switch** (verified; P2-TRAN-TRN-021). Value: 5-12 ohm coil; ~110 kohm +/- 20 kohm; 0.5-1.2 VDC diode. Steps: 1) Coil resistance 5-12 ohm, coil wires disconnected. 2) RTRM current switch test: power off, unplug P1 from J1 (CC1) or P3 from J3 (CC2); J1-9 (or J3-3) to good ground on resistance = ~110 kohm +/- 20 kohm. 3) Diode test J1-9 to ground both polarities = 0.5-1.2 VDC (~0.5 most common); well below 0.5 = failed current switch, replace RTRM. 4) Relay test (test mode Cool step): 24 VAC present at least 5 s at the contactor. 5) CC3 (Voyager 2 HE 25 T cooling only; Voyager 3 via AUX2 contact) proves by 24 VAC back to RTRM J9-4, no current switch. Controller: ReliaTel RTRM. Applies to: ReliaTel light commercial RTUs. models as printed: Voyager II; Voyager 3 with ReliaTel RTRM. Source scope: Trane article 'RTRM Compressor Proving Information' (ReliaTel RTRM units). Symbio 700 units use a different proving method (not checked). Source: sections 'Troubleshooting the compressor control/proving circuit', 'Testing the Proving Circuit on the RTRM'.
- [ ] **Programmable zone sensor comm check: J6-11 to J6-12 = 28-32 VDC disconnected; connected it flashes at 0.5 s rate varying ~24-32 VDC** (verified; P2-TRAN-TRN-051). Value: 28-32 VDC (disconnected); ~24-32 VDC pulsing (connected). Steps: 1) Run unit through test mode first. 2) Disconnect J6-11/J6-12 wires: 28-32 VDC between 11 and 12. 3) Reconnect: voltage flashes at 0.5 s, randomly ~24-32 VDC. 4) Press FAN on PZS: fan on = PZS good. 5) Steady ~30 VDC with COOL FAIL flashing = open circuit in wiring (no comm). 6) Communicating but unit won't run: check Option 18 (baud rate) in Option Menu. Controller: ReliaTel RTRM J6-11/J6-12. Applies to: ReliaTel light commercial RTUs. models as printed: ReliaTel units with Programmable Zone Sensor (PZS, e.g. BAYSENS119). Source scope: Trane 'Zone Sensor Module (ZSM) Testing' family article, PZS section (page title references BAYSENS119; text says PZS). Source: PZS test steps.

