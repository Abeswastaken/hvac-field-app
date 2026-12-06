# Carrier add-on: Gas furnace

Overlay `furnace-gas--carrier` v1.0.0, extends `furnace-gas@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Carrier add-on for Gas furnace: no Carrier document for this equipment was read; this overlay only says so.

**Matches make:** Carrier (also: Carrier Commercial).

**Scope:** Families the research looked at for Carrier: WeatherMaker 48TC (gas/electric RTU); WeatherExpert 48LC (gas/electric RTU); 48/50PD (older ComfortLink RTU); WeatherMaker 50TCQ / WeatherExpert 50HCQ (packaged heat pump); Residential split Series 24 AC / 25 HP (2012+); Infinity 2-stage heat pump; Single-stage heat pump. Each entry carries its own model scope; an entry applies only to the models its source covers. Bryant and Payne share many Carrier platforms but are separate overlays; items here keep Carrier's model scope.

## Coverage

- **sourced:** All Carrier research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU gas/electric: 48TC HPS/LPS/freeze settings, compressor protection notes, IGC flash codes 1-9 with actions/causes, 48TC and 48LC NG/LP supply and manifold pressures, 2,000 ft factory limit + 4%/1,000 ft derate (48TC 07-16, 17-30, 48LC 08-12), 10k thermistor table (PremierLink sensors), 48/50PD ComfortLink alarm codes (20). RTU heat pump: 50TCQ D17-D24 and 50HCQ 04-12 HPS/LOC/freeze, DFB intervals/defaults, DFT 30/80 F, 10 min max, test jumpers. Split: 24/25 series pressure switches, defrost thermostat and boards, speed-up procedures, 55 F min cooling ambient, cycle protector, 460 V CCH, long line thresholds; 25HNB6/9 status codes (18) + defrost + charging; 25HBC5/25HCE4 defrost and charging method.
- **missing:** No Carrier document covering this equipment type was read in phase 2, so this overlay has no Carrier values. Use the Carrier manual.
- **missing:** All Carrier research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Furnace-gas: no Carrier/Bryant furnace document reached (search budget exhausted before any 59SC/58SC/59TP/59MN7/58MV or Bryant 915/925/986/987 document was found); no status codes, igniter specs, pressure switch or altitude kit data. RTU: ComfortLink v1-3 / SystemVu / RTU Open alarm tables for 48/50LC, 48/50HC, 48/50FC; EconoMi$er IV/X checks; 50TCQ/50HCQ defrost board LED codes (none in pages read); 48TC altitude orifice tables (garbled). Split: OAT/OCT numeric thermistor tables (only a graph in 25HNB6/9 IOM); 24ACC/25HCC, 24ANB/25VNA specific docs; known-issue service bulletins (none found).
- **blocked:** All Carrier research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text truncation (~94-100k chars) on: https://www.shareddocs.com/hvac/docs/1009/Public/0D/48-50LC-C01T.pdf, https://www.shareddocs.com/hvac/docs/1009/Public/05/48-50HC-C04T.pdf, https://www.shareddocs.com/hvac/docs/1009/Public/0F/48TC-4-16-01SM.pdf (protective devices p. 44 not reached), https://manuals.plus/m/6982d77062bc584ed2ad0ba18545ab8d15a7fefbf9079e6199b89f9fc24fc6d3 (SystemVu 48/50LC 04-26, S-VU-LC-4-26-03T), https://manualmachine.com/carrier/50hc0428/23137983-controls (48/50HC-05T). Bot check: manualshive.com. Robots refusal: https://brandportal.carrier.com/asset/69ab0dda-27f8-4936-8306-b38e1e5da4da/11-808-423-01.pdf (Carrier Sensors Installation Guide). manualslib.com not tried (blocked in phase 1).

