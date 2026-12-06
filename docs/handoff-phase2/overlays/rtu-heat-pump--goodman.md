# Goodman add-on: Packaged rooftop heat pump

Overlay `rtu-heat-pump--goodman` v1.0.0, extends `rtu-heat-pump@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Goodman add-on for Packaged rooftop heat pump: 9 entries read in Goodman documents (8 verified, 1 conflicting). Known issues apply only to the models named in their scope.

**Matches make:** Goodman (also: Amana, Janitrol, Goodman Manufacturing).

**Controllers with entries:** defrost control; PCBDM133 defrost control; PCBDM133.

**Scope:** Families the research looked at for Goodman: Single-stage 92/96% furnaces (GM9S92/GM9S96/GC9S96, Amana AM9S92/AM9S96/AC9S96); Single-stage 92/96% furnaces (GR9S92/GR9S96/GD9S96, Amana AR9S92/AR9S96/AD9S96); 80% single-stage furnaces (GR9S80/GD9S80, Amana AR9S80/AD9S80); Communicating split ACs / heat pumps GSXC / GSZC (Amana ASXC/ASZC, Daikin DSXC/DSZC); R-32 horizontal package AC / heat pump (PCH3, PHH3, PHH5; Goodman and Amana); A/GPG 13.4 SEER2 M-series package gas-electric (GPGM3*, APGM3*); 80% two-stage furnaces GM9C80/GC9C80 (Amana AM9C80/AC9C80); R-410A multi-position package AC / heat pump (GPCM3, A/GPHM3, A/GPHM5); GPG 16 SEER M-series package gas-electric (GPG16**M41); AVPTC**14 ComfortBridge air handler; AVPVC**14 air handler. Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman documents list the Amana model numbers alongside the Goodman ones; Daikin is a separate overlay.

## Coverage

- **sourced:** This overlay: 9 items from 2 document(s): 3 manufacturer checks, 6 setpoints, specs, parameters and notes.
- **sourced:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Furnace: OEM manometer pressure-switch procedure (9S92/9S96, 9S80, 9C80); trip-point make/break charts for *M9S96/*C9S96, *M9S92, *R9S80/*D9S80; igniter specs (37-68 ohm, 30-300 ohm carbide mini, 0.37-0.68 A); high altitude (kit only above 7,000 ft for 9S furnaces; GMVM97 orifice kit, no manifold derate, possible pressure switch change). Split: GSXC/GSZC/ASXC/ASZC/DSXC/DSZC 10k OAT/OCT table, HP 610/LP 21 psig, UC PCB defrost 30-120 min/75 F/10 min, test. Package: A/GPGM3 flash codes, gas pressures, HA03 above 2,000 ft; GPG16 M41 red/amber LED chart; PCH3/PHH3/PHH5 R-32 and GPCM3/GPHM3/GPHM5 R-410A switch settings (660/22 psig), PCBDM133 defrost and test, crankcase heater stat, charging method.
- **sourced:** Heat pump airflow research: AVPTC non-communicating airflow = tonnage selection x 400 CFM; HP heating trim +/-10%; low-stage HP heat 70% of high-stage default; duct sizing 350-450 CFM/ton of cooling.
- **missing:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): 7-segment fault/status code tables for GM9S/GR9S/GM9C/GMVM97/GMVC96/GMEC96 (tables at the back of manuals did not extract or were scrambled); pressure-switch trip charts for GMVM97, GMVC96/GMEC96, GM9C80; altitude-specific pressure switch kit tables; GSX/GSZ non-communicating defrost board fault codes; ComfortNet 7-segment codes; manufacturer service bulletins / known issues.
- **missing:** Heat pump airflow research: No Goodman statement of a required HP heating CFM/ton distinct from cooling.
- **blocked:** All Goodman research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): manualslib.com: 'Your ip blocked due to suspicious activity' (https://www.manualslib.com/manual/1188865/Goodman-Gmvm.html?page=71). Truncated extraction: RS6612015r8 GMVM97 servicing pp. 42-48 not in text; RS6621301 stops p. 32; RS6621007r2 stops p. 31; RS6200007r27 stops p. 43; RS6215002r11 (VZC20, https://hvacdirect.com/media/pdf/GVZC20 Service Manual.pdf) stops p. 34 with garbled HP switch value. RT6612021 (2009 GMVC95 technical manual, manualmachine.com) trip-point chart columns scrambled, not usable.

Documents read:
- Service and Troubleshooting, PCH3 / PHH3 / PHH5 horizontal package units (R-32), Amana and Goodman brands, RS6300016, April 2025, hvacdirect.com (distributor copy of Daikin Comfort document) <https://hvacdirect.com/media/pdf/Goodman%20R32%20Packaged%20AC%20Service%20Manual.pdf>
- Service and Troubleshooting: GPCM3 Cooling / *PHM3 Heat Pump & *PHM5 15.2 SEER(2) Heat Pump Multi Position Package Unit with R-410A, RS6300013r7, r7, March 2023, iwae.com (distributor copy of Goodman/Amana document) <https://iwae.com/media/manuals/goodman/GPHM-service.pdf>

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | High pressure control cut-out: 660 ±10 psig (p. 16) vs 610 psig (p. 38 troubleshooting) - document conflicts; reset 420 ±25 psig | p. 16: cuts-out at 660 PSIG ± 10 PSIG, resets at 420 PSIG ± 25 PSIG; p. 38: opens at 610 PSIG | models *PCH3*, *PHH3*, *PHH5*; PCH3/PHH3/PHH5 R-32 package. Source scope: RS6300016 PCH3/PHH3/PHH5 only. | conflicting | P2-DKGD-GDM-013, p. 16 'Checking High Pressure Control'; p. 38 troubleshooting chart |
| setpoint | Low pressure control: cut-out ~22 psig, cut-in ~50 psig | cut-out (open) at approximately 22 PSIG; cut-in (close) at approximately 50 PSIG | models *PCH3*, *PHH3*, *PHH5*; PCH3/PHH3/PHH5 R-32 package. Source scope: RS6300016 PCH3/PHH3/PHH5 only. (DC3SEA/DH4SEA and R-410A split manuals say 21 psig.) | verified | P2-DKGD-GDM-014, p. 15 |
| setpoint | Defrost: 30/60/90 min timing; defrost thermostat closes ~30°F, opens/terminates ~60°F | close approximately 30 F; open approximately 60 F; timing 30, 60 or 90 minutes | models *PHH3*, *PHH5*; PHH3/PHH5 R-32 package heat pump. Source scope: RS6300016 heat pump models only. | verified | P2-DKGD-GDM-015, p. 8 (operation), p. 24 (check) |
| spec | Crankcase heater thermostat: closes 67 ±5°F, opens 85 ±5°F | close at 67°F ± 5°F; open at 85°F ± 5°F | models *PCH3*, *PHH3*, *PHH5*; PCH3/PHH3/PHH5 R-32 package. Source scope: RS6300016 only. | verified | P2-DKGD-GDM-016, p. 23 |
| setpoint | High pressure control cut-out 660 ±10 psig, reset 420 +25 psig; low pressure cut-out ~22 psig, cut-in ~50 psig | HP cuts-out at 660 PSIG ± 10 PSIG, resets at 420 PSIG + 25 PSIG; LP cut-out approximately 22 PSIG, cut-in approximately 50 PSIG | models GPCM3*, GPHM3*, APHM3*, GPHM5*, APHM5*; GPCM3 / A/GPHM3 / A/GPHM5 R-410A package. Source scope: RS6300013r7 only. Note the R-410A split manual RS6200007r27 gives 610 psig for GSXC/GSZC - values differ by product line; check the switch. | verified | P2-DKGD-GDM-023, p. 13 (LP), p. 14 (HP) |
| setpoint | Defrost: jumper 30/60/90 min; sensor closes ~30°F, opens ~60°F; 12-min override | 30, 60, or 90 minutes; close approximately 30 F; open approximately 60 F; twelve minute override | models GPHM3*, APHM3*, GPHM5*, APHM5*; A/GPHM3 / A/GPHM5 R-410A package heat pump. Source scope: RS6300013r7 only (PCBDM133). Communicating GSZC UC PCB uses 30-120 min and 10 min max (GDM-012). | verified | P2-DKGD-GDM-024, p. 8 (operation), p. 21 (check) |

## Checklist items added

### Goodman: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Charge method: fixed orifice = superheat at compressor suction line; TXV = subcooling at liquid line; weigh in nameplate charge first** (verified; P2-DKGD-GDM-017). Applies to: PCH3/PHH3/PHH5 R-32 package. Source scope: RS6300016 only. Source: pp. 27-30.
- [ ] **PCBDM133 defrost test: jumper DFT to R, jump the test pins - unit should enter defrost within 21 s** (verified; P2-DKGD-GDM-025). Value: within 21 seconds. Steps: 1) Jumper the defrost thermostat: wire across DFT and R (R-DFT). 2) Remove jumper from timer pins and jump across the test pins on the defrost board. 3) System should go into defrost within 21 seconds. Controller: PCBDM133. Applies to: A/GPHM3 / A/GPHM5 R-410A package heat pump. Source scope: RS6300013r7 PCBDM133 boards only. Source: p. 21.
- [ ] **Charging: fixed orifice by superheat (suction), TXV by subcooling (liquid); heat mode = weigh in rating-plate charge** (verified; P2-DKGD-GDM-026). Applies to: GPCM3 / A/GPHM3 / A/GPHM5 R-410A package. Source scope: RS6300013r7 only. Source: pp. 23, 27-28.

