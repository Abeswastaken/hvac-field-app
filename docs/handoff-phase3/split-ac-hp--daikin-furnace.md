# Daikin furnace add-on: Split system with a gas furnace indoor unit

Overlay `split-ac-hp--daikin-furnace` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

The phase 2 Daikin gas furnace entries (furnace-gas--daikin 1.0.0), placed on the indoor unit of a split system. Applies when the indoor unit's make is Daikin and its type is a gas furnace (or not yet entered). Entry text, models, values and sources are those of furnace-gas--daikin; only the asset keys are renamed to the indoor unit's keys.

**Matches make:** Daikin (also: Daikin Comfort, Daikin Comfort Technologies, Daikin Applied, McQuay, Daikin McQuay).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Applies only when:** indoor.type is empty or furnace_gas (a tech can still add it by hand).

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** integrated control, 7-segment.

**Scope:** Families the research looked at for Daikin: DC3SEA condensing units / DH4SEA heat pumps (R-32); Light commercial package gas/electric 3-6 ton DFG / DSG; Light commercial DCC (cooling) / DCH (heat pump) package units, 2014 Daikin Applied IMs; DR96TN / DD96TN two-stage 96% furnaces; Daikin split heat pumps covered by IOD-4002G (hosted in DZ14 folder; document names no model numbers). Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman and Amana are a separate overlay. Phase 3: same entries as furnace-gas--daikin, read against the split system's indoor unit.

## Coverage

- **sourced:** This overlay: 2 items from 1 document(s): 1 fault / alarm codes, 1 tables.
- **sourced:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Split HP/AC: DC3SEA/DH4SEA R-32 HP 660/LP 21 psig switches, defrost thermostat close/open by part number, subcooling charge rule, RDS R-32 LED codes, CoreSense codes (DC4SEA/DC5SEA/DH4SEA/DH5SEA); IOD-4002G charge targets (8/6 F subcooling), defrost 30/60/90 + DLY jumper, 55 F cooling limit. Package: DFG inlet gas pressures, high-altitude note (DFG/DSG); DCH (2014 IM 1214/1215) defrost 30/60/90, ~31/~75 F, 10-min override. Furnace: DR96TN/DD96TN 8 fault codes (secondary). Shared Goodman documents also cover Daikin DSXC/DSZC (10k sensor table, 610 psig HP) and VM9S96/VC9S96, VR9S80/VD9S80 furnaces (pressure-switch procedure, trip points) - see Goodman entry.
- **missing:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Daikin Rebel (DPS) MicroTech III/4 alarm lists; current DCC/DCG/DCH/DSG/DFG unit control board flash codes, sensor tables and factory switch settings; DM96VC/DM80 furnace fault codes and pressure-switch charts; DZ communicating (ComfortNet) 7-segment codes; manufacturer known-issue bulletins.
- **blocked:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text extraction truncated: IOD-1062B (DSG, ends p. 12), IOD-1052A (DFG, ends p. 16), OM 1288-1 Rebel Applied (ends p. 43, alarms pp. 128-139), RSD6200302 (troubleshooting p. 46+), RSD6612304 fault chart scrambled. robots.txt unreadable: https://backend.daikincomfort.com/docs/default-source/product-documents/light-commercial/manual/installation-manual/iod-1031c.pdf. manualslib Rebel DPS manual (https://www.manualslib.com/manual/1413948/Daikin-Dps.html) IP-blocked. OM 1164, OM 1355, OM 1407 read but contain no alarm list.

Documents read:
- Service Instructions, DR96TN/DD96TN Two Stage Furnace with Nine Speed ECM Motor, RSD6612304, May 2024, mobile.goodmanmfg.com <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RSD6612304.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| EE1, EE2, EE3, EE4, EE5, EE6, EE8, EE9 | Furnace codes EE1-EE6, EE8, EE9: pairing not resolved - check the chart on the unit door: Read 1: EE1 low-stage pressure switch; EE2 pressure switch closed at start; EE3 pressure switch not closed; EE4 lingering flame/slow gas valve; EE8/EE9 high-stage pressure switch closed at start / not closing. Read 2: EE2 inducer runs continuously; EE3 circulator runs continuously; EE9 high-stage pressure switch not closed; others unclear. |  | integrated control, 7-segment | models DR96TN*, DD96TN*; DR96TN / DD96TN. Source scope: DR96TN/DD96TN only. | conflicting | P2-DKGD-DKN-013, pp. 28-29 |

## Tables

### Furnace fault codes (pairings confirmed on two reads)

Kind fault_list. Scope: models DR96TN*, DD96TN*; DR96TN / DD96TN. Source scope: Document covers DR96TN/DD96TN only; other Daikin/Goodman furnaces use similar 7-segment codes but were not checked.. Status secondary. Source P2-DKGD-DKN-012, pp. 28-29 troubleshooting chart.

| Code | Meaning (paraphrased from chart) |
|---|---|
| EE0 | Lockout after 3 ignition retries (failure to establish flame or loss of flame) |
| E10 | Grounding fault / poor neutral connection |
| E11 | Open rollout switch |
| EbL | Main blower motor current too low (after heat-on delay) |
| EbU | Main blower motor current too high (during inducer pre-purge) |
| EAF | Lost communication with R-32 sensor - furnace in mitigation mode |
| EAL | R-32 sensor detected refrigerant leak - furnace in mitigation mode |
| EAS | R-32 sensor fault - furnace in mitigation mode |

Marked secondary: PDF text extraction runs codes and descriptions together; only codes that both reads paired the same way are listed. See DKN-013 for codes not resolved.

