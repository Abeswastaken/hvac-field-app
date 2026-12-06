# Goodman add-on (indoor unit): Split system air handler / fan coil

Overlay `split-ac-hp--goodman-indoor` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Goodman entries about the indoor unit of a split system (air handler, fan coil or system control), moved out of split-ac-hp--goodman in phase 3 with their text, scope and sources unchanged. Applies when the indoor unit's make is Goodman.

**Matches make:** Goodman (also: Amana, Janitrol, Goodman Manufacturing).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** ComfortBridge.

**Scope:** Families the research looked at for Goodman: Single-stage 92/96% furnaces (GM9S92/GM9S96/GC9S96, Amana AM9S92/AM9S96/AC9S96); Single-stage 92/96% furnaces (GR9S92/GR9S96/GD9S96, Amana AR9S92/AR9S96/AD9S96); 80% single-stage furnaces (GR9S80/GD9S80, Amana AR9S80/AD9S80); Communicating split ACs / heat pumps GSXC / GSZC (Amana ASXC/ASZC, Daikin DSXC/DSZC); R-32 horizontal package AC / heat pump (PCH3, PHH3, PHH5; Goodman and Amana); A/GPG 13.4 SEER2 M-series package gas-electric (GPGM3*, APGM3*); 80% two-stage furnaces GM9C80/GC9C80 (Amana AM9C80/AC9C80); R-410A multi-position package AC / heat pump (GPCM3, A/GPHM3, A/GPHM5); GPG 16 SEER M-series package gas-electric (GPG16**M41); AVPTC**14 ComfortBridge air handler; AVPVC**14 air handler. Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman documents list the Amana model numbers alongside the Goodman ones; Daikin is a separate overlay. Phase 3: indoor unit entries only.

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

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Non-communicating indoor airflow = tonnage selection x 400 CFM; heat pump heating airflow trim -10% to +10% (default 0%); low-stage HP heat 70% of high stage (default) | Airflow = Tonnage Selection x 400; Heat Pump Indoor Airflow Trim default 0% (range -10% to +10%, 2% steps); low stage HP heating 70% default | models AVPTC*14*; AVPTC**14 ComfortBridge. Source scope: Goodman/Amana AVPTC**14 air handlers with non-communicating outdoor units. The document does not state outright that HP heating base airflow equals the 400 CFM/ton cooling base; it gives a separate HP airflow trim. | secondary | P2-O2-O2-015, pp. 19 and 22 |

