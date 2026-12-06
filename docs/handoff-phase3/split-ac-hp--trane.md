# Trane add-on (outdoor unit): Split system air conditioner / heat pump

Overlay `split-ac-hp--trane` v2.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Trane add-on for Split system air conditioner / heat pump: 8 entries read in Trane documents (8 verified). Known issues apply only to the models named in their scope. Phase 3: applies when the outdoor unit's make is Trane; entries scoped by model are compared with the outdoor unit's model.

**Matches make:** Trane (also: Trane Technologies, Trane Commercial).

**Unit:** Outdoor unit (component `outdoor`). Make from outdoor.make; model from outdoor.model; controller from outdoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from outdoor.make; model from outdoor.model.

**Controllers with entries:** Demand defrost control (D161244G01 PSC fan / D161246G02 ECM fan); Demand defrost control; Demand defrost control D161244G01 / D161246G02; Integrated variable speed control board (AOC/MOC drive); Integrated Variable Speed Control (IVSC) board; Defrost coil sensor (CBS).

**Scope:** Families the research looked at for Trane: Precedent (3-10 T; large 12.5-25 T); Voyager II / Voyager 3 (12.5-25 T); Odyssey split (6-25 T); Foundation (3-25 T); Residential split heat pumps 4TWR4 / 4TWR5 / 4TWA4 (3 ph); Trane Link / ComfortLink II variable speed; Residential gas furnaces. Each entry carries its own model scope; an entry applies only to the models its source covers. American Standard is a separate overlay; shared Trane / American Standard documents are listed in both where the research read them for both. Phase 3: this file holds the outdoor unit (condenser / heat pump) entries; indoor unit entries are in split-ac-hp--trane-indoor and gas furnace entries (from furnace-gas--trane) are in split-ac-hp--trane-furnace.

## Coverage

- **sourced:** This overlay: 8 items from 5 document(s): 2 fault / alarm codes, 3 tables, 1 known issues, 1 manufacturer checks, 1 setpoints, specs, parameters and notes.
- **sourced:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Commercial RTU (Precedent/Voyager II/Odyssey ReliaTel): IGN flash codes 1-6 with checks, electromechanical board codes, RTRM/RTOM/RTVM/RTAM/RTEM LEDs, RTRM J6 outputs and voltages, HPC/DTL settings and trip/lockout logic, LPC logic, FOS/COF, compressor proving (coil 5-12 ohm, RTRM current switch test), zone sensor temp/setpoint/mode tables, ReliaTel 'all sensors' resistance table -20..100 F, RTEM economizer/DCV checks, PZS comm check. Symbio 700: staged gas IGN 1-10 flash codes, flame current 4.5/1.2 uA, VB1285 modulating gas codes, Odyssey demand defrost, supply fan ERM fault, 3 service alerts (known issues with firmware/serial scope). High-altitude kit FIAHALT001-003 with orifice table (secondary). Residential: 4TWR4/4TWR5/4TWA4 demand defrost board codes, quick specs, thermistor table, HP charging rules; Trane Link VS drive codes; ComfortLink II defrost enable + LEDs; coil sensor relocation kit (ice banding). Furnaces: UD2/DD2 pressures and LED codes (LED colour unclear, secondary), S9X/S9V2 pressures, orifices, altitude kits, 4%/1,000 ft derate (conflicting phrasings).
- **sourced:** Heat pump airflow research: Nothing per-ton. 5TEM4: HP heating uses the same high-stage airflow as cooling (no separate heating airflow); first stage ~75% of full stage.
- **unverified:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included.
- **missing:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): ReliaTel heat pump demand defrost parameters for Precedent/Voyager HP (in RT-SVD03N p.141 and RT-SVX23R p.42+, beyond readable text); ReliaTel IGN ignition timings and flame current; RTRM 'Failure and Protection Conditions' / error code list (RT-SVD03N pp.79-82); ReliaTel economizer changeover defaults; Voyager 3 and Foundation (small) specifics; Symbio 700 full alarm list; LPC setpoints (Trane says look up by serial); S9V2/S9X2/S8X2 7-segment E-code table (pairing unreadable); RTU igniter resistance; commercial RTU high-altitude derate %; Odyssey air handler items; manifold/flame current for ReliaTel units; split AC (4TTR) known issues; RTU service bulletins with serial ranges beyond the three Symbio alerts.
- **missing:** Heat pump airflow research: No Trane CFM/ton (cooling or HP heating) in the two current air handler IOMs read.
- **blocked:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Fetch tool truncates large Trane PDFs at roughly 90-100k characters (about pp. 23-45 depending on tables): RT-SVD03N-EN (https://support.trane.com/hc/en-us/article_attachments/28249817280525 and .../27650142151437) readable only to p. 43; RT-SVX23R-EN to p. 38; S9V2-SVX001-1B to p. 23; FNR-SVX001A to p. 32; FNR-SVX002A (S9X1/S9X2/S9B1, Feb 2026) to p. 32 (no gas/codes). Support articles 43569569498509 (Staged Gas Heat Troubleshooting, Precedent/Foundation electromechanical) and 12588925977101 (Precedent Symbio 700 IGN diagnostics) returned client_error. Foundation Medium Main Board error code article (40468312560397) loaded without its table. Web search budget for the session ran out late in the run, so no further documents could be located.

Documents read:
- Installation and Operation Manual, Heat Pumps (4TWR5), 18-BC76D1-11G-EN, 2023-10-25, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-BC76D1-11G-EN_10252023.pdf>
- TRANE Link Variable Speed Heat Pumps and Air Conditioners Installer's Guide, 18-BC111D1-1A-EN, Apr 2023, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-BC111D1-1A-EN_03282023.pdf>
- Variable Speed ComfortLink II Heat Pumps and Air Conditioners Installer's Guide, 18-BC89D1-1M-EN, 2023-07-19, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-BC89D1-1M-EN_07202023.pdf>
- Defrost Coil Sensor Kit Installer's Guide (KIT19795), 18-HH40D1-1A-EN, 2022-03-28, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-HH40D1-1A-EN_03282022.pdf>
- Convertible Air Handlers - Installation, Operation, and Maintenance (5TEM4), AHR-SVX003B-EN, B, November 2025, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation%20Operation%20and%20Maintenance/AHR-SVX003B-EN_11052025.pdf>

## Known issues (only on the models named)

### Ice banding or short defrost: relocate coil sensor to coldest circuit (KIT19795, 3/8 in. clip)

- **Applies to:** 18-HH40D1-1A-EN Defrost Coil Sensor Kit KIT19795, 'used on all HP models except Side Discharge models'. Known on the models listed in the source; not documented for other Trane models in the documents read.
- **What:** Normal variation in feeding of outdoor refrigerant circuits can show as frost banding / short defrost Read twice. Models as printed: Trane, American Standard and RunTru/Tyler (Ameristar) heat pumps - all except side-discharge models.
- **Checks:** 1) First verify refrigerant charge, indoor airflow and air circulation around outdoor unit 2) Measure inlet temperature of each outdoor circuit; move CBS to the coldest circuit with the 3/8 in. clip 3) Run heating and watch each circuit; if banding/short defrost persists, move to another circuit and repeat 4) Side discharge models: contact distributor
- **Status:** verified. **Source:** P2-TRAN-TRN-050, whole document

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| 1-6, 9 flash | Demand defrost control LED fault codes: see table | Sensor faults (1/2 flash): ohm sensor vs thermistor table TRN-029 / 3 flash overlays other codes whenever LPCO is open; clears when LPCO closes | Demand defrost control | Trane heat pumps with demand defrost board CNT08177 (D161244G01, PSC fan) / CNT08176 (D161246G02, ECM fan). models as printed: 4TWA4036-060A3000A (230V 3ph); 4TWA4036-060A4000A (460V 3ph); 4TWR5018N-4TWR5060N; 4TWR4017N-4TWR4060N. Source scope: Same defrost board, quick specs, LED codes and thermistor table appear in 18-BC76D1-11G (4TWR5), 18-BC95D1-5F (4TWR4) and 18-BC97D1-1E (4TWA4 3-phase). Other Trane/American Standard heat pumps not checked. | verified | P2-TRAN-TRN-030, pp. 18-19, Table 3 |
| | table: 1 / Ambient temp sensor out of range (open/shorted) / Defrost every 60 min runtime, terminates on coil temp; 2 / Coil temp sensor out of range (open/shorted) / 15 min forced defrost every 60 min runtime; 3 / Low pressure switch open / Clears when LPCO closes; 4 / Hard lockout (after 9th LPCO trip) / Clear only by low-voltage power cycle; 5 / Soft lockout / Clears when soft lockout period expires; 6 / Defrost cycles too close together / 10 adaptive timed heating cycles, then back to demand defrost; 9 / Low ambient soft lockout / See notes - source inconsistent | | | | | |
| Alarm LED flash count (2 s delay, repeats) | Trane Link VS drive diagnostic alarm flash codes and board LEDs: see table | Defrost faults are announced at the UX360 thermostat / Diagnostic Mobile App (no defrost LED table) / Charging: subcooling only method 55-120 F OD with indoor 70-80 F, using 'Charging Mode-Cooling' test mode; below 55 F weigh in (0.6 oz/ft beyond 10 ft) in heating, run 20 min, confirm >=10 F subcooling | Integrated variable speed control board (AOC/MOC drive) | Trane Link variable speed (TWV7/TTV7). models as printed: 4TWV7X24-60A1000A (heat pump); 4TTV7X24-60A1000A (AC). Source scope: 18-BC111D1-1A-EN (Apr 2023) covers listed Trane Link models only. | verified | P2-TRAN-TRN-044, pp. 19-21, Tables 26-27 |
| | table: Alarm keeps flashing / MOC fault or HPS fault; 1 / Inrush/PLC; 2 / Compressor output short circuit; 3 / Compressor output open circuit; 4 / Compressor output circuit; 5 / Fan output short circuit; 6 / Fan output open circuit; 7 / Fan output failure; AOC COMM amber slow / Device count (1 flash per device); AOC COMM amber fast (5/s) / Loss of communication; MOC green Status / Constant on = normal; MOC red Alarm / Constant on = alarm active; MOC yellow Communication / Blinks when sending data to AOC | | | | | |

## Tables

### Defrost control thermistor (coil and ambient sensor) resistance / volts vs temp

Kind sensor_resistance. Scope: Trane heat pumps with demand defrost board CNT08177 (D161244G01, PSC fan) / CNT08176 (D161246G02, ECM fan). models as printed: 4TWA4036-060A3000A (230V 3ph); 4TWA4036-060A4000A (460V 3ph); 4TWR5018N-4TWR5060N; 4TWR4017N-4TWR4060N. Source scope: Same defrost board, quick specs, LED codes and thermistor table appear in 18-BC76D1-11G (4TWR5), 18-BC95D1-5F (4TWR4) and 18-BC97D1-1E (4TWA4 3-phase). Other Trane/American Standard heat pumps not checked.. Status verified. Source P2-TRAN-TRN-029, p. 18, Table 1.

| Temp (F) | Resistance (ohm) | Volts DC |
|---|---|---|
| -15 | 135976 | 2.5 |
| -10 | 115112 | 2.4 |
| -5 | 97745 | 2.29 |
| 0 | 83247 | 2.17 |
| 5 | 71108 | 2.05 |
| 10 | 60916 | 1.93 |
| 15 | 52333 | 1.81 |
| 20 | 45076 | 1.69 |
| 25 | 38927 | 1.56 |
| 30 | 33703 | 1.45 |
| 35 | 29253 | 1.33 |
| 40 | 25452 | 1.22 |
| 45 | 22198 | 1.12 |
| 50 | 19405 | 1.02 |
| 55 | 17002 | 0.93 |
| 60 | 14930 | 0.85 |
| 65 | 13138 | 0.77 |
| 70 | 11586 | 0.7 |
| 75 | 10238 | 0.63 |
| 80 | 9065 | 0.57 |
| 85 | 8043 | 0.52 |
| 90 | 7150 | 0.47 |
| 95 | 6368 | 0.42 |
| 100 | 5682 | 0.38 |
| 105 | 5079 | 0.35 |
| 110 | 4548 | 0.31 |
| 115 | 4079 | 0.28 |
| 120 | 3665 | 0.26 |
| 125 | 3298 | 0.23 |
| 130 | 2972 | 0.21 |
| 135 | 2683 | 0.19 |

Full table read once as CSV; 12 rows re-read with different prompt, all matched. Spot values (termination 47/70 F, lockout -12/-3 F, LED names, thermistor -15/0/30/50/70/100/135 F) matched in 4TWR4 (TRN-S28) and 4TWA4 (TRN-S29) guides.

### Demand defrost quick specs

Kind setpoints. Scope: Trane heat pumps with demand defrost board CNT08177 (D161244G01, PSC fan) / CNT08176 (D161246G02, ECM fan). models as printed: 4TWA4036-060A3000A (230V 3ph); 4TWA4036-060A4000A (460V 3ph); 4TWR5018N-4TWR5060N; 4TWR4017N-4TWR4060N. Source scope: Same defrost board, quick specs, LED codes and thermistor table appear in 18-BC76D1-11G (4TWR5), 18-BC95D1-5F (4TWR4) and 18-BC97D1-1E (4TWA4 3-phase). Other Trane/American Standard heat pumps not checked.. Status verified. Source P2-TRAN-TRN-031, p. 17, Table 2; Section 11.3.

| Parameter | Value |
|---|---|
| Defrost enabled (Y on) coil temp | <=52 F |
| Defrost permit (Y on) coil temp | 32 F |
| Min defrost time | 1 min |
| Target defrost time | 4 min |
| Max time override | 15 min |
| Terminate coil temp (factory) | 47 F |
| Hi terminate (cut jumper 2) | 70 F |
| SOV switch-over delay after termination | 12 s |
| Defeat switch-over delay (cut jumper 1) | 0 s |
| Low ambient HP lockout | -12 F |
| Low ambient HP resume | -3 F |
| LPCO input to control | Yes |
| LPCO bypass in/out of defrost | 3 min |

Read once in full; lockout/resume re-read and matched. Column headings were lost in extraction but both columns (PSC and ECM boards) carry identical values. Section 16 also says shorting TEST_COMMON 'speeds up all defrost' - wording differs from 11.3. Spot values (termination 47/70 F, lockout -12/-3 F, LED names, thermistor -15/0/30/50/70/100/135 F) matched in 4TWR4 (TRN-S28) and 4TWA4 (TRN-S29) guides. Value as printed: Enabled coil <=52 F (Y on); permit coil 32 F; min defrost 1 min; target 4 min; max override 15 min; terminate 47 F (factory), 70 F with jumper 2 cut; SOV switch-over delay after termination 12 s (0 with jumper 1 cut); low ambient lockout -12 F, resume -3 F; LPCO bypass in/out of defrost 3 min.

### ComfortLink II VS defrost enable conditions and IVSC board LEDs

Kind setpoints. Scope: Trane ComfortLink II variable speed (TWV0/TTV0). models as printed: 4TWV0024-0060A1000C (heat pump); 4TTV0024-0061 (AC). Source scope: 18-BC89D1-1M-EN (Jul 2023), Trane ComfortLink II VS models listed. STATUS LED not lit in Link mode.. Status verified. Source P2-TRAN-TRN-048, Defrost Control (Heat Pump only); IVSC LED table.

| LED | Rate | Meaning |
|---|---|---|
| STATUS green (CLII mode) | Slow (1/s) | Standby/idle |
| STATUS green | Medium (2/s) | Call for capacity |
| STATUS green | Fast (5/s) | Power-up delay |
| STATUS green | Solid on | Test mode |
| STATUS green | 1 flash every 4 s | Hard lockout |
| COMM amber | Slow (1 per device) | Device count |
| COMM amber | Fast (5/s) | Loss of communication |

Read twice, consistent. Termination temperatures shown only as a graph (not extracted). Value as printed: Enable ODS-B <=52 F, CBS <=35 F, 2 min demand; forced defrost max 15 min.

## Checklist items added

### Trane: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Charge by subcooling in cooling only above 55 F OD; below 55 F weigh in charge in heating and confirm at least 10 F subcooling; run 20 min first** (verified; P2-TRAN-TRN-032). Value: 55 F OD threshold; >=10 F subcooling in heating after weigh-in; 20 min stabilization. Steps: 1) Target = design subcooling from nameplate/Service Facts, corrected with line length and lift charts. 2) Operate at least 20 min before readings and after each charge change. 3) Below 55 F: return in spring/summer to verify in cooling. Applies to: Trane 4TWR5 heat pump. models as printed: 4TWR5018N-4TWR5060N. Source scope: Trane 4TWR5 installer guide; phase 1 already has the A4AC5 equivalent (55 F, 20 min, nameplate subcooling) - new here is the heating-mode 10 F subcooling confirmation for heat pumps. Source: Section 14, pp. 12-16.

