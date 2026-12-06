# Water-cooled chiller

Water-cooled scroll, screw or centrifugal chiller with cooling tower. Readings follow the York YK log sheet fields (which publish no ranges); approach targets use Trane's published screw-chiller values as examples.

Template `chiller-water-cooled` v1.0.0 · equipment types: chiller_water_cooled · generated from `chiller-water-cooled.json` (the JSON is the source of truth).

**Status:** Normal values by status: verified 29, secondary 8, practice 14, unverified 4. Hints by status: verified 5, practice 1. 'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; 'training_sheet' = Jake's training material; 'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a warning and never raise an alert above 'watch'. Manufacturer-specific limits are examples only: the nameplate / IOM value governs.

## Modes

| Mode | Sections shown |
|---|---|
| Troubleshooting | Job and conditions, Incoming power (at unit disconnect), Low voltage / control power, Chilled water (evaporator water side), Condenser water side, Refrigerant circuit, Compressors, Purge (low-pressure centrifugal), Cooling tower, Chilled water pump, Condenser water pump, Tower fan, Log, leak and maintenance records, Troubleshooting steps, Findings and close-out |
| Comprehensive | Job and conditions, Incoming power (at unit disconnect), Low voltage / control power, Chilled water (evaporator water side), Condenser water side, Refrigerant circuit, Compressors, Purge (low-pressure centrifugal), Cooling tower, Chilled water pump, Condenser water pump, Tower fan, Log, leak and maintenance records, Troubleshooting steps, Findings and close-out |
| Operational | Job and conditions, Incoming power (at unit disconnect), Low voltage / control power, Chilled water (evaporator water side), Condenser water side, Refrigerant circuit, Compressors, Purge (low-pressure centrifugal), Chilled water pump, Condenser water pump, Tower fan, Findings and close-out |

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

## Chilled water (evaporator water side)

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Chilled water entering (return) | F | TCO |  |  |  |
| Chilled water leaving (supply) | F | TCO |  |  |  |
| Leaving chilled water set point | F | TCO |  |  |  |
| Evaporator water delta T *(calc: difference(chw_ewt, chw_lwt))* | F | TCO | AHRI 550/590 rating point: 54 F in / 44 F out (10 F). Site design is on the equipment schedule; ratings are not site conditions. | D1 | verified |
| Evaporator water pressure in | psig | CT |  |  |  |
| Evaporator water pressure out | psig | CT |  |  |  |
| Evaporator water pressure drop *(calc: difference(chw_p_in, chw_p_out))* | psi | CT | Compare with the design pressure drop; the manufacturer's pressure-drop curve converts it to flow. |  | practice |
| Chilled water flow (meter or from pressure drop) | gpm | CT |  |  |  |
| Chilled water flow switch / proving tested *(pass/fail)* |  | C |  |  |  |
| Glycol in chilled water loop | % | C | Glycol changes expected approach (the Trane 1-2 F figure is for no glycol). Concentration targets not verified. | D2 | unverified |

## Condenser water side

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Condenser water entering (from tower) | F | TCO |  |  |  |
| Condenser water leaving (to tower) | F | TCO |  |  |  |
| Condenser water delta T *(calc: difference(cw_lwt, cw_ewt))* | F | TCO | AHRI 550/590 rating point: 85.00 F in / 94.30 F out; site design per schedule. | D1 | verified |
| Condenser water pressure in | psig | CT |  |  |  |
| Condenser water pressure out | psig | CT |  |  |  |
| Condenser water pressure drop *(calc: difference(cw_p_in, cw_p_out))* | psi | CT | Compare with design; converts to flow on the manufacturer's curve. |  | practice |
| Condenser water flow | gpm | CT |  |  |  |
| Condenser water flow switch tested *(pass/fail)* |  | C |  |  |  |
| Last eddy current test / tube inspection |  | C | York YK maintenance page: eddy current testing and tube inspection every 2 to 5 years. | D4 | verified |
| Condenser tubes last cleaned |  | C |  |  |  |

## Refrigerant circuit

Modes: Troubleshooting, Comprehensive, Operational · Repeats per circuit (group `circuit`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Evaporator / suction pressure | psig | TCO | How: Low-pressure machines run below atmosphere: enter negative psig (1 in. Hg vacuum = 0.491 psi). The app converts with the site barometric pressure. |  |  |
| Saturated evaporator temperature *(calc: sat_temp(chc_suct_psig, dew, asset:refrigerant, setting:site_elevation_ft))* | F | TCO |  |  |  |
| Evaporator approach (leaving CHW - saturated evaporator) *(calc: difference(chw_lwt, chc_sst))* | F | TCO | Manufacturer- and model-specific. Trane water-cooled screw (RTHA/RTHB/RTHD/RTWA/RTWD, no glycol): 1-2 F expected; above 5 F warrants tube cleaning. Rising approach means worse heat transfer: check water flow at design first. Soft flag above 5 F. Examples: Trane water-cooled screw, no glycol: 1-2 F. | D2 | verified |
| Condenser / discharge pressure | psig | TCO |  |  |  |
| Saturated condensing temperature *(calc: sat_temp(chc_disch_psig, bubble, asset:refrigerant, setting:site_elevation_ft))* | F | TCO | How: Bubble point; the same as dew for single-component refrigerants (R-134a, R-123, R-1233zd). |  |  |
| Condenser approach (saturated condensing - leaving CW) *(calc: difference(chc_sct, cw_lwt))* | F | TCO | Trane water-cooled screw (no glycol): 1-2 F expected; above 5 F warrants tube cleaning. A link between high condenser approach and non-condensables was not verified. Soft flag above 5 F. Examples: Trane water-cooled screw: 1-2 F. | D2 | verified |
| Compressor discharge temperature | F | CT | Logged on the York YK sheet; no normal range is printed there. Use the compressor service manual. | D4 | verified |
| Liquid / subcooler leaving temperature | F | CT |  |  |  |
| Subcooling *(calc: subcooling(chc_disch_psig, chc_liq_temp, asset:refrigerant, setting:site_elevation_ft))* | F | CT | Manufacturer-specific; compare with the start-up log. |  | practice |
| Refrigerant level / sight glass |  | CT | How: York logs 'refrigerant level' on the condenser. |  |  |
| Expansion valve / orifice position |  | CT |  |  |  |

## Compressors

Modes: Troubleshooting, Comprehensive, Operational · Repeats per compressor (group `compressor`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Compressor RLA (nameplate) | A | TCO | Rated load amps: a rating, not the expected running current. |  | practice |
| Motor amps L1 | A | TCO |  |  |  |
| Motor amps L2 | A | TC |  |  |  |
| Motor amps L3 | A | TC |  |  |  |
| Motor amps, % of RLA *(calc: ratio_pct(chcp_a_l1, chcp_rla))* | % | TCO | At or below RLA. |  | practice |
| Current imbalance *(calc: imbalance_pct(chcp_a_l1, chcp_a_l2, chcp_a_l3))* | % | TC | Use the chiller maker's limit. NEMA-based sources: current imbalance typically runs 6-10x the voltage imbalance. | A4 | verified |
| Capacity: PRV / slide valve / stages (%) |  | TCO | How: York logs PRV % open. |  |  |
| Oil level |  | CT | Logged on the York YK sheet against the sight-glass marks; no range printed. | D4 | verified |
| Oil pressure / net oil differential | psi | CT | Logged on the York YK sheet; the normal range is in the compressor service manual (not on the sheet). | D4 | verified |
| Oil temperature | F | CT | Logged on the York YK sheet; no range printed. | D4 | verified |
| Run hours | h | C |  |  |  |
| Starts |  | C |  |  |  |
| Motor insulation resistance to ground | Mohm | CT | Use the chiller / motor maker's minimum. Refrigerant-cooled hermetic motors legitimately read lower than air-cooled motors (Copeland hermetic scroll: as low as 0.5 Mohm acceptable); IEEE 43 values do not fit them. Trend readings. **Safety:** Copeland: never megger a hermetic compressor while the system is under vacuum (evacuated). Follow the chiller maker's motor insulation procedure and any starter / VFD isolation steps. | A7-compressor, A7-IEEE43 | secondary |
| Starter / contactor / VFD condition and terminations *(pass/fail)* |  | C | ASHRAE 180-2008 Addendum a: motor contactor, control box and terminations annually. | D6 | secondary |
| Compressor alarms / safeties tripped |  | TC |  |  |  |

## Purge (low-pressure centrifugal)

Modes: Troubleshooting, Comprehensive, Operational · Shown if asset chiller type = centrifugal_lp

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Purge pump-out, last 24 h | min | TCO | Trane EarthWise purge (R-123 CenTraVac): baseline about 7 min/day varies by machine, so set a site baseline over a week or more; Daily Pumpout Limit adjustable 1-50 min, default 10. Exceeding it means air infiltration: leak check. Soft flag above 10 min. | D5 | verified |
| Purge 7-day average daily pump-out | min | CT |  |  |  |
| Site baseline daily pump-out | min | C |  |  |  |
| Purge moisture indicator *(Dry / Wet / caution)* |  | CT | Persistent wet indicator or frequent filter-drier changes point to air or water (tube) leaks (Trane). | D5 | verified |
| Purge diagnostics |  | TC |  |  |  |

## Cooling tower

Modes: Comprehensive, Troubleshooting

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Outdoor wet bulb | F | CT |  |  |  |
| Tower range (water in - water out) *(calc: difference(cw_lwt, cw_ewt))* | F | CT | Range = entering (hot) water minus leaving (cold) water (BAC). Nominal tower ton: 3 gpm from 95 to 85 F at 78 F wet bulb. | D3 | verified |
| Tower approach (cold water - wet bulb) *(calc: difference(cw_ewt, ct_oa_wb))* | F | CT | Approach = leaving water minus entering wet bulb (BAC). Marley: approaches under 5 F are not customarily guaranteed. Compare with the tower's design approach. | D3 | verified |
| Fill, louvers and drift eliminators clean *(pass/fail)* |  | C |  |  |  |
| Distribution nozzles / basin even *(pass/fail)* |  | C |  |  |  |
| Sump and strainer clean; makeup valve works *(pass/fail)* |  | C | ASHRAE 180-2008 Addendum a: sump and strainer quarterly; fill, nozzles, fan blades and motors annually. | D6 | secondary |
| Blowdown (bleed) valve / conductivity controller works *(pass/fail)* |  | C | Bleed = evaporation / (cycles - 1). Conductivity-controlled blowdown holds closer to set point than timed (BAC). ASHRAE 180: blowdown valve and chemical injector quarterly. | D3, D6 | verified |
| Tower water conductivity | uS/cm | C | Water-quality limits are in the tower O&M and the water treater's program; not verified here. | D3 | unverified |
| Water treatment program current *(pass/fail)* |  | C | ASHRAE 180-2008 Addendum a: chemical testing monthly on open systems. | D6 | secondary |

## Chilled water pump

Modes: Troubleshooting, Comprehensive, Operational · Repeats per chw pump (group `chw_pump`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Chilled water pump: motor phase *(Single phase / Three phase)* |  | CT |  |  |  |
| Chilled water pump: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Chilled water pump FLA (nameplate) | A | TCO |  |  |  |
| Chilled water pump amps L1 | A | TCO |  |  |  |
| Chilled water pump amps L2 — shown if Chilled water pump: motor phase = 3 | A | TC |  |  |  |
| Chilled water pump amps L3 — shown if Chilled water pump: motor phase = 3 | A | TC |  |  |  |
| Chilled water pump amps, % of FLA *(calc: ratio_pct(chwp_a_l1, chwp_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Chilled water pump capacitor rating — shown if Chilled water pump: motor type = psc | uF | TC |  |  |  |
| Chilled water pump capacitor tolerance (label) — shown if Chilled water pump: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Chilled water pump capacitor measured — shown if Chilled water pump: motor type = psc | uF | TC |  |  |  |
| Chilled water pump capacitor deviation *(calc: deviation_pct(chwp_cap_meas, chwp_cap_rated))* — shown if Chilled water pump: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Chilled water pump: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Chilled water pump: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Chilled water pump: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Condenser water pump

Modes: Troubleshooting, Comprehensive, Operational · Repeats per cw pump (group `cw_pump`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Condenser water pump: motor phase *(Single phase / Three phase)* |  | CT |  |  |  |
| Condenser water pump: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Condenser water pump FLA (nameplate) | A | TCO |  |  |  |
| Condenser water pump amps L1 | A | TCO |  |  |  |
| Condenser water pump amps L2 — shown if Condenser water pump: motor phase = 3 | A | TC |  |  |  |
| Condenser water pump amps L3 — shown if Condenser water pump: motor phase = 3 | A | TC |  |  |  |
| Condenser water pump amps, % of FLA *(calc: ratio_pct(cwp_a_l1, cwp_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Condenser water pump capacitor rating — shown if Condenser water pump: motor type = psc | uF | TC |  |  |  |
| Condenser water pump capacitor tolerance (label) — shown if Condenser water pump: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Condenser water pump capacitor measured — shown if Condenser water pump: motor type = psc | uF | TC |  |  |  |
| Condenser water pump capacitor deviation *(calc: deviation_pct(cwp_cap_meas, cwp_cap_rated))* — shown if Condenser water pump: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Condenser water pump: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Condenser water pump: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Condenser water pump: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Tower fan

Modes: Troubleshooting, Comprehensive, Operational · Repeats per tower fan (group `tower_fan`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Tower fan: motor phase *(Single phase / Three phase)* |  | CT |  |  |  |
| Tower fan: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Tower fan FLA (nameplate) | A | TCO |  |  |  |
| Tower fan amps L1 | A | TCO |  |  |  |
| Tower fan amps L2 — shown if Tower fan: motor phase = 3 | A | TC |  |  |  |
| Tower fan amps L3 — shown if Tower fan: motor phase = 3 | A | TC |  |  |  |
| Tower fan amps, % of FLA *(calc: ratio_pct(tfm_a_l1, tfm_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Tower fan capacitor rating — shown if Tower fan: motor type = psc | uF | TC |  |  |  |
| Tower fan capacitor tolerance (label) — shown if Tower fan: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Tower fan capacitor measured — shown if Tower fan: motor type = psc | uF | TC |  |  |  |
| Tower fan capacitor deviation *(calc: deviation_pct(tfm_cap_meas, tfm_cap_rated))* — shown if Tower fan: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Tower fan: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Tower fan: drive *(Direct / Belt)* |  | CT |  |  |  |
| Tower fan: belt span length — shown if Tower fan: drive = belt | in | C |  |  |  |
| Tower fan: target deflection (span / 64) *(calc: scale(tfm_belt_span, 0.015625))* — shown if Tower fan: drive = belt | in | C | Gates: 1/64 in. deflection per inch of span, at the belt maker's deflection force for that belt (new belts need more tension). | B12a | verified |
| Tower fan: belt condition, tension and sheave alignment *(pass/fail)* — shown if Tower fan: drive = belt |  | C | Gates alignment limit 0.5 degree for V-belts (about 8.7 thousandths per inch), 0.25 degree for synchronous belts. | B12a | verified |
| Tower fan: belt size / quantity — shown if Tower fan: drive = belt |  | C |  |  |  |
| Tower fan: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Tower fan: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Log, leak and maintenance records

Modes: Comprehensive, Troubleshooting

EPA leak-repair thresholds: comfort cooling 10%, commercial refrigeration 20%, industrial process 30% annual leak rate; repair within 30 days.

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Full charge (for leak-rate rules) | lb | C |  |  |  |
| Last leak inspection |  | C | AIM Act 40 CFR 84.106 (15 lb+ HFC): commercial and industrial process refrigeration 500 lb+ quarterly, 15 to under 500 lb annually; comfort cooling annually. Section 608 (50 lb+ ODS) has its own rules. | D13 | verified |
| Refrigerant added this visit | lb | TC |  |  |  |
| Leak found (location) / repaired |  | TC |  |  |  |
| Last oil analysis |  | C | York lists oil, refrigerant and vibration analysis but their frequency was not readable; the ASHRAE 180 addendum read has no oil-analysis task. | D6 | secondary |
| Last vibration analysis |  | C |  |  |  |
| Safeties and controls checked (per manufacturer) *(pass/fail)* |  | C | ASHRAE 180-2008 Addendum a: check controls semiannually; refrigerant pressures/temperatures, heat-exchanger fouling, flow and leaks, oil level/pressure, VFD and bearings annually. | D6 | secondary |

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
- **Evaporator approach above 5 F** (verified; D2). When Evaporator approach (leaving CHW - saturated evaporator) > 5.
  Check: Confirm chilled water flow is at design (pressure drop vs design); Then plan tube cleaning / inspection; Check refrigerant level / charge per the manufacturer.
  Possible causes: Low chilled water flow; Fouled evaporator tubes; Low refrigerant charge (not verified as tied to approach).
  Note: Threshold from Trane's water-cooled screw note; other models differ.
- **Condenser approach above 5 F** (verified; D2). When Condenser approach (saturated condensing - leaving CW) > 5.
  Check: Confirm condenser water flow is at design; Plan tube cleaning / inspection; check water treatment; Check for non-condensables per the manufacturer (link to approach not verified).
  Possible causes: Fouled condenser tubes; Low condenser water flow; Non-condensables.
- **Purge pump-out above limit** (verified; D5). When (Purge pump-out, last 24 h is above its normal value or Purge moisture indicator = wet).
  Check: Leak check the low-pressure side and repair; If the moisture indicator stays wet, check for a tube leak.
  Possible causes: Air infiltration (leak); Water tube leak.
  Note: Trane-specific defaults; other purge units differ.

## Known issues and manufacturer notes

- **Low-pressure machines: purge run time is the leak indicator** (Trane): Trane EarthWise purge: Daily Pumpout Limit default 10 min (adjustable 1-50); baseline about 7 min/day varies by machine. R-123 carbon tank counts as saturated after 500 min of pump-out. *[verified; D5]*
- **York YK log sheet has no normal ranges** (York): York's log sheet (Form 160.54-MR1) lists the readings but no normal ranges; York points to the unit service manuals, which were not found publicly. *[verified; D4]*

## Asset (nameplate) fields used

| Key | Label | Unit |
|---|---|---|
| nameplate_volts_min | Minimum operating voltage (from tag; else rated -10%) | V |
| nameplate_volts_max | Maximum operating voltage (from tag; else upper rating +10%) | V |
| phase | Phase |  |
| mocp | Max overcurrent protection (MOCP / max fuse) | A |
| transformer_va | Control transformer rating | VA |
| refrigerant | Refrigerant |  |
| compressor_rla | Compressor RLA | A |
| chwp_fla | Chilled water pump FLA | A |
| cwp_fla | Condenser water pump FLA | A |
| tfm_fla | Tower fan FLA | A |
| chiller_type | Chiller type |  |
| circuit_count | Number of refrigerant circuits |  |
| compressor_count | Number of compressors |  |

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
- **A7-IEEE43** (secondary): Motor insulation resistance minimums per IEEE 43. IR Test Voltages and IEEE 43 Minimums (NETA ETT Level II study guide), Open Exam Prep. <https://open-exam-prep.com/study-guides/neta-ett-level-ii/insulation-resistance-testing/ir-test-voltages-ieee-43-minimums>
- **A7-compressor** (secondary): Hermetic compressor megohm guidance. Scroll Compressor Pump Down, Megohm Test & Fusite Terminals (Oct 2, 2023), HVAC School (Bryan Orr). <https://hvacrschool.com/scroll-compressor-pump-down-megohm-test-fusite-plugs/>
- **A9** (unverified): Contactor inspection: voltage drop across closed contacts, pitting criteria, coil voltage.
- **B12a** (verified): V-belt tension and sheave alignment (Gates). EZ Align Green Precision Laser Alignment Operating Instructions, Gates Corporation. <https://www.gates.com/content/dam/documents-library/operating-manuals/ez-align-green-74203000-operating-instructions.pdf>
- **D1** (verified): AHRI 550/590 (I-P) standard rating conditions, water-cooled and air-cooled chillers. ANSI/AHRI Standard 550/590 (I-P)-2023, editorial update, AHRI. <https://www.ahrinet.org/system/files/2024-09/ANSI%20AHRI%20Standard%20550%20590-2023%20%28I-P%29%20editorial%20update.pdf>
- **D13** (verified): EPA refrigerant leak repair: Section 608 (ODS) and AIM Act ER&R (HFC) as of late 2026. eCFR 40 CFR 82.157 Appliance maintenance and leak repair, eCFR / National Archives. <https://www.ecfr.gov/current/title-40/chapter-I/subchapter-C/part-82/subpart-F/section-82.157>
- **D2** (verified): Chiller evaporator and condenser approach: definitions, typical values, what rising approach means. Expected Approach Temperatures (DOC-84842), Trane Support. <https://support.trane.com/hc/en-us/articles/25980848706061-Expected-Approach-Temperatures>
- **D3** (verified): Cooling tower range, approach, nominal ton, water treatment basics. Notes for Products (footnotes), Baltimore Aircoil Company. <https://baltimoreaircoil.com:443/footnotes>
- **D4** (verified): Chiller operating log parameters (York YK log sheet). YORK YK Centrifugal Liquid Chiller Log Sheet / Maintenance Requirements, Form 160.54-MR1 (125), Johnson Controls (YORK). <https://docs.johnsoncontrols.com/chillers/api/khub/documents/jqsRWrrtl9pg~CppmigsrA/content>
- **D5** (verified): Low-pressure chiller purge operation; what excessive pump-out means. EarthWise Purge IOM, PRGF-SVX001C-EN (Apr 11, 2026), Trane Technologies. <https://elibrary.tranetechnologies.com/public/commercial-hvac/Installation%20Operation%20and%20Maintenance/PRGF-SVX001C-EN_04112026.pdf>
- **D6** (secondary): ASHRAE 180 chiller and cooling tower maintenance task frequencies. ANSI/ASHRAE/ACCA Standard 180-2008, Addendum a (published), ASHRAE. <https://www.ashrae.org/File Library/Technical Resources/Standards and Guidelines/Standards Addenda/180_2008_a_Published.pdf>
