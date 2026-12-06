# Lennox furnace add-on: Split system with a gas furnace indoor unit

Overlay `split-ac-hp--lennox-furnace` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

The phase 2 Lennox gas furnace entries (furnace-gas--lennox 1.0.0), placed on the indoor unit of a split system. Applies when the indoor unit's make is Lennox and its type is a gas furnace (or not yet entered). Entry text, models, values and sources are those of furnace-gas--lennox; only the asset keys are renamed to the indoor unit's keys.

**Matches make:** Lennox (also: Lennox International, Lennox Commercial).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Applies only when:** indoor.type is empty or furnace_gas (a tech can still add it by hand).

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** SL280UHNV integrated control (7-segment); Ignition control 107163-01.

**Scope:** Families the research looked at for Lennox: Energence / Strategos rooftop (Prodigy 2.0 M3); LGH 3-6 ton rooftop; LGH 7.5-12.5 ton rooftop; EL296 gas furnaces; SL280UHNV communicating furnace; ML180 gas furnaces; G61MP (legacy, 2003-2004 literature). Each entry carries its own model scope; an entry applies only to the models its source covers. Allied, Armstrong Air, Ducane and AirEase are not matched automatically (own model numbers). Phase 3: same entries as furnace-gas--lennox, read against the split system's indoor unit.

## Coverage

- **sourced:** This overlay: 67 items from 8 document(s): 49 fault / alarm codes, 7 tables, 3 manufacturer checks, 8 setpoints, specs, parameters and notes.
- **sourced:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU: Prodigy 2.0 M3 alarm codes 1, 4, 5, 6, 8, 192, 193; M3 RT16/RT6/RT17 and A2 room sensor resistance tables; CO2/static sensor voltage scales; economizer checkout (P262 2/10 VDC, enthalpy 4-20 mA, PT5 limit); M3 parameters 98, 108, 110, 159; LGH 3-6 and 7.5-12.5 ton high altitude manifold tables (2001-4500 ft) and the Lennox rule above 4500 ft (2% per 1000 ft above sea level); LGH 7.5-12.5 ton high pressure switch settings by coil type, burner control and scroll vacuum protector notes. Split: ELXP 6-10 ton and EL16KP1 defrost LED tables, defrost settings, pressure switches; XP16 ambient/coil sensor table (secondary, gaps). Furnace: igniter resistance for 8 Lennox lines (39-70 ohm on current EL296, SL280UHNV, ML180; 10.9-19.7 on 2004 G61MP); flame signal tables by line; SL280UHNV 7-segment codes E200-E295; ML180UHE LED codes for control 107163-01; ML180UHE/ML180UHV altitude manifold tables and pressure switch kits; EL296UHE pressure switch set points at 4501-7500 ft.
- **unverified:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included as unverified.
- **missing:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): M3 alarm codes 9 and up (table truncated); M2 and CORE/M4 (Enlight, Xion, Model L) alarm tables; RTU ignition control flash codes; RTU low pressure/freezestat/low ambient settings and charging tables; Raider, Landmark, Strategos-specific data; heat pump RTU (rtu-heat-pump) defrost data beyond the shared M3 controller items; split-system known issues/service bulletins (none found); SL297, ML296, EL180 (EL180 is in phase 1) codes; SL280/EL296 high altitude kit numbers; igniter part numbers (no Lennox service document read here prints one); Allied/Armstrong/Ducane/AirEase documents.
- **blocked:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text truncation (not a site block): https://www.lennox.com/dA/526b549aa6/507242-07f.pdf (stops about p. 38 of 151); https://www.lennox.com/dA/2b19b90e67/1069914%7E507241-07b.pdf (stops in Table 15 at code 8); https://www.lennox.com/dA/938bc0aefe/508676-01e.pdf and https://www.lennox.com/dA/a685dd6f45/508685-01g.pdf (CORE alarm sections not reached); https://lennox-commercial-prod.dotcms.cloud/dA/7ce34e7d10/file/1069939~1008f.pdf (stops p. 35). Site refusals: manualslib.com (IP blocked), manualshive.com (bot check). Web search budget exhausted before heat pump RTU and Raider searches.

Documents read:
- EL296UHE Series Units, Unit Information, Corp 1246-L10, revised 08/2023, 08/2023, lennox.com <https://www.lennox.com/dA/c39fdebb9d/1246k.pdf>
- EL296DFE Series Units, Unit Information, Corp 1247-L10, revised 08/2023, 08/2023, lennox.com <https://www.lennox.com/dA/f608317319/1247k.pdf>
- EL296DFV(X) Unit Information, Corp 1126-L5, revised 08/2022, 08/2022, lennox.com <https://www.lennox.com/dA/5440a706f5/1126.pdf>
- Communicating-Enabled SL280UHNV Series Units, Unit Information, Corp 1601-L8, revised 04/2024, 04/2024, lennox.com <https://www.lennox.com/dA/a5fffa461f/1601e.pdf>
- ML180UHE(X) Unit Information, Corp 1120-L4, revised 04-2024, 04-2024, lennox.com <https://www.lennox.com/dA/b94334c4e1/1120.pdf>
- ML180DFE Series Units, Unit Information, Corp 1121-L4, revised 04/2024, 04/2024, lennox.com <https://www.lennox.com/dA/b936aec2a5/1121.pdf>
- ML180UHV Unit Information, Corp 1909-L6, revised 04/2024, 04/2024, lennox.com <https://www.lennox.com/dA/0bf827340d/1909.pdf>
- G61MP Series Units, Service Literature, Corp 0308-L6, revised 10-2004, 10-2004, archive.org (ManualsOnline mirror of the Lennox document) <https://archive.org/download/manualsonline-id-ed79772a-ad67-4743-b9c7-be9a3800d342/ed79772a-ad67-4743-b9c7-be9a3800d342.pdf>

## Targets this overlay puts in front of the base targets

- `gh_igniter_ohms` when {"field": "asset:indoor.model", "op": "glob", "value": ["G61MP-36B-045*", "G61MP-36B-070*", "G61MP-48C-090*", "G61MP-60C-090*", "G61MP-48C-110*", "G61MP-60C-110*", "G61MP-60D-135*"]}: **10.9-19.7** ohm. Lennox G61MP (2004 literature, voltage-ramping SureLight control): 10.9-19.7 ohm. Single older source. (secondary; P2-LENN-LNX-023, C5)
- `gh_igniter_ohms` when {"field": "asset:indoor.model", "op": "glob", "value": ["EL296UH045XE36B*", "EL296UH070XE36B*", "EL296UH090XE48C*", "EL296UH110XE60C*", "EL296UH135XE60D*", "EL296DF045XE36B*", "EL296DF070XE48B*", "EL296DF090XE48C*", "EL296DF110XE60C*", "EL296DF045XV36B*", "EL296DF070XV48B*", "EL296DF090XV60C*", "EL296DF110XV60C*", "SL280UH060NV36A*", "SL280UH080NV48B*", "SL280UH080NV60C*", "SL280UH100NV60C*", "ML180UH045E36A*", "ML180UH070E36A*", "ML180UH070E36B*", "ML180UH090E48B*", "ML180UH090E60C*", "ML180UH110E60C*", "ML180UH135E60D*", "ML180UH*XE*", "ML180DF045E36A*", "ML180DF070E36A*", "ML180DF070E36B*", "ML180DF090E48B*", "ML180DF110E60C*", "ML180UH030V36A*", "ML180UH045V36A*", "ML180UH070V36A*", "ML180UH070V36B*", "ML180UH070V48B*", "ML180UH090V48B*", "ML180UH110V60C*"]}: **39-70** ohm. Lennox (EL296UHE, EL296DFE, EL296DFV, SL280UHNV, ML180 models listed): a good ignitor reads 39-70 ohm at room temperature. (verified; P2-LENN-LNX-016, P2-LENN-LNX-017, P2-LENN-LNX-018, P2-LENN-LNX-019, P2-LENN-LNX-020, P2-LENN-LNX-021, P2-LENN-LNX-022, C5)

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| E200 | Hard lockout - rollout circuit open or previously open. | Correct cause of rollout trip or replace rollout switch | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-045, pp. 16-21, Table 5 |
| E201 | Indoor blower communication failure. | Check power and wiring to blower motor | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-046, pp. 16-21, Table 5 |
| E202 | Indoor blower motor horsepower does not match unit capacity. | Select correct unit capacity code | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-047, pp. 16-21, Table 5 |
| E203 | Appliance capacity/size not programmed (invalid unit code). | Program a valid unit code (see configuration) | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-048, pp. 16-21, Table 5 |
| E204 | Gas valve mis-wired. | Check gas valve operation and wiring | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-049, pp. 16-21, Table 5 |
| E205 | Gas valve control relay contact shorted. | Check wiring on control and gas valve; replace control if wiring correct | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-050, pp. 16-21, Table 5 |
| E206 | Gas valve second-stage relay failure; furnace runs on 1st stage. | Replace control if needed | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-051, pp. 16-21, Table 5 |
| E207 | Hot surface ignitor sensed open. | Measure ignitor resistance; replace if out of range (39-70 ohm for this model) | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-052, pp. 16-21, Table 5 |
| E223 | Low pressure switch failed open. | Check pressure at switch / Inspect vent and inducer | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-053, pp. 16-21, Table 5 |
| E224 | Low pressure switch failed closed. | Check switch operation and pressure / Inspect vent and inducer | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-054, pp. 16-21, Table 5 |
| E225 | High pressure switch failed open. | Check pressure at switch / Inspect vent and inducer | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-055, pp. 16-21, Table 5 |
| E226 | High pressure switch failed closed. | Check switch operation and pressure / Inspect vent and inducer | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-056, pp. 16-21, Table 5 |
| E227 | Low pressure switch open during trial for ignition or run mode. | Check pressure / Inspect vent and inducer | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-057, pp. 16-21, Table 5 |
| E228 | Combustion air inducer calibration failure. | Check vent system and pressure switch wiring | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-058, pp. 16-21, Table 5 |
| E229 | Ignition on high fire: low fire switch did not close in time. | No action required by document | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-059, pp. 16-21, Table 5 |
| E240 | Low flame current - run mode. | Check flame microamps (flame signal mode) / Clean or replace sensor / Check ground | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-060, pp. 16-21, Table 5 |
| E241 | Flame sensed out of sequence - flame still present. | Shut off gas; check for gas valve leak | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-061, pp. 16-21, Table 5 |
| E250 | Limit switch circuit open. | Check firing rate / Check airflow and blockages | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-062, pp. 16-21, Table 5 |
| E252 | Discharge air temperature too high (gas heat only). | Check temperature rise, airflow and input rate | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-063, pp. 16-21, Table 5 |
| E270 | Soft lockout - max retries exceeded, no flame current sensed. | Check gas flow, ignitor and flame current | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-064, pp. 16-21, Table 5 |
| E271 | Soft lockout - max retries; last retry failed on pressure switch. | Check pressure / Inspect vent and inducer | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-065, pp. 16-21, Table 5 |
| E272 | Soft lockout - max recycles; last recycle due to pressure switch. | Check for low switch stuck closed / Check pressure and vent | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-066, pp. 16-21, Table 5 |
| E273 | Soft lockout - max recycles; last recycle due to flame failure. | Check flame microamps / Clean or replace sensor / Check ground | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-067, pp. 16-21, Table 5 |
| E274 | Soft lockout - max recycles; last recycle failed on limit circuit. | Check firing rate, airflow and blockages | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-068, pp. 16-21, Table 5 |
| E275 | Soft lockout - flame sensed out of sequence; flame now gone. | Shut off gas; check for gas valve leak | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-069, pp. 16-21, Table 5 |
| E276 | Watchguard calibration failure. | Check vent and pressure switch wiring | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-070, pp. 16-21, Table 5 |
| E290 | Ignitor circuit fault - failed ignitor or triggering circuitry. | Measure ignitor resistance; replace if needed | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-071, pp. 16-21, Table 5 |
| E291 | Heat airflow restricted below the minimum. | Check filter and duct restrictions / Check blower | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-072, pp. 16-21, Table 5 |
| E292 | Indoor blower motor unable to start (obstructed wheel, seized bearings). | Check wheel and bearings; replace motor or wheel if needed | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-073, pp. 16-21, Table 5 |
| E294 | Combustion air inducer over current. | Check inducer bearings, wiring and amps | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-074, pp. 16-21, Table 5 |
| E295 | Indoor blower motor temperature too high. | Check motor bearings and amps | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | verified | P2-LENN-LNX-075, pp. 16-21, Table 5 |
| E110 | Low line voltage | Check and correct supply voltage | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | secondary | P2-LENN-LNX-076, pp. 16-21, Table 5 |
| E111 | Line power wiring reversed (polarity) | Reverse line voltage wiring | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | secondary | P2-LENN-LNX-077, pp. 16-21, Table 5 |
| E112 | Ground not detected | Provide proper earth ground | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | secondary | P2-LENN-LNX-078, pp. 16-21, Table 5 |
| E113 | High line voltage | Provide voltage within rating | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | secondary | P2-LENN-LNX-079, pp. 16-21, Table 5 |
| E115 | Low 24V | Check 24 V; look for power-robbing equipment; larger VA transformer may be needed | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | secondary | P2-LENN-LNX-080, pp. 16-21, Table 5 |
| E180 | Outdoor air sensor failure | Check sensor resistance; replace sensor if needed | SL280UHNV integrated control (7-segment) | models SL280UH*NV*; SL280UHNV. Source scope: Document covers SL280UHNV (SL280UH060NV36A, 080NV48B, 080NV60C, 100NV60C), Table 5 'Integrated Diagnostic Codes/Status of Equipment'; other Lennox furnaces with 7-segment controls likely share codes but were not checked. | secondary | P2-LENN-LNX-081, pp. 16-21, Table 5 |
| 1 flashes | Reverse line voltage polarity or phasing of 120V | Correct line wiring; sequence will not proceed | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-082, p. 12 (ignition control 107163-01) |
| 2 flashes | Improper earth ground | Correct grounding | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-083, p. 12 (ignition control 107163-01) |
| 3 flashes | Burner failed to light, or lost flame during heat demand | Review ignition sequence and flame sensing | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-084, p. 12 (ignition control 107163-01) |
| 4 flashes | Low flame signal - check flame sensor (does not stop operation) | Check/clean flame sensor | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-085, p. 12 (ignition control 107163-01) |
| 5 flashes | Watchguard - burner failed to light, exceeded max retries (1-hour lockout) |  | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-086, p. 12 (ignition control 107163-01) |
| 7 flashes | Primary or secondary limit switch open, or Watchguard (limit open 3 min) | Check airflow and firing rate | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-087, p. 12 (ignition control 107163-01) |
| 8 flashes | Roll-out switch open (gas valve off; holds until switch reset and power cycled) | Find cause of rollout before reset | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-088, p. 12 (ignition control 107163-01) |
| 9 flashes | Pressure switch failed to close or opened during heat demand | Check vent, inducer and switch | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-089, p. 12 (ignition control 107163-01) |
| 10 flashes | Watchguard - pressure switch opened 5 times during one heat demand (1 hour) | Check vent, inducer and switch | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-090, p. 12 (ignition control 107163-01) |
| 11 flashes | Pressure switch stuck closed prior to inducer activation | Check switch and tubing | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-091, p. 12 (ignition control 107163-01) |
| 12 flashes | Flame sensed without gas valve energized | Check gas valve for leak-through | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-092, p. 12 (ignition control 107163-01) |
| 13 flashes | Low line voltage (control waits for voltage above 75 V) | Check supply voltage | Ignition control 107163-01 | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Table on p. 12 of Corp 1120-L4 for ignition control 107163-01 on ML180UHE(X). Controls 103217-02 (Table 4) and 103217-03 (Table 5) have their own tables, not reproduced. Check the control part number first. | verified | P2-LENN-LNX-093, p. 12 (ignition control 107163-01) |

## Tables

### Flame signal (microamps) - ML180 (UHE, DFE, UHV)

Kind specs. Scope: models ML180UH*E*, ML180DF*E*, ML180UH*V*; ML180 (UHE, DFE, UHV). Source scope: Applies to the models the document names.. Status verified. Source P2-LENN-LNX-024, Table 6 (same in Corp 1121-L4 Table 6 and Corp 1909-L6 Table 6).

| Normal (uA) | Low (uA) | Drop out (uA) |
|---|---|---|
| 1.5 or greater | 0.5 - 1.4 | 0.4 or less |

Three Lennox documents agree. Value as printed: Normal 1.5 or greater; Low 0.5 - 1.4; Drop out 0.4 or less.

### Flame signal (microamps) - SL280UHNV, EL296DFV

Kind specs. Scope: models SL280UH*NV*, EL296DF*V*; SL280UHNV, EL296DFV. Source scope: Applies to the models the document names.. Status verified. Source P2-LENN-LNX-025, Table 15 (same in Corp 1126-L5 Table 15).

| Normal (uA) | Low (uA) | Drop out (uA) |
|---|---|---|
| 2.6 or greater | 2.5 or less | 1.1 |

Two Lennox documents agree. Control shows flame current on its 7-segment display in uA (flame signal mode). Value as printed: Normal 2.6 or greater; Low 2.5 or less; Drop out 1.1.

### Flame signal (microamps) - EL296UHE, EL296DFE

Kind specs. Scope: models EL296UH*E*, EL296DF*E*; EL296UHE, EL296DFE. Source scope: Applies to the models the document names.. Status secondary. Source P2-LENN-LNX-026, Flame Signal in Microamps table (same in Corp 1247-L10 Table 9).

| Normal (uA) | Low (uA) | Drop out (uA) |
|---|---|---|
| 2.6 or greater | 2.5 or less | .06 |

Drop-out '.06' printed in both EL296 E documents, but sibling V-series documents show 1.1; may be a misprint or extraction artifact. Use normal/low values; treat drop-out as unconfirmed. Value as printed: Normal 2.6 or greater; Low 2.5 or less; Drop out .06.

### Flame signal (microamps) - G61MP (2004)

Kind specs. Scope: models G61MP-*; G61MP (2004). Source scope: Applies to the models the document names.. Status secondary. Source P2-LENN-LNX-027, flame signal table.

| Normal (uA) | Low (uA) | Drop out (uA) |
|---|---|---|
| > 0.23 | < 0.22 | 0.16 |

Old SureLight system; very different scale from current models. Archive.org mirror. Value as printed: Normal > 0.23; Low < 0.22; Drop out 0.16.

### Manifold pressure by altitude (Table 12) - 4501-7500 ft band applies at ~5,000 ft

Kind setpoints. Scope: models ML180UH030V36A, ML180UH045V36A, ML180UH070V36A, ML180UH070V36B, ML180UH070V48B, ML180UH090V48B, ML180UH110V60C; ML180UHV. Source scope: Document covers ML180UHV 030-110; other ML180 versions not checked.. Status verified. Source P2-LENN-LNX-028, Table 12 Supply Line and Manifold Pressure Settings at all Altitudes.

| Model | Gas | 0-2000 ft | 2001-4500 ft | 4501-7500 ft | 7501-10000 ft | Line min | Line max |
|---|---|---|---|---|---|---|---|
| 030 | Nat | 3.5 | 3.2 | 3.0 | 3.5 | 4.5 | 13.0 |
| 030 | LP | 10.0 | 10.0 | 10.0 | 10.0 | 11.0 | 13.0 |
| 045 | Nat | 3.5 | 3.2 | 3.0 | 3.5 | 4.5 | 13.0 |
| 045 | LP | 10.0 | 10.0 | 10.0 | 10.0 | 11.0 | 13.0 |
| 070 | Nat | 3.5 | 3.2 | 2.8 | 3.5 | 4.5 | 13.0 |
| 070 | LP | 10.0 | 10.0 | 10.0 | 10.0 | 11.0 | 13.0 |
| 090 | Nat | 3.5 | 3.2 | 2.7 | 3.5 | 4.5 | 13.0 |
| 090 | LP | 10.0 | 10.0 | 9.6 | 10.0 | 11.0 | 13.0 |
| 110 | Nat | 3.5 | 3.5 | 3.0 | 3.5 | 4.5 | 13.0 |
| 110 | LP | 10.0 | 10.0 | 9.6 | 10.0 | 11.0 | 13.0 |

Two reads agreed on the 4501-7500 values. 7501-10000 ft NG returns to 3.5 with the high altitude NG orifice kit (Table 13). Units in. w.g. Value as printed: 4501-7500 ft NG manifold: 030 3.0, 045 3.0, 070 2.8, 090 2.7, 110 3.0 in. w.g.; LP 10.0 (030-070), 9.6 (090,110).

### Manifold pressure by altitude - 4501-7500 ft band applies at ~5,000 ft

Kind setpoints. Scope: models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: ML180UHE(X) per Corp 1120-L4.. Status verified. Source P2-LENN-LNX-094, p. 25, Table 12.

| Model | Gas | 0-2000 ft | 2001-4500 ft | 4501-7500 ft | 7501-10000 ft |
|---|---|---|---|---|---|
| 045 | Nat | 3.5 | 3.2 | 3.0 | 3.5 |
| 045 | LP | 10.0 | 10.0 | 10.0 | 10.0 |
| 070 | Nat | 3.5 | 3.2 | 2.8 | 3.5 |
| 070 | LP | 10.0 | 10.0 | 10.0 | 10.0 |
| 090 | Nat | 3.5 | 3.2 | 2.7 | 3.5 |
| 090 | LP | 10.0 | 10.0 | 9.6 | 10.0 |
| 110 | Nat | 3.5 | 3.5 | 3.0 | 3.5 |
| 110 | LP | 10.0 | 10.0 | 9.6 | 10.0 |
| 135 | Nat | 3.5 | 3.5 | 2.9 | 3.5 |
| 135 | LP | 10.0 | 10.0 | 9.6 | 10.0 |

Two reads agreed. Line pressure NG 4.5 min / 13.0 max; LP 11.0 min / 13.0 max. Value as printed: 4501-7500 ft NG manifold: 045 3.0, 070 2.8, 090 2.7, 110 3.0, 135 2.9 in. w.g.; LP 10.0 (045, 070), 9.6 (090, 110, 135).

### Pressure switch set points at 4501-7500 ft (in. w.c.)

Kind setpoints. Scope: models EL296UH045XE36B, EL296UH070XE36B, EL296UH090XE48C, EL296UH110XE60C, EL296UH135XE60D; EL296UHE. Source scope: EL296UHE per Corp 1246-L10.. Status verified. Source P2-LENN-LNX-096, Table 12 (titled '4501 - 7500’').

| Unit | Set point low (in. w.c.) | Set point high (in. w.c.) |
|---|---|---|
| -045 | 0.35 | 0.55 |
| -070-1 & -2 | 0.45 | 0.81 |
| -070-3 & later | 0.45 | 0.75 |
| -090 | 0.5 | 0.85 |
| -110 | 0.45 | 0.81 |
| -135 | 0.45 | 0.85 |

Two reads agreed for the 4501-7500 ft column. Document does not say whether these are kit switches; it gives no kit numbers or altitude manifold table in readable text. 0-4500 ft column extracted with gaps, not included.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Hot surface ignitor cold resistance - EL296UHE | 39-70 ohms (room temperature, good ignitor) | models EL296UH045XE36B, EL296UH070XE36B, EL296UH090XE48C, EL296UH110XE60C, EL296UH135XE60D; EL296UHE. Source scope: Value applies to the models the document names; igniter part number not given in the document. | verified | P2-LENN-LNX-016, ignitor section and service test |
| spec | Hot surface ignitor cold resistance - EL296DFE | 39-70 ohms (room temperature, good ignitor) | models EL296DF045XE36B, EL296DF070XE48B, EL296DF090XE48C, EL296DF110XE60C; EL296DFE. Source scope: Value applies to the models the document names; igniter part number not given in the document. | verified | P2-LENN-LNX-017, ignitor section |
| spec | Hot surface ignitor cold resistance - EL296DFV(X) | 39-70 ohms (room temperature, good ignitor) | models EL296DF045XV36B, EL296DF070XV48B, EL296DF090XV60C, EL296DF110XV60C; EL296DFV(X). Source scope: Value applies to the models the document names; igniter part number not given in the document. | verified | P2-LENN-LNX-018, ignitor section |
| spec | Hot surface ignitor cold resistance - SL280UHNV (Corp 1601) | 39-70 ohms (room temperature, good ignitor) | models SL280UH060NV36A, SL280UH080NV48B, SL280UH080NV60C, SL280UH100NV60C; SL280UHNV (Corp 1601). Source scope: Value applies to the models the document names; igniter part number not given in the document. | verified | P2-LENN-LNX-019, ignitor section, Figure 15 |
| spec | Hot surface ignitor cold resistance - ML180UHE(X) | 39-70 ohms (room temperature, good ignitor) | models ML180UH045E36A, ML180UH070E36A, ML180UH070E36B, ML180UH090E48B, ML180UH090E60C, ML180UH110E60C, ML180UH135E60D, ML180UH*XE*; ML180UHE(X). Source scope: Value applies to the models the document names; igniter part number not given in the document. | verified | P2-LENN-LNX-020, pp. 16-17 |
| spec | Hot surface ignitor cold resistance - ML180DFE | 39-70 ohms (room temperature, good ignitor) | models ML180DF045E36A, ML180DF070E36A, ML180DF070E36B, ML180DF090E48B, ML180DF110E60C; ML180DFE. Source scope: Value applies to the models the document names; igniter part number not given in the document. | verified | P2-LENN-LNX-021, p. 14 |
| spec | Hot surface ignitor cold resistance - ML180UHV | 39-70 ohms (room temperature, good ignitor) | models ML180UH030V36A, ML180UH045V36A, ML180UH070V36A, ML180UH070V36B, ML180UH070V48B, ML180UH090V48B, ML180UH110V60C; ML180UHV. Source scope: Value applies to the models the document names; igniter part number not given in the document. | verified | P2-LENN-LNX-022, ignitor section |
| spec | Hot surface ignitor cold resistance - G61MP (2004 literature, voltage-ramping SureLight) | 10.9 to 19.7 (ohms) | models G61MP-36B-045, G61MP-36B-070, G61MP-48C-090, G61MP-60C-090, G61MP-48C-110, G61MP-60C-110, G61MP-60D-135; G61MP (2004 literature, voltage-ramping SureLight). Source scope: Value applies to the models the document names; igniter part number not given in the document. | secondary | P2-LENN-LNX-023, p. 12, Section C-4 Ignitor |

## Checklist items added

### Lennox furnace: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **4501-7500 ft: install high altitude pressure switch kit 80W52 (030-090)** (verified; P2-LENN-LNX-029). Value: 80W52 (4501-7500 ft); 80W51 (7501-10000 ft); 0-4500 ft no change. Applies to: ML180UHV. Source scope: ML180UHV 030, 045, 070, 090. Source: Table 13 Pressure Switch and Gas Conversion Kits at all Altitudes.
- [ ] **4501-7500 ft pressure switch kit for 110 model: 80W52 or 80W57 (table ambiguous)** (conflicting; P2-LENN-LNX-030). Value: 80W52 or 80W57. Applies to: ML180UHV. Source scope: ML180UH110V60C Source: Table 13.
- [ ] **4501-7500 ft high altitude pressure switch kit (80W52 per structured read; 80W51 per summary read)** (conflicting; P2-LENN-LNX-095). Value: Read 2: 80W52 for 045, 070, 090, 110, 135 at 4501-7500 ft; 80W51 at 7501-10,000 ft (110: 80W52). Read 1: 80W51 for 045/070/090/135 and 80W52 for 110.. Applies to: ML180UHE(X). Source scope: ML180UHE(X) Source: p. 3 kit table; p. 25 Table 13.

