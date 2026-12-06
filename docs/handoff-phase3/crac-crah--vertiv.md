# Vertiv add-on: Computer room air conditioner / air handler (CRAC / CRAH)

Overlay `crac-crah--vertiv` v2.0.0, extends `crac-crah@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Vertiv add-on for Computer room air conditioner / air handler (CRAC / CRAH): 31 entries read in Vertiv documents (29 verified, 2 secondary). Known issues apply only to the models named in their scope. Phase 3: matched on the room unit's make and model (indoor.make / indoor.model).

**Matches make:** Vertiv (also: Liebert, Emerson Network Power, Vertiv Liebert).

**Unit:** CRAC / CRAH unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** iCOM; iCOM (SL-18835 Rev02).

**Scope:** Families the research looked at for Vertiv: Liebert DS; Liebert Challenger 3000 / ITR; Liebert iCOM controller. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 31 items from 5 document(s): 12 fault / alarm codes, 3 tables, 4 manufacturer checks, 4 maintenance items, 8 setpoints, specs, parameters and notes.
- **sourced:** All Vertiv research (crac-crah): Challenger 3000/ITR alarm meanings + checks, HP cut-out 360 psig, suction/discharge tables, TXV superheat, belt deflection, intervals; DS HP cut-out 400 psig nominal, IR humidifier supply, DS 2008 HVAC maintenance checklist (all sections), oil level, bearing lube, humidifier pan, condensate pump; iCOM 2008 event types/default delays; iCOM low-pressure start delay.
- **missing:** All Vertiv research (crac-crah): iCOM event meanings/what-to-check for current firmware (SL-31075 sec. 4); iCOM factory default temp/humidity setpoints and high/low alarm limits (SL-31075 App. B); current DS and CW maintenance sections; EEV notes; CW (chilled water) unit specifics; PDX/PCW; DataMate; Liebert sensor resistance tables; Vertiv service bulletins.
- **blocked:** All Vertiv research (crac-crah): Fetch tool's PDF text stops at ~100k characters: Liebert DS Installer/User Guide (vertiv.com, stops p. 45), iCOM SL-31075 (stops ~p. 60), Challenger 3000 O&M (archive.org, stops ~p. 45). manualslib.com: IP blocked. manualsonline.com: robots disallowed.

Documents read:
- Liebert Challenger 3000 / Liebert Challenger ITR with Liebert iCOM Control Operation & Maintenance Manual - 50 & 60Hz, not shown in extracted text, not shown (screen samples dated 2009-2011), archive.org (copy of manualsonline upload) <https://dn790008.ca.archive.org/0/items/manualsonline-id-a40fc98e-10dc-42bb-b9f8-aed9c72ffff2/a40fc98e-10dc-42bb-b9f8-aed9c72ffff2.pdf>
- Vertiv Liebert DS Installer/User Guide (50/60 Hz), not printed in extracted text (Table 5.4 source DPN000788 Rev. 16), (c)2026, vertiv.com <https://www.vertiv.com/globalassets/products/thermal-management/room-cooling/liebert-ds-5060hz-user-manual.pdf>
- Liebert DS User Manual, 28-105 kW, 8-30 Tons, Upflow and Downflow, 50/60 Hz, SL-18825, REV07, 05-08 (2008), manualsdir.com (manufacturer manual, per-page text view; older revision superseded by VRT-S1) <https://www.manualsdir.com/manuals/169140/liebert-precision-cooling-system-ds.html>
- Liebert iCOM User Manual, SL-18835, REV02, 10-08 (2008), manualsdir.com (manufacturer manual, per-page text view) <https://www.manualsdir.com/manuals/84616/emerson-liebert-icom.html>
- Liebert iCOM Installer/User Guide - Intelligent Communication and Monitoring for CW, CWA, DS, DSE, PDX/PCW, SL-31075, not shown, not shown, vertiv.com <https://www.vertiv.com/globalassets/shared/liebert-icom-user-manual_sl-31075.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| HIGH HEAD PRESSURE | High Head Pressure: Head pressure switch opens the compressor contactor above 360 psig and signals the control. | Air-cooled: power to condenser off? / Condenser fans not working / Defective head pressure control valves / Closed service valves / Dirty condenser coils / Crimped lines / Contactor side switch closes? / Water/glycol: water regulating valves / Water/glycol flow (pumps running, service valves open) / Water tower / drycooler operating / Entering coolant at or below design / Relay R5 operates during cooling | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-001, p. 33, sec. 6.1.3 |
| LOW SUCTION PRESSURE | Low Suction Pressure: Pressure switch at compressor inlet opens below factory preset while cooling. | Conditions causing loss of refrigerant / Piping problems: leaks, crimped lines / Inoperative components: liquid line solenoid valve, low pressure switch, expansion valve, head pressure control valve / Closed service valves in liquid line or at condenser/receiver | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-002, p. 34, sec. 6.1.12 |
| LOSS OF AIR FLOW | Loss of Air Flow: Differential air pressure switch indicates loss of airflow. | Blockage of unit air outlet or inlet / Blower motor fuses and overload reset / Broken belts / Blower wheels tight to shaft / Run diagnostics: fan contactor working | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-003, p. 34, sec. 6.1.9 |
| HUMIDIFIER PROBLEM | Humidifier Problem: Infrared: high-water float switch in humidifier pan opened (normally closed). Steam canister: canister needs replacement. | Infrared: drain clog (clean drain) / Infrared: float switch stuck high (replace) / Infrared: humidifier water make-up valve operation / Canister type: replace canister | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-004, p. 33, sec. 6.1.8 |
| SHORT CYCLE | Short Cycle: Compressor exceeded 10 cooling starts in one hour (or 5 low-pressure-switch cycles in 10 min during non-cooling). | Leaks, crimped lines, defective components / If room load is low, increase sensitivity (proportional control) / GLYCOOL: dirty filters can make coil freeze stats cycle the compressor | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-005, p. 34, sec. 6.1.15 |
| HIGH TEMPERATURE + LOW TEMPERATURE | High and Low Temperature at the same time: Temperature input signal lost. |  | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-006, p. 33 |
| HIGH HUMIDITY + LOW HUMIDITY | High and Low Humidity at the same time: Humidity input signal lost. |  | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-007, p. 33 |
| CHANGE FILTER | Change Filter: Filter clog differential pressure switch closed (excessive drop across filters). | Change filters / Adjust switch per procedure on switch label | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-008, p. 32, sec. 6.1.1 |
| COMPRESSOR OVERLOAD | Compressor Overload: Optional tri-block compressor overload tripped; manual or automatic reset depending on model. Located at compressor electrical box. |  | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-009, p. 32, sec. 6.1.2 |
| MAIN FAN OVERLOAD | Main Fan Overload: Main fan overload (next to main fan contactor) tripped. |  | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-010, p. 34, sec. 6.1.14 |
| LOSS OF WATER FLOW | Loss of Water Flow: No flow detected in chilled water or condenser water supply line. |  | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-011, p. 35 |
| STANDBY GC PUMP ON | Standby GC Pump On: Primary glycol pump failed; standby pump activated (glycol-cooled and GLYCOOL only). |  | iCOM | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-012, p. 35 |

## Tables

### Suction pressure min/max, R-407C (Challenger 3000/ITR)

Kind setpoints. Scope: Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked.. Status verified. Source P2-CRAC-VRT-014, p. 40, Table 6 'Suction pressures - R407c'.

| System | Minimum psig (kPa) | Maximum psig (kPa) |
|---|---|---|
| Air w/FSC (Fan Speed Control) | 15 (103) | 95 (654) |
| Air w/Lee-Temp Control (Floodback head pressure control) | 20 (137) | 95 (654) |
| Water Cooled | 20 (137) | 95 (654) |
| Glycol Cooled | 20 (137) | 95 (654) |

Read twice; rows agree. Value as printed: see table.

### Typical discharge pressure by condenser type (Challenger 3000/ITR)

Kind setpoints. Scope: Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked.. Status verified. Source P2-CRAC-VRT-015, p. 41, Table 7 'Discharge pressures'.

| System design | Discharge psig (kPa) |
|---|---|
| Air Cooled | 260 (1795) |
| Water/Glycol Cooled 65-75 F (18-24 C) fluid | 210 (1450) |
| 85 F (29 C) fluid | 225 (1550) |
| 115 F (46 C) fluid | 295 (2035) |
| Maximum | 330 (2275) |
| High Pressure Cut-Out | 360 (2482) |

Read twice; rows agree. Value as printed: see table.

### iCOM default event delays and types (2008 iCOM firmware/manual)

Kind setpoints. Scope: Liebert units with iCOM (2008 manual). models as printed: Liebert units with iCOM (models not listed in table). Source scope: Document is the 2008 iCOM user manual; table says 'some events not available in all units'. Newer iCOM (SL-31075) defaults not read.. Status verified. Source P2-CRAC-VRT-030, printed p. 35, Table 8 'Possible event settings'.

| Event | Internal delay | Default delay / selectable | Type |
|---|---|---|---|
| MAIN FAN OVERLOAD | 2 s | 5 s / 0-9999 | ALM |
| LOSS OF AIRFLOW | 3 s | 3 s / 0-9999 | ALM |
| CLOGGED FILTERS | 2 s | 2 s / 0-9999 | WRN |
| HIGH/LOW ROOM TEMP, HIGH/LOW ROOM HUM, HIGH/LOW TEMP/HUM SENSOR A | 1 min after fan on | 30 s / 0-9999 | fixed WRN |
| COMP 1/2 OVERLOAD, HIGH PRESSURE, LOW PRESSURE, PUMPDOWN FAIL; DIG SCROLL1/2 HIGH TEMP | internal calc. | not adjustable | ALM |
| EL HEAT HIGH TEMP | 5 s | 0 s / 0-9999 | WRN |
| WORKING HRS EXCEEDED | 0 s | 0 s / 0-9999 | fixed WRN |
| SMOKE DETECTED, WATER UNDER FLOOR, COND PUMP-HIGH WATER, STBY GLYCOL PUMP ON, STANDBY UNIT ON, HUMIDIFIER PROBLEM, CUSTOMER INPUT 1-4, LOSS OF AIR BLOWER 1 | 2 s | 2 s / 0-9999 | ALM |
| LOSS OF FLOW | 5 s (reset delay 10 s) | 2 s / 0-9999 | ALM |
| LOSS OF POWER | 0 s | not adjustable | ALM |
| CALL SERVICE, HIGH TEMPERATURE | 2 s | 2 s / 0-9999 | MSG |
| REHEAT, HUMIDIFIER, FC, COMPRESSOR(S) LOCKOUT | 2 s | 2 s / 0-9999 | WRN |
| COMP 1/2 SHORT CYCLE | 0 s | 0-9999 | MSG |

Read twice; types agree. Manual gives no meanings in this table; asterisk not explained on page. Table 9 (p. 36) adds e.g. ROOM SENSOR FAILURE (ALM), SENSOR A FAILURE (WRN), SUPPLY SENSOR FAILURE (WRN), LOSS OF CW FLOW (WRN), HIGH CW TEMP (WRN), GLYCOL TEMP SENSOR (WRN), NETWORK FAILURE (WRN). Value as printed: see table (rows grouped where identical).

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | High pressure cut-out (Challenger 3000/ITR) | High Pressure Cut-Out 360 psig (2482 kPa); Maximum discharge 330 psig (2275 kPa) | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-013, p. 41, Table 7 |
| setpoint | TXV superheat (Challenger 3000/ITR) | 10 to 15 F (5.6 to 8.3 C); adjust stem one turn at a time, allow up to 30 min to rebalance | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-016, p. 41-42, sec. 7.4.3 |
| spec | Belt deflection (Challenger 3000/ITR) | 1/2 in. to 1 in. (12-25 mm) pressing midway between sheave and pulley; check belt monthly | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | verified | P2-CRAC-VRT-018, pp. 39-40, sec. 7.3.2 |
| spec | Digital scroll motorized ball valve signal (Challenger 3000/ITR) | Closed at 2 VDC, fully open at 10 VDC; 60 s full stroke | Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. | secondary | P2-CRAC-VRT-020, p. 44, sec. 7.4.8 |
| setpoint | High pressure cut-out safety switch (current Liebert DS) | High Pressure Cut Out Safety Switch 400 psig (2758 kPa) nominal; Maximum Design Operating Pressure (high side) 364 psig (2510 kPa), noted on unit serial tag | Liebert DS. models as printed: DS035-DS105. Source scope: Document covers current Liebert DS (Vertiv, R-407C references); other models not checked. | verified | P2-CRAC-VRT-021, p. 37, Table 5.4 System Refrigerant Pressures (DPN000788 Rev. 16) |
| spec | Infrared humidifier water supply (current Liebert DS) | 1/4 in. supply, size for 1 gpm, 20 psi min to 150 psi max; no de-ionized water; no hot water source | models DS*; Liebert DS. Source scope: Document covers current Liebert DS with optional humidifier; other models not checked. | verified | P2-CRAC-VRT-022, p. 36 |
| spec | Semi-hermetic compressor oil level (Liebert DS) | 1/4 to 3/4 up the sight glass; run at least 5 min before reading (foaming after idle) | Liebert DS (2008 manual). models as printed: DS028-DS105; VS025-VS105. Source scope: Document covers Liebert DS 28-105 kW upflow/downflow (SL-18825 Rev07, 2008, superseded); current DS manual's maintenance section could not be read. | verified | P2-CRAC-VRT-024, printed p. 117, sec. 12.7.2 |
| setpoint | iCOM low pressure time delay at compressor start (factory default) | 3 minutes air-cooled; 0-1 minute water-cooled | models CW, CWA, DS, DSE; Liebert units with iCOM (SL-31075). models as printed: PDX/PCW. Source scope: Document covers iCOM on CW, CWA, DS, DSE, PDX/PCW. | verified | P2-CRAC-VRT-031, sec. 3.3 compressor options (approx. pp. 53-60) |

## Checklist items added

### Vertiv: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Lee-Temp (floodback) receiver charge by sight glass vs ambient (Challenger 3000/ITR)** (secondary; P2-CRAC-VRT-017). Value: 40 F and lower: midway on bottom sight glass; 40-60 F: bottom glass clear with liquid; 60 F and above: midway on top sight glass. Controller: iCOM. Applies to: Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. Source: p. 43, Checking Refrigerant Charge.
- [ ] **Filter clog switch set point (Liebert DS): with panels closed and blower running, turn switch CCW until alarm, then one turn CW** (verified; P2-CRAC-VRT-027). Value: One turn clockwise from alarm point (or to desired change point). Controller: iCOM. Applies to: Liebert DS (2008 manual). models as printed: DS028-DS105; VS025-VS105. Source scope: Document covers Liebert DS 28-105 kW upflow/downflow (SL-18825 Rev07, 2008, superseded); current DS manual's maintenance section could not be read. Source: printed p. 112, sec. 12.1.
- [ ] **Condensate pump: clear gravity lines to pump, discharge check valve and float mechanism, check for leaks (Liebert DS)** (verified; P2-CRAC-VRT-028). Controller: iCOM. Applies to: Liebert DS (2008 manual). models as printed: DS028-DS105; VS025-VS105. Source scope: Document covers Liebert DS 28-105 kW upflow/downflow (SL-18825 Rev07, 2008, superseded); current DS manual's maintenance section could not be read. Source: printed p. 116, sec. 12.4.2.
- [ ] **Compressor replacement: mark suction pressure transducer vs discharge pressure switch before removal (they look alike) (Liebert DS)** (verified; P2-CRAC-VRT-029). Controller: iCOM. Applies to: Liebert DS (2008 manual). models as printed: DS028-DS105; VS025-VS105. Source scope: Document covers Liebert DS 28-105 kW upflow/downflow (SL-18825 Rev07, 2008, superseded); current DS manual's maintenance section could not be read. Source: printed p. 118, sec. 12.8.

### Vertiv: manufacturer maintenance (modes: comprehensive)

- [ ] **Check filters monthly, change as required; drive belt monthly; refrigerant lines every 6 months (Challenger 3000/ITR)** (verified; P2-CRAC-VRT-019). Value: Filters: monthly check; belt: monthly; refrigerant lines: every six months. Controller: iCOM. Applies to: Liebert Challenger 3000 / ITR. models as printed: Challenger 3000; Challenger ITR. Source scope: Document covers Liebert Challenger 3000 / Challenger ITR with iCOM (R-407C); other Liebert models not checked. Source: pp. 39-42.
- [ ] **Liebert DS HVAC maintenance checklist items (no intervals printed)** (verified; P2-CRAC-VRT-023). Steps: 1) Filters: check/replace; grille area unrestricted; wipe section clean; coil clean. 2) Blower: wheels free of debris; belt tension/condition; check/lube bearings; sheave/pulley; motor mount; motor amps L1/L2/L3 vs nameplate. 3) Reheat: inspect elements; wire connections inside reheat box; amps per stage #1/#2/#3. 4) Steam humidifier: drain valve/lines/trap; make-up valve and hoses for leaks; clean strainer; replace bottle if necessary; operation; amps. 5) Infrared humidifier: drain lines/trap; clean pan of mineral deposits; clean reflector; make-up valve leaks; lamps (replace burnt out); wire connections; amps. 6) Condensate pump: debris in sump; float(s) move freely. 7) Refrigeration piping: clamps secure/no rubbing/leaks; moisture (sight glass). 8) Water-cooled condensers: water regulating valve operation; cap tubes not rubbing; water/glycol leaks; entering/leaving water temp. 9) Compressor: oil level; oil leaks; mounts (springs/bushings); cap tubes; wire connections; vibration/noise; suction and discharge pressure per circuit; superheat; low pressure cut-out and cut-in; high pressure cut-out; amps L1/L2/L3. 10) Electrical panel: fuses; contactors for pitting; wire connections. 11) Controls: sequence of operation; humidifier high water alarm; air safety switch; filter clog switch setting; changeover devices; water detection devices. 12) Air-cooled condenser/drycooler: coil clean; motor mounts; motor bearings; piping clamps; wire connections; stat settings; refrigerant level (Lee-Temp); glycol level; glycol solution %; fan speed control; motor amps. 13) Glycol pump: rotation; leaks; pump pressures; amps; changeover (multiple pumps). Controller: iCOM. Applies to: Liebert DS (2008 manual). models as printed: DS028-DS105; VS025-VS105. Source scope: Document covers Liebert DS 28-105 kW upflow/downflow (SL-18825 Rev07, 2008, superseded); current DS manual's maintenance section could not be read. Source: printed pp. 122-124, sec. 13.0 HVAC Maintenance Checklist.
- [ ] **Blower bearings: no field lube; motor bearings with grease fittings: 5-year lube interval (Liebert DS)** (verified; P2-CRAC-VRT-025). Value: Bearings: inspect set screws/mounting bolts, noise, play; motors with grease fittings: 5-year interval. Controller: iCOM. Applies to: Liebert DS (2008 manual). models as printed: DS028-DS105; VS025-VS105. Source scope: Document covers Liebert DS 28-105 kW upflow/downflow (SL-18825 Rev07, 2008, superseded); current DS manual's maintenance section could not be read. Source: printed p. 114.
- [ ] **Infrared humidifier pan and float switch cleaning (Liebert DS)** (verified; P2-CRAC-VRT-026). Value: Interval locally established (humidifier usage, water quality); autoflush lengthens but does not eliminate cleaning. Controller: iCOM. Applies to: Liebert DS (2008 manual). models as printed: DS028-DS105; VS025-VS105. Source scope: Document covers Liebert DS 28-105 kW upflow/downflow (SL-18825 Rev07, 2008, superseded); current DS manual's maintenance section could not be read. Source: printed p. 115, sec. 12.3.1-12.3.2.

