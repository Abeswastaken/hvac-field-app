# Lochinvar add-on: Hot water boiler (closed loop)

Overlay `boiler-hot-water--lochinvar` v1.0.0, extends `boiler-hot-water@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Lochinvar add-on for Hot water boiler (closed loop): 60 entries read in Lochinvar documents (42 verified, 18 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Lochinvar (also: Lochinvar LLC).

**Controllers with entries:** SMART SYSTEM; SMART SYSTEM w/CON-X-US.

**Scope:** Families the research looked at for Lochinvar: Knight 81-286; Crest 751-6001. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 60 items from 3 document(s): 44 fault / alarm codes, 5 tables, 2 manufacturer checks, 1 maintenance items, 8 setpoints, specs, parameters and notes.
- **sourced:** All Lochinvar research (boiler-hot-water): Knight 81-286: low-flow test (55/60 F delta T, resolves phase 1 item), all four sensor tables, 13 fault messages, HX cleaning trigger, altitude rules, pump/flow table, glycol type. Crest 751-6001: low-flow test (70/80 F, two manuals), 31 fault messages (18 double-read), gas pressure.
- **missing:** All Lochinvar research (boiler-hot-water): Combustion CO2/O2 tables for Crest/Armor/FTXL (later pages not reached by text extraction); Knight combustion Table 3-5 is in phase 1 (C8). Water chemistry numbers (pH, hardness, chlorides) not reached in Lochinvar PDFs. Armor and FTXL not researched. Knight fault table beyond 'Louver Proving Sw' not readable. Glycol max %.
- **blocked:** All Lochinvar research (boiler-hot-water): Text extraction of Lochinvar PDFs stops around p. 39-54 (WebFetch); Knight I&O (KBII-I-O Rev AA) start-up/combustion pp. 57-63 and Crest I&O start-up not readable.

Documents read:
- Knight Service Manual, Models 81-286, KBII-SER_100161472_2000013391, Rev K, assets.lochinvar.com <https://assets.lochinvar.com/damroot/Original/10014/662034KBII-SER%20Rev%20K_100161472_2000013391%20(Water%20Chemistry).pdf>
- Crest Service Manual w/CON-X-US Interface, Models 2500-6000, FB-SER_100161013_2000004598, Rev R, assets.lochinvar.com <https://assets.lochinvar.com/damroot/Original/10014/551913FB-SER_100161013_2000004598 Rev R (Water Chemistry).pdf>
- Knight Installation & Operation Manual, Models 81-286, KBII-I-O_100161470_2000013387, Rev AA, assets.lochinvar.com <https://assets.lochinvar.com/damroot/Original/10014/KBII-I-O Rev AA_100161470_2000013387 (8808).pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| Gas Pressure SW | Gas Pressure SW: Optional manual-reset low or high gas pressure switch tripped, or gas pressure switch contacts on Low Voltage Connection Board open. | Reset pressure switches / Measure supply gas pressure; correct (NG 4-14 in. w.c., LP 8-14 in. w.c.) / If no switches installed, check for loose/misplaced jumper / Check LV Connection Board for loose/misplaced jumper or device across switch terminals | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-008, p. 36-37, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Flow Switch/LWCO | Flow Switch/LWCO: Optional flow switch or low water cutoff not closing. Manual reset. | Check boiler pump runs on call for heat / Check for closed valves/obstructions in boiler piping / Verify system full and purged / If neither device installed, check jumpers / Check/replace fuse F3 on control board | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-009, p. 36-37, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Blocked Drain SW | Blocked Drain SW: Blocked drain switch detected excessive condensate build-up inside unit. Manual reset. | Check condensate tube to floor drain for installation/obstruction / Inspect and clean condensate trap / Check wire harness plug / Replace blocked drain switch if faulty | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-010, p. 36-37, Table 3-4 Fault Messages Displayed on Boiler Interface |
| APS / HEX Temp Sw Open | APS / HEX Temp Sw Open: Air pressure switch contacts, O-temp heat exchanger switch (286 only) or burner door temperature switch (286 only) opened. Manual reset. | APS: check wiring (C and NC), vent/intake lengths, blockages, reference hoses; inspect/clean burner and HX; replace switch if faulty / 286 O-Temp HEX switch: inspect refractory; check continuity / 286 burner door switch: find and fix root cause before reset; door may be very hot | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-011, p. 38, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Anti-cycling | Anti-cycling: Call for heat received too soon after previous call ended (not a lockout). | No action; control releases call after set time or if outlet temp drops quickly | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-012, p. 38, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Flame Fail Ign | Flame Fail Ign: Main burner ignition failed after four attempts. Manual reset. | Check gas valve and control harness wiring / Check spark/flame electrode and grounding / Check supply gas pressure / Check gas valve hose to air inlet and vent/air pipes / Verify 24 VAC at gas valve during ignition; check valve outlet pressure change, replace valve if no change / Inspect/clean flame sensor, burner, heat exchanger / Replace control board if needed | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-013, p. 38-39, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Flame Sequence | Flame Sequence: Flame circuit sees a flame signal with no flame present. Manual reset. | Check supply voltage polarity / Check external wiring for voltage feedback / Clean flame rod / Check internal wiring / Replace main control board | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-014, p. 39, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Outlet ARHL | Outlet ARHL: Outlet water temperature exceeded automatic reset high limit setting. | Raise auto reset limit if appropriate (max 200 F) / Verify system full and purged / Check piping, 120 VAC to pump on call, pump operation / Check sensor vs Table 3-2A/3-2C / Replace control board, pump or high limit as needed | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-015, p. 40, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Outlet MRHL | Outlet MRHL: Outlet water temperature exceeded manual reset high limit setting. Manual reset. | Raise manual reset limit if appropriate (max 210 F) / Same checks as Outlet ARHL | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-016, p. 40-41, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Fan Low/High (Fan Speed Low/High) | Fan Low/High (Fan Speed Low/High): Actual fan RPM 30% from commanded speed. Manual reset. | Check vent/air intake lengths and blockages / Check fan and control wiring / Replace fan, then control board / Check fuse F2 | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-017, p. 41, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Sensor Open | Sensor Open: Inlet or outlet water temperature sensor disconnected. Manual reset. | Check sensor and wiring / Measure resistance vs tables p. 35 / Replace sensor if needed | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-018, p. 41, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Sensor Shorted | Sensor Shorted: Inlet or outlet water temperature sensor shorted. Manual reset. | Check sensor and wiring / Measure resistance vs tables p. 35 / Replace sensor if needed | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-019, p. 42, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Louver Proving Sw | Louver Proving Sw: Optional remote proving switch not making. Manual reset. | Check function of remote devices / Check for loose/misplaced jumper if no auxiliary switch installed (rest of entry not readable) | SMART SYSTEM | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-020, p. 42, Table 3-4 Fault Messages Displayed on Boiler Interface |
| Gas Pressure SW Open | Gas Pressure SW Open: Low or high gas pressure switch tripped. Manual reset. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-021, pp. 45-50, Table 3G |
| Low Water Cutoff Open | Low Water Cutoff Open: The low water cutoff is not making. Manual reset; verify system full and purged; check jumpers if no device. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-022, pp. 45-50, Table 3G |
| Blocked Drain SW Open | Blocked Drain SW Open: Excessive condensate build-up inside the unit. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-023, pp. 45-50, Table 3G |
| APS Open | APS Open: Blocked flue/inlet pressure switch contacts are open. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-024, pp. 45-50, Table 3G |
| Anti-cycling | Anti-cycling: Call for heat received too quickly after previous call ended. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-025, pp. 45-50, Table 3G |
| Flame Failure Ignition | Flame Failure Ignition: Main burner ignition not proven. Checks: spark electrode/wiring, spark at view port, grounding, gas pressure 4-14 in. w.c., hose gas valve 1 to air inlet, vent/intake, 120 VAC and wiring to gas valve, valve outlet pressure change, flame sensor, burner. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-026, pp. 45-50, Table 3G |
| Flame Out of Sequence 1 | Flame Out of Sequence 1: Flame detector 1 sees flame signal with no flame present. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-027, pp. 45-50, Table 3G |
| Flame Out of Sequence 2 | Flame Out of Sequence 2: Flame detector 2 sees a flame signal from burner 1. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-028, pp. 45-50, Table 3G |
| Flame Failure Running 1 | Flame Failure Running 1: Unit was running and lost the flame signal (burner 1). |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-029, pp. 45-50, Table 3G |
| Flame Failure Running 2 | Flame Failure Running 2: Unit was running and lost the flame signal (burner 2). |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-030, pp. 45-50, Table 3G |
| Gas Valve / Relay Failure 1 | Gas Valve / Relay Failure 1: Main control board did not detect gas valve 1. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-031, pp. 45-50, Table 3G |
| Gas Valve / Relay Failure 2 | Gas Valve / Relay Failure 2: Main control board did not detect gas valve 2. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-032, pp. 45-50, Table 3G |
| Auto Reset High Limit | Auto Reset High Limit: Outlet water temperature exceeded auto reset high limit setting. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-033, pp. 45-50, Table 3G |
| Manual Reset High Limit Open | Manual Reset High Limit Open: Outlet water temperature exceeded high limit setting. Manual reset. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-034, pp. 45-50, Table 3G |
| Fan Speed Low 1 | Fan Speed Low 1: Fan 1 RPM 30% lower than commanded. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-035, pp. 45-50, Table 3G |
| Fan Speed Low 2 | Fan Speed Low 2: Fan 2 RPM 30% lower than commanded. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-036, pp. 45-50, Table 3G |
| Fan Speed High 1 | Fan Speed High 1: Fan 1 RPM 30% higher than commanded. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-037, pp. 45-50, Table 3G |
| Fan Speed High 2 | Fan Speed High 2: Fan 2 RPM 30% higher than commanded. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-038, pp. 45-50, Table 3G |
| Louver Proving Sw Open | Louver Proving Sw Open: An optional remote proving switch is not making. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-039, p. 51, Table 3G |
| Flue Temp High | Flue Temp High: Stack temperature exceeded the boiler's set parameters. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-040, p. 51, Table 3G |
| Delta T High | Delta T High: Temperature rise across the heat exchanger exceeded the set parameters. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-041, p. 51, Table 3G |
| Outlet Temp High | Outlet Temp High: Outlet water temperature has exceeded the maximum outlet water temperature. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-042, pp. 51-52, Table 3G |
| Rem Ctrl Flt | Rem Ctrl Flt: External control is cycling too often. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-043, p. 52, Table 3G |
| Parameters Saved | Parameters Saved: Parameters downloaded from a laptop; main control board must be reset. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-044, p. 52, Table 3G |
| Service Blk | Service Blk: In Service Mode, outlet temperature exceeded 185 F. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-045, p. 52, Table 3G |
| Sensor Open | Sensor Open: Inlet or outlet water temperature sensor disconnected. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-046, p. 53, Table 3G |
| Sensor Shorted | Sensor Shorted: Inlet or outlet water temperature sensor shorted. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-047, p. 53, Table 3G |
| Flue Sensor Open | Flue Sensor Open: Flue sensor disconnected or removed from flue. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-048, p. 53, Table 3G |
| Flue Sensor Shorted | Flue Sensor Shorted: Flue sensor shorted. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-049, p. 53, Table 3G |
| Tank Open | Tank Open: Tank sensor internal limit opened (195 F) or sensor disconnected. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-050, p. 53, Table 3G |
| Blower Proving Switch Open 1 / Proof of Closure Switch | Blower Proving Switch Open 1 / Proof of Closure Switch: Blower proving pressure switch 1 contacts are open. |  | SMART SYSTEM w/CON-X-US | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | secondary | P2-BOIL-LOC-051, p. 53, Table 3G |

## Tables

### Inlet water / system sensor resistance vs temperature (Table 3-2A)

Kind sensor_resistance. Scope: models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked. Status verified. Source P2-BOIL-LOC-004, p. 35, Table 3-2A.

| Temp (F) | Resistance (ohm) |
|---|---|
| 50 | 18780 |
| 68 | 12263 |
| 86 | 8194 |
| 104 | 5592 |
| 122 | 3893 |
| 140 | 2760 |
| 158 | 1990 |
| 176 | 1458 |
| 194 | 1084 |
| 212 | 817 |

Read three times with different prompts; all rows agree. Manual: if resistance does not closely match the table, replace the sensor. Crest 2500-6000 service manual Table 3B prints the same values (one read).

### Outdoor air sensor resistance vs temperature (Table 3-2B)

Kind sensor_resistance. Scope: models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked. Status secondary. Source P2-BOIL-LOC-005, p. 35, Table 3-2B.

| Temp (F) | Resistance (ohm) |
|---|---|
| -50 | 490813 |
| -40 | 336606 |
| -30 | 234196 |
| -20 | 165180 |
| -10 | 118018 |
| 0 | 85362 |
| 10 | 62465 |
| 20 | 46218 |
| 30 | 34558 |
| 40 | 26099 |
| 50 | 19900 |
| 60 | 15311 |
| 70 | 11883 |
| 80 | 9299 |

Values agree across three reads, but the PDF text prints the 118,018 row as '10' (minus sign lost); placed at -10 F by sequence. Confirm on the printed manual before relying on that one row.

### Outlet water sensor (dual element) resistance vs temperature (Table 3-2C): S1a (R/BK and Y wires), S1b (G and Y wires)

Kind sensor_resistance. Scope: models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked. Status verified. Source P2-BOIL-LOC-006, p. 35, Table 3-2C.

| Temp (F) | S1a (ohm) | S1b (ohm) |
|---|---|---|
| 50 | 19553 | 40030 |
| 68 | 12690 | 25030 |
| 86 | 8406 | 16090 |
| 104 | 5715 | 10610 |
| 122 | 3958 | 7166 |
| 140 | 2786 | 4943 |
| 158 | 2004 | 3478 |
| 176 | 1464 | 2492 |
| 194 | 1084 | 1816 |
| 212 | 816 | 1344 |

Full table read once; spot rows (50/104/140/212 F) re-read and agree. Manual notes flue and outlet sensors have two sensing devices in one housing.

### Flue sensor (dual element) resistance vs temperature (Table 3-2D): S3a (W/B and Y wires), S3b (PR and Y wires)

Kind sensor_resistance. Scope: models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked. Status verified. Source P2-BOIL-LOC-007, p. 35, Table 3-2D.

| Temp (F) | S3a (ohm) | S3b (ohm) |
|---|---|---|
| 50 | 40030 | 258500 |
| 68 | 25030 | 125500 |
| 86 | 16090 | 80220 |
| 104 | 10610 | 52590 |
| 122 | 7166 | 35270 |
| 140 | 4943 | 24160 |
| 158 | 3478 | 16870 |
| 176 | 2492 | 12000 |
| 194 | 1816 | 8674 |
| 212 | 1344 | 6369 |

Full table read once; spot rows re-read and agree.

### Boiler pump flow at 20 F rise (Table 6A): 81: 7.5 GPM/24 ft; 106: 9.8/27; 151: 14.0/20; 211: 19.6/29; 286: 26.5/15

Kind specs. Scope: models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked. Status secondary. Source P2-BOIL-LOC-056, p. 38, Table 6A.

| Model | 20F rise GPM | 20F ft head | 25F rise GPM | 25F ft head | 35F rise GPM | 35F ft head |
|---|---|---|---|---|---|---|
| 81 | 7.5 | 24 | 5.9 | 15.0 | 4.2 | 7.3 |
| 106 | 9.8 | 27 | 7.7 | 17.5 | 5.5 | 9.3 |
| 151 | 14.0 | 20 | 11.0 | 12.8 | 7.9 | 9.5 |
| 211 | 19.6 | 29 | 15.5 | 19.0 | 11.0 | 9.1 |
| 286 | 26.5 | 15 | 21.0 | 11.5 | 15.0 | 7.3 |

Single read; boiler-side pump sizing table (flow vs head) for 20/25/35 F rise, with 20 ft piping, 4 elbows, 2 ball valves. Minimum-flow figure FIG. 6-3 is an image and was not readable.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Gas supply pressure (Crest): minimum 4 in. w.c. flowing, maximum 14 in. w.c. lockup or firing (NG and LP) | Min 4 in. w.c. (natural and LP) with gas flowing; max 14 in. w.c. no flow (lockup) or boiler on | models FB*; Crest (2500-6000). models as printed: FBN2500-FBN6000. Source scope: document covers Crest models 2500-6000; Crest 751-2001 and other lines not checked | verified | P2-BOIL-LOC-052, p. 41 |
| spec | Gas supply pressure (Knight per fault table): NG 4-14 in. w.c.; LP 8-14 in. w.c. | natural gas 4-14 in. w.c.; LP 8-14 in. w.c. | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-053, pp. 36-39, Table 3-4 (Gas Pressure SW and Flame Fail Ign entries) |
| note | High altitude: standard Knight sea level to 4,500 ft, derates 4% per 1,000 ft; high-altitude Knight 3,000-12,000 ft, derates 2% per 1,000 ft, different control module and high-altitude label | Standard: 0-4,500 ft, 4%/1,000 ft. High altitude model: 3,000-12,000 ft, 2%/1,000 ft | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-054, p. 7, Notes 5 and 6 |
| note | Pump temperature rise decreases 3% per 1,000 ft elevation; installer must keep system flow at or above boiler minimum flow | 3% per 1,000 ft | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | verified | P2-BOIL-LOC-055, pp. 37-38, Section 6 Hydronic piping, Table 6A notes |
| note | Glycol: use only inhibited propylene glycol formulated for hydronic systems; never automotive antifreeze; ethylene glycol is toxic and can attack gaskets; test system fluid at least yearly | inhibited propylene glycol only; test at least once a year | Knight 81-286; Crest. models as printed: KBN081-KBN286; FBN2500-FBN6000. Source scope: stated in Knight 81-286 I&O and Crest I&O/service manuals; no maximum concentration given in the parts read | verified | P2-BOIL-LOC-057, Knight I&O p. 3 and p. 35; Crest I&O p. 24 |
| spec | Minimum system pressure on T&P gauge 12 psi; makeup water not over 5% of system volume per year | min 12 psi; makeup <= 5%/yr | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | secondary | P2-BOIL-LOC-058, pp. 36-37 |
| setpoint | Freeze protection (pump on / burner on) settings: range -3 to 45 F; burner-on default 37 F | min -3 F, max 45 F; Freeze Protection Burner On default 37 F | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | secondary | P2-BOIL-LOC-059, pp. 20-21 |
| spec | Flame signal at least 10 microamps at high fire | 10 uA minimum at high fire | models KBN081, KBN106, KBN151, KBN211, KBN286, KBL*; Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked | secondary | P2-BOIL-LOC-060, p. 32 |

## Checklist items added

### Lochinvar: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Low water flow test: close outlet isolation valve slowly in Service Mode; control modulates down at 55 F delta T and turns burner off at 60 F delta T** (verified; P2-BOIL-LOC-001). Value: modulate down at delta T 55 F; burner off at delta T 60 F. Steps: 1) Enter Service Mode (thin wire in pinhole below RESET, hold 5 s); boiler goes to full fire. 2) Let inlet/outlet temps stabilize with steady delta T. 3) Slowly close outlet isolation valve. 4) Watch Status Screen inlet, outlet, delta T. 5) At 55 F delta T control reduces firing rate; at 60 F burner turns off = pass. 6) Fully reopen outlet valve and resume operation. Controller: SMART SYSTEM. Applies to: Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked Source: p. 32, Section 2, Test low water flow conditions, steps 6-7.
- [ ] **Low water flow test (Crest): control modulates down at 70 F delta T and turns burner off at 80 F delta T** (verified; P2-BOIL-LOC-002). Value: modulate down at delta T 70 F; burner off at delta T 80 F. Controller: SMART SYSTEM w/CON-X-US. Applies to: Crest (751-6001). models as printed: FBN0751-FBN6001. Source scope: Crest service manuals Rev R (models 2500-6000) and Rev X (models 751-6001, Series 100-101/110-111) both give 70/80 F; other Lochinvar lines not checked Source: p. 40, low water flow test, steps 7-8.

### Lochinvar: manufacturer maintenance (modes: comprehensive)

- [ ] **Clean heat exchanger if flue temperature is more than 54 F above return water temperature** (verified; P2-BOIL-LOC-003). Value: flue temp - return water temp > 54 F = clean HX. Controller: SMART SYSTEM. Applies to: Knight (wall/floor, 81-286). Source scope: document covers Knight models 81-286; other Knight sizes (Knight XL) and other Lochinvar lines not checked Source: p. 28, Table 2-1 maintenance checklist.

