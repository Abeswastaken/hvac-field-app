# Bryant add-on (outdoor unit): Split system air conditioner / heat pump

Overlay `split-ac-hp--bryant` v2.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Bryant add-on for Split system air conditioner / heat pump: 3 entries read in Bryant documents (3 verified). Known issues apply only to the models named in their scope. Phase 3: applies when the outdoor unit's make is Bryant; entries scoped by model are compared with the outdoor unit's model.

**Matches make:** Bryant.

**Unit:** Outdoor unit (component `outdoor`). Make from outdoor.make; model from outdoor.model; controller from outdoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from outdoor.make; model from outdoor.model.

**Controllers with entries:** HK32EA001, HK32EA003.

**Scope:** Families the research looked at for Bryant: Legacy Line 580J (gas/electric RTU, Carrier 48TC equivalent); Bryant residential split AC/HP 2006+ (Carrier 24/25 equivalent). Each entry carries its own model scope; an entry applies only to the models its source covers. Only items read in Bryant-branded documents are here. The Carrier overlay can be added by hand; its items keep Carrier's model scope. Phase 3: this file holds the outdoor unit (condenser / heat pump) entries.

## Coverage

- **sourced:** This overlay: 3 items from 1 document(s): 3 setpoints, specs, parameters and notes.
- **sourced:** All Bryant research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): 580J 04-12 HPS/LPS/freeze, NG manifold pressure, 2,000 ft factory limit, IGC Table 8 codes (shared Carrier/Bryant platform; values identical to Carrier 48TC). Bryant residential split 2006+ pressure switches, defrost thermostat/boards, 55 F min ambient, cycle protector.
- **missing:** All Bryant research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Bryant 581J heat pump, 580J 14-28, Bryant furnaces (915/925/926/986/987), Evolution heat pump status codes; Payne not researched separately (no Payne document reached). Bryant 580J altitude orifice Tables 11/12 not on pages read.
- **blocked:** All Bryant research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): manualshive.com Bryant 580J/582J copies (bot check). Search budget exhausted before furnace documents were located.

Documents read:
- Application Guideline and Service Manual, Residential Air Conditioners and Heat Pumps Using R-22 and Puron Refrigerant (units produced 2006 and later; Bryant model numbering e.g. 187ANA/286ANA), SM01-5 (file name), not shown, shareddocs.com (Carrier document host) <https://www.shareddocs.com/hvac/docs/1009/Public/07/SM01-5.pdf>

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Pressure switches (Puron): LPS (AC) opens ~50 psig; HPS opens ~610 psig (+/-10), closes 420 (+/-25); loss-of-charge (HP) opens 23 (+/-5), closes 55 (+/-5) psig | LPS 50; HPS 610/420; LOC 23/55 psig (Puron) | Bryant residential split AC/HP. models as printed: Bryant residential AC/HP 2006+ (e.g. 187ANA, 286ANA). Source scope: Document covers Bryant-numbered residential split AC/HP produced 2006 and later (R-22 and Puron). Values match the Carrier 2012+ manual except HPS lists only the 610/420 psig switch. | verified | P2-CARR-BRY-020, pp. 13-14 |
| setpoint | Defrost: thermostat closes 30 +/- 3 F, opens 65 +/- 5 F; intervals 30/60/90 (EA001) or 30/60/90/120 (EA003); max defrost 10 min | DFT 30/65 F; max 10 min | Bryant residential split heat pump. models as printed: Bryant residential HP 2006+ with HK32EA001 / HK32EA003. Source scope: Document covers Bryant-numbered residential split AC/HP produced 2006 and later (R-22 and Puron). Values match the Carrier 2012+ manual except HPS lists only the 610/420 psig switch. | verified | P2-CARR-BRY-021, pp. 16-18 |
| spec | Minimum cooling ambient 55 F without accessories; cycle protector 5 +/- 2 min | 55 F; 5 +/- 2 min | Bryant residential split AC/HP. models as printed: Bryant residential AC/HP 2006+. Source scope: Document covers Bryant-numbered residential split AC/HP produced 2006 and later (R-22 and Puron). Values match the Carrier 2012+ manual except HPS lists only the 610/420 psig switch. | verified | P2-CARR-BRY-022, p. 6; p. 12 |

