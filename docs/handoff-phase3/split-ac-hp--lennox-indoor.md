# Lennox add-on (indoor unit): Split system air handler / fan coil

Overlay `split-ac-hp--lennox-indoor` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

Lennox entries about the indoor unit of a split system (air handler, fan coil or system control), moved out of split-ac-hp--lennox in phase 3 with their text, scope and sources unchanged. Applies when the indoor unit's make is Lennox.

**Matches make:** Lennox (also: Lennox International, Lennox Commercial).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** RDS (refrigerant detection system).

**Scope:** Families the research looked at for Lennox: Energence / Strategos rooftop (Prodigy 2.0 M3); LGH 3-6 ton rooftop; LGH 7.5-12.5 ton rooftop; EL296 gas furnaces; SL280UHNV communicating furnace; ML180 gas furnaces; G61MP (legacy, 2003-2004 literature); Merit CBK45UHET air handler (R454B); Merit CBK43UHET air handler (R454B). Each entry carries its own model scope; an entry applies only to the models its source covers. Allied, Armstrong Air, Ducane and AirEase are not matched automatically (own model numbers). Phase 3: indoor unit entries only.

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

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Cooling speed set for 400 CFM per nominal ton at 0.5 in. static; adjust to ~400 CFM/ton when matched with other sizes | 400 cfm per nominal ton at 0.5 in. w.c. | models CBK45UHET*, CBK43UHET*; Merit CBK45UHET / CBK43UHET. Source scope: Lennox Merit CBK45UHET (and CBK43UHET p. 4 states the same 400 CFM per nominal ton cooling speed). No separate HP heating airflow; tap 4 (electric heat) also 400 SCFM per ton. | verified | P2-O2-O2-013, p. 4, Table 1 and Air Flow |
| spec | Minimum airflow when RDS initiates mitigation: factory set 350 CFM per ton | 350 CFM Per Ton | models CBK45UHET*; Merit CBK45UHET. Source scope: Lennox CBK45UHET R454B air handler with RDS; A2L leak mitigation only, not a heating or cooling airflow target. | verified | P2-O2-O2-014, p. 4, Air Flow |

