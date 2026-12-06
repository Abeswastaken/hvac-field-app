# Field app handoff package

The starting files for your sideloaded Android field service app. Upload `field-app-handoff.zip` to the app project and have it read **APP-SPEC.md first**. Everything else is data the app imports, plus the tools that made it.

Built 2026-12-06. Elevation default: 5,000 ft (Northern Colorado). Units: I-P.

## What's in it

| Path | What it is |
|---|---|
| `APP-SPEC.md` | The build spec: stack, data model (sites, assets with revisions, checks), screens, the one-sheet/three-mode design, the template engine (computes, targets, flags, rules, pattern tables), static pressure entry, altitude-correct P-T, P-H and psych charts, report format with toggles, photos/OCR, import and versioning, test plan, open items. |
| `schema/template.schema.json` | JSON Schema for checklist templates (the import format for new documents). |
| `schema/refrigerant.schema.json` | JSON Schema for refrigerant files (the import format for new refrigerants). |
| `schema/examples/template.example.json` | Example template (copy of the split AC/heat pump template). |
| `schema/examples/refrigerant.example.json` | Example refrigerant (copy of R-410A). |
| `checklists/*.json` | 12 base templates in the schema format. These are what the app loads. |
| `checklists/*.md` | Readable version of each template: every field, its modes, normal value, source id and status. Generated from the JSON. |
| `checklists/index.json` | Template list with equipment type ids and counts. |
| `refrigerants/r-*.json` | P-T (bubble and dew), saturated h/s and a superheated h/s grid for 15 refrigerants: R-22, R-32, R-123, R-134a, R-404A, R-407C, R-410A, R-448A, R-449A, R-454B, R-507A, R-513A, R-717, R-1234yf, R-1234ze(E). Pressures are absolute (psia). |
| `refrigerants/index.json` | Refrigerant list with safety class, glide flag, temperature range and accuracy note. |
| `refrigerants/altitude.json` | Barometric pressure by elevation, 0–12,000 ft (5,000 ft = 12.228 psia). |
| `refrigerants/printable-csv/` | One printable P-T chart per refrigerant (sea level and 5,000 ft psig columns). |
| `references.json` | 103 sources. Every target, rule and known issue points here by id. Each entry has the value, conditions, status, notes, and the source title, publisher, URL and captured quote. |
| `reference/` | Your 5 training images (see below). |
| `tests/golden-cases.json` | Expected results for the app's unit tests (21 calculation cases, 2 end-to-end template cases). |
| `tools/reference_impl.py` | Reference implementation of the engine in plain Python. The app project ports this and must pass the golden cases. |
| `tools/build_templates.py`, `tools/tpl_lib.py` | Generate and integrity-check all 12 templates, JSON and Markdown. |
| `tools/gen_refrigerants.py`, `fill_gaps.py`, `finalize_refrig.py` | Refrigerant table generation from CoolProp. |
| `tools/build_references.py`, `tools/research/` | Builds `references.json` from the research notes (one file per topic: electrical, airside/DX, heating, chiller/refrigeration, VFD). |

### Templates

RTU gas/electric · RTU heat pump · split AC/heat pump · gas furnace · hot water boiler · low-pressure steam boiler · water-cooled chiller (with tower) · air-cooled chiller · CRAC/CRAH · AHU · walk-in/reach-in refrigeration · VFD. 1,675 fields, 141 rules in all.

Each template has incoming power and low-voltage/control power, and static pressure on every air-moving unit. Fields are shared across Troubleshooting, Comprehensive and Operational, so readings carry over when you switch modes. Manufacturer material is limited to short, sourced known-issue notes.

### Your training images (`reference/`)

| File | Used for |
|---|---|
| `emerson-2018ECT-3-troubleshooting-checklist.jpg` | The refrigeration section layout (discharge, electrical, suction, condenser, design point, liquid line, evaporator) in the AC, RTU, CRAC and refrigeration templates. Its superheat footnote is reversed (it reads saturation minus line temperature); the app uses line minus saturation. |
| `emerson-2018ECT-3-diagnostic-table.jpg` | The pattern table (high/normal/low directions). It agrees with TruTech on 6 rows and differs on 4; each row carries a note. |
| `static-pressure-measurement-diagram.jpg` | Test port order and the static pressure entry screen. Its readings (TESP .48 + .46 = .94) are a golden test case. |
| `static-pressure-budget-sheet.jpg` | The 20/40/40 budget (matches NCI) and the diagnostic flowchart rules. |
| `ph-chart-training-website.png` | Layout of the P-H chart tab (dome, cycle points, NRE and heat-of-compression bars). |

Numbers taken from these are cited as `TS-*` references with status `training_sheet` and cross-checked against NCI, TruTech, Tomczyk and manufacturer sources. Where they disagree, both are shown.

## Status words

Every normal value has one: **verified** (read in a manufacturer document, standard or code), **secondary** (trade source quoting the primary, or an older edition), **training_sheet** (your UA material), **practice** (a comparison to nameplate data; no number of its own), **unverified** (commonly quoted, no source confirmed it), **conflicting** (sources disagree; the notes say how). The app never raises an unverified or conflicting item above "watch".

Across all templates: 747 evaluated or displayed targets, of which 402 verified, 120 secondary, 5 training_sheet, 141 practice, 75 unverified, 4 conflicting.

## How it was checked

- **Refrigerant tables:** CoolProp 8.1.0 (HEOS), ASHRAE enthalpy reference. Spot-checked against published charts from Daikin, Arkema (including its 5,000 ft chart), Honeywell, Chemours, Hudson and IRPC. 12 of 15 agree within 0.33 psi. Exceptions: R-513A 0.62 psi; R-449A dew pressures 0.2–1.9 psi low versus Chemours (about 0.5 F warm dew temperature); R-448A dew temperatures about 0.5 F warm versus Honeywell. CoolProp did not converge at a few points on some blends; those were filled by a local fit and compared with CoolProp's pseudo-pure model (R-410A: within 0.03 psi). Details are in each file's `generated` and `validation` blocks.
- **Templates:** every numeric limit and every rule threshold was traced by script to the text of the reference it cites (the only numbers not found verbatim are C-to-F conversions and "100% of nameplate" comparisons). All files pass their schema and an integrity check (every field, asset key and reference id resolves).
- **Engine:** `tools/reference_impl.py` runs 21 unit cases and 2 template cases. Psychrometric expected values come from CoolProp's humid-air functions, an independent implementation. All pass.
- **Review fixes made in the last pass:** charge flags now compare to the target you enter (±5 F superheat, ±3 F subcooling, California Title 24 RA3.2 installer tolerances, used only when the IOM gives none); TESP % of rated is graded ok/watch/alert so the 100%-vs-140% conflict only drives a watch; trend fields fill from the right superheat for TXV versus piston systems; static pressure added to CRAC/CRAH.

## Main open items (flagged in the files)

1. Emerson diagnostic table vs TruTech/Tomczyk: 4 rows differ (liquid restriction, low evaporator airflow, dirty condenser, low ambient).
2. Training sheet "rated TESP × 140% = max recommended" conflicts with NCI (100%). The filter-out ".50 / .4 in." flowchart steps were not found in any other source.
3. ANSI C84.1 maximum for 208 V systems: 228 V (AHRI 110) vs about 218–220 V (utility reproduction).
4. Lennox igniter resistance values, Heatcraft LVCM defrost termination (80 F vs 50 F), and ABB input frequency tolerance conflict between sources.
5. Unverified: freeze stat setting, boiler return temperature and delta T, glycol percentage, CSD-1 items, steam header height and Hartford loop details, CRAC underfloor static, VFD output current imbalance and carrier frequency guidance, ABB fault code meanings, induced-draft pressure switch method, contactor coil voltage range.
6. 7 of 15 refrigerant safety classes (R-123, R-134a, R-1234yf, R-404A, R-407C, R-507A, R-717) are the standard ASHRAE 34 designations but were not re-read in a primary source this pass.
7. Not shipped: a target temperature split table (the lookup table was not captured), heat pump heating airflow per ton (no source found).

## Regenerating

```
python3 tools/build_templates.py          # rebuild and check all templates (writes checklists/)
python3 tools/reference_impl.py           # run golden cases
python3 tools/reference_impl.py --write   # rewrite tests/golden-cases.json
python3 tools/build_references.py references.json
```

The refrigerant scripts need `pip install CoolProp numpy`: run `gen_refrigerants.py <raw_dir>`, then `fill_gaps.py <raw_dir>`, then `REFRIG_RAW=<raw_dir> python3 finalize_refrig.py refrigerants/`. The template tools need `jsonschema`.
