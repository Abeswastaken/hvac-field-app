# Rheem add-on (outdoor unit): Split system air conditioner / heat pump

Overlay `split-ac-hp--rheem` v2.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Rheem add-on for Split system air conditioner / heat pump: 10 entries read in Rheem documents (3 verified, 7 secondary). Known issues apply only to the models named in their scope. Phase 3: applies when the outdoor unit's make is Rheem; entries scoped by model are compared with the outdoor unit's model.

**Matches make:** Rheem (also: Ruud, Rheem Manufacturing).

**Unit:** Outdoor unit (component `outdoor`). Make from outdoor.make; model from outdoor.model; controller from outdoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from outdoor.make; model from outdoor.model.

**Controllers with entries:** Inverter drive board / VSODC; Outdoor control board; VSODC / EcoNet.

**Scope:** Families the research looked at for Rheem: Renaissance RKNL (package gas/electric, 6-12.5 ton); RGEC package gas/electric 3-6 ton; EcoNet communicating gas heat (residential package units; IFC alarm set ending _F); EcoNet inverter outdoor units (drive board + VSODC); RA20 variable-speed AC with EcoNet; RQNL/RQPL package heat pump 2-4 ton; Renaissance RKKN 6 ton package gas/electric; R801T 80% single-stage furnace, Ultra Low NOx version; R802V / 80MDV two-stage communicating 80% furnace; RLNL-C / RLNL-H Commercial Classic 15-25 ton package AC (gas variants RLNL? not confirmed); Single package heat pump (2008). Each entry carries its own model scope; an entry applies only to the models its source covers. Ruud is matched as an alias. No Ruud-branded document was read; some Rheem documents print a brand-letter placeholder in the model number. Phase 3: this file holds the outdoor unit (condenser / heat pump) entries; gas furnace entries (from furnace-gas--rheem) are in split-ac-hp--rheem-furnace.

## Coverage

- **sourced:** This overlay: 10 items from 2 document(s): 7 fault / alarm codes, 1 tables, 1 manufacturer checks, 1 setpoints, specs, parameters and notes.
- **sourced:** All Rheem research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU gas/electric: Renaissance RKKN 6 ton and RKNL 7.5-12.5 ton IFC flash codes 1-5 (two docs agree), lockout/reset, sequence timings (model-specific), gas pressures, 4%/1,000 ft derate, HPS 610 psig, subcooling charge method; RGEC 3-6 ton gas pressures and altitude warning; RLNL-C/H RTU-C controller description, HPS 610, ambient limits, freeze sensors; EcoNet residential-package gas-heat alarm list (38 codes). RTU heat pump: RQNL/RQPL and RQRM/RQPM/RQNM demand defrost (LED table, 70 F termination w/ jumper options, 14 min max, 34 min/35 F initiation, 6 h backup), HPS 610/420, LPS 15/40, coil sensor ~30k ohm at 35 F, TEST pin procedure. Split AC/HP: RA20 EcoNet charging (charge mode, subcool per chart, 55 F min, 15 ft factory line, oz/ft table). Furnace: R802V/80MDV manifold high/low fire NG+LP, supply ranges, 4%/1,000 ft derate, LP orifice-by-altitude table; R801T Ultra Low NOx: max 2,000 ft, NG only; EcoNet IFC detail for T045_F, A022_F.
- **sourced:** Heat pump airflow research: Duct design basis 400 scfm per nominal ton of cooling (0.2 in. w.c. max drop).
- **unverified:** All Rheem research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included as unverified. Several EcoNet portal detail pages (drive-board A9xx_O codes, A033_F, A013_F, A003_O) and some RKKN timings/charging are marked secondary because they were read once or the text was partly garbled.
- **missing:** All Rheem research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU-C (ClearControl) alarm list; Renaissance unit control board / Clear Control fault codes; commercial Renaissance heat pump (RLPN/RLQN, RKPN) defrost data; RGEC/RGED alarm code list (M.2); economizer controller checks; EcoNet outdoor (VSODC) status/diagnostic code tables and coil/ambient/discharge thermistor resistance tables for RA14-RA20/RP14-RP20; furnace IFC LED/7-segment code tables for R96V, R95T, R801T, R92P (all in back half of IOMs); igniter specs; furnace pressure switch setpoints and high-altitude pressure switch kits; NG orifice table for R802V (row labels not alignable); Rheem/Ruud service bulletins (none found - rheem.com tech-bulletin pages are water-heater focused); Ruud-branded document copies; WeatherKing / Sure Comfort.
- **missing:** Heat pump airflow research: No Rheem HP heating CFM/ton found.
- **blocked:** All Rheem research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Truncated by fetch length limit (diagnostics not reached): RKNL 92-23577-80-06 (stops p. 20), RGEC 92-106691-01-02 (stops ~p. 38 of 115), RA20 92-104921-12-07 (stops p. 30; codes pp. 40-66), RP17 92-105074-05-08, RP14AZ 92-104921-26-05, RP14 92-105074-04-15, R801T 92-24161-164-01 (codes pp. 30-41), RGFG 92-24161-104-01 and RGFE/RGGE/RGJF 92-24161-75-04 (codes pp. 74-105), RLNL/RLPL 92-23577-76-05. Refused: manualslib.com (IP blocked) e.g. https://www.manualslib.com/manual/836282/Rheem-Rknl-13-Seer-Series.html ; manualshive.com (Anubis bot wall) e.g. https://manualshive.com/en/manual/rheem/rkkl-series/1451284?page=44 ; Gemaire client errors on https://resource.gemaire.com/is/content/Watscocom/Gemaire/rheem_rknl-b151dl15edng_article_4901791418379922_en_ii.pdf , rheem_racczr060ajt000aaaa0 II and rheem_rgedzr090-120_ii.pdf. MyRheem A011_F detail page loaded blank.

Documents read:
- MyRheem Portal - Inverter Drive Board Alerts (EcoNet / VSODC outdoor flash codes), portal page econet_ev2alarms, accessed 2026-12-06, my.rheem.com <https://my.rheem.com/static/private/portal/2a021b82-acf9-4453-a326-38bb0ff95d8f.html>
- Variable Speed R-410A Air Conditioning Outdoor Units (-)A20 with EcoNet - Installation Instructions, 92-104921-12-07, Rev 07, tables marked Rev. 11/15, abrwholesalers.com (distributor) <https://abrwholesalers.com/assets/product/documents/Rheem/RA20/InstallationInstructions_92-104921-12-07_Rev07.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| 1 red flash / A921_O / VSODC 16 | Drive board red LED 1 flash = A921_O PFC temp sensor open (VSODC code 16): Drive-internal PFC temperature sensor reads open or extremely cold (very high resistance). | Confirm at EcoNet thermostat or drive upper-right LEDs (red flashes once) / Hard reset: power down indoor and outdoor, restore / If it persists, replace the drive | Inverter drive board / VSODC | EcoNet inverter outdoor units. models as printed: EcoNet inverter outdoor units (unnamed). Source scope: Rheem portal 'Inverter Drive Board Alerts'; names no models. | secondary | P2-RHEE-RHM-023, detail page linked from '1 Red' |
| A003_O | A003_O fan model data error: board has no/wrong model data, unit will not run: Outdoor control has no model data or data does not match; unit won't run in any mode. Typical after board replacement. | Contractor app > Service > Bluetooth Service and Repair > 'I do not see my product' > Enter Manually / Scan control-box QR or enter serial; enter outdoor fan motor part no. if prompted (vertical cube units usually start '51-') / Follow power-cycle prompts and let app download model data | Outdoor control board | EcoNet inverter outdoor units. models as printed: EcoNet outdoor units (unnamed; one step mentions vertical cube units). Source scope: Rheem portal; names no models. | secondary | P2-RHEE-RHM-024, detail page A003_O |
| T901_O | T901_O Inverter fault - compressor overcurrent (VSODC 15; drive 1 yellow, 3 yellow or 4 red flashes): Drive sees high current on start: liquid/oil-locked scroll (off-cycle migration), gross overcharge, seized/damaged or grounded compressor. | Power off ODU+IDU, wait >= 1 min for drive LEDs to go out; disconnect U/V/W and check compressor for ground / Belly-band crankcase heater ~1 in. off shell bottom at line voltage; watch for sweating/frost; when it stops, call for operation and then check charge/airflow / If still no start: swap two of U/V/W to reverse briefly / If it runs reversed, restore wiring and retest; still no run = replace compressor; runs = check for gross overcharge | Inverter drive board / VSODC | EcoNet inverter outdoor units. models as printed: EcoNet inverter outdoor units (unnamed). Source scope: Rheem MyRheem portal 'Inverter Drive Board Alerts' detail page; names no models (EcoNet variable-speed outdoor units with VSODC). VSODC 15/16 are shared by several faults - confirm the A/T code at the EcoNet stat or drive LEDs. | secondary | P2-RHEE-RHM-061, portal detail page T901_O |
| A910_O | A910_O Lost rotor position (VSODC 15; drive yellow 2 flashes): Feedback shows drive not controlling compressor speed. | Verify U/V/W wiring: W = black, V = red, U = yellow to compressor / Check molded plug on compressor harness both ends / Compare winding resistance U-V, V-W, W-U for consistency / If grossly overcharged/flooded, remove charge to test, then recharge properly / Last: consider tight compressor | Inverter drive board / VSODC | EcoNet inverter outdoor units. models as printed: EcoNet inverter outdoor units (unnamed). Source scope: Rheem MyRheem portal 'Inverter Drive Board Alerts' detail page; names no models (EcoNet variable-speed outdoor units with VSODC). VSODC 15/16 are shared by several faults - confirm the A/T code at the EcoNet stat or drive LEDs. | secondary | P2-RHEE-RHM-062, portal detail page A910_O |
| A927_O | A927_O DLT sensor open (VSODC 16; drive red 3 flashes): Discharge line thermistor (on discharge tube, wired to drive) defective or loose/unplugged. | Confirm at EcoNet stat or drive LEDs / Reseat sensor at drive / Measure sensor resistance vs the temperature-resistance chart (chart not on the page) | Inverter drive board / VSODC | EcoNet inverter outdoor units. models as printed: EcoNet inverter outdoor units (unnamed). Source scope: Rheem MyRheem portal 'Inverter Drive Board Alerts' detail page; names no models (EcoNet variable-speed outdoor units with VSODC). VSODC 15/16 are shared by several faults - confirm the A/T code at the EcoNet stat or drive LEDs. | secondary | P2-RHEE-RHM-063, portal detail page A927_O |
| A913_O | A913_O PIM sensor fault (VSODC 15; page header says 2 yellow, body says red 2 flashes): Drive hardware fault. | Hard reset (power off indoor and outdoor) / If not cleared, replace drive | Inverter drive board / VSODC | EcoNet inverter outdoor units. models as printed: EcoNet inverter outdoor units (unnamed). Source scope: Rheem MyRheem portal 'Inverter Drive Board Alerts' detail page; names no models (EcoNet variable-speed outdoor units with VSODC). VSODC 15/16 are shared by several faults - confirm the A/T code at the EcoNet stat or drive LEDs. | secondary | P2-RHEE-RHM-064, portal detail page A913_O |
| A920_O | A920_O COM/DSP comm fault (VSODC 16; drive red 8 flashes): Internal drive communication fault, not thermostat wiring. | Confirm at EcoNet stat or drive LEDs / Check Modbus cable connections / Hard reset at breakers (outdoor and indoor) / If it persists, replace drive | Inverter drive board / VSODC | EcoNet inverter outdoor units. models as printed: EcoNet inverter outdoor units (unnamed). Source scope: Rheem MyRheem portal 'Inverter Drive Board Alerts' detail page; names no models (EcoNet variable-speed outdoor units with VSODC). VSODC 15/16 are shared by several faults - confirm the A/T code at the EcoNet stat or drive LEDs. | secondary | P2-RHEE-RHM-065, portal detail page A920_O |

## Tables

### Line-set charge adjustment: factory charge covers 15 ft standard liquid line without drier; liquid line oz/ft table; +6 oz for field drier

Kind specs. Scope: models ?A2024AJVCA, ?A2036AJVCA, ?A2048AJVCA, ?A2060AJVCA; RA20 variable-speed AC with EcoNet. Source scope: Document covers (-)A2024/36/48/60AJVCA (RA20 EcoNet variable-speed AC); other models not checked.. Status verified. Source P2-RHEE-RHM-032, 5.8.2 (p. 28).

| Liquid line O.D. (in.) | Charge (oz/ft) |
|---|---|
| 1/4 | 0.3 |
| 5/16 | 0.4 |
| 3/8 | 0.6 |
| 1/2 | 1.2 |

Table read twice, rows agree. Value as printed: Charge Adjustment = (Line Set oz/ft x Total Length) - Factory Charge for Line Set.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Subcooling/pressure charging valid at 55 F outdoor dry bulb and above | 55°F [12.8°C] outdoor dry bulb and above | models ?A2024AJVCA, ?A2036AJVCA, ?A2048AJVCA, ?A2060AJVCA; RA20 variable-speed AC with EcoNet. Source scope: Document covers (-)A2024/36/48/60AJVCA (RA20 EcoNet variable-speed AC); other models not checked. | verified | P2-RHEE-RHM-031, 5.8.3-5.8.4 (pp. 28-29) |

## Checklist items added

### Rheem: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Charge in Charge Mode (100% capacity); weigh-in is a starting point only; final charge by liquid subcooling per unit charging chart** (verified; P2-RHEE-RHM-030). Value: Run >= 15 min before reading; subcooling target from chart in access panel (installed system x outdoor ambient). Controller: VSODC / EcoNet. Applies to: RA20 variable-speed AC with EcoNet. Source scope: Document covers (-)A2024/36/48/60AJVCA (RA20 EcoNet variable-speed AC); other models not checked. Source: 5.4 (p. 26), 5.8.2-5.8.4 (pp. 28-29).

