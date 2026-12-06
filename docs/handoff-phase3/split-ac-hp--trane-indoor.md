# Trane add-on (indoor unit): Split system air handler / fan coil

Overlay `split-ac-hp--trane-indoor` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Trane entries about the indoor unit of a split system (air handler, fan coil or system control), moved out of split-ac-hp--trane in phase 3 with their text, scope and sources unchanged. Applies when the indoor unit's make is Trane.

**Matches make:** Trane (also: Trane Technologies, Trane Commercial).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from indoor.make; model from indoor.model.

**Scope:** Families the research looked at for Trane: Precedent (3-10 T; large 12.5-25 T); Voyager II / Voyager 3 (12.5-25 T); Odyssey split (6-25 T); Foundation (3-25 T); Residential split heat pumps 4TWR4 / 4TWR5 / 4TWA4 (3 ph); Trane Link / ComfortLink II variable speed; Residential gas furnaces. Each entry carries its own model scope; an entry applies only to the models its source covers. American Standard is a separate overlay; shared Trane / American Standard documents are listed in both where the research read them for both. Phase 3: indoor unit entries only.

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

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| note | 5TEM4: heat pump heating uses the same high-stage speed tap as cooling; first-stage airflow ~75% of full stage; check airflow and temperature drop across the coil at setup | First-stage approx. 75% of full-stage | models 5TEM4*; 5TEM4 convertible air handler. Source scope: Trane 5TEM4 air handlers (AHR-SVX003B-EN). No CFM/ton given. | verified | P2-O2-O2-017, pp. 16-17, 24 |

