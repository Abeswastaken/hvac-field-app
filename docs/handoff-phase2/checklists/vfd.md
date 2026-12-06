# Variable frequency drive

HVAC fan / pump drive and its motor. Values verified against ABB ACH580 / ACS580 documents; other drives: use their manuals.

Template `vfd` v1.1.0 · equipment types: vfd · generated from `vfd.json` (the JSON is the source of truth).

**Status:** Normal values by status: verified 17, secondary 3, practice 6, unverified 6. Hints by status: verified 4, secondary 1. 'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; 'training_sheet' = Jake's training material; 'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a warning and never raise an alert above 'watch'. Manufacturer-specific limits are examples only: the nameplate / IOM value governs.

## Modes

| Mode | Sections shown |
|---|---|
| Troubleshooting | Job and conditions, Drive input power, Low voltage / control power, Drive operation, Motor, Troubleshooting steps, Findings and close-out |
| Comprehensive | Job and conditions, Drive input power, Low voltage / control power, Drive operation, Motor, Drive maintenance and installation, Troubleshooting steps, Findings and close-out |
| Operational | Job and conditions, Drive input power, Low voltage / control power, Drive operation, Motor, Findings and close-out |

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

## Drive input power

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Voltage L1-L2 (running) | V | TCO | ABB ACH580/ACS580: 208-240 V or 380-480 V supply, +10% / -15% of nominal. Enter the drive's nominal supply voltage as rated voltage. How: Measure at the load side of the disconnect with the unit running at full load (all stages called). **Safety:** Verify absence of voltage with a rated tester checked on a known live source before and after (live-dead-live) before touching terminals. | E1a | verified |
| Voltage L2-L3 (running) — shown if asset phase = 3 | V | TCO | ABB ACH580/ACS580: 208-240 V or 380-480 V supply, +10% / -15% of nominal. Enter the drive's nominal supply voltage as rated voltage. | E1a | verified |
| Voltage L1-L3 (running) — shown if asset phase = 3 | V | TCO | ABB ACH580/ACS580: 208-240 V or 380-480 V supply, +10% / -15% of nominal. Enter the drive's nominal supply voltage as rated voltage. | E1a | verified |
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
| Drive auxiliary 24 VDC output | VDC | TCO | Nominal 24 VDC; the drive's own tolerance was not verified in this pass. |  | unverified |
| Run enable / interlock input present *(pass/fail)* |  | TC |  |  |  |
| Safe torque off (STO) inputs closed / healthy *(pass/fail)* |  | TC |  |  |  |
| Speed reference signal at drive |  | TC | How: e.g. 0-10 V, 4-20 mA or BACnet value, and what the drive displays for it. |  |  |
| External 120/24 VAC interlock circuit voltage (if used) | V | C |  |  |  |

## Drive operation

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Drive model |  | C |  |  |  |
| Drive rated output current | A | TCO |  |  |  |
| Motor nameplate data entered in the drive matches the motor *(pass/fail)* |  | TC | ABB ACH580: enter motor data exactly as on the motor nameplate, starting with motor type; pre-filled values come from the drive size. | E8 | verified |
| Motor ID run *(Not done / Standstill / Normal / Unknown)* |  | C | ABB ACH580: a Normal ID run is required when load torque is above 20%, or when the machinery cannot withstand the nominal torque transient of the ID run (wording summarized; check the PDF). | E8 | verified |
| DC bus voltage (drive display or meter) | VDC | TCO |  |  |  |
| Expected DC bus (1.414 x line voltage) *(calc: dc_bus_expected(pw_v_l1_l2))* | VDC | TCO | About 1.414 x V line-line (230 VAC -> about 325 VDC; 460 VAC -> about 650 VDC), slightly higher in practice (drive-maker white paper). Lower under load. ABB trip levels not verified. | E2 | secondary |
| DC bus vs expected *(calc: deviation_pct(drv_dc_bus, drv_dc_expected))* | % | TCO | No tolerance verified; use the trend and the drive's own warnings. |  | practice |
| Commanded speed / reference | Hz | TCO |  |  |  |
| Output frequency | Hz | TCO |  |  |  |
| Output voltage | V | TCO |  |  |  |
| Output current U/T1 | A | TCO |  |  |  |
| Output current V/T2 | A | TC |  |  |  |
| Output current W/T3 | A | TC |  |  |  |
| Output current imbalance *(calc: imbalance_pct(drv_out_a_l1, drv_out_a_l2, drv_out_a_l3))* | % | TC | No output phase-balance tolerance was found in the ABB, Danfoss or Schneider documents read. | E7e | unverified |
| Output current, % of motor FLA *(calc: ratio_pct(drv_out_a_l1, asset:motor_fla))* | % | TCO | At or below motor FLA (service factor amps, if marked, are the limit). |  | practice |
| Output current, % of drive rating *(calc: ratio_pct(drv_out_a_l1, drv_rated_a))* | % | TCO | ABB ACS580: derate 1% per 100 m above 1000 m (about 95% at 5,000 ft) and 1% per C (1.8 F) above 104 F ambient. Soft flag above 95% assumes about 5,000 ft and 104 F or less; recompute for other sites. How the two deratings combine was not confirmed. | E7a, E7b | verified |
| Drive ambient temperature | F | TCO | ABB ACS580-01/ACH580-01: -15 to +50 C (5-122 F); derate output current 1% per C (1.8 F) above 40 C (104 F). No condensation or frost. | E7b | verified |
| Heatsink / module temperature (drive display) |  | CT |  |  |  |
| Acceleration time | s | CT |  |  |  |
| Deceleration time | s | CT |  |  |  |
| Switching (carrier) frequency |  | C | Drive-specific; record the setting. Examples: Schneider ATV212 nominal 12 kHz (small) / 8 kHz (larger), settable 6-16 kHz; ATV630 frames 1-4 rated 4 kHz; ABB ACH580-31: raising 97.02 needs derating. See the drive's overlay. | E7e | unverified |
| Fault / warning type *(None / DC overvoltage / DC undervoltage / Overcurrent / Overtemperature / Earth / ground fault / STO / run enable / Other)* |  | T |  |  |  |
| Fault / warning log (codes and times) |  | TC | Look codes up in the drive's overlay fault list (ABB ACH580: 57 codes read in ABB documents). A code not listed: read the firmware manual's fault tracing chapter. | E6 | verified |
| Bypass *(No bypass / Bypass fitted)* |  | C |  |  |  |
| Bypass transfer tested *(pass/fail)* — shown if Bypass = present |  | C | Bypass test procedure not verified. | E7e | unverified |

## Motor

Modes: Troubleshooting, Comprehensive, Operational

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Motor horsepower | hp | C |  |  |  |
| Motor FLA | A | TCO |  |  |  |
| Motor rated voltage | V | C |  |  |  |
| Motor rated speed | rpm | C |  |  |  |
| Motor + cable insulation resistance at 1000 VDC | Mohm | TC | ABB: test motor and motor cable at 1000 VDC, phase to phase and phase to PE; a typical / ABB motor must exceed 100 Mohm (reference at 77 F). Other motors: motor maker's value. If moisture is suspected, dry and repeat. **Safety:** Never insulation-test the drive. Disconnect power, wait 5 minutes, verify L1-L3 and UDC+/UDC- to PE are near 0 V (ABB), then disconnect the motor cable from the drive before testing. | E5 | verified |
| Motor bearings quiet; no excess vibration *(pass/fail)* |  | TC |  |  |  |
| Driven load (fan / pump / compressor) and coupling or belt |  | C |  |  |  |

## Drive maintenance and installation

Modes: Comprehensive

| Field | Unit | Modes | Normal value / target | Source | Status |
|---|---|---|---|---|---|
| Heatsink inspected / cleaned *(pass/fail)* |  | C | ABB ACS580/ACH580/ACQ580 schedule: heatsink cleaning yearly. | E3b | verified |
| Cooling fans run freely *(pass/fail)* |  | C | Fan replacement intervals were not verified. | E3c | unverified |
| Power terminal tightness checked *(pass/fail)* |  | C | ABB schedule: tightness of terminals yearly. | E3b | verified |
| No dust, corrosion or moisture in enclosure *(pass/fail)* |  | C | ABB schedule: dustiness, corrosion and temperature yearly. | E3b | verified |
| Drive or spare not powered for 1 year or more *(yes/no)* |  | C |  |  |  |
| DC capacitors reformed before use *(pass/fail)* — shown if Drive or spare not powered for 1 year or more = True |  | C | ABB: reform if not powered for 1 year or more. ACH580-01/ACS580-01, 1-3 years: power on with no load for 30 min (Method 1); over 3 years: external-circuit methods by frame. | E3a | verified |
| Supply grounding system *(Grounded wye (TN-S) / Corner-grounded delta / High-leg delta / Ungrounded (IT) / Unknown)* |  | C | ABB ACS580-01: above 2000 m (6,562 ft) only TN-S, TT and IT grounding are permitted, so the limit does not apply at about 5,000 ft. Corner-grounded delta, common in older US buildings, has its own hardware-manual requirements (not verified here). | E7a | verified |
| Motor cable symmetrical shielded, 360-degree shield termination both ends, HF bonding *(pass/fail)* |  | C | ABB bearing-current guidance: symmetrical multicore shielded cable, 360-degree termination at both ends, wide braided HF bonding straps. | E7c | verified |
| Motor bearing-current protection *(None / Shaft grounding ring / brush / Insulated bearing / Both / Unknown)* |  | C | ABB: insulate the bearing construction to break bearing-current loops; size thresholds and shaft grounding rings not covered in the guide read. | E7c | verified |
| Voltage THD at the point of common coupling | % | C | IEEE 519-2022 Table 1 (as quoted), bus 1.0 kV or less at the PCC: THD 8.0%, individual harmonic 5.0%. How: Measured at the service / PCC, not at the drive terminals. | E10 | secondary |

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
- **Drive ambient above 104 F** (verified; E7b). When Drive ambient temperature > 104.
  Check: Apply the 1% per C derating against the load; Check enclosure ventilation, fans and filters; Check heatsink cleanliness.
  Possible causes: Poor enclosure ventilation; Failed cooling fan; Dirty heatsink.
- **DC overvoltage fault** (secondary; E9). When Fault / warning type = dc_ov.
  Check: Check whether it trips on deceleration (regeneration): lengthen decel time; If longer decel is not acceptable, a brake chopper / resistor is the fix; If supply voltage runs high, consider a buck-boost transformer set to step down.
  Possible causes: Decel too fast (regeneration); High supply voltage.
  Note: Drive-maker white paper (AutomationDirect), not ABB; ABB's overvoltage controller was not checked.
- **Motor insulation below 100 Mohm at 1000 VDC** (verified; E5). When Motor + cable insulation resistance at 1000 VDC < 100.
  Check: Confirm the motor cable was disconnected from the drive; If moisture is suspected, dry the motor and repeat; Use the motor maker's minimum for non-ABB motors before condemning.
  Possible causes: Moisture in windings; Insulation breakdown; Cable insulation damage.

## Known issues and manufacturer notes

- **ABB: 5-minute discharge wait** (ABB): After disconnecting input power wait 5 minutes, then verify with a meter of at least 1 Mohm impedance that L1, L2, L3 and UDC+, UDC- to PE are near 0 V. Treat externally supplied relay-output circuits as live. *[verified; E4]*
- **ABB: never insulation-test the drive** (ABB): Do not do insulation or voltage withstand tests on the drive; disconnect the motor cable first. *[verified; E5]*
- **ABB input voltage imbalance limit** (ABB): ABB: max +/-3% of nominal phase-to-phase input voltage (ACH580-31 208/230 V hardware manual supplement; the ACH580-01 hardware manual itself was not read for this figure). *[verified; E1c]*

## Asset (nameplate) fields used

| Key | Label | Unit |
|---|---|---|
| nameplate_volts | Rated voltage (lower rating if dual, e.g. 208 of 208/230) | V |
| phase | Phase |  |
| mocp | Max overcurrent protection (MOCP / max fuse) | A |
| drive_model | Drive model |  |
| drive_rated_amps | Drive rated output current | A |
| motor_fla | Motor FLA | A |
| motor_hp | Motor horsepower | hp |
| motor_volts | Motor rated voltage | V |
| motor_rpm | Motor rated speed | rpm |

## References

- **A1** (verified): Motor voltage/frequency tolerance per NEMA MG 1. ProFacts: VHS/VSS (vertical motors), Nidec Motor Corporation (U.S. MOTORS). <https://acim.nidec.com/motors/usmotors/TechDocs/ProFacts/VHS-VSS>
- **A12** (secondary): Grounding checks at equipment. Diagnosing power problems at the receptacle, Fluke Corporation. <https://fluke.com/en-us/learn/blog/electrical/diagnosing-power-problems-at-the-receptacle>
- **A2** (verified): ANSI C84.1 Range A / Range B voltage limits (120, 240, 208/230 dual, 480 V). AHRI Standard 110-2016: Air-Conditioning, Heating and Refrigerating Equipment Nameplate Voltages (Table 1, reproducing C84.1 ranges), AHRI (public copy at law.resource.org). <https://law.resource.org/pub/us/cfr/ibr/inc/ansi/ahri.0110.2016.pdf>
- **A3** (verified): Voltage unbalance: NEMA definition, derating, maximum; equipment manufacturer limit. Eliminate Voltage Unbalance, Motor Systems Tip Sheet #7 (DOE/GO-102012-3733, Nov 2012), U.S. Department of Energy, Advanced Manufacturing Office (NREL host). <https://docs.nlr.gov/docs/fy13osti/56005.pdf>
- **A4** (verified): Current unbalance limit, three-phase motors/compressors. AE4-1303 R14: 7 to 15 Ton ZR*KC and ZP*KC Copeland Scroll Compressors (Apr 2014), Copeland (Emerson). <https://emerson.com/documents/commercial-residential/7-to-15-ton-zr-kc-zp-kc-copeland-scroll-compressors-en-us-160782.pdf>
- **E10** (secondary): IEEE 519 voltage distortion limits at the PCC. Power quality - IEEE 519-2022 (blog post, 2023-06-01), Comsys AB (powerquality.blog). <https://powerquality.blog/2023/06/01/power-quality-ieee-519-2022/>
- **E1a** (verified): ABB ACH580/ACS580 input voltage range. ABB drives for HVACR ACH580, 0.75 to 500 kW (flyer), 3AUA0000212776 Rev D, 12.9.2023, ABB. <https://library.e.abb.com/public/f18fea9b972b462dbf6bc8ec0894829f/ACH580_flyer_3AUA0000212776_RevD_EN_lowres.pdf>
- **E1c** (verified): ABB ACH580/ACS580 allowed input voltage imbalance. ACH580-31 and ACQ580-31 Hardware Manual Supplement, 580-31 Series 208/230 V ULH Drive, ABB. <https://library.e.abb.com/public/6511456445bf466c849fa20ec32b2565/3AXD50001015619_580-31_Series_208_230_V_ULH_Drive_Supplement_Manual_Rev_A.pdf>
- **E2** (secondary): DC bus voltage vs AC line voltage; ABB DC trip levels. What's really causing your VFD's DC Bus Overvoltage Fault? (white paper), (c) 2024, AutomationDirect.com (Kevin Kakascik). <https://library.automationdirect.com/wp-content/uploads/2024/12/DCBusOvervoltage-white-paper.pdf>
- **E3a** (verified): ABB capacitor reforming after storage (ACH580/ACS580). Capacitor reforming instructions, 3BFE64059629 Rev H (EN), 2021-12-21, pp. 5-10, ABB. <https://library.e.abb.com/public/9ecf79a5a8df41189708d58761f33565/EN_Capacitor_reforming_instructions_INSTR_A4_H.pdf>
- **E3b** (verified): ABB ACS580/ACH580/ACQ580 yearly maintenance items. Maintenance schedule for ACS580, ACH580 and ACQ580 drives, 4FPS10000309652 Rev N, 16.08.2023 (ABB document hosted on a third-party site), ABB Motion Services. <https://siurbliai.lt/wp-content/uploads/2023/10/Maintenance-schedule-ACS580-ACH580-ACQ580-drives_rev-N.pdf>
- **E3c** (unverified): ABB ACH580/ACS580 cooling fan and DC capacitor replacement intervals. Maintenance schedule for ACS580, ACH580 and ACQ580 drives, 4FPS10000309652 Rev N, ABB Motion Services. <https://siurbliai.lt/wp-content/uploads/2023/10/Maintenance-schedule-ACS580-ACH580-ACQ580-drives_rev-N.pdf>
- **E4** (verified): ABB safety: wait time after disconnecting power; verify zero voltage. ACH580-01 drives (0.75 to 250 kW) Hardware manual, 3AUA0000076331 Rev A, 2015-10-05, p.14, ABB. <https://library.e.abb.com/public/b039a4daed764f3782cfb7012dac708d/ACH580-01%20HW_revA_screen_A5.pdf>
- **E5** (verified): Insulation (megger) testing with an ABB drive. ACH580-01 drives, frames R6 to R9 Quick installation and start-up guide, 3AXD50000036602 Rev B, ABB. <https://library.e.abb.com/public/2b817911c9b440909c1dbb458dfa467f/MUL_EN_ACH580-01_QISG_R6toR9_B_A5toA3_screen.pdf>
- **E6** (verified): Common ABB ACH580/ACS580 fault and warning codes. ACH580-01 IP66 (UL Type 4X) drives, IEC types, Quick installation and start-up guide, ABB. <https://library.e.abb.com/public/683542c27c0e4f999aa0583604f537d3/3AXD50001020163_ACH580-01_QISG_B5_IEC.pdf>
- **E7a** (verified): ABB altitude derating. ACS580-01 drives Quick installation and start-up guide, 3AXD50000527052 Rev A, 2021-04-30 (Ambient conditions), ABB. <https://library.e.abb.com/public/b91f151b4d2c4f57a8c467bf68e3f568/EN_ACS580-01_QISG_A_B5.pdf>
- **E7b** (verified): ABB ambient temperature limits and derating. ACS580-01 drives Quick installation and start-up guide, 3AXD50000527052 Rev A, ABB. <https://library.e.abb.com/public/b91f151b4d2c4f57a8c467bf68e3f568/EN_ACS580-01_QISG_A_B5.pdf>
- **E7c** (verified): Bearing currents on VFD-driven motors (ABB guidance). Technical guide No. 5: Bearing currents in modern AC drive systems, 3AFE64230247 Rev C, 27.4.2011 (ABB document hosted by Logic Control), ABB. <https://cdn.logic-control.com/media/ABB_Technical_guide_to%20Bearing%20Currents.pdf>
- **E7e** (unverified): Motor cable length limits, dv/dt or sine filters, carrier (switching) frequency, output voltage balance, output current vs FLA, bypass check. Altivar 212 Variable speed drives, Installation manual, Schneider Electric. <https://download.se.com/files?p_Doc_Ref=S1A53832>
- **E8** (verified): Motor nameplate data at ABB ACH580 start-up (primary settings / first start assistant). ACH580 HVAC control program Quick start-up guide, 3AXD50000047658 Rev B, 2019-09-19, ABB. <https://library.e.abb.com/public/ddd0d4b51f6d43ec938b90665ddfce57/MUL_ACH580_QSG_B.pdf>
- **E9** (secondary): Troubleshooting DC overvoltage on decel and undervoltage. What's really causing your VFD's DC Bus Overvoltage Fault? (white paper), AutomationDirect.com (Kevin Kakascik), (c) 2024. <https://library.automationdirect.com/wp-content/uploads/2024/12/DCBusOvervoltage-white-paper.pdf>
