# Copeland add-on: Commercial refrigeration: walk-in / reach-in

Overlay `refrigeration-walkin-reachin--copeland` v2.0.0, extends `refrigeration-walkin-reachin@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Copeland add-on for Commercial refrigeration: walk-in / reach-in: 67 entries read in Copeland documents (44 verified, 23 secondary). Known issues apply only to the models named in their scope. Phase 3: compressor keys are the condensing unit's; Dixell controller entries are scoped by the controller model (scope_keys), not the compressor model.

**Matches make:** Copeland (also: Emerson Climate Technologies, Copeland Scroll).

**Unit:** Condensing unit (component `condensing_unit`). Make from condensing_unit.compressor_make then condensing_unit.make; model from condensing_unit.compressor_model then condensing_unit.model; controller from controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Entries scoped by another key:** copeland-cp-046 by controller; copeland-cp-047 by controller; copeland-cp-048 by controller; copeland-cp-049 by controller; copeland-cp-050 by controller; copeland-cp-051 by controller; copeland-cp-052 by controller; copeland-cp-053 by controller; copeland-cp-054 by controller; copeland-cp-055 by controller; copeland-cp-056 by controller; copeland-cp-057 by controller; copeland-cp-058 by controller; copeland-cp-059 by controller; copeland-cp-060 by controller; copeland-cp-061 by controller; copeland-cp-062 by controller; copeland-cp-063 by controller; copeland-cp-064 by controller; copeland-cp-065 by controller; copeland-cp-066 by controller; copeland-cp-067 by controller.

**Asset keys read:** make from condensing_unit.compressor_make then condensing_unit.make; model from condensing_unit.compressor_model then condensing_unit.model.

**Controllers with entries:** Oil pressure switch; OPS1 / SENTRONIC+ / electro-mechanical; SENTRONIC+; FD113-ZUK; Comfort Alert; CoreSense Protection; CoreSense Diagnostics 543-0223-00 / 543-0209-00; CoreSense Diagnostics; Dixell XR06CX; Dixell XR70CX.

**Scope:** Families the research looked at for Copeland: Copeland Discus semi-hermetic (2D/3D/4D/6D) with CoreSense Protection; Copeland semi-hermetic (European D-series) oil pressure safety; Copeland Scroll refrigeration ZB/ZS/ZF with CoreSense Diagnostics; Copeland Scroll ZS**KAE refrigeration 1.3-4.5 HP; Comfort Alert (single-phase scroll module); Dixell XR06CX / XR70CX controllers. Each entry carries its own model scope; an entry applies only to the models its source covers. Matched on the compressor make first (asset compressor_make), then the unit make; offered when the controller is a CoreSense, Comfort Alert or Dixell module. Phase 3: Dixell XR06CX / XR70CX entries compare their model list with the asset 'controller' value.

## Coverage

- **sourced:** This overlay: 67 items from 8 document(s): 50 fault / alarm codes, 5 tables, 2 known issues, 1 manufacturer checks, 9 setpoints, specs, parameters and notes.
- **sourced:** All Copeland research (refrigeration-walkin-reachin): Discus CoreSense Protection LED codes, thresholds (oil 7-9 PSID/120 s, discharge 310/267 F, PTC ohms); CoreSense Diagnostics alert codes 1-12 for ZB/ZS/ZF refrigeration scrolls; ZS**KAE pressure control limits, superheat/crankcase differential, discharge 275 F max, crankcase heater table, pump-down short-cycle issue, Scott-T winding note; European D-series OPS settings (bar); FD113 adjustable range; Comfort Alert flash codes 1-9; Dixell XR06CX/XR70CX alarm codes and manual defaults.
- **missing:** All Copeland research (refrigeration-walkin-reachin): Dixell/Copeland NTC resistance table (no Dixell document with a table found before the shared web-search budget ran out); Dixell XR60CX and XR75CX manuals not read (XR60CX GB only on Scribd/manualslib); Copeland Discus CoreSense Diagnostics bulletin (AE8 number not found; only a 2011 presentation without codes); Discus Demand Cooling set points (AE4-1287 copy truncated); US Discus OPS bulletin in psi (only Europe bar values and FD113 range); ZF/ZB K5 application guidelines not read.
- **blocked:** All Copeland research (refrigeration-walkin-reachin): Copeland AE8-1424 Table 2 not present in text extraction of the copeland.com PDF (read from manuals.plus copy instead); AE4-1287 on manualmachine.com truncated (+12 hidden pages); XR60CX GB on scribd.com not read.

Documents read:
- Oil Pressure Safety Control for Semi-Hermetics (Technical Information), D7.8.1/0704-0705/E, Jul-05, media.copeland.com <https://media.copeland.com/af2a4d25-e3a9-4834-ae22-b16b01043bc8/EN_TI_D070801_OilPressureSafety.pdf>
- FD113-ZUK Oil Pressure Safety Control (catalog page), footer R-4899_148_12.16.20, possibly 12/16/20 (footer), d1-live.copeland.com <https://d1-live.copeland.com/documents/fd113-zuk-oil-pressure-safety-control-catalog-en-us-1568804.pdf>
- Comfort Alert status LED / troubleshooting sticker, 2006ECT-54 R7, R7, 6/09, d1-live.copeland.com <https://d1-live.copeland.com/documents/comfort-alert-troubleshooting-guide-en-2884896.pdf>
- CoreSense Protection for Copeland Discus Compressors, AE8-1367, R6, August 2018, industrialstores.com (distributor copy of Emerson bulletin) <https://www.industrialstores.com/media/industrialstores/product/attachments/CopelandCoreSenseProtectionModuleTechnicalDatasheet.pdf>
- CoreSense Diagnostic Modules for Copeland Scroll Refrigeration Compressors, AE8-1424, not stated, October 2017, d1-live.copeland.com (Table 2 missing from text extraction); manuals.plus reproduction for Table 2 <https://d1-live.copeland.com/documents/ae-bulletin-ae81424-coresense-diagnostics-for-copeland-scroll-compressors-en-us-5245874.pdf ; table read from https://manuals.plus/m/e1b01100f190ca6132795cba12eda54f3ae1a7adea0a40f78c06906ce6e2797b>
- Application Guidelines for ZS**KAE Refrigeration Copeland Scroll Compressors 1.3-4.5 HP, AE4-1387, R7, March 2015, webapps2.copeland.com <https://webapps2.copeland.com/ci/zska/ae1387.pdf>
- XR06CX Digital Controller with Defrost and Fans Management, 1592020160 XR06CX GB, r1.2, 27.07.2015, webapps.emerson.com <https://webapps.emerson.com/Dixell/Content/Pages/Manuals/E-CLASS/XR06CX/XR06CX-GB.pdf>
- XR70CX Digital Controller with Defrost and Fans Management, 1592020070 XR70CX GB, r1.3, 27.03.2015, webapps.emerson.com <https://webapps.emerson.com/Dixell/Content/Pages/Manuals/XR-CX/XR70CX/XR70CX-GB.pdf>

## Known issues (only on the models named)

### Pump-down short cycling on ZS09-ZS33KAE; use 3-minute time delay

- **Applies to:** Document limits this to ZS09KAE through ZS33KAE. Known on the models listed in the source; not documented for other Copeland models in the documents read. Models: ZS09KAE*, ZS11KAE*, ZS13KAE*, ZS15KAE*, ZS19KAE*, ZS21KAE*, ZS26KAE*, ZS29KAE*, ZS33KAE*.
- **What:** Pump-down short cycling on ZS09-ZS33KAE; use 3-minute time delay Read twice.
- **Checks:** 1) Check low-pressure control location and setting (close differential increases short cycling) 2) Add 3-minute time delay if short cycling cannot be avoided
- **Status:** verified. **Source:** P2-REFR-CP-042, p. 5

### ZS09-19KAE three-phase motors (TFD/TFE/TF7/TF5) use Scott-T connection: winding resistances unequal by design

- **Applies to:** ZS09-19KAE-(TFD, TFE, TF7, TF5) only. Known on the models listed in the source; not documented for other Copeland models in the documents read. Models: ZS09KAE-TFD, ZS09KAE-TFE, ZS19KAE-TF5, ZS*KAE-TF7.
- **What:** ZS09-19KAE three-phase motors (TFD/TFE/TF7/TF5) use Scott-T connection: winding resistances unequal by design models list is a glob approximation of 'ZS09-19KAE-(TFD, TFE, TF7, TF5)'.
- **Checks:** 1) Compare winding readings with the two published resistance values before condemning
- **Status:** verified. **Source:** P2-REFR-CP-043, p. 8, NOTICE

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| ALERT 1 flash | Long Run Time / Low Refrigerant Charge | Low charge / Evaporator blower not running / Frozen evaporator coil / Faulty metering device / Dirty condenser coil / Liquid line restriction / Faulty thermostat / Second-stage wiring | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-005, sticker |
| ALERT 2 flash | System Pressure Trip / High Refrigerant Charge | High head pressure (overcharge, non-condensables) / Poor condenser airflow / Condenser fan not running / Return duct leakage | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-006, sticker |
| ALERT 3 flash | Short Cycling | Intermittent thermostat demand / Defective time delay relay or control board / If high pressure switch present, see code 2 | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-007, sticker |
| ALERT 4 flash | Locked Rotor | Failed run capacitor / Low line voltage / Excess liquid refrigerant in compressor / Seized bearings (check oil level) | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-008, sticker |
| ALERT 5 flash | Open Circuit | Disconnect/breaker/fuse open / Contactor failed open / Manual-reset high pressure switch open / Open supply wiring / Long protector reset in extreme ambient / Damaged windings | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-009, sticker |
| ALERT 6 flash | Open Start Circuit | Failed run capacitor / Open wiring at S terminal / Damaged start winding | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-010, sticker |
| ALERT 7 flash | Open Run Circuit | Open wiring at R terminal / Damaged run winding | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-011, sticker |
| ALERT 8 flash | Welded Contactor | Contactor failed closed / Thermostat demand signal not connected to module (disabled on 543-0010-01 and 943-0010-01) | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-012, sticker |
| ALERT 9 flash | Low Voltage (control circuit < 17 VAC) | Overloaded control transformer / Low line voltage | Comfort Alert | Comfort Alert (single-phase). Source scope: Comfort Alert sticker 2006ECT-54 R7 (part numbers 543-0010-01, 943-0010-01, 543-0012-00 cited); single-phase module (S/R circuits). Not a 3-phase commercial module. | verified | P2-REFR-CP-013, sticker |
| Green 1 flash | Low oil pressure warning: Low oil pressure detected for over 2 s; compressor may keep running; clears after 2 s of good oil pressure |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-014, Tables 3-6 |
| Green 3 flashes | Discharge temperature probe open/disconnected: Warning; clears when valid probe data read for over 2 s |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-015, Tables 3-6 |
| Green 4 flashes | Current sensor disconnected: Warning; clears when sensor connected for over 2 s |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-016, Tables 3-6 |
| Green 5 flashes | Communication error with E2 (also E2 config mismatch): Warning; clears when valid message received from rack controller |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-017, Tables 3-6 |
| Yellow 2 flashes | Motor protector trip (motor sensors overheated): Trip; off at least 2 min and until sensors cool |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-018, Tables 3-6 |
| Yellow 3 flashes | Discharge temperature trip (probe above 310 F): Trip; off at least 2 min and until compressor cools (restart about 267 F) |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-019, Tables 3-6 |
| Red 1 flash | Low oil pressure lockout: Two minutes of accumulated run time with insufficient oil pressure (< 7-9 PSID); manual/remote reset or power cycle |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-020, Tables 3-6 |
| Red 3 flashes | Discharge temperature lockout: Probe above 310 F with discharge temp lockout enabled in rack controller; reset required |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-021, Tables 3-6 |
| Solid red | Module failure lockout: Highest priority event |  | CoreSense Protection | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6: Discus 2D, 3D, 4D, 6D with CoreSense Protection. Solid green = normal running/off. | secondary | P2-REFR-CP-022, Tables 3-6 |
| Alert 1 | High Discharge Temp: High Discharge Temp - see diagram for setting. Protection shutdown (default): Yes; off time: 20 Min.; consecutive detections until lockout: 4. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-025, Table 2 |
| Alert 2 | Excess System Limit Trips: Excess System Limit Trips - 4 consecutive system limit trips having 1-15 min runtime each. Protection shutdown (default): Yes; off time: 5 Min.; consecutive detections until lockout: No Lockout. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-026, Table 2 |
| Alert 3 | Excessive Demand Cycling: Excessive Demand Cycling - Default is 240 cycles per 24 hr. period. Protection shutdown (default): No; off time: -; consecutive detections until lockout: -. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-027, Table 2 |
| Alert 4 | Locked Rotor: Locked Rotor. Protection shutdown (default): Yes; off time: 20 Min.; consecutive detections until lockout: 4. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-028, Table 2 |
| Alert 5 | Compressor did not start within allotted time: Compressor did not start within allotted time. Protection shutdown (default): No; off time: -; consecutive detections until lockout: -. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-029, Table 2 |
| Alert 6 | Phase Loss Detected: Phase Loss Detected. Protection shutdown (default): Yes; off time: 20 Min.; consecutive detections until lockout: 10. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-030, Table 2 |
| Alert 7 | Reversed Phase Detected: Reversed Phase Detected. Protection shutdown (default): Yes; off time: Until Module Is Reset; consecutive detections until lockout: 1. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-031, Table 2 |
| Alert 8 | Welded Contactor: Welded Contactor - Current detected without demand. Protection shutdown (default): No; off time: -; consecutive detections until lockout: -. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-032, Table 2 |
| Alert 9 | Low Module Voltage: Low Module Voltage. Protection shutdown (default): Yes; off time: 5 Min.; consecutive detections until lockout: No Lockout. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-033, Table 2 |
| Alert 10 | Module Communications Error: Module Communications Error. Protection shutdown (default): No; off time: -; consecutive detections until lockout: -. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-034, Table 2 |
| Alert 11 | Discharge Temperature Sensor Error: Discharge Temperature Sensor Error. Protection shutdown (default): No; off time: -; consecutive detections until lockout: -. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-035, Table 2 |
| Alert 12 | Current Transducer Error: Current Transducer Error. Protection shutdown (default): No; off time: -; consecutive detections until lockout: -. |  | CoreSense Diagnostics 543-0223-00 / 543-0209-00 | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424 (Oct 2017): 2-4 HP ZB*KC/ZS*K4, 4-7.5 HP ZB*KC/ZF*K4/KVE (panel module 543-0223-00); 7.5-15 HP ZB*K5/ZF*K5 (543-0209-00). LED: green flash = alert no shutdown; yellow flash = trip, auto reset after off time; red flash = lockout, power-cycle reset. | secondary | P2-REFR-CP-036, Table 2 |
| P1 | Room probe failure: Room probe failure; outputs: Compressor output according to Cy and Cn | Check connections before replacing the probe | Dixell XR06CX | models XR06CX*; Dixell XR06CX. Source scope: XR06CX manual r1.2 (2015). | verified | P2-REFR-CP-046, Alarm signalling |
| P2 | Evaporator probe failure: Evaporator probe failure; outputs: Defrost end is timed | Check connections before replacing the probe | Dixell XR06CX | models XR06CX*; Dixell XR06CX. Source scope: XR06CX manual r1.2 (2015). | verified | P2-REFR-CP-047, Alarm signalling |
| HA | Maximum temperature alarm: Maximum temperature alarm; outputs: Outputs unchanged |  | Dixell XR06CX | models XR06CX*; Dixell XR06CX. Source scope: XR06CX manual r1.2 (2015). | verified | P2-REFR-CP-048, Alarm signalling |
| LA | Minimum temperature alarm: Minimum temperature alarm; outputs: Outputs unchanged |  | Dixell XR06CX | models XR06CX*; Dixell XR06CX. Source scope: XR06CX manual r1.2 (2015). | verified | P2-REFR-CP-049, Alarm signalling |
| EA | External alarm: External alarm; outputs: Outputs unchanged |  | Dixell XR06CX | models XR06CX*; Dixell XR06CX. Source scope: XR06CX manual r1.2 (2015). | verified | P2-REFR-CP-050, Alarm signalling |
| CA | Serious external alarm: Serious external alarm; outputs: All outputs OFF |  | Dixell XR06CX | models XR06CX*; Dixell XR06CX. Source scope: XR06CX manual r1.2 (2015). | verified | P2-REFR-CP-051, Alarm signalling |
| dA | Door Open: Door Open; outputs: Compressor and fans restarts |  | Dixell XR06CX | models XR06CX*; Dixell XR06CX. Source scope: XR06CX manual r1.2 (2015). | verified | P2-REFR-CP-052, Alarm signalling |
| P1 | Room probe failure: Room probe failure; outputs: Compressor follows Con/CoF | Check connections before replacing the probe | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-053, Section 14 Alarm signals |
| P2 | Evaporator probe failure: Evaporator probe failure; outputs: Defrost end is timed | Check connections before replacing the probe | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-054, Section 14 Alarm signals |
| P3 | Third probe failure: Third probe failure; outputs: Outputs unchanged | Check connections before replacing the probe | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-055, Section 14 Alarm signals |
| P4 | Fourth probe failure: Fourth probe failure; outputs: Outputs unchanged | Check connections before replacing the probe | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-056, Section 14 Alarm signals |
| HA | Maximum temperature alarm: Maximum temperature alarm; outputs: Outputs unchanged |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-057, Section 14 Alarm signals |
| LA | Minimum temperature alarm: Minimum temperature alarm; outputs: Outputs unchanged |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-058, Section 14 Alarm signals |
| HA2 | Condenser high temperature: Condenser high temperature; outputs: Depends on AC2 |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-059, Section 14 Alarm signals |
| LA2 | Condenser low temperature: Condenser low temperature; outputs: Depends on bLL |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-060, Section 14 Alarm signals |
| dA | Door open: Door open; outputs: Compressor and fans restart |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-061, Section 14 Alarm signals |
| EA | External alarm: External alarm; outputs: Outputs unchanged |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-062, Section 14 Alarm signals |
| CA | Serious external alarm (i2F=bAL) or pressure switch alarm (i2F=PAL): Serious external alarm (i2F=bAL) or pressure switch alarm (i2F=PAL); outputs: All outputs off; PAL clears only by power cycle |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-063, Section 14 Alarm signals |
| rtc | Real time clock alarm: Real time clock alarm; outputs: Alarm output on; defrosts follow idF; set clock |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-064, Section 14 Alarm signals |
| rtF | Real time clock board failure: Real time clock board failure; outputs: Alarm output on; defrosts follow idF; contact service |  | Dixell XR70CX | models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual r1.3 (2015). | verified | P2-REFR-CP-065, Section 14 Alarm signals |

## Tables

### Oil pressure safety device settings

Kind specs. Scope: models DLH*, D2S*, D3S*, D4S*, D6S*, D6T*, D8S*, D9R*, D9T*; Copeland semi-hermetic (European D-series). Source scope: Copeland Europe semi-hermetics DLH, D2-D8 (approved switch list), D9R/T named in figures.. Status verified. Source P2-REFR-CP-002, Table 1, Sections 3-4.

| Device | Cut-out (bar) | Cut-in (bar) | Time delay (s) | Reset |
|---|---|---|---|---|
| OPS1 | 0.63 +/- 0.15 | 0.95 +/- 0.15 | 120 | Manual |
| SENTRONIC+ | 0.55 +/- 0.1 | 0.90 +/- 0.1 | 120 +/- 15 | Manual |
| Electro-mechanical switch | 0.63 +/- 0.14 | 0.90 +/- 0.1 | 120 +/- 15 | Manual |

Converted approx.: 0.55 bar = 8.0 psi, 0.63 bar = 9.1 psi, 0.90 bar = 13.1 psi, 0.95 bar = 13.8 psi. Read twice, consistent. SENTRONIC+ accumulates low-pressure time; 4 min good pressure resets timer.

### Pressure control limits (low minimum / high maximum) by refrigerant

Kind setpoints. Scope: models ZS09KAE*, ZS11KAE*, ZS13KAE*, ZS15KAE*, ZS19KAE*, ZS21KAE*, ZS26KAE*, ZS29KAE*, ZS33KAE*; Copeland Scroll ZS**KAE. Source scope: AE4-1387 R7 (Mar 2015): ZS09-ZS33KAE refrigeration scrolls 1.3-4.5 HP only.. Status verified. Source P2-REFR-CP-038, p. 11, Table 5.

| Refrigerant | Low (min.) | High (max.) |
|---|---|---|
| R-404A/R-507 | 8 psig | 450 psig |
| R-134a | 4 psig | 340 psig |
| R-22 | 17 psig | 425 psig |
| R-407A/R-448A/R-449A | 6 psig | 428 psig |
| R-407C | 1 in Hg | 425 psig |

Low row read twice (consistent); high row read once (second read only).

### Crankcase heater required above charge limit: ZS09-19KAE 8 lb (40 W), ZS21-33KAE 10 lb (70 W)

Kind specs. Scope: models ZS09KAE*, ZS11KAE*, ZS13KAE*, ZS15KAE*, ZS19KAE*, ZS21KAE*, ZS26KAE*, ZS29KAE*, ZS33KAE*; Copeland Scroll ZS**KAE. Source scope: AE4-1387 R7 (Mar 2015): ZS09-ZS33KAE refrigeration scrolls 1.3-4.5 HP only.. Status verified. Source P2-REFR-CP-041, pp. 4, 10 (Tables 2-3).

| Models | Charge limit (lb) | Heater W | Volts available |
|---|---|---|---|
| ZS09-19KAE | 8 | 40 | 120/240/480 |
| ZS21-33KAE | 10 | 70 | 120/240/480/575 |

Read twice, consistent. Expected amps ~ W / V.

### XR70CX manual default parameters (units C unless noted)

Kind parameters. Scope: models XR70CX*; Dixell XR70CX. Source scope: XR70CX manual defaults only; units leaving an OEM (e.g. condensing unit or case maker) are usually pre-programmed differently. Read the controller.. Status verified. Source P2-REFR-CP-066, Section 17 Default setting values.

| Label | Name | Range | Default |
|---|---|---|---|
| SEt | Set point | LS to US | -5.0 C |
| HY | Differential | 0.1-25.5 C / 1-45 F | 2.0 |
| AC | Anti-short cycle delay | 0-50 min | 1 |
| Con | Compressor ON time with faulty probe | 0-255 min | 15 |
| CoF | Compressor OFF time with faulty probe | 0-255 min | 30 |
| tdF | Defrost type | EL; in | EL |
| dtE | Defrost termination temperature | -55 to 50.0 C / -67 to 122 F | 8 (C) |
| idF | Interval between defrost cycles | 0-120 h | 6 |
| MdF | Maximum length for defrost | 0-255 min | 30 |
| dSd | Start defrost delay | 0-255 min | 0 |
| Fdt | Draining (drip) time | 0-255 min | 0 |
| dPo | First defrost after start-up | n; Y | n |
| FnC | Fan operating mode | C-n; o-n; C-Y; o-Y | o-n |
| Fnd | Fan delay after defrost | 0-255 min | 10 |
| FSt | Fan stop temperature | -55 to 50.0 C / -67 to 122 F | 2 (C) |
| ALU | Maximum temperature alarm | Rel 0-50 C; AbS ALL-150 C | 110.0 |
| ALL | Minimum temperature alarm | Rel 0-50 C; AbS -100 C-ALU | -50.0 |
| AFH | Alarm recovery differential | 0.1-25.5 C / 1-45 F | 1.0 |
| ALd | Temperature alarm delay | 0-255 min | 15 |
| dAo | Temperature alarm delay at start-up | 0.0-24h00 | 1.3 (1 h 30 min) |
| nPS | Number of pressure switch activations | 0-15 | 15 |
| PbC | Kind of probe | PtC; ntC | ntC |

Read twice, consistent. CF default is C, so dtE 8 = 46 F (converted), FSt 2 = 36 F (converted). Probe: NTC -40 to 110 C or PTC -100 to 150 C.

### XR06CX manual default parameters

Kind parameters. Scope: models XR06CX*; Dixell XR06CX. Source scope: XR06CX manual defaults; OEM programming may differ.. Status secondary. Source P2-REFR-CP-067, Default setting values.

| Label | Name | Range | Default |
|---|---|---|---|
| Hy | Differential | 0.1-25 C / 1-45 F | 2.0 C / 4 F |
| AC | Anti-short cycle delay | 0-50 min | 1 |
| Cy | Compressor ON time faulty probe | 0-99 min | 15 |
| Cn | Compressor OFF time faulty probe | 0-99 min | 30 |
| Ad | Temperature alarm delay | 0-99 min | 15 |
| dA | Exclusion of temperature alarm at startup | 0-99 min | 90 |
| td | Defrost type | EL - in | EL |
| dE | Defrost termination temperature | -55-50 C / -67-99 F | 8.0 C / 46 F |
| id | Interval between defrost cycles | 0-99 h | 6 |
| Md | Maximum length for defrost | 0-99 min | 30 |
| Fd | Fans delay after defrost | 0-99 min | 10 |
| FS | Fans stop temperature | -55-50 C / -67-99 F | 2.0 C / 36 F |
| FC | Fans operating mode | cn-on-cY-oY | on |

Read once; manual itself is inconsistent on id units (minutes in section 7, hours in table).

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Net oil pressure normal range and trip point | Normal 1.05-4.2 bar above crankcase; switch should trip below 0.63 bar differential after 120 s | models DLH*, D2S*, D3S*, D4S*, D6S*, D6T*, D8S*, D9R*, D9T*; Copeland semi-hermetic (European D-series). Source scope: Copeland Application Engineering Europe document; covers DLH, D2S-D8S, D9R/T. US Discus models not named. | verified | P2-REFR-CP-001, Section 1-2 |
| spec | FD113-ZUK oil pressure safety: 4-65 psid adjustable, time delay 20-150 s (factory 120 s), manual reset | 4-65 psid; 20-150 s, factory 120 s; timer stop 3 psid above timer start | Source scope: Copeland/White-Rodgers FD113-ZUK (item 097456); approved for DLH, D2-D8 in D7.8.1 Table 2 (as FD 113 ZU). Specific cut-out for a given compressor not given here. | verified | P2-REFR-CP-004, Specifications |
| setpoint | CoreSense Protection thresholds: oil < 7-9 PSID for 120 s accumulated = lockout; discharge trip > 310 F, restart ~267 F | Oil: < 7-9 PSID, 120 s accumulated. Discharge temp: trip > 310 F, restart approx. 267 F. | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6 Discus 2D-6D. | verified | P2-REFR-CP-023, Oil pressure / discharge temperature sections |
| setpoint | Motor PTC trip/reset resistance | FS_/ES_ motors and 4D/6D: trip > 13 kohm, reset < 3.2 kohm after 5 min off. AWX/M/D motors: trip > 4.5 kohm, reset < 2.75 kohm after 5 min off. | models 2D*, 3D*, 4D*, 6D*; Copeland Discus with CoreSense Protection. Source scope: AE8-1367 R6 Discus 2D-6D by motor code. | verified | P2-REFR-CP-024, Motor protection section |
| spec | CoreSense Diagnostics module power 110-230 VAC (85-265 VAC range); current not accurate below 1 A (2-7.5 HP) / 3 A (7.5-15 HP) | 85-265 VAC 50/60 Hz; min accurate current 1 A / 3 A | models ZB*KC, ZS*K4, ZF*K4, ZF*KVE, ZB*K5, ZF*K5; Copeland Scroll refrigeration with CoreSense Diagnostics. Source scope: AE8-1424. | verified | P2-REFR-CP-037, Specifications |
| setpoint | Minimum 20 F suction superheat 6 in. from suction valve; crankcase-to-saturated suction difference min 50 F (not below 25 F, max 2 min below 50 F in transitions) | 20 F min superheat; 50 F min crankcase differential | models ZS09KAE*, ZS11KAE*, ZS13KAE*, ZS15KAE*, ZS19KAE*, ZS21KAE*, ZS26KAE*, ZS29KAE*, ZS33KAE*; Copeland Scroll ZS**KAE. Source scope: AE4-1387 R7 (Mar 2015): ZS09-ZS33KAE refrigeration scrolls 1.3-4.5 HP only. | verified | P2-REFR-CP-039, p. 4 |
| setpoint | Discharge line thermostat keeps discharge line below 275 F maximum; mount ~6 in. from discharge tube outlet | 275 F max | models ZS09KAE*, ZS11KAE*, ZS13KAE*, ZS15KAE*, ZS19KAE*, ZS21KAE*, ZS26KAE*, ZS29KAE*, ZS33KAE*; Copeland Scroll ZS**KAE. Source scope: AE4-1387 R7 (Mar 2015): ZS09-ZS33KAE refrigeration scrolls 1.3-4.5 HP only. | verified | P2-REFR-CP-040, p. 5 |
| note | Internal pressure relief opens at 375-450 psi discharge-to-suction differential; not approved for racks; never run in deep vacuum |  | models ZS09KAE*, ZS11KAE*, ZS13KAE*, ZS15KAE*, ZS19KAE*, ZS21KAE*, ZS26KAE*, ZS29KAE*, ZS33KAE*; Copeland Scroll ZS**KAE. Source scope: AE4-1387 R7 (Mar 2015): ZS09-ZS33KAE refrigeration scrolls 1.3-4.5 HP only. | verified | P2-REFR-CP-044, pp. 5-7 |
| spec | ZS29KAE-PFV and ZS33KAE-PFV not qualified for full +/-10% voltage range |  | models ZS29KAE-PFV, ZS33KAE-PFV; Copeland Scroll ZS**KAE. Source scope: Only these two models per Table 8 note. | secondary | P2-REFR-CP-045, p. 11, Table 8 note |

## Checklist items added

### Copeland: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **SENTRONIC+ shutdown test: power off, remove sensor connection, power on; L-M opens and L-A closes after 2 min +/- 15 s** (verified; P2-REFR-CP-003). Steps: 1) Turn off power. 2) Remove sensor connection. 3) Turn on power. 4) After 2 min +/- 15 s: L-M open, L-A closed. 5) Sensor check: infinity with compressor stopped, 0 ohm running with sufficient oil pressure. 6) Hold reset no longer than 2 s (OPS bypassed while pressed). Controller: SENTRONIC+. Applies to: Copeland semi-hermetic (European D-series). Source scope: SENTRONIC+ module per Copeland Europe document. Source: Section 3.

