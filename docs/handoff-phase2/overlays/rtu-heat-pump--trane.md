# Trane add-on: Packaged rooftop heat pump

Overlay `rtu-heat-pump--trane` v1.0.0, extends `rtu-heat-pump@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Trane add-on for Packaged rooftop heat pump: 3 entries read in Trane documents (3 verified). Known issues apply only to the models named in their scope.

**Matches make:** Trane (also: Trane Technologies, Trane Commercial).

**Controllers with entries:** ReliaTel (remote sensors BAYSENS016*/077*); Symbio 700; ReliaTel RTRM J6-7 + J6-8.

**Scope:** Families the research looked at for Trane: Precedent (3-10 T; large 12.5-25 T); Voyager II / Voyager 3 (12.5-25 T); Odyssey split (6-25 T); Foundation (3-25 T); Residential split heat pumps 4TWR4 / 4TWR5 / 4TWA4 (3 ph); Trane Link / ComfortLink II variable speed; Residential gas furnaces. Each entry carries its own model scope; an entry applies only to the models its source covers. American Standard is a separate overlay; shared Trane / American Standard documents are listed in both where the research read them for both.

## Coverage

- **sourced:** This overlay: 3 items from 3 document(s): 1 fault / alarm codes, 1 tables, 1 setpoints, specs, parameters and notes.
- **sourced:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Commercial RTU (Precedent/Voyager II/Odyssey ReliaTel): IGN flash codes 1-6 with checks, electromechanical board codes, RTRM/RTOM/RTVM/RTAM/RTEM LEDs, RTRM J6 outputs and voltages, HPC/DTL settings and trip/lockout logic, LPC logic, FOS/COF, compressor proving (coil 5-12 ohm, RTRM current switch test), zone sensor temp/setpoint/mode tables, ReliaTel 'all sensors' resistance table -20..100 F, RTEM economizer/DCV checks, PZS comm check. Symbio 700: staged gas IGN 1-10 flash codes, flame current 4.5/1.2 uA, VB1285 modulating gas codes, Odyssey demand defrost, supply fan ERM fault, 3 service alerts (known issues with firmware/serial scope). High-altitude kit FIAHALT001-003 with orifice table (secondary). Residential: 4TWR4/4TWR5/4TWA4 demand defrost board codes, quick specs, thermistor table, HP charging rules; Trane Link VS drive codes; ComfortLink II defrost enable + LEDs; coil sensor relocation kit (ice banding). Furnaces: UD2/DD2 pressures and LED codes (LED colour unclear, secondary), S9X/S9V2 pressures, orifices, altitude kits, 4%/1,000 ft derate (conflicting phrasings).
- **sourced:** Heat pump airflow research: Nothing per-ton. 5TEM4: HP heating uses the same high-stage airflow as cooling (no separate heating airflow); first stage ~75% of full stage.
- **unverified:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included.
- **missing:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): ReliaTel heat pump demand defrost parameters for Precedent/Voyager HP (in RT-SVD03N p.141 and RT-SVX23R p.42+, beyond readable text); ReliaTel IGN ignition timings and flame current; RTRM 'Failure and Protection Conditions' / error code list (RT-SVD03N pp.79-82); ReliaTel economizer changeover defaults; Voyager 3 and Foundation (small) specifics; Symbio 700 full alarm list; LPC setpoints (Trane says look up by serial); S9V2/S9X2/S8X2 7-segment E-code table (pairing unreadable); RTU igniter resistance; commercial RTU high-altitude derate %; Odyssey air handler items; manifold/flame current for ReliaTel units; split AC (4TTR) known issues; RTU service bulletins with serial ranges beyond the three Symbio alerts.
- **missing:** Heat pump airflow research: No Trane CFM/ton (cooling or HP heating) in the two current air handler IOMs read.
- **blocked:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Fetch tool truncates large Trane PDFs at roughly 90-100k characters (about pp. 23-45 depending on tables): RT-SVD03N-EN (https://support.trane.com/hc/en-us/article_attachments/28249817280525 and .../27650142151437) readable only to p. 43; RT-SVX23R-EN to p. 38; S9V2-SVX001-1B to p. 23; FNR-SVX001A to p. 32; FNR-SVX002A (S9X1/S9X2/S9B1, Feb 2026) to p. 32 (no gas/codes). Support articles 43569569498509 (Staged Gas Heat Troubleshooting, Precedent/Foundation electromechanical) and 12588925977101 (Precedent Symbio 700 IGN diagnostics) returned client_error. Foundation Medium Main Board error code article (40468312560397) loaded without its table. Web search budget for the session ran out late in the run, so no further documents could be located.

Documents read:
- Precedent Heat Pump Packaged Rooftop Air Conditioners 3-10 Tons 60 Hz IOM, RT-SVX23R-EN, Sept 2022, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/commercial-hvac/Literature/Installation%20Operation%20and%20Maintenance/RT-SVX23R-EN_09222022.pdf>
- Odyssey Symbio 700 Demand Defrost, Trane support KB article 360055393311, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/360055393311-Odyssey-Symbio-700-Demand-Defrost>
- ReliaTel RTRM LED2 Diagnostic Testing, Trane support KB article 9048856786061, undated, support.trane.com <https://support.trane.com/hc/en-us/articles/9048856786061-ReliaTel-RTRM-LED2-Diagnostic-Testing>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| Heat + Cool pulsing | HEAT FAIL + COOL FAIL together (J6-7 and J6-8 both pulsing): causes: One of the listed conditions | Coil temperature sensor open or shorted (heat pump only) / Heat pump failed to defrost properly / Outdoor air sensor open or shorted (RTRM v4.0 or later) / Dehumidification module (RTOM) disconnected/not communicating / Emergency stop input open (no 2-flash diagnostic) / Factory phase monitor reporting a fault (no 2-flash diagnostic) / Entering evaporator temp sensor failure (modulating reheat) / RTDM communication failure (modulating reheat) / Supply air temp invalid on certain SZVAV/MZVAV/CV configs or with supply air tempering / Heat pump compressors won't run: emergency heat mode; compressor disable or CC1/CC2 lockout in heating shows COOL FAIL (pulsing), not HEAT FAIL / No diagnostic but compressors won't run: frostat trip (RTRM v8.0+ show it), compressor disable input open, economizing with OA damper below 100%, heat/off mode, BAS demand limit | ReliaTel RTRM J6-7 + J6-8 | models PRECEDENT, VOYAGER; ReliaTel light commercial RTUs. models as printed: Odyssey with ReliaTel (incl. heat pumps). Source scope: Trane article 'ReliaTel RTRM LED2 Diagnostic Testing'. | verified | P2-TRAN-TRN-043, sections 'HEAT FAIL and COOL FAIL at the Same Time', 'Heat Pump - Compressors Will Not Run', 'Compressor Will Not Run - No Diagnostics' |

## Tables

### ReliaTel sensor temperature vs nominal resistance (all sensors)

Kind sensor_resistance. Scope: Precedent heat pump 3-10 ton. models as printed: WHC/DHC036H-120H (Precedent heat pump); WSC036H-WSC120H. Source scope: RT-SVX23R-EN (Precedent heat pump 3-10 T) states the table applies to 'all sensors'; Trane IOMs for other ReliaTel units not checked for this table.. Status verified. Source P2-TRAN-TRN-020, p. 37, Table 6.

| Temp (F) | Nominal resistance (kohm) |
|---|---|
| -20 | 170.1 |
| -15 | 143.5 |
| -10 | 121.4 |
| -5 | 103.0 |
| 0 | 87.56 |
| 5 | 74.65 |
| 10 | 63.8 |
| 15 | 54.66 |
| 20 | 46.94 |
| 25 | 40.4 |
| 30 | 34.85 |
| 35 | 30.18 |
| 40 | 26.22 |
| 45 | 22.85 |
| 50 | 19.96 |
| 55 | 17.47 |
| 60 | 15.33 |
| 65 | 13.49 |
| 70 | 11.89 |
| 75 | 10.5 |
| 80 | 9.297 |
| 85 | 8.247 |
| 90 | 7.33 |
| 95 | 6.528 |
| 100 | 5.824 |

Full table read once; 12 rows re-read with different prompt, all matched. Useful for outdoor air, supply/discharge, coil and space sensors on ReliaTel, -20 to 100 F.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Symbio 700 demand defrost logic (Odyssey) | Terminate OCT > OAT + 47 F, limited 57-72 F; fallback 5 min every 30 min | Odyssey split heat pump. models as printed: Odyssey heat pump with Symbio 700. Source scope: Trane article 'Odyssey Symbio 700 Demand Defrost'. Independent-circuit Odyssey HPs with two coil sensors defrost each circuit on its own sensor. Not checked for Precedent/Voyager HP. | verified | P2-TRAN-TRN-025, whole article |

