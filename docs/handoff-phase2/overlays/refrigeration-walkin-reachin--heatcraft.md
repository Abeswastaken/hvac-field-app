# Heatcraft add-on: Commercial refrigeration: walk-in / reach-in

Overlay `refrigeration-walkin-reachin--heatcraft` v1.0.0, extends `refrigeration-walkin-reachin@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Heatcraft add-on for Commercial refrigeration: walk-in / reach-in: 79 entries read in Heatcraft documents (70 verified, 8 secondary, 1 conflicting). Known issues apply only to the models named in their scope.

**Matches make:** Heatcraft (also: Bohn, Larkin, Climate Control, Chandler, Heatcraft Refrigeration Products, Heatcraft Worldwide Refrigeration).

**Controllers with entries:** Beacon II; intelliGen iRC.

**Scope:** Families the research looked at for Heatcraft: Unit coolers (LOP, CM, LVCM, MP, LUC); Bohn Low Velocity Center Mount; Condensing units (A1 and A2L refrigerants); Beacon II refrigeration system; intelliGen Refrigeration Controller (iRC). Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 79 items from 8 document(s): 54 fault / alarm codes, 4 tables, 4 manufacturer checks, 17 setpoints, specs, parameters and notes.
- **sourced:** All Heatcraft research (refrigeration-walkin-reachin): Unit cooler AWEF defrost termination set points by family (LOP/CM/LVCM/MP/LUC), fan delay/termination thermostat behavior, defrost fail-safe rule, defrost heater test method, drain line heater wattage, superheat guidance; LVCM (Bohn WKE) defrost heater watts/amps table; condensing unit AWEF head pressure set points, unloader SST, fan-cycle thermostat table, low-ambient fan setting, voltage/imbalance warranty limits, oil level; Beacon II A1-A4 / E1-E9 codes and Table 2 defaults; intelliGen iRC ER/AL/IN codes and defaults.
- **missing:** All Heatcraft research (refrigeration-walkin-reachin): Low/high pressure control cut-in/cut-out settings (not in H-IM-CU-0926 text read); defrost termination thermostat part 5521R open/close temperature (only parts-store listings, no ratings); defrosts per day guidance in H-IM-UC; Smart Defrost Kit and InterLink codes (not read); intelliGen LPS/HPS/OPS troubleshooting rows pp. 56-59 partially unread; Pro3 packaged units not read.
- **blocked:** All Heatcraft research (refrigeration-walkin-reachin): heatcraftrpd.com literature search pages (robots disallowed): https://www.heatcraftrpd.com/resources/literature/ ; LVCM thermostat rating not published in any Heatcraft doc found.

Documents read:
- Unit Coolers Installation and Operations Manual, H-IM-UC-0626 (Part No. 25008201), Version 04, June 2026, heatcraftrpd.com <https://Heatcraftrpd.com/dA/372b2b9e1e/H-IM-UC.pdf>
- Unit Coolers Installation and Operations Manual, H-IM-UC-0620 (Part No. 25008201), Version 000, June 2020, uri.com (distributor copy of Heatcraft document) <https://www.uri.com/INTERSHOP/static/BOS/URI-URIUS-Site/-/URI/en_US/manuals/II-Heatcraft-Unit-Cooler.pdf>
- Unit Coolers Installation and Operations Manual, H-IM-UC-0720 (Part No. 25093301), Version 000, July 2020, magna.heatcraftrpd.com <https://magna.heatcraftrpd.com/dA/7cde283419/iOManual/magna_h-im-uc.pdf>
- Condensing Units Installation and Operations Manual, H-IM-CU-0926 (Part No. 25014601), Version 011, September 2026 (replaces July 2025), heatcraftrpd.com <https://www.heatcraftrpd.com/PDF/IO/H-IM-CU.pdf>
- Low Velocity Center Mount Unit Coolers Technical Guide (Models WK, WKE, WKG), BN-LVTB-0419, Version 001, April 2019, heatcraftrpd.com <https://www.heatcraftrpd.com/dA/1067ee57bd/BN-TB-UC-WALKIN-LVCM.pdf>
- Low Velocity Center Mount Evaporator Technical Guide, CC-LVCM-0826, Version 014, August 2026, heatcraftrpd.com <https://www.heatcraftrpd.com/dA/1ea1583373/NEW-CC-TB-LVCM.pdf>
- Beacon II Refrigeration Systems Installation and Operation Manual, H-IM-79G (Part No. 25001401), June 2020, assets.heatcraftrpd.com <https://assets.heatcraftrpd.com/literature/installation-and-operation-manual/controls-and-other-products/current/H-IM-79G.pdf>
- intelliGen Refrigeration Controller Installation and Operation Manual, H-IM-iRC (Part No. 25009901), September 2026 (as read; file name says 2023), heatcraftrpd.com <https://www.heatcraftrpd.com/dA/8bc6685015/25009901 intelliGen iRC I&O Manual 2023.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| A1 | High Box Temp: High Box Temp. Alarm contacts close; clears when box returns below alarm setpoint |  | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-022, pp. 14-18, troubleshooting pp. 25-27 |
| A2 | Low Box temp: Low Box temp. Alarm contacts close; clears when box returns above alarm setpoint |  | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-023, pp. 14-18, troubleshooting pp. 25-27 |
| A3 | System Start-up failure: System Start-up failure. Compressor pumps down, retries after 4 min; after 4 failed attempts code displays and system keeps retrying; cleared by SERVICE MODE or power off |  | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-024, pp. 14-18, troubleshooting pp. 25-27 |
| A4 | Input Fault: Input Fault. Cleared by replacing room sensor, suction sensor or pressure transducer |  | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-025, pp. 14-18, troubleshooting pp. 25-27 |
| E1 | Room temperature sensor shorted, open or not installed: Room temperature sensor shorted, open or not installed. System pumps down and cycles off; no restart until cleared | Check sensor and board connection; replace as needed | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-026, pp. 14-18, troubleshooting pp. 25-27 |
| E2 | Defrost temperature sensor shorted, open or not installed | Check sensor and board connection; replace as needed | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-027, pp. 14-18, troubleshooting pp. 25-27 |
| E3 | Suction temperature sensor shorted, open or not installed: Suction temperature sensor shorted, open or not installed. System pumps down and cycles off; no restart until cleared | Check sensor and board connection; replace as needed | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-028, pp. 14-18, troubleshooting pp. 25-27 |
| E4 | Suction pressure transducer shorted, open or not installed | Check transducer and board connection; replace as needed | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-029, pp. 14-18, troubleshooting pp. 25-27 |
| E5 | Outdoor temperature sensor shorted | Check sensor, wiring and board connection; replace or remove | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-030, pp. 14-18, troubleshooting pp. 25-27 |
| E6 | Low superheat during cooling: Low superheat during cooling. At initial start-up the system may cycle off at 2 minutes with this error, then restart itself | Check refrigerant type setting / Check coil icing / Check EEV steps at control board / Check LPS operation / Check sensors / Check compressor/contactor | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-031, pp. 14-18, troubleshooting pp. 25-27 |
| E7 | Compressor shutdown (high/low pressure switch or oil pressure switch open): Compressor shutdown (high/low pressure switch or oil pressure switch open). Retries after 4-minute hold-off; after fourth try alarm contacts close | Check wiring / Check refrigerant type and charge / Check LPS/HPS/OPS settings and related components | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-032, pp. 14-18, troubleshooting pp. 25-27 |
| E9 | Multi-in/Multi-out wiring error | Check 24 V power / Check for crossed communication wiring / Check for broken wiring between boards | Beacon II | Beacon II refrigeration system. Source scope: Beacon II boards 29310103 (Blue) and 29310101 (Green); H-IM-79G. No E8 is listed. | verified | P2-REFR-HC-033, pp. 14-18, troubleshooting pp. 25-27 |
| ER01 | Box Temp | Check sensor and connections; replace as needed | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-037, p. 44; troubleshooting pp. 55-56 |
| ER02 | Coil Temp | Check sensor and connections; replace as needed | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-038, p. 44; troubleshooting pp. 55-56 |
| ER03 | EV Suc Temp | Check sensor and connections; replace as needed | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-039, p. 44; troubleshooting pp. 55-56 |
| ER04 | EV Suc Press | Check sensor and connections; replace as needed | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-040, p. 44; troubleshooting pp. 55-56 |
| ER11 | Control Circuit (only if CU wired) | Check wiring connection to the board / Check field wiring | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-041, p. 44; troubleshooting pp. 55-56 |
| ER13 | Spare I/O |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-042, p. 44; troubleshooting pp. 55-56 |
| ER14 | Power Supply Low |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-043, p. 44; troubleshooting pp. 55-56 |
| ER15 | Power Supply High |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-044, p. 44; troubleshooting pp. 55-56 |
| ER16 | Low Superheat: Low Superheat - triggers if any iRC operates for 2 minutes below the minimum superheat setting |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-045, p. 44; troubleshooting pp. 55-56 |
| ER18 | Aux Probe Temp |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-046, p. 44; troubleshooting pp. 55-56 |
| ER19 | Replace Battery / Set Time |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-047, p. 44; troubleshooting pp. 55-56 |
| ER20 | Log Disrupted |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-048, p. 44; troubleshooting pp. 55-56 |
| ER22 | UI Failure |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-049, p. 44; troubleshooting pp. 55-56 |
| ER23 | Board Comm |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-050, p. 44; troubleshooting pp. 55-56 |
| ER24 | Aux Temp Override |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-051, p. 44; troubleshooting pp. 55-56 |
| ER25 | System Cxn Lost |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-052, p. 44; troubleshooting pp. 55-56 |
| ER26 | EV Cxn Lost |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-053, p. 44; troubleshooting pp. 55-56 |
| ER27 | High Humidity |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-054, p. 44; troubleshooting pp. 55-56 |
| ER28 | Low Humidity |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-055, p. 44; troubleshooting pp. 55-56 |
| ER29 | Humidity Sensor |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-056, p. 44; troubleshooting pp. 55-56 |
| ER31 | LL Conn Lost - xxx (last 3 digits of IP of disconnected system) |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-057, p. 44; troubleshooting pp. 55-56 |
| ER32 | A2L Early Warning-X (X = sensor number) |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-058, p. 44; troubleshooting pp. 55-56 |
| ER33 | A2L Sensor Fault |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-059, p. 44; troubleshooting pp. 55-56 |
| ER34 | A2L Service-X |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-060, p. 44; troubleshooting pp. 55-56 |
| ER35 | A2L Mitigation-X |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-061, p. 44; troubleshooting pp. 55-56 |
| ER36 | A2L Refrigerant Mismatch |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-062, p. 44; troubleshooting pp. 55-56 |
| ER37 | A2L Mitigation Controller Communication Loss |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-063, p. 44; troubleshooting pp. 55-56 |
| AL01 | High Box Temp |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-064, p. 44; troubleshooting pp. 55-56 |
| AL02 | Low Box Temp |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-065, p. 44; troubleshooting pp. 55-56 |
| AL03 | System Startup (only if CU wired) |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-066, p. 44; troubleshooting pp. 55-56 |
| AL04 | Input Fault (ER01/ER03/ER04) |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-067, p. 44; troubleshooting pp. 55-56 |
| AL06 | Door Open |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-068, p. 44; troubleshooting pp. 55-56 |
| AL10 | LL High Box Temp |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-069, p. 44; troubleshooting pp. 55-56 |
| AL11 | LL Low Box Temp |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-070, p. 44; troubleshooting pp. 55-56 |
| AL12 | A2L Override |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-071, p. 44; troubleshooting pp. 55-56 |
| IN01 | Too Many Defrosts (<5 min 8 consecutive) |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-072, p. 44; troubleshooting pp. 55-56 |
| IN05 | Too Few Defrosts (time-term 8 consecutive) |  | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC per H-IM-iRC (Sep 2026 text). LL = LeadLag. | verified | P2-REFR-HC-073, p. 44; troubleshooting pp. 55-56 |
| LPS trip | Low pressure safety trip: Low pressure safety trip. Corrective actions: Match setpoint to refrigerant; charge to proper level; correct LPS setting/wiring; clean/replace EEV; defrost coil; check sensor/transducer; replace nozzle; correct line sizing; reset time delay to 1 minute; replace LPS | Wrong refrigerant type / Low charge / Incorrect LPS setting or wiring / Stuck EEV / Coil icing / Incorrect superheat / Wrong distributor nozzle / Clogged EEV inlet screen / Improper line sizing / LPS time delay setting / Faulty LPS | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC troubleshooting guide (H-IM-iRC, Sep 2026 text), condensing unit safeties when CU is wired to the controller. | secondary | P2-REFR-HC-075, pp. 56-57, Troubleshooting Guide |
| HPS trip | High pressure safety trip: High pressure safety trip. Corrective actions: Reclaim excess charge; remove non-condensables; repair fan; clean coil; adjust/replace controls; correct line sizing/restriction; replace HPS | Overcharge / Non-condensables / Condenser fan motor or blade / Dirty condenser coil / Faulty head pressure / fan cycling controls / Liquid line sizing or restriction / Faulty HPS | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC troubleshooting guide (H-IM-iRC, Sep 2026 text), condensing unit safeties when CU is wired to the controller. | secondary | P2-REFR-HC-076, pp. 56-57, Troubleshooting Guide |
| OPS trip | Oil pressure safety trip: Oil pressure safety trip. Corrective actions: Add oil to minimum level; clean/replace screen; replace oil pump; correct piping; follow low-superheat steps; replace relay; replace OPS | Low oil level / Clogged or misplaced oil pickup screen / Low oil pump pressure / Improper piping (oil logging) / Low superheat / Faulty auxiliary relay / Faulty OPS sensor or switch | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC troubleshooting guide (H-IM-iRC, Sep 2026 text), condensing unit safeties when CU is wired to the controller. | secondary | P2-REFR-HC-077, pp. 56-57, Troubleshooting Guide |
| Compressor module trip | Compressor protection module trip (when supplied): Compressor protection module trip (when supplied). Corrective actions: Replace module; reduce superheat; correct overheating; consider crankcase pressure regulator | Faulty module / High superheat at compressor inlet / Compressor overheating / Low suction pressure | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC troubleshooting guide (H-IM-iRC, Sep 2026 text), condensing unit safeties when CU is wired to the controller. | secondary | P2-REFR-HC-078, pp. 56-57, Troubleshooting Guide |
| PLM trip | Phase loss monitor trip: Phase loss monitor trip. Corrective actions: Correct phase/power supply; replace PLM | Missing phase leg / Power supply problem / Faulty PLM | intelliGen iRC | intelliGen Refrigeration Controller. Source scope: intelliGen iRC troubleshooting guide (H-IM-iRC, Sep 2026 text), condensing unit safeties when CU is wired to the controller. | secondary | P2-REFR-HC-079, pp. 56-57, Troubleshooting Guide |

## Tables

### Ambient fan cycle thermostat settings by design TD (Table 1)

Kind sensor_resistance. Scope: Source scope: Heatcraft air-cooled condensing units. Note: 'Cycle pairs of fans on double wide units.'. Status secondary. Source P2-REFR-HC-011, p. 6, Table 1.

| Unit fan count | Design TD (F) | T1 (F) | T2 (F) | T3 (F) |
|---|---|---|---|---|
| 2-fan / 4-fan | 30 | 40 |  |  |
| 2-fan / 4-fan | 25 | 45 |  |  |
| 2-fan / 4-fan | 20 | 50 |  |  |
| 2-fan / 4-fan | 15 | 55 |  |  |
| 3-fan / 6-fan | 30 | 40 | 30 |  |
| 3-fan / 6-fan | 25 | 45 | 35 |  |
| 3-fan / 6-fan | 20 | 50 | 40 |  |
| 3-fan / 6-fan | 15 | 55 | 45 |  |
| 8-fan | 30 | 40 | 30 | 20 |
| 8-fan | 25 | 45 | 35 | 25 |
| 8-fan | 20 | 50 | 40 | 30 |
| 8-fan | 15 | 55 | 45 | 35 |

Text extraction lost column alignment; row grouping (2/4-fan, 3/6-fan, 8-fan) inferred from source order and the T1/T2/T3 pattern. Check against the printed table before using. kind=sensor_table used for a setting table.

### WKE defrost heater watts and total amps (60 Hz)

Kind specs. Scope: models WKE*; Bohn Low Velocity Center Mount (electric defrost). Source scope: Bohn WKE electric defrost LVCM, 60 Hz; document BN-LVTB-0419 only.. Status secondary. Source P2-REFR-HC-020, Electrical data table, Model WKE Electric Defrost 60 Hz.

| Model | Defrost heaters (W) | Total amps 230/1/60 | Total amps 460/1/60 |
|---|---|---|---|
| WKE050 | 2000 | 8.7 | 4.4 |
| WKE075 | 2400 | 10.5 | 5.3 |
| WKE100 | 2800 | 12.2 | 6.1 |
| WKE130 | 4000 | 17.4 | 8.7 |
| WKE155 | 4000 | 17.4 | 8.7 |
| WKE180 | 4000 | 17.4 | 8.7 |
| WKE210 | 5200 | 22.6 | 11.3 |
| WKE270 | 5200 | 22.6 | 11.3 |
| WKE340 | 7000 | 30.4 | 15.2 |

Table headers were garbled in extraction; column assignment follows printed order. Read once. Heater amps ~ watts/volts for a check. Current CC-LVCM-0826 notes 'reduced heater wattages' so newer units may differ.

### Beacon II factory defaults (Table 2 System Defaults)

Kind parameters. Scope: Beacon II refrigeration system. Source scope: Beacon II only; H-IM-79G.. Status verified. Source P2-REFR-HC-034, p. 21, Table 2.

| Parameter | Code | Blue 29310103 Air | Blue Electric | Green 29310101 Air | Green Electric |
|---|---|---|---|---|---|
| Refrigerant | rEF | R-404A | R-404A | R-22 | R-404A |
| Box Temperature | bot | 35 F | -10 F | 35 F | -10 F |
| Superheat | SUP | 7 F | 7 F | 8 F | 8 F |
| Slave Evaporator | SLA | No | No | No | No |
| Demand Defrost Enable | ddF | N/A | Off | N/A | N/A |
| No. of Defrost per Day | dFn | 2 | 4 | 2 | 4 |
| Defrost Fail-safe time | dFF | 40 min | 30 min | 40 min | 30 min |
| Defrost End Temperature | dFt | 45 F | 60 F | 45 F | 60 F |
| Defrost Delay Start Time | dFS | 0 hrs | 0 hrs | 0 hrs | 0 hrs |
| Alarm High Temperature | ALH | 50 F | 5 F | 50 F | 5 F |
| Alarm Low Temperature | ALL | 30 F | -15 F | 30 F | -15 F |
| Alarm Time | ALt | 60 min | 60 min | 60 min | 60 min |
| Temperature Units | F-C | F | F | F | F |
| Evaporator Fan Stir Cycle | FnS | Off | Off | N/A | N/A |

Defrost end temp, fail-safe, defrosts/day, superheat and box temp agreed on both reads; the full table rows came from the second read. p. 12 lists default superheat 7 F (Blue board).

### intelliGen iRC factory defaults (Box and Defrost settings)

Kind parameters. Scope: intelliGen Refrigeration Controller. Source scope: intelliGen iRC; no hot gas column in this document.. Status verified. Source P2-REFR-HC-074, pp. 28-29.

| Parameter | Air | Medium Electric | Low Electric | Range |
|---|---|---|---|---|
| BOX TEMP SP | 35 F | 25 F | -10 F | -30 to 75 F |
| ALARM HIGH BOX TEMPERATURE | 50 F | 40 F | 5 F | -40 to +90 F |
| ALARM LOW BOX TEMPERATURE | 30 F | 20 F | -15 F | -40 to +90 F |
| ALARM DELAY TIME | 60 min | 60 min | 60 min | 2 to 120 min |
| DEFROST END TEMP SP | 45 F | 60 F | 60 F | 40 to 100 F |
| DEFROST FAIL SAFE | 40 min | 30 min | 30 min | 10 to 200 min |
| NUMBER OF DEFROSTS | 2 | Defrost Style | Defrost Style |  |
| SUPERHEAT SP | 8 F | 8 F | 8 F | 4 to 20 F |
| REFREEZE SUCTION SP | N/A | 34 F | 28 F | 20 to 35 F |
| REFREEZE TIME SAFETY | N/A | 3 min | 3 min | 1 to 10 min |
| DRAIN DOWN PERIOD | 1 min | 2 min | 2 min | 1 to 10 min |

Box temp, alarms, defrost end, fail-safe, defrosts and superheat agreed on two reads; refreeze and drain-down rows from second read only.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | LVCM defrost termination (DOE AWEF set point) | 80 F (H-IM-CU-0926 and first block of H-IM-UC); 50 F (second block of H-IM-UC) | models LVCM*; Low Velocity Center Mount unit cooler. Source scope: AWEF set points are listed 'for DOE AWEF test conditions (when adjustable)'; not stated as a field default. Use nameplate / controller setting. | conflicting | P2-REFR-HC-001, H-IM-UC p. 2-3 (DOE AWEF Set Points, two blocks); H-IM-CU p. 2 |
| setpoint | Low Profile (LOP) defrost termination (DOE AWEF set point) | 55 F | models LOP*; Low Profile (LOP) unit cooler. Source scope: Listed 'for DOE AWEF test conditions (when adjustable)'; not stated as a field default. | verified | P2-REFR-HC-002, H-IM-UC p. 2-3; H-IM-CU p. 2 |
| setpoint | Center Mount (CM) defrost termination (DOE AWEF set point) | 85 F | models CM*; Center Mount (CM) unit cooler. Source scope: Listed 'for DOE AWEF test conditions (when adjustable)'; not stated as a field default. | verified | P2-REFR-HC-003, H-IM-UC p. 2-3; H-IM-CU p. 2 |
| setpoint | Medium Profile (MP) defrost termination (DOE AWEF set point) | 55 F | models MP*; Medium Profile (MP) unit cooler. Source scope: Listed 'for DOE AWEF test conditions (when adjustable)'; not stated as a field default. | verified | P2-REFR-HC-004, H-IM-UC p. 2-3; H-IM-CU p. 2 |
| setpoint | Large Unit Cooler (LUC) defrost termination (DOE AWEF set point) | 55 F | models LUC*; Large Unit Cooler (LUC) unit cooler. Source scope: Listed 'for DOE AWEF test conditions (when adjustable)'; not stated as a field default. | verified | P2-REFR-HC-005, H-IM-UC p. 2-3; H-IM-CU p. 2 |
| setpoint | Evaporator superheat for DOE AWEF test conditions | 6.5 F | Source scope: AWEF test-condition set point (when adjustable), Heatcraft walk-in unit coolers/condensing units. | verified | P2-REFR-HC-006, H-IM-UC p. 2; H-IM-CU p. 2 |
| setpoint | Condensing unit head pressure for DOE AWEF test conditions | H-IM-CU-0926: A1 refrigerants LT Rev A 100 psi, LT Rev B 145 psi, MT Rev A 145 psi; A2L refrigerants LT Rev A 145 psi, MT Rev A 145 psi. Older H-IM-UC list: LT 100 psi, MT 150 psi. | Source scope: A1 = R-404A, R-507A, R-448A, R-449A, R-407A, R-407F, R-407C; A2L = R-454A, R-454C, R-455A. Revision letter is the condensing unit model revision. | verified | P2-REFR-HC-007, H-IM-CU p. 2; H-IM-UC p. 2 |
| setpoint | Unloader pressure control (AWEF) | MT - below 23 F SST; LT - below -22 F SST | Source scope: Heatcraft condensing units with unloaders, AWEF set points. | verified | P2-REFR-HC-008, H-IM-UC p. 3; H-IM-CU p. 2 |
| setpoint | Head pressure control target discharge pressure | Dual valve (ORI): 150 psig MT, 100 psig LT. Single valve: about 145 psig MT; about 100 or 145 psig LT depending on model. Variable speed fan: 145 psig MT; 100 or 145 psig LT depending on model. | Source scope: Heatcraft condensing units, H-IM-CU-0926. | verified | P2-REFR-HC-009, p. 6 |
| setpoint | Ambient fan cycling: shut fan off at about 70 F condensing | approximately 70 F condensing temperature | Source scope: Heatcraft air-cooled condensing units with ambient fan-cycle thermostats. | verified | P2-REFR-HC-010, p. 6 |
| spec | Supply voltage and phase imbalance limits (warranty) | Three-phase: +/-10% of nameplate. Single-phase: +10% / -5% of nameplate. Phase imbalance: 2% max. | Source scope: Heatcraft condensing units (warranty conditions). | verified | P2-REFR-HC-012, p. 2, Warranty Statement |
| setpoint | Defrost fail-safe = defrost length + 25% | defrost length + 25% (e.g. 20 min defrost, 25 min fail-safe) | Source scope: Heatcraft unit coolers (time clock with fail-safe). | verified | P2-REFR-HC-016, p. 6 |
| spec | Drain line heater: 20 W/ft for 0 F rooms, 30 W/ft for -20 F rooms, run continuously | 20 W/ft (0 F room); 30 W/ft (-20 F room) | Source scope: Heatcraft unit coolers, drain traps outside or long outside drain runs. | verified | P2-REFR-HC-018, p. 5 |
| setpoint | Unit cooler TXV superheat: 6-10 F at 10 F design TD; 12-15 F at higher TD; min 20 F compressor suction superheat may override | 6-10 F (10 F TD); 12-15 F (higher TD) | Source scope: Heatcraft unit coolers. | verified | P2-REFR-HC-019, p. 6 |
| note | LVCM electric defrost uses a fixed (non-adjustable) termination thermostat; hot gas uses shipped-loose adjustable fan delay/termination thermostat |  | models WK*, WKE*, WKG*, LVCM*; Low Velocity Center Mount. Source scope: Bohn BN-LVTB-0419 and Heatcraft CC-LVCM-0826. | verified | P2-REFR-HC-021, Coil / Defrost sections; replacement parts list |
| setpoint | Beacon II electric defrost refreeze: fans off until suction temp 28 F or 3 min | 28 F or 3 min | Beacon II refrigeration system. Source scope: Beacon II, electric defrost mode. | verified | P2-REFR-HC-035, p. 17 |
| note | Beacon II 4-minute hold-off after power-up / power failure (can be bypassed) |  | Beacon II refrigeration system. Source scope: Beacon II. | verified | P2-REFR-HC-036, Initial Power On section |

## Checklist items added

### Heatcraft: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Oil level must not exceed 3/4 sight glass** (secondary; P2-REFR-HC-013). Value: max 3/4 sight glass. Applies to: Source scope: Heatcraft condensing units. Source: p. 7.
- [ ] **Crankcase heater on several hours before start-up** (verified; P2-REFR-HC-014). Applies to: Source scope: Heatcraft condensing units. Source: p. 7.
- [ ] **Fan delay / defrost termination thermostat: contacts switch above 55 F and below 35 F; fans won't start until coil ~35 F; not adjustable** (verified; P2-REFR-HC-015). Value: 55 F rising / 35 F falling. Steps: 1) Control must be below 35 F when checking black-red for a closed circuit. 2) If fan fails to start with control below 35 F, disconnect fan leads and check motor. Applies to: Source scope: Heatcraft unit coolers with the 3-wire (black/brown/red) fan delay & defrost termination control; H-IM-UC does not tie it to specific models. Source: H-IM-UC p. 4, Defrost Troubleshooting.
- [ ] **Defrost heater: if little or no defrost, disconnect heater and test with correct voltage or continuity** (verified; P2-REFR-HC-017). Steps: 1) Disconnect heater. 2) Apply correct voltage across heater or use continuity tester. Applies to: Source scope: Heatcraft unit coolers; no ohm or amp values given. Source: p. 4.

