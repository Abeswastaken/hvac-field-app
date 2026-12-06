# Lennox add-on: Split system air conditioner / heat pump

Overlay `split-ac-hp--lennox` v1.0.0, extends `split-ac-hp@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Lennox add-on for Split system air conditioner / heat pump: 28 entries read in Lennox documents (25 verified, 3 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Lennox (also: Lennox International, Lennox Commercial).

**Controllers with entries:** Defrost control (100269-07 or higher per doc for 90 min default); Demand defrost control; Demand defrost control (XP16); RDS (refrigerant detection system).

**Scope:** Families the research looked at for Lennox: Energence / Strategos rooftop (Prodigy 2.0 M3); LGH 3-6 ton rooftop; LGH 7.5-12.5 ton rooftop; EL296 gas furnaces; SL280UHNV communicating furnace; ML180 gas furnaces; G61MP (legacy, 2003-2004 literature); Merit CBK45UHET air handler (R454B); Merit CBK43UHET air handler (R454B). Each entry carries its own model scope; an entry applies only to the models its source covers. Allied, Armstrong Air, Ducane and AirEase are not matched automatically (own model numbers).

## Coverage

- **sourced:** This overlay: 28 items from 4 document(s): 17 fault / alarm codes, 1 tables, 1 manufacturer checks, 9 setpoints, specs, parameters and notes.
- **sourced:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU: Prodigy 2.0 M3 alarm codes 1, 4, 5, 6, 8, 192, 193; M3 RT16/RT6/RT17 and A2 room sensor resistance tables; CO2/static sensor voltage scales; economizer checkout (P262 2/10 VDC, enthalpy 4-20 mA, PT5 limit); M3 parameters 98, 108, 110, 159; LGH 3-6 and 7.5-12.5 ton high altitude manifold tables (2001-4500 ft) and the Lennox rule above 4500 ft (2% per 1000 ft above sea level); LGH 7.5-12.5 ton high pressure switch settings by coil type, burner control and scroll vacuum protector notes. Split: ELXP 6-10 ton and EL16KP1 defrost LED tables, defrost settings, pressure switches; XP16 ambient/coil sensor table (secondary, gaps). Furnace: igniter resistance for 8 Lennox lines (39-70 ohm on current EL296, SL280UHNV, ML180; 10.9-19.7 on 2004 G61MP); flame signal tables by line; SL280UHNV 7-segment codes E200-E295; ML180UHE LED codes for control 107163-01; ML180UHE/ML180UHV altitude manifold tables and pressure switch kits; EL296UHE pressure switch set points at 4501-7500 ft.
- **sourced:** Heat pump airflow research: Air handler cooling speed ~400 CFM per nominal ton (CBK45UHET, CBK43UHET); RDS mitigation minimum 350 CFM/ton (CBK45UHET).
- **unverified:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included as unverified.
- **missing:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): M3 alarm codes 9 and up (table truncated); M2 and CORE/M4 (Enlight, Xion, Model L) alarm tables; RTU ignition control flash codes; RTU low pressure/freezestat/low ambient settings and charging tables; Raider, Landmark, Strategos-specific data; heat pump RTU (rtu-heat-pump) defrost data beyond the shared M3 controller items; split-system known issues/service bulletins (none found); SL297, ML296, EL180 (EL180 is in phase 1) codes; SL280/EL296 high altitude kit numbers; igniter part numbers (no Lennox service document read here prints one); Allied/Armstrong/Ducane/AirEase documents.
- **missing:** Heat pump airflow research: No Lennox HP heating CFM/ton found in four documents. Lennox Delta-T (temperature drop vs DB/WB) table not found in documents read; start-up checklists have only blank 'Temperature drop' fields.
- **blocked:** All Lennox research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Text truncation (not a site block): https://www.lennox.com/dA/526b549aa6/507242-07f.pdf (stops about p. 38 of 151); https://www.lennox.com/dA/2b19b90e67/1069914%7E507241-07b.pdf (stops in Table 15 at code 8); https://www.lennox.com/dA/938bc0aefe/508676-01e.pdf and https://www.lennox.com/dA/a685dd6f45/508685-01g.pdf (CORE alarm sections not reached); https://lennox-commercial-prod.dotcms.cloud/dA/7ce34e7d10/file/1069939~1008f.pdf (stops p. 35). Site refusals: manualslib.com (IP blocked), manualshive.com (bot check). Web search budget exhausted before heat pump RTU and Raider searches.
- **blocked:** Heat pump airflow research: Lennox XC21 and XP21 manual pages with likely Delta-T tables on manualslib.com (IP blocked) and manualshive.com (bot check): https://www.manualslib.com/manual/1064839/Lennox-Xc21.html?page=26 , https://manualshive.com/en/manual/lennox/xp21-024/1876736?page=28

Documents read:
- Installation Instructions, Heat Pumps 6, 7.5 and 10 Tons (ELXP Series), 508323-01, 10/2022, lennox.com <https://www.lennox.com/dA/4af7078c9e/508323-01.pdf>
- Elite Series EL16KP1 Units, Heat Pump Installation Instructions, 508406-01, 6/2025, lennox.com <https://www.lennox.com/dA/05ac6b6e78/508406-01.pdf>
- Elite Series XP16 Units Heat Pumps, Installation Instructions, 506640-01, 12/10 (supersedes 11/10), 12/2010, archive.org (ManualsOnline mirror of the Lennox document) <https://archive.org/download/manualsonline-id-4a0ca56a-af7f-4082-a8f4-4c8427d7732c/4a0ca56a-af7f-4082-a8f4-4c8427d7732c.pdf>
- Installation Instructions, Multi-Position Air Handlers (Merit Series) CBK45UHET, R454B, 508438-01, 01, 3/2025, lennox.com <https://www.lennox.com/dA/d77afce347/508438-01.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| Green DS2 OFF / Red DS1 OFF | Power problem |  | Defrost control (100269-07 or higher per doc for 90 min default) | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-097, Table 3 Defrost Control Board Diagnostic LEDs |
| Green DS2 Simultaneous slow flash / Red DS1 Simultaneous slow flash | Normal operation |  | Defrost control (100269-07 or higher per doc for 90 min default) | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-098, Table 3 Defrost Control Board Diagnostic LEDs |
| Green DS2 Alternating slow flash / Red DS1 Alternating slow flash | 5-min. anti-short cycle delay |  | Defrost control (100269-07 or higher per doc for 90 min default) | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-099, Table 3 Defrost Control Board Diagnostic LEDs |
| Green DS2 OFF / Red DS1 Slow Flash | Loss-of-Charge Fault |  | Defrost control (100269-07 or higher per doc for 90 min default) | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-100, Table 3 Defrost Control Board Diagnostic LEDs |
| Green DS2 OFF / Red DS1 ON | Loss-of-Charge Lockout |  | Defrost control (100269-07 or higher per doc for 90 min default) | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-101, Table 3 Defrost Control Board Diagnostic LEDs |
| Green DS2 Slow Flash / Red DS1 OFF | High Pressure Fault |  | Defrost control (100269-07 or higher per doc for 90 min default) | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-102, Table 3 Defrost Control Board Diagnostic LEDs |
| Green DS2 ON / Red DS1 OFF | High Pressure Lockout |  | Defrost control (100269-07 or higher per doc for 90 min default) | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-103, Table 3 Defrost Control Board Diagnostic LEDs |
| Green DS2 OFF / Red DS1 OFF | Power problem | Check transformer output (24 V) first | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-109, p. 19, Table 3 |
| Green DS2 Simultaneous SLOW Flash / Red DS1 Simultaneous SLOW Flash | Normal operation |  | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-110, p. 19, Table 3 |
| Green DS2 Alternating SLOW Flash / Red DS1 Alternating SLOW Flash | 5-minute anti-short cycle delay |  | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-111, p. 19, Table 3 |
| Green DS2 Simultaneous FAST Flash / Red DS1 Simultaneous FAST Flash | Ambient Sensor Problem | Control falls back to time/temperature defrost; check ambient sensor | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-112, p. 19, Table 3 |
| Green DS2 Alternating FAST Flash / Red DS1 Alternating FAST Flash | Coil Sensor Problem | Demand and timed defrost disabled (heat/cool continue); check coil sensor | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-113, p. 19, Table 3 |
| Green DS2 ON / Red DS1 ON | Demand Defrost Control Failure | Cycle 24 V power; replace control if code persists | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-114, p. 19, Table 3 |
| Green DS2 OFF / Red DS1 SLOW Flash | Low Pressure Fault |  | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-115, p. 19, Table 3 |
| Green DS2 OFF / Red DS1 ON | Low Pressure Lockout |  | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-116, p. 19, Table 3 |
| Green DS2 SLOW Flash / Red DS1 OFF | High Pressure Fault |  | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-117, p. 19, Table 3 |
| Green DS2 ON / Red DS1 OFF | High Pressure Lockout |  | Demand defrost control | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-118, p. 19, Table 3 |

## Tables

### Ambient (RT13) and coil (RT21) sensor temperature/resistance

Kind sensor_resistance. Scope: models XP16-024-230, XP16-036-230, XP16-048-230, XP16-060-230; XP16 heat pump. Source scope: Document covers XP16-024/036/048/060 (2010). Same sensor family may be used on other Lennox demand defrost units but not checked.. Status secondary. Source P2-LENN-LNX-121, Table 12.

| Temp (F) | Resistance (ohm) |
|---|---|
| 136.3 | 2680 |
| 133.1 | 2859 |
| 130.1 | 3040 |
| 127.3 | 3223 |
| 124.7 | 3407 |
| 122.1 | 3592 |
| 119.7 | 3779 |
| 117.5 | 3968 |
| 115.3 | 4159 |
| 113.2 | 4351 |
| 111.2 | 4544 |
| 109.3 | 4740 |
| 107.4 | 4937 |
| 105.6 | 5136 |
| 103.9 | 5336 |
| 102.3 | 5539 |
| 100.6 | 5743 |
| 99.1 | 5949 |
| 97.6 | 6157 |
| 96.1 | 6367 |
| 94.7 | 6578 |
| 93.3 | 6792 |
| 92.0 | 7007 |
| 90.6 | 7225 |
| 89.4 | 7444 |
| 88.1 | 7666 |
| 86.9 | 7890 |
| 85.7 | 8115 |
| 84.5 | 8343 |
| 83.4 | 8573 |
| 82.3 | 8806 |
| 81.2 | 9040 |
| 80.1 | 9277 |
| 79.0 | 9516 |
| 78.0 | 9757 |
| 77.0 | 10001 |
| 76.0 | 10247 |
| 75.0 | 10496 |
| 74.1 | 10747 |
| 73.1 | 11000 |
| 72.2 | 11256 |
| 71.3 | 11515 |
| 70.4 | 11776 |
| 69.5 | 12040 |
| 68.6 | 12306 |
| 67.7 | 12575 |
| 66.9 | 12847 |
| 66.0 | 13122 |
| 65.2 | 13400 |
| 64.4 | 13681 |
| 63.6 | 13964 |
| 62.8 | 14251 |
| 62.0 | 14540 |
| 61.2 | 14833 |
| 60.5 | 15129 |
| 56.8 | 16657 |
| 56.0 | 16973 |
| 55.3 | 17293 |
| 54.6 | 17616 |
| 53.9 | 17942 |
| 53.2 | 18273 |
| 52.5 | 18607 |
| 51.9 | 18945 |
| 51.2 | 19287 |
| 50.5 | 19633 |
| 49.9 | 19982 |
| 49.2 | 20336 |
| 48.5 | 20695 |
| 47.9 | 21057 |
| 47.3 | 21424 |
| 46.6 | 21795 |
| 46.0 | 22171 |
| 45.4 | 22551 |
| 44.7 | 22936 |
| 44.1 | 23326 |
| 43.5 | 23720 |
| 42.9 | 24120 |
| 42.3 | 24525 |
| 41.7 | 24934 |
| 41.1 | 25349 |
| 40.5 | 25769 |
| 39.9 | 26195 |
| 39.3 | 26626 |
| 38.7 | 27063 |
| 38.1 | 27505 |
| 37.5 | 27954 |
| 37.0 | 28408 |
| 36.4 | 28868 |
| 35.8 | 29335 |
| 35.2 | 29808 |
| 34.7 | 30288 |
| 34.1 | 30774 |
| 33.5 | 31267 |
| 33.0 | 31766 |
| 32.4 | 32273 |
| 31.9 | 32787 |
| 31.3 | 33309 |
| 30.7 | 33837 |
| 30.2 | 34374 |
| 29.6 | 34918 |
| 29.1 | 35471 |
| 28.6 | 36031 |
| 28.0 | 36600 |
| 27.5 | 37177 |
| 26.9 | 37764 |
| 26.4 | 38359 |
| 25.8 | 38963 |
| 25.3 | 39577 |
| 24.8 | 40200 |
| 24.2 | 40833 |
| 21.6 | 44154 |
| 21.0 | 44851 |
| 20.5 | 45560 |
| 20.0 | 46281 |
| 19.4 | 47014 |
| 18.9 | 47759 |
| 18.4 | 48517 |
| 17.8 | 49289 |
| 17.3 | 50074 |
| 16.8 | 50873 |
| 16.3 | 51686 |
| 15.7 | 52514 |
| 15.2 | 53356 |
| 14.7 | 54215 |
| 14.1 | 55089 |
| 13.6 | 55979 |
| 13.1 | 56887 |
| 12.5 | 57811 |
| 12.0 | 58754 |
| 11.5 | 59715 |
| 11.0 | 60694 |
| 10.4 | 61693 |
| 9.9 | 62712 |
| 9.3 | 63752 |
| 8.8 | 64812 |
| 8.3 | 65895 |
| 7.7 | 67000 |
| 7.2 | 68128 |
| 6.7 | 69281 |
| 6.1 | 70458 |
| 5.6 | 71661 |
| 5.0 | 72890 |
| 4.5 | 74147 |
| 3.9 | 75431 |
| 3.4 | 76745 |
| 2.8 | 78090 |
| 2.3 | 79465 |
| 1.7 | 80873 |
| 1.2 | 82314 |
| 0.6 | 83790 |
| 0.0 | 85302 |
| -0.5 | 86852 |
| -1.1 | 88440 |
| -1.7 | 90068 |
| -2.2 | 91738 |
| -2.8 | 93452 |
| -3.4 | 95211 |
| -4.0 | 97016 |
| -4.6 | 98870 |
| -5.2 | 100775 |
| -5.7 | 102733 |
| -6.3 | 104746 |
| -6.9 | 106817 |
| -7.5 | 108948 |
| -8.2 | 111141 |
| -11.3 | 123152 |
| -11.9 | 125787 |
| -12.6 | 128508 |
| -13.2 | 131320 |
| -13.9 | 134227 |
| -14.5 | 137234 |
| -15.2 | 140347 |
| -15.9 | 143571 |
| -16.5 | 146913 |
| -17.2 | 150378 |
| -17.9 | 153974 |
| -18.6 | 157708 |
| -19.3 | 161588 |
| -20.1 | 165624 |
| -20.8 | 169824 |
| -21.5 | 174200 |
| -22.3 | 178762 |
| -23.0 | 183522 |
| -23.8 | 188493 |
| -24.6 | 193691 |
| -25.4 | 199130 |
| -26.2 | 204829 |
| -27.0 | 210805 |
| -27.8 | 217080 |
| -28.7 | 223677 |
| -29.5 | 230621 |
| -30.4 | 237941 |
| -31.3 | 245667 |
| -32.2 | 253834 |
| -33.2 | 262482 |
| -34.1 | 271655 |
| -35.1 | 281400 |
| -36.1 | 291774 |
| -37.1 | 302840 |
| -38.2 | 314669 |
| -39.2 | 327343 |

Rows as extracted; 26 spot values agreed on a second read. Rows between 60.5 and 56.8 F, between 24.2 and 21.6 F, and between -8.2 and -11.3 F are missing from the extracted text (likely lost at column breaks): do not interpolate. Mirror-hosted 2010 document, hence secondary. Table 11 summary: outdoor and coil -35 to 120 F = 280,000 to 3,750 ohm (pins 3&4 black, 5&6 brown); discharge 24 to 350 F = 41,000 to 103 ohm (pins 1&2 yellow).

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Defrost thermostat: closes 35 F (072/090) or 42 F (120); terminates when liquid line reaches 60 F (072/090) or 70 F (120) | Close 35 F / open 60 F (072, 090); close 42 F / open 70 F (120) | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-104, defrost system description |
| setpoint | Defrost interval 30/60/90 min (factory default 90); max defrost 14 min, not adjustable | 30/60/90 min, default 90; max 14 min | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. Default 90 min stated for control 100269-07 or higher. | verified | P2-LENN-LNX-105, defrost control |
| setpoint | High pressure switch S4 (auto reset): trip 640 psig, reset 475 psig | Trip 640 psig; reset 475 psig | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-106, pressure switch section |
| setpoint | Loss-of-charge switch S87 (liquid line, auto reset): opens 40 psi, closes 90 psi | Opens 40 psi; closes 90 psi | models EL072XPSS, EL090XPSS, EL120XPSS; ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. | verified | P2-LENN-LNX-107, pressure switch section |
| setpoint | Defrost termination (P1 shunt): 50/70/90/100 F, factory 50 F; no shunt = 90 F | Factory 50 F; options 50/70/90/100 F; default 90 F if shunt missing | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | verified | P2-LENN-LNX-119, p. 18 |
| setpoint | Pressure switches: high S4 opens 590 ± 15, resets 418 ± 15 psig; low S87 closes above 40 ± 5 psig | HP 590/418 psig; LP close 40 psig | models EL16KP1-018-230, EL16KP1-024-230, EL16KP1-030-230, EL16KP1-036-230, EL16KP1-042-230, EL16KP1-048-230, EL16KP1-060-230; EL16KP1 heat pump. Source scope: Document covers EL16KP1 heat pumps (018-060); other models not checked. | secondary | P2-LENN-LNX-120, pressure switch section |
| setpoint | Pressure switches: high S4 trip 590 psig, reset 418; low S87 trip 25 psig, reset 40 psig (ignored during/after defrost and 90 s after start) | HP 590/418 psig; LP 25/40 psig | models XP16-024-230, XP16-036-230, XP16-048-230, XP16-060-230; XP16 heat pump. Source scope: XP16 (2010 document). | secondary | P2-LENN-LNX-122, pressure switch text |
| spec | Cooling speed set for 400 CFM per nominal ton at 0.5 in. static; adjust to ~400 CFM/ton when matched with other sizes | 400 cfm per nominal ton at 0.5 in. w.c. | models CBK45UHET*, CBK43UHET*; Merit CBK45UHET / CBK43UHET. Source scope: Lennox Merit CBK45UHET (and CBK43UHET p. 4 states the same 400 CFM per nominal ton cooling speed). No separate HP heating airflow; tap 4 (electric heat) also 400 SCFM per ton. | verified | P2-O2-O2-013, p. 4, Table 1 and Air Flow |
| spec | Minimum airflow when RDS initiates mitigation: factory set 350 CFM per ton | 350 CFM Per Ton | models CBK45UHET*; Merit CBK45UHET. Source scope: Lennox CBK45UHET R454B air handler with RDS; A2L leak mitigation only, not a heating or cooling airflow target. | verified | P2-O2-O2-014, p. 4, Air Flow |

## Checklist items added

### Lennox: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Charge using the HFC-410A charging information label in the unit** (verified; P2-LENN-LNX-108). Applies to: ELXP 6-10 ton split heat pump. Source scope: Document covers ELXP split heat pumps EL072XPSS, EL090XPSS, EL120XPSS (6-10 ton); other models not checked. Source: charging section.

