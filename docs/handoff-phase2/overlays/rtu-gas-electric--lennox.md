# Lennox add-on: Packaged rooftop unit, gas heat / electric cooling

Overlay `rtu-gas-electric--lennox` v1.0.0, extends `rtu-gas-electric@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Lennox add-on for Packaged rooftop unit, gas heat / electric cooling: 29 entries read in Lennox documents (26 verified, 3 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Lennox (also: Lennox International, Lennox Commercial).

**Controllers with entries:** Prodigy 2.0 M3.

**Scope:** Families the research looked at for Lennox: Energence / Strategos rooftop (Prodigy 2.0 M3); LGH 3-6 ton rooftop; LGH 7.5-12.5 ton rooftop; EL296 gas furnaces; SL280UHNV communicating furnace; ML180 gas furnaces; G61MP (legacy, 2003-2004 literature). Each entry carries its own model scope; an entry applies only to the models its source covers. Allied, Armstrong Air, Ducane and AirEase are not matched automatically (own model numbers).

## Coverage

- **sourced:** This overlay: 29 items from 4 document(s): 7 fault / alarm codes, 5 tables, 1 known issues, 4 manufacturer checks, 12 setpoints, specs, parameters and notes.
- **sourced:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU: Prodigy 2.0 M3 alarm codes 1, 4, 5, 6, 8, 192, 193; M3 RT16/RT6/RT17 and A2 room sensor resistance tables; CO2/static sensor voltage scales; economizer checkout (P262 2/10 VDC, enthalpy 4-20 mA, PT5 limit); M3 parameters 98, 108, 110, 159; LGH 3-6 and 7.5-12.5 ton high altitude manifold tables (2001-4500 ft) and the Lennox rule above 4500 ft (2% per 1000 ft above sea level); LGH 7.5-12.5 ton high pressure switch settings by coil type, burner control and scroll vacuum protector notes. Split: ELXP 6-10 ton and EL16KP1 defrost LED tables, defrost settings, pressure switches; XP16 ambient/coil sensor table (secondary, gaps). Furnace: igniter resistance for 8 Lennox lines (39-70 ohm on current EL296, SL280UHNV, ML180; 10.9-19.7 on 2004 G61MP); flame signal tables by line; SL280UHNV 7-segment codes E200-E295; ML180UHE LED codes for control 107163-01; ML180UHE/ML180UHV altitude manifold tables and pressure switch kits; EL296UHE pressure switch set points at 4501-7500 ft.
- **unverified:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included as unverified.
- **missing:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): M3 alarm codes 9 and up (table truncated); M2 and CORE/M4 (Enlight, Xion, Model L) alarm tables; RTU ignition control flash codes; RTU low pressure/freezestat/low ambient settings and charging tables; Raider, Landmark, Strategos-specific data; heat pump RTU (rtu-heat-pump) defrost data beyond the shared M3 controller items; split-system known issues/service bulletins (none found); SL297, ML296, EL180 (EL180 is in phase 1) codes; SL280/EL296 high altitude kit numbers; igniter part numbers (no Lennox service document read here prints one); Allied/Armstrong/Ducane/AirEase documents.
- **blocked:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text truncation (not a site block): https://www.lennox.com/dA/526b549aa6/507242-07f.pdf (stops about p. 38 of 151); https://www.lennox.com/dA/2b19b90e67/1069914%7E507241-07b.pdf (stops in Table 15 at code 8); https://www.lennox.com/dA/938bc0aefe/508676-01e.pdf and https://www.lennox.com/dA/a685dd6f45/508685-01g.pdf (CORE alarm sections not reached); https://lennox-commercial-prod.dotcms.cloud/dA/7ce34e7d10/file/1069939~1008f.pdf (stops p. 35). Site refusals: manualslib.com (IP blocked), manualshive.com (bot check). Web search budget exhausted before heat pump RTU and Raider searches.

Documents read:
- Prodigy 2.0 (M3 Unit Controller) Setup Guide, 507241-07, 07 (supersedes 10/2019), 5/2022, lennox.com <https://www.lennox.com/dA/2b19b90e67/1069914%7E507241-07b.pdf>
- LGH Series Service Literature (7.5 to 12.5 ton), Corp 1008-L2, revised 05/2020, 05/2020, lennox-commercial-prod.dotcms.cloud (Lennox commercial site) <https://lennox-commercial-prod.dotcms.cloud/dA/7ce34e7d10/file/1069939~1008f.pdf>
- LGH Series Service Literature (3 to 6 ton), Corp 0924-L11, 10-2018, 10-2018, lennox.com <https://www.lennox.com/dA/08178a7baa/0924e.pdf>
- Prodigy 2.0 (M3 Unit Controller) Application Guide, 507242-07, 07, not shown in extracted text, lennox.com <https://www.lennox.com/dA/526b549aa6/507242-07f.pdf>

## Known issues (only on the models named)

### Scroll internal vacuum protector unloads below 20 psig suction - do not replace compressor

- **Applies to:** Document covers LGH092H, 094U, 102H, 120H, 122U, 150S, 150H, 152U (7.5-12.5 ton); other models not checked. Note says 'some scroll compressors'. Models: LGH092H*, LGH094U*, LGH102H*, LGH120H*, LGH122U*, LGH150S*, LGH150H*, LGH152U*.
- **What:** Unloads below 20 psig suction; resets above 40 psig low side Two reads agreed. Field meaning: a compressor that runs but does not pump at very low suction may be in vacuum protection (low charge/restriction), not failed.
- **Status:** verified. **Source:** P2-LENN-LNX-009, Section I-B-1 Compressors B1, B2 (IMPORTANT)

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| 4 | Smoke detector input alarm: A173 smoke detector input sensed closed; auto-clears when input opens. While active, controller will not service cooling, heating or ventilation demands. | For smoke mode, check for source of smoke | Prodigy 2.0 M3 | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-001, Section 19.3, Table 15 |
| 5 | Blower air flow switch S52 alarm: Air flow switch S52 detected open after 16 s blower delay: compressors off, gas valves closed, electric heat off, economizer closed, blower stopped. Auto-clears after error time-off delay. | Check blower operation | Prodigy 2.0 M3 | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-002, Section 19.3, Table 15 |
| 6 | Dirty filter switch S27 alarm: Dirty filter switch S27 closed; auto-clears when it opens. | Replace filter or check filter switch S27 | Prodigy 2.0 M3 | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-003, Section 19.3, Table 15 |
| 8 | Strike 3 lockout on blower switch S52: Lockout after repeated alarm 5 (blower air flow switch). Can be manually cleared through the user interface (rest of row cut off in the readable text). | Find and fix cause of alarm 5 (blower operation) before clearing | Prodigy 2.0 M3 | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-004, Section 19.3, Table 15 |
| 1 | Loss of power detection (single phase units): Loss of power detected (single phase units). | Check power connections | Prodigy 2.0 M3 | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | secondary | P2-LENN-LNX-005, Section 19.3, Table 15 |
| 192 | Compressor thermal switch S7 open: Compressor de-energized by open thermal protection switch S7 (opens on temperature rise, auto-resets when it cools). | Check wiring diagram for which switches the model uses | Prodigy 2.0 M3 | models LGH036*, LCH036*, LGH048*, LCH048*, LGH060*, LCH060*, LGH072*, LCH072*; Energence Ultra-High Efficiency 3-6 ton (M3). Source scope: Document limits alarms 192/193 to 3-6 ton Energence Ultra-High Efficiency units; model globs are approximate (doc names the series, not exact models). | verified | P2-LENN-LNX-041, Section 11 Thermal Protection Switches |
| 193 | Compressor locked out after three thermal switch trips: Compressor lockout after three thermal switch occurrences (Parameter 98 default). |  | Prodigy 2.0 M3 | models LGH036*, LCH036*, LGH048*, LCH048*, LGH060*, LCH060*, LGH072*, LCH072*; Energence Ultra-High Efficiency 3-6 ton (M3). Source scope: 3-6 ton Energence Ultra-High Efficiency only, per document. | verified | P2-LENN-LNX-042, Section 11 Thermal Protection Switches |

## Tables

### High altitude manifold pressure (2001-4500 ft)

Kind setpoints. Scope: models LGH092H*, LGH094U*, LGH102H*, LGH120H*, LGH122U*, LGH150S*, LGH150H*, LGH152U*; LGH 7.5-12.5 ton. Source scope: Table covers LGH092H, 102H, 120H, 150H; direct-drive U models not checked.. Status verified. Source P2-LENN-LNX-011, HIGH ALTITUDE DERATE - 092H, 102H, 120H, 150H.

| Gas heat | Altitude (ft) | NG manifold (in. w.g.) | LPG manifold (in. w.g.) | 1st stage input (Btuh) | 2nd stage input (Btuh) |
|---|---|---|---|---|---|
| Standard | 2001-4500 | 3.4 | 9.6 | 84500 | 124000 |
| Medium | 2001-4500 | 3.4 | 9.6 | 117000 | 172000 |
| High | 2001-4500 | 3.4 | 9.6 | 156000 | 230000 |

Two reads agreed. At ~5,000 ft the 2001-4500 table does not apply; the document's rule is 2% per 1000 ft above sea level (about 10% at 5,000 ft, computed, not stated). The document gives no manifold value above 4500 ft. Value as printed: 2001-4500 ft: NG 3.4 in. w.g., LPG 9.6 in. w.g. (all heat sizes).

### High altitude manifold pressure (2001-4500 ft)

Kind setpoints. Scope: models LGH036*, LGH048*, LGH060*, LGH072*, LGH074*; LGH 3-6 ton. Source scope: Document covers LGH036-074 (3-6 ton); other models not checked.. Status verified. Source P2-LENN-LNX-012, p. 8 HIGH ALTITUDE DERATE.

| Heat input | Altitude (ft) | NG manifold (in. w.g.) | LPG manifold (in. w.g.) | Input (Btuh) |
|---|---|---|---|---|
| Standard 1 stage | 2001-4500 | 3.0 | 9.0 | 60,000 |
| Standard 2 stage | 2001-4500 | 3.0/1.7 | 9.0/5.1 | 65,000/49,000 |
| Medium 1 stage | 2001-4500 | 3.0 | 9.0 | 100,000 |
| Medium 2 stage | 2001-4500 | 3.0/1.7 | 9.0/5.1 | 100,000/75,000 |
| High 1 stage | 2001-4500 | 3.0 | 9.0 | 139,000 |
| High 2 stage | 2001-4500 | 3.0/1.7 | 9.0/5.1 | 139,000/104,000 |
| High 4 stage | 2001-4500 | 3.0/1.7 | 9.0/5.1 | 139,000/104,000/75,000/26,000 |

Two reads agreed. Above 4500 ft: derate 2% per 1000 ft above sea level (about 10% at 5,000 ft, computed). No manifold value given above 4500 ft. Value as printed: 2001-4500 ft: NG 3.0 (high fire) / 1.7 (low fire) in. w.g.; LPG 9.0 / 5.1 in. w.g..

### Return air RT16, discharge air RT6, outdoor air RT17 thermistor resistance

Kind sensor_resistance. Scope: models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Prodigy 2.0 M3 Application Guide (Energence/Strategos). Also applies to rtu-heat-pump on M3 units.. Status verified. Source P2-LENN-LNX-031, Section 4.1, Table 12.

| Temp (F) | Resistance (ohm, +/-2%) |
|---|---|
| -40 | 335671 |
| -20 | 164959 |
| 0 | 85323 |
| 20 | 46218 |
| 30 | 34566 |
| 40 | 26106 |
| 50 | 19904 |
| 60 | 15313 |
| 70 | 11884 |
| 80 | 9298 |
| 90 | 7332 |
| 100 | 5826 |
| 120 | 3756 |
| 130 | 3047 |

All 14 rows printed; two reads agreed. Resistance tolerance +/-2% from column header. Curve matches a 10k-at-77F NTC; do not interpolate outside 10 F steps without the curve.

### Optional room sensor A2 (two-wire thermistor with 1k series resistor)

Kind sensor_resistance. Scope: models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Prodigy 2.0 M3 Application Guide.. Status verified. Source P2-LENN-LNX-032, Section 4.2, Table 13.

| Temp (F) | Resistance (ohm, +/-2%) |
|---|---|
| 40 | 27102 |
| 45 | 23764 |
| 50 | 20898 |
| 55 | 18433 |
| 60 | 16313 |
| 65 | 14474 |
| 70 | 12882 |
| 75 | 11498 |
| 80 | 10299 |
| 85 | 9249 |
| 90 | 8529 |

Values include the 1k series resistor (about 1,000 ohm higher than RT sensors). 85-90 F step looks uneven but both reads show it as printed.

### CO2 sensor A63 (0-10 VDC = 0-2000 ppm) and supply static sensor A30 (0-10 VDC = 0-5 in. w.c.)

Kind sensor_resistance. Scope: models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Prodigy 2.0 M3 Application Guide; optional sensors, 24 VAC powered.. Status verified. Source P2-LENN-LNX-033, Section 4.4-4.5, Tables 14-15.

| CO2 (ppm) | Static (in. w.c.) | DC volts |
|---|---|---|
| 0 | 0 | 0 |
| 200 | 0.5 | 1 |
| 400 | 1 | 2 |
| 600 | 1.5 | 3 |
| 800 | 2 | 4 |
| 1000 | 2.5 | 5 |
| 1200 | 3 | 6 |
| 1400 | 3.5 | 7 |
| 1600 | 4 | 8 |
| 1800 | 4.5 | 9 |
| 2000 | 5 | 10 |

Linear; combined two tables that share the same voltage steps. Read once with full table plus once in Sensors summary.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | High pressure switch S4/S7 - all-aluminum coil units | Opens 610 ± 15 psig; closes 475 ± 15 psig | models LGH092H*, LGH094U*, LGH102H*, LGH120H*, LGH122U*, LGH150S*, LGH150H*, LGH152U*; LGH 7.5-12.5 ton. Source scope: Document covers LGH092H, 094U, 102H, 120H, 122U, 150S, 150H, 152U (7.5-12.5 ton); other models not checked. | verified | P2-LENN-LNX-006, Section I-B-3 High Pressure Switches S4, S7 |
| setpoint | High pressure switch S4/S7 - fin/tube coil units (standard and high efficiency) | Opens 640 ± 10 psig; closes 475 ± 20 psig | models LGH092H*, LGH094U*, LGH102H*, LGH120H*, LGH122U*, LGH150S*, LGH150H*, LGH152U*; LGH 7.5-12.5 ton. Source scope: Document covers LGH092H, 094U, 102H, 120H, 122U, 150S, 150H, 152U (7.5-12.5 ton); other models not checked. | verified | P2-LENN-LNX-007, Section I-B-3 High Pressure Switches S4, S7 |
| note | High pressure trips: 3 per thermostat demand, then lockout |  | models LGH092H*, LGH094U*, LGH102H*, LGH120H*, LGH122U*, LGH150S*, LGH150H*, LGH152U*; LGH 7.5-12.5 ton. Source scope: Document covers LGH092H, 094U, 102H, 120H, 122U, 150S, 150H, 152U (7.5-12.5 ton); other models not checked. | verified | P2-LENN-LNX-008, Section I-B-3 |
| note | Burner control A3: 3 ignition attempts then lockout; reset by breaking and remaking demand |  | models LGH092H*, LGH094U*, LGH102H*, LGH120H*, LGH122U*, LGH150S*, LGH150H*, LGH152U*; LGH 7.5-12.5 ton. Source scope: Document covers LGH092H, 094U, 102H, 120H, 122U, 150S, 150H, 152U (7.5-12.5 ton); other models not checked. | verified | P2-LENN-LNX-010, Section I-A-9 Burner Controls A3 |
| spec | Recommended gas supply pressure: NG 7 in. w.g., LPG 11 in. w.g. | NG 7 in. w.g.; LPG 11 in. w.g. (recommended) | models LGH036*, LGH048*, LGH060*, LGH072*, LGH074*, LGH092H*, LGH094U*, LGH102H*, LGH120H*, LGH122U*, LGH150S*, LGH150H*, LGH152U*; LGH 3-12.5 ton. Source scope: LGH036-074 and LGH092-152; other models not checked. | verified | P2-LENN-LNX-014, p. 8 gas heat specifications (same values in Corp 1008-L2 specifications) |
| spec | Mechanical cooling outdoor limit: 0 F standard/high efficiency, 40 F ultra high efficiency |  | models LGH092H*, LGH094U*, LGH102H*, LGH120H*, LGH122U*, LGH150S*, LGH150H*, LGH152U*; LGH 7.5-12.5 ton. Source scope: Document covers LGH092H, 094U, 102H, 120H, 122U, 150S, 150H, 152U (7.5-12.5 ton); other models not checked. | secondary | P2-LENN-LNX-015, specifications |
| parameter | Free cooling supply air setpoint (parameter 159) | 55.0 F default | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-037, Section 13 Economizer |
| parameter | Low ambient compressor lockout setpoint (parameter 108) | 55.0 F default (45.0-80.0 F) | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-038, Section 13 Economizer |
| parameter | Compressor lockout after N high pressure / high temperature occurrences per demand (parameter 98) | 3 (range 1-7) | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-039, Section 11 Thermal Protection Switches |
| parameter | Thermal/high pressure switch trip delay (parameter 110) | 300 s (64-1800 s) | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-040, Section 11 Thermal Protection Switches |
| note | Tandem units: one compressor off alone usually means its thermal switch, both off means the pressure switch |  | models LGH*, LCH*; Energence 7.5-20 ton tandem (M3). Source scope: 7-1/2 to 12-1/2 ton tandem (S5, S8 in series with S4) and 15/20 ton tandem (also S28), per document. | secondary | P2-LENN-LNX-043, Section 11 Thermal Protection Switches |
| note | M3 heartbeat LED D33: green slow flash (1 s on/1 s off) = normal; fast = bootloader/firmware update; steady on = configuration/test mode; off = no power or bad board |  | models LGH*, LCH*, SGC*, SCC*; Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. | verified | P2-LENN-LNX-044, Section 3, Table 1 |

## Checklist items added

### Lennox: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Above 4500 ft: derate input 2% per 1000 ft above sea level (only permissible derate)** (verified; P2-LENN-LNX-013). Value: 2% per 1000 ft above sea level, above 4500 ft. Applies to: LGH 3-12.5 ton. Source scope: Stated in Corp 0924-L11 (LGH036-074) and Corp 1008-L2 (LGH092-152); other Lennox RTUs not checked. Source: p. 8 HIGH ALTITUDE DERATE notes (same wording in Corp 1008-L2).
- [ ] **Economizer differential pressure sensor PT5: 0.25-4 VDC = 0-2 in. w.c.; reading should be under 1.2 in. w.c.** (verified; P2-LENN-LNX-034). Value: 0.25-4 VDC over 0-2 in. w.c.; should be < 1.2 in. w.c. (else error stored, service alarm output on). Controller: Prodigy 2.0 M3. Applies to: Energence / Strategos (M3). Source scope: Optional PT5 sensor; needs 5 VDC supply at P266-5/P266-6. Source: Section 4.7.
- [ ] **Economizer damper test: SERVICE > TEST > DAMPER > POSITION 0% then 100%; P262 about 2 VDC at 0%, about 10 VDC at 100%; allow about 90 s** (verified; P2-LENN-LNX-035). Value: 2 VDC at 0%; 10 VDC at 100%. Controller: Prodigy 2.0 M3. Applies to: Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. Source: Section 13 Economizer checkout.
- [ ] **Enthalpy sensor A7/A62 current: 4-20 mA (DC ammeter)** (verified; P2-LENN-LNX-036). Value: 4-20 mA. Controller: Prodigy 2.0 M3. Applies to: Energence / Strategos (M3). Source scope: Document covers Prodigy 2.0 M3 unit controller on Energence and Strategos rooftop units (3-20 ton per setup guide); other controllers (M2, CORE/M4) not checked. Source: Section 13 Economizer checkout step 7.

