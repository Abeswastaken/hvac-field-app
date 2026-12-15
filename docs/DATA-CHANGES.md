# Changes made in the app project to Duet's data

Duet's files are kept as delivered in `docs/handoff*`. These are the changes the app project made on top, so a later Duet pass can carry them. Script: `tools/review-fixes/apply_review_fixes.py` (idempotent).

## 2026-12-06, from the reviews in docs/review-2026-12-06

| Finding | Change | Files |
|---|---|---|
| C3 band edges | New band keys `min_exclusive` / `max_exclusive` (engine `Band.contains`). Set `max_exclusive` so: ambient CO ok <9, watch 9-35, alert 36-69, critical >=70; flame current S8610U critical <1.0, watch 1.0-<2.0, ok >=2.0 (SureLight ok from 1.5); IT inlet DB/DP lower edges 59 / 64.4 / 10.4 / 15.8 belong to the next band up; net oil 10 watch, 30 ok; drive ambient 5 F ok. | furnace-gas, boiler-hot-water, boiler-steam-low-pressure, rtu-gas-electric, split-ac-hp, crac-crah, refrigeration-walkin-reachin, vfd |
| H6 manifold OCR | Removed `ocr_keys` from `manifold_high_inwc` (`indoor.manifold_high_inwc` on the split): the plate value is the sea-level rating, not the spec at altitude. | same fuel-fired bases |
| H11 steam safety valve | Added `st_sv_psig` (max 15, critical above, status secondary) and `st_sv_ok` to `steam`; reference `VA-16VAC25-50-370` (Virginia Administrative Code, fetched and quoted 2026-12-06; ASME IV not read). Try-lever test left out: no source read. | boiler-steam-low-pressure, references.json |
| H12 ambient CO first | `cb_ambient_co` moved to the top of `job`, all three modes, keeping the gas section's show_if. | furnace-gas, boilers, rtu-gas-electric, split-ac-hp |
| T1 Troubleshooting is the biggest sheet | Every section and field in Comprehensive or Operational is also in Troubleshooting (Jake, 2026-12-06: "the troubleshooting should be the biggest sheet, so it should in theory cover all the other bases"; his original spec: Troubleshooting > Comprehensive > Operational). Duet's files had 16-42 Comprehensive-only lines per sheet (ground voltages, OCPD, control transformer VA and similar). | all 12 bases, 7 overlays |

Not done (needs Duet / a source): the gas-odor check (H12), complaint-driven and pass/fail rules (H7), Operational condition section (H13), humidity partners for psych points (H17), chiller suction line temp (H16).

## Plausibility warnings (workflow review WF3), engine, 2026-12-07

No template data changed. `engine/.../Plausibility.kt` finds checks from each template's compute functions:
superheat/subcooling below -3 °F (the 3 °F gauge/probe allowance is my choice, not from a source), pressure off the
refrigerant table, suction ≥ high side in the same circuit (discharge superheat skipped), a difference below 0 where
every target band is ≥ 0, WB > DB, RH outside 0-100, one L-L leg ≈ 1/√3 of the others, negative amps/volts/µF/ohms
etc., and below -14.7 psig. Until the tech taps "It's right", the suspect readings and computes built on them are left
out of flags and rule matches, and the report prints them "(unconfirmed)".
Not done (need a choice or source): amps above N × RLA, liquid above discharge, positive return static, manifold above
inlet gas pressure, swapped return/supply split in cooling (air_split has no positive-only target to detect it).

## Wall-mount packaged AC (2026-12-08)
- New base `wall-mount-ac` 1.0.0 (tools/wall-mount/build_wall_mount.py): rtu-heat-pump minus heat-pump and JADE economizer sections; adds Wall-mount unit and Ventilation sections, electric heat rise, airflow by heat-rise method (new compute `heat_strip_cfm`, elevation-corrected), limits/TCO. Electric heat section hides when asset heat kW = 0.
- Overlays `wall-mount-ac--bard` (2100-789C, W18-36 AY/LY) and `wall-mount-ac--marvair` (P/N 01655 Rev. 22). References WM-*. Read 2026-12-08 via automated PDF extraction; two partial reads marked secondary.

## Static pressure drawing (2026-12-08, printable only)
- Bigger port drawing (one number per hole, return (−) / supply (+), TESP bracket "add", drop brackets "subtract"), manometer hookup note, 4 steps, and "over rated?" reading with budgets: training sheet (filter 20 / coil 40 / ducts 40%) and NCI commercial article (filter 20 / coil 30%). Sources: NCI "Measure and Interpret Static Pressures" (2012), NCI/Falke "How to Measure Static Pressures on Commercial Systems" (2014, crescentparts.com copy), measureQuick TESP article. No data or field changes.

## 2026-12-15, accuracy audit (first findings)
Scripts: `tools/review-fixes/apply_audit_fixes.py` (idempotent; rerun after a Duet import, after `apply_review_fixes.py`) and `tools/review-fixes/fill_refrigerant_grid_gaps.py` (after regenerating refrigerant files). Tests: `engine/src/test/kotlin/fieldapp/engine/AuditFixesTest.kt`.

| Finding | Change | Files |
|---|---|---|
| ELEC-1 compressor megger | `cp_megger` was "readings as low as 0.5 Mohm are acceptable" (min 0.5, secondary, from an HVAC School paraphrase). Copeland AE4-1294 R1 (June 2024, read on Copeland's site) makes 0.5 Mohm the condemn limit and, for an installed compressor, 0.5-20 Mohm "Clean System (Filter, Oil Change, Etc.)" and 20-50 Mohm OK. Now bands: alert < 0.5, watch 0.5-<20, ok >= 20; status verified. Reference `A7-compressor` quotes the bulletin. | crac-crah, refrigeration-walkin-reachin, rtu-gas-electric, rtu-heat-pump, split-ac-hp, wall-mount-ac, references.json |
| DX-1 pattern ranking | Engine only. `patternScores` ranked by raw matching cells, so on a classic dirty-condenser reading (all five high) "Overcharged 4 of 5" came above "Dirty condenser 3 of 3". Now: rows with nothing observed last, then fewest contradicting cells, then most matches, then table order. All earlier golden pattern cases give the same result. | engine CheckEngine.kt |
| DX-2 TXV-bulb rows | The three TXV-bulb rows of `emerson_2018ect3` carry a row `when`: scored only when the circuit's metering device is a TXV or not entered (a piston, capillary tube, EEV or AXV has no bulb). New optional row key `when` in the schema, Template.kt and the validator. | same six templates, template.schema.json, engine |
| PROPS-1 refrigerant grids | `tools/handoff/gen_refrigerants.py` dropped a superheated-grid row when CoolProp's dew flash failed (R-410A 110 F; R-507A 130 and 135 F) and then cut `tsat_F` from the end, so every label after the gap named the wrong row. Values were right (the engine reads `pressures_psia`), but the gap widened interpolation: up to 0.16 Btu/lb (R-410A) and 0.39 Btu/lb (R-507A) near the dome. `tools/review-fixes/fill_refrigerant_grid_gaps.py` (needs CoolProp 8.1.0, the version that made the files) relabels rows by their dew temperature and adds the missing rows at the table's dew pressure with the same model and -40 F reference offsets, after checking that a recomputed neighbouring row matches the file; error in the gaps now 0.00 Btu/lb vs CoolProp. Generator fixed to keep each label with its pressure. | r-410a.json, r-507a.json, tools/handoff/gen_refrigerants.py |
