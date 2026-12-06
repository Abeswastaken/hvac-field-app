# Bryant add-on: Packaged rooftop unit, gas heat / electric cooling

Overlay `rtu-gas-electric--bryant` v1.0.0, extends `rtu-gas-electric@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Bryant add-on for Packaged rooftop unit, gas heat / electric cooling: 6 entries read in Bryant documents (6 verified). Known issues apply only to the models named in their scope.

**Matches make:** Bryant.

**Controllers with entries:** IGC red LED.

**Scope:** Families the research looked at for Bryant: Legacy Line 580J (gas/electric RTU, Carrier 48TC equivalent); Bryant residential split AC/HP 2006+ (Carrier 24/25 equivalent). Each entry carries its own model scope; an entry applies only to the models its source covers. Only items read in Bryant-branded documents are here. The Carrier overlay can be added by hand; its items keep Carrier's model scope.

## Coverage

- **sourced:** This overlay: 6 items from 1 document(s): 1 fault / alarm codes, 1 manufacturer checks, 4 setpoints, specs, parameters and notes.
- **sourced:** All Bryant research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): 580J 04-12 HPS/LPS/freeze, NG manifold pressure, 2,000 ft factory limit, IGC Table 8 codes (shared Carrier/Bryant platform; values identical to Carrier 48TC). Bryant residential split 2006+ pressure switches, defrost thermostat/boards, 55 F min ambient, cycle protector.
- **missing:** All Bryant research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Bryant 581J heat pump, 580J 14-28, Bryant furnaces (915/925/926/986/987), Evolution heat pump status codes; Payne not researched separately (no Payne document reached). Bryant 580J altitude orifice Tables 11/12 not on pages read.
- **blocked:** All Bryant research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): manualshive.com Bryant 580J/582J copies (bot check). Search budget exhausted before furnace documents were located.

Documents read:
- Bryant 580J*04--12 Nominal 3 to 10 Tons With Puron (R410A) Refrigerant, Service and Maintenance Instructions, not shown in pages read, not shown, manualsdir.com (copy of Bryant document, page-by-page) <https://www.manualsdir.com/manuals/58340/bryant-580j04-12.html>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| ON / OFF / 1-9 flashes | IGC LED error code list (Table 8) - same codes as Carrier 48TC: ON normal; OFF hardware failure; 1 flash evaporator fan on/off delay modified (not an error, unit keeps running); 2 limit switch fault; 3 flame sense fault; 4 four consecutive limit switch faults; 5 ignition lockout; 6 induced-draft motor fault; 7 rollout switch fault; 8 internal control fault; 9 software lockout | See Carrier IGC items CAR-010..CAR-018 for actions/causes (Bryant Tables 13/14 not read). | IGC red LED | models 580J*04, 580J*05, 580J*06, 580J*07, 580J*08, 580J*09, 580J*12; Bryant Legacy Line 580J. Source scope: Document covers Bryant 580J*04-12 (3-10 ton, R-410A). Values identical to Carrier 48TC SM (CAR-001..003); shared Carrier/Bryant platform. Other Bryant lines not checked. | verified | P2-CARR-BRY-006, p. 28, Table 8 |

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | High pressure switch trip / reset | Trip 630 psig +/- 10 psig when hot; automatic reset at 505 psig | models 580J*04, 580J*05, 580J*06, 580J*07, 580J*08, 580J*09, 580J*12; Bryant Legacy Line 580J. Source scope: Document covers Bryant 580J*04-12 (3-10 ton, R-410A). Values identical to Carrier 48TC SM (CAR-001..003); shared Carrier/Bryant platform. Other Bryant lines not checked. | verified | P2-CARR-BRY-001, p. 22, Protective Devices |
| setpoint | Low pressure switch trip / reset | Trip 54 psig +/- 5 psig; automatic reset at 117 +/- 5 psig | models 580J*04, 580J*05, 580J*06, 580J*07, 580J*08, 580J*09, 580J*12; Bryant Legacy Line 580J. Source scope: Document covers Bryant 580J*04-12 (3-10 ton, R-410A). Values identical to Carrier 48TC SM (CAR-001..003); shared Carrier/Bryant platform. Other Bryant lines not checked. | verified | P2-CARR-BRY-002, p. 22, Protective Devices |
| setpoint | Evaporator freeze protection trip / reset | Trip 30 F +/- 5 F; automatic reset at 45 F | models 580J*04, 580J*05, 580J*06, 580J*07, 580J*08, 580J*09, 580J*12; Bryant Legacy Line 580J. Source scope: Document covers Bryant 580J*04-12 (3-10 ton, R-410A). Values identical to Carrier 48TC SM (CAR-001..003); shared Carrier/Bryant platform. Other Bryant lines not checked. | verified | P2-CARR-BRY-003, p. 22 |
| spec | Natural gas manifold pressure: 3.5 in. wg high fire, 1.7 in. wg low fire (A, C heat types); range 2.0-5.0 in. wg; B type low fire NA | High 3.5, low 1.7, range 2.0-5.0 in. wg | models 580J*04, 580J*05, 580J*06, 580J*07, 580J*08, 580J*09, 580J*12; Bryant Legacy Line 580J. Source scope: Document covers Bryant 580J*04-12 (3-10 ton, R-410A). Values identical to Carrier 48TC SM (CAR-001..003); shared Carrier/Bryant platform. Other Bryant lines not checked. | verified | P2-CARR-BRY-004, p. 23, Table 5 |

## Checklist items added

### Bryant: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Unit is factory set for natural gas below 2,000 ft; above 2,000 ft change orifices per Tables 11/12 (Orifice Replacement section)** (verified; P2-CARR-BRY-005). Applies to: Bryant Legacy Line 580J. Source scope: Document covers Bryant 580J*04-12 (3-10 ton, R-410A). Values identical to Carrier 48TC SM (CAR-001..003); shared Carrier/Bryant platform. Other Bryant lines not checked. Source: p. 23 and p. 28.

