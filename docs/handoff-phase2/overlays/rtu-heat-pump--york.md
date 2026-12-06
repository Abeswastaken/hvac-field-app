# York add-on: Packaged rooftop heat pump

Overlay `rtu-heat-pump--york` v1.0.0, extends `rtu-heat-pump@1.1.0`. Generated from tools/research by tools/build_overlays.py.

York add-on for Packaged rooftop heat pump: 3 entries read in York documents (1 verified, 2 secondary). Known issues apply only to the models named in their scope.

**Matches make:** York (also: YORK, Johnson Controls, JCI, Johnson Controls Ducted Systems, York International).

**Controllers with entries:** Heat pump demand defrost control (status LED); Heat pump demand defrost control.

**Scope:** Families the research looked at for York: York RTUs with Smart Equipment control (Sun/Predator/Choice ZF/ZR/ZH/ZJ/ZT etc., Series 40/Millennium mentioned); Predator DM (export 380 V); JCI PHG4 single-package heat pump with gas heat (dual fuel), 2-5 ton residential; York PC/PD commercial split condensing units and heat pumps, 7.5-20 ton (Simplicity SE UCB); York Affinity YP9C modulating furnace (also CP9C/LP9C/TP9C); York TM9E / TM9V residential furnaces. Each entry carries its own model scope; an entry applies only to the models its source covers. Coleman, Luxaire, Champion and Fraser-Johnston are not matched automatically; one furnace item names Coleman and Luxaire in its own scope.

## Coverage

- **sourced:** This overlay: 3 items from 1 document(s): 1 fault / alarm codes, 1 manufacturer checks, 1 setpoints, specs, parameters and notes.
- **sourced:** All York research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU (rtu-gas-electric): Smart Equipment (SEC) alarm meanings and check steps for heat (limit, gas valve MV), cooling (LPS/HPS/coil freeze/fan OL/APS/VFD/smoke), sensor, low-voltage, firmware and economizer alarms; LPS 50/71 psig and HPS 625/500 psig; coil freeze 26 F; OA cutouts (heat 75 F, cool 45 F); reset-lockout procedure and firmware 4.0 LP-lockout quirk; phantom economizer alarm known issue; VFD fan defaults and P5 signal check; ZF180-300 voltage limits; old DM090-150 380 V flash code table. rtu-heat-pump: PHG4 packaged HP/gas fault codes, ignition codes, demand defrost timing; SE defrost 30 s compressor delay. split-ac-hp: York PC/PD 7.5-20 ton (commercial split) Simplicity SE UCB terminal/LED/lockout logic, 10K Type III sensors (3.625 VDC open), time-temp defrost control values, limits, crankcase 8 h, charging notes. furnace-gas: S1-33103010000 replacement IFC full LED table and flame current; two-stage furnace codes 5-13 red (form 701379); TM9E high-altitude (factory 0-7,999 ft, pressure switch >5,000 ft, vent lengths 4,001-6,000 ft); TM9V altitude pressure switch kits; YP9C auto-derate and 5,000 ft orifice column.
- **unverified:** All York research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included. Third-party US Air Conditioning Distributors SSE commissioning sheet seen (typical fan % values match York sheet) but not used as a source.
- **missing:** All York research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Simplicity / Simplicity Lite / Simplicity SE UCB flash-code tables and RTU ignition control flash codes for current US ZF/ZR/ZH/ZJ/XP/XN/ZT units (in IOM figures, which are images, or in PDF pages past the text-extraction cutoff). Any York 10K Type III resistance-vs-temperature table (always an image). Residential split HP demand-defrost board codes and defrost sensor tables (YHE/YZH/Affinity YXV/YZV, Coleman/Luxaire equivalents) - no readable doc found. Furnace igniter resistance specs, TM9/TG9/TM8 full IFC tables from the OEM IOM, inlet gas pressure tables. York/JCI service bulletins (none found publicly). Economizer (JADE/RRS) settings beyond SE alarms. Web search budget was exhausted partway, which ended the hunt for split-HP and service-bulletin documents.
- **blocked:** All York research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): manualslib.com (IP blocked), manualshive.com (Anubis bot wall), all-guidesbox.com and usair-eng.com (fetch errors), homeappliance.manualsonline.com other pages (robots). PDFs truncated by the fetch tool: ZF036-072 5188244-YIM-B-1016 (fwwebb, text ends p. 38; flash codes p. 58), ZF180-300 5287207-YIM-G-0119 (docs.johnsoncontrols.com/ductedsystems/api/khub/documents/_7A9tiJG6dsNCI9usyDdqw/content, ends p. 31), ZF 15-25 5168270-YIM-C-0516 (ends p. 34), TM9E 6019630-UIM-F-0423 (ends p. 26), YP9C 1083292-UIM-H-0817 (ends p. 30). ZE036-060 5188235-YIM-B-1016 on manualmachine.com: flash-code tables are figures (Figure 30 Simplicity Lite UCB codes, Figure 31 ignition codes), text absent.

Documents read:
- Single Package Heat Pump / Gas Heat Installation Manual, PHG4 Series 2-5 ton 208/230V 1ph, 5132210-UIM-K-0417, K, 2017 (0417), inspectapedia.com (copy of JCI PDF) <https://inspectapedia.com/aircond/Johnson-Controls-Installation-Manual-PHG4.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| Table 17 | PHG4 heat pump fault codes (Table 17): Defrost/heat pump control status LED fault codes |  | Heat pump demand defrost control (status LED) | JCI PHG4 packaged heat pump / gas heat. models as printed: PHG4A24-PHG4B60. Source scope: Document covers PHG4 series 2-5 ton only (5132210-UIM-K-0417); other York/JCI models not checked. | verified | P2-YORK-YK-201, p. 17, Table 17 |
| | table: 2 / High-pressure switch fault (not in lockout yet); 3 / System in high-pressure switch lockout (last mode of operation was normal compressor); 4 / System in high-pressure switch lockout (last mode of operation was defrost); 5 / System in loss of charge switch lockout (last mode of operation was normal compressor); 6 / Low Voltage (<19.2VAC) preventing further relay outputs for > 2 seconds; 7 / Low Voltage (<16VAC) stopped current relay outputs for > 2 seconds; 8 / Liquid Line sensor failure (Open or Shorted); 9 / Outdoor ambient sensor failure (Open or Shorted); 10 / Control Failure | | | | | |

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | PHG4 demand defrost timing | Initiate: coil below initiate point for the ambient continuously 4-1/2 min (compressor running). Forced defrost every 6 h 4 min accumulated compressor run time unless coil >40 F and ambient >50 F. 40 min inhibit after a defrost. Defrost inhibited if coil above 40 F. | JCI PHG4 packaged heat pump / gas heat. models as printed: PHG4A24-PHG4B60. Source scope: Document covers PHG4 series 2-5 ton only (5132210-UIM-K-0417); other York/JCI models not checked. | secondary | P2-YORK-YK-203, pp. 15-17 |

## Checklist items added

### York: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **PHG4 defrost curve jumper: position 2 standard for 024-060 (position 4 extreme environments only); TEST pins: short >5 s with Y on forces defrost, >2 s bypasses ASCD** (secondary; P2-YORK-YK-204). Controller: Heat pump demand defrost control. Applies to: JCI PHG4 packaged heat pump / gas heat. models as printed: PHG4A24-PHG4B60. Source scope: Document covers PHG4 series 2-5 ton only (5132210-UIM-K-0417); other York/JCI models not checked. Source: pp. 15-17, Tables 15-16.

