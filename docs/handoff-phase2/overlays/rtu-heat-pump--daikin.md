# Daikin add-on: Packaged rooftop heat pump

Overlay `rtu-heat-pump--daikin` v1.0.0, extends `rtu-heat-pump@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Daikin add-on for Packaged rooftop heat pump: 4 entries read in Daikin documents (2 verified, 2 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Daikin (also: Daikin Comfort, Daikin Comfort Technologies, Daikin Applied, McQuay, Daikin McQuay).

**Controllers with entries:** defrost control board.

**Scope:** Families the research looked at for Daikin: DC3SEA condensing units / DH4SEA heat pumps (R-32); Light commercial package gas/electric 3-6 ton DFG / DSG; Light commercial DCC (cooling) / DCH (heat pump) package units, 2014 Daikin Applied IMs; DR96TN / DD96TN two-stage 96% furnaces; Daikin split heat pumps covered by IOD-4002G (hosted in DZ14 folder; document names no model numbers); DP14HM 14 SEER package heat pump. Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman and Amana are a separate overlay.

## Coverage

- **sourced:** This overlay: 4 items from 2 document(s): 4 setpoints, specs, parameters and notes.
- **sourced:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Split HP/AC: DC3SEA/DH4SEA R-32 HP 660/LP 21 psig switches, defrost thermostat close/open by part number, subcooling charge rule, RDS R-32 LED codes, CoreSense codes (DC4SEA/DC5SEA/DH4SEA/DH5SEA); IOD-4002G charge targets (8/6 F subcooling), defrost 30/60/90 + DLY jumper, 55 F cooling limit. Package: DFG inlet gas pressures, high-altitude note (DFG/DSG); DCH (2014 IM 1214/1215) defrost 30/60/90, ~31/~75 F, 10-min override. Furnace: DR96TN/DD96TN 8 fault codes (secondary). Shared Goodman documents also cover Daikin DSXC/DSZC (10k sensor table, 610 psig HP) and VM9S96/VC9S96, VR9S80/VD9S80 furnaces (pressure-switch procedure, trip points) - see Goodman entry.
- **sourced:** Heat pump airflow research: 400 CFM/ton rule of thumb, 350-425 range, never below 350 CFM/ton; heating cycle needs enough indoor air to prevent excessive discharge pressure (no number).
- **missing:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Daikin Rebel (DPS) MicroTech III/4 alarm lists; current DCC/DCG/DCH/DSG/DFG unit control board flash codes, sensor tables and factory switch settings; DM96VC/DM80 furnace fault codes and pressure-switch charts; DZ communicating (ComfortNet) 7-segment codes; manufacturer known-issue bulletins.
- **missing:** Heat pump airflow research: No separate HP heating CFM/ton.
- **blocked:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text extraction truncated: IOD-1062B (DSG, ends p. 12), IOD-1052A (DFG, ends p. 16), OM 1288-1 Rebel Applied (ends p. 43, alarms pp. 128-139), RSD6200302 (troubleshooting p. 46+), RSD6612304 fault chart scrambled. robots.txt unreadable: https://backend.daikincomfort.com/docs/default-source/product-documents/light-commercial/manual/installation-manual/iod-1031c.pdf. manualslib Rebel DPS manual (https://www.manualslib.com/manual/1413948/Daikin-Dps.html) IP-blocked. OM 1164, OM 1355, OM 1407 read but contain no alarm list.

Documents read:
- Light Commercial Packaged Heating and Cooling Units, Installation and Maintenance Manual, DCC/DCH 7.5-12.5 tons, IM 1215, 01/14, January 2014, tahoeweb.daikinapplied.com <https://tahoeweb.daikinapplied.com/api/general/DownloadDocumentByName/media/IM_1215_LtComm_DCC-DCH_7-12Ton.pdf/>
- Installation Instructions, DP14C/DP14H 14 SEER 'M' Series R-410A Self-Contained Package Air Conditioners and Heat Pump Units, IOD-3007D, D, 11/2023, daikincomfort.com <https://daikincomfort.com/docs/default-source/dp14hm/im-iod-3007d.pdf>

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Defrost: 30/60/90 min by board jumper; sensor closes ~31°F, opens/terminates ~75°F; 10-min override | 30, 60 and 90 minutes; close approximately 31 F; open approximately 75 F; ten minute override | models DCH*; DCH light commercial heat pump package (2014 IMs). Source scope: IM 1214 (DCH 3-6 ton) and IM 1215 (DCH 7.5-12.5 ton), both Jan 2014. Current-generation Daikin light commercial heat pumps not checked. | verified | P2-DKGD-DKN-009, IM 1215 p. 15; IM 1214 p. 13 |
| note | Heating: high-pressure cutout may trip if heating with outdoor ambient above 80°F; heating return air 50-100°F |  | models DCH*; DCH 7.5-12.5 ton heat pump package. Source scope: IM 1215 only (one read). | secondary | P2-DKGD-DKN-010, p. 13 (HP cutout note); p. 4 (return air) |
| spec | Supply voltage within 10% of nameplate; phase voltage unbalance not over 2% | ±10% of nameplate; unbalance ≤2% | models DCC*, DCH*; DCC/DCH 7.5-12.5 ton package. Source scope: IM 1215 only (one read). | secondary | P2-DKGD-DKN-011, p. 8 |
| spec | Indoor airflow ~400 CFM/ton (350-425 by application); never below 350 CFM/ton | 400 CFM per ton rule of thumb; 350 to 425 CFM per ton by application; never below 350 CFM per ton | models DP14HM*, DP14CM*; DP14 M series package. Source scope: Daikin DP14CM/DP14HM 2-5 ton package units (IOD-3007D). Stated for cooling capacity; the heating section asks only for 'sufficient air volume' (no per-ton number). Other Daikin lines not checked. | verified | P2-O2-O2-018, p. 11 (airflow); p. 15 heating troubleshooting; p. 16 chart |

