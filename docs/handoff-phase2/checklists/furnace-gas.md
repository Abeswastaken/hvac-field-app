# Gas furnace

Residential / light commercial gas furnace (80% or condensing). Coil fields in the static section stay empty when there is no cooling coil.

Template `furnace-gas` v1.1.0 · equipment types: furnace · generated from `furnace-gas.json` (the JSON is the source of truth).

**Status:** Normal values by status: verified 46, secondary 13, practice 10, unverified 4. Hints by status: verified 6, secondary 7, training_sheet 1, practice 4. 'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; 'training_sheet' = Jake's training material; 'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a warning and never raise an alert above 'watch'. Manufacturer-specific limits are examples only: the nameplate / IOM value governs.

## Modes

| Mode | Sections shown |
|---|---|
| Troubleshooting | Job and conditions, Power at furnace (service switch), Low voltage / control power, Gas heat and combustion, Static pressure and airflow, Blower, Filters, Troubleshooting steps, Findings and close-out |
| Comprehensive | Job and conditions, Power at furnace (service switch), Low voltage / control power, Gas heat and combustion, Static pressure and airflow, Blower, Filters, Troubleshooting steps, Findings and close-out |
| Operational | Job and conditions, Power at furnace (service switch), Low voltage / control power, Gas heat and combustion, Static pressure and airflow, Blower, Findings and close-out |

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

## Power at furnace (service switch)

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

## Gas heat and combustion

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Fuel *(Natural gas / LP / propane)* |  | TCO |  |  |  |
| Gas inlet pressure, static (no burners) | in. w.c. | TC | *If (asset gas inlet pressure, minimum (rating plate) is filled and asset gas inlet pressure, maximum (rating plate) is filled):* Within the rating-plate minimum/maximum inlet pressure. **Safety:** Isolate the gas valve from test pressures at or above 1/2 psig (Lennox); above 13 in. w.c. can damage the valve (Goodman). |  | practice |
| ″ |  |  | *If asset fuel = ng:* Natural gas: rating plate governs. Examples below. Examples: Goodman 80% furnaces (*M(H,S)8 etc.): NG 5.0-10.0 in. w.c.; Lennox EL180UHE: NG 4.5 minimum, 13.0 maximum; Trane staged-gas RTU: NG 4.5-14.0; Modine PDP/BDP unit heaters: NG 6-7, 14 max. | C1, C13 | verified |
| ″ |  |  | LP: rating plate governs. Examples below. Examples: Goodman 80% furnaces: LP 11.0-13.0; Trane staged-gas RTU: LP 11.0-14.0 (running min 10). | C1, C13 | verified |
| Gas inlet pressure, firing (all appliances on the line running) | in. w.c. | TCO | *If (asset gas inlet pressure, minimum (rating plate) is filled and asset gas inlet pressure, maximum (rating plate) is filled):* Within the rating-plate minimum/maximum inlet pressure. |  | practice |
| ″ |  |  | *If asset fuel = ng:* Natural gas: rating plate governs. Examples below. Examples: Goodman 80% furnaces (*M(H,S)8 etc.): NG 5.0-10.0 in. w.c.; Lennox EL180UHE: NG 4.5 minimum, 13.0 maximum; Trane staged-gas RTU: NG 4.5-14.0; Modine PDP/BDP unit heaters: NG 6-7, 14 max. | C1, C13 | verified |
| ″ |  |  | LP: rating plate governs. Examples below. Examples: Goodman 80% furnaces: LP 11.0-13.0; Trane staged-gas RTU: LP 11.0-14.0 (running min 10). | C1, C13 | verified |
| Manifold pressure, high fire / single stage | in. w.c. | TCO | *If asset manifold pressure, high fire / single stage (spec at this altitude) is filled:* Within 0.3 in. w.c. of the specified manifold pressure for this altitude (Goodman tolerance; other makers may differ). | C1 | verified |
| ″ |  |  | Set to the rating plate / altitude table. Examples at 0-2,000 ft: NG 3.5, LP 10.0 (Goodman, Lennox). Lennox EL180UHE NG 2.7-3.0 at 4,501-7,500 ft with pressure switch kit. Goodman warns against raising manifold pressure. Examples: Goodman / Lennox NG single-stage at 0-2,000 ft: 3.5; Goodman / Lennox LP: 10.0; Trane staged RTU NG: single 3.3; two-stage high 3.5 / low 1.8 (not field adjustable). | C1, C2 | verified |
| Manifold pressure, low fire | in. w.c. | TC | *If asset manifold pressure, low fire (spec at this altitude) is filled:* Within 0.3 in. w.c. of the specified low-fire pressure (Goodman tolerance). | C1 | verified |
| ″ |  |  | Rating plate / altitude table. Example: Goodman two-stage NG low 1.9, LP low 6.0. | C1 | verified |
| Altitude conversion / derate per manufacturer (orifices, pressure switch kit) *(pass/fail)* |  | C | Practice varies: Goodman 80% furnaces naturally derate (no kit for NG to 7,000 ft); Lennox EL180UHE lowers manifold pressure and needs a pressure switch kit above 4,500 ft; Rheem R97V/R98V 2% per 1,000 ft above 2,000 ft. How: Code rule as quoted by manufacturers: above 2,000 ft reduce input 4% per 1,000 ft above sea level (about 20% at 5,000 ft) unless the manufacturer says otherwise. | C2 | secondary |
| Return air temperature (heating) | F | TCO |  |  |  |
| Supply air temperature (heating) | F | TCO | How: After 10-15 minutes of operation; probe shielded from the heat exchanger's radiant heat. |  |  |
| Temperature rise *(calc: difference(gh_sa_temp, gh_ra_temp))* | F | TCO | Inside the rating-plate temperature rise range. Examples: Lennox EL180UHE 070: 40-70 F; Modine BDP unit heaters: 40-70 F. | C3 | verified |
| Ignition / flame control *(White-Rodgers 50E47 universal HSI / Honeywell/Resideo S8610U (intermittent pilot) / Lennox SureLight / Other (enter spec))* |  | TC |  |  |  |
| Flame signal | uA DC | TCO | *If asset ignition / flame control = wr_50e47:* White-Rodgers 50E47: 2 uA DC minimum to ensure detection. | C4 | verified |
| ″ |  |  | *If asset ignition / flame control = hon_s8610u:* Resideo S8610U: 1 uA DC steady minimum; 2 uA or more for reliable operation. | C4 | verified |
| ″ |  |  | *If asset ignition / flame control = lennox_surelight:* Lennox SureLight: normal 1.5 uA; low 0.5-1.4; drop-out 0.4. | C4 | verified |
| ″ |  |  | Control-specific; thresholds differ about 5x between controls. Use the board's spec. | C4 | verified |
| Igniter type *(Hot surface, silicon carbide / Hot surface, silicon nitride / Spark / DSI / Intermittent pilot)* |  | TC |  |  |  |
| Igniter cold resistance | ohm | TC | Part-number specific: use the value printed for this furnace or igniter part. Material does not predict it (Lennox nitride igniters read 39-70 ohm on current furnaces and 10.9-19.7 ohm on the 2004 G61MP; Goodman calls one part both carbide and nitride). The generic 'nitride 11-17 / carbide 40-90 ohm' charts are not manufacturer values. Examples: Lennox EL296UHE, EL296DF*, SL280UHNV, ML180*, EL180UHE: 39-70 ohm; Goodman p/n 0130F00008 (GM9S/GC9S/GR9S/GD9S and 80% models): 37-68 ohm; Goodman carbide mini p/n 20165703: 30-300 ohm; Lennox G61MP (2004 literature): 10.9-19.7 ohm. | C5 | verified |
| Pressure switch closes after inducer start | s | TC | Board-specific. Ecoer FG7SA: within 10 s; Lennox EL180UHE: within 2.5 min or 5-min Watchguard. If it does not close, do the manometer check below. | C7b | verified |
| Pressure switch closing point (switch label or trip-point chart) | in. w.c. | T | How: Enter as a positive number, from the switch label or the furnace's pressure switch trip-point chart for this model and altitude. |  |  |
| Inducer pressure at the switch (manometer) | in. w.c. | T | Goodman: if the switch stays open, compare this reading with the switch's closing point. Short of the rating = not enough draft to close the switch (venting, inducer, hose, drain); at or beyond it = switch defective. How: Goodman method: power off, remove the switch wires, connect the manometer in place of the switch hose; call for heat with the inducer running and check across the switch with an ohmmeter. Enter the reading (sign ignored). | C7b | verified |
| Sequence of operation correct *(pass/fail)* |  | TC | Sequence verified in Ecoer and Lennox IOMs; timings are board-specific. How: Call > inducer > pressure switch proves > prepurge > igniter warm-up > gas valve trial > flame proven > blower on delay; end of call > post-purge and blower off delay. Timings vary by board. | C11 | verified |
| Sequence stops at *(Inducer / Pressure switch / Igniter / Gas valve / Flame proving / Blower / Limit / rollout trip)* |  | T |  |  |  |
| Control board flash / fault code |  | TC |  |  |  |
| High limit and rollout switches closed / tested *(pass/fail)* |  | CT |  |  |  |
| Burner / venting type *(Atmospheric (natural draft) / Induced draft, non-condensing (80%) / Condensing / sealed combustion (90%+) / Power burner)* |  | C |  |  |  |
| O2 | % | CT | *If asset burner / venting type = atmospheric:* Testo typical, atmospheric: 7-9% (manufacturer specs take precedence). | C8 | verified |
| ″ |  |  | *If asset burner / venting type = induced:* Testo typical, induced draft 80%: 7.0-9.0%. | C8 | verified |
| ″ |  |  | *If asset burner / venting type = condensing:* Testo typical, sealed combustion 90+: 5.0-7.0%. Lochinvar Knight boiler (NG): 3.0-6.5%. | C8 | verified |
| ″ |  |  | *If asset burner / venting type = power:* Testo typical, gas power burner: 3.0-6.0%. | C8 | verified |
| ″ |  |  | Set burner / venting type for a typical range. | C8 | verified |
| CO2 | % | CT | *If asset burner / venting type = atmospheric:* Testo typical, atmospheric: 6.5-8.0%. | C8 | verified |
| ″ |  |  | *If asset burner / venting type = induced:* Testo typical, induced draft 80%: 6.5-8.0%. | C8 | verified |
| ″ |  |  | *If asset burner / venting type = condensing:* Testo typical, sealed combustion 90+: 7.0-8.5%. Lochinvar Knight boiler NG 8.0-10%, LP 9.0-11%. | C8 | verified |
| ″ |  |  | *If asset burner / venting type = power:* Testo typical, gas power burner: 8.5-11.0%. | C8 | verified |
| ″ |  |  | Set burner / venting type for a typical range. | C8 | verified |
| CO in flue, as measured (undiluted, steady state) | ppm | CT | Lennox EL180UHE: should not exceed 100 ppm; Testo typical under 100 ppm. BPI 2012 (as measured): 0-25 proceed; 26-100 recommend repair; above 100 requires clean and tune; 100-400 with draft failure = stop work; above 400 = stop work. ANSI Z21.47's 400 ppm air-free is a lab certification limit, not a field OK value. | C6b, C6a, C8 | secondary |
| CO in flue, air-free | ppm | C | Use the appliance maker's air-free limit. Example: Lochinvar Knight boiler under 150 ppm at full fire. Examples: Lochinvar Knight 81-286: under 150 ppm. | C8, C6a | verified |
| Stack / flue gas temperature | F | C | *If asset burner / venting type = atmospheric:* Testo typical, atmospheric: 325-500 F. | C8 | verified |
| ″ |  |  | *If asset burner / venting type = induced:* Testo typical, induced draft 80%: 325-400 F. | C8 | verified |
| ″ |  |  | *If asset burner / venting type = condensing:* Testo typical, sealed combustion 90+: below 125 F. | C8 | verified |
| ″ |  |  | *If asset burner / venting type = power:* Testo typical, gas power burner: 320-570 F. | C8 | verified |
| ″ |  |  | Set burner / venting type. | C8 | verified |
| Minimum draft for outdoor temp (BPI) *(calc: bpi_min_draft_pa(outdoor_db))* — shown if asset burner / venting type = atmospheric | Pa | CT | BPI 2012: below 10 F: -2.5 Pa; 10-90 F: (T/40) - 2.75 Pa; above 90 F: -0.5 Pa. | C7a | verified |
| Draft (Category I natural draft), steady state — shown if asset burner / venting type = atmospheric | Pa | CT | At least as negative as the BPI minimum for the outdoor temperature. How: 1-2 ft downstream of the draft diverter. | C7a | verified |
| Draft — shown if (asset burner / venting type = atmospheric or asset burner / venting type = induced) | in. w.c. | C | Testo typical for atmospheric and induced-draft furnaces: -0.02 to -0.04 in. w.c. | C7a | verified |
| Spillage test passed *(pass/fail)* — shown if asset burner / venting type = atmospheric |  | CT | BPI 2016 (ANSI/BPI-1200): assess at 5 min of main burner operation for cold vents, 2 min for warm vents, after setting worst-case CAZ depressurization. BPI 2012 used 60 s. | C7a | verified |
| Ambient CO (living space / mechanical room) | ppm | TCO | BPI (ANSI/BPI-1200): 9-35 ppm advise occupant, check sources, ventilate; 36-69 ppm elevated, ventilate; 70+ terminate, evacuate, call emergency services from outside. OSHA PEL 50 ppm 8-h; NIOSH REL 35 ppm. | C6c | verified |
| Heat exchanger inspection (flame observation, visual, O2 with blower start) *(pass/fail)* |  | CT | Testo three-part method; no method is foolproof. Lennox requires the AHRI heat exchanger inspection procedure. | C12a | secondary |
| O2 changed when the blower started *(yes/no)* |  | CT |  |  |  |
| Vent, combustion air and flue connections sound *(pass/fail)* |  | C |  |  |  |
| Gas leak check on the appliance piping *(pass/fail)* |  | CT | Leak-test method and NFPA 54 test pressures were not verified in this pass. | C12b | unverified |
| Condensate trap, drain and neutralizer (condensing) *(pass/fail)* — shown if asset burner / venting type = condensing |  | C |  |  |  |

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
| Airflow per ton *(calc: cfm_per_ton(air_cfm, asset:nominal_tons))* | CFM/ton | TC | 400 CFM/ton is a rule of thumb; ACCA staff: about 350 in hot-humid, about 450 in dry climates; follow OEM tables. | B4 | secondary |
| Blower speed tap / ECM setting / sheave |  | TC |  |  |  |

## Blower

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Blower: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Blower FLA (nameplate) | A | TCO |  |  |  |
| Blower amps L1 | A | TCO |  |  |  |
| Blower amps, % of FLA *(calc: ratio_pct(blw_a_l1, blw_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Blower capacitor rating — shown if Blower: motor type = psc | uF | TC |  |  |  |
| Blower capacitor tolerance (label) — shown if Blower: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Blower capacitor measured — shown if Blower: motor type = psc | uF | TC |  |  |  |
| Blower capacitor deviation *(calc: deviation_pct(blw_cap_meas, blw_cap_rated))* — shown if Blower: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Blower: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Blower: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Blower: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

## Filters

Modes: Troubleshooting, Comprehensive

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Filter size / type / MERV / quantity |  | C |  |  |  |
| Filter condition *(Clean / Dirty / Plugged / collapsed / Missing)* |  | TC |  |  |  |
| Filters replaced *(yes/no)* |  | TC |  |  |  |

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
- **Gas inlet pressure low** (practice). When Gas inlet pressure, firing (all appliances on the line running) is below its normal value.
  Check: Compare static vs firing inlet pressure (a big drop points to undersized piping or a restriction); Check other appliances on the line running; Check the meter / service regulator with the gas supplier.
  Possible causes: Undersized or restricted gas piping; Service regulator; Supply pressure.
- **Flame signal below the control's minimum** (verified; C4). When Flame signal is below its normal value.
  Check: Clean the flame rod / sensor; Check burner ground and wiring; Check flame quality and that the flame envelops the sensor.
  Possible causes: Dirty / oxidized flame sensor; Poor ground; Weak or lifting flame.
- **Ambient CO detected** (verified; C6c). When Ambient CO (living space / mechanical room) >= 9.
  Check: Follow the BPI action level shown; Find the source before continuing work.
- **Flue CO above 100 ppm as measured** (secondary; C6b, C8). When CO in flue, as measured (undiluted, steady state) > 100.
  Check: Clean and tune per BPI; check manifold pressure, orifices, burner condition, combustion air and venting.
  Possible causes: Overfiring; Dirty / misaligned burners; Insufficient combustion air; Flue blockage.
- **O2 changed when the blower started** (secondary; C12a). When O2 changed when the blower started = True.
  Check: Inspect the heat exchanger per the manufacturer / AHRI procedure; Repeat the test to rule out draft changes.
  Possible causes: Heat exchanger breach.
- **Pressure switch open: draft short of its closing point** (verified; C7b). When (Sequence stops at = ps and Inducer pressure at the switch (manometer) is below its normal value).
  Check: Check the vent and combustion air pipes for blockage or wrong size for the altitude; Check the inducer wheel, motor speed and housing; Check the switch hose and port for water, cracks or blockage; Check the condensate drain and trap (condensing furnaces).
  Possible causes: Restricted vent or intake; Weak inducer; Blocked or split hose / port; Plugged drain or trap.
  Note: Goodman: a reading short of the switch rating means the negative pressure is not enough to close the switch. The checks are general practice.
- **Pressure switch open with draft at or beyond its closing point** (verified; C7b). When (Sequence stops at = ps and Inducer pressure at the switch (manometer) is within its normal value).
  Check: Confirm the ohmmeter reading across the switch with the inducer running; Confirm the rating used matches this model and altitude kit; Replace the switch with the specified part.
  Possible causes: Defective pressure switch; Wrong switch for the model / altitude.
  Note: Goodman: reading at or beyond the switch rating with the switch open = switch defective.
- **Temperature rise above the rating plate** (practice; C3). When Temperature rise is above its normal value.
  Check: Check filter and static pressure; Check blower speed and wheel; Check manifold pressure for overfiring.
  Possible causes: Low airflow; Overfiring.
- **Temperature rise below the rating plate** (practice; C3). When Temperature rise is below its normal value.
  Check: Check manifold and inlet pressure (underfiring); Check blower speed for excess airflow; Confirm all burners lit / correct stage.
  Possible causes: Underfiring; Excess airflow.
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

## Known issues and manufacturer notes

- **Altitude derate at 5,000 ft**: Above 2,000 ft the code rule quoted by manufacturers reduces input 4% per 1,000 ft of elevation above sea level (about 20% at 5,000 ft). Goodman 80% furnaces naturally derate without a kit for NG up to 7,000 ft; Lennox EL180UHE needs a pressure switch kit above 4,500 ft and lower manifold pressure; Goodman GR9S96 needs a 3-inch vent at or above 5,000 ft. *[secondary; C2]*
- **Lennox nitride igniter resistance depends on the furnace** (Lennox): Lennox current furnaces (EL296UHE, EL296DF*, SL280UHNV, ML180*, EL180UHE): 39-70 ohm cold. Lennox G61MP (2004 literature, voltage-ramping SureLight): 10.9-19.7 ohm. Both are nitride, so the generic '11-17 ohm for nitride' rule fits only the older part. Use the value for the furnace on site; the Lennox furnace overlay has the model list. *[verified; C5, P2-LENN-LNX-016, P2-LENN-LNX-017, P2-LENN-LNX-018, P2-LENN-LNX-019, P2-LENN-LNX-020, P2-LENN-LNX-021, P2-LENN-LNX-022, P2-LENN-LNX-023]*

## Asset (nameplate) fields used

| Key | Label | Unit |
|---|---|---|
| nameplate_volts_min | Minimum operating voltage (from tag; else rated -10%) | V |
| nameplate_volts_max | Maximum operating voltage (from tag; else upper rating +10%) | V |
| phase | Phase |  |
| mocp | Max overcurrent protection (MOCP / max fuse) | A |
| transformer_va | Control transformer rating | VA |
| fuel | Fuel |  |
| gas_inlet_min_inwc | Gas inlet pressure, minimum (rating plate) | in. w.c. |
| gas_inlet_max_inwc | Gas inlet pressure, maximum (rating plate) | in. w.c. |
| manifold_high_inwc | Manifold pressure, high fire / single stage (spec at this altitude) | in. w.c. |
| manifold_low_inwc | Manifold pressure, low fire (spec at this altitude) | in. w.c. |
| temp_rise_min | Rating plate temperature rise, minimum | F |
| temp_rise_max | Rating plate temperature rise, maximum | F |
| flame_control | Ignition / flame control |  |
| heat_type | Burner / venting type |  |
| rated_tesp | Rated / design external static pressure | in. w.c. |
| nominal_tons | Nominal cooling capacity | tons |
| blw_fla | Blower FLA | A |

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
- **B4** (secondary): Cooling airflow per ton; heat pump heating airflow. 400 CFM Per Ton, Or Is It? (Feb 4, 2021), ACCA HVAC Blog (Matt Akins, ACCA). <https://hvac-blog.acca.org/400-cfm-per-ton-or-is-it/>
- **B5** (secondary): Total external static pressure (TESP), test ports, static budget 20/40/40, 140% rule, flowchart thresholds. Don't Exceed Your Static Pressure Budgets Part 2 (Sept 1, 2007), Contracting Business (Rob 'Doc' Falke, National Comfort Institute). <https://www.contractingbusiness.com/archive/article/20861954/dont-exceed-your-static-pressure-budgets-part-2>
- **B6** (verified): Filter pressure drop (clean) and change-out at final resistance. PerfectPleat HC M8 product sheet (AFP-1-210), AAF Flanders (American Air Filter). <https://residential.aafintl.com/-/media/files/aaf/commercial-and-industrial/us-products/pleated-filters/perfectpleat-hc-m8/perfectpleat-hc-m8_prod_mark_sht_afp-1-210.pdf>
- **C1** (verified): Furnace gas inlet (supply) and manifold pressures, natural gas and LP. Installation Instructions IO-359J, *M(H,S)8 / *D(H,S)8 / *HS8 / GME8 Gas Furnace (Category I), Goodman Manufacturing. <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/IO-359J.pdf>
- **C11** (verified): Modern furnace sequence of operation and flash codes. Single Stage High Efficiency Gas Furnaces *SA Installation Manual (FG7SA), Ecoer. <https://www.ecoer.com/wp-content/uploads/2024/06/Furnace-FG7SA-IM_202405.pdf>
- **C12a** (secondary): Heat exchanger inspection methods. Testo Combustion Applications Guide, Rev. 1.0, Testo, Inc. (copy hosted by HVACR School). <https://hvacrschool.com/wp-content/uploads/2018/03/CombustionGuide.pdf>
- **C12b** (unverified): Gas leak test methods and pressure test after work. ML296DFV Installation Instructions (507871-04), Lennox Industries. <https://www.lennox.com/dA/d50c45d2ed/507871-04a.pdf>
- **C13** (verified): Gas-fired rooftop heat sections and unit heaters. What is my gas pressure supposed to be on a Precedent staged gas unit?, Trane Support. <https://support.trane.com/hc/en-us/articles/360037491312-What-is-my-gas-pressure-supposed-to-be-on-a-Precedent-staged-gas-unit>
- **C2** (secondary): High-altitude derate (NFPA 54 / ANSI Z223.1) and manufacturer handling. Installation and Service Manual, gas-fired unit heaters PDP/BDP (6-580.12), Modine Manufacturing (retailer-hosted copy). <https://hvacdirect.com/media/hvac/pdf/pdp-unit-heaters-install-manual.pdf>
- **C3** (verified): Furnace temperature rise measurement. Single Stage High Efficiency Gas Furnaces *SA Installation Manual (FG7SA), Ecoer. <https://www.ecoer.com/wp-content/uploads/2024/06/Furnace-FG7SA-IM_202405.pdf>
- **C4** (verified): Flame rectification (flame sense) current. 50E47-843 Universal Hot Surface Ignition Control Installation Instructions, White-Rodgers (Emerson/Copeland), via SupplyHouse. <https://s3.amazonaws.com/s3.supplyhouse.com/product_files/White%20Rodgers%20-%2050E47-843%20-%20Install%20Instructions.pdf>
- **C5** (verified): Hot surface igniter cold resistance, silicon carbide vs silicon nitride. EL180UHE(X) Unit Information / Service Literature (1302), Lennox Industries. <https://tech.lennoxintl.com/C03e7o14l/VIu12Ch2uV/1302f.pdf>
- **C6a** (secondary): ANSI Z21.47 furnace flue-gas CO certification limit. CPSC staff letter to CSA Group re: CO shutoff proposal for ANSI Z21.47 (R. Jordan, 2015-09-30), U.S. Consumer Product Safety Commission. <https://www.cpsc.gov/s3fs-public/pdfs/blk_pdf_UpdatedCOShutoffProposal2014ANSIZ2147coverletter6bcleared.pdf>
- **C6b** (secondary): BPI combustion appliance CO action levels. Technical Standards for the Building Analyst Professional (v1/4/12), Building Performance Institute (BPI). <https://www.bpi.org/__cms/docs/Technical%20Standards%20for%20the%20Building%20Analyst%20Professional.pdf>
- **C6c** (verified): Ambient CO action levels (occupant and worker). Carbon monoxide - IDLH, CDC / NIOSH. <https://www.cdc.gov/niosh/idlh/630080.html>
- **C7a** (verified): Category I natural draft: draft reading and spillage test. Technical Standards for the Building Analyst Professional (v1/4/12), Building Performance Institute (BPI). <https://www.bpi.org/__cms/docs/Technical%20Standards%20for%20the%20Building%20Analyst%20Professional.pdf>
- **C7b** (verified): Induced-draft pressure switch checks. Single Stage High Efficiency Gas Furnaces *SA Installation Manual (FG7SA), Ecoer. <https://www.ecoer.com/wp-content/uploads/2024/06/Furnace-FG7SA-IM_202405.pdf>
- **C8** (verified): Combustion analysis targets (natural gas). Testo Combustion Applications Guide, Rev. 1.0 (J. Bergmann, 2005), Testo, Inc. (copy hosted by HVACR School). <https://hvacrschool.com/wp-content/uploads/2018/03/CombustionGuide.pdf>
- **P2-DKGD-GDM-004** (verified): Goodman: Hot surface igniter: 115 V silicon carbide, p/n 0130F00008, 17 s warm-up; cold resistance 37-68 ohm at room temp. Service and Troubleshooting, Single Stage Gas Furnaces and Accessories, Daikin Comfort Technologies Manufacturing, L.P.. <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RS6612022R1.pdf>
- **P2-DKGD-GDM-009** (verified): Goodman: Igniter (80% furnaces): carbide mini p/n 20165703 30-300 ohm; or p/n 0130F00008 37-68 ohm at room temp (both 120 V). Service and Troubleshooting: 80% Single Stage Gas Furnaces, Daikin Comfort Technologies Manufacturing, L.P.. <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RS6621301.pdf>
- **P2-LENN-LNX-016** (verified): Lennox: Hot surface ignitor cold resistance - EL296UHE. EL296UHE Series Units, Unit Information, Lennox Industries Inc.. <https://www.lennox.com/dA/c39fdebb9d/1246k.pdf>
- **P2-LENN-LNX-017** (verified): Lennox: Hot surface ignitor cold resistance - EL296DFE. EL296DFE Series Units, Unit Information, Lennox Industries Inc.. <https://www.lennox.com/dA/f608317319/1247k.pdf>
- **P2-LENN-LNX-018** (verified): Lennox: Hot surface ignitor cold resistance - EL296DFV(X). EL296DFV(X) Unit Information, Lennox Industries Inc.. <https://www.lennox.com/dA/5440a706f5/1126.pdf>
- **P2-LENN-LNX-019** (verified): Lennox: Hot surface ignitor cold resistance - SL280UHNV (Corp 1601). Communicating-Enabled SL280UHNV Series Units, Unit Information, Lennox Industries Inc.. <https://www.lennox.com/dA/a5fffa461f/1601e.pdf>
- **P2-LENN-LNX-020** (verified): Lennox: Hot surface ignitor cold resistance - ML180UHE(X). ML180UHE(X) Unit Information, Lennox Industries Inc.. <https://www.lennox.com/dA/b94334c4e1/1120.pdf>
- **P2-LENN-LNX-021** (verified): Lennox: Hot surface ignitor cold resistance - ML180DFE. ML180DFE Series Units, Unit Information, Lennox Industries Inc.. <https://www.lennox.com/dA/b936aec2a5/1121.pdf>
- **P2-LENN-LNX-022** (verified): Lennox: Hot surface ignitor cold resistance - ML180UHV. ML180UHV Unit Information, Lennox Industries Inc.. <https://www.lennox.com/dA/0bf827340d/1909.pdf>
- **P2-LENN-LNX-023** (secondary): Lennox: Hot surface ignitor cold resistance - G61MP (2004 literature, voltage-ramping SureLight). G61MP Series Units, Service Literature, Lennox Industries Inc.. <https://archive.org/download/manualsonline-id-ed79772a-ad67-4743-b9c7-be9a3800d342/ed79772a-ad67-4743-b9c7-be9a3800d342.pdf>
- **P2-O1-O1-310** (unverified): General: RESOLUTION: TESP 140% rule vs NCI 100%; flowchart thresholds. Ideal Static Pressure Budget (training sheet with flowchart), unknown (class handout). <file: field-app-handoff/reference/static-pressure-budget-sheet.jpg>
- **TS-SP-BUDGET** (training_sheet): Static pressure budget and diagnostic flowchart (UA training sheet). Static pressure budget sheet (photo), UA HVACR training material.
- **TS-SP-DIAGRAM** (training_sheet): Static pressure measurement points (UA training diagram). Static pressure measurement diagram (photo), UA HVACR training material.
