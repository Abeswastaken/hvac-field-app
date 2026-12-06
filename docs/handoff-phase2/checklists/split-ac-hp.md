# Split system air conditioner / heat pump

Outdoor condensing unit or heat pump with an indoor furnace or air handler. Static pressure follows the training diagram layout (external filter, coil on the furnace / air handler).

Template `split-ac-hp` v1.1.0 · equipment types: split_ac, split_heat_pump · generated from `split-ac-hp.json` (the JSON is the source of truth).

**Status:** Normal values by status: verified 31, secondary 18, training_sheet 1, practice 16, unverified 8. Hints by status: verified 6, secondary 11, training_sheet 1, practice 4. 'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; 'training_sheet' = Jake's training material; 'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a warning and never raise an alert above 'watch'. Manufacturer-specific limits are examples only: the nameplate / IOM value governs.

## Modes

| Mode | Sections shown |
|---|---|
| Troubleshooting | Job and conditions, Outdoor unit power (at disconnect), Indoor unit power (furnace / air handler), Low voltage / control power, Static pressure and airflow, Indoor air temperatures, Design point summary, Readings at compressor discharge, Readings at compressor suction, Readings at condenser (air-cooled), Readings at liquid line / expansion valve inlet, Readings at evaporator outlet, Pattern check (Emerson table), Refrigerant added / recovered, Compressor electrical, Outdoor fan, Indoor blower, Heat pump (heating mode and defrost), Electric heat, Filters, Condensate drain, Troubleshooting steps, Findings and close-out |
| Comprehensive | Job and conditions, Outdoor unit power (at disconnect), Indoor unit power (furnace / air handler), Low voltage / control power, Static pressure and airflow, Indoor air temperatures, Design point summary, Readings at compressor discharge, Readings at compressor suction, Readings at condenser (air-cooled), Readings at liquid line / expansion valve inlet, Readings at evaporator outlet, Refrigerant added / recovered, Compressor electrical, Outdoor fan, Indoor blower, Heat pump (heating mode and defrost), Electric heat, Filters, Condensate drain, Troubleshooting steps, Findings and close-out |
| Operational | Job and conditions, Outdoor unit power (at disconnect), Low voltage / control power, Static pressure and airflow, Indoor air temperatures, Readings at compressor discharge, Readings at compressor suction, Readings at condenser (air-cooled), Readings at liquid line / expansion valve inlet, Readings at evaporator outlet, Compressor electrical, Outdoor fan, Indoor blower, Findings and close-out |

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

## Outdoor unit power (at disconnect)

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

## Indoor unit power (furnace / air handler)

Modes: Comprehensive, Troubleshooting

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Voltage L1-L2 (running) | V | CT | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. How: Measure at the load side of the disconnect with the unit running at full load (all stages called). **Safety:** Verify absence of voltage with a rated tester checked on a known live source before and after (live-dead-live) before touching terminals. | A1, A1-compressor | verified |
| Voltage L2-L3 (running) — shown if asset indoor unit phase = 3 | V | CT | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. | A1, A1-compressor | verified |
| Voltage L1-L3 (running) — shown if asset indoor unit phase = 3 | V | CT | Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance). Examples: Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load; Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN); ANSI C84.1 Range A service voltage, 480 V system: 456-504 V; ANSI C84.1 Range A service voltage, 240 V system: 228-252 V. | A1, A1-compressor | verified |
| Voltage imbalance *(calc: imbalance_pct(pi_v_l1_l2, pi_v_l2_l3, pi_v_l1_l3))* — shown if asset indoor unit phase = 3 | % | CT | NEMA: % unbalance = max deviation from average / average x 100; above 1% motors need derating; do not operate above 5%. Trane Foundation RTU limit 2%. Use the equipment IOM limit where given. | A3 | verified |
| Voltage L1-ground | V | C | For context only. How: Leg-to-ground readings show a corner-grounded or high-leg delta service; matters for VFDs and single-phase loads. |  | practice |
| Voltage L2-ground | V | C | For context only. |  | practice |
| Voltage L3-ground — shown if asset indoor unit phase = 3 | V | C | For context only. |  | practice |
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
| Return duct, upstream of filter | in. w.c. | TC | How: Training diagram point: -.07. Enter the sign the manometer shows (supply side +, return side -). |  |  |
| Return, after filter (before equipment) | in. w.c. | TC | How: Training diagram point: -.33. |  |  |
| Equipment inlet (blower compartment) | in. w.c. | TCO | How: Training diagram point: -.46. TESP reading, return side. |  |  |
| Equipment outlet (before coil) | in. w.c. | TCO | How: Training diagram point: +.48. TESP reading, supply side. If the coil is inside the cabinet, read after the coil and leave 'after coil' empty. |  |  |
| Supply plenum, after coil | in. w.c. | TC | How: Training diagram point: +.37. |  |  |
| Total external static (TESP) *(calc: tesp(sp_unit_out, sp_unit_in))* | in. w.c. | TCO | At or below rated TESP (NCI). Training example: .48 + .46 = .94. See TESP % of rated for the graded check. | B5, TS-SP-DIAGRAM | secondary |
| Filter pressure drop *(calc: difference(sp_return_duct, sp_after_filter))* | in. w.c. | TC | Filter makers' recommended final (change-out) resistance: 1.0 in. w.g. (AAF PerfectPleat, Camfil AP-Thirteen). A residential system blows its budget long before that; see filter % of rated. | B6 | verified |
| Coil pressure drop *(calc: difference(sp_unit_out, sp_after_coil))* | in. w.c. | TC | Compare with the coil maker's wet/dry pressure drop at the measured airflow. |  | practice |
| Filter drop, % of rated TESP *(calc: ratio_pct(sp_filter_drop, sp_rated))* | % | TC | Budget: filter 20% of rated TESP (NCI, matches the training sheet). | B5, TS-SP-BUDGET | secondary |
| Coil drop, % of rated TESP *(calc: ratio_pct(sp_coil_drop, sp_rated))* | % | TC | Budget: cooling coil 40% of rated TESP (NCI, matches the training sheet). | B5, TS-SP-BUDGET | secondary |
| Supply duct static, % of rated TESP *(calc: ratio_pct(sp_after_coil\|sp_unit_out, sp_rated))* | % | TC | Budget: supply ducts 20% of rated (0.10 in. on a 0.5 in. system). Training flowchart flags supply plenum > .1 in. | B5, TS-SP-BUDGET | secondary |
| Return duct static, % of rated TESP *(calc: ratio_pct(sp_return_duct, sp_rated))* | % | TC | Budget: return ducts 20% of rated (0.10 in. on a 0.5 in. system). Training flowchart flags return plenum > .1 in. | B5, TS-SP-BUDGET | secondary |
| TESP, % of rated *(calc: ratio_pct(sp_tesp, sp_rated))* | % | TCO | Limit is 100% of the rated (nameplate / IOM) external static (NCI and measureQuick agree). Above 140% is measureQuick's sign that the ducts are almost certainly the main restriction; it is not a second limit. The training sheet's 'rated x 140% = max recommended' misstates this. | B5, TS-SP-BUDGET, P2-O1-O1-310 | secondary |
| TESP with filter removed (training flowchart step) | in. w.c. | T | Training flowchart: if still above .4 in. with the filter out, look at the ducts and coil; if not, the filter/grille or ducts are undersized. The .50/.4 steps were not found in another source (phase 2 looked again). | TS-SP-BUDGET, B5 | unverified |
| Measured / estimated airflow | CFM | TC | How: From the fan table at measured TESP and speed, a flow hood/grid, or a duct traverse. Note the method in 'airflow method'. |  |  |
| Airflow method *(Fan table at measured TESP / Flow hood / grid / Duct traverse / Temperature rise (heating))* |  | TC |  |  |  |
| Airflow per ton *(calc: cfm_per_ton(air_cfm, asset:nominal_tons))* | CFM/ton | TC | *If asset system type = heat_pump:* 400 CFM/ton is a rule of thumb; ACCA staff: about 350 in hot-humid, about 450 in dry climates; follow OEM tables. Heat pump heating airflow: no single sourced CFM/ton; no manufacturer read gives a heating value distinct from cooling. Examples, each for its own equipment: Carrier Infinity HP heat EFF325 / EFF350 / Max 400 CFM/ton; Carrier FE4 350 nominal; Daikin DP14 350-425, never below 350; Goodman ComfortBridge tons x 400 with HP heating trim -10% to +10% (secondary); Trane 5TEM4 same high-stage tap as cooling. Use the OEM setting. | B4, P2-O2-O2-091, P2-O2-O2-010, P2-O2-O2-011, P2-O2-O2-018, P2-O2-O2-015, P2-O2-O2-017 | secondary |
| ″ |  |  | 400 CFM/ton is a rule of thumb; ACCA staff: about 350 in hot-humid, about 450 in dry climates; follow OEM tables. | B4 | secondary |
| Blower speed tap / ECM setting / sheave |  | TC |  |  |  |

## Indoor air temperatures

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Return air dry bulb | F | TCO |  |  |  |
| Return air wet bulb | F | TCO | How: Needed for fixed-orifice superheat charts and target split. |  |  |
| Supply air dry bulb | F | TCO | How: In the supply plenum or trunk, out of line of sight of the coil. |  |  |
| Supply air wet bulb | F | C |  |  |  |
| Temperature split (return DB - supply DB) *(calc: difference(ra_db, sa_db))* | F | TCO | No universal range. Compare with the target split from a return DB/WB table (Title 24 / CheckMe!) or manufacturer data; the common 16-22 F rule was not found from an authoritative source. | B3 | secondary |
| Target split, manufacturer (optional, overrides the table) | F | TC | How: Leave empty to use the Title 24 table value below. Enter a manufacturer's target split if the IOM gives one. |  |  |
| Target split, Title 24 table *(calc: table_lookup_2d(table:t24_target_split, ra_db, ra_wb))* | F | TC | California Title 24 2008 Table RA3.2-3 (residential split AC / heat pump), looked up at return DB and WB rounded to the nearest 1 F (the rounding is the app's, not the table's). Valid for return DB 70-84 F and WB 50-76 F, outdoor air 55 F or higher (55-65 F: keep return DB above 70 F), after 15 min of running. Superseded edition, and the table states no altitude correction: at about 5,000 ft treat a deviation as a prompt to measure airflow, not a verdict. | B3, P2-O2-O2-001, P2-O2-O2-002, P2-O2-O2-003 | secondary |
| Split vs target *(calc: difference(air_split, air_target_split\|air_target_split_t24))* | F | TC | Within +/-3 F of target passes (Title 24 installer tolerance; HERS raters use +/-4 F). More than 3 F above target: low airflow. 3 F or more below target after remeasuring: airflow passes but capacity is likely low from another fault. | B3, P2-O2-O2-002 | secondary |
| Return air RH (from DB/WB) *(calc: psy_rh_from_wb(ra_db, ra_wb, setting:site_elevation_ft))* | % | C | Computed at local barometric pressure. | B13 | verified |

## Design point summary

Modes: Comprehensive, Troubleshooting · Repeats per circuit (group `circuit`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Metering device *(TXV / EEV / Fixed orifice / piston / Capillary tube / Automatic expansion valve)* |  | TC |  |  |  |
| Refrigerant confirmed on tag / label *(pass/fail)* |  | C |  |  |  |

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
| ″ |  |  | TXV/EEV systems: judge the valve by superheat at the evaporator outlet (bulb); charge by subcooling. | B1 | verified |
| Target superheat from manufacturer chart (fixed orifice) — shown if asset metering device is one of fixed, captube | F | TC |  |  |  |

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
| Superheat at evaporator outlet *(calc: superheat(ce_psig\|cs_psig, ce_temp, asset:refrigerant, setting:site_elevation_ft))* | F | TC | *If asset metering device is one of fixed, captube:* Fixed orifice / piston: superheat changes with indoor wet bulb and outdoor temperature; judge charge at the outdoor unit against the manufacturer chart (compressor suction superheat). How: 'ce_psig\|cs_psig' means: use evaporator outlet pressure if entered, else compressor suction pressure. | B1 | verified |
| ″ |  |  | Sporlan suggested superheat, air conditioning / heat pump (evaporator 50 to 40 F): 8-12 F, when the system manufacturer gives no value. | D9 | verified |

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

## Compressor electrical

Modes: Troubleshooting, Comprehensive, Operational · Repeats per compressor (group `compressor`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Compressor model |  | C |  |  |  |
| Compressor RLA (nameplate) | A | TCO | Rated load amps: a rating, not the expected running current. |  | practice |
| Compressor amps L1 (common on single phase) | A | TCO |  |  |  |
| Compressor amps L2 — shown if asset phase = 3 | A | TCO |  |  |  |
| Compressor amps L3 — shown if asset phase = 3 | A | TCO |  |  |  |
| Compressor amps, % of RLA *(calc: ratio_pct(cp_a_l1, cp_rla))* | % | TCO | At or below nameplate RLA. Running current varies with load; compare with the manufacturer's expected amps at the conditions. |  | practice |
| Compressor current imbalance *(calc: imbalance_pct(cp_a_l1, cp_a_l2, cp_a_l3))* — shown if asset phase = 3 | % | TC | Manufacturer-specific. Copeland 7-15 ton ZR/ZP: investigate above 15%; 1.5-5 ton ZP: above 20%. The common '10%' figure was not found in any standard or manufacturer document. Soft flag 15%. Examples: Copeland 7-15 ton ZR/ZP KC: investigate above 15%; Copeland 1.5-5 ton ZP: investigate above 20%. | A4 | verified |
| Voltage at compressor terminals (running) | V | TC |  |  |  |
| Winding resistance C-R — shown if asset phase = 1 | ohm | TC | **Safety:** Power off, locked out, verified zero voltage. Discharge capacitors. |  |  |
| Winding resistance C-S — shown if asset phase = 1 | ohm | TC |  |  |  |
| Winding resistance S-R — shown if asset phase = 1 | ohm | TC |  |  |  |
| S-R minus (C-S + C-R) *(calc: difference(cp_r_sr, cp_r_cs+cp_r_cr))* — shown if asset phase = 1 | ohm | TC | Single phase: S-R = S-C + R-C; R-C lowest, S-R highest. Internal overload open: S-C and R-C read OL while S-R reads. Compare with the manufacturer's published values. | A8 | verified |
| Winding resistance T1-T2 — shown if asset phase = 3 | ohm | TC | **Safety:** Power off, locked out, verified zero voltage. |  |  |
| Winding resistance T2-T3 — shown if asset phase = 3 | ohm | TC |  |  |  |
| Winding resistance T1-T3 — shown if asset phase = 3 | ohm | TC |  |  |  |
| Winding resistance imbalance *(calc: imbalance_pct(cp_r_t1t2, cp_r_t2t3, cp_r_t1t3))* — shown if asset phase = 3 | % | TC | Conventional three-phase motors read equal; Copeland ZP20K5-ZP31K5 three-phase motors can differ up to 30% leg to leg by design. Compare with published values. | A8 | verified |
| Insulation resistance, windings to ground | Mohm | TC | Copeland (AE4-1294, as quoted): readings as low as 0.5 Mohm to ground are acceptable on hermetic compressors. Generic motor rules (IEEE 43: 5 Mohm, random-wound < 1 kV) do not fit refrigerant-cooled motors. How: Fluke tests compressors at 500 VDC. **Safety:** Never megger (or start) a compressor while the system is under vacuum (Copeland). | A7-compressor, A7-IEEE43 | secondary |
| Oil level in sight glass *(No sight glass / Below 1/4 / 1/4 / 1/2 / 3/4 / Full / Foaming)* |  | C | Copeland general guidance: at or slightly above the center of the sight glass. | D10 | secondary |
| Crankcase heater working *(pass/fail)* |  | C | Energize before start: Copeland 7-15 ton ZR/ZP at least 12 h; Trane Foundation RTU at least 8 h. How to verify was not found in a manufacturer document (check amps near watts/volts or resistance; shell warm). | A10 | verified |
| Crankcase heater amps | A | C |  |  |  |
| Expected heater amps (watts / volts) *(calc: expected_amps_resistive(asset:crankcase_heater_w, pw_v_l1_l2, 1, W))* | A | C | Ohm's law estimate using the unit supply voltage (enter the heater's own voltage if it differs). Example (unverified arithmetic): 90 W at 240 V is about 0.38 A. Self-regulating heaters vary with temperature; some heaters are cycled by a thermostat or the board, so 0 A is not always a failure. | A10 | unverified |
| Contactor contacts and coil condition *(pass/fail)* |  | TC | No published contact-drop limit found; any measurable drop across closed contacts that rises with load means contact resistance. | A9 | unverified |
| Voltage drop across closed contacts (each pole) | V | T |  |  |  |
| Run capacitor rating — shown if asset phase = 1 | uF | TC |  |  |  |
| Run capacitor tolerance (label) — shown if asset phase = 1 | % | TC | From the capacitor label. Supco CR/CD +/-5%; Genteq GEM III +/-6%; +/-10% exists on some products (not confirmed). | A6-run | verified |
| Run capacitor measured — shown if asset phase = 1 | uF | TC | **Safety:** Power off, discharge through a resistor, remove a lead, test each section of a dual capacitor separately. |  |  |
| Capacitor deviation from rating *(calc: deviation_pct(cp_cap_meas, cp_cap_rated))* — shown if asset phase = 1 | % | TC | Within the label tolerance. | A6-run | verified |
| Start components (start cap / relay / kit) |  | C |  |  |  |
| Protection module / controller status and alarms |  | TC | How: e.g. Copeland TW/TE electronic module trips and stays off at least 30 minutes; internal (TF) overload needs cool-down time. | A8 |  |

## Outdoor fan

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Outdoor fan: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Outdoor fan FLA (nameplate) | A | TCO |  |  |  |
| Outdoor fan amps L1 | A | TCO |  |  |  |
| Outdoor fan amps, % of FLA *(calc: ratio_pct(cfm_a_l1, cfm_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Outdoor fan capacitor rating — shown if Outdoor fan: motor type = psc | uF | TC |  |  |  |
| Outdoor fan capacitor tolerance (label) — shown if Outdoor fan: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Outdoor fan capacitor measured — shown if Outdoor fan: motor type = psc | uF | TC |  |  |  |
| Outdoor fan capacitor deviation *(calc: deviation_pct(cfm_cap_meas, cfm_cap_rated))* — shown if Outdoor fan: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Outdoor fan: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Outdoor fan: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Outdoor fan: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Indoor blower

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Indoor blower: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Indoor blower FLA (nameplate) | A | TCO |  |  |  |
| Indoor blower amps L1 | A | TCO |  |  |  |
| Indoor blower amps, % of FLA *(calc: ratio_pct(blw_a_l1, blw_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Indoor blower capacitor rating — shown if Indoor blower: motor type = psc | uF | TC |  |  |  |
| Indoor blower capacitor tolerance (label) — shown if Indoor blower: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Indoor blower capacitor measured — shown if Indoor blower: motor type = psc | uF | TC |  |  |  |
| Indoor blower capacitor deviation *(calc: deviation_pct(blw_cap_meas, blw_cap_rated))* — shown if Indoor blower: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Indoor blower: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Indoor blower: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Indoor blower: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Heat pump (heating mode and defrost)

Modes: Comprehensive, Troubleshooting · Shown if asset system type = heat_pump

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Reversing valve shifts both ways *(pass/fail)* |  | CT |  |  |  |
| Heating: discharge / vapor line pressure | psig | CT |  |  |  |
| Heating: suction pressure | psig | CT |  |  |  |
| Heating: return air | F | CT |  |  |  |
| Heating: supply air (before aux heat) | F | CT |  |  |  |
| Heating temperature rise (heat pump only) *(calc: difference(hp_heat_sa, hp_heat_ra))* | F | CT | No manufacturer heat-pump heating rise value was found; compare with the manufacturer's heating performance data. | B9 | unverified |
| Defrost test (forced defrost) passes *(pass/fail)* |  | CT | Board-specific. Trane/American Standard 2002 demand defrost example: enabled at outdoor 52 F or less and coil 36 F or less; terminates at coil 47 F (outdoor above 22 F); max 10-15 min. Instructional document, not current setpoints. | B9 | verified |
| Observed defrost termination (coil temp or time) |  | CT |  |  |  |
| Outdoor coil clean, draining, not iced *(pass/fail)* |  | CT |  |  |  |

## Electric heat

Modes: Comprehensive, Troubleshooting

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Electric heat rating | kW | CT |  |  |  |
| Voltage at heater (energized) | V | CT |  |  |  |
| Total heater amps (all stages) | A | CT |  |  |  |
| Expected amps (kW x 1000 / V, single phase) *(calc: expected_amps_resistive(eh_kw, eh_v, asset:phase, kW))* | A | CT | Ohm's law. Three-phase: kW x 1000 / (V x 1.732). Rated kW is usually at a stated voltage; amps scale with voltage. |  | practice |
| All stages / sequencers energize; limits closed *(pass/fail)* |  | CT |  |  |  |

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
- **Return duct over its budget** (secondary; B5, TS-SP-BUDGET). When Return duct static, % of rated TESP > 20.
  Check: Inspect return grilles, filter grille free area and return duct sizing; Look for closed / blocked returns and crushed flex.
  Possible causes: Undersized or restricted return.
  Note: Training flowchart: return plenum vs ambient > .1 in. = undersized/restricted return (agrees with NCI 20% of 0.5).
- **Supply duct over its budget** (secondary; B5, TS-SP-BUDGET). When Supply duct static, % of rated TESP > 20.
  Check: Inspect supply registers, dampers and trunk sizing; Look for closed dampers, crushed flex, undersized trunk.
  Possible causes: Undersized or restricted supply.
  Note: Training flowchart: supply plenum vs ambient > .1 in. = undersized/restricted supply.
- **Filter over its budget** (secondary; B5, B6). When Filter drop, % of rated TESP > 20.
  Check: Replace filter and re-measure; If a clean filter still exceeds 20%, filter face area or MERV is too restrictive for the airflow.
  Possible causes: Dirty filter; Undersized filter / high-MERV filter for the airflow.
- **Coil over its budget** (secondary; B5). When Coil drop, % of rated TESP > 40.
  Check: Inspect the coil face (both sides if accessible) for dirt or ice; Check coil size vs airflow.
  Possible causes: Dirty or iced evaporator coil; Undersized coil for the airflow.
- **High TESP with both duct sides in budget (training flowchart end point)** (training_sheet; TS-SP-BUDGET). When (TESP, % of rated > 100 and Return duct static, % of rated TESP <= 20 and Supply duct static, % of rated TESP <= 20).
  Check: Inspect evaporator coil; Inspect blower wheel.
  Possible causes: Plugged evaporator coil.
- **Split more than 3 F above target** (secondary; B3). When Split vs target > 3.
  Check: Measure static pressure and airflow; Check filter, blower speed setting and coil face.
  Possible causes: Low indoor airflow.
- **Split more than 3 F below target** (secondary; B3). When Split vs target < -3.
  Check: Check refrigerant circuit readings (charge, metering, compressor); Check for excess airflow or duct leakage pulling in unconditioned air.
  Possible causes: Low capacity from a refrigerant-side fault; Excess airflow.
- **No Title 24 target at this return DB / WB** (secondary; P2-O2-O2-001). When ((Return air dry bulb >= 70 and Return air dry bulb <= 84 and Return air wet bulb >= 50 and Return air wet bulb <= 76) and Target split, Title 24 table is empty and Target split, manufacturer (optional, overrides the table) is empty).
  Check: Re-measure return DB and WB (calibrated, at the return plenum); If there is still no value, check airflow by measurement instead.
  Possible causes: Measurement error.
  Note: Title 24 2008 RA3.2.2.7: a dash in Table RA3.2-3 means the measurements are likely in error.
- **Outside the Title 24 split test conditions** (secondary; P2-O2-O2-003). When (Outdoor air temperature < 55 or (Outdoor air temperature < 65 and Return air dry bulb <= 70)).
  Check: Title 24 split test needs outdoor air 55 F or higher, and return DB above 70 F when outdoor is 55-65 F; Use a manufacturer method or measure airflow instead.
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
- **Outdoor temperature below charging minimum** (verified; B1). When Outdoor air temperature < 60.
  Check: Do not make final charge adjustments by subcooling below the manufacturer's minimum ambient; Use the manufacturer's low-ambient or weigh-in method.
  Note: Trane A4AC5: subcooling method above 55 F; Goodman IO-258R: 60 F or higher for final charge adjustment.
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

- **Never megger or start a compressor under vacuum**: Copeland: never hipot / megger or start a compressor while the system is under vacuum. *[secondary; A7-compressor]*
- **Crankcase heater time before start**: Copeland 7-15 ton ZR/ZP KC: heater energized at least 12 h before starting and during off cycles. Trane Foundation RTU: at least 8 h. Other makers: see the IOM. *[verified; A10]*
- **Copeland ZP20K5-ZP31K5 three-phase windings differ by design** (Copeland ZP20K5*, ZP21K5*, ZP24K5*, ZP25K5*, ZP26K5*, ZP29K5*, ZP31K5*): These three-phase motors can read up to 30% different leg to leg, so a resistance or some current imbalance is not by itself a fault. *[verified; A8, A4]*
- **A2L refrigerant (R-454B, R-32) service precautions** (when asset refrigerant is one of R-454B, R-32): Use A2L-rated recovery machine, vacuum pump and leak detector; service ports and piping are marked red. Trane's summary of UL 60335-2-40: ducted systems with more than 3.91 lb of A2L charge need refrigerant detection sensors, and units with detection lock out parts of the unit on a leak. A field test procedure for the mitigation board was not found; use the unit IOM. *[secondary; D14]*

## Asset (nameplate) fields used

| Key | Label | Unit |
|---|---|---|
| nameplate_volts_min | Minimum operating voltage (from tag; else rated -10%) | V |
| nameplate_volts_max | Maximum operating voltage (from tag; else upper rating +10%) | V |
| phase | Phase |  |
| mocp | Max overcurrent protection (MOCP / max fuse) | A |
| indoor_volts_min | Indoor unit minimum operating voltage (from tag; else rated -10%) | V |
| indoor_volts_max | Indoor unit maximum operating voltage (from tag; else upper rating +10%) | V |
| indoor_phase | Indoor unit phase |  |
| indoor_mocp | Indoor unit MOCP / max fuse | A |
| transformer_va | Control transformer rating | VA |
| rated_tesp | Rated / design external static pressure | in. w.c. |
| nominal_tons | Nominal cooling capacity | tons |
| system_type | System type |  |
| metering_device | Metering device |  |
| refrigerant | Refrigerant |  |
| compressor_model | Compressor model |  |
| compressor_rla | Compressor RLA | A |
| crankcase_heater_w | Crankcase heater rating | W |
| cfm_fla | Outdoor fan FLA | A |
| blw_fla | Indoor blower FLA | A |
| aux_heat_kw | Electric / auxiliary heat | kW |
| circuit_count | Number of refrigerant circuits |  |
| compressor_count | Number of compressors |  |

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
- **B12c** (verified): Draw-through (negative pressure) drain pan trap sizing. CAH-SVX01A-EN installation manual, Drain Pan Trapping (p. 29), Trane. <https://auto.manualsonline.com/manuals/mfg/trane/cahsvx01aen.html?p=29>
- **B13** (verified): Psychrometric equations and standard atmosphere vs altitude (ASHRAE Fundamentals). 2001 ASHRAE Fundamentals Handbook (SI), Chapter 6 Psychrometrics (course handout copy), ASHRAE (hosted by Univ. of Texas, ARE 383 handouts). <http://caee.webhost.utexas.edu/prof/Novoselac/classes/ARE383/Handouts/F01_06SI.pdf>
- **B1b** (verified): Refrigerant charge verification tolerances (California Title 24, Reference Appendix RA3.2). RA3.2 Field Verification and Diagnostic Testing of Refrigerant Charge for Air Conditioners and Heat Pumps (2013 Reference Appendices), California Energy Commission via Energy Code Ace. <https://energycodeace.com/site/custom/public/reference-ace-2013/Documents/ra32fieldverificationanddiagnostictestingofrefrigerantchargefora.htm>
- **B2** (conflicting): Cross-check of Emerson diagnostic table (form 2018ECT-3) against other diagnostic charts. A/C-Heat Pump System Troubleshooting Guide for the Testo 550, TruTech Tools. <https://trutechtools.com/content/assets/blog/images/ttt-testo-550-troubleshooting-guide1.pdf>
- **B3** (secondary): Evaporator air temperature split (return DB - supply DB) and dependence on return humidity. Temperature Split (procedure adapted from Carrier and CheckMe!, Title 24), Proctor Engineering Group. <https://www.proctoreng.com/dnld/Temp_airflow.pdf>
- **B4** (secondary): Cooling airflow per ton; heat pump heating airflow. 400 CFM Per Ton, Or Is It? (Feb 4, 2021), ACCA HVAC Blog (Matt Akins, ACCA). <https://hvac-blog.acca.org/400-cfm-per-ton-or-is-it/>
- **B5** (secondary): Total external static pressure (TESP), test ports, static budget 20/40/40, 140% rule, flowchart thresholds. Don't Exceed Your Static Pressure Budgets Part 2 (Sept 1, 2007), Contracting Business (Rob 'Doc' Falke, National Comfort Institute). <https://www.contractingbusiness.com/archive/article/20861954/dont-exceed-your-static-pressure-budgets-part-2>
- **B6** (verified): Filter pressure drop (clean) and change-out at final resistance. PerfectPleat HC M8 product sheet (AFP-1-210), AAF Flanders (American Air Filter). <https://residential.aafintl.com/-/media/files/aaf/commercial-and-industrial/us-products/pleated-filters/perfectpleat-hc-m8/perfectpleat-hc-m8_prod_mark_sht_afp-1-210.pdf>
- **B7** (secondary): Condenser split (condensing temperature minus outdoor ambient) by efficiency. The Professor: Condensing Temperatures and Condensing Splits (July 2, 2012), ACHR News (John Tomczyk). <https://www.achrnews.com/articles/120345-the-professor--condensing-temperatures-and-condensing-splits>
- **B8** (verified): Compressor discharge line temperature limit. Compressor Overheating, Application Engineering Bulletin AE17-1260 R2 (August 2024), Copeland (formerly Emerson Climate Technologies). <https://apps.copeland.com/Publications/AEB/ae17-1260_r2.pdf>
- **B9** (verified): Heat pump demand defrost: initiation, termination, forced test; heating temperature rise. Heat Pump Defrost Controls (Pub. No. 34-4101-07, 2002), American Standard Inc. (Trane). <https://support.trane.com/hc/en-us/article_attachments/4423636411405>
- **D10** (secondary): Compressor protection: discharge temperature, return gas superheat, oil level, net oil pressure, crankcase heater. Refrigeration Manual Part 5: Installation and Service, Emerson Climate Technologies (Copeland). <https://climate.emerson.com/documents/installation-service-en-ca-6653624.pdf>
- **D14** (secondary): A2L refrigerants (R-454B, R-32): technician service precautions. Getting Ready for A2L Refrigerants, REFR-SLB007-EN (04/11/2025), Trane. <https://elibrary.tranetechnologies.com/public/commercial-hvac/Literature/Sales/REFR-SLB007-EN_04112025.pdf>
- **D9** (verified): TXV superheat settings by temperature range (Sporlan). Bulletin 10-9, Thermostatic Expansion Valves: Theory of Operation, Application, and Selection (March 2011), Parker Sporlan. <https://www.parker.com/content/dam/Parker-com/Literature/Sporlan/Sporlan-pdf-files/Sporlan-pdf-010/10-9.pdf>
- **P2-O1-O1-202** (verified): Copeland: Restricted liquid line: subcooling normal to high (Goodman). Goodman service manual RT6100004R13 (Servicing section S-109 to S-114), Goodman Manufacturing. <https://www.manualsdir.com/manuals/108282/goodman-mfg-rt6100004r13.html?page=56>
- **P2-O1-O1-203** (verified): Copeland: TXV underfeeding (restriction or low condensing pressure): superheat too high, suction low (Sporlan). Thermostatic Expansion Valves: Installation, Field Service, and Assembly, Parker Hannifin (Sporlan / RACE). <https://InspectAPedia.com/aircond/Parker-Sporlan-TEV-IO-Manual.pdf>
- **P2-O1-O1-204** (verified): Copeland: Low evaporator load / airflow on TXV systems (Sporlan). Thermostatic Expansion Valves: Installation, Field Service, and Assembly, Parker Hannifin (Sporlan / RACE). <https://InspectAPedia.com/aircond/Parker-Sporlan-TEV-IO-Manual.pdf>
- **P2-O1-O1-206** (verified): Copeland: Carrier 48TC cooling troubleshooting: pressure directions for the four disputed faults. Service and Maintenance Instructions, 48TC*04-16 Nominal 3 to 15 Tons with Puron (R-410A), Carrier. <https://www.shareddocs.com/hvac/docs/1009/Public/0F/48TC-4-16-01SM.pdf>
- **P2-O1-O1-207** (verified): Copeland: Low charge: higher superheat, lower subcooling (Danfoss). Thermostatic Expansion Valve Troubleshooting (technical article), Danfoss. <https://assets.danfoss.com/documents/90976/AC307572949567en-010101.pdf>
- **P2-O1-O1-210** (conflicting): Copeland: RESOLUTION: Emerson 2018ECT-3 diagnostic table vs TruTech/Tomczyk (four rows). Emerson diagnostic arrow table and Trouble Shooting System Checklist (training handout), Emerson (Climate Technologies, now Copeland). <file: field-app-handoff/reference/emerson-2018ECT-3-diagnostic-table.jpg; ...-troubleshooting-checklist.jpg>
- **P2-O1-O1-310** (unverified): General: RESOLUTION: TESP 140% rule vs NCI 100%; flowchart thresholds. Ideal Static Pressure Budget (training sheet with flowchart), unknown (class handout). <file: field-app-handoff/reference/static-pressure-budget-sheet.jpg>
- **P2-O2-O2-001** (secondary): California Energy Commission: Target Temperature Split (Return DB - Supply DB) lookup by return DB and return WB. 2008 Building Energy Efficiency Standards, Reference Appendices (Residential Appendix RA3, Residential Field Verification and Diagnostic Test Protocols), California Energy Commission. <https://ia800603.us.archive.org/24/items/manualzz-id-1150502/1150502.pdf>
- **P2-O2-O2-002** (secondary): California Energy Commission: Temperature split method: actual split (return DB - supply DB) minus target split from Table RA3.2-3; pass if within +/-3 F (installer) or +/-4 F (HERS rater). 2008 Building Energy Efficiency Standards, Reference Appendices (Residential Appendix RA3, Residential Field Verification and Diagnostic Test Protocols), California Energy Commission. <https://ia800603.us.archive.org/24/items/manualzz-id-1150502/1150502.pdf>
- **P2-O2-O2-003** (secondary): California Energy Commission: Charge/split test conditions: outdoor air 55 F or higher; if outdoor 55-65 F keep return DB above 70 F; supply DB at supply plenum access hole, return DB and WB at return plenum access hole after 15 min. 2008 Building Energy Efficiency Standards, Reference Appendices (Residential Appendix RA3, Residential Field Verification and Diagnostic Test Protocols), California Energy Commission. <https://ia800603.us.archive.org/24/items/manualzz-id-1150502/1150502.pdf>
- **P2-O2-O2-010** (verified): Carrier: Infinity HP heating airflow selections: Comfort (default, varies), EFF325 = nominal 325 CFM/ton, EFF350 = nominal 350 CFM/ton, Max = fixed 400 CFM/ton. Infinity System Control Installation Instructions, Carrier. <https://www.shareddocs.com/hvac/docs/1009/Public/03/SYSTXCCITC-01SI.pdf>
- **P2-O2-O2-011** (verified): Carrier: FE4 fan coil nominal airflow 350 CFM/ton of nominal cooling capacity (adjusted by the User Interface). FE4: Installation Instructions (Communicating Fan Coil, Puron), Carrier. <https://www.shareddocs.com/hvac/docs/1009/Public/0E/IM-FE4-02.pdf>
- **P2-O2-O2-015** (secondary): Goodman: Non-communicating indoor airflow = tonnage selection x 400 CFM; heat pump heating airflow trim -10% to +10% (default 0%); low-stage HP heat 70% of high stage (default). Air Handlers Installation & Operating Instructions (AVPTC**14), Goodman Manufacturing. <https://documents.alpinehomeair.com/product/Goodman%20AVPTC%20ComfortBridge%20Air%20Handler%20Installation%20and%20Operation%20Manual.pdf>
- **P2-O2-O2-017** (verified): Trane: 5TEM4: heat pump heating uses the same high-stage speed tap as cooling; first-stage airflow ~75% of full stage; check airflow and temperature drop across the coil at setup. Convertible Air Handlers - Installation, Operation, and Maintenance (5TEM4), Trane. <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation%20Operation%20and%20Maintenance/AHR-SVX003B-EN_11052025.pdf>
- **P2-O2-O2-018** (verified): Daikin: Indoor airflow ~400 CFM/ton (350-425 by application); never below 350 CFM/ton. Installation Instructions, DP14C/DP14H 14 SEER 'M' Series R-410A Self-Contained Package Air Conditioners and Heat Pump Units, Daikin Comfort Technologies. <https://daikincomfort.com/docs/default-source/dp14hm/im-iod-3007d.pdf>
- **P2-O2-O2-091** (unverified): General: RESOLUTION: Heat pump heating-mode airflow per ton.
- **TS-EMERSON-CHECKLIST** (training_sheet): Emerson form 2018ECT-3 troubleshooting checklist layout (training copy). Emerson Climate Technologies form 2018ECT-3, troubleshooting checklist (training copy, photo), Emerson Climate Technologies (now Copeland), via UA training.
- **TS-EMERSON-TABLE** (training_sheet): Emerson form 2018ECT-3 system diagnostic table (training copy). Emerson Climate Technologies form 2018ECT-3, diagnostic table (training copy, photo), Emerson Climate Technologies (now Copeland), via UA training.
- **TS-SP-BUDGET** (training_sheet): Static pressure budget and diagnostic flowchart (UA training sheet). Static pressure budget sheet (photo), UA HVACR training material.
- **TS-SP-DIAGRAM** (training_sheet): Static pressure measurement points (UA training diagram). Static pressure measurement diagram (photo), UA HVACR training material.
