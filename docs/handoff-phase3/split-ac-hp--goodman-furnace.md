# Goodman furnace add-on: Split system with a gas furnace indoor unit

Overlay `split-ac-hp--goodman-furnace` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

The phase 2 Goodman gas furnace entries (furnace-gas--goodman 1.0.0), placed on the indoor unit of a split system. Applies when the indoor unit's make is Goodman and its type is a gas furnace (or not yet entered). Entry text, models, values and sources are those of furnace-gas--goodman; only the asset keys are renamed to the indoor unit's keys.

**Matches make:** Goodman (also: Amana, Janitrol, Goodman Manufacturing).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Applies only when:** indoor.type is empty or furnace_gas (a tech can still add it by hand).

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** single-stage integrated control; dual pressure switch assembly (ID blower + coil cover); inducer pressure switch.

**Scope:** Families the research looked at for Goodman: Single-stage 92/96% furnaces (GM9S92/GM9S96/GC9S96, Amana AM9S92/AM9S96/AC9S96); Single-stage 92/96% furnaces (GR9S92/GR9S96/GD9S96, Amana AR9S92/AR9S96/AD9S96); 80% single-stage furnaces (GR9S80/GD9S80, Amana AR9S80/AD9S80); Communicating split ACs / heat pumps GSXC / GSZC (Amana ASXC/ASZC, Daikin DSXC/DSZC); R-32 horizontal package AC / heat pump (PCH3, PHH3, PHH5; Goodman and Amana); A/GPG 13.4 SEER2 M-series package gas-electric (GPGM3*, APGM3*); 80% two-stage furnaces GM9C80/GC9C80 (Amana AM9C80/AC9C80); R-410A multi-position package AC / heat pump (GPCM3, A/GPHM3, A/GPHM5); GPG 16 SEER M-series package gas-electric (GPG16**M41). Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman documents list the Amana model numbers alongside the Goodman ones; Daikin is a separate overlay. Phase 3: same entries as furnace-gas--goodman, read against the split system's indoor unit.

## Coverage

- **sourced:** This overlay: 11 items from 4 document(s): 3 tables, 3 manufacturer checks, 5 setpoints, specs, parameters and notes.
- **sourced:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Furnace: OEM manometer pressure-switch procedure (9S92/9S96, 9S80, 9C80); trip-point make/break charts for *M9S96/*C9S96, *M9S92, *R9S80/*D9S80; igniter specs (37-68 ohm, 30-300 ohm carbide mini, 0.37-0.68 A); high altitude (kit only above 7,000 ft for 9S furnaces; GMVM97 orifice kit, no manifold derate, possible pressure switch change). Split: GSXC/GSZC/ASXC/ASZC/DSXC/DSZC 10k OAT/OCT table, HP 610/LP 21 psig, UC PCB defrost 30-120 min/75 F/10 min, test. Package: A/GPGM3 flash codes, gas pressures, HA03 above 2,000 ft; GPG16 M41 red/amber LED chart; PCH3/PHH3/PHH5 R-32 and GPCM3/GPHM3/GPHM5 R-410A switch settings (660/22 psig), PCBDM133 defrost and test, crankcase heater stat, charging method.
- **missing:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): 7-segment fault/status code tables for GM9S/GR9S/GM9C/GMVM97/GMVC96/GMEC96 (tables at the back of manuals did not extract or were scrambled); pressure-switch trip charts for GMVM97, GMVC96/GMEC96, GM9C80; altitude-specific pressure switch kit tables; GSX/GSZ non-communicating defrost board fault codes; ComfortNet 7-segment codes; manufacturer service bulletins / known issues.
- **blocked:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): manualslib.com: 'Your ip blocked due to suspicious activity' (https://www.manualslib.com/manual/1188865/Goodman-Gmvm.html?page=71). Truncated extraction: RS6612015r8 GMVM97 servicing pp. 42-48 not in text; RS6621301 stops p. 32; RS6621007r2 stops p. 31; RS6200007r27 stops p. 43; RS6215002r11 (VZC20, https://hvacdirect.com/media/pdf/GVZC20 Service Manual.pdf) stops p. 34 with garbled HP switch value. RT6612021 (2009 GMVC95 technical manual, manualmachine.com) trip-point chart columns scrambled, not usable.

Documents read:
- Service and Troubleshooting, Single Stage Gas Furnaces and Accessories, RS6612022r1, r1, March 2023, mobile.goodmanmfg.com <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RS6612022R1.pdf>
- Service Instructions, 34.5" Chassis Modulating Gas Furnaces (BA revision and above), RS6612015r8, r8, March 2023, mobile.goodmanmfg.com <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RS6612015R8.pdf>
- Service and Troubleshooting: 80% Single Stage Gas Furnaces, RS6621301, November 2023, mobile.goodmanmfg.com <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RS6621301.pdf>
- Service and Troubleshooting, GM9C80/GC9C80 and AM9C80/AC9C80 two-stage furnaces with nine-speed ECM, RS6621007r2, r2, September 2023, mobile.goodmanmfg.com <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RS6621007R2.pdf>

## Targets this overlay puts in front of the base targets

- `gh_igniter_ohms` when {"field": "asset:indoor.model", "op": "glob", "value": ["GM9S92*", "GM9S96*", "GC9S96*", "AM9S92*", "AM9S96*", "AC9S96*", "GR9S92*", "GR9S96*", "GD9S96*", "AR9S92*", "AR9S96*", "AD9S96*"]}: **37-68** ohm. Goodman / Amana single-stage 92-96 % furnaces, igniter p/n 0130F00008: 37-68 ohm at room temperature. (verified; P2-DKGD-GDM-004, C5)
- `gh_igniter_ohms` when {"field": "asset:indoor.model", "op": "glob", "value": ["GM9C80*", "GC9C80*", "AM9C80*", "AC9C80*"]}: **37-68** ohm. Goodman / Amana GM9C80, GC9C80, AM9C80, AC9C80: 37-68 ohm at room temperature (steady 0.37-0.68 A at 120 V). (verified; P2-DKGD-GDM-022, C5)
- `gh_igniter_ohms` when {"field": "asset:indoor.model", "op": "glob", "value": ["GR9S80*", "GD9S80*", "AR9S80*", "AD9S80*"]}: **manufacturer** ohm. Goodman / Amana 80 % single-stage furnaces: two igniters are fitted depending on build. Identify by part number. (verified; P2-DKGD-GDM-009, C5)

## Tables

### Pressure switch trip points and usage, *M9S96 / *C9S96

Kind sensor_resistance. Scope: models GM9S96*, AM9S96*, GC9S96*, AC9S96*; Single-stage 96% furnaces. Source scope: Document covers *M9S96 / *C9S96 models listed (Goodman G*, Amana A*; * = brand letter). Other furnaces not checked. No altitude column/footnote in the chart.. Status verified. Source P2-DKGD-GDM-002, p. 14, '*M9S96 / *C9S96 Pressure Switch Trip Points And Usage Chart'.

| Model | Coil cover set point on pressure fall (in. w.c.) | Coil cover max make on pressure rise (in. w.c.) | ID blower set point on pressure fall (in. w.c.) | ID blower max make on pressure rise (in. w.c.) | Pressure switch assembly part # |
|---|---|---|---|---|---|
| *M9S960403ANAA | -0.10 ± .05 | -0.25 | -0.35 ± .05 | -0.50 | 0130F00642 |
| *M9S960603BNAA | -0.10 ± .05 | -0.25 | -1.49 ± .07 | -1.70 | 0130F00478 |
| *M9S960803BNAA | -0.10 ± .05 | -0.25 | -1.27 ± .07 | -1.48 | 0130F00477 |
| *M9S960804CNAA | -0.10 ± .05 | -0.25 | -1.27 ± .07 | -1.48 | 0130F00477 |
| *M9S960805CNAA | -0.10 ± .05 | -0.25 | -1.27 ± .07 | -1.48 | 0130F00477 |
| *M9S961004CNAA | -0.10 ± .05 | -0.25 | -1.27 ± .07 | -1.48 | 0130F00477 |
| *M9S961205DNAA | -0.10 ± .05 | -0.25 | -0.85 ± .05 | -1.00 | 0130F00476 |
| *C9S960403BNAA | -0.08 ± .04 | -0.16 | -1.49 ± .07 | -1.70 | 0130F00484 |
| *C9S960603BNAA | -0.10 ± .05 | -0.25 | -1.49 ± .07 | -1.70 | 0130F00477 |
| *C9S960804CNAA | -0.10 ± .05 | -0.25 | -1.49 ± .07 | -1.70 | 0130F00477 |
| *C9S961005CNAA | -0.10 ± .05 | -0.25 | -1.49 ± .07 | -1.70 | 0130F00477 |
| *C9S961205CNAA | -0.10 ± .05 | -0.25 | -0.85 ± .05 | -1.00 | 0130F00476 |

Not a sensor table: switch rating table stored in table form. 'Set point on pressure fall' = break (opens as vacuum falls toward this value); 'max make on pressure rise' = switch must close by this vacuum. Compare manometer reading from GDM-001 with these. Two reads agreed row by row.

### Pressure switch trip points and usage, *M9S92

Kind sensor_resistance. Scope: models GM9S92*, AM9S92*; Single-stage 92% furnaces. Source scope: Document covers *M9S92 models listed. Other furnaces not checked.. Status verified. Source P2-DKGD-GDM-003, p. 14, '*M9S92 Pressure Switch Trip Points And Usage Chart'.

| Model | Coil cover set point on pressure fall (in. w.c.) | Coil cover max make on pressure rise (in. w.c.) | ID blower set point on pressure fall (in. w.c.) | ID blower max make on pressure rise (in. w.c.) | Pressure switch assembly part # |
|---|---|---|---|---|---|
| *M9S920403ANAA | -0.10 ± .05 | -0.25 | -0.20 ± .05 | -.035 (as printed) | 0130F00641 |
| *M9S920603BNAA | -0.10 ± .05 | -0.25 | -1.20 ± .05 | -1.41 | 0130F00480 |
| *M9S920803BNAA | -0.10 ± .05 | -0.25 | -0.97 ± .05 | -1.12 | 0130F00479 |
| *M9S920804CNAA | -0.10 ± .05 | -0.25 | -1.20 ± .05 | -1.41 | 0130F00480 |
| *M9S920805CNAA | -0.10 ± .05 | -0.25 | -1.20 ± .05 | -1.20 (as printed) | 0130F00480 |
| *M9S921004CNAA | -0.10 ± .05 | -0.25 | -0.97 ± .05 | -1.12 | 0130F00479 |
| *M9S921005CNAA | -0.10 ± .05 | -0.25 | -0.97 ± .05 | -1.12 | 0130F00479 |
| *M9S921205DNAA | -0.10 ± .05 | -0.25 | -1.20 ± .05 | -1.41 | 0130F00480 |

Two rows look like source typos and are kept as printed: *M9S920403ANAA ID blower max make '-.035' (set point -0.20, so -0.35 likely intended) and *M9S920805CNAA max make '-1.20' (siblings with same -1.20 set point list -1.41). Confirm against the switch label before using those two rows. Two reads agreed.

### Pressure switch trip points and usage, *R9S80 / *D9S80 (80% furnaces)

Kind sensor_resistance. Scope: models GR9S80*, GD9S80*, AR9S80*, AD9S80*, VR9S80*, VD9S80*; 80% single-stage furnaces. Source scope: Document covers *R9S80 / *D9S80 models listed. No altitude column in the chart. Other furnaces not checked.. Status verified. Source P2-DKGD-GDM-007, p. 27, 'Pressure Switch Trip Points And Usage Chart'.

| Model | Set point on pressure fall (in. w.c.) | Max make pressure on rise (in. w.c.) | Pressure switch part # |
|---|---|---|---|
| *R9S800403A* | -0.70 ±0.06 | -0.85 | 0130F00505 |
| *R9S800603A* | -0.75 ±0.07 | -0.90 | 0130F00506 |
| *R9S800603B* | -0.75 ±0.07 | -0.90 | 0130F00506 |
| *R9S800604B* | -0.75 ±0.07 | -0.90 | 0130F00506 |
| *R9S800803B* | -0.70 ±0.06 | -0.85 | 0130F00505 |
| *R9S800804B* | -0.70 ±0.06 | -0.85 | 0130F00505 |
| *R9S800804C* | -0.75 ±0.07 | -0.90 | 0130F00506 |
| *R9S800805C* | -0.75 ±0.07 | -0.90 | 0130F00506 |
| *R9S801005C* | -0.70 ±0.06 | -0.85 | 0130F00505 |
| *R9S801205D* | -0.80 ±0.05 | -0.95 | 0130F00507 |
| *D9S800403A* | -0.60 ±0.06 | -0.75 | 0130F00504 |
| *D9S800603A* | -0.60 ±0.06 | -0.75 | 0130F00504 |
| *D9S800804B* | -0.60 ±0.06 | -0.75 | 0130F00504 |
| *D9S800805C* | -0.60 ±0.06 | -0.75 | 0130F00504 |
| *D9S801005C* | -0.80 ±0.05 | -0.95 | 0130F00507 |

Switch rating table (not a sensor). Use with the manometer check (GDM-008). Two reads agreed row by row.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Hot surface igniter: 115 V silicon carbide, p/n 0130F00008, 17 s warm-up; cold resistance 37-68 ohm at room temp | 37 - 68 ohms at room temperature; 115 V; 17-second warm up | models GM9S92*, GM9S96*, GC9S96*, AM9S92*, AM9S96*, AC9S96*, GR9S92*, GR9S96*, GD9S96*, AR9S92*, AR9S96*, AD9S96*; Single-stage 92/96% furnaces. Source scope: RS6612022r1 and RS6612301 single-stage furnaces. Other models not checked. | verified | P2-DKGD-GDM-004, RS6612022r1 p. 24; RS6612301 p. 23 'Checking Hot Surface Ignitor' |
| note | High altitude kit required only above 7,000 ft (5,000 ft site: no kit per these manuals) | above 7,000 ft | models GM9S92*, GM9S96*, GC9S96*, AM9S92*, AM9S96*, AC9S96*, GR9S92*, GR9S96*, GD9S96*, AR9S92*, AR9S96*, AD9S96*; Single-stage 92/96% furnaces. Source scope: RS6612022r1 / RS6612301 single-stage furnaces; the manual says nothing about a pressure switch change at altitude. Vent-size limits at altitude are in the installation manual (phase 1: GR9S96 needs 3-inch vent at/above 5,000 ft). | verified | P2-DKGD-GDM-005, p. 24 'High Altitude Application (USA)' |
| note | High altitude: orifice kit by altitude/fuel; do not derate by lowering manifold pressure; different pressure switch may be required |  | models GMVM97*BA, GCVM97*BA, AMVM97*BA, ACVM97*BA; Modulating 97% furnaces (BA revision and above). Source scope: Document covers *MVM97/*CVM97 BA revision and above. Kit table itself not extracted. | verified | P2-DKGD-GDM-006, p. 17 (System Operation, high altitude) |
| spec | Igniter (80% furnaces): carbide mini p/n 20165703 30-300 ohm; or p/n 0130F00008 37-68 ohm at room temp (both 120 V) | Carbide mini: 30 to 300 ohms, ~2550-2876°F operating. 0130F00008: 37-68 ohms at room temperature, ~2156-2678°F operating. | models GR9S80*, GD9S80*, AR9S80*, AD9S80*; 80% single-stage furnaces. Source scope: RS6621301 80% furnaces. Igniter fitted depends on build; identify by part number. | verified | P2-DKGD-GDM-009, p. 24 'Checking Hot Surface Igniter' |
| spec | Igniter 120 V silicon nitride: 37-68 ohm at room temp; steady-state 0.37-0.68 A at 120 V | 37-68 ohms; 0.37 to 0.68 amps at 120 V; ~2156-2678°F | models GM9C80*, GC9C80*, AM9C80*, AC9C80*; 80% two-stage furnaces. Source scope: RS6621007r2 only. | verified | P2-DKGD-GDM-022, p. 26 |

## Checklist items added

### Goodman furnace: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Pressure switch check: manometer on the switch hose tap, inducer running on a call for heat, ohmmeter across switch; if open, compare manometer negative reading with the switch rating** (verified; P2-DKGD-GDM-001). Value: Rating: see switch label or the Pressure Switch Trip Points chart (GDM-002 / GDM-003) for M9S/C9S models. Steps: 1) Disconnect power (warning: multiple power sources may be present). 2) Remove burner compartment door to reach the pressure switch(es). 3) Remove the wires from the pressure switch terminals. 4) Remove the pressure control hose from the switch and connect a manometer in its place (figure shows the other leg 'OPEN TO ATMOSPHERE'). 5) With a call for heat and the inducer running, check across the switch contacts with an ohmmeter. 6) If contacts are open, compare the manometer negative reading with the rating on the switch: reading at/beyond rating = switch defective; reading short of rating = negative pressure inadequate to close switch (look at venting, inducer, hose, drain). Controller: single-stage integrated control. Applies to: Single-stage 92/96% furnaces. Source scope: Same procedure printed in RS6612022r1 (GM9S/GC9S/AM9S/AC9S/VM9S/VC9S) and RS6612301 (GR9S/GD9S/AR9S/AD9S/VM9S/VC9S); also present (not re-read) in DR96TN/DD96TN manual RSD6612304. Other Goodman/Daikin furnace manuals not checked. Source: RS6612022r1 p. 24 'Checking Pressure Switch'; RS6612301 p. 23.
- [ ] **80% furnace pressure switch check: manometer teed/connected to switch hose per manual figure; switch should be open with no draft; compare vacuum with trip chart (GDM-007)** (secondary; P2-DKGD-GDM-008). Steps: 1) Power off; remove burner door; remove wires from switch. 2) Connect manometer to the pressure hose per the figure (figure shows a 1/4" tee). 3) With power off, ohmmeter across switch should read open. 4) Run the inducer on a call for heat; switch should close; compare manometer vacuum with 'max make on rise' for the model (GDM-007). Applies to: 80% single-stage furnaces. Source scope: RS6621301 80% furnaces. The section text itself does not state the comparison; the chart on p. 27 gives the make/break values. Source: pp. 24-25 'Checking Pressure Switch'; p. 27 chart.
- [ ] **Pressure switch check: manometer on switch hose; inducer running - switch should close; if not, compare negative pressure with the switch's specified closing point** (verified; P2-DKGD-GDM-021). Steps: 1) Remove wires from the pressure switch terminals. 2) Remove the pressure control hose from the control and connect a manometer per figures. 3) With the inducer running the switch should close (ohmmeter shows complete circuit). 4) If not closed, compare the negative pressure with the closing point specified for that switch (switch label). Applies to: 80% two-stage furnaces. Source scope: RS6621007r2 GM9C80/GC9C80/AM9C80/AC9C80. Firing stage for the test not specified. No trip-point chart in this manual. Source: p. 26.

