# York furnace add-on: Split system with a gas furnace indoor unit

Overlay `split-ac-hp--york-furnace` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

The phase 2 York gas furnace entries (furnace-gas--york 1.0.0), placed on the indoor unit of a split system. Applies when the indoor unit's make is York and its type is a gas furnace (or not yet entered). Entry text, models, values and sources are those of furnace-gas--york; only the asset keys are renamed to the indoor unit's keys.

**Matches make:** York (also: YORK, Johnson Controls, JCI, Johnson Controls Ducted Systems, York International).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Applies only when:** indoor.type is empty or furnace_gas (a tech can still add it by hand).

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** Integrated furnace control S1-33103010000 (replacement kit; single-stage 115 VAC HSI); Furnace ignition control (two-stage; has high-fire pressure switch code 13); Modulating furnace control.

**Scope:** Families the research looked at for York: York RTUs with Smart Equipment control (Sun/Predator/Choice ZF/ZR/ZH/ZJ/ZT etc., Series 40/Millennium mentioned); Predator DM (export 380 V); JCI PHG4 single-package heat pump with gas heat (dual fuel), 2-5 ton residential; York PC/PD commercial split condensing units and heat pumps, 7.5-20 ton (Simplicity SE UCB); York Affinity YP9C modulating furnace (also CP9C/LP9C/TP9C); York TM9E / TM9V residential furnaces. Each entry carries its own model scope; an entry applies only to the models its source covers. Coleman, Luxaire, Champion and Fraser-Johnston are not matched automatically; one furnace item names Coleman and Luxaire in its own scope. Phase 3: same entries as furnace-gas--york, read against the split system's indoor unit.

## Coverage

- **sourced:** This overlay: 11 items from 5 document(s): 2 fault / alarm codes, 3 tables, 2 manufacturer checks, 4 setpoints, specs, parameters and notes.
- **sourced:** All York research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU (rtu-gas-electric): Smart Equipment (SEC) alarm meanings and check steps for heat (limit, gas valve MV), cooling (LPS/HPS/coil freeze/fan OL/APS/VFD/smoke), sensor, low-voltage, firmware and economizer alarms; LPS 50/71 psig and HPS 625/500 psig; coil freeze 26 F; OA cutouts (heat 75 F, cool 45 F); reset-lockout procedure and firmware 4.0 LP-lockout quirk; phantom economizer alarm known issue; VFD fan defaults and P5 signal check; ZF180-300 voltage limits; old DM090-150 380 V flash code table. rtu-heat-pump: PHG4 packaged HP/gas fault codes, ignition codes, demand defrost timing; SE defrost 30 s compressor delay. split-ac-hp: York PC/PD 7.5-20 ton (commercial split) Simplicity SE UCB terminal/LED/lockout logic, 10K Type III sensors (3.625 VDC open), time-temp defrost control values, limits, crankcase 8 h, charging notes. furnace-gas: S1-33103010000 replacement IFC full LED table and flame current; two-stage furnace codes 5-13 red (form 701379); TM9E high-altitude (factory 0-7,999 ft, pressure switch >5,000 ft, vent lengths 4,001-6,000 ft); TM9V altitude pressure switch kits; YP9C auto-derate and 5,000 ft orifice column.
- **unverified:** All York research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included. Third-party US Air Conditioning Distributors SSE commissioning sheet seen (typical fan % values match York sheet) but not used as a source.
- **missing:** All York research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Simplicity / Simplicity Lite / Simplicity SE UCB flash-code tables and RTU ignition control flash codes for current US ZF/ZR/ZH/ZJ/XP/XN/ZT units (in IOM figures, which are images, or in PDF pages past the text-extraction cutoff). Any York 10K Type III resistance-vs-temperature table (always an image). Residential split HP demand-defrost board codes and defrost sensor tables (YHE/YZH/Affinity YXV/YZV, Coleman/Luxaire equivalents) - no readable doc found. Furnace igniter resistance specs, TM9/TG9/TM8 full IFC tables from the OEM IOM, inlet gas pressure tables. York/JCI service bulletins (none found publicly). Economizer (JADE/RRS) settings beyond SE alarms. Web search budget was exhausted partway, which ended the hunt for split-HP and service-bulletin documents.
- **blocked:** All York research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): manualslib.com (IP blocked), manualshive.com (Anubis bot wall), all-guidesbox.com and usair-eng.com (fetch errors), homeappliance.manualsonline.com other pages (robots). PDFs truncated by the fetch tool: ZF036-072 5188244-YIM-B-1016 (fwwebb, text ends p. 38; flash codes p. 58), ZF180-300 5287207-YIM-G-0119 (docs.johnsoncontrols.com/ductedsystems/api/khub/documents/_7A9tiJG6dsNCI9usyDdqw/content, ends p. 31), ZF 15-25 5168270-YIM-C-0516 (ends p. 34), TM9E 6019630-UIM-F-0423 (ends p. 26), YP9C 1083292-UIM-H-0817 (ends p. 30). ZE036-060 5188235-YIM-B-1016 on manualmachine.com: flash-code tables are figures (Figure 30 Simplicity Lite UCB codes, Figure 31 ignition codes), text absent.

Documents read:
- Accessory Kit Installation Manual, Ignition Control P/N S1-33103010000, 035-22285-002-A-0912, A, 2012 (0912), supplyhouse.com (S3 product files) <https://s3.amazonaws.com/s3.supplyhouse.com/product_files/035-22285-002-a-0912.pdf>
- Installation Manual, Residential Gas Furnaces, Single Stage ECM (TM9E), 6019630-UIM-F-0423, F, 0423 suffix (not stated), hornlake.yorknow.com (York dealer site) <https://hornlake.yorknow.com/pub/media/documentation/tm9e_installguide.pdf>
- Technical Guide, 96% two-stage variable speed multi-position gas furnace TM9V (Coleman brand), 444556-CTG-A-0209, A, 2008 copyright (0209), manualmachine.com (OCR text) <https://manualmachine.com/coleman/tm9v/19556961-technical-manual>
- Furnace installation manual (page 37, diagnostics) - title page not readable, 701379-UIM-C-0712, C, 0712 suffix, homeappliance.manualsonline.com (site URL labels it TM9V MP) <https://homeappliance.manualsonline.com/manuals/mfg/johnson_controls_inc/tm9vmp.html?p=37>
- Installation Manual, Modulating ECM Residential Gas Furnaces YP9C/CP9C/LP9C/TP9C, 1083292-UIM-H-0817, H, 0817 suffix, inspectapedia.com <https://inspectapedia.com/heat/York-YP-CP-LP-TP-Modulating-ECM-Gas-Furnace-Manual.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| LED table | Furnace control LED codes (S1-33103010000): Status/fault LED codes | 3 red: check inducer, blocked vent, broken pressure switch hose, faulty switch / 4 red: dirty filter, undersized duct, wrong blower speed or firing rate, bad blower motor, blown board fuse / 5 red: combustion air, inducer, heat exchanger/burner; reset rollout then cycle 24 VAC / 7/8 red: gas pressure, gas valve, flame sensor, HSI, burner / 9 red: polarity, furnace ground, flame probe not shorted to chassis / Codes 6, 7, 8 auto-reset 60 min after lockout | Integrated furnace control S1-33103010000 (replacement kit; single-stage 115 VAC HSI) | JCI residential single-stage HSI furnaces. models as printed: York/Coleman/Luxaire single-stage 115 VAC HSI furnaces with S1-33103010000 control. Source scope: Kit doc says for 'ALL SINGLE-STAGE 115VAC MODELS WITH HSI' and replaces S1-03109167000, S1-03101933000, S1-03101267000/001, S1-03100662000, S1-03101250000, S1-03101266000, S1-03101284000, S1-03101973000, S1-03101972000, 265901, 265902, 539617. Codes apply to a furnace fitted with this control; OEM boards in other furnaces may differ. | verified | P2-YORK-YK-101, Diagnostics section |
| | table: Slow green flash / Normal operation; Slow amber flash / Normal operation with call for heat; Rapid red flash / Twinning error, incorrect 24V phasing; Rapid amber flash / Flame sense current below 1.5 microamps; 4 amber flashes / Y signal from thermostat without G signal; 1 red flash / Flame sensed with no call for heat (inducer and blower run; leaking/slow-closing gas valve typical); 2 red flashes / N.O. pressure switch contacts stuck closed; 3 red flashes / N.O. pressure switch did not close after inducer energized; 4 red flashes / Primary or auxiliary limit opened (blower and inducer keep running); 5 red flashes / Rollout switch opened (manual reset); 6 red flashes / Pressure switch opened 4 times during call for heat; 1 h lockout; 7 red flashes / Flame not established (3 tries); 1 h lockout; 8 red flashes / Flame lost 5 times (4 recycles); 1 h lockout; 9 red flashes / Reversed line polarity or grounding problem; 10 red flashes / Gas flow with no call for heat; check gas valve and wiring; 11 red flashes / Primary/aux limit open more than 5 min (usually failed blower motor/wheel); hard lockout, cycle 24 VAC to clear; 12 red flashes / Open igniter circuit (loose/disconnected wire or cracked igniter); Steady on red / Control failure; replace control; 2 green flashes / No error codes in memory; 3 green flashes / Error memory cleared | | | | | |
| partial table | Two-stage furnace control codes 5-13 red, 4 amber (form 701379-UIM-C-0712 p. 37): LED fault codes (partial) |  | Furnace ignition control (two-stage; has high-fire pressure switch code 13) | JCI two-stage furnace (likely TM9V). models as printed: Furnace with form 701379-UIM-C-0712 (site labels TM9V MP). Source scope: Only p. 37 of form 701379-UIM-C-0712 read; the page itself does not name models (hosting URL says TM9V MP). Codes 1-4 red and green/amber normal codes are on p. 36, which was blocked. | secondary | P2-YORK-YK-108, p. 37 |
| | table: 5 red / Limit circuit open more than 15 minutes, usually a manual-reset rollout switch / Hard; 6 red / Pressure switch opened four times during the call for heat / Soft, 1 h; 7 red / Flame not established during three trials for ignition / Soft, 1 h; 8 red / Flame lost five times (four recycles) during heating cycle / Soft, 1 h; 9 red / Reversed line voltage polarity, grounding problem or reversed low voltage transformer wires / No ignition until corrected; 10 red / Gas valve energized with no call for heat / No ignition while present; 11 red / Limit circuit open more than 5 and less than 15 minutes (often failed blower motor/wheel) / Hard; 13 red / High-fire pressure switch open when it should be closed (check partly blocked vent or loose wire before replacing switch) / not stated; 4 amber / Y signal without G signal; furnace runs normally, wiring problem / none | | | | | |

## Tables

### TM9E factory built for natural gas 0-7,999 ft; no manifold change needed at 5,000 ft (Table 4)

Kind specs. Scope: models TM9E*; York TM9E 95% single-stage ECM. Source scope: Document covers TM9E series only (6019630-UIM-F-0423); other York furnaces not checked. Model TM9E026A08MP12 approved up to 7,800 ft only.. Status verified. Source P2-YORK-YK-103, p. 10, Table 4; p. 22.

| Gas heating value (Btu/ft3) | 0-7999 ft (in. w.c.) | 8000-8999 ft (in. w.c.) | 9000-9999 ft (in. w.c.) |
|---|---|---|---|
| 800 | 3.5 | 3.5 | 3.5 |
| 850 | 3.5 | 3.5 | 3.5 |
| 900 | 3.5 | 3.5 | 3.5 |
| 950 | 3.5 | 3.5 | 3.3 |
| 1000 | 3.5 | 3.2 | 2.9 |
| 1050 | 3.5 | 2.9 | 2.7 |
| 1100 | 3.2 | 2.7 | 2.4 |
| 2500 (LP) | 9.8 | 8.2 | 7.5 |

Table 4 = nominal manifold pressure, high fire. Read twice, rows agreed. Doc gives no %/1,000 ft derate; uses heating-value table instead. Value as printed: Natural gas: factory set for 0-7,999 ft; manifold pressure change only above 7,999 ft per Table 4.

### TM9E max equivalent vent length, 4,001-6,000 ft

Kind specs. Scope: models TM9E*; York TM9E 95% single-stage ECM. Source scope: TM9E only (Table 6). Only the two bands around 5,000 ft captured here; full table has bands to 10,000 ft.. Status verified. Source P2-YORK-YK-105, pp. 20-21, Table 6.

| Altitude band | Input (Btu/h) | Pipe (in.) | Max equiv. length (ft) |
|---|---|---|---|
| 4,001-5,000 | 26000 | 2 | 50 |
| 4,001-5,000 | 26000 | 3 | 75 |
| 4,001-5,000 | 26000 | 4 | 140 |
| 4,001-5,000 | 40000 | 2 | 50 |
| 4,001-5,000 | 40000 | 3 | 75 |
| 4,001-5,000 | 40000 | 4 | 140 |
| 4,001-5,000 | 60000 | 2 | 50 |
| 4,001-5,000 | 60000 | 3 | 75 |
| 4,001-5,000 | 60000 | 4 | 140 |
| 4,001-5,000 | 80000 | 2 | 50 |
| 4,001-5,000 | 80000 | 3 | 75 |
| 4,001-5,000 | 80000 | 4 | 140 |
| 4,001-5,000 | 100000 | 2 | 15 |
| 4,001-5,000 | 100000 | 3 | 75 |
| 4,001-5,000 | 100000 | 4 | 140 |
| 4,001-5,000 | 120000 | 3 | 75 |
| 4,001-5,000 | 120000 | 4 | 140 |
| 5,001-6,000 | 26000 | 2 | 45 |
| 5,001-6,000 | 26000 | 3 | 70 |
| 5,001-6,000 | 26000 | 4 | 135 |
| 5,001-6,000 | 40000 | 2 | 45 |
| 5,001-6,000 | 40000 | 3 | 70 |
| 5,001-6,000 | 40000 | 4 | 135 |
| 5,001-6,000 | 60000 | 2 | 45 |
| 5,001-6,000 | 60000 | 3 | 70 |
| 5,001-6,000 | 60000 | 4 | 135 |
| 5,001-6,000 | 80000 | 2 | 35 |
| 5,001-6,000 | 80000 | 3 | 70 |
| 5,001-6,000 | 80000 | 4 | 135 |
| 5,001-6,000 | 100000 | 2 | 10 |
| 5,001-6,000 | 100000 | 3 | 70 |
| 5,001-6,000 | 100000 | 4 | 135 |
| 5,001-6,000 | 120000 | 3 | 70 |
| 5,001-6,000 | 120000 | 4 | 135 |

Read twice, rows agreed. Note 100k on 2-in. pipe is only 15 ft (4,001-5,000) / 10 ft (5,001-6,000).

### YP9C high-altitude orifice drill size, 5,000 ft column (Table 5)

Kind specs. Scope: models YP9C*, CP9C*, LP9C*, TP9C*; York Affinity YP9C modulating furnace. Source scope: Document covers YP9C/CP9C/LP9C/TP9C modulating furnaces only (1083292-UIM-H-0817).. Status secondary. Source P2-YORK-YK-111, Table 5, High Altitude Orifices.

| Actual Rate (percent of nameplate) | Orifice drill size at 5,000 ft |
|---|---|
| 100 | 49 |
| 95 | 48 |
| 90 | 47 |
| 85 | 46 |
| 80 | 45 |
| 75 | 45 |
| 70 | 44 |
| 65 | 43 |
| 60 | 42 |
| 55 | 41 |
| 50 | 40 |

Two reads agree on the 5,000 ft column (header row under 5,000 ft shows 80%). The doc does not explain how to pick the 'actual rate' row; confirm with the full IOM/orifice kit instructions before changing orifices. Max 0.5 psig (14 in. w.c.) at gas valve.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Flame sense current: normal about 3.7 uA DC; low-flame warning below 1.5 uA; lockout 0.1 uA DC | Normal approx. 3.7 uA DC; warning (rapid amber) below 1.5 uA; control lockout point 0.1 uA DC | JCI residential single-stage HSI furnaces. models as printed: Furnaces with S1-33103010000 control. Source scope: Kit doc says for 'ALL SINGLE-STAGE 115VAC MODELS WITH HSI' and replaces S1-03109167000, S1-03101933000, S1-03101267000/001, S1-03100662000, S1-03101250000, S1-03101266000, S1-03101284000, S1-03101973000, S1-03101972000, 265901, 265902, 539617. Codes apply to a furnace fitted with this control; OEM boards in other furnaces may differ. | verified | P2-YORK-YK-102, Diagnostics / flame sense |
| spec | Gas supply: regulator must keep pressure to gas valve at or below 0.5 psig (14 in. w.c.) | Max 0.5 psig (14 in. w.c.) at gas valve inlet | models TM9E*; York TM9E 95% single-stage ECM. Source scope: TM9E only. | secondary | P2-YORK-YK-107, p. 9 |
| spec | Flame sense current: normal about 3.7 uA DC; warning 1.5 uA; lockout 0.1 uA DC | Normal approx. 3.7 uA DC; low-flame warning 1.5 uA; lockout 0.1 uA DC | JCI two-stage furnace (likely TM9V). models as printed: Furnace with form 701379-UIM-C-0712 (site labels TM9V MP). Source scope: Only p. 37 of form 701379-UIM-C-0712 read; the page itself does not name models (hosting URL says TM9V MP). Codes 1-4 red and green/amber normal codes are on p. 36, which was blocked. | secondary | P2-YORK-YK-109, p. 37 |
| note | YP9C modulating furnace derates for altitude automatically (inducer pressure); factory orifices based on 1030 Btu/ft3 gas; doc gives no altitude at which pressure switch must change | Auto derate by measured inducer blower pressure; NFGC 4%/1,000 ft above 2,000 ft quoted | models YP9C*, CP9C*, LP9C*, TP9C*; York Affinity YP9C modulating furnace. Source scope: Document covers YP9C/CP9C/LP9C/TP9C modulating furnaces only (1083292-UIM-H-0817). | verified | P2-YORK-YK-110, High altitude section / Table 5 |

## Checklist items added

### York furnace: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **TM9E above 5,000 ft: high-altitude pressure switch required (S1-1PS3302 100k/120k; S1-1PS3306 60k; S1-1PS3307 40k/80k)** (verified; P2-YORK-YK-104). Value: Required for all installations above 5,000 ft; below 5,000 ft not required unless area has low-pressure inversions. Applies to: York TM9E 95% single-stage ECM. Source scope: TM9E only; kit-to-size pairing differs on other models (see YK-106). Source: p. 10; p. 21.
- [ ] **TM9V above 5,000 ft: high-altitude pressure switch kit (S1-1PS3307 060; S1-1PS3306 080; S1-1PS3302 100/120)** (secondary; P2-YORK-YK-106). Value: Not required below 5,000 ft; above 5,000 ft use kits. Applies to: Coleman/York TM9V 96% two-stage variable speed (2008 tech guide). Source scope: Document covers the six TM9V models listed (444556-CTG-A-0209); other York furnaces not checked. Note kit-to-size pairing differs from TM9E. Source: p. 3, Accessories.

