# Daikin add-on: Packaged rooftop unit, gas heat / electric cooling

Overlay `rtu-gas-electric--daikin` v1.0.0, extends `rtu-gas-electric@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Daikin add-on for Packaged rooftop unit, gas heat / electric cooling: 2 entries read in Daikin documents (2 verified). Known issues apply only to the models named in their scope.

**Matches make:** Daikin (also: Daikin Comfort, Daikin Comfort Technologies, Daikin Applied, McQuay, Daikin McQuay).

**Scope:** Families the research looked at for Daikin: DC3SEA condensing units / DH4SEA heat pumps (R-32); Light commercial package gas/electric 3-6 ton DFG / DSG; Light commercial DCC (cooling) / DCH (heat pump) package units, 2014 Daikin Applied IMs; DR96TN / DD96TN two-stage 96% furnaces; Daikin split heat pumps covered by IOD-4002G (hosted in DZ14 folder; document names no model numbers). Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman and Amana are a separate overlay.

## Coverage

- **sourced:** This overlay: 2 items from 1 document(s): 1 tables, 1 setpoints, specs, parameters and notes.
- **sourced:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Split HP/AC: DC3SEA/DH4SEA R-32 HP 660/LP 21 psig switches, defrost thermostat close/open by part number, subcooling charge rule, RDS R-32 LED codes, CoreSense codes (DC4SEA/DC5SEA/DH4SEA/DH5SEA); IOD-4002G charge targets (8/6 F subcooling), defrost 30/60/90 + DLY jumper, 55 F cooling limit. Package: DFG inlet gas pressures, high-altitude note (DFG/DSG); DCH (2014 IM 1214/1215) defrost 30/60/90, ~31/~75 F, 10-min override. Furnace: DR96TN/DD96TN 8 fault codes (secondary). Shared Goodman documents also cover Daikin DSXC/DSZC (10k sensor table, 610 psig HP) and VM9S96/VC9S96, VR9S80/VD9S80 furnaces (pressure-switch procedure, trip points) - see Goodman entry.
- **missing:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Daikin Rebel (DPS) MicroTech III/4 alarm lists; current DCC/DCG/DCH/DSG/DFG unit control board flash codes, sensor tables and factory switch settings; DM96VC/DM80 furnace fault codes and pressure-switch charts; DZ communicating (ComfortNet) 7-segment codes; manufacturer known-issue bulletins.
- **blocked:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text extraction truncated: IOD-1062B (DSG, ends p. 12), IOD-1052A (DFG, ends p. 16), OM 1288-1 Rebel Applied (ends p. 43, alarms pp. 128-139), RSD6200302 (troubleshooting p. 46+), RSD6612304 fault chart scrambled. robots.txt unreadable: https://backend.daikincomfort.com/docs/default-source/product-documents/light-commercial/manual/installation-manual/iod-1031c.pdf. manualslib Rebel DPS manual (https://www.manualslib.com/manual/1413948/Daikin-Dps.html) IP-blocked. OM 1164, OM 1355, OM 1407 read but contain no alarm list.

Documents read:
- Installation Instructions: Packaged Gas / Electric Unit 3-6 Ton Direct Drive, Base Efficiency Light Commercial DFG Models, IOD-1052A, A, 12/2021, daikincomfort.com <https://daikincomfort.com/docs/default-source/dfg-series-3-6-tons/im-iod-1052a.pdf>

## Tables

### Inlet gas pressure: NG 5.0-10.0 in. w.c. (target ~7.0 at unit valve); LP 11.0-14.0; LP manifold high fire 9.7-10.3

Kind setpoints. Scope: models DFG*; DFG 3-6 ton light commercial gas/electric. Source scope: IOD-1052A DFG models only; NG manifold value not in the pages read (see rating plate). Note LP max 14.0 here vs 13.0 on Goodman A/GPGM3 (IOG-3024).. Status verified. Source P2-DKGD-DKN-007, gas supply section (before p. 16).

| Fuel | Item | Value (in. w.c.) |
|---|---|---|
| NG | Inlet | Min 5.0, Max 10.0 (approx. 7.0 at unit gas valve) |
| LP | Inlet | Min 11.0, Max 14.0 |
| LP | Manifold, high fire | 9.7-10.3 |

Two reads agreed.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| note | High altitude: factory set for NG at rating-plate altitudes; conversion kit needed for higher altitude; derate per NFPA 54; DSG rated outdoor use to 8,000 ft |  | models DFG*, DSG*; DFG / DSG 3-6 ton light commercial gas/electric. Source scope: IOD-1052A (DFG) and IOD-1062B (DSG). Kit part numbers and derate values not in pages read. | verified | P2-DKGD-DKN-008, IOD-1052A gas section; IOD-1062B pp. 5, 12 |

