# Carrier add-on (indoor unit): Split system air handler / fan coil

Overlay `split-ac-hp--carrier-indoor` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Carrier entries about the indoor unit of a split system (air handler, fan coil or system control), moved out of split-ac-hp--carrier in phase 3 with their text, scope and sources unchanged. Applies when the indoor unit's make is Carrier.

**Matches make:** Carrier (also: Carrier Commercial).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Entries scoped by another key:** carrier-o2-010 by thermostat_model.

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** Infinity UI.

**Scope:** Families the research looked at for Carrier: WeatherMaker 48TC (gas/electric RTU); WeatherExpert 48LC (gas/electric RTU); 48/50PD (older ComfortLink RTU); WeatherMaker 50TCQ / WeatherExpert 50HCQ (packaged heat pump); Residential split Series 24 AC / 25 HP (2012+); Infinity 2-stage heat pump; Single-stage heat pump; Infinity System Control; FE4 communicating fan coil; 25HBC5 / 25HCE4 single-stage heat pumps. Each entry carries its own model scope; an entry applies only to the models its source covers. Bryant and Payne share many Carrier platforms but are separate overlays; items here keep Carrier's model scope. Phase 3: indoor unit entries only.

## Coverage

- **sourced:** This overlay: 39 items from 6 document(s): 18 fault / alarm codes, 1 tables, 5 manufacturer checks, 15 setpoints, specs, parameters and notes.
- **sourced:** All Carrier research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU gas/electric: 48TC HPS/LPS/freeze settings, compressor protection notes, IGC flash codes 1-9 with actions/causes, 48TC and 48LC NG/LP supply and manifold pressures, 2,000 ft factory limit + 4%/1,000 ft derate (48TC 07-16, 17-30, 48LC 08-12), 10k thermistor table (PremierLink sensors), 48/50PD ComfortLink alarm codes (20). RTU heat pump: 50TCQ D17-D24 and 50HCQ 04-12 HPS/LOC/freeze, DFB intervals/defaults, DFT 30/80 F, 10 min max, test jumpers. Split: 24/25 series pressure switches, defrost thermostat and boards, speed-up procedures, 55 F min cooling ambient, cycle protector, 460 V CCH, long line thresholds; 25HNB6/9 status codes (18) + defrost + charging; 25HBC5/25HCE4 defrost and charging method.
- **sourced:** Heat pump airflow research: Infinity control airflow selections for cooling and HP heating (CFM/ton); FE4 nominal 350 CFM/ton; 25HCE4 piston charging valid within 21% of rated CFM.
- **missing:** All Carrier research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Furnace-gas: no Carrier/Bryant furnace document reached (search budget exhausted before any 59SC/58SC/59TP/59MN7/58MV or Bryant 915/925/986/987 document was found); no status codes, igniter specs, pressure switch or altitude kit data. RTU: ComfortLink v1-3 / SystemVu / RTU Open alarm tables for 48/50LC, 48/50HC, 48/50FC; EconoMi$er IV/X checks; 50TCQ/50HCQ defrost board LED codes (none in pages read); 48TC altitude orifice tables (garbled). Split: OAT/OCT numeric thermistor tables (only a graph in 25HNB6/9 IOM); 24ACC/25HCC, 24ANB/25VNA specific docs; known-issue service bulletins (none found).
- **missing:** Heat pump airflow research: No Carrier document read gives a single required HP heating CFM/ton for non-communicating systems; no Carrier target temperature split table found.
- **blocked:** All Carrier research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text truncation (~94-100k chars) on: https://www.shareddocs.com/hvac/docs/1009/Public/0D/48-50LC-C01T.pdf, https://www.shareddocs.com/hvac/docs/1009/Public/05/48-50HC-C04T.pdf, https://www.shareddocs.com/hvac/docs/1009/Public/0F/48TC-4-16-01SM.pdf (protective devices p. 44 not reached), https://manuals.plus/m/6982d77062bc584ed2ad0ba18545ab8d15a7fefbf9079e6199b89f9fc24fc6d3 (SystemVu 48/50LC 04-26, S-VU-LC-4-26-03T), https://manualmachine.com/carrier/50hc0428/23137983-controls (48/50HC-05T). Bot check: manualshive.com. Robots refusal: https://brandportal.carrier.com/asset/69ab0dda-27f8-4936-8306-b38e1e5da4da/11-808-423-01.pdf (Carrier Sensors Installation Guide). manualslib.com not tried (blocked in phase 1).

Documents read:
- Residential Air Conditioners and Heat Pumps Using R-22 and Puron Refrigerant, Application Guideline and Service Manual (units produced 2012 and later), 24-25-6SM (file name; supersedes 24-25-3SM for 2006-2012 units per text), not shown in text read, shareddocs.com (Carrier document host) <https://www.shareddocs.com/hvac/docs/1009/Public/07/24-25-6SM.pdf>
- Infinity 2-Stage Heat Pump with Puron Refrigerant, Installation Instructions (25HNB6/25HNB9, 2-5 ton), 25HNB6-9-6SI (replaces 25HNB6-9-5SI), 6, 03/15, partstown.com (Carrier document) <https://www.partstown.com/modelManual/CRR-25HNB6-9-6SI-English_im.pdf>
- Installation Instructions, Single Stage Heat Pumps with Puron Refrigerant, 1-1/2 to 5 Nominal Tons (25HBC5, 25HCE4), 25HBC-HCE-01SI (replaces 25HBC-CC-CE-01SI), 01, 07/17, partstown.com (Carrier document) <https://www.partstown.com/modelManual/CRR-25HCE4-EN-II-English_iom.pdf>
- Infinity System Control Installation Instructions, SYSTXCCITC01--B, B, 2017, shareddocs.com (Carrier document library) <https://www.shareddocs.com/hvac/docs/1009/Public/03/SYSTXCCITC-01SI.pdf>
- FE4: Installation Instructions (Communicating Fan Coil, Puron), IM-FE4-02, 02, 10/24, shareddocs.com (Carrier document library) <https://www.shareddocs.com/hvac/docs/1009/Public/0E/IM-FE4-02.pdf>
- Installation Instructions, Single Stage Heat Pumps with Puron Refrigerant, 1-1/2 to 5 Nominal Tons, 25HBC---HCE---01SI, 01, 07/17, partstown.com <https://www.partstown.com/modelManual/CRR-25HCE4-EN-II-English_iom.pdf>

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Infinity HP heating airflow selections: Comfort (default, varies), EFF325 = nominal 325 CFM/ton, EFF350 = nominal 350 CFM/ton, Max = fixed 400 CFM/ton | HP Heat: Comfort (default), EFF325, EFF350, Max; Cool also offers Quiet (typically 300 CFM/ton) | models SYSTXCCITC01*; Infinity System Control. Source scope: Carrier Infinity communicating systems with SYSTXCCITC01 control; geothermal units label EFF1/EFF2 and nominal airflows differ; 2-stage outdoor units vary. Other Carrier lines not checked. | verified | P2-O2-O2-010, Section 6.3.3.2, pp. 42-43 |
| spec | FE4 fan coil nominal airflow 350 CFM/ton of nominal cooling capacity (adjusted by the User Interface) | 350 CFM/ton nominal | models FE4*; FE4 communicating fan coil. Source scope: Carrier FE4 sizes 24-60; no separate HP heating figure in this document. | verified | P2-O2-O2-011, p. 2 Introduction; p. 15 Sequence of Operation |

