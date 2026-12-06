# Air handling unit (chilled / hot water)

Central air handler with chilled water and hot water (or preheat) coils, supply and optional return / exhaust fans, economizer dampers. DX air handlers use the split template.

Template `ahu` v1.1.0 · equipment types: ahu · generated from `ahu.json` (the JSON is the source of truth).

**Status:** Normal values by status: verified 24, secondary 7, practice 13, unverified 2. Hints by status: verified 2, secondary 3, practice 1. 'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; 'training_sheet' = Jake's training material; 'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a warning and never raise an alert above 'watch'. Manufacturer-specific limits are examples only: the nameplate / IOM value governs.

## Modes

| Mode | Sections shown |
|---|---|
| Troubleshooting | Job and conditions, Incoming power (at unit disconnect), Low voltage / control power, Static pressure and airflow, Supply fan, Return / exhaust fan, Coils and air temperatures, Controls, freeze protection and dampers, Sensor checks, Economizer, Filters, Condensate drain, Troubleshooting steps, Findings and close-out |
| Comprehensive | Job and conditions, Incoming power (at unit disconnect), Low voltage / control power, Static pressure and airflow, Supply fan, Return / exhaust fan, Coils and air temperatures, Controls, freeze protection and dampers, Sensor checks, Economizer, Filters, Condensate drain, Troubleshooting steps, Findings and close-out |
| Operational | Job and conditions, Incoming power (at unit disconnect), Low voltage / control power, Static pressure and airflow, Supply fan, Coils and air temperatures, Findings and close-out |

Field-level modes narrow a section: a field marked T only shows in Troubleshooting. T = Troubleshooting, C = Comprehensive, O = Operational.

## Job and conditions

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Visit type *(Service call / Preventive maintenance / Startup / commissioning / Follow-up / Other)* |  | TCO |  |  |  |
| Complaint / reason for call |  | TC |  |  |  |
| Unit status on arrival *(Running / Off, no call / Off with a call present / Tripped on a safety / Locked out by control / Unknown)* |  | TCO |  |  |  |
| Alarm / fault codes on arrival |  | TCO |  |  |  |
| Outdoor air temperature | F | TCO | How: Shaded dry bulb near the unit's air inlet. Used for condenser split, charging limits and draft. |  |  |
| Space temperature | F | TC |  |  |  |
| Thermostat / BAS setpoint | F | TC |  |  |  |

## Incoming power (at unit disconnect)

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Voltage L1-L2 (running) | V | TCO | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. How: Measure at the load side of the disconnect with the unit running at full load (all stages called). **Safety:** Verify absence of voltage with a rated tester checked on a known live source before and after (live-dead-live) before touching terminals. | A1, A1-compressor | verified |
| Voltage L2-L3 (running) — shown if asset phase = 3 | V | TCO | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. | A1, A1-compressor | verified |
| Voltage L1-L3 (running) — shown if asset phase = 3 | V | TCO | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. | A1, A1-compressor | verified |
| Voltage imbalance *(calc: imbalance_pct(pw_v_l1_l2, pw_v_l2_l3, pw_v_l1_l3))* — shown if asset phase = 3 | % | TCO | NEMA: % unbalance = max deviation from average / average x 100; above 1% motors need derating; do not operate above 5%. Trane Foundation RTU limit 2%. Use the equipment IOM limit where given. | A3 | verified |
| Voltage L1-ground | V | C | For context only. How: Leg-to-ground readings show a corner-grounded or high-leg delta service; matters for VFDs and single-phase loads. |  | practice |
| Voltage L2-ground | V | C | For context only. |  | practice |
| Voltage L3-ground — shown if asset phase = 3 | V | C | For context only. |  | practice |
| Lowest voltage during compressor/motor start | V | T | No numeric limit verified in this pass; compare with the running reading and the nameplate minimum. How: Min/max capture on the meter while the largest motor starts. |  | unverified |
| Breaker / fuse size feeding the unit | A | C | Not larger than the nameplate MOCP / max fuse. |  | practice |
| Disconnect, fuses and lugs: no heat damage, tight *(pass/fail)* |  | TC |  |  |  |
| Equipment ground conductor landed and tight *(pass/fail)* |  | C | No universal ohm limit was found. Under load, neutral-to-ground of about 2 V or less is typical (not pass/fail); 0 V N-G under load suggests an improper downstream bond. | A12 | secondary |

## Low voltage / control power

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Control transformer VA | VA | C | A single NEC/UL Class 2 source at 24 V is limited to 100 VA. | A5-NEC | secondary |
| Transformer primary voltage | V | C | Confirm the primary tap matches the measured supply voltage. |  | practice |
| Control voltage R-C (secondary) | VAC | TCO | Device-specific. Example: Resideo FocusPRO N100 thermostat 20-30 VAC. The app uses 20-30 VAC as a soft (watch) flag until the tech enters the control's own range. Examples: Resideo/Honeywell FocusPRO N100: 24 VAC nominal, 20-30 VAC. How: At the unit control board / terminal strip with the system calling. | A5 | verified |
| Voltage at contactor coil during a call | VAC | TC | Should be within the coil's rated range (contactor data sheet); no general value verified. | A9 | unverified |
| Transformer secondary current | A | CT |  |  |  |
| Transformer load *(calc: transformer_load_pct(ctl_amps, ctl_v_rc, ctl_xfmr_va))* | % | CT | At or below the transformer's VA rating. |  | practice |
| Control fuse / breaker intact *(pass/fail)* |  | TC |  |  |  |
| Calls confirmed at unit terminals *(G / Y1 / Y2 / W1 / W2 / O/B / BAS enable)* |  | T |  |  |  |
| Safety or limit found open (which) |  | T |  |  |  |

## Static pressure and airflow

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Rated / design external static | in. w.c. | TCO | Typical residential rating 0.5 in. w.c.; RTUs/AHUs use the nameplate or fan-table external static. How: From the nameplate, IOM or fan table at the airflow you expect. Typical residential fan rating 0.5 in. w.c.; commercial units use the fan table. | B5 | secondary |
| Return static at unit inlet | in. w.c. | TCO | How: In the return duct within a few feet of the unit (outside the cabinet). Enter the sign the manometer shows (supply side +, return side -). |  |  |
| Supply static at unit outlet | in. w.c. | TCO | How: In the supply duct within a few feet of the unit, before any branch. |  |  |
| External static (ESP) *(calc: tesp(sp_unit_out, sp_unit_in))* | in. w.c. | TCO | At or below the design ESP from the fan schedule / nameplate. Check whether the fan table already includes filter and accessory (economizer, heat section) drops. |  | practice |
| Filter bank pressure drop (across filters) | in. w.c. | TC | Filter makers' recommended final resistance 1.0 in. w.g. (AAF, Camfil); use the installed filter's own rating if different. | B6 | verified |
| Cooling coil pressure drop | in. w.c. | C | Compare with the coil selection data at the measured airflow. |  | practice |
| Supply duct static, % of design *(calc: ratio_pct(sp_unit_out, sp_rated))* | % | TC | NCI budget splits duct static 20% supply / 20% return of rated on residential systems; commercial duct design sets its own split. | B5 | secondary |
| Return duct static, % of design *(calc: ratio_pct(sp_unit_in, sp_rated))* | % | TC | See supply. | B5 | secondary |
| TESP, % of rated *(calc: ratio_pct(sp_tesp, sp_rated))* | % | TCO | Limit is 100% of the rated (nameplate / IOM) external static (NCI and measureQuick agree). Above 140% is measureQuick's sign that the ducts are almost certainly the main restriction; it is not a second limit. The training sheet's 'rated x 140% = max recommended' misstates this. | B5, TS-SP-BUDGET, P2-O1-O1-310 | secondary |
| Measured / estimated airflow | CFM | TC | How: From the fan table at measured TESP and speed, a flow hood/grid, or a duct traverse. Note the method in 'airflow method'. |  |  |
| Airflow method *(Fan table at measured TESP / Flow hood / grid / Duct traverse / Temperature rise (heating))* |  | TC |  |  |  |
| Airflow per ton *(calc: cfm_per_ton(air_cfm, asset:nominal_tons))* | CFM/ton | TC | 400 CFM/ton is a rule of thumb; ACCA staff: about 350 in hot-humid, about 450 in dry climates; follow OEM tables. | B4 | secondary |
| Blower speed tap / ECM setting / sheave |  | TC |  |  |  |

## Supply fan

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Supply fan: motor phase *(Single phase / Three phase)* |  | CT |  |  |  |
| Supply fan: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Supply fan FLA (nameplate) | A | TCO |  |  |  |
| Supply fan amps L1 | A | TCO |  |  |  |
| Supply fan amps L2 — shown if Supply fan: motor phase = 3 | A | TC |  |  |  |
| Supply fan amps L3 — shown if Supply fan: motor phase = 3 | A | TC |  |  |  |
| Supply fan amps, % of FLA *(calc: ratio_pct(sfm_a_l1, sfm_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Supply fan capacitor rating — shown if Supply fan: motor type = psc | uF | TC |  |  |  |
| Supply fan capacitor tolerance (label) — shown if Supply fan: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Supply fan capacitor measured — shown if Supply fan: motor type = psc | uF | TC |  |  |  |
| Supply fan capacitor deviation *(calc: deviation_pct(sfm_cap_meas, sfm_cap_rated))* — shown if Supply fan: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Supply fan: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Supply fan: drive *(Direct / Belt)* |  | CT |  |  |  |
| Supply fan: belt span length — shown if Supply fan: drive = belt | in | C |  |  |  |
| Supply fan: target deflection (span / 64) *(calc: scale(sfm_belt_span, 0.015625))* — shown if Supply fan: drive = belt | in | C | Gates: 1/64 in. deflection per inch of span, at the belt maker's deflection force for that belt (new belts need more tension). | B12a | verified |
| Supply fan: belt condition, tension and sheave alignment *(pass/fail)* — shown if Supply fan: drive = belt |  | C | Gates alignment limit 0.5 degree for V-belts (about 8.7 thousandths per inch), 0.25 degree for synchronous belts. | B12a | verified |
| Supply fan: belt size / quantity — shown if Supply fan: drive = belt |  | C |  |  |  |
| Supply fan: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Supply fan: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Return / exhaust fan

Modes: Comprehensive, Troubleshooting

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Return / exhaust fan: motor phase *(Single phase / Three phase)* |  | CT |  |  |  |
| Return / exhaust fan: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Return / exhaust fan FLA (nameplate) | A | CT |  |  |  |
| Return / exhaust fan amps L1 | A | CT |  |  |  |
| Return / exhaust fan amps L2 — shown if Return / exhaust fan: motor phase = 3 | A | TC |  |  |  |
| Return / exhaust fan amps L3 — shown if Return / exhaust fan: motor phase = 3 | A | TC |  |  |  |
| Return / exhaust fan amps, % of FLA *(calc: ratio_pct(rfm_a_l1, rfm_fla))* | % | CT | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Return / exhaust fan capacitor rating — shown if Return / exhaust fan: motor type = psc | uF | TC |  |  |  |
| Return / exhaust fan capacitor tolerance (label) — shown if Return / exhaust fan: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Return / exhaust fan capacitor measured — shown if Return / exhaust fan: motor type = psc | uF | TC |  |  |  |
| Return / exhaust fan capacitor deviation *(calc: deviation_pct(rfm_cap_meas, rfm_cap_rated))* — shown if Return / exhaust fan: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Return / exhaust fan: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Return / exhaust fan: drive *(Direct / Belt)* |  | CT |  |  |  |
| Return / exhaust fan: belt span length — shown if Return / exhaust fan: drive = belt | in | C |  |  |  |
| Return / exhaust fan: target deflection (span / 64) *(calc: scale(rfm_belt_span, 0.015625))* — shown if Return / exhaust fan: drive = belt | in | C | Gates: 1/64 in. deflection per inch of span, at the belt maker's deflection force for that belt (new belts need more tension). | B12a | verified |
| Return / exhaust fan: belt condition, tension and sheave alignment *(pass/fail)* — shown if Return / exhaust fan: drive = belt |  | C | Gates alignment limit 0.5 degree for V-belts (about 8.7 thousandths per inch), 0.25 degree for synchronous belts. | B12a | verified |
| Return / exhaust fan: belt size / quantity — shown if Return / exhaust fan: drive = belt |  | C |  |  |  |
| Return / exhaust fan: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Return / exhaust fan: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Coils and air temperatures

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Mixed air temperature (before coils) | F | TCO |  |  |  |
| Leaving cooling coil air temperature | F | TCO |  |  |  |
| Cooling coil air delta T *(calc: difference(ahu_ma_db, ahu_lc_db))* | F | TC | Compare with coil selection data. |  | practice |
| Supply air temperature | F | TCO |  |  |  |
| Supply air temperature set point | F | TCO |  |  |  |
| Return air temperature | F | TCO |  |  |  |
| Chilled water entering | F | TC |  |  |  |
| Chilled water leaving | F | TC |  |  |  |
| Chilled water delta T *(calc: difference(ahu_chw_lwt, ahu_chw_ewt))* | F | TC | Compare with design. |  | practice |
| Cooling valve command | % | TCO |  |  |  |
| Leaving heating / preheat coil air temperature | F | TC |  |  |  |
| Heating water entering | F | TC |  |  |  |
| Heating water leaving | F | TC |  |  |  |
| Heating valve command | % | TCO |  |  |  |
| Valves stroke fully; no flow when commanded closed *(pass/fail)* |  | TC |  |  |  |
| Coil faces clean (both sides where accessible) *(pass/fail)* |  | C |  |  |  |

## Controls, freeze protection and dampers

Modes: Comprehensive, Troubleshooting

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Duct static set point | in. w.c. | CT |  |  |  |
| Duct static measured at sensor | in. w.c. | CT |  |  |  |
| Freeze stat (low limit) setting | F | TC | Factory settings: Honeywell L482A 35 F (adjustable 35-55 F); Johnson Controls A11 coil-protection controls set and sealed at 35 F. The common 35-38 F band is not a manufacturer value; confirm against the controls submittal. Examples: Honeywell L482A: factory 35 F, range 35-55 F; JCI A11: cutout range 35-45 F; coil protection set and sealed at 35 F. | B12b | verified |
| Freeze stat element across the coil face, no kinks, lowest run near the coil bottom *(pass/fail)* |  | C | JCI A11: serpentine across the coil face, sloping gently downhill (max 5 deg), no kinks, last run within 6 in. of the coil bottom; the control trips on the lowest temperature along any 14-16 in. of element. | P2-O2-O2-021 | verified |
| Freeze stat reset type *(Manual reset / Automatic reset)* |  | C |  |  |  |
| Freeze stat tested: fan stops / valves and dampers go to safe position *(pass/fail)* |  | TC |  |  |  |
| Outdoor air damper strokes *(pass/fail)* |  | TC |  |  |  |
| Return air damper strokes *(pass/fail)* |  | TC |  |  |  |
| Exhaust / relief damper strokes *(pass/fail)* |  | TC |  |  |  |
| Safeties (high static, smoke detector shutdown, fan status) tested *(pass/fail)* |  | C |  |  |  |

## Sensor checks

Modes: Comprehensive, Troubleshooting · Repeats per sensor (group `sensor`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Sensor |  | CT |  |  |  |
| BAS reading |  | CT |  |  |  |
| Reference instrument reading |  | CT |  |  |  |
| BAS - reference *(calc: difference(sn_bas, sn_ref))* |  | CT | No universal tolerance verified; use the sequence of operations / commissioning spec. |  | practice |

## Economizer

Modes: Comprehensive, Troubleshooting

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Economizer controller *(Honeywell JADE W7220 / Belimo ZIP / Carrier EconoMi$er X / Other / BAS)* |  | CT |  |  |  |
| High-limit control type *(Fixed dry bulb / Differential dry bulb / Fixed enthalpy + fixed dry bulb / Differential enthalpy)* |  | CT |  |  |  |
| ASHRAE climate zone of the site |  | CT | How: Fort Collins / Front Range: 5B. |  |  |
| Fixed dry-bulb high-limit setting — shown if High-limit control type = fdb | F | CT | *If ASHRAE climate zone of the site is one of 1B, 2B, 3B, 3C, 4B, 4C, 5B, 5C, 6B, 7, 8:* ASHRAE 90.1 fixed dry-bulb high limit for zones 1B, 2B, 3B, 3C, 4B, 4C, 5B, 5C, 6B, 7, 8: shut off above 75 F. Confirm the edition your jurisdiction adopted. | B10a | verified |
| ″ |  |  | *If ASHRAE climate zone of the site is one of 5A, 6A:* ASHRAE 90.1 zones 5A, 6A: 70 F. | B10a | verified |
| ″ |  |  | *If ASHRAE climate zone of the site is one of 1A, 2A, 3A, 4A:* ASHRAE 90.1 zones 1A, 2A, 3A, 4A: 65 F. | B10a | verified |
| ″ |  |  | Enter the climate zone. | B10a | verified |
| Minimum position setting |  | CT | How: JADE default MIN POS 2.8 V (2-10 Vdc). |  |  |
| Damper drives fully open (controller checkout) *(pass/fail)* |  | CT |  |  |  |
| Damper drives fully closed (controller checkout) *(pass/fail)* |  | CT |  |  |  |
| Free-cooling simulation passes *(pass/fail)* |  | CT | JADE: C7400S sensor DIP switches all ON then OFF makes it read 40 F / 40% RH for about 15 min; apply 24 Vac to Y1 In. | B10b | verified |
| Sensor readings (OA, MA/DA, RA) and alarms |  | CT | JADE STATUS menu; '--' = disconnected, shorted or out of range. | B10b | verified |
| Linkage, blades and seals *(pass/fail)* |  | C |  |  |  |

## Filters

Modes: Troubleshooting, Comprehensive

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Filter size / type / MERV / quantity |  | C |  |  |  |
| Filter condition *(Clean / Dirty / Plugged / collapsed / Missing)* |  | TC |  |  |  |
| Filters replaced *(yes/no)* |  | TC |  |  |  |

## Condensate drain

Modes: Comprehensive, Troubleshooting

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Drain pan clean, draining, no corrosion *(pass/fail)* |  | CT |  |  |  |
| Trap primed and clear; condensate switch / pump works *(pass/fail)* |  | CT |  |  |  |
| Static at the drain pan (worst case, loaded filters) | in. w.c. | C |  |  |  |
| Required trap H (Trane: 1 in. per in. of negative pressure + 1 in.) *(calc: abs_plus(dr_neg_static, 1))* | in | C | Trane draw-through trap: H = 1 in. per in. of negative pressure + 1 in.; J = H/2; L = H + J + pipe diameter. Other makers differ; follow the IOM. | B12c | verified |
| Required trap J (H / 2) *(calc: scale(dr_trap_h, 0.5))* | in | C | Trane formula. | B12c | verified |

## Troubleshooting steps

Modes: Troubleshooting, Comprehensive · Repeats per step (group `step`)

One row per test or action, in order. Feeds the report's 'steps' block.

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Step / test performed |  | TC |  |  |  |
| Result |  | TC |  |  |  |

## Findings and close-out

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Most likely fault |  | T | How: Your call. The app shows ranked possible causes from the hints next to this field; pick or type. |  |  |
| Repairs made |  | TCO |  |  |  |
| Parts used / needed |  | TC |  |  |  |
| Recommendations |  | TCO |  |  |  |
| Manufacturer-specific notes |  | TC |  |  |  |
| Photos |  | TCO |  |  |  |
| Unit left *(Running, normal / Running, issue noted / Off / Locked out / tagged)* |  | TCO |  |  |  |
| Follow-up needed *(yes/no)* |  | TCO |  |  |  |

## Troubleshooting hints

Shown as 'what to check next', ranked; never a diagnosis.

- **Supply voltage outside the nameplate range** (verified; A1, A2). When (Voltage L1-L2 (running) is outside its normal value or Voltage L2-L3 (running) is outside its normal value or Voltage L1-L3 (running) is outside its normal value).
  Check: Measure at the service / panel to see whether the drop is in the building or the utility supply; Check for loose or heat-damaged lugs and undersized or long feeders; Confirm the transformer tap / utility voltage before condemning components.
  Possible causes: Utility supply voltage; Voltage drop in feeders or connections; Wrong transformer tap.
  Note: Running outside the nameplate range voids the motor tolerance assumption (NEMA MG 1 +/-10%).
- **Voltage imbalance above 2%** (verified; A3, A4). When Voltage imbalance > 2.
  Check: Re-measure all three legs at the panel and at the unit; Check each phase connection and fuse for heat or high resistance; If the imbalance is at the service, it is a utility issue: document readings.
  Possible causes: Loose / corroded connection on one leg; Uneven single-phase loads on the building service; Utility supply.
  Note: Current imbalance on motors typically runs several times the voltage imbalance (Trane: 2% voltage can mean up to 20% current).
- **Control voltage low** (practice). When Control voltage R-C (secondary) is below its normal value.
  Check: Check transformer primary voltage and tap; Measure transformer load; disconnect loads one at a time to find a shorted coil or valve; Check for voltage drop across safeties and long thermostat wire runs.
  Possible causes: Overloaded or failing transformer; Wrong primary tap / low supply voltage; Partial short in a control load.
- **Static pressure above rated** (secondary; B5, TS-SP-BUDGET, P2-O1-O1-310). When TESP, % of rated > 100.
  Check: Check filter condition and drop first (training flowchart: re-measure TESP with the filter out); Compare return-side and supply-side duct static against their 20% budgets; If both duct sides are within budget, inspect the evaporator coil and blower wheel.
  Possible causes: Dirty or undersized filter / filter grille; Restricted or undersized return; Restricted or undersized supply; Plugged evaporator coil; Dirty blower wheel.
  Note: Limit is 100% of rated (NCI, measureQuick). The training flowchart's filter-out and .1 in. steps are sourced only to the UA sheet.
- **Return duct over its budget** (secondary; B5, TS-SP-BUDGET). When Return duct static, % of design > 20.
  Check: Inspect return grilles, filter grille free area and return duct sizing; Look for closed / blocked returns and crushed flex.
  Possible causes: Undersized or restricted return.
  Note: Training flowchart: return plenum vs ambient > .1 in. = undersized/restricted return (agrees with NCI 20% of 0.5).
- **Supply duct over its budget** (secondary; B5, TS-SP-BUDGET). When Supply duct static, % of design > 20.
  Check: Inspect supply registers, dampers and trunk sizing; Look for closed dampers, crushed flex, undersized trunk.
  Possible causes: Undersized or restricted supply.
  Note: Training flowchart: supply plenum vs ambient > .1 in. = undersized/restricted supply.

## Known issues and manufacturer notes

- **JADE default dry-bulb setpoint below the zone 5B high limit** (Honeywell): Honeywell JADE default DRYBLB SET is 63 F, lower than the ASHRAE 90.1 fixed dry-bulb high limit of 75 F for zone 5B. Check that the configured high limit meets the adopted code. *[verified; B10b, B10a]*

## Asset (nameplate) fields used

| Key | Label | Unit |
|---|---|---|
| nameplate_volts_min | Minimum operating voltage (from tag; else rated -10%) | V |
| nameplate_volts_max | Maximum operating voltage (from tag; else upper rating +10%) | V |
| phase | Phase |  |
| mocp | Max overcurrent protection (MOCP / max fuse) | A |
| transformer_va | Control transformer rating | VA |
| rated_tesp | Rated / design external static pressure | in. w.c. |
| nominal_tons | Nominal cooling capacity | tons |
| sfm_fla | Supply fan FLA | A |
| rfm_fla | Return / exhaust fan FLA | A |
| climate_zone | ASHRAE climate zone |  |

## References

- **A1** (verified): Motor voltage/frequency tolerance per NEMA MG 1. ProFacts: VHS/VSS (vertical motors), Nidec Motor Corporation (U.S. MOTORS). <https://acim.nidec.com/motors/usmotors/TechDocs/ProFacts/VHS-VSS>
- **A1-compressor** (verified): Compressor allowable supply voltage range (manufacturer-specific). AE4-1331 R9: ZP16 to ZP44K3E and ZP14 to ZP61K5E R-410A 1.5 to 5 Ton Copeland Scroll Compressors (Sept 2024), Copeland. <https://apps.copeland.com/Publications/AEB/AE4_1331_R9.pdf>
- **A12** (secondary): Grounding checks at equipment. Diagnosing power problems at the receptacle, Fluke Corporation. <https://fluke.com/en-us/learn/blog/electrical/diagnosing-power-problems-at-the-receptacle>
- **A2** (verified): ANSI C84.1 Range A / Range B voltage limits (120, 240, 208/230 dual, 480 V). AHRI Standard 110-2016: Air-Conditioning, Heating and Refrigerating Equipment Nameplate Voltages (Table 1, reproducing C84.1 ranges), AHRI (public copy at law.resource.org). <https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ahri.0110.2016.pdf>
- **A3** (verified): Voltage unbalance: NEMA definition, derating, maximum; equipment manufacturer limit. Eliminate Voltage Unbalance, Motor Systems Tip Sheet #7 (DOE/GO-102012-3733, Nov 2012), U.S. Department of Energy, Advanced Manufacturing Office (NREL host). <https://docs.nlr.gov/docs/fy13osti/56005.pdf>
- **A4** (verified): Current unbalance limit, three-phase motors/compressors. AE4-1303 R14: 7 to 15 Ton ZR*KC and ZP*KC Copeland Scroll Compressors (Apr 2014), Copeland (Emerson). <https://emerson.com/documents/commercial-residential/7-to-15-ton-zr-kc-zp-kc-copeland-scroll-compressors-en-us-160782.pdf>
- **A5** (verified): 24 VAC control circuit voltage range at thermostat/control. FocusPRO N100 Series Non-programmable Thermostat Installation Manual - Specifications, Resideo (Honeywell Home). <https://docs.honeywellhome.com/focuspro-n100-im/en-us/Content/Installation-Manual/Specifications.htm>
- **A5-NEC** (secondary): NEC/UL Class 2 transformer/power-source limits. Dimensioning and protection of control circuits according to UL (white paper, Jan 2018), Siemens. <https://assets.new.siemens.com/siemens/assets/api/uuid:73306dd4-9c66-4df8-92c0-ad73b6cd5a0a/necclass2-whitepaper-icp-us.pdf>
- **A6-run** (verified): Run capacitor tolerance markings. Supco Motor Run / Motor Start Capacitors product sheet (F503 03272013), Supco (Sealed Unit Parts Co.). <https://s3.amazonaws.com/s3.supplyhouse.com/product_files/Supco_CS270-324X220_Product_Overview_2013.pdf>
- **A9** (unverified): Contactor inspection: voltage drop across closed contacts, pitting criteria, coil voltage.
- **B10a** (verified): ASHRAE 90.1 economizer high-limit shutoff, fixed dry bulb, by climate zone. Addendum cy to ANSI/ASHRAE/IESNA Standard 90.1-2007 (Table 6.5.1.1.3B High-Limit Shutoff Control Settings for Air Economizers), ASHRAE. <https://www.ashrae.org/File Library/Technical Resources/Standards and Guidelines/Standards Addenda/90-1-2007/90_1_2007_cy_co_dd_de_df.pdf>
- **B10b** (verified): Economizer controller functional test (Honeywell JADE W7220). JADE Economizer Module (Model W7220) installation/operation, form 63-2700-11, Honeywell. <https://www.cochranesupply.com/media/assets/product/documents/Honeywell/Jade Install Sheet.pdf>
- **B12a** (verified): V-belt tension and sheave alignment (Gates). EZ Align Green Precision Laser Alignment Operating Instructions, Gates Corporation. <https://www.gates.com/content/dam/documents-library/operating-manuals/ez-align-green-74203000-operating-instructions.pdf>
- **B12b** (verified): Freeze-stat (low-limit) typical setting. L482A Low Limit Controller, Installation Instructions, Honeywell. <https://www.hvacdiscounters.com/customer/docs/skudocs/l482-iom.pdf>
- **B12c** (verified): Draw-through (negative pressure) drain pan trap sizing. CAH-SVX01A-EN installation manual, Drain Pan Trapping (p. 29), Trane. <https://auto.manualsonline.com/manuals/mfg/trane/cahsvx01aen.html?p=29>
- **B4** (secondary): Cooling airflow per ton; heat pump heating airflow. 400 CFM Per Ton, Or Is It? (Feb 4, 2021), ACCA HVAC Blog (Matt Akins, ACCA). <https://hvac-blog.acca.org/400-cfm-per-ton-or-is-it/>
- **B5** (secondary): Total external static pressure (TESP), test ports, static budget 20/40/40, 140% rule, flowchart thresholds. Don't Exceed Your Static Pressure Budgets Part 2 (Sept 1, 2007), Contracting Business (Rob 'Doc' Falke, National Comfort Institute). <https://www.contractingbusiness.com/archive/article/20861954/dont-exceed-your-static-pressure-budgets-part-2>
- **B6** (verified): Filter pressure drop (clean) and change-out at final resistance. PerfectPleat HC M8 product sheet (AFP-1-210), AAF Flanders (American Air Filter). <https://residential.aafintl.com/-/media/files/aaf/commercial-and-industrial/us-products/pleated-filters/perfectpleat-hc-m8/perfectpleat-hc-m8_prod_mark_sht_afp-1-210.pdf>
- **P2-O1-O1-310** (unverified): General: RESOLUTION: TESP 140% rule vs NCI 100%; flowchart thresholds. Ideal Static Pressure Budget (training sheet with flowchart), unknown (class handout). <file: field-app-handoff/reference/static-pressure-budget-sheet.jpg>
- **P2-O2-O2-020** (verified): Johnson Controls: Freezestat (JCI A11): cutout range 35-45 F; coil-protection controls are commonly set and sealed at 35 F. A11 Series Low Temperature Cutout Control Installation Instructions, Johnson Controls. <https://www.cochranesupply.com/media/assets/product/documents/Johnson/A11A-1C.pdf>
- **P2-O2-O2-021** (verified): Johnson Controls: Freezestat element: serpentine across coil face, sloping gently downhill (max 5 deg), no kinks, last run within 6 in. of coil bottom; control trips on lowest temp along any 14-16 in. of element. A11 Series Low Temperature Cutout Control Installation Instructions, Johnson Controls. <https://www.cochranesupply.com/media/assets/product/documents/Johnson/A11A-1C.pdf>
- **P2-O2-O2-023** (verified): Honeywell: Freezestat (Honeywell L482A): factory set 35 F; adjustable 35-55 F (internal stop); differential fixed 5 F additive; manual reset. L482A Low Limit Controller, Installation Instructions, Honeywell. <https://www.hvacdiscounters.com/customer/docs/skudocs/l482-iom.pdf>
- **TS-SP-BUDGET** (training_sheet): Static pressure budget and diagnostic flowchart (UA training sheet). Static pressure budget sheet (photo), UA HVACR training material.
