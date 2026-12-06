# Commercial refrigeration: walk-in / reach-in (condensing unit + evaporators)

Cooler or freezer: a condensing unit (hermetic, scroll or semi-hermetic) and one or more evaporators (unit coolers), each with its own data tag. Evaporator sections repeat once per evaporator. Refrigerant readings follow the Emerson 2018ECT-3 layout including box temperature, TD and sump temperature.

Template `refrigeration-walkin-reachin` v2.0.0 · equipment types: walk_in, reach_in · generated from `refrigeration-walkin-reachin.json` (the JSON is the source of truth).

**Status:** Normal values by status: verified 27, secondary 14, training_sheet 1, practice 15, unverified 9. Hints by status: verified 6, secondary 3, practice 5. 'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; 'training_sheet' = Jake's training material; 'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a warning and never raise an alert above 'watch'. Manufacturer-specific limits are examples only: the nameplate / IOM value governs.

## Components (units with their own data tag)

| Role | Unit | Notes |
|---|---|---|
| condensing_unit | Condensing unit | Compressor, condenser coil and fans, receiver and head pressure control. On a self-contained reach-in, enter the cabinet's data tag here. primary: its make / model / serial show in site lists |
| evaporator | Evaporator (unit cooler) | Unit cooler / evaporator coil with its fans, defrost and drain; one per evaporator. Leave blank on a self-contained reach-in. repeats (group `evaporator`, 1-6) |

Sections marked [unit] check that unit; unmarked sections are system-level. 'Units worked on this visit' hides the other unit's sections.

**Assets saved under version 1.x:** Phase 1 / 2 walk-in assets held one set of nameplate data. Compressor and condenser fan keys move to the condensing unit. Make / model / serial and the supply electrical keys are assigned to the condensing unit by inference (inferred: true): confirm them on the asset screen (move them to evaporator 1 if they were read from the unit cooler's tag). evaporator_count starts at 1 with an empty evaporator.

| Old key | New key | Note |
|---|---|---|
| make | condensing_unit.make | inferred: confirm |
| model | condensing_unit.model | inferred: confirm |
| serial | condensing_unit.serial | inferred: confirm |
| phase | condensing_unit.phase | inferred: confirm |
| nameplate_volts_min | condensing_unit.nameplate_volts_min | inferred: confirm |
| nameplate_volts_max | condensing_unit.nameplate_volts_max | inferred: confirm |
| mocp | condensing_unit.mocp | inferred: confirm |
| compressor_model | condensing_unit.compressor_model |  |
| compressor_rla | condensing_unit.compressor_rla |  |
| crankcase_heater_w | condensing_unit.crankcase_heater_w |  |
| compressor_count | condensing_unit.compressor_count |  |
| cfm_fla | condensing_unit.cfm_fla |  |

## Modes

| Mode | Sections shown |
|---|---|
| Troubleshooting | Job and conditions, Condensing unit power (at disconnect) [Condensing unit], Evaporator power (at unit cooler disconnect) [Evaporator (unit cooler)], Low voltage / control power, Box / case, Evaporator (unit cooler) [Evaporator (unit cooler)], Design point summary, Readings at compressor discharge, Readings at compressor suction, Readings at condenser (air-cooled), Readings at liquid line / expansion valve inlet, Readings at evaporator outlet, Pattern check (Emerson table), Refrigerant added / recovered, Compressor electrical [Condensing unit], Condenser fan [Condensing unit], Evaporator fans (every fan, all evaporators), Defrost (per evaporator) [Evaporator (unit cooler)], Head pressure control (air-cooled condensing unit) [Condensing unit], Troubleshooting steps, Findings and close-out |
| Comprehensive | Job and conditions, Condensing unit power (at disconnect) [Condensing unit], Evaporator power (at unit cooler disconnect) [Evaporator (unit cooler)], Low voltage / control power, Box / case, Evaporator (unit cooler) [Evaporator (unit cooler)], Design point summary, Readings at compressor discharge, Readings at compressor suction, Readings at condenser (air-cooled), Readings at liquid line / expansion valve inlet, Readings at evaporator outlet, Refrigerant added / recovered, Compressor electrical [Condensing unit], Condenser fan [Condensing unit], Evaporator fans (every fan, all evaporators), Defrost (per evaporator) [Evaporator (unit cooler)], Head pressure control (air-cooled condensing unit) [Condensing unit], Troubleshooting steps, Findings and close-out |
| Operational | Job and conditions, Condensing unit power (at disconnect) [Condensing unit], Low voltage / control power, Box / case, Evaporator (unit cooler) [Evaporator (unit cooler)], Readings at compressor discharge, Readings at compressor suction, Readings at condenser (air-cooled), Readings at liquid line / expansion valve inlet, Readings at evaporator outlet, Compressor electrical [Condensing unit], Condenser fan [Condensing unit], Evaporator fans (every fan, all evaporators), Findings and close-out |

Field-level modes narrow a section: a field marked T only shows in Troubleshooting. T = Troubleshooting, C = Comprehensive, O = Operational.

## Job and conditions

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Visit type *(Service call / Preventive maintenance / Startup / commissioning / Follow-up / Other)* |  | TCO |  |  |  |
| Units worked on this visit *(Whole system / Condensing unit only / Evaporator (unit cooler) only)* |  | TCO | How: Pick one unit to hide the other unit's sections on this check (values already entered are kept). Leave empty or 'Whole system' to see everything. |  |  |
| Complaint / reason for call |  | TC |  |  |  |
| Unit status on arrival *(Running / Off, no call / Off with a call present / Tripped on a safety / Locked out by control / Unknown)* |  | TCO |  |  |  |
| Alarm / fault codes on arrival |  | TCO |  |  |  |
| Outdoor air temperature | F | TCO | How: Shaded dry bulb near the unit's air inlet. Used for condenser split, charging limits and draft. |  |  |
| Space temperature | F | TC |  |  |  |
| Thermostat / BAS setpoint | F | TC |  |  |  |

## Condensing unit power (at disconnect) [Condensing unit]

Modes: Troubleshooting, Comprehensive, Operational · Shown if (Units worked on this visit is empty or Units worked on this visit is one of all, condensing_unit)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Voltage L1-L2 (running) | V | TCO | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. How: Measure at the load side of the disconnect with the unit running at full load (all stages called). **Safety:** Verify absence of voltage with a rated tester checked on a known live source before and after (live-dead-live) before touching terminals. | A1, A1-compressor | verified |
| Voltage L2-L3 (running) — shown if asset condensing unit: phase = 3 | V | TCO | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. | A1, A1-compressor | verified |
| Voltage L1-L3 (running) — shown if asset condensing unit: phase = 3 | V | TCO | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. | A1, A1-compressor | verified |
| Voltage imbalance *(calc: imbalance_pct(pw_v_l1_l2, pw_v_l2_l3, pw_v_l1_l3))* — shown if asset condensing unit: phase = 3 | % | TCO | NEMA: % unbalance = max deviation from average / average x 100; above 1% motors need derating; do not operate above 5%. Trane Foundation RTU limit 2%. Use the equipment IOM limit where given. | A3 | verified |
| Voltage L1-ground | V | C | For context only. How: Leg-to-ground readings show a corner-grounded or high-leg delta service; matters for VFDs and single-phase loads. |  | practice |
| Voltage L2-ground | V | C | For context only. |  | practice |
| Voltage L3-ground — shown if asset condensing unit: phase = 3 | V | C | For context only. |  | practice |
| Lowest voltage during compressor/motor start | V | T | No numeric limit verified in this pass; compare with the running reading and the nameplate minimum. How: Min/max capture on the meter while the largest motor starts. |  | unverified |
| Breaker / fuse size feeding the unit | A | C | Not larger than the nameplate MOCP / max fuse. |  | practice |
| Disconnect, fuses and lugs: no heat damage, tight *(pass/fail)* |  | TC |  |  |  |
| Equipment ground conductor landed and tight *(pass/fail)* |  | C | No universal ohm limit was found. Under load, neutral-to-ground of about 2 V or less is typical (not pass/fail); 0 V N-G under load suggests an improper downstream bond. | A12 | secondary |

## Evaporator power (at unit cooler disconnect) [Evaporator (unit cooler)]

Modes: Comprehensive, Troubleshooting · Repeats per evaporator (group `evaporator`) · Shown if (Units worked on this visit is empty or Units worked on this visit is one of all, evaporator)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Voltage L1-L2 (running) | V | CT | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. How: Measure at the load side of the disconnect with the unit running at full load (all stages called). **Safety:** Verify absence of voltage with a rated tester checked on a known live source before and after (live-dead-live) before touching terminals. | A1, A1-compressor | verified |
| Voltage L2-L3 (running) — shown if asset evaporator (unit cooler): phase = 3 | V | CT | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. | A1, A1-compressor | verified |
| Voltage L1-L3 (running) — shown if asset evaporator (unit cooler): phase = 3 | V | CT | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. | A1, A1-compressor | verified |
| Voltage imbalance *(calc: imbalance_pct(pe_v_l1_l2, pe_v_l2_l3, pe_v_l1_l3))* — shown if asset evaporator (unit cooler): phase = 3 | % | CT | NEMA: % unbalance = max deviation from average / average x 100; above 1% motors need derating; do not operate above 5%. Trane Foundation RTU limit 2%. Use the equipment IOM limit where given. | A3 | verified |
| Voltage L1-ground | V | C | For context only. How: Leg-to-ground readings show a corner-grounded or high-leg delta service; matters for VFDs and single-phase loads. |  | practice |
| Voltage L2-ground | V | C | For context only. |  | practice |
| Voltage L3-ground — shown if asset evaporator (unit cooler): phase = 3 | V | C | For context only. |  | practice |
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

## Box / case

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Box type *(Walk-in cooler / Walk-in freezer / Reach-in cooler / Reach-in freezer)* |  | TCO |  |  |  |
| Box design temperature | F | TCO | Heatcraft examples: 35 F cooler, -10 F beef freezer, -20 F ice cream hardening. | D7 | secondary |
| Product temperature (probe) | F | TCO | *If Box type is one of wi_cooler, ri_cooler:* FDA Food Code 3-501.16(A)(2): TCS food cold-held at 41 F (5 C) or less. Number not read on an FDA page; Colorado's adopted edition not checked. | D7 | secondary |
| ″ |  |  | *If Box type is one of wi_freezer, ri_freezer:* Food Code 3-501.11: stored frozen foods shall be maintained frozen. The common 0 F figure was not found in the Food Code text checked. | D7 | secondary |
| ″ |  |  | Set box type. |  | practice |
| Box thermometer agrees with probe *(pass/fail)* |  | C |  |  |  |
| Door gaskets, hinges and closers seal *(pass/fail)* |  | TC |  |  |  |
| Door frame / anti-sweat heaters work *(pass/fail)* — shown if Box type is one of wi_freezer, ri_freezer |  | TC |  |  |  |
| Ice on ceiling, door or floor *(yes/no)* |  | TC |  |  |  |

## Evaporator (unit cooler) [Evaporator (unit cooler)]

Modes: Troubleshooting, Comprehensive, Operational · Repeats per evaporator (group `evaporator`) · Shown if (Units worked on this visit is empty or Units worked on this visit is one of all, evaporator)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Evaporator coil condition *(Clean / Light frost / Heavy frost / iced / Dirty)* |  | TCO |  |  |  |
| Product not blocking evaporator airflow *(pass/fail)* |  | TC |  |  |  |
| Evaporator drain clear *(pass/fail)* |  | TC |  |  |  |
| Drain line heater works *(pass/fail)* — shown if Box type is one of wi_freezer, ri_freezer |  | TC |  |  |  |

## Design point summary

Modes: Comprehensive, Troubleshooting · Repeats per circuit (group `circuit`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Metering device *(TXV / EEV / Fixed orifice / piston / Capillary tube / Automatic expansion valve)* |  | TC |  |  |  |
| Refrigerant confirmed on tag / label *(pass/fail)* |  | C |  |  |  |
| Evaporator / box set point | F | TC |  |  |  |
| Type of defrost *(Off-cycle / air / Electric / Hot gas / None)* |  | TC |  |  |  |
| Pump down / control set points |  | C |  |  |  |
| Oil type |  | C |  |  |  |

## Readings at compressor discharge

Modes: Troubleshooting, Comprehensive, Operational · Repeats per circuit (group `circuit`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Discharge pressure | psig | TCO | How: At the compressor discharge service port. On systems without one, the liquid line pressure is a close stand-in for head pressure (leave this empty). |  |  |
| Saturated discharge temp (dew) *(calc: sat_temp(cx_disch_psig, dew, asset:refrigerant, setting:site_elevation_ft))* | F | TCO |  |  |  |
| Discharge line temperature (6 in. from compressor) | F | TCO | Copeland AE17-1260: keep at or below 225 F measured six inches from the compressor; 250 F is a danger level; 275 F means certain failure. | B8 | verified |
| Discharge superheat *(calc: superheat(cx_disch_psig, cx_dlt, asset:refrigerant, setting:site_elevation_ft))* | F | TC | Calculated (Emerson sheet). No general range verified; trend it. | TS-EMERSON-CHECKLIST | training_sheet |

## Readings at compressor suction

Modes: Troubleshooting, Comprehensive, Operational · Repeats per circuit (group `circuit`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Suction pressure (at compressor / service valve) | psig | TCO |  |  |  |
| Saturated suction temp (dew) *(calc: sat_temp(cs_psig, dew, asset:refrigerant, setting:site_elevation_ft))* | F | TCO |  |  |  |
| Suction line temperature (at the same point) | F | TCO |  |  |  |
| Superheat at compressor / service valve *(calc: superheat(cs_psig, cs_temp, asset:refrigerant, setting:site_elevation_ft))* | F | TCO | *If asset metering device is one of fixed, captube:* Fixed orifice / piston: charge to the manufacturer's target superheat for the measured indoor wet bulb and outdoor dry bulb (enter it below). Flag: more than 5 F from that target (California Title 24 RA3.2 installer tolerance; the IOM's tolerance governs). How: Superheat = suction line temperature - saturated (dew) temperature. (The training sheet's footnote has this reversed.) | B1, B1b | verified |
| ″ |  |  | Some systems require at least 20 F suction superheat at the compressor (Heatcraft note); compressor maker's minimum governs. | D9, D10 | secondary |
| Target superheat from manufacturer chart (fixed orifice) — shown if asset metering device is one of fixed, captube | F | TC |  |  |  |
| Compressor sump temperature | F | CT |  |  |  |
| Low pressure cut-out set point |  | C |  |  |  |

## Readings at condenser (air-cooled)

Modes: Troubleshooting, Comprehensive, Operational · Repeats per circuit (group `circuit`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Condenser entering air temperature | F | TCO | How: At the coil face; may be warmer than ambient if air recirculates. |  |  |
| Condenser leaving air temperature | F | TC |  |  |  |
| Pressure used for condensing temp *(Liquid line (default) / Discharge)* |  | C | How: The app uses the liquid line pressure unless only discharge was taken. |  |  |

## Readings at liquid line / expansion valve inlet

Modes: Troubleshooting, Comprehensive, Operational · Repeats per circuit (group `circuit`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Temperature at drier inlet | F | TC |  |  |  |
| Temperature at drier outlet | F | TC |  |  |  |
| Temperature drop across drier *(calc: difference(cl_drier_in, cl_drier_out))* | F | TC | A temperature drop across the drier points to a restriction; no numeric limit was verified in this pass. |  | unverified |
| Liquid line pressure | psig | TCO |  |  |  |
| Saturated condensing temp (bubble) *(calc: sat_temp(cl_psig, bubble, asset:refrigerant, setting:site_elevation_ft))* | F | TCO |  |  |  |
| Liquid line temperature | F | TCO |  |  |  |
| Subcooling *(calc: subcooling(cl_psig, cl_temp, asset:refrigerant, setting:site_elevation_ft))* | F | TCO | *If asset metering device is one of txv, eev:* TXV/EEV: nameplate or IOM design subcooling (Trane adds a line-length/lift correction); enter it below. Flag: more than 3 F from that target (California Title 24 RA3.2 installer tolerance; the IOM's tolerance governs). Goodman IO-258R example: 7-9 F. A universal 8-12 F range was not verified. Examples: Goodman IO-258R (2013) TXV systems: 7-9 F. How: Subcooling = saturated (bubble) temperature - liquid line temperature. | B1, B1b | verified |
| ″ |  |  | Fixed orifice: charge by superheat; subcooling is for diagnosis. | B1 | verified |
| Design subcooling (nameplate / IOM) — shown if asset metering device is one of txv, eev | F | TC |  |  |  |
| Condenser split (SCT - entering air) *(calc: difference(cl_sat, cc_air_in))* | F | TC | Splits run about 10-30 F; standard-efficiency air-cooled condensers normally 20-30 F, higher efficiency lower. Manufacturer expanded performance data is the real check. Soft flag 10-30 F. | B7 | secondary |
| Sight glass *(No sight glass / Clear / Bubbles / Flashing / milky / Moisture indicator: wet / caution)* |  | TC |  |  |  |

## Readings at evaporator outlet

Modes: Troubleshooting, Comprehensive, Operational · Repeats per circuit (group `circuit`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Suction pressure at evaporator outlet | psig | TC | How: Leave empty to use the compressor suction pressure (short line sets, packaged units). |  |  |
| Saturated suction temp at evaporator (dew) *(calc: sat_temp(ce_psig, dew, asset:refrigerant, setting:site_elevation_ft))* | F | TC |  |  |  |
| Suction line temperature at evaporator outlet (TXV bulb) | F | TC |  |  |  |
| Superheat at evaporator outlet *(calc: superheat(ce_psig\|cs_psig, ce_temp, asset:refrigerant, setting:site_elevation_ft))* | F | TC | *If asset refrigeration application = medium_temp:* Sporlan suggested superheat, commercial refrigeration (evaporator 40 to 0 F): 6-8 F, when the system manufacturer gives no value. How: 'ce_psig\|cs_psig' means: use evaporator outlet pressure if entered, else compressor suction pressure. | D9 | verified |
| ″ |  |  | *If asset refrigeration application = low_temp:* Sporlan suggested superheat, low temperature (evaporator 0 to -40 F): 4-6 F, when the system manufacturer gives no value. | D9 | verified |
| ″ |  |  | Sporlan suggested superheat, air conditioning / heat pump (evaporator 50 to 40 F): 8-12 F, when the system manufacturer gives no value. | D9 | verified |
| Current box temperature | F | TCO |  |  |  |
| Evaporator TD (box - saturated suction) *(calc: difference(ce_box_temp, ce_sat\|cs_sat))* | F | TC | Design TD sets box humidity (Heatcraft); the TD-vs-RH table was not retrieved. Heatcraft refers to systems with a 10 F design TD giving 6-10 F superheat. | D8, D9 | unverified |

## Pattern check (Emerson table)

Modes: Troubleshooting · Repeats per circuit (group `circuit`)

Set each to high / normal / low; the app scores the Emerson 2018ECT-3 rows and shows the best matches with their source notes.

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Discharge (head) pressure is *(High / Normal / Low)* |  | T | How: Auto-set from condenser split vs its range when available; confirm against the manufacturer's expected pressure for the conditions. |  |  |
| Suction pressure is *(High / Normal / Low)* |  | T | How: Compare with the manufacturer charging chart / expected pressure for the conditions. |  |  |
| Superheat is *(High / Normal / Low)* |  | T |  |  |  |
| Subcooling is *(High / Normal / Low)* |  | T |  |  |  |
| Compressor amps are *(High / Normal / Low)* |  | T | How: Against the manufacturer's expected amps at the conditions (RLA is a maximum rating, not an expected value). |  |  |

## Refrigerant added / recovered

Modes: Troubleshooting, Comprehensive · Repeats per circuit (group `circuit`)

EPA: Section 608 leak repair applies to 50 lb+ ODS appliances; AIM Act 40 CFR 84.106 applies from Jan 1, 2026 to 15 lb+ HFC (or GWP > 53 substitute) appliances. Thresholds 20% commercial refrigeration / 30% industrial process / 10% comfort cooling; repair within 30 days. The app records adds so a leak rate can be calculated.

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Refrigerant added this visit | lb | TC |  |  |  |
| Refrigerant recovered this visit | lb | TC |  |  |  |
| Leak found (location) |  | TC |  |  |  |
| Leak repaired *(yes/no)* |  | TC |  |  |  |

## Compressor electrical [Condensing unit]

Modes: Troubleshooting, Comprehensive, Operational · Repeats per compressor (group `compressor`) · Shown if (Units worked on this visit is empty or Units worked on this visit is one of all, condensing_unit)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Compressor model |  | C |  |  |  |
| Compressor RLA (nameplate) | A | TCO | Rated load amps: a rating, not the expected running current. |  | practice |
| Compressor amps L1 (common on single phase) | A | TCO |  |  |  |
| Compressor amps L2 — shown if asset condensing unit: phase = 3 | A | TCO |  |  |  |
| Compressor amps L3 — shown if asset condensing unit: phase = 3 | A | TCO |  |  |  |
| Compressor amps, % of RLA *(calc: ratio_pct(cp_a_l1, cp_rla))* | % | TCO | At or below nameplate RLA. Running current varies with load; compare with the manufacturer's expected amps at the conditions. |  | practice |
| Compressor current imbalance *(calc: imbalance_pct(cp_a_l1, cp_a_l2, cp_a_l3))* — shown if asset condensing unit: phase = 3 | % | TC | Manufacturer-specific. Copeland 7-15 ton ZR/ZP: investigate above 15%; 1.5-5 ton ZP: above 20%. The common '10%' figure was not found in any standard or manufacturer document. Soft flag 15%. Examples: Copeland 7-15 ton ZR/ZP KC: investigate above 15%; Copeland 1.5-5 ton ZP: investigate above 20%. | A4 | verified |
| Voltage at compressor terminals (running) | V | TC |  |  |  |
| Winding resistance C-R — shown if asset condensing unit: phase = 1 | ohm | TC | **Safety:** Power off, locked out, verified zero voltage. Discharge capacitors. |  |  |
| Winding resistance C-S — shown if asset condensing unit: phase = 1 | ohm | TC |  |  |  |
| Winding resistance S-R — shown if asset condensing unit: phase = 1 | ohm | TC |  |  |  |
| S-R minus (C-S + C-R) *(calc: difference(cp_r_sr, cp_r_cs+cp_r_cr))* — shown if asset condensing unit: phase = 1 | ohm | TC | Single phase: S-R = S-C + R-C; R-C lowest, S-R highest. Internal overload open: S-C and R-C read OL while S-R reads. Compare with the manufacturer's published values. | A8 | verified |
| Winding resistance T1-T2 — shown if asset condensing unit: phase = 3 | ohm | TC | **Safety:** Power off, locked out, verified zero voltage. |  |  |
| Winding resistance T2-T3 — shown if asset condensing unit: phase = 3 | ohm | TC |  |  |  |
| Winding resistance T1-T3 — shown if asset condensing unit: phase = 3 | ohm | TC |  |  |  |
| Winding resistance imbalance *(calc: imbalance_pct(cp_r_t1t2, cp_r_t2t3, cp_r_t1t3))* — shown if asset condensing unit: phase = 3 | % | TC | Conventional three-phase motors read equal; Copeland ZP20K5-ZP31K5 three-phase motors can differ up to 30% leg to leg by design. Compare with published values. | A8 | verified |
| Insulation resistance, windings to ground | Mohm | TC | Copeland (AE4-1294, as quoted): readings as low as 0.5 Mohm to ground are acceptable on hermetic compressors. Generic motor rules (IEEE 43: 5 Mohm, random-wound < 1 kV) do not fit refrigerant-cooled motors. How: Fluke tests compressors at 500 VDC. **Safety:** Never megger (or start) a compressor while the system is under vacuum (Copeland). | A7-compressor, A7-IEEE43 | secondary |
| Oil level in sight glass *(No sight glass / Below 1/4 / 1/4 / 1/2 / 3/4 / Full / Foaming)* |  | TC | Copeland general guidance: at or slightly above the center of the sight glass. | D10 | secondary |
| Oil pump outlet pressure | psig | TC |  |  |  |
| Crankcase pressure | psig | TC |  |  |  |
| Net oil pressure *(calc: difference(cp_oil_psig, cp_crank_psig))* | psi | TC | Copeland (older service manual): 30-40 psi normal; adequate lubrication down to about 10 psi. | D10 | secondary |
| Crankcase heater working *(pass/fail)* |  | C | Energize before start: Copeland 7-15 ton ZR/ZP at least 12 h; Trane Foundation RTU at least 8 h. How to verify was not found in a manufacturer document (check amps near watts/volts or resistance; shell warm). | A10 | verified |
| Crankcase heater amps | A | C |  |  |  |
| Expected heater amps (watts / volts) *(calc: expected_amps_resistive(asset:condensing_unit.crankcase_heater_w, pw_v_l1_l2, 1, W))* | A | C | Ohm's law estimate using the unit supply voltage (enter the heater's own voltage if it differs). Example (unverified arithmetic): 90 W at 240 V is about 0.38 A. Self-regulating heaters vary with temperature; some heaters are cycled by a thermostat or the board, so 0 A is not always a failure. | A10 | unverified |
| Contactor contacts and coil condition *(pass/fail)* |  | TC | No published contact-drop limit found; any measurable drop across closed contacts that rises with load means contact resistance. | A9 | unverified |
| Voltage drop across closed contacts (each pole) | V | T |  |  |  |
| Run capacitor rating — shown if asset condensing unit: phase = 1 | uF | TC |  |  |  |
| Run capacitor tolerance (label) — shown if asset condensing unit: phase = 1 | % | TC | From the capacitor label. Supco CR/CD +/-5%; Genteq GEM III +/-6%; +/-10% exists on some products (not confirmed). | A6-run | verified |
| Run capacitor measured — shown if asset condensing unit: phase = 1 | uF | TC | **Safety:** Power off, discharge through a resistor, remove a lead, test each section of a dual capacitor separately. |  |  |
| Capacitor deviation from rating *(calc: deviation_pct(cp_cap_meas, cp_cap_rated))* — shown if asset condensing unit: phase = 1 | % | TC | Within the label tolerance. | A6-run | verified |
| Start components (start cap / relay / kit) |  | C |  |  |  |
| Protection module / controller status and alarms |  | TC | How: e.g. Copeland TW/TE electronic module trips and stays off at least 30 minutes; internal (TF) overload needs cool-down time. | A8 |  |

## Condenser fan [Condensing unit]

Modes: Troubleshooting, Comprehensive, Operational · Repeats per condenser fan (group `cond_fan`) · Shown if (Units worked on this visit is empty or Units worked on this visit is one of all, condensing_unit)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Condenser fan: motor phase *(Single phase / Three phase)* |  | CT |  |  |  |
| Condenser fan: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Condenser fan FLA (nameplate) | A | TCO |  |  |  |
| Condenser fan amps L1 | A | TCO |  |  |  |
| Condenser fan amps L2 — shown if Condenser fan: motor phase = 3 | A | TC |  |  |  |
| Condenser fan amps L3 — shown if Condenser fan: motor phase = 3 | A | TC |  |  |  |
| Condenser fan amps, % of FLA *(calc: ratio_pct(cfm_a_l1, cfm_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Condenser fan capacitor rating — shown if Condenser fan: motor type = psc | uF | TC |  |  |  |
| Condenser fan capacitor tolerance (label) — shown if Condenser fan: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Condenser fan capacitor measured — shown if Condenser fan: motor type = psc | uF | TC |  |  |  |
| Condenser fan capacitor deviation *(calc: deviation_pct(cfm_cap_meas, cfm_cap_rated))* — shown if Condenser fan: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Condenser fan: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Condenser fan: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Condenser fan: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Evaporator fans (every fan, all evaporators)

Modes: Troubleshooting, Comprehensive, Operational · Repeats per evaporator fan (group `evap_fan`) · Shown if (Units worked on this visit is empty or Units worked on this visit is one of all, evaporator)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| On evaporator number |  | TC | How: Which evaporator (1, 2, ...) this fan belongs to, when there is more than one. |  |  |
| Evaporator fan: motor phase *(Single phase / Three phase)* |  | CT |  |  |  |
| Evaporator fan: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Evaporator fan FLA (nameplate) | A | TCO |  |  |  |
| Evaporator fan amps L1 | A | TCO |  |  |  |
| Evaporator fan amps L2 — shown if Evaporator fan: motor phase = 3 | A | TC |  |  |  |
| Evaporator fan amps L3 — shown if Evaporator fan: motor phase = 3 | A | TC |  |  |  |
| Evaporator fan amps, % of FLA *(calc: ratio_pct(efm_a_l1, efm_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Evaporator fan capacitor rating — shown if Evaporator fan: motor type = psc | uF | TC |  |  |  |
| Evaporator fan capacitor tolerance (label) — shown if Evaporator fan: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Evaporator fan capacitor measured — shown if Evaporator fan: motor type = psc | uF | TC |  |  |  |
| Evaporator fan capacitor deviation *(calc: deviation_pct(efm_cap_meas, efm_cap_rated))* — shown if Evaporator fan: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Evaporator fan: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Evaporator fan: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Evaporator fan: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Defrost (per evaporator) [Evaporator (unit cooler)]

Modes: Comprehensive, Troubleshooting · Repeats per evaporator (group `evaporator`) · Shown if (asset defrost type != none and (Units worked on this visit is empty or Units worked on this visit is one of all, evaporator))

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Defrosts per day / schedule |  | TC | Defrosts per day for coolers vs freezers were not verified. | D11 | unverified |
| Programmed defrost length | min | TC |  |  |  |
| Expected failsafe (length + 25%) *(calc: scale(df_length, 1.25))* | min | TC | Heatcraft: failsafe = defrost length + 25% (20-minute defrost, 25-minute failsafe). | D11 | secondary |
| Failsafe setting | min | TC |  |  |  |
| Defrost termination setting | F | TC | Heatcraft DOE AWEF factory settings by model: LOP 55 F, CM 85 F, LVCM 80 F (a second table in the same manual says 50 F), MP 55 F, LUC 55 F. Use the unit's nameplate / controller setting. | D11 | secondary |
| Observed termination (coil temp or time) |  | TC |  |  |  |
| Coil fully clear after defrost *(pass/fail)* |  | TC |  |  |  |
| Fan delay works *(pass/fail)* |  | TC | Heatcraft fan delay: fans stay off after defrost until the coil drops to about 35 F; switch 55 F rising / 35 F falling, not adjustable. | D11 | secondary |
| Defrost heater amps — shown if asset defrost type = electric | A | TC |  |  |  |
| All defrost heaters draw current *(pass/fail)* — shown if asset defrost type = electric |  | TC |  |  |  |

## Head pressure control (air-cooled condensing unit) [Condensing unit]

Modes: Comprehensive, Troubleshooting · Shown if (Units worked on this visit is empty or Units worked on this visit is one of all, condensing_unit)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Head pressure control *(None / Flooding valve (ORI/ORD/OROA/LAC) / Fan cycling / Fan speed / EC / VFD / Other)* |  | CT |  |  |  |
| Control setting(s) |  | CT | Valve and fan-cycling set points were not verified. | D12 | unverified |
| Receiver level / liquid seal |  | CT |  |  |  |
| Winter flooding charge adequate *(pass/fail)* — shown if Head pressure control = flood |  | C | Sporlan: extra refrigerant for flooding must be calculated, and a liquid seal established in the receiver; targets about 90 F condensing temperature. | D12 | verified |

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
- **Product above 41 F in a cooler** (secondary; D7). When (Box type is one of wi_cooler, ri_cooler and Product temperature (probe) > 41).
  Check: Check box temperature, evaporator coil (iced?) and fans; Check door gaskets and door usage; Then check refrigerant circuit readings.
  Possible causes: Iced evaporator / defrost problem; Door leakage / infiltration; Low capacity (charge, compressor); Overloaded box.
- **Evaporator coil iced** (practice). When Evaporator coil condition = iced.
  Check: Check defrost: clock / control, heaters or hot-gas valve, termination setting; Check drain heater and drain; Check evaporator fans and fan delay.
  Possible causes: Defrost not initiating or terminating early; Failed defrost heater; Fan delay / fan motor fault; Door infiltration (high humidity).
- **Discharge line temperature above 225 F** (practice; B8). When Discharge line temperature (6 in. from compressor) > 225.
  Check: Check superheat at the compressor (high return gas temperature); Check head pressure / condenser airflow and suction pressure (compression ratio); Check charge and for a restriction; Check compressor valves / internal bypass.
  Possible causes: High suction superheat (undercharge, restriction, starved evaporator); High head pressure; Low suction pressure.
  Note: Limit verified (Copeland AE17-1260); the checks are general practice.
- **Superheat high and subcooling low** (verified; TS-EMERSON-TABLE, B2, P2-O1-O1-207, P2-O1-O1-202). When ((Superheat at compressor / service valve is above its normal value or Superheat at evaporator outlet is above its normal value or Superheat is = high) and (Subcooling is below its normal value or Subcooling is = low)).
  Check: Leak search before adding refrigerant; Check subcooling at the TXV inlet as well as the condenser outlet: flash gas at the valve with good condenser subcooling points to a restriction (Danfoss); Confirm charging conditions (ambient above the manufacturer minimum).
  Possible causes: Undercharge / leak; Liquid line restriction (drier), if subcooling at the valve inlet is low but normal at the condenser.
  Note: Danfoss: low charge gives higher superheat and lower subcooling (TXV systems). A liquid line restriction shows normal to high subcooling at the condenser (Goodman), so it is the second suspect here.
- **Superheat low and subcooling high** (secondary; TS-EMERSON-TABLE, B2, P2-O1-O1-210, P2-O1-O1-204). When ((Superheat at compressor / service valve is below its normal value or Superheat at evaporator outlet is below its normal value or Superheat is = low) and (Subcooling is above its normal value or Subcooling is = high)).
  Check: Check indoor airflow first (filter, static, blower, coil); Then check charge against the nameplate method.
  Possible causes: Overcharge; Low evaporator airflow.
  Note: Overcharge: superheat low, subcooling high in the Emerson form and TruTech. Low evaporator airflow: superheat low in every chart; its subcooling direction is unresolved (Emerson high, TruTech FO low). Low outdoor ambient was removed from this hint: Sporlan (TXV) and TruTech (FO) show superheat HIGH at low head pressure.
- **Condenser split above 30 F** (secondary; B7). When Condenser split (SCT - entering air) > 30.
  Check: Inspect and clean the condenser coil; Check condenser fan(s), rotation and blade pitch; check for recirculation; Check for overcharge or non-condensables.
  Possible causes: Dirty condenser coil; Condenser fan / airflow problem; Overcharge; Non-condensables.
- **Condensing temperature below 90 F on a TXV system** (verified; D12). When (Saturated condensing temp (bubble) < 90 and asset metering device is one of txv, eev).
  Check: Check head pressure control (flooding valve / fan cycling) and its setting; Check receiver liquid seal and flooding charge.
  Possible causes: Head pressure control not holding; Low charge for winter flooding.
  Note: Sporlan targets about 90 F condensing temperature for TXV feed; not a universal minimum.
- **Compressor insulation resistance below 0.5 Mohm** (practice; A7-compressor). When Insulation resistance, windings to ground < 0.5.
  Check: Confirm the system was not under vacuum and the test leads/meter are good; Check terminal block and leads separately from the windings; Compare with the compressor maker's guidance before condemning (liquid refrigerant in the shell lowers readings).
  Possible causes: Winding insulation breakdown; Contaminated / wet terminal block; Refrigerant/oil in shell lowering the reading.
- **Compressor amps above RLA** (practice). When Compressor amps, % of RLA > 100.
  Check: Check supply voltage at the compressor; Check head pressure and condenser airflow; Check for a mechanical problem (locked or dragging).
  Possible causes: High head pressure; Low voltage; Mechanical wear.

## System diagnostic table (Emerson 2018ECT-3, two cells corrected, three not scored)

Rows as printed on the Emerson 2018ECT-3 training copy (photo re-read in phase 2), except: liquid restriction subcooling set to normal-or-high (Goodman) and low outside ambient superheat set to normal-or-high (Sporlan), both against the printed LOW; low evaporator airflow subcooling and dirty condenser superheat and subcooling are not scored ('any') because sources disagree and no manufacturer gives a direction. Each row's note says what it rests on. 'normal_or_high' matches a trend of normal or high.

| Condition | Discharge | Suction | Superheat | Subcooling | Amps | Status | Notes |
|---|---|---|---|---|---|---|---|
| Overcharged | high | high | low | high | high | training_sheet | Agrees with TruTech (fixed orifice); TruTech TXV: suction and superheat normal. |
| Undercharged | low | low | high | low | low | training_sheet | Agrees with TruTech (fixed orifice); TruTech TXV: suction normal/low, superheat normal/high. |
| Liquid restriction (drier) | low | low | high | normal_or_high | low | verified | Subcooling corrected from the printed form's LOW: Goodman S-112 says a restricted liquid line shows low discharge and suction pressures but normal to high subcooling, with a temperature drop (frost if severe) at the restriction. TruTech agrees (FO and TXV). Other columns as printed. |
| Low evaporator airflow | low | low | low | any | low | conflicting | Subcooling not scored: the printed form says HIGH, TruTech FO says LOW, TruTech TXV normal, and no manufacturer document read gives a direction. Pressures low agree in every chart (Carrier 48TC, Goodman: low airflow lowers suction and head pressure, can ice the coil). |
| Dirty condenser | high | high | any | any | high | conflicting | Superheat and subcooling not scored: the printed form says both HIGH; TruTech FO says both LOW, TruTech TXV normal; Tomczyk (TXV) superheat normal, subcooling normal to moderately high. No manufacturer document read gives a direction. Discharge and amps high agree everywhere (Carrier 48TC: dirty condenser coil gives excessive head pressure). |
| Low outside ambient | low | low | normal_or_high | high | low | verified | Superheat corrected from the printed form's LOW: Sporlan says abnormally low condensing pressure makes a TXV underfeed (superheat too high, suction low); TruTech FO and Tomczyk also show superheat high. Normal if head pressure control holds condensing pressure. Subcooling HIGH is as printed and was not checked. |
| Inefficient compressor | low | high | high | high | low | training_sheet | TruTech identical; Tomczyk agrees except subcooling 'a bit low'. |
| TXV bulb loose | high | high | low | low | high | training_sheet | TruTech TXV table identical. |
| TXV bulb lost charge | low | low | high | high | low | training_sheet | TruTech TXV table identical. |
| Poorly insulated TXV bulb | high | high | low | low | high | training_sheet | TruTech TXV table identical. |

## Known issues and manufacturer notes

- **Heatcraft LVCM defrost termination conflict** (Heatcraft LVCM*): Heatcraft H-IM-UC-0626 lists LVCM factory termination as 80 F in one table and 50 F in another. Use the nameplate or the controller setting. *[conflicting; D11]*
- **Compressor minimum suction superheat**: Some systems need at least 20 F suction superheat at the compressor (Heatcraft note); the compressor maker's minimum overrides evaporator superheat targets. *[secondary; D9, D10]*
- **Leak-rate rules for commercial refrigeration**: AIM Act 40 CFR 84.106 (15 lb+ HFC, from Jan 1, 2026) and Section 608 (50 lb+ ODS): commercial refrigeration threshold 20% annual leak rate; repair within 30 days. *[verified; D13]*
- **Never megger or start a compressor under vacuum**: Copeland: never hipot / megger or start a compressor while the system is under vacuum. *[secondary; A7-compressor]*
- **Crankcase heater time before start**: Copeland 7-15 ton ZR/ZP KC: heater energized at least 12 h before starting and during off cycles. Trane Foundation RTU: at least 8 h. Other makers: see the IOM. *[verified; A10]*
- **Copeland ZP20K5-ZP31K5 three-phase windings differ by design** (Copeland ZP20K5*, ZP21K5*, ZP24K5*, ZP25K5*, ZP26K5*, ZP29K5*, ZP31K5*): These three-phase motors can read up to 30% different leg to leg, so a resistance or some current imbalance is not by itself a fault. *[verified; A8, A4]*

## Asset (nameplate) fields used

| Key | Label | Unit |
|---|---|---|
| condensing_unit.tag | Condensing unit: Unit tag / number on this unit |  |
| condensing_unit.make | Condensing unit: Make |  |
| condensing_unit.model | Condensing unit: Model number |  |
| condensing_unit.serial | Condensing unit: Serial number |  |
| condensing_unit.nameplate_volts_min | Condensing unit: Minimum operating voltage (from tag; else rated -10%) | V |
| condensing_unit.nameplate_volts_max | Condensing unit: Maximum operating voltage (from tag; else upper rating +10%) | V |
| condensing_unit.phase | Condensing unit: Phase |  |
| condensing_unit.mocp | Condensing unit: Max overcurrent protection (MOCP / max fuse) | A |
| condensing_unit.compressor_model | Condensing unit: Compressor model |  |
| condensing_unit.compressor_rla | Condensing unit: Compressor RLA | A |
| condensing_unit.crankcase_heater_w | Condensing unit: Crankcase heater rating | W |
| condensing_unit.cfm_fla | Condensing unit: Condenser fan FLA | A |
| condensing_unit.compressor_count | Condensing unit: Number of compressors |  |
| evaporator.tag | Evaporator (unit cooler): Unit tag / number on this unit |  |
| evaporator.make | Evaporator (unit cooler): Make |  |
| evaporator.model | Evaporator (unit cooler): Model number |  |
| evaporator.serial | Evaporator (unit cooler): Serial number |  |
| evaporator.nameplate_volts_min | Evaporator (unit cooler): Minimum operating voltage (from tag; else rated -10%) | V |
| evaporator.nameplate_volts_max | Evaporator (unit cooler): Maximum operating voltage (from tag; else upper rating +10%) | V |
| evaporator.phase | Evaporator (unit cooler): Phase |  |
| evaporator.mocp | Evaporator (unit cooler): Max overcurrent protection (MOCP / max fuse) | A |
| transformer_va | Control transformer rating | VA |
| box_setpoint_f | Box design temperature | F |
| metering_device | Metering device |  |
| defrost_type | Defrost type |  |
| refrigerant | Refrigerant |  |
| application | Refrigeration application |  |
| efm_fla | Evaporator fan FLA | A |
| evaporator_count | Number of evaporators (unit coolers) |  |
| circuit_count | Number of refrigerant circuits |  |

## References

- **A1** (verified): Motor voltage/frequency tolerance per NEMA MG 1. ProFacts: VHS/VSS (vertical motors), Nidec Motor Corporation (U.S. MOTORS). <https://acim.nidec.com/motors/usmotors/TechDocs/ProFacts/VHS-VSS>
- **A1-compressor** (verified): Compressor allowable supply voltage range (manufacturer-specific). AE4-1331 R9: ZP16 to ZP44K3E and ZP14 to ZP61K5E R-410A 1.5 to 5 Ton Copeland Scroll Compressors (Sept 2024), Copeland. <https://apps.copeland.com/Publications/AEB/AE4_1331_R9.pdf>
- **A10** (verified): Crankcase heater: energize-before-start time and check. AE4-1303 R14: 7 to 15 Ton ZR*KC and ZP*KC Copeland Scroll Compressors (Apr 2014), Copeland (Emerson). <https://emerson.com/documents/commercial-residential/7-to-15-ton-zr-kc-zp-kc-copeland-scroll-compressors-en-us-160782.pdf>
- **A12** (secondary): Grounding checks at equipment. Diagnosing power problems at the receptacle, Fluke Corporation. <https://fluke.com/en-us/learn/blog/electrical/diagnosing-power-problems-at-the-receptacle>
- **A2** (verified): ANSI C84.1 Range A / Range B voltage limits (120, 240, 208/230 dual, 480 V). AHRI Standard 110-2016: Air-Conditioning, Heating and Refrigerating Equipment Nameplate Voltages (Table 1, reproducing C84.1 ranges), AHRI (public copy at law.resource.org). <https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ahri.0110.2016.pdf>
- **A3** (verified): Voltage unbalance: NEMA definition, derating, maximum; equipment manufacturer limit. Eliminate Voltage Unbalance, Motor Systems Tip Sheet #7 (DOE/GO-102012-3733, Nov 2012), U.S. Department of Energy, Advanced Manufacturing Office (NREL host). <https://docs.nlr.gov/docs/fy13osti/56005.pdf>
- **A4** (verified): Current unbalance limit, three-phase motors/compressors. AE4-1303 R14: 7 to 15 Ton ZR*KC and ZP*KC Copeland Scroll Compressors (Apr 2014), Copeland (Emerson). <https://emerson.com/documents/commercial-residential/7-to-15-ton-zr-kc-zp-kc-copeland-scroll-compressors-en-us-160782.pdf>
- **A5** (verified): 24 VAC control circuit voltage range at thermostat/control. FocusPRO N100 Series Non-programmable Thermostat Installation Manual - Specifications, Resideo (Honeywell Home). <https://docs.honeywellhome.com/focuspro-n100-im/en-us/Content/Installation-Manual/Specifications.htm>
- **A5-NEC** (secondary): NEC/UL Class 2 transformer/power-source limits. Dimensioning and protection of control circuits according to UL (white paper, Jan 2018), Siemens. <https://assets.new.siemens.com/siemens/assets/api/uuid:73306dd4-9c66-4df8-92c0-ad73b6cd5a0a/necclass2-whitepaper-icp-us.pdf>
- **A6-run** (verified): Run capacitor tolerance markings. Supco Motor Run / Motor Start Capacitors product sheet (F503 03272013), Supco (Sealed Unit Parts Co.). <https://s3.amazonaws.com/s3.supplyhouse.com/product_files/Supco_CS270-324X220_Product_Overview_2013.pdf>
- **A7-IEEE43** (secondary): Motor insulation resistance minimums per IEEE 43. IR Test Voltages and IEEE 43 Minimums (NETA ETT Level II study guide), Open Exam Prep. <https://open-exam-prep.com/study-guides/neta-ett-level-ii/insulation-resistance-testing/ir-test-voltages-ieee-43-minimums>
- **A7-compressor** (secondary): Hermetic compressor megohm guidance. Scroll Compressor Pump Down, Megohm Test & Fusite Terminals (Oct 2, 2023), HVAC School (Bryan Orr). <https://hvacrschool.com/scroll-compressor-pump-down-megohm-test-fusite-plugs/>
- **A8** (verified): Compressor winding resistance checks. The Proper Way to Ohm a Single-phase Compressor (Nov 2019), Lennox (LennoxPros, Mark Parliament). <https://m.lennoxpros.com/news/the-proper-way-to-ohm-a-single-phase-compressor>
- **A9** (unverified): Contactor inspection: voltage drop across closed contacts, pitting criteria, coil voltage.
- **B1** (verified): Charging/verification method by metering device; TXV target subcooling; minimum outdoor ambient for charging in cooling. Installation and Operation Manual, Condensing Models A4AC5018D-A4AC5060D (88-A4AC5001-1C-EN, Mar 2023), Trane Technologies (American Standard). <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/88-A4AC5001-1C-EN_03272023.pdf>
- **B1b** (verified): Refrigerant charge verification tolerances (California Title 24, Reference Appendix RA3.2). RA3.2 Field Verification and Diagnostic Testing of Refrigerant Charge for Air Conditioners and Heat Pumps (2013 Reference Appendices), California Energy Commission via Energy Code Ace. <https://energycodeace.com/site/custom/public/reference-ace-2013/Documents/ra32fieldverificationanddiagnostictestingofrefrigerantchargefora.htm>
- **B2** (conflicting): Cross-check of Emerson diagnostic table (form 2018ECT-3) against other diagnostic charts. A/C-Heat Pump System Troubleshooting Guide for the Testo 550, TruTech Tools. <https://trutechtools.com/content/assets/blog/images/ttt-testo-550-troubleshooting-guide1.pdf>
- **B7** (secondary): Condenser split (condensing temperature minus outdoor ambient) by efficiency. The Professor: Condensing Temperatures and Condensing Splits (July 2, 2012), ACHR News (John Tomczyk). <https://www.achrnews.com/articles/120345-the-professor--condensing-temperatures-and-condensing-splits>
- **B8** (verified): Compressor discharge line temperature limit. Compressor Overheating, Application Engineering Bulletin AE17-1260 R2 (August 2024), Copeland (formerly Emerson Climate Technologies). <https://apps.copeland.com/Publications/AEB/ae17-1260_r2.pdf>
- **D10** (secondary): Compressor protection: discharge temperature, return gas superheat, oil level, net oil pressure, crankcase heater. Refrigeration Manual Part 5: Installation and Service, Emerson Climate Technologies (Copeland). <https://climate.emerson.com/documents/installation-service-en-ca-6653624.pdf>
- **D11** (secondary): Defrost basics: termination, fan delay, failsafe, defrosts per day (Heatcraft). Unit Coolers Installation and Operations Manual, H-IM-UC-0626, Version 04 (June 2026), Heatcraft Refrigeration Products. <https://Heatcraftrpd.com/dA/372b2b9e1e/H-IM-UC.pdf>
- **D12** (verified): Head pressure control minimum condensing temperature for TXV feed. Bulletin 90-30-1, Head Pressure Control Charging Recommendations: ORI, ORD, OROA and LAC (April 2024), Parker Sporlan. <https://www.parker.com/content/dam/Parker-com/Literature/Sporlan/Sporlan-pdf-files/Sporlan-pdf-090/90-30-1-Head-Pressure-Control-Charging_ORI_ORD_OROA_LAC.pdf>
- **D13** (verified): EPA refrigerant leak repair: Section 608 (ODS) and AIM Act ER&R (HFC) as of late 2026. eCFR 40 CFR 82.157 Appliance maintenance and leak repair, eCFR / National Archives. <https://www.ecfr.gov/current/title-40/chapter-I/subchapter-C/part-82/subpart-F/section-82.157>
- **D7** (secondary): Food Code cold holding / frozen storage; typical walk-in box temperatures. WAC 246-215-03500 Temperature and time control: Frozen food (cites FDA Food Code 3-501.11), Washington State Legislature. <https://lawfilesext.leg.wa.gov/Law/WACArchive/2024/pdf/WAC%20246%20-215%20%20CHAPTER/WAC%20246%20-215%20-03500.pdf>
- **D8** (unverified): Evaporator design TD by application/humidity (Heatcraft/Bohn/Russell). Engineering Manual H-ENGM0408 (Apr 2008), Heatcraft Refrigeration Products. <https://manualmachine.com/heatcraftrefrigerationproducts/hengm0408/896120-user-manual>
- **D9** (verified): TXV superheat settings by temperature range (Sporlan). Bulletin 10-9, Thermostatic Expansion Valves: Theory of Operation, Application, and Selection (March 2011), Parker Sporlan. <https://www.parker.com/content/dam/Parker-com/Literature/Sporlan/Sporlan-pdf-files/Sporlan-pdf-010/10-9.pdf>
- **P2-O1-O1-202** (verified): Copeland: Restricted liquid line: subcooling normal to high (Goodman). Goodman service manual RT6100004R13 (Servicing section S-109 to S-114), Goodman Manufacturing. <https://www.manualsdir.com/manuals/108282/goodman-mfg-rt6100004r13.html?page=56>
- **P2-O1-O1-203** (verified): Copeland: TXV underfeeding (restriction or low condensing pressure): superheat too high, suction low (Sporlan). Thermostatic Expansion Valves: Installation, Field Service, and Assembly, Parker Hannifin (Sporlan / RACE). <https://InspectAPedia.com/aircond/Parker-Sporlan-TEV-IO-Manual.pdf>
- **P2-O1-O1-204** (verified): Copeland: Low evaporator load / airflow on TXV systems (Sporlan). Thermostatic Expansion Valves: Installation, Field Service, and Assembly, Parker Hannifin (Sporlan / RACE). <https://InspectAPedia.com/aircond/Parker-Sporlan-TEV-IO-Manual.pdf>
- **P2-O1-O1-206** (verified): Copeland: Carrier 48TC cooling troubleshooting: pressure directions for the four disputed faults. Service and Maintenance Instructions, 48TC*04-16 Nominal 3 to 15 Tons with Puron (R-410A), Carrier. <https://www.shareddocs.com/hvac/docs/1009/Public/0F/48TC-4-16-01SM.pdf>
- **P2-O1-O1-207** (verified): Copeland: Low charge: higher superheat, lower subcooling (Danfoss). Thermostatic Expansion Valve Troubleshooting (technical article), Danfoss. <https://assets.danfoss.com/documents/90976/AC307572949567en-010101.pdf>
- **P2-O1-O1-210** (conflicting): Copeland: RESOLUTION: Emerson 2018ECT-3 diagnostic table vs TruTech/Tomczyk (four rows). Emerson diagnostic arrow table and Trouble Shooting System Checklist (training handout), Emerson (Climate Technologies, now Copeland). <file: field-app-handoff/reference/emerson-2018ECT-3-diagnostic-table.jpg; ...-troubleshooting-checklist.jpg>
- **TS-EMERSON-CHECKLIST** (training_sheet): Emerson form 2018ECT-3 troubleshooting checklist layout (training copy). Emerson Climate Technologies form 2018ECT-3, troubleshooting checklist (training copy, photo), Emerson Climate Technologies (now Copeland), via UA training.
- **TS-EMERSON-TABLE** (training_sheet): Emerson form 2018ECT-3 system diagnostic table (training copy). Emerson Climate Technologies form 2018ECT-3, diagnostic table (training copy, photo), Emerson Climate Technologies (now Copeland), via UA training.
