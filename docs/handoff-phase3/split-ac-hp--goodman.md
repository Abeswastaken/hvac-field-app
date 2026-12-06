# Goodman add-on (outdoor unit): Split system air conditioner / heat pump

Overlay `split-ac-hp--goodman` v2.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Goodman add-on for Split system air conditioner / heat pump: 4 entries read in Goodman documents (3 verified, 1 secondary). Known issues apply only to the models named in their scope. Phase 3: applies when the outdoor unit's make is Goodman; entries scoped by model are compared with the outdoor unit's model.

**Matches make:** Goodman (also: Amana, Janitrol, Goodman Manufacturing).

**Unit:** Outdoor unit (component `outdoor`). Make from outdoor.make; model from outdoor.model; controller from outdoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from outdoor.make; model from outdoor.model.

**Controllers with entries:** UC PCB.

**Scope:** Families the research looked at for Goodman: Single-stage 92/96% furnaces (GM9S92/GM9S96/GC9S96, Amana AM9S92/AM9S96/AC9S96); Single-stage 92/96% furnaces (GR9S92/GR9S96/GD9S96, Amana AR9S92/AR9S96/AD9S96); 80% single-stage furnaces (GR9S80/GD9S80, Amana AR9S80/AD9S80); Communicating split ACs / heat pumps GSXC / GSZC (Amana ASXC/ASZC, Daikin DSXC/DSZC); R-32 horizontal package AC / heat pump (PCH3, PHH3, PHH5; Goodman and Amana); A/GPG 13.4 SEER2 M-series package gas-electric (GPGM3*, APGM3*); 80% two-stage furnaces GM9C80/GC9C80 (Amana AM9C80/AC9C80); R-410A multi-position package AC / heat pump (GPCM3, A/GPHM3, A/GPHM5); GPG 16 SEER M-series package gas-electric (GPG16**M41); AVPTC**14 ComfortBridge air handler; AVPVC**14 air handler. Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman documents list the Amana model numbers alongside the Goodman ones; Daikin is a separate overlay. Phase 3: this file holds the outdoor unit (condenser / heat pump) entries; indoor unit entries are in split-ac-hp--goodman-indoor and gas furnace entries (from furnace-gas--goodman) are in split-ac-hp--goodman-furnace.

## Coverage

- **sourced:** This overlay: 4 items from 2 document(s): 1 tables, 3 setpoints, specs, parameters and notes.
- **sourced:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Furnace: OEM manometer pressure-switch procedure (9S92/9S96, 9S80, 9C80); trip-point make/break charts for *M9S96/*C9S96, *M9S92, *R9S80/*D9S80; igniter specs (37-68 ohm, 30-300 ohm carbide mini, 0.37-0.68 A); high altitude (kit only above 7,000 ft for 9S furnaces; GMVM97 orifice kit, no manifold derate, possible pressure switch change). Split: GSXC/GSZC/ASXC/ASZC/DSXC/DSZC 10k OAT/OCT table, HP 610/LP 21 psig, UC PCB defrost 30-120 min/75 F/10 min, test. Package: A/GPGM3 flash codes, gas pressures, HA03 above 2,000 ft; GPG16 M41 red/amber LED chart; PCH3/PHH3/PHH5 R-32 and GPCM3/GPHM3/GPHM5 R-410A switch settings (660/22 psig), PCBDM133 defrost and test, crankcase heater stat, charging method.
- **sourced:** Heat pump airflow research: AVPTC non-communicating airflow = tonnage selection x 400 CFM; HP heating trim +/-10%; low-stage HP heat 70% of high-stage default; duct sizing 350-450 CFM/ton of cooling.
- **missing:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): 7-segment fault/status code tables for GM9S/GR9S/GM9C/GMVM97/GMVC96/GMEC96 (tables at the back of manuals did not extract or were scrambled); pressure-switch trip charts for GMVM97, GMVC96/GMEC96, GM9C80; altitude-specific pressure switch kit tables; GSX/GSZ non-communicating defrost board fault codes; ComfortNet 7-segment codes; manufacturer service bulletins / known issues.
- **missing:** Heat pump airflow research: No Goodman statement of a required HP heating CFM/ton distinct from cooling.
- **blocked:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): manualslib.com: 'Your ip blocked due to suspicious activity' (https://www.manualslib.com/manual/1188865/Goodman-Gmvm.html?page=71). Truncated extraction: RS6612015r8 GMVM97 servicing pp. 42-48 not in text; RS6621301 stops p. 32; RS6621007r2 stops p. 31; RS6200007r27 stops p. 43; RS6215002r11 (VZC20, https://hvacdirect.com/media/pdf/GVZC20 Service Manual.pdf) stops p. 34 with garbled HP switch value. RT6612021 (2009 GMVC95 technical manual, manualmachine.com) trip-point chart columns scrambled, not usable.

Documents read:
- Service and Troubleshooting, ASXC/DSXC/GSXC condensing units and ASZC/DSZC/GSZC split system heat pumps with R-410A blowers, coils and accessories, RS6200007r27, r27, May 2023, daikincomfort.com <https://daikincomfort.com/docs/default-source/chpf/sm-rs6200007r27.pdf>
- Air Handlers Installation & Operating Instructions (AVPTC**14), IOA-4030, May 2018, documents.alpinehomeair.com (distributor copy of Goodman document) <https://documents.alpinehomeair.com/product/Goodman%20AVPTC%20ComfortBridge%20Air%20Handler%20Installation%20and%20Operation%20Manual.pdf>

## Tables

### Outdoor unit sensors (OAT, OCT) resistance vs temperature, 10k NTC

Kind sensor_resistance. Scope: models GSXC*, GSZC*, ASXC*, ASZC*, DSXC*, DSZC*; GSXC/GSZC/ASXC/ASZC/DSXC/DSZC communicating. Source scope: Table titled 'Ohm Reading of Communicating Outdoor Unit Sensors'. ASZC/DSZC communicating heat pumps have OAT and OCT sensors; ASXC/DSXC communicating ACs have OAT. Text names ASZC/DSZC/ASXC/DSXC; GSXC/GSZC are covered by the same manual. Other models not checked.. Status verified. Source P2-DKGD-GDM-010, p. 42 'Temperature Sensors'.

| Temp (F) | Resistance (ohm) |
|---|---|
| -40 | 336000 |
| -31 | 242700 |
| -22 | 177000 |
| -13 | 130400 |
| -4 | 97060 |
| 5 | 72940 |
| 14 | 55319 |
| 23 | 42324 |
| 32 | 32654 |
| 41 | 25396 |
| 50 | 19903 |
| 59 | 15714 |
| 68 | 12493 |
| 77 | 10000 |
| 86 | 8056 |
| 95 | 6530 |
| 104 | 5327 |
| 113 | 4370 |
| 122 | 3603 |
| 134 | 2986 |
| 140 | 2488 |
| 149 | 2083 |
| 158 | 1752 |
| 167 | 1480 |
| 176 | 1255 |

All 25 printed rows, re-sorted by temperature (printed in 5 columns). Row '134' F is printed as 134 (sequence steps 9 F, so 131 may be intended) - kept as printed. '10kW' in the text means 10 kohm. Two reads agreed.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | High pressure switch (R-410A): opens 610 ±10 psig, closes 420 ±25 psig; low pressure opens 21 psig, resets ~50 psig | HP open at 610 PSIG +/- 10 PSIG, close at 420 PSIG +/- 25 PSIG; LP open at 21 PSIG, auto reset at approximately 50 PSIG | models GSXC*, GSZC*, ASXC*, ASZC*, DSXC*, DSZC*; GSXC/GSZC/ASXC/ASZC/DSXC/DSZC (R-410A). Source scope: RS6200007r27 R-410A communicating condensers/heat pumps. R-32 DC3SEA/DH4SEA HP switch is 660 psig (DKN-001). Other models not checked. | verified | P2-DKGD-GDM-011, p. 34 |
| setpoint | Defrost: interval 30/60/90/120 min by UC PCB dipswitch; terminates at OCT ~75°F or 10 min max; test = TEST+RECALL ~3 s | 30, 60, 90 or 120 minutes; terminate approximately 75 F coil or 10 minutes maximum | models GSZC*, ASZC*, DSZC*; GSZC/ASZC/DSZC communicating heat pumps. Source scope: RS6200007r27 communicating heat pumps; other Goodman heat pumps (non-communicating, PCBDM defrost boards) not checked. | verified | P2-DKGD-GDM-012, p. 19-20 (operation), p. 42 (Testing Defrost Control) |

