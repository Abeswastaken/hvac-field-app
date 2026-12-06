# Trane furnace add-on: Split system with a gas furnace indoor unit

Overlay `split-ac-hp--trane-furnace` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

The phase 2 Trane gas furnace entries (furnace-gas--trane 1.0.0), placed on the indoor unit of a split system. Applies when the indoor unit's make is Trane and its type is a gas furnace (or not yet entered). Entry text, models, values and sources are those of furnace-gas--trane; only the asset keys are renamed to the indoor unit's keys.

**Matches make:** Trane (also: Trane Technologies, Trane Commercial).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Applies only when:** indoor.type is empty or furnace_gas (a tech can still add it by hand).

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** IFC; IFC (red/amber/green LEDs).

**Scope:** Families the research looked at for Trane: Precedent (3-10 T; large 12.5-25 T); Voyager II / Voyager 3 (12.5-25 T); Odyssey split (6-25 T); Foundation (3-25 T); Residential split heat pumps 4TWR4 / 4TWR5 / 4TWA4 (3 ph); Trane Link / ComfortLink II variable speed; Residential gas furnaces. Each entry carries its own model scope; an entry applies only to the models its source covers. American Standard is a separate overlay; shared Trane / American Standard documents are listed in both where the research read them for both. Phase 3: same entries as furnace-gas--trane, read against the split system's indoor unit.

## Coverage

- **sourced:** This overlay: 6 items from 4 document(s): 1 fault / alarm codes, 4 tables, 1 setpoints, specs, parameters and notes.
- **sourced:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Commercial RTU (Precedent/Voyager II/Odyssey ReliaTel): IGN flash codes 1-6 with checks, electromechanical board codes, RTRM/RTOM/RTVM/RTAM/RTEM LEDs, RTRM J6 outputs and voltages, HPC/DTL settings and trip/lockout logic, LPC logic, FOS/COF, compressor proving (coil 5-12 ohm, RTRM current switch test), zone sensor temp/setpoint/mode tables, ReliaTel 'all sensors' resistance table -20..100 F, RTEM economizer/DCV checks, PZS comm check. Symbio 700: staged gas IGN 1-10 flash codes, flame current 4.5/1.2 uA, VB1285 modulating gas codes, Odyssey demand defrost, supply fan ERM fault, 3 service alerts (known issues with firmware/serial scope). High-altitude kit FIAHALT001-003 with orifice table (secondary). Residential: 4TWR4/4TWR5/4TWA4 demand defrost board codes, quick specs, thermistor table, HP charging rules; Trane Link VS drive codes; ComfortLink II defrost enable + LEDs; coil sensor relocation kit (ice banding). Furnaces: UD2/DD2 pressures and LED codes (LED colour unclear, secondary), S9X/S9V2 pressures, orifices, altitude kits, 4%/1,000 ft derate (conflicting phrasings).
- **unverified:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included.
- **missing:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): ReliaTel heat pump demand defrost parameters for Precedent/Voyager HP (in RT-SVD03N p.141 and RT-SVX23R p.42+, beyond readable text); ReliaTel IGN ignition timings and flame current; RTRM 'Failure and Protection Conditions' / error code list (RT-SVD03N pp.79-82); ReliaTel economizer changeover defaults; Voyager 3 and Foundation (small) specifics; Symbio 700 full alarm list; LPC setpoints (Trane says look up by serial); S9V2/S9X2/S8X2 7-segment E-code table (pairing unreadable); RTU igniter resistance; commercial RTU high-altitude derate %; Odyssey air handler items; manifold/flame current for ReliaTel units; split AC (4TTR) known issues; RTU service bulletins with serial ranges beyond the three Symbio alerts.
- **blocked:** All Trane research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Fetch tool truncates large Trane PDFs at roughly 90-100k characters (about pp. 23-45 depending on tables): RT-SVD03N-EN (https://support.trane.com/hc/en-us/article_attachments/28249817280525 and .../27650142151437) readable only to p. 43; RT-SVX23R-EN to p. 38; S9V2-SVX001-1B to p. 23; FNR-SVX001A to p. 32; FNR-SVX002A (S9X1/S9X2/S9B1, Feb 2026) to p. 32 (no gas/codes). Support articles 43569569498509 (Staged Gas Heat Troubleshooting, Precedent/Foundation electromechanical) and 12588925977101 (Precedent Symbio 700 IGN diagnostics) returned client_error. Foundation Medium Main Board error code article (40468312560397) loaded without its table. Web search budget for the session ran out late in the run, so no further documents could be located.

Documents read:
- Upflow/Horizontal and Dedicated Downflow ... 2-Stage Condensing Variable Speed Furnaces (S9V2) IOM, S9V2-SVX001-1B-EN, Sept 2023, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation%20Operation%20and%20Maintenance/S9V2-SVX001-1B-EN_09082023.pdf>
- Installer's Guide, Variable Speed 2-Stage Gas-Fired Furnaces 'Fan Assisted Combustion System' (UD2/DD2), 18-CD31D1-13-EN, 2020-05-13, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-CD31D1-13-EN_05132020.pdf>
- Upflow/Horizontal and Dedicated Downflow ... 2-Stage Condensing Variable Speed Furnaces with Variable Speed Draft Inducer IOM (S9V2 VS), FNR-SVX001A-EN, Oct 2025, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation%20Operation%20and%20Maintenance/FNR-SVX001A-EN_10062025.pdf>
- Installer's Guide, Single Stage/Two Stage Condensing Furnaces with High Efficiency Motor (S9X1/S9X2/S9B1), 18-CE12D1-1D-EN, Sept 2020, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-CE12D1-1D-EN_09162020.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| Flash counts | UD2/DD2 integrated furnace control LED codes: see table |  | IFC (red/amber/green LEDs) | Trane XV80 / American Standard 2-stage 80% (UD2/DD2). models as printed: UD2B060-UD2D120 (A or T prefix); DD2B060-DD2D120. Source scope: 18-CD31D1-13-EN UD2/DD2 only. Other furnace families (S9V2, S9X2, S8X2) use a 7-segment display with E-codes - not captured. | secondary | P2-TRAN-TRN-037, diagnostics table (end of document) |
| | table: 1 / Flame sensed when no flame should be present; 2 / Pressure switch stuck closed; 3 / 1st stage pressure switch is open / not closing; 4 / Open thermal limit or open rollout; 5 / Open low voltage fuse; 6 / 1st stage pressure switch opened 5 times within one cycle - 1 hour lockout; 7 / System lockout - Retry; 8 / System lockout - Recycle; 9 / Reverse polarity or poor grounding; 10 / Gas valve energized without call for heat; 12 / Ignitor relay failure internal in board - replace IFC; Solid / Gas valve relay failure internal in board - replace IFC; 3 double / 2nd stage pressure switch open; reverts to 1st stage heat; Rapid / Low flame sense current; 1 (status) / 1st stage call for heat; 2 (status) / 2nd stage call for heat; 3 (status) / W2 call present without W1; 4 (status) / Y call present without G; 1 (status) / Standby mode or call for cooling | | | | | |

## Tables

### UD2/DD2 gas pressures and ignition timing

Kind specs. Scope: Trane XV80 / American Standard 2-stage 80% (UD2/DD2). models as printed: UD2B060-UD2D120 (A or T prefix); DD2B060-DD2D120. Source scope: 18-CD31D1-13-EN (May 2020) covers UD2/DD2 listed models, Trane and American Standard (first letter A or T).. Status verified. Source P2-TRAN-TRN-035, Gas piping; Table 9; sequence of operation.

| Item | NG | LP |
|---|---|---|
| Inlet min (in. w.c.) | 5.0 | 11.0 |
| Inlet max (in. w.c.) | 13.8 | 13.8 |
| Manifold 2nd stage (in. w.c.) | 3.5 | 10.5 |
| Manifold 1st stage (in. w.c.) | 1.7 | 6.0 |

Read twice, consistent. FNR-SVX001A (S9V2 VS) gives the same inlet limits (NG 5.0-13.8, LP 11.0-13.8). Value as printed: Inlet NG 5.0-13.8, LP 11.0-13.8 in. w.c.; final manifold NG 3.5 (2nd) / 1.7 (1st), LP 10.5 / 6.0 in. w.c.; igniter heats ~20 s; 4 s ignition trial.

### High altitude pressure switch kits BAYHALT255-259 (S9V2 VS models)

Kind other. Scope: models S9V2*VSBB; Trane/American Standard S9V2 variable speed inducer. Source scope: FNR-SVX001A-EN (Oct 2025). Main burner orifice drill (Table 25): #45 NG / #56 LP for all inputs 40k-120k (2-6 burners).. Status verified. Source P2-TRAN-TRN-036, p. 9 Accessories; Table 25.

| Kit | Applies to |
|---|---|
| BAYHALT255 | S9V2B060D3VSB & later |
| BAYHALT256 | S9V2B040U3VSBB & later; S9V2B040D3VSBB & later |
| BAYHALT257 | S9V2B080D4VSBB & later |
| BAYHALT258 | S9V2B080U4VSBB, S9V2C100U5VSBB, S9V2D120U5VSBB, S9V2D120D5VSBB & later |
| BAYHALT259 | S9V2B060U4VSBB, S9V2C080U5VSBB, S9V2C100D5VSBB & later |

Read once (lookup table). Integrated furnace control E-code descriptions are present on the wiring diagram but the code-to-description pairing could not be read reliably; NOT included.

### S9X1/S9X2/S9B1 gas pressures and orifices

Kind specs. Scope: models S9X1*, S9X2*, S9B1*; Trane/American Standard S9X1/S9X2/S9B1 condensing furnaces. Source scope: 18-CE12D1-1D-EN (Sept 2020) covers S9X1, S9X2, S9B1 (Trane and American Standard). Single-stage S9X1/S9B1 listed with same 2nd/1st values as printed.. Status verified. Source P2-TRAN-TRN-045, pp. 24-25 Gas Valve Adjustment / High Altitude Derate.

| Item | NG | LP |
|---|---|---|
| Inlet min (in. w.c.) | 5.0 | 11.0 |
| Inlet max (in. w.c.) | 13.8 | 13.8 |
| Manifold 2nd stage (in. w.c.) | 3.5 | 10 |
| Manifold 1st stage (in. w.c.) | 1.7 | 6 |
| Main orifice drill (sea level) | 45 | 56 |

Read twice; tool inferred NG/LP labels of the manifold columns from order (values match the NG 3.5/1.7 pattern seen in other Trane furnaces). Newer FNR-SVX002A (Feb 2026) supersedes for S9X1/S9X2/S9B1 but its gas section was beyond the readable text. Value as printed: Inlet NG 5.0-13.8, LP 11.0-13.8 in. w.c.; manifold NG 3.5 (2nd) / 1.7 (1st), LP 10 / 6 in. w.c.; orifice #45 NG, #56 LP.

### Orifice drill size at altitude (NFGC Table E.1.1(d) as reprinted by Trane) - rows for the #45 NG and #56 LP orifices

Kind sensor_resistance. Scope: models S9X1*, S9X2*, S9B1*; Trane/American Standard S9X1/S9X2/S9B1. Source scope: Table printed in 18-CE12D1-1D (S9X family) from the National Fuel Gas Code; full table has sea-level sizes 42-47 and 54-58.. Status secondary. Source P2-TRAN-TRN-046, p. 26.

| Sea level drill | 2000 ft | 3000 ft | 4000 ft | 5000 ft | 6000 ft | 7000 ft | 8000 ft | 9000 ft | 10000 ft |
|---|---|---|---|---|---|---|---|---|---|
| 45 | 46 | 47 | 47 | 47 | 48 | 48 | 49 | 49 | 50 |
| 56 | 56 | 56 | 57 | 57 | 57 | 58 | 59 | 59 | 60 |

Rows 45 and 56 agreed across two reads; other rows had column-alignment disagreements between reads and are omitted. 'kind' is sensor_table only for its tabular form. Replacement orifice part numbers (p. 25): #45 ORF00644, #47 ORF00910, #56 ORF00907, #57 ORF00908 (read once).

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | High altitude derate (US): ratings good to 2,000 ft; derate 4% per 1,000 ft above 2,000 ft | Reading A (S9V2-SVX001-1B, FNR-SVX001A, FNR-SVX002A spec footnote c): ratings to 2,000 ft, derate 4% per 1,000 ft ABOVE 2,000 ft (US). Reading B (18-CE12D1-1D S9X1/S9X2/S9B1 and 18-CD31D1-13 UD2/DD2 high altitude section): at 2,000 ft or above, reduce input 4% for each 1,000 ft ABOVE SEA LEVEL. | models S9V2*PSC, S9V2*VSBB; Trane/American Standard residential gas furnaces. models as printed: UD2/DD2 (A or T prefix); S9X1/S9X2/S9B1. Source scope: Stated in S9V2-SVX001-1B, FNR-SVX001A, FNR-SVX002A product spec footnote (c) and in 18-CD31D1-13 (UD2/DD2). Wording differs slightly: UD2/DD2 says 'reduced 4% for each 1,000 ft. above sea level' for installations at 2,000 ft or higher. | conflicting | P2-TRAN-TRN-034, p. 13 Product Specification note (c) |

