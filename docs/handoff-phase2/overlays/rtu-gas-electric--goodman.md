# Goodman add-on: Packaged rooftop unit, gas heat / electric cooling

Overlay `rtu-gas-electric--goodman` v1.0.0, extends `rtu-gas-electric@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Goodman add-on for Packaged rooftop unit, gas heat / electric cooling: 5 entries read in Goodman documents (5 verified). Known issues apply only to the models named in their scope.

**Matches make:** Goodman (also: Amana, Janitrol, Goodman Manufacturing).

**Controllers with entries:** integrated ignition control (diagnostic LED); integrated ignition control (red fault LED, amber flame LED).

**Scope:** Families the research looked at for Goodman: Single-stage 92/96% furnaces (GM9S92/GM9S96/GC9S96, Amana AM9S92/AM9S96/AC9S96); Single-stage 92/96% furnaces (GR9S92/GR9S96/GD9S96, Amana AR9S92/AR9S96/AD9S96); 80% single-stage furnaces (GR9S80/GD9S80, Amana AR9S80/AD9S80); Communicating split ACs / heat pumps GSXC / GSZC (Amana ASXC/ASZC, Daikin DSXC/DSZC); R-32 horizontal package AC / heat pump (PCH3, PHH3, PHH5; Goodman and Amana); A/GPG 13.4 SEER2 M-series package gas-electric (GPGM3*, APGM3*); 80% two-stage furnaces GM9C80/GC9C80 (Amana AM9C80/AC9C80); R-410A multi-position package AC / heat pump (GPCM3, A/GPHM3, A/GPHM5); GPG 16 SEER M-series package gas-electric (GPG16**M41). Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman documents list the Amana model numbers alongside the Goodman ones; Daikin is a separate overlay.

## Coverage

- **sourced:** This overlay: 5 items from 2 document(s): 3 tables, 2 setpoints, specs, parameters and notes.
- **sourced:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Furnace: OEM manometer pressure-switch procedure (9S92/9S96, 9S80, 9C80); trip-point make/break charts for *M9S96/*C9S96, *M9S92, *R9S80/*D9S80; igniter specs (37-68 ohm, 30-300 ohm carbide mini, 0.37-0.68 A); high altitude (kit only above 7,000 ft for 9S furnaces; GMVM97 orifice kit, no manifold derate, possible pressure switch change). Split: GSXC/GSZC/ASXC/ASZC/DSXC/DSZC 10k OAT/OCT table, HP 610/LP 21 psig, UC PCB defrost 30-120 min/75 F/10 min, test. Package: A/GPGM3 flash codes, gas pressures, HA03 above 2,000 ft; GPG16 M41 red/amber LED chart; PCH3/PHH3/PHH5 R-32 and GPCM3/GPHM3/GPHM5 R-410A switch settings (660/22 psig), PCBDM133 defrost and test, crankcase heater stat, charging method.
- **missing:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): 7-segment fault/status code tables for GM9S/GR9S/GM9C/GMVM97/GMVC96/GMEC96 (tables at the back of manuals did not extract or were scrambled); pressure-switch trip charts for GMVM97, GMVC96/GMEC96, GM9C80; altitude-specific pressure switch kit tables; GSX/GSZ non-communicating defrost board fault codes; ComfortNet 7-segment codes; manufacturer service bulletins / known issues.
- **blocked:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): manualslib.com: 'Your ip blocked due to suspicious activity' (https://www.manualslib.com/manual/1188865/Goodman-Gmvm.html?page=71). Truncated extraction: RS6612015r8 GMVM97 servicing pp. 42-48 not in text; RS6621301 stops p. 32; RS6621007r2 stops p. 31; RS6200007r27 stops p. 43; RS6215002r11 (VZC20, https://hvacdirect.com/media/pdf/GVZC20 Service Manual.pdf) stops p. 34 with garbled HP switch value. RT6612021 (2009 GMVC95 technical manual, manualmachine.com) trip-point chart columns scrambled, not usable.

Documents read:
- Installation & Operating Instructions, A/GPG 13.4 SEER2 "M" Series R-410A Single Package Gas-Electric Heating & Cooling Unit, IOG-3024, 06/2022, cdn.shopify.com (retailer copy of Goodman/Amana IOM) <https://cdn.shopify.com/s/files/1/0794/3104/1346/files/GPGM33606041_IM.pdf>
- Installation Instructions, GPG 16 SEER "M" Series Single Package Gas-Electric Heating & Cooling Units, IOG-3012A, A, 4/16, res.cloudinary.com (wholesaler copy of Goodman IOM) <https://res.cloudinary.com/wholesale-plumbing/image/upload/Documents2/Goodman_GPG1660140M41_Manual.pdf>

## Tables

### Ignition control diagnostic LED flash codes

Kind fault_list. Scope: models GPGM3*, APGM3*; A/GPG M-series package gas-electric. Source scope: Document covers A/GPGM3 13.4 SEER2 M-series (24-48 models listed); other Goodman package units not checked. 7 and 8 flashes not defined in the text.. Status verified. Source P2-DKGD-GDM-018, pp. 21-22 (troubleshooting text; the Diagnostic Indicator Chart itself did not extract).

| Flashes | Meaning (as document states) |
|---|---|
| 1 | Lockout due to failed ignition attempts or flame dropouts (two-stage models: also shown for low flame signal per overview read) |
| 2 | Pressure switch stuck open - induced draft blower only energized during pre-purge |
| 3 | Pressure switch stuck closed - induced draft blower remains off |
| 4 | Open limit (primary limit) |
| 5 | Flame detected with gas valve closed |
| 6 | Compressor contactor output being delayed (short-cycle delay) |
| 9 | Refrigeration system pressure switch open (red LED; overview read: 5-ton models only) |

Codes taken from prose; overview read and quote read agree on 1-6 and 9. The 2-stage 'low flame signal' and '5-ton only' qualifiers were in the overview read only.

### Gas pressures: inlet NG 5.0-10.0 / LP 11.0-13.0 in. w.c.; manifold NG 3.5 (3.2-3.8) high, 2.0 (1.6-2.2) low; LP 10.0 (9.7-10.3) high, 6.0 (5.7-6.3) low

Kind setpoints. Scope: models GPGM3*, APGM3*; A/GPG M-series package gas-electric. Source scope: IOG-3024 A/GPGM3 only.. Status verified. Source P2-DKGD-GDM-019, p. 8, p. 16.

| Fuel | Item | Range (in. w.c.) | Nominal |
|---|---|---|---|
| NG | Inlet | 5.0-10.0 |  |
| LP | Inlet | 11.0-13.0 |  |
| NG | Manifold high/single | 3.2-3.8 | 3.5 |
| NG | Manifold low stage | 1.6-2.2 | 2.0 |
| LP | Manifold high/single | 9.7-10.3 | 10.0 |
| LP | Manifold low stage | 5.7-6.3 | 6.0 |

Two reads agreed.

### Ignition control diagnostic chart (red and amber LEDs)

Kind fault_list. Scope: models GPG1624060M41, GPG1630080M41, GPG1636080M41, GPG1642100M41, GPG1648100M41; GPG 16 SEER M-series package gas-electric. Source scope: Document covers the five GPG16 M41 models listed. Newer A/GPGM3 units (IOG-3024, GDM-018) define 1-6 and 9 only; other package units not checked.. Status verified. Source P2-DKGD-GDM-027, p. 21 (Appendix).

| LED | Signal | Meaning |
|---|---|---|
| Red | Off | Internal control failure |
| Red | 1 flash | External lockout |
| Red | 2 flashes | Pressure switch stuck open |
| Red | 3 flashes | Pressure switch stuck closed |
| Red | 4 flashes | Thermal protection device open |
| Red | 5 flashes | Flame detected with gas valve closed |
| Red | 6 flashes | Short cycle compressor delay (cooling only) |
| Red | 7 flashes | Limit opened five (5) times within the same call for heat |
| Red | 8 flashes | Indoor/outdoor thermostat open (cooling only; devices not present on all models) |
| Red | 9 flashes | High pressure / loss of charge switch open (cooling only; devices not present on all models) |
| Amber | Off | No flame present |
| Amber | On | Normal flame |
| Amber | 1 flash | Low flame current |
| Amber | 2 flashes | Flame detected with gas valve de-energized |

Two reads agreed row by row.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| note | High altitude: kit HA03 above 2,000 ft (5,000 ft site needs it); unit naturally derates; do not change orifices/manifold pressure to raise firing rate | HA03 above 2,000 ft | models GPGM3*, APGM3*; A/GPG M-series package gas-electric. Source scope: IOG-3024 A/GPGM3 only; spec sheet lists required kits. Other package units not checked. | verified | P2-DKGD-GDM-020, p. 8 |
| note | High altitude: no change up to 2,000 ft; use the appropriate high altitude kit above 2,000 ft (see spec sheet) |  | models GPG16*M41*; GPG 16 SEER M-series package gas-electric. Source scope: IOG-3012A only; kit not named; pressure switch change not stated. | verified | P2-DKGD-GDM-028, gas supply section |

