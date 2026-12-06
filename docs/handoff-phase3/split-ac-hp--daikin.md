# Daikin add-on (outdoor unit): Split system air conditioner / heat pump

Overlay `split-ac-hp--daikin` v2.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Daikin add-on for Split system air conditioner / heat pump: 9 entries read in Daikin documents (6 verified, 3 secondary). Known issues apply only to the models named in their scope. Phase 3: applies when the outdoor unit's make is Daikin; entries scoped by model are compared with the outdoor unit's model.

**Matches make:** Daikin (also: Daikin Comfort, Daikin Comfort Technologies, Daikin Applied, McQuay, Daikin McQuay).

**Unit:** Outdoor unit (component `outdoor`). Make from outdoor.make; model from outdoor.model; controller from outdoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from outdoor.make; model from outdoor.model.

**Controllers with entries:** defrost control; RDS (R-32 refrigerant detection system) control, red LED; Copeland CoreSense (yellow ALERT / red LOCK LEDs).

**Scope:** Families the research looked at for Daikin: DC3SEA condensing units / DH4SEA heat pumps (R-32); Light commercial package gas/electric 3-6 ton DFG / DSG; Light commercial DCC (cooling) / DCH (heat pump) package units, 2014 Daikin Applied IMs; DR96TN / DD96TN two-stage 96% furnaces; Daikin split heat pumps covered by IOD-4002G (hosted in DZ14 folder; document names no model numbers); DP14HM 14 SEER package heat pump. Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman and Amana are a separate overlay. Phase 3: this file holds the outdoor unit (condenser / heat pump) entries; gas furnace entries (from furnace-gas--daikin) are in split-ac-hp--daikin-furnace.

## Coverage

- **sourced:** This overlay: 9 items from 2 document(s): 4 tables, 1 manufacturer checks, 4 setpoints, specs, parameters and notes.
- **sourced:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Split HP/AC: DC3SEA/DH4SEA R-32 HP 660/LP 21 psig switches, defrost thermostat close/open by part number, subcooling charge rule, RDS R-32 LED codes, CoreSense codes (DC4SEA/DC5SEA/DH4SEA/DH5SEA); IOD-4002G charge targets (8/6 F subcooling), defrost 30/60/90 + DLY jumper, 55 F cooling limit. Package: DFG inlet gas pressures, high-altitude note (DFG/DSG); DCH (2014 IM 1214/1215) defrost 30/60/90, ~31/~75 F, 10-min override. Furnace: DR96TN/DD96TN 8 fault codes (secondary). Shared Goodman documents also cover Daikin DSXC/DSZC (10k sensor table, 610 psig HP) and VM9S96/VC9S96, VR9S80/VD9S80 furnaces (pressure-switch procedure, trip points) - see Goodman entry.
- **sourced:** Heat pump airflow research: 400 CFM/ton rule of thumb, 350-425 range, never below 350 CFM/ton; heating cycle needs enough indoor air to prevent excessive discharge pressure (no number).
- **missing:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Daikin Rebel (DPS) MicroTech III/4 alarm lists; current DCC/DCG/DCH/DSG/DFG unit control board flash codes, sensor tables and factory switch settings; DM96VC/DM80 furnace fault codes and pressure-switch charts; DZ communicating (ComfortNet) 7-segment codes; manufacturer known-issue bulletins.
- **missing:** Heat pump airflow research: No separate HP heating CFM/ton.
- **blocked:** All Daikin research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text extraction truncated: IOD-1062B (DSG, ends p. 12), IOD-1052A (DFG, ends p. 16), OM 1288-1 Rebel Applied (ends p. 43, alarms pp. 128-139), RSD6200302 (troubleshooting p. 46+), RSD6612304 fault chart scrambled. robots.txt unreadable: https://backend.daikincomfort.com/docs/default-source/product-documents/light-commercial/manual/installation-manual/iod-1031c.pdf. manualslib Rebel DPS manual (https://www.manualslib.com/manual/1413948/Daikin-Dps.html) IP-blocked. OM 1164, OM 1355, OM 1407 read but contain no alarm list.

Documents read:
- Service and Troubleshooting, DC3SEA Condensing Unit and DH4SEAXX3X/DH4SEAXX4X Heat Pumps with Refrigerant Blowers, Coils, & Accessories, RSD6200302, initial release, August 2026, daikincomfort.com <https://daikincomfort.com/docs/default-source/dc3sea-r-32/rsd6200302.pdf>
- Condensing Unit Heat Pump Installation Instructions, IOD-4002G, G, October 2023, daikincomfort.com (product folder 'dz14') <https://daikincomfort.com/docs/default-source/dz14/im-iod-4002g.pdf>

## Tables

### Defrost thermostat close/open by part number; defrost timing 30/60/90 min, terminates when sensor opens

Kind setpoints. Scope: models DH4SEA*; DC3SEA / DH4SEA (R-32). Source scope: Document covers DH4SEA heat pumps (and DC3SEA document); other models not checked.. Status verified. Source P2-DKGD-DKN-003, p. 12 (operation); pp. 31-32 (defrost thermostat check).

| Part # | Applies to | Closes (F) | Opens (F) |
|---|---|---|---|
| 0130M00009P | 2 and 2.5 ton units | 34 ± 5 | 60 ± 5 |
| 0130M00001P or B1370803 | 3 thru 5 ton units | 31 ± 3 | 75 ± 6 |
| 0130M00085 | units with 5 mm coils | 30 ± 5 | 60 ± 5 |

Bimetal defrost thermostat (open/close), not a thermistor. Two reads agreed on the 3-5 ton part; 2-2.5 ton and 5 mm rows from the verification read only (consistent with first read's mention of different setpoints). Value as printed: Defrost timing periods of 30, 60, or 90 minutes selectable; defrost terminates when the sensor opens (approximately 75°F).

### R-32 RDS control red LED flash codes

Kind fault_list. Scope: models DC3SEA*, DH4SEA*; DC3SEA / DH4SEA (R-32). Source scope: Document covers DC3SEA / DH4SEA R-32 systems with RDS; other Daikin/Goodman R-32 lines likely use an RDS control but were not checked.. Status verified. Source P2-DKGD-DKN-005, p. 25.

| Red LED pattern | Mode | Document action (paraphrased) |
|---|---|---|
| Slow flash (2 s on / 2 s off) | Normal Operation | No action needed |
| Fast flashing | R32 Leak Alarm | Control and sensor working; find and fix the leak |
| On continuously | Delay Mode | Stays in mitigation delay 5 min after alarm/fault clears, then normal |
| 2 flashes, 5 s off | Control Board Internal Fault | Reseat sensor, cycle power, wait 2 min; if 2-flash persists replace control board |
| 3 flashes, 5 s off | R32 Sensor Communication Fault | Reseat sensor, cycle power, wait 2 min; if persists replace sensor; if sensor already replaced, replace control board |
| 4 flashes, 5 s off | R32 Sensor Fault | Reseat sensor, cycle power, wait 2 min; if persists replace sensor |

Two reads agreed on patterns and modes. First read also said not to open or switch off the unit during a leak alarm.

### CoreSense ALERT / LOCK flash codes 1-5

Kind fault_list. Scope: models DC4SEA*, DC5SEA*, DH4SEA*, DH5SEA*; Copeland CoreSense 3-wire module (in Daikin service manual). Source scope: 3-wire module section says "Applies to DC4SEA, DC5SEA, DH4SEA and DH5SEA"; 2-wire module applicability list did not extract. Other models not checked.. Status verified. Source P2-DKGD-DKN-006, pp. 19-22.

| Code | LED | Condition | Causes listed (abbrev.) | Lockout |
|---|---|---|---|---|
| 1 | Yellow ALERT | Long Run Time | Low charge; evaporator blower off; frozen coil; metering device; liquid line restriction; thermostat | none (disabled in heat pump mode per Table 1) |
| 2 | Yellow ALERT / Red LOCK | Compressor (Pressure) Trip | Condenser fan off; high head pressure; poor condenser airflow | 4 consecutive or 10 total |
| 3 | Yellow ALERT / Red LOCK | Short Cycling | Intermittent thermostat demand; time delay relay/control board; cycling LP or HP switch | 10 consecutive (Diagnostics Table) - Table 1 says 4 consecutive or 10 total |
| 4 | Yellow ALERT / Red LOCK | Locked Rotor | Run capacitor; low line voltage; liquid in compressor; seized bearings | 10 consecutive |
| 5 | Yellow ALERT / Red LOCK | Compressor (Moderate Run) Trip | Evaporator blower off; metering device; poor condenser airflow; low charge | 4 consecutive or 10 total |
| Solid red TRIP | Red | Demand Y present, compressor not running | Compressor protector open; disconnect/breaker/fuse open; broken wire; HP switch open; contactor failed open |  |

Condition names and codes agreed on two reads. Lockout count for code 3 is inconsistent inside the document (Diagnostics Table vs. Table 1) - both given. Code 9 (red, PROT terminal current) appears only in Table 1; not tabulated here.

### Charge targets: TXV subcooling 8 ±1°F; two-stage 6 ±1°F charged at low stage; outdoor 60°F or higher; heat mode charge by weight (TXV outdoor: superheat 5 ±1°F at 4-6 in. from compressor)

Kind setpoints. Scope: models DZ14*; Daikin heat pump condensing units, IOD-4002G. models as printed: DZ14* (inferred from hosting folder). Source scope: IOD-4002G names no model numbers (hosted under daikincomfort.com 'dz14' folder; residential/light commercial 1.5-5 ton). Unit charge label overrides. Other Daikin lines not checked.. Status secondary. Source P2-DKGD-DKN-014, pp. 9-10 (Final Charge Adjustment).

| Condition | Target |
|---|---|
| Single-stage, TXV, cooling (outdoor 60 F or higher) | Subcooling 8 ± 1 F |
| Two-stage compressor, charge at low stage | Subcooling 6 ± 1 F |
| Fixed orifice | Superheat per superheat table |
| Heat mode | Charge by weight; outdoor units with TXV: superheat 5 ± 1 F at 4-6 in. from compressor |

Two reads agreed. Model scope was inferred from where the document was hosted, not printed in it: status capped at secondary.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | High pressure switch: opens 660 ±10 psig, closes 420 ±25 psig | open at 660 PSIG +/- 10 PSIG and close at 420 PSIG +/- 25 PSIG | models DC3SEA*, DH4SEA*; DC3SEA / DH4SEA (R-32). Source scope: Document covers DC3SEA / DH4SEA R-32 units; other Daikin/Goodman models not checked (R-410A units differ). | verified | P2-DKGD-DKN-001, p. 18 (one read said p. 17) |
| setpoint | Low pressure switch: opens 21 psig, auto-resets about 50 psig | open at 21 PSIG, and auto reset (close) at approximately 50 PSIG | models DC3SEA*, DH4SEA*; DC3SEA / DH4SEA (R-32). Source scope: DC3SEA / DH4SEA R-32; other models not checked. | verified | P2-DKGD-DKN-002, p. 18 |
| setpoint | Defrost interval 30/60/90 min (field selectable); DLY jumper delays compressor at defrost start/end - move to NORM to disable | 30, 60, or 90 minutes | models DZ14*; Daikin heat pump condensing units, IOD-4002G. models as printed: DZ14* (inferred from hosting folder). Source scope: IOD-4002G only; initiate/terminate temperatures not given. | secondary | P2-DKGD-DKN-015, p. 8 |
| spec | Cooling operation approved above 55°F outdoor (LAKT01 low ambient kit below); crankcase heater powered 24 h before start-up |  | models DZ14*; Daikin heat pump condensing units, IOD-4002G. models as printed: DZ14* (inferred from hosting folder). Source scope: IOD-4002G only. | secondary | P2-DKGD-DKN-016, p. 2, p. 8 |

## Checklist items added

### Daikin: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Charge by subcooling with TXV indoor coils (non-adjustable TXV: subcooling only)** (verified; P2-DKGD-DKN-004). Applies to: DC3SEA / DH4SEA (R-32). Source scope: DC3SEA / DH4SEA; target subcooling value not captured (see unit label / manual p. 37). Source: pp. 36-37.

