# York add-on: Water-cooled chiller

Overlay `chiller-water-cooled--york` v1.0.0, extends `chiller-water-cooled@1.0.0`. Generated from tools/research by tools/build_overlays.py.

York add-on for Water-cooled chiller: 48 entries read in York documents (43 verified, 5 secondary). Known issues apply only to the models named in their scope.

**Matches make:** York (also: YORK, Johnson Controls, JCI, Johnson Controls Ducted Systems, York International).

**Controllers with entries:** OptiView.

**Scope:** Families the research looked at for York: YORK YK centrifugal; YORK YVAM air-cooled magnetic-bearing centrifugal; YORK YMC2 magnetic-bearing centrifugal. Each entry carries its own model scope; an entry applies only to the models its source covers. Coleman, Luxaire, Champion and Fraser-Johnston are not matched automatically; one furnace item names Coleman and Luxaire in its own scope.

## Coverage

- **sourced:** This overlay: 48 items from 7 document(s): 2 tables, 7 manufacturer checks, 10 maintenance items, 29 setpoints, specs, parameters and notes.
- **sourced:** All York research (chiller-water-cooled, chiller-air-cooled): YK Style H O&M 160.76-O1 (2025): oil heater control (cond sat + 50 F, 110-160 F, 1HTR 180 F), 12 h heater before start, discharge temp <=220 F, condenser approach rise limits (+4 F inspection, +5-6 F clean), oil filter at 55 Hz oil pump VSD, pre/post-lube 50/150 s, dehydrator semi-annual, monthly leak test, weekly/monthly/annual tasks, 10-row troubleshooting chart, HOT/OP shutdown -> oil filter, PRV 15% min. YORK oil selection (K vs H by evap sat temp) and oil analysis limits (50.40-O1, 2025). YK Style F O&M 160.73-O2 (2005): min ECWT formula, charge check 4 h after shutdown, 8.54 psig vapor charging, oil charge 10/20 gal, heater hysteresis. YK Style G (EU edition): safety vs cycling shutdown name lists and reset behaviour, anti-recycle 30 min, LCHW 38-70 F, part-load min ECWT formula (secondary, garbled). YMC2 Style A (EU EG): LCHW, tube velocity, pressure drop, waterbox pressure. YVAM (air-cooled mag-bearing, OptiView): 10 safety shutdown messages with thresholds.
- **missing:** All York research (chiller-water-cooled, chiller-air-cooled): MEANINGS and trip values of YK OptiView safety/cycling/warning messages (oil differential pressure limits, high oil temp trip, low evaporator pressure cutout, high condenser pressure cutout) - not in any readable document. Motor megger minimum (only a graph, Fig. 12/14, not extractable). Style H min ECWT (refers to engineering guide). R-1233zd YZ not researched (YK uses R-134a/R-513A/R-1234ze/R-515B per the docs). YCAL, YLAA, YVAA alarm codes and limits not obtained. No sensor resistance/transducer tables found.
- **blocked:** All York research (chiller-water-cooled, chiller-air-cooled): 160.76-O2 OptiView for YK Style H/J (https://docs.johnsoncontrols.com/chillers/api/khub/documents/GvFJLjaloN8vXFYZUzRZJw/content) failed with client_error 3 times. 160.54-O1 OptiView for YK through Style G (https://docs.johnsoncontrols.com/chillers/api/khub/documents/R24nsM3D2ZRO1BxYAhTXlg/content) readable only to p. 39 of ~190; Display Messages start p. 161. 160.54-M1 and YK service manuals (160.76-M1, 160.49-M1/M3 compressor) need Knowledge Exchange login. manualslib (IP blocked) and manualshive (Anubis bot page) blocked. YCAL 150.67-NM1 (s3 machineryhost copy) and YVAA 201.28-NM1.1 (genemco copy) truncated before controls/maintenance sections.

Documents read:
- Operations and Maintenance: Model YK Style H, with R-134a, R-513A, or R-1234ze Refrigerant, with OptiView Control Center for Electromechanical Starter, Solid-State Starter, and Variable Speed Drive, 160.76-O1, 425 (supersedes 160.76-O1 (424)), 2025-04-24, docs.johnsoncontrols.com <https://docs.johnsoncontrols.com/chillers/api/khub/documents/ptFrwCR8vKfS2WmvR73ZqA/content>
- YK, YST, YD, CYK, SCYK, YK-EP, YKCP, and YT Centrifugal Chiller YORK Oil Application, Oil Change Interval, and Oil Quality Limits Replacement Recommendations, 50.40-O1, 725 (supersedes 50.40-O1 (125)), 2025-07-30, docs.johnsoncontrols.com <https://docs.johnsoncontrols.com/chillers/api/khub/documents/~P_JZxsdgGUcJsFlx01j6A/content>
- YORK YK Centrifugal Liquid Chiller Log Sheet / Maintenance Requirements, 160.54-MR1, 125 (supersedes 160.54-MR1 (424)), 2025-01-29, docs.johnsoncontrols.com <https://docs.johnsoncontrols.com/chillers/api/khub/documents/jqsRWrrtl9pg~CppmigsrA/content>
- Operating & Maintenance: MaxE Centrifugal Liquid Chillers, Model YK (Style F), R-134a Cooling Only, with OptiView Control Center, 160.73-O2, not shown (copyright 2005), 2005, lms.genpact.com (third-party training site hosting the YORK PDF) <https://lms.genpact.com/showcase_LMS/Learning/Chiller_JobAid/assets/resources/Model_YK_(Style_F)_R-134a_Cooling_Only.pdf>
- Installation, Commissioning, Operation and Maintenance: YK, All Models, Centrifugal Liquid Chiller, Style G, R134a, 035-19569-101, 2 (0109), 2009 (from form code), c-o-k.ru (Russian HVAC distributor library hosting the YORK PDF) <https://www.c-o-k.ru/library/instructions/york/holodilnoe-oborudovanie/32990/117974.pdf>
- YORK YMC2 Engineering Guide, Magnetic Bearing Centrifugal Liquid Chillers, Style A (735-1350 kW), R134a, 160.78-EG1.EN.CE/PED, 0 (1010), 2010 (from form code), c-o-k.ru (distributor library hosting the YORK PDF) <https://www.c-o-k.ru/library/instructions/york/holodilnoe-oborudovanie/32988/117970.pdf>
- Engineering Guide, YK - All Models, Centrifugal Liquid Chiller, Style G (879-10,500 kW), R134a, 160.75-EG1.EN.CE/PED, 0 (1210), 2010 (from form code), c-o-k.ru (distributor library hosting the YORK PDF) <https://www.c-o-k.ru/library/instructions/york/holodilnoe-oborudovanie/32990/117971.pdf>

## Tables

### Oil analysis limits, YORK K and H oil (new / marginal / unacceptable)

Kind specs. Scope: models YK*, YST*, YD*, CYK*, SCYK*, YK-EP*, YKCP*, YT*; YORK YK centrifugal. Source scope: YORK oil selection/limits; 50.40-O1 covers YK, YST, YD, CYK, SCYK, YK-EP, YKCP, YT. Status verified. Source P2-CHIL-YRK-028, p. 10 Table 5 (K), p. 11 Table 6 (H).

| Property | Oil | New | Marginal | Unacceptable |
|---|---|---|---|---|
| Viscosity at 40 C (cSt) | K | 30-35 | 25-29 and 36-40 | <25 or >40 |
| Viscosity at 40 C (cSt) | H | 61-68 | 50-60 and 69-75 | <50 or >75 |
| Acid number (mg KOH/g) | K | 0.1 | 0.3 | >0.5 |
| Acid number (mg KOH/g) | H | 0.1 | 0.3 | >0.5 |
| Water content (ppm) | K | <100 | 100-300 | >300 |
| Water content (ppm) | H | <100 | 100-300 | >300 |

Read twice with different prompts; values agree. Metals and ISO particle-count limits (Tables 4-8) not captured.

### OptiView shutdown classes on YK Style G: SAFETY shutdowns need a manual reset at the panel; CYCLING shutdowns restart automatically when the condition clears

Kind other. Scope: YORK YK centrifugal. models as printed: YK* Style G. Source scope: YK Style G (European/CE edition 035-19569-101, 2009); names should match US OptiView 160.54-O1 but the US manual's message section could not be read. Status verified. Source P2-CHIL-YRK-049, §6.6.2 / §6.6.3.

| Class | Common shutdown message (exact name as printed) |
|---|---|
| Safety | Evaporator – Low Pressure |
| Safety | Evaporator - Low pressure - Smart freeze |
| Safety | Evaporator – Transducer or Leaving Liquid Probe |
| Safety | Evaporator – Transducer or Temperature Sensor |
| Safety | Condenser – High Pressure Contacts Open |
| Safety | Condenser – High Pressure |
| Safety | Condenser – Pressure Transducer Out of Range |
| Safety | Auxiliary Safety – Contacts Closed |
| Safety | Discharge – High Temperature |
| Safety | Discharge – Low Temperature |
| Safety | Oil – High Temperature |
| Safety | Oil – Low Differential Pressure |
| Safety | Oil – High Differential Pressure |
| Safety | Oil – Pump Pressure Transducer Out of Range |
| Safety | Oil – Sump Pressure Transducer Out of Range |
| Safety | Oil – Differential Pressure Calibration |
| Safety | Oil – Variable Speed Pump – Pressure Setpoint Not Achieved |
| Safety | Control Panel – Power Failure |
| Safety | Motor or Starter – Current Imbalance |
| Safety | Thrust Bearing – Proximity Probe Clearance |
| Safety | Thrust Bearing – Proximity Probe Out of Range |
| Safety | Thrust Bearing - Limit Switch Open |
| Safety | Watchdog – Software Reboot |
| Safety | Surge protection - Excess surge |
| Cycling | Multi-unit Cycling – Contacts Open |
| Cycling | System Cycling – Contacts Open |
| Cycling | Oil – Low Temperature Differential |
| Cycling | Oil – Low Temperature |
| Cycling | Control Panel – Power Failure |
| Cycling | Leaving Chilled Liquid – Low Temperature |
| Cycling | Leaving Chilled Liquid – Flow Switch Open |
| Cycling | Condenser - Flow Switch Open |
| Cycling | Motor Controller – Contacts Open |
| Cycling | Motor Controller – Loss of Current |
| Cycling | Power Fault |
| Cycling | Control Panel – Schedule |
| Cycling | Proximity Probe – Low Supply Voltage |
| Cycling | Oil – Variable Speed Pump – Drive Contacts Open |

Lists read twice; 24 safety and 14 cycling common names agree. The manual gives NAMES ONLY (no meanings or trip values) and refers to the OptiView manual 160.54-O1 for details, which could not be read. 'Control Panel – Power Failure' appears in both lists (safety when restart is set to manual, cycling when auto - per the YVAM manual's wording; not stated in this YK document). The document also lists solid-state-starter (LCSSS) and VSD shutdown names, not reproduced here.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Oil heater control target: oil temp held 50 F above condenser saturation temp, clamped 110-160 F; backup thermostat 1HTR opens at 180 F | Condenser saturation + 50 F, min 110 F, max 160 F; 1HTR opens 180 F | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-002, p. 15 Oil heater operation |
| spec | Compressor discharge temperature: during normal operation does not exceed 220 F | <= 220 F (104 C) | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-003, p. 18 Operating inspections, daily item 6 |
| note | Slow rise in evaporator split (leaving chilled water minus evaporator refrigerant temp) points to tube fouling, water bypass, or refrigerant loss |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | secondary | P2-CHIL-YRK-006, p. 45 Cleaning evaporator and condenser tubes, Evaporator |
| spec | Lubrication timing: 50 s pre-lube before motor starts; oil pump keeps running 150 s after shutdown | pre-lube 50 s; post-lube 150 s | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-008, pp. 21-22 Compressor lubrication system / Oil pump |
| note | Prolonged shutdown in freezing weather: drain tower, condenser, pumps, evaporator heads (and VSD/SSS cooling loops); if freezing lasts more than a few days, recover refrigerant to containers to prevent O-ring joint leakage |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-016, p. 20 Prolonged shutdown |
| note | Symptom: abnormally high discharge pressure |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-017, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: abnormally low suction pressure |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-018, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: high evaporator pressure |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-019, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: no oil pressure when system start button pushed |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-020, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: unusually high oil pressure develops when oil pump runs |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-021, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: oil pump vibrates or is noisy |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-022, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: reduced oil pump capacity |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-023, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: oil pressure gradually decreases (noted by observation of daily log sheets) |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-024, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: oil pressure system ceases to return an oil/refrigerant sample |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-025, pp. 30-31 Table 3 Operation analysis chart |
| note | Symptom: oil pump fails to deliver oil pressure |  | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-026, pp. 30-31 Table 3 Operation analysis chart |
| spec | Compressor oil type: R-134a or R-513A with evaporator saturation <= 57.2 F (14 C): YORK K (or SK); 57.2-82.4 F: YORK H. R-1234ze/R-515B: J (<=36 F), H (36-65 F), AA (65-88 F) | R-134a/R-513A: K (<=57.2 F evap sat), H (57.2-82.4 F) | models YK*, YST*, YD*, CYK*, SCYK*, YK-EP*, YKCP*, YT*; YORK YK centrifugal. Source scope: YORK oil selection/limits; 50.40-O1 covers YK, YST, YD, CYK, SCYK, YK-EP, YKCP, YT | verified | P2-CHIL-YRK-027, p. 4 Table 1 |
| note | OptiView shows the monthly maintenance items as a quarterly maintenance warning |  | models YK*; YORK YK centrifugal. Source scope: 160.54-MR1 covers YK; styles not limited on the form | secondary | P2-CHIL-YRK-030, footnote 3 |
| spec | Minimum entering condenser water temp: Min ECWT = LCWT - condenser range + 17 F | LCWT - C RANGE + 17 F (C RANGE = condenser water temperature range at the given load) | YORK YK centrifugal. models as printed: YK* Style F. Source scope: YK Style F (MaxE), R-134a, OptiView; 2005 YORK document hosted by a third party; other YK styles not checked unless noted | verified | P2-CHIL-YRK-031, p. 11 Condenser water temperature control |
| setpoint | Oil heater on when oil temp is 4 F or more below target, off at 3 F above target (target = condenser saturation + 50 F, 110-160 F; 1HTR opens 180 F) | on at target -4 F, off at target +3 F | YORK YK centrifugal. models as printed: YK* Style F. Source scope: YK Style F (MaxE), R-134a, OptiView; 2005 YORK document hosted by a third party; other YK styles not checked unless noted | verified | P2-CHIL-YRK-032, p. 9 |
| spec | Nominal oil charge: H, J and P6-P9 compressors 20 gal; P1-P5 and Q7 compressors 10 gal of YORK K oil | 20 gal (H, J, P6-P9); 10 gal (P1-P5, Q7) | YORK YK centrifugal. models as printed: YK* Style F. Source scope: YK Style F (MaxE), R-134a, OptiView; 2005 YORK document hosted by a third party; other YK styles not checked unless noted | verified | P2-CHIL-YRK-035, p. 22 |
| spec | Discharge temperature should not exceed 220 F | <= 220 F | YORK YK centrifugal. models as printed: YK* Style F. Source scope: YK Style F (MaxE), R-134a, OptiView; 2005 YORK document hosted by a third party; other YK styles not checked unless noted | verified | P2-CHIL-YRK-038, p. 12 |
| spec | Anti-recycle: start-to-start timer of 30 min after compressor start | 30 min | YORK YK centrifugal. models as printed: YK* Style G; YK* Style F. Source scope: YK Style G (035-19569-101) and Style F (160.73-O2 p. 10: 'run for 30 minutes after the compressor starts'); Style H not checked | verified | P2-CHIL-YRK-050, §6.3.2 |
| spec | Leaving chilled water selectable 38-70 F (36 F with Smart Freeze enabled) | 3.3-21.1 C (2.2 C with Smart Freeze) = about 38-70 F (36 F) | models YMC2*; YORK YMC2. Source scope: YMC2 Style A (735-1350 kW, R-134a) per European engineering guide 160.78-EG1 (2010); US/current YMC2 documents not checked | verified | P2-CHIL-YRK-051, p. 14 Application Data, Water Circuits |
| spec | Tube water velocity 3.0-12 ft/s (condenser min 3.3 ft/s); variable primary flow evaporator min 1.6 ft/s at part load (standard tubes) | 0.91-3.66 m/s (1.0 m/s condenser min) = about 3.0-12.0 ft/s | models YMC2*; YORK YMC2. Source scope: YMC2 Style A (735-1350 kW, R-134a) per European engineering guide 160.78-EG1 (2010); US/current YMC2 documents not checked | verified | P2-CHIL-YRK-052, p. 14 Application Data, Water Circuits |
| spec | Water pressure drop limit: 2-pass 134 kPa (about 19.4 psi), 3-pass 201 kPa (about 29.2 psi) | 134 kPa (2-pass) / 201 kPa (3-pass) | models YMC2*; YORK YMC2. Source scope: YMC2 Style A (735-1350 kW, R-134a) per European engineering guide 160.78-EG1 (2010); US/current YMC2 documents not checked | verified | P2-CHIL-YRK-053, p. 14 Application Data, Water Circuits |
| spec | Water box design working pressure 10.3 barg (about 150 psig), tested at 15.5 barg | 10.3 barg = about 149 psig | models YMC2*; YORK YMC2. Source scope: YMC2 Style A (735-1350 kW, R-134a) per European engineering guide 160.78-EG1 (2010); US/current YMC2 documents not checked | verified | P2-CHIL-YRK-054, p. 11 Mechanical Specifications, Water Boxes |
| spec | Pre-rotation vanes modulate capacity from 100% down to about 15% of design (normal A/C applications) | 15-100% of design | YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked | verified | P2-CHIL-YRK-056, p. 21 Capacity control |
| spec | Minimum entering condenser water temp (full and part load): Min ECWT = LCHWT - condenser range + 2.8 C + 6.6 C x (%load/100)  [about +5 F + 11.9 F x load fraction] | LCHWT - C RANGE + 2.8 C + 6.6 C x %Load/100 | YORK YK centrifugal. models as printed: YK* Style G. Source scope: YK Style G per European engineering guide 160.75-EG1 CE (2010); US engineering guide and Style H not checked | secondary | P2-CHIL-YRK-057, p. 19 Condenser Water |
| spec | Leaving chilled water selectable 38-70 F (36 F with Smart Freeze); variable primary flow: evaporator tube velocity min 0.5 m/s (1.6 ft/s) at part load, standard tubes | 3.3-21.1 C (2.2 C Smart Freeze) = about 38-70 F (36 F) | YORK YK centrifugal. models as printed: YK* Style G. Source scope: YK Style G per European engineering guide 160.75-EG1 CE (2010); US engineering guide and Style H not checked | verified | P2-CHIL-YRK-058, p. 14 Water Circuits |

## Checklist items added

### York: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Oil heater: if it was de-energized during shutdown, energize it 12 h before starting the compressor (or drain and recharge with new oil)** (verified; P2-CHIL-YRK-001). Value: 12 hours. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 15 Oil heaters.
- [ ] **Condenser approach (leaving condenser water to saturated condensing) must not exceed the new-unit value by more than 4 F** (verified; P2-CHIL-YRK-004). Value: new-unit approach + 4 F max. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 18 Operating inspections, daily item 8.
- [ ] **Motor megger: test with starter at ambient temperature after 24 h idle standby; judge readings on the manual's Figure 12 graph** (verified; P2-CHIL-YRK-014). Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 32 Motor megging.
- [ ] **Vent air from waterboxes before starting the water pumps (else pass baffle damage)** (verified; P2-CHIL-YRK-015). Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 16 Start-up.
- [ ] **Check and trim refrigerant charge only with the system shut down, 4 h or more after compressor and water pumps stop; read the evaporator sight glass and record the level** (verified; P2-CHIL-YRK-033). Value: >= 4 h after shutdown. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style F. Source scope: YK Style F (MaxE), R-134a, OptiView; 2005 YORK document hosted by a third party; other YK styles not checked unless noted Source: p. 28; sight glass p. 19.
- [ ] **Charging R-134a: admit vapor only until evaporator pressure is above 8.54 psig (water freezing point at sea level), then liquid** (verified; P2-CHIL-YRK-034). Value: 8.54 psig (sea level). Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style F. Source scope: YK Style F (MaxE), R-134a, OptiView; 2005 YORK document hosted by a third party; other YK styles not checked unless noted Source: p. 28.
- [ ] **Repeated shutdowns on high oil temperature (HOT) or low oil pressure (OP): change the oil filter element and inspect it for aluminum particles (call JCI Service if they keep accumulating)** (verified; P2-CHIL-YRK-055). Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 37 Compressor maintenance.

### York: manufacturer maintenance (modes: comprehensive)

- [ ] **Clean condenser tubes (yearly recommendation) when condenser approach is 5-6 F above the new-unit value; evaporator tubes usually do not need cleaning** (verified; P2-CHIL-YRK-005). Value: 5-6 F above new-unit approach. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 45 Evaporator and condenser.
- [ ] **Change oil filter when the oil pump VSD frequency rises to 55 Hz to hold target oil pressure (gradual oil pressure drop on daily logs)** (verified; P2-CHIL-YRK-007). Value: 55 Hz. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 38 Compressor; p. 30 Table 3 item 8.
- [ ] **Change oil return (eductor) dehydrator / filter-drier semi-annually, or sooner if oil return stops** (verified; P2-CHIL-YRK-009). Value: 6 months. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 45 Oil return system; p. 28.
- [ ] **Leak test the unit monthly; repair leaks immediately** (verified; P2-CHIL-YRK-010). Value: monthly. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 45 Leak testing.
- [ ] **Weekly: check the refrigerant charge (refers to Form 50.40-O3)** (verified; P2-CHIL-YRK-011). Value: weekly. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 18-19 Weekly inspections.
- [ ] **Monthly: verify operation, setting and calibration of safety controls** (verified; P2-CHIL-YRK-012). Value: monthly. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: p. 19 Monthly inspections item 5.
- [ ] **Annual: oil analysis, oil change per 50.40-O1, replace oil filters and eductor filter-driers, clean strainers, inspect/clean tubes, megger and lubricate motor, vibration test, check low-speed shaft thrust end-play, refrigerant analysis; eddy current tube test every 2-5 years** (secondary; P2-CHIL-YRK-013). Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style H. Source scope: YK Mod H (Style H), R-134a / R-513A / R-1234ze, OptiView; document covers YK Style H only; other YK styles not checked Source: pp. 19, 46-48 (annual list, Table 5).
- [ ] **Oil: complete oil analysis annually; change oil when any parameter is outside the limits (no fixed change interval)** (verified; P2-CHIL-YRK-029). Value: annual analysis. Controller: OptiView. Applies to: YORK YK centrifugal. Source scope: YORK oil selection/limits; 50.40-O1 covers YK, YST, YD, CYK, SCYK, YK-EP, YKCP, YT Source: oil change interval section.
- [ ] **Motor bearing regrease (greased-bearing motors): 1.5 cu in Texaco Premium RB at 1000 operating-hour intervals; frame-based intervals in Table 4** (secondary; P2-CHIL-YRK-036). Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style F. Source scope: YK Style F (MaxE), R-134a, OptiView; 2005 YORK document hosted by a third party; other YK styles not checked unless noted Source: pp. 34-35 Table 4.
- [ ] **Leak test: pressurize dry system with 50-100 psig and leak check; meg motor windings annually** (verified; P2-CHIL-YRK-037). Value: 50-100 psig test pressure. Controller: OptiView. Applies to: YORK YK centrifugal. models as printed: YK* Style F. Source scope: YK Style F (MaxE), R-134a, OptiView; 2005 YORK document hosted by a third party; other YK styles not checked unless noted Source: p. 32, p. 34.

