# Hot water boiler (closed loop)

Gas-fired hot water heating boiler, atmospheric or condensing, on a closed hydronic loop.

Template `boiler-hot-water` v1.1.0 · equipment types: boiler_hot_water · generated from `boiler-hot-water.json` (the JSON is the source of truth).

**Status:** Normal values by status: verified 50, secondary 7, practice 11, unverified 4. Hints by status: verified 4, secondary 3, practice 3. 'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; 'training_sheet' = Jake's training material; 'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a warning and never raise an alert above 'watch'. Manufacturer-specific limits are examples only: the nameplate / IOM value governs.

## Modes

| Mode | Sections shown |
|---|---|
| Troubleshooting | Job and conditions, Power at boiler, Low voltage / control power, Gas heat and combustion, Water side (closed hydronic), Circulator, Troubleshooting steps, Findings and close-out |
| Comprehensive | Job and conditions, Power at boiler, Low voltage / control power, Gas heat and combustion, Water side (closed hydronic), Circulator, Troubleshooting steps, Findings and close-out |
| Operational | Job and conditions, Power at boiler, Low voltage / control power, Gas heat and combustion, Water side (closed hydronic), Circulator, Findings and close-out |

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

## Power at boiler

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
| Ignition / flame control *(White-Rodgers 50E47 universal HSI / Honeywell/Resideo S8610U (intermittent pilot) / Lennox SureLight / Other (enter spec))* |  | TC |  |  |  |
| Flame signal | uA DC | TCO | *If asset ignition / flame control = wr_50e47:* White-Rodgers 50E47: 2 uA DC minimum to ensure detection. | C4 | verified |
| ″ |  |  | *If asset ignition / flame control = hon_s8610u:* Resideo S8610U: 1 uA DC steady minimum; 2 uA or more for reliable operation. | C4 | verified |
| ″ |  |  | *If asset ignition / flame control = lennox_surelight:* Lennox SureLight: normal 1.5 uA; low 0.5-1.4; drop-out 0.4. | C4 | verified |
| ″ |  |  | Control-specific; thresholds differ about 5x between controls. Use the board's spec. | C4 | verified |
| Igniter type *(Hot surface, silicon carbide / Hot surface, silicon nitride / Spark / DSI / Intermittent pilot)* |  | TC |  |  |  |
| Igniter cold resistance | ohm | TC | Part-number specific: use the value printed for this furnace or igniter part. Material does not predict it (Lennox nitride igniters read 39-70 ohm on current furnaces and 10.9-19.7 ohm on the 2004 G61MP; Goodman calls one part both carbide and nitride). The generic 'nitride 11-17 / carbide 40-90 ohm' charts are not manufacturer values. Examples: Lennox EL296UHE, EL296DF*, SL280UHNV, ML180*, EL180UHE: 39-70 ohm; Goodman p/n 0130F00008 (GM9S/GC9S/GR9S/GD9S and 80% models): 37-68 ohm; Goodman carbide mini p/n 20165703: 30-300 ohm; Lennox G61MP (2004 literature): 10.9-19.7 ohm. | C5 | verified |
| Pressure switch closes after inducer start | s | TC | Board-specific. Ecoer FG7SA: within 10 s; Lennox EL180UHE: within 2.5 min or 5-min Watchguard. If it does not close, follow the boiler manual's air/blower proving switch check. | C7b | verified |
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

## Water side (closed hydronic)

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Static height, fill point to top of system | ft | C |  |  |  |
| Calculated cold fill pressure *(calc: hydronic_fill_psig(hw_static_height))* | psig | CT | B&G: static height / 2.31 ft per psi, plus about 4 psi at the top of the system (example 24 ft -> 10.4 + 4 = 14.4 psi). If the tank is not at the top, the pre-charge differs (see help). How: Fill pressure at the point the tank connects. B&G: the tank connection is the point of no pressure change. | C9a | verified |
| System pressure, cold | psig | CT | Compare with the calculated fill pressure. |  | practice |
| Relief valve setting | psig | TCO | Not above the boiler / tank maximum working pressure or local code, whichever is less (AMTROL). Typical residential ASME relief 30 psi. | C9b | verified |
| Highest operating pressure for this relief setting *(calc: max_operating_psig_for_relief(hw_relief_psig))* | psig | TCO | Keep operating pressure about 10% (5 psi minimum) below the relief setting; e.g. 25 psi with a 30 psi valve (B&G). | C9b | verified |
| System pressure, hot (at maximum water temperature) | psig | TCO | At or below the highest operating pressure for the relief setting (B&G). | C9b | verified |
| Expansion tank pre-charge (tank isolated, water side drained) | psig | CT | Set to the cold static fill pressure at the tank (AMTROL / B&G). Factory pre-charge is typically 12 psig, which is not a rule. | C9a | verified |
| Expansion tank not waterlogged; air separator and vents working *(pass/fail)* |  | TC |  |  |  |
| Boiler supply (outlet) water temperature | F | TCO | ASME Section IV hot water heating boilers: not above 250 F at or near the outlet (and not above 160 psig). | C9c | secondary |
| Boiler return water temperature | F | TCO | *If asset burner / venting type = condensing:* Condensing begins only with return water below the flue gas dew point: about 127 F at 5% O2 on natural gas (Cleaver-Brooks; 117 F at 10% O2). Above it the boiler runs but does not condense; that is not a fault by itself. | C9d | verified |
| ″ |  |  | Non-condensing boilers: the manufacturer's minimum return temperature applies. |  | practice |
| Supply - return temperature difference *(calc: difference(hw_supply_temp, hw_return_temp))* | F | TCO | No universal design delta T: use the boiler's table. Examples: Weil-McLain Evergreen S2 20/25/30 F by size; Lochinvar Knight pump tables 20/25/35 F. High delta T action: Knight 81-286 modulates down at 55 F, burner off at 60 F; Crest 751-6001 70/80 F; Evergreen S2 reduces firing at 50 F. Examples: Knight 81-286: burner off at 60 F delta T; Crest 751-6001: burner off at 80 F; Evergreen S2: firing reduced at 50 F. | C9e | verified |
| Low-water cutoff / flow proving *(Probe LWCO / Float LWCO / Flow switch (coil-type boiler) / None found)* |  | C |  |  |  |
| LWCO / flow switch tested: burner stops *(pass/fail)* |  | TC | IMC 1007.1: all steam and hot water boilers protected by a low-water cutoff (local adoption governs). Per B&G, ASME Section IV requires one on hot water boilers over 400,000 Btu/h; coil-type boilers may use a flow switch. | C9f | secondary |
| Relief valve discharge piped to a safe point, not capped or plugged *(pass/fail)* |  | C |  |  |  |
| Fill valve / pressure reducing valve and backflow preventer *(pass/fail)* |  | C |  |  |  |
| Glycol *(None (water) / Inhibited propylene glycol / Ethylene glycol / Unknown)* |  | C |  |  |  |
| Glycol concentration — shown if Glycol is one of pg, eg, unknown | % | C | Glycol rules differ by maker. Lochinvar Knight/Crest: only inhibited propylene glycol made for hydronic systems, test yearly. Weil-McLain Evergreen: never standard glycol, even hydronic glycol; only Weil-McLain-listed fluids. Maximum % and a refractometer method were not found. | C9g, P2-BOIL-GEN-004 | unverified |
| Condensate trap and neutralizer *(pass/fail)* — shown if asset burner / venting type = condensing |  | C |  |  |  |

## Circulator

Modes: Troubleshooting, Comprehensive, Operational · Repeats per pump (group `pump`)

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Circulator: motor phase *(Single phase / Three phase)* |  | CT |  |  |  |
| Circulator: motor type *(PSC / ECM / EC / Three-phase induction / On a VFD / Shaded pole)* |  | CT |  |  |  |
| Circulator FLA (nameplate) | A | TCO |  |  |  |
| Circulator amps L1 | A | TCO |  |  |  |
| Circulator amps L2 — shown if Circulator: motor phase = 3 | A | TC |  |  |  |
| Circulator amps L3 — shown if Circulator: motor phase = 3 | A | TC |  |  |  |
| Circulator amps, % of FLA *(calc: ratio_pct(pmp_a_l1, pmp_fla))* | % | TCO | At or below nameplate FLA (service factor amps, if marked, are the absolute limit). |  | practice |
| Circulator capacitor rating — shown if Circulator: motor type = psc | uF | TC |  |  |  |
| Circulator capacitor tolerance (label) — shown if Circulator: motor type = psc | % | TC | From the label (Supco +/-5%, Genteq +/-6% examples). | A6-run | verified |
| Circulator capacitor measured — shown if Circulator: motor type = psc | uF | TC |  |  |  |
| Circulator capacitor deviation *(calc: deviation_pct(pmp_cap_meas, pmp_cap_rated))* — shown if Circulator: motor type = psc | % | TC | Within the label tolerance. | A6-run | verified |
| Circulator: speed tap / ECM program / VFD Hz |  | TC |  |  |  |
| Circulator: bearings quiet, no play; rotation correct *(pass/fail)* |  | CT |  |  |  |
| Circulator: wheel / blade clean and tight *(pass/fail)* |  | C |  |  |  |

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
- **Hot pressure above the safe operating limit for the relief valve** (practice; C9a, C9b). When System pressure, hot (at maximum water temperature) is above its normal value.
  Check: Isolate and check expansion tank pre-charge against the cold fill pressure; Check whether the tank is waterlogged; Check the fill valve for creeping (pressure rising over time).
  Possible causes: Expansion tank waterlogged or low pre-charge; Fill valve / PRV set too high or creeping; Undersized expansion tank.
- **Supply water above 250 F** (secondary; C9c). When Boiler supply (outlet) water temperature > 250.
  Check: Check operating control and high limit settings; Check flow through the boiler.
  Possible causes: Control / limit failure; Low flow.

## Known issues and manufacturer notes

- **Relief valve rating vs boiler MAWP** (Lochinvar): The relief valve must not exceed local code or the boiler / tank maximum working pressure, whichever is less (AMTROL). Lochinvar Knight ships a 30 psi relief; a higher-rated valve is allowed up to the heat exchanger maximum. *[verified; C9b]*
- **Altitude at 5,000 ft**: Manufacturers quote derating above 2,000 ft (often 4% per 1,000 ft) unless their manual says otherwise; boiler-specific altitude rules were not researched. Check the boiler's own manual. *[secondary; C2]*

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
| flame_control | Ignition / flame control |  |
| heat_type | Burner / venting type |  |
| static_height_ft | Static height, fill point to top of system | ft |
| relief_valve_psig | Relief valve setting | psig |
| mawp_psig | Boiler MAWP | psig |
| pmp_fla | Circulator FLA | A |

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
- **C1** (verified): Furnace gas inlet (supply) and manifold pressures, natural gas and LP. Installation Instructions IO-359J, *M(H,S)8 / *D(H,S)8 / *HS8 / GME8 Gas Furnace (Category I), Goodman Manufacturing. <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/IO-359J.pdf>
- **C11** (verified): Modern furnace sequence of operation and flash codes. Single Stage High Efficiency Gas Furnaces *SA Installation Manual (FG7SA), Ecoer. <https://www.ecoer.com/wp-content/uploads/2024/06/Furnace-FG7SA-IM_202405.pdf>
- **C12a** (secondary): Heat exchanger inspection methods. Testo Combustion Applications Guide, Rev. 1.0, Testo, Inc. (copy hosted by HVACR School). <https://hvacrschool.com/wp-content/uploads/2018/03/CombustionGuide.pdf>
- **C12b** (unverified): Gas leak test methods and pressure test after work. ML296DFV Installation Instructions (507871-04), Lennox Industries. <https://www.lennox.com/dA/d50c45d2ed/507871-04a.pdf>
- **C13** (verified): Gas-fired rooftop heat sections and unit heaters. What is my gas pressure supposed to be on a Precedent staged gas unit?, Trane Support. <https://support.trane.com/hc/en-us/articles/360037491312-What-is-my-gas-pressure-supposed-to-be-on-a-Precedent-staged-gas-unit>
- **C2** (secondary): High-altitude derate (NFPA 54 / ANSI Z223.1) and manufacturer handling. Installation and Service Manual, gas-fired unit heaters PDP/BDP (6-580.12), Modine Manufacturing (retailer-hosted copy). <https://hvacdirect.com/media/hvac/pdf/pdp-unit-heaters-install-manual.pdf>
- **C4** (verified): Flame rectification (flame sense) current. 50E47-843 Universal Hot Surface Ignition Control Installation Instructions, White-Rodgers (Emerson/Copeland), via SupplyHouse. <https://s3.amazonaws.com/s3.supplyhouse.com/product_files/White%20Rodgers%20-%2050E47-843%20-%20Install%20Instructions.pdf>
- **C5** (verified): Hot surface igniter cold resistance, silicon carbide vs silicon nitride. EL180UHE(X) Unit Information / Service Literature (1302), Lennox Industries. <https://tech.lennoxintl.com/C03e7o14l/VIu12Ch2uV/1302f.pdf>
- **C6a** (secondary): ANSI Z21.47 furnace flue-gas CO certification limit. CPSC staff letter to CSA Group re: CO shutoff proposal for ANSI Z21.47 (R. Jordan, 2015-09-30), U.S. Consumer Product Safety Commission. <https://www.cpsc.gov/s3fs-public/pdfs/blk_pdf_UpdatedCOShutoffProposal2014ANSIZ2147coverletter6bcleared.pdf>
- **C6b** (secondary): BPI combustion appliance CO action levels. Technical Standards for the Building Analyst Professional (v1/4/12), Building Performance Institute (BPI). <https://www.bpi.org/__cms/docs/Technical%20Standards%20for%20the%20Building%20Analyst%20Professional.pdf>
- **C6c** (verified): Ambient CO action levels (occupant and worker). Carbon monoxide - IDLH, CDC / NIOSH. <https://www.cdc.gov/niosh/idlh/630080.html>
- **C7a** (verified): Category I natural draft: draft reading and spillage test. Technical Standards for the Building Analyst Professional (v1/4/12), Building Performance Institute (BPI). <https://www.bpi.org/__cms/docs/Technical%20Standards%20for%20the%20Building%20Analyst%20Professional.pdf>
- **C7b** (verified): Induced-draft pressure switch checks. Single Stage High Efficiency Gas Furnaces *SA Installation Manual (FG7SA), Ecoer. <https://www.ecoer.com/wp-content/uploads/2024/06/Furnace-FG7SA-IM_202405.pdf>
- **C8** (verified): Combustion analysis targets (natural gas). Testo Combustion Applications Guide, Rev. 1.0 (J. Bergmann, 2005), Testo, Inc. (copy hosted by HVACR School). <https://hvacrschool.com/wp-content/uploads/2018/03/CombustionGuide.pdf>
- **C9a** (verified): Hydronic expansion tank pre-charge and system fill pressure. Radiant Extrol Installation and Operation Instructions (9015-367), AMTROL. <https://www.amtrol.com/wp-content/uploads/2019/03/9015-367-01_19-Radiant-Extrol-IO.pdf>
- **C9b** (verified): Hot water boiler relief valve setting. Air Management for Closed Hydronic Heating/Cooling Systems (TEH-1196C), Bell & Gossett (Xylem). <https://www.xylem.com/siteassets/brand/bell-amp-gossett/resources/manual/30547_xyl_reformat-teh-1196c-air-management_single_mmr6.pdf>
- **C9c** (secondary): ASME Section IV heating boiler limits. 522 CMR 4.00: Heating Boilers and Other Heat Storage Sources, Commonwealth of Massachusetts, Board of Boiler Rules. <https://www.mass.gov/doc/522-cmr-4-heating-boilers-and-other-heat-storage-sources/download>
- **C9d** (verified): Condensing return water temperature / natural gas flue gas dew point. Effects of Ultra-High Turndown in Hydronic Boilers (S. Lobdell, B. Huibregtse), Cleaver-Brooks (white paper; directs readers to cleaverbrooks.com). <https://www.globalspec.com/CleaverBrooks/ref/UltraHighTurndown.pdf>
- **C9e** (verified): Hydronic design delta T and manufacturer max delta T. Knight Boiler 81-286 Service Manual (KBII-SER Rev K), Lochinvar. <https://assets.lochinvar.com/damroot/Original/10014/662034KBII-SER%20Rev%20K_100161472_2000013391%20(Water%20Chemistry).pdf>
- **C9f** (secondary): Low-water cutoff requirement, hot water and steam boilers. Why Residential Hot Water Boilers Need LWCOs, Bell & Gossett / McDonnell & Miller (Xylem). <https://www.xylem.com/en-tw/brands/bell-gossett/bg-steam-team-home/why-residential-hot-water-boilers-need-lwcos/>
- **C9g** (unverified): Glycol concentration checks. Knight Boiler 81-286 Service Manual (KBII-SER Rev K), Lochinvar. <https://assets.lochinvar.com/damroot/Original/10014/662034KBII-SER%20Rev%20K_100161472_2000013391%20(Water%20Chemistry).pdf>
- **P2-BOIL-GEN-003** (verified): General: Open item - maximum delta T / low-flow behaviour (model specific): Knight 81-286 modulates down at 55 F and shuts burner off at 60 F; Crest 751-6001 at 70/80 F; Evergreen S2 reduces firing at 50 F; Burnham MPC max 80 F supply-return. Knight Service Manual, Models 81-286, Lochinvar. <https://assets.lochinvar.com/damroot/Original/10014/662034KBII-SER%20Rev%20K_100161472_2000013391%20(Water%20Chemistry).pdf>
- **P2-BOIL-GEN-004** (verified): General: Open item - glycol: Lochinvar (Knight, Crest) allows only inhibited propylene glycol made for hydronic systems, test yearly; Weil-McLain Evergreen forbids standard glycol incl. hydronic glycol, only Weil-McLain-listed fluids; no maximum % or refractometer method found. Knight Installation & Operation Manual, Models 81-286, Lochinvar. <https://assets.lochinvar.com/damroot/Original/10014/KBII-I-O Rev AA_100161470_2000013387 (8808).pdf>
- **P2-DKGD-GDM-004** (verified): Goodman: Hot surface igniter: 115 V silicon carbide, p/n 0130F00008, 17 s warm-up; cold resistance 37-68 ohm at room temp. Service and Troubleshooting, Single Stage Gas Furnaces and Accessories, Daikin Comfort Technologies Manufacturing, L.P.. <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RS6612022R1.pdf>
- **P2-DKGD-GDM-009** (verified): Goodman: Igniter (80% furnaces): carbide mini p/n 20165703 30-300 ohm; or p/n 0130F00008 37-68 ohm at room temp (both 120 V). Service and Troubleshooting: 80% Single Stage Gas Furnaces, Daikin Comfort Technologies Manufacturing, L.P.. <https://mobile.goodmanmfg.com/mobileapp/stellent/pdf/infoPdf/Lit/RS6621301.pdf>
- **P2-LENN-LNX-023** (secondary): Lennox: Hot surface ignitor cold resistance - G61MP (2004 literature, voltage-ramping SureLight). G61MP Series Units, Service Literature, Lennox Industries Inc.. <https://archive.org/download/manualsonline-id-ed79772a-ad67-4743-b9c7-be9a3800d342/ed79772a-ad67-4743-b9c7-be9a3800d342.pdf>
