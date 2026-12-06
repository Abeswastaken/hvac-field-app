"""Write README.md for phase 2. The per-brand coverage table is generated from build/coverage.json;
the gap summaries per brand are hand-written from that file's 'missing' text.

Run:  python3 tools/build_readme.py
"""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
cov = json.load(open(os.path.join(ROOT, "build", "coverage.json")))
ovx = json.load(open(os.path.join(ROOT, "overlays", "index.json")))["overlays"]
refs = json.load(open(os.path.join(ROOT, "references.json")))["references"]

GAPS = {
    "Vertiv": "Current iCOM event meanings and factory setpoints/alarm limits, CW and PDX specifics, sensor tables, bulletins (manuals cut off at about p. 45-60).",
    "Stulz": "E2 alarm list, factory setpoints, CyberAir maintenance intervals, switch settings, sensor tables.",
    "Data Aire": "dap4 alarm list, gForce intervals, switch settings, sensor tables.",
    "Schneider Electric": "InRow DX alarms and pressures, sensor tables; Altivar ATV212/ATV630 fault codes, parameters and maintenance (past the extraction cut), ATV320.",
    "Carrier": "Furnaces and chillers: no document reached (stubs). ComfortLink/SystemVu alarm tables, defrost board codes, thermistor tables.",
    "Bryant": "Furnaces, 581J heat pump, Evolution codes (stubs for furnace and RTU heat pump). Payne not researched.",
    "Trane": "ReliaTel defrost and ignition data, RTRM error list, S9V2/S9X2 E-codes, CenTraVac diagnostics and maintenance, CGAM/RTWD/RTAF.",
    "American Standard": "No American Standard-branded AC/HP or RTU document read (RTU stubs); furnace E-code table.",
    "Lennox": "M3 alarm codes 9 and up, M2/M4 tables, RTU ignition codes, RTU heat pump (stub), SL297/ML296 codes, high-altitude kit numbers, igniter part numbers.",
    "York": "Simplicity UCB flash codes, 10K sensor table, residential HP defrost codes, furnace igniter specs, YK OptiView trip values, YCAL/YLAA/YVAA alarms.",
    "Daikin": "Rebel MicroTech alarms, DCC/DSG board codes, DM96VC codes, chiller MicroTech alarm tables and maintenance schedules.",
    "Goodman": "7-segment code tables, pressure-switch charts for GMVM97/GMVC96/GM9C80, altitude kits, defrost board codes, bulletins.",
    "Rheem": "RTU-C alarm list, EcoNet outdoor codes and thermistor tables, furnace IFC code tables (R96V, R95T, R801T, R92P), igniter specs.",
    "Lochinvar": "Crest/Armor/FTXL combustion tables, water chemistry, Armor and FTXL, glycol max %.",
    "Weil-McLain": "Combustion targets, Evergreen fault list, Hartford loop dimension, Ultra/SlimFit/CGa, sensor tables, freeze fluid %.",
    "Burnham": "Alpine and K2, Series 2/3, V8H, Hartford loop dimension, MPC periodic testing table.",
    "Navien": "Everything (stub): no Navien document was readable.",
    "Viessmann": "Combustion CO2, fault codes, sensor tables, altitude settings (service PDFs not readable).",
    "Cleaver-Brooks": "Nearly everything: one item; steam overlay is a stub.",
    "Heatcraft": "Low/high pressure control settings, defrost termination thermostat rating, Smart Defrost Kit and InterLink codes.",
    "Copeland": "Dixell NTC table, XR60CX/XR75CX manuals, CoreSense codes, Demand Cooling setpoints.",
    "Danfoss": "Refrigeration: AK-CC/ERC/EKC alarms and defaults, AKS/EKS sensor tables. VFD: warnings/alarms 19-22 and 25 up, parameter defaults, switching frequency, FC 302.",
    "ABB": "Causes/actions for the rest of the ACH580 fault table, parameter defaults, switching frequency, ACS880 codes and maintenance, cable length, fan/capacitor intervals.",
    "Yaskawa": "Everything (stub): no Yaskawa document was reached.",
}
ALIASES = {}
for _e in ovx:
    _a = [a for a in _e.get("aliases", []) if _e["make"].lower().replace("-", " ") not in a.lower().replace("-", " ")
          and a.lower().replace(" ", "") != _e["make"].lower().replace(" ", "")]
    for a in _a:
        ALIASES.setdefault(_e["make"], [])
        if a not in ALIASES[_e["make"]]:
            ALIASES[_e["make"]].append(a)
ALIASES = {k: ", ".join(v) for k, v in ALIASES.items()}

by = collections.OrderedDict()
for o in cov["overlays"]:
    b = by.setdefault(o["make"], {"ov": [], "st": collections.Counter()})
    b["ov"].append(o)
    b["st"].update(o["items_by_status"])
rows = []
for make, b in by.items():
    n = sum(o["items"] for o in b["ov"])
    src = b["st"]["verified"] + b["st"]["secondary"]
    unv = b["st"]["unverified"] + b["st"]["conflicting"]
    stubs = sum(1 for o in b["ov"] if o["items"] == 0)
    name = make + (f" ({ALIASES[make]})" if make in ALIASES else "")
    rows.append(f"| {name} | {len(b['ov'])}{f' ({stubs} stub)' if stubs == 1 else f' ({stubs} stubs)' if stubs else ''} | {src} ({b['st']['verified']} verified) | {unv} | {GAPS.get(make, '')} |")
stubs = [e["id"] for e in ovx if e.get("stub")]
p2 = [r for r in refs if r["id"].startswith("P2-")]
st = collections.Counter(r["status"] for r in p2)
items = sum(e["items"] for e in ovx)

README = f"""# Field app handoff, phase 2

Phase 2 adds manufacturer overlays, resolves what it could of phase 1's open items 1-7, adds a target temperature split table and printable fill-in checklists. Everything app-facing is in the phase 1 formats; the template schema moves to 1.1.0 and stays backward compatible.

Accuracy rules as in phase 1: every value points to `references.json` with a status, nothing is invented, and unverified or conflicting values never raise more than a watch. Fault codes, setpoints, sensor tables and known issues come only from manufacturer documents that were actually read; a brand with nothing readable gets a short stub overlay that says so.

## How it fits on top of phase 1

Phase 2 is a layer. Load phase 1, then phase 2: a phase 2 file replaces the phase 1 file at the same path; everything else in phase 1 stays.

| Path | Phase 2 content |
|---|---|
| `schema/template.schema.json` | 1.1.0. Every phase 1 template still validates. Additions are optional (list in CHANGELOG section 1). |
| `references.json` | Complete: 1,144 references (phase 1's 103, 24 of them updated, plus {len(p2)} new). Replaces phase 1's. |
| `checklists/` | The 10 base templates that changed (now 1.1.0) and a complete `index.json` for all 12. The two chillers did not change: their phase 1 files (1.0.0) stay, and the index says so (`shipped_in`). |
| `overlays/` | New: {len(ovx)} manufacturer overlays (JSON plus a readable .md each) and `index.json`. |
| `refrigerants/` | 7 refrigerant files whose safety class is now verified (values unchanged). Phase 1's `index.json`, other refrigerants and `altitude.json` stay. |
| `printable/` | One fill-in PDF per base template and `MASTER-field-checklists.pdf` (98 pages, linked contents, bookmarks). |
| `tests/golden-cases-phase2.json` | 44 cases for the new engine parts. Phase 1's `golden-cases.json` stays and still passes. |
| `APP-SPEC-phase2.md` | Addendum to `APP-SPEC.md`: overlay selection, merge, model matching, fault lookup, table lookup. |
| `CHANGELOG.md` | Every new or changed value and its source. |
| `tools/` | Build scripts. Run from this folder with phase 1 beside it as `field-app-handoff/` (see Rebuilding). Don't copy `tools/` over phase 1's. |
| `build/` | Build records: reference changes, template comparison, coverage, builder diffs. |

## Overlays

An overlay is a template with `template_kind: "overlay"` and `extends: "<base>@<version>"`. It adds manufacturer checks (as pass/fail fields), maintenance items, fault codes, tables (setpoints, sensor resistance, parameters, specs), known issues, notes and model-specific target overrides. The app applies it automatically when the asset make or an alias matches, offers it when only the controller matches, and lets the tech add any compatible overlay by hand. Sister brands are not aliases (an Armstrong Air furnace does not pull the Lennox overlay).

Model scope is explicit. Every item that applies to particular models carries the model list and a scope note saying what it does not cover ("known issue on this model, not others"). When the asset's model is entered and not on the list, the item is hidden; when no model is entered, it shows with a "model not entered" flag.

{len(ovx)} overlays, {items} sourced items. Stubs (no readable manufacturer document, overlay says so): {", ".join(stubs)}. AHU has no overlays: no brand list was given for it.

## Coverage by brand

"Sourced" = verified (read in the manufacturer's document) or secondary (read once, garbled, superseded edition or third-party copy). "Unverified / conflicting" = included with that status, capped at watch. "Missing" = looked for and not found or not readable; nothing was filled in for these.

| Brand (aliases) | Overlays | Sourced items | Unverified / conflicting | Missing |
|---|---|---|---|---|
{chr(10).join(rows)}

All brands: per-overlay sourced / missing / blocked text is in each overlay's `coverage` block and in `build/coverage.json`.

## Open items 1-7 (phase 1 README)

| # | Item | Phase 2 result |
|---|---|---|
| 1 | Emerson diagnostic table vs TruTech/Tomczyk | Partly resolved. The photo was re-read and the transcription is right, so the differences are real. Liquid restriction (subcooling normal or high, Goodman) and low outside ambient (superheat normal or high, Sporlan) corrected and verified. Low evaporator airflow (subcooling) and dirty condenser (superheat, subcooling): no manufacturer statement either way, so those cells are not scored and the rows stay conflicting. |
| 2 | 140% TESP rule, filter-out .50/.4 steps | Explained. The one published description of the 140% rule (measureQuick) uses it as a sign the ducts are the main restriction and keeps rated TESP as the limit, so it agrees with NCI and the training sheet misstates it. Limit is 100% of rated (B5, secondary: trade sources only). The filter-out steps are still not found anywhere else (unverified). |
| 3 | 208 V maximum | Still conflicting. C84.1 via several utility reproductions: 208Y/120 Range A 197-218 V, Range B 191-220 V. AHRI 110 (2016 and 2024) prints 228 V for 208 V nameplate equipment with no reason. Recommendation unchanged: flag supply above 218 V (Range A) and 220 V (Range B); never treat 228 V as a pass. C84.1 itself is paywalled. |
| 4 | Igniter, Heatcraft LVCM, ABB input frequency | Igniter resolved (verified): resistance is part-number specific, not material specific; Lennox and Goodman values are model overrides in their furnace overlays. LVCM still conflicting (80 F and 50 F, re-read in four Heatcraft documents, unchanged since 2020): use the nameplate or controller setting. ABB frequency still conflicting (47-63 Hz read in the ACS580-01 hardware manual; ACH580-01 manual not read); matters only on generator power. |
| 5 | Unverified list | Resolved: freeze stat (factory values for named controls), condensing return temperature / flue dew point, boiler delta T (Knight 60 F shutdown read), induced-draft pressure switch method (Goodman), ABB fault codes (57 codes in `vfd--abb`), ABB input imbalance (3%, for the drives read). Partial: glycol (type rules sourced, concentration still unverified), steam piping (header and skimming sourced, Hartford loop dimension not), VFD carrier frequency (drive examples only). Not resolved: CSD-1 test items, CRAC underfloor static, VFD output current imbalance and cable length, ABB fan/capacitor intervals (year columns unreadable), contactor drop and coil voltage (not researched: the search budget ran out). |
| 6 | 7 refrigerant safety classes | Resolved: read in IMC Table 1103.1 as adopted by the 2021 Seattle and 2022 NYC mechanical codes (which tabulate ASHRAE 34). ASHRAE 34 itself not read (paywalled). Values unchanged. |
| 7 | Target split table, heat pump heating airflow | Target split table added to split-ac-hp (`t24_target_split`, secondary). Heat pump heating airflow: no manufacturer document read gives one heating CFM/ton distinct from cooling; manufacturer examples are listed on the airflow target, each for its own equipment. |

## Target temperature split table

California Title 24 2008 Reference Appendices, Table RA3.2-3 (return DB 70-84 F by return WB 50-76 F), read three times with all cells agreeing except one resolved from the verbatim row. Status secondary: the 2008 edition is superseded and the 2013 and 2022 editions dropped the method. The table states no altitude correction; at about 5,000 ft treat a deviation as a prompt to check airflow, not as proof. Rounding the entered DB and WB to the nearest whole degree (halves up) is the app's choice, not the source's. A blank cell or a reading outside the table gives no target, and a rule says to remeasure. A manual target entered by the tech wins over the table.

## Printable checklists

Emerson-checklist style, fill in by hand: page-1 header and asset block, then Operational, Comprehensive, Troubleshooting and Close-out parts, with incoming power, low-voltage/control power and, on air-moving units, the static pressure port diagram. Each field prints once, in the first part that uses it, so paper reads Operational, then Comprehensive, then Troubleshooting; the app opens Troubleshooting first. Say if you want the paper order flipped. Targets are not printed (units are); normal values and sources stay in the app. Built from the final bases: the 10 phase 2 templates and the 2 phase 1 chillers.

## How it was checked

- Research: 13 research files, 1,041 items, each with document, page and quote. Documents were read through a web fetch tool that returns extracted, sometimes summarised text, not the raw PDF; quotes can be lightly paraphrased, page numbers can be one off from the printed page, and long PDFs stop at about 100,000 characters (that is where most "missing" items come from).
- Independent spot check: 55 items re-read from their sources by a separate pass: 53 matched, 2 partial. Both partials are corrected (CHANGELOG section 5), with 3 scope notes added and 1 status capped from the same pass.
- Schema: every phase 1 and phase 2 template validates against 1.1.0.
- Integrity: every field, asset key and reference id in every base and overlay resolves; each overlay is merged onto its base and the merged template re-checked (0 errors).
- Engine: `tools/overlay_impl.py` (selection, merge, glob and model matching, version compatibility, table lookup, fault lookup, pattern scoring) passes its 44 golden cases, each expected value checked by hand. Phase 1's golden cases pass on the phase 2 bases (the 2 CoolProp cross-checks skip here because CoolProp is not installed; they are not failures).
- PDFs: every file opens; the master's 60 contents links and bookmarks land on the right headings; page footers match; pages spot-rendered.

## Rebuilding

```
python3 tools/build_all.py
```

Runs, in order: schema, references, base templates, ship bases and index, refrigerants, overlays, phase 2 golden cases, phase 1 golden cases on phase 2 bases, PDFs, CHANGELOG, this README's coverage table. Needs `jsonschema`, `reportlab`, `pypdf` and poppler (`pdfinfo`, `pdftotext`). The research notes in `tools/research/` are inputs, not rebuilt. Nothing is written into the phase 1 folder.
"""
open(os.path.join(ROOT, "README.md"), "w").write(README)
print("README.md written,", len(README.splitlines()), "lines")
