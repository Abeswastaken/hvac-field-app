# Field service app: build spec

A personal, sideloaded Android app for one HVACR tech: sites, assets, checks (troubleshooting / comprehensive / operational), a P-T chart, a P-H chart, a psychrometric chart and short printable reports. It works fully offline.

This spec goes with the data files in this package. Where it says "see `x`", that file is the source of truth and this document only explains how the app uses it.

**Accuracy rule for the whole app:** a number the app shows as "normal" must come from a template target, and every target carries a source id and a status (`verified`, `secondary`, `training_sheet`, `practice`, `unverified`, `conflicting`; the legend is in `references.json`). The app never invents a range, never hides a status, and never raises `unverified` or `conflicting` items above "watch".

---

## 1. Stack

Recommended: **Kotlin + Jetpack Compose + Room (SQLite)**, single-activity, offline only.

| Need | Library |
|---|---|
| UI | Jetpack Compose, Material 3 |
| Storage | Room; JSON columns via kotlinx.serialization |
| Photos | CameraX; files in app-private storage, paths in Room |
| Data-tag OCR (optional) | ML Kit Text Recognition v2 (on-device, bundled model, so it works offline) |
| Print / PDF | Android `PrintManager` with a `PrintDocumentAdapter` rendering the report; `PdfDocument` for share-as-PDF |
| Copy | `ClipboardManager` (plain text report) |
| Charts | Compose `Canvas` (P-T list, P-H dome, psych chart). No chart library needed. |
| JSON Schema validation on import | networknt json-schema-validator (or validate the subset in code) |
| Distribution | Signed release APK, sideloaded. No Play Store, no network permission needed. |

Flutter (Dart, sqflite/drift, camera, google_mlkit_text_recognition, printing) is a workable alternative if the other project prefers it. The engine logic below is language-neutral, and `tools/reference_impl.py` is the reference to port.

---

## 2. Data model

All units are I-P (F, psig, in. w.c., V, A). Store raw entered values; never store converted or rounded values in place of what was typed.

### 2.1 Settings (single row)

| Key | Type | Default | Notes |
|---|---|---|---|
| tech_name | text | "" | Report header toggle |
| default_elevation_ft | number | 5000 | Used when a site has no elevation |
| gauge_reads | enum `local_atmosphere` / `sea_level_absolute_offset` | local_atmosphere | See §7.1. Analog gauges and most digital manifolds read relative to local air pressure. |
| pt_default_refrigerant | text | "R-410A" | |
| report_toggles | json | all on | Last-used report toggles (§11) |
| units | enum `IP` | IP | SI display can come later |

### 2.2 Site

| Field | Type | Required |
|---|---|---|
| id | uuid | yes |
| name | text | **yes (the only required field)** |
| address, contact_name, contact_phone, notes | text | no |
| elevation_ft | number | no (falls back to Settings.default_elevation_ft) |
| created_at, updated_at | timestamp | auto |

### 2.3 Asset and AssetRevision

An asset is a unit on a site. It stays editable, and **every saved change creates a revision** so old checks still show the nameplate data they were done against.

**Asset** (current state)

| Field | Type | Notes |
|---|---|---|
| id, site_id | uuid | |
| tag | text | Customer's tag / unit number, e.g. "RTU-3" |
| equipment_type | enum | See §13 (e.g. `rtu`, `split_heat_pump`, `vfd`) |
| make, model, serial | text | |
| refrigerant | text | Refrigerant id from `refrigerants/index.json` (e.g. "R-454B") |
| nameplate_volts, nameplate_volts_min, nameplate_volts_max, phase, mocp | number | Common electrical keys |
| drive_info | json | VFD make/model/rating/firmware where present |
| attrs | json | **All other asset keys** a template asks for (`asset_fields` in each template, e.g. `compressor_rla`, `metering_device`, `crankcase_heater_w`). Keyed by `key`. |
| photo_ids | list | Data tag, unit, disconnect, etc. |
| current_revision | int | |
| created_at, updated_at | timestamp | |

**AssetRevision**: `asset_id`, `revision` (1, 2, ...), `snapshot` (the full asset JSON at that revision), `changed_keys`, `changed_at`, `reason` ("edited on asset screen" or "changed during check <id>").

Rules:
- Template fields with `asset_link` pre-fill from the asset. If the tech edits a linked value inside a check and confirms "update the asset", the asset gets a new revision. Without confirmation, the value stays in the check only.
- Asset keys with `per_instance_of` (for example a per-compressor RLA) are stored as arrays: `attrs.compressor_rla = [32.1, 32.1]`.
- A template can add asset keys the asset does not have yet. Show them as empty asset fields; never block a check on them.

### 2.4 Check

| Field | Type | Notes |
|---|---|---|
| id, asset_id | uuid | An asset can be added with or without a check |
| asset_revision | int | Revision current when the check was started (and updated if the check changes the asset) |
| template_id, template_version | text | **A check keeps the template version it was started with**, even after a newer template is imported (§12) |
| mode | enum `troubleshooting` / `comprehensive` / `operational` | Can be switched at any time (§4) |
| started_at, completed_at | timestamp | |
| elevation_ft | number | Copied from the site at start; editable |
| values | json map | `field_id` or `field_id[n]` -> value (§5.3) |
| overrides | json map | Trend fields the tech set by hand (so auto-fill never overwrites them) |
| repeat_counts | json map | Instances per repeat group, e.g. `{"circuit": 2, "compressor": 2}` |
| photo_ids | list | |
| report_snapshot | text | Last generated report (optional cache) |

### 2.5 Other tables

- **Photo**: id, owner (site/asset/check + optional field id), file path, taken_at, caption, ocr_text (raw), ocr_applied (json of key -> value accepted).
- **TemplateRecord**: id, version, json (verbatim), imported_at, source ("bundled" / file name), active (bool). Several versions of one id can exist.
- **RefrigerantRecord**: id, json (verbatim), imported_at, source.
- **ReferenceLibrary**: `references.json` stored verbatim; the app looks up ids from targets, rules and known issues.

---

## 3. Screens

```
Sites (search, +)
 └─ Site (details, elevation, assets list, +)
     └─ Asset (nameplate/attrs, photos, revisions, checks newest first, "+ New check")
         └─ Check (mode switch, sections, live flags, findings) ─ Report preview (toggles, print, copy, share PDF)

Bottom bar / drawer: Sites · P-T chart · P-H chart · Psych chart · Library (templates, refrigerants, references, import) · Settings
```

- **Sites:** list with search by name/address. "+" asks only for a name.
- **Site:** details card, elevation (with "uses default 5,000 ft" hint when empty), assets list with tag, type and last check date. "+" adds an asset.
- **Add asset:** type, tag, make/model/serial, refrigerant, electrical, photo of the data tag (OCR offer, §10). Two save buttons: **Save asset** and **Save and start check**.
- **Asset:** nameplate card, attrs grouped by the asset's template `asset_fields` labels, photos, revision history (diff of changed keys), checks list newest first with mode, date, top flags, and **+ New check** (template picker filtered by `equipment_types`, then mode).
- **Check:** see §4–§6. A sticky header shows mode chips, a count of flags by severity, and a "Report" button.
- **Library:** imported templates/refrigerants with version, status counts, and the status note; import button (§12); reference lookup by id.

---

## 4. One sheet, three modes

Each template is one sheet. A section lists the modes it shows in; a field may list its own `modes` to narrow that (a field never widens its section). Values are stored once per field id, so **readings backfill across modes**: a suction pressure taken in Operational mode is already filled when the tech switches to Troubleshooting.

- Switching mode never deletes values. Hidden values stay in the check and stay in the report if the tech keeps them on.
- `required_in` lists modes in which a field must be filled before "complete" (soft: warn, allow override).
- A mode table for each template is at the top of its `.md` file.

---

## 5. Template engine

Schema: `schema/template.schema.json`. Example: `schema/examples/template.example.json` (the split system template). Reference code: `tools/reference_impl.py` (class `Check`).

### 5.1 Structure

- `fields`: defined once, by `id`.
- `sections`: ordered; each lists field ids, `modes`, optional `show_if`, optional `repeat`.
- `asset_fields`: the asset keys this template reads (`asset:<key>`), with labels, units, choices and `ocr_keys`.
- `rules`, `pattern_tables`, `known_issues`, `manufacturer_notes`, `references`, `status_note`.

### 5.2 Field types

`number`, `integer`, `text`, `longtext`, `choice`, `multichoice`, `boolean`, `passfail`, `date`, `photo`, `computed`.

- Number entry: numeric keyboard with a **minus key** (static pressure and draft are negative).
- `decimals` sets display rounding only.
- `computed` fields are read-only and show their formula on tap (`fn(args)`), the inputs used, and "needs: x" when an input is missing.
- `help` shows as a one-line hint; `safety` shows as a highlighted line that cannot be hidden.

### 5.3 Repeat sections

A section with `repeat` appears once per instance: "Circuit 1", "Circuit 2". Sections that share a `group` share numbering (circuit 1 suction and circuit 1 liquid line are the same circuit). Groups used: `circuit`, `compressor`, `step`, `cond_fan`, `evap_fan`, `pump`, `chw_pump`, `cw_pump`, `tower_fan`, `sensor`.

- Values are stored as `field_id[n]`, n from 1.
- Default instance count comes from `count_from_asset` (e.g. `asset:circuit_count`), else `min`. The tech can add up to `max` or remove instances.
- **Inside an instance, computes, targets and rules use that instance's values.** A field that is not in a repeat section (e.g. `outdoor_db`, `pw_v_l1_l2`) resolves to its single value from inside any instance.
- A rule whose condition references fields of exactly one repeat group is evaluated once per instance; the flag says which instance ("Circuit 2: superheat high and subcooling low").

### 5.4 `show_if`

A condition (§5.7) on a section or field. Hidden items keep their values. Common: `asset:phase eq 3` shows L2-L3 and L1-L3 readings; `asset:metering_device in [txv, eev]` shows design subcooling.

### 5.5 Computes

`compute = {fn, args}`. Recompute on every change until nothing changes (computes feed computes). A compute with any missing input is empty, never zero.

**Argument forms**

| Form | Meaning |
|---|---|
| `field_id` | That field's value (instance-aware, §5.3) |
| `asset:<key>` | Asset attribute |
| `setting:site_elevation_ft` | Check elevation (site elevation, else default) |
| `"a\|b"` | Use a if filled, else b (e.g. `ce_psig\|cs_psig`) |
| `"a+b"` | Sum; empty if any part is empty |
| literal | Number, or one of `"dew"`, `"bubble"`, `"W"`, `"kW"` |

**Functions** (all in `tools/reference_impl.py`)

| fn | Formula | Notes / ref |
|---|---|---|
| `difference(a, b)` | a − b | |
| `abs_difference(a, b)` | \|a − b\| | |
| `sum(...)` | Σ | |
| `ratio_pct(a, b)` | 100·\|a\| / \|b\| | Absolute values, so negative static pressures work |
| `deviation_pct(m, r)` | 100·(m − r) / r | Capacitor vs rating, DC bus vs expected |
| `abs_deviation_pct(m, r)` | \|deviation_pct\| | |
| `sat_temp(p, side, refrigerant, elev)` | §7.2 | side `dew` for suction/evaporator, `bubble` for liquid/condensing |
| `superheat(p, t, refrigerant, elev)` | t − sat_temp(p, dew) | Used for suction and discharge superheat |
| `subcooling(p, t, refrigerant, elev)` | sat_temp(p, bubble) − t | |
| `imbalance_pct(a, b, c)` | 100·max\|xᵢ − avg\| / avg | NEMA method (A3). Voltage, current, winding resistance |
| `tesp(out, in)` | \|out\| + \|in\| | Signs ignored (B5) |
| `cfm_per_ton(cfm, tons)` | cfm / tons | |
| `expected_amps_resistive(P, V, phase, unit)` | W = P (unit "W") or 1000·P ("kW"); I = W/V (1-ph) or W/(√3·V) (3-ph) | Heat strips, crankcase heaters |
| `transformer_load_pct(A, V, VA)` | 100·A·V / VA | |
| `hydronic_fill_psig(h_ft)` | h / 2.31 + 4 | C9a |
| `max_operating_psig_for_relief(r)` | r − max(0.10·r, 5) | C9b |
| `dc_bus_expected(V_LL)` | 1.414·V_LL | E2 (secondary) |
| `bpi_min_draft_pa(T_out)` | T < 10 F: −2.5; 10–90 F: T/40 − 2.75; T > 90 F: −0.5 | C7a |
| `psy_dewpoint(db, rh)` | §9 | |
| `psy_rh_from_wb(db, wb, elev)` | §9, at local barometric pressure | |
| `psy_enthalpy(db, W)` | 0.240·t + W·(1061 + 0.444·t) Btu/lb | I-P conversion of B13 |
| `scale(a, k)` | a·k | Belt deflection 1/64 in. per inch of span, defrost fail-safe ×1.25 |
| `abs_plus(a, k)` | \|a\| + k | Condensate trap height from fan static |

### 5.6 Targets and flags

`target` is one object or a list. **With a list, the first entry whose `when` matches (or that has no `when`) applies.**

Kinds:

| kind | Pass when |
|---|---|
| `range` | min ≤ v ≤ max |
| `max` | v ≤ max |
| `min` | v ≥ min |
| `relative` | bounds from `relative_to` (field or `asset:` key) with `min_pct`/`max_pct` (r·(1+pct/100)) or `min_offset`/`max_offset` (r + offset) |
| `manufacturer` | No universal value. Show `text` and `examples`. **If it also carries bounds, they are a soft flag** at `severity_when_out` (normally "watch") |
| `info` | Never evaluated; text only |

Also on any kind:
- `min_from` / `max_from`: a bound taken from another value (e.g. nameplate min/max volts, MOCP, relief-valve-derived maximum, BPI minimum draft). If that value is empty, the static `min`/`max` applies; if neither exists, no flag.
- `abs: true`: compare \|v\|.
- `bands`: graded levels checked in order, **first match wins** (bounds inclusive). If no band matches, fall back to in/out of the bounds.
- `severity_when_out`: `watch` / `alert` / `critical` (default `alert`).

Evaluation (`Check.evaluate`):
1. No value, no target, or `info` → no flag.
2. Position: below / in / above against the bounds.
3. Severity: band if any matches, else `ok` when in, `severity_when_out` when out.
4. **Status cap: if the target's status is `unverified` or `conflicting`, severity is at most `watch`.**
5. Show next to the value: a colored chip, the target text, the source ids (tap to open the reference), and the status word. `unverified` and `conflicting` also show a warning icon.

Manufacturer examples (`examples[]`) are shown as "Example: Copeland PFV 197–253 V" with their ref, never applied as limits.

### 5.7 Conditions

Leaf: `{field, op, value}` where field is a field id or `asset:<key>`. Ops: `eq ne gt gte lt lte in not_in empty not_empty out_of_target above_target below_target in_target`. Groups: `{all: [...]}`, `{any: [...]}`, `{not: {...}}`. A comparison on an empty value is false (except `empty`).

### 5.8 Trend fields (`auto_from`)

Choice fields with high/normal/low (the Emerson pattern columns) pre-fill from another field's target position: below → low, in → normal, above → high. `"a|b"` uses the first field that has a value and a target position. A choice the tech makes by hand is recorded in `overrides` and never replaced by auto-fill.

### 5.9 Rules and "possible causes"

A rule is a condition plus `suggest_checks` and `possible_causes` (most likely first). On each change:
1. Evaluate all rules (per instance where §5.3 applies).
2. Show matched rules as cards: title, instance, suggested next checks in order, status, refs, notes.
3. Rank causes across matched rules: score = Σ 1/(position in that rule's list, from 1). Higher first; ties keep first-seen order.
4. The report labels this **"Possible causes from readings"**, never "diagnosis". The tech's own "Most likely fault" field is what the report calls the fault.

### 5.10 Pattern tables (Emerson 2018ECT-3)

Columns name trend fields; rows give high/normal/low/any per column. Score each row by matching filled cells; show the top 3 with "4 of 5 match" and the row `notes`. The notes say where Emerson disagrees with TruTech/Tomczyk (status `conflicting` on four rows); show them.

### 5.11 Known issues and manufacturer notes

`known_issues[]` show on the check when `applies_to.condition` matches (or always if none), e.g. A2L service notes when `asset:refrigerant in [R-454B, R-32]`. `manufacturer_notes[]` show when the asset make (and model glob, if given) matches. Each is a short sourced note, not a procedure.

---

## 6. Static pressure entry

Templates use two layouts: **furnace/air handler** (split, furnace) and **packaged** (RTU, AHU, CRAC/CRAH).

Furnace layout follows the UA training diagram (`reference/static-pressure-measurement-diagram.jpg`), in airflow order:

| Point | Field | Training example |
|---|---|---|
| Return duct, upstream of filter | `sp_return_duct` | −.07 |
| After filter (before equipment) | `sp_after_filter` | −.33 |
| Equipment inlet (blower compartment) | `sp_unit_in` | −.46 |
| Equipment outlet (before coil) | `sp_unit_out` | +.48 |
| Supply plenum after coil | `sp_after_coil` | +.37 |

UI: draw the duct/filter/furnace/coil strip as in the diagram with a tap target at each test port. Each port shows the reading and its sign. The derived values sit on the strip between the ports: filter drop, coil drop, TESP (= .48 + .46 = .94 in the example), and each as % of rated with its budget (filter 20%, coil 40%, supply 20%, return 20%; NCI, matching the training sheet).

Grading of TESP % of rated: ≤100% ok (NCI); 100–140% **watch** (NCI says over, the training sheet calls 140% the maximum recommended, so the sources conflict); >140% alert (over both). The training flowchart's filter-out step (".4 in.") is shown as `unverified`. `tests/golden-cases.json` runs the diagram values through the template and lists the expected results.

---

## 7. Refrigerant data, altitude and saturation

### 7.1 Altitude

`p_atm (psia) = 14.696 × (1 − 6.8754e-6 × elevation_ft)^5.2559` (ASHRAE standard atmosphere; `refrigerants/altitude.json` has a 0–12,000 ft table). 5,000 ft → 12.228 psia, so a gauge at 5,000 ft reads about 2.47 psi higher than a sea-level chart for the same saturation temperature.

`psia = psig + p_atm(elevation)` when `gauge_reads = local_atmosphere` (default). Show the elevation used on every saturation result ("SST 32.7 F @ 5,000 ft"). If `gauge_reads = sea_level_absolute_offset` (some digital manifolds can be set this way), use 14.696.

### 7.2 Saturation lookup

Refrigerant files (`refrigerants/r-*.json`, schema `schema/refrigerant.schema.json`) store a 1 F table of `T_F, P_bubble_psia, P_dew_psia, h/s liquid and vapor` and a superheated grid. All pressures are **absolute**.

- `sat_temp`: find the two rows that bracket p_abs on the chosen side and interpolate **T linearly in ln(P)**. Outside the table → empty with "out of chart range".
- For any blend, **use dew for superheat and bubble for subcooling** (`has_glide` in `refrigerants/index.json`). For pure fluids the columns are identical; for azeotropes and near-azeotropes (R-507A, R-513A, R-410A, R-404A) they differ by a fraction of a degree; the zeotropes R-407C, R-448A, R-449A and R-454B have a real glide. The P-T screen shows both columns for blends.
- Accuracy notes in `refrigerants/index.json` give the worst deviation from published charts; show them in the P-T screen's info sheet (largest: R-449A dew about 1.9 psi low vs Chemours at one point; R-513A 0.62 psi; R-448A/R-449A dew temperatures about 0.5 F).

### 7.3 P-T chart tab

Refrigerant picker, elevation (site or manual), two-way entry: type a pressure to get temperature(s), or a temperature to get pressure(s). Scrollable table at 1 F steps with bubble/dew columns for blends, the safety class (A1/A2L/B2L...), and a "psig at <elevation>" header. Printable CSVs per refrigerant are in `refrigerants/printable-csv/`.

### 7.4 P-H chart tab

Modeled on `reference/ph-chart-training-website.png`: log-scale pressure (psia) vs enthalpy (Btu/lb), saturation dome from the saturation table, superheated isotherms from the grid. The enthalpy reference is ASHRAE (h = 0 at saturated liquid, −40 F), which the training chart also uses.

Optional "plot my cycle" from a check: point 1 suction (cs_psig, cs_temp), point 2 discharge (cx_disch_psig, cx_dlt), point 3 liquid (cl_psig, cl_temp), point 4 = h₃ at suction pressure. Show NRE = h₁ − h₄ and heat of compression = h₂ − h₁ as bars, like the training chart. Interpolate h for superheated vapor bilinearly in (ln P, T) on the grid; liquid h from the saturation table at the liquid temperature (subcooled liquid ≈ saturated liquid at the same temperature, label this approximation).

---

## 8. Electrical entry

- Voltage fields are flagged against **nameplate min/max** (`min_from: asset:nameplate_volts_min`). If the tag prints only a rating, the app pre-fills min/max as rating −10% / upper rating +10% (NEMA MG 1, A1) and marks them "pre-filled, edit if the tag says otherwise".
- 3-phase readings (L1-L2, L2-L3, L1-L3) appear only when `asset:phase = 3`; imbalance computes automatically with NEMA bands (≤1% ok, 1–2% watch, 2–5% alert, >5% critical).
- Every power section carries the live-dead-live safety line. Low-voltage/control sections include transformer load %.
- The ANSI C84.1 208 V maximum is `conflicting` (228 V in AHRI 110 vs about 218–220 V in a utility reproduction); it is shown as an example only.

---

## 9. Psychrometric chart tab

Equations: ASHRAE Fundamentals as captured in reference B13 (2001-edition constants), computed in SI internally and shown in I-P, **at the local barometric pressure from elevation**.

- p_ws over liquid water (0–200 C): ln p_ws = C8/T + C9 + C10·T + C11·T² + C12·T³ + C13·ln T (T in K, Pa), constants in B13 and in `reference_impl.pws_kpa`. Below 32 F the app shows "out of range" (no ice formula is sourced in this package).
- W from wet bulb: W = [(2501 − 2.381 t\*)·Ws\* − 1.006·(t − t\*)] / (2501 + 1.805·t − 4.186·t\*), Ws\* = 0.62198·p_ws(t\*)/(p − p_ws(t\*)).
- RH = p_w / p_ws(t), with p_w = W·p/(0.62198 + W).
- Dew point (0–93 C): t_d = 6.54 + 14.526·a + 0.7389·a² + 0.09486·a³ + 0.4569·p_w^0.1984, a = ln p_w (kPa).
- Enthalpy: h = 1.006·t + W·(2501 + 1.805·t) kJ/kg (I-P: 0.240·t + W·(1061 + 0.444·t) Btu/lb).

Chart: dry bulb 30–110 F on x, humidity ratio (grains/lb) on y, RH curves 10–100%, wet bulb lines, enthalpy scale, all redrawn for the site elevation. Plot points from a check (return, mixed, leaving coil, IT inlet) with a line for the coil process. Show the elevation on the chart title.

Test vectors (independent check with CoolProp HAPropsSI, in `tests/golden-cases.json`): 75 F DB / 62 F WB gives 48.1% RH at sea level and 50.8% at 5,000 ft; 75 F / 50% RH gives a 55.1 F dew point.

---

## 10. Photos and data-tag OCR

- Photos attach to a site, asset, check or a single field (`photo` fields such as `fd_photos`).
- **OCR (bonus):** after a data-tag photo, run ML Kit, then match text lines against every `ocr_keys` list in the asset's template `asset_fields` (`"RLA"`, `"R.L.A."`, `"MOCP"`, `"MAX FUSE"`...). Take the number that follows on the same line or the next line.
- Show a review sheet: key, label, OCR value, current asset value, accept checkbox. Nothing is written without the tech accepting it. When one label maps to several keys (`FLA` belongs to condenser fan, supply fan, pumps...), the tech picks which.
- Accepted values create an asset revision with reason "OCR from photo <id>".

---

## 11. Report (print / copy)

Short bullet report, plain text for copy, the same content formatted for print/PDF. Toggles (remembered in Settings):

| Toggle | Content |
|---|---|
| Name / date | Tech name, check date and time, mode |
| Site | Site name, address |
| Asset | Tag, type, make/model/serial, refrigerant (always short) |
| Readings | Filled fields with `report != false`, grouped by section, instance-labeled, with value, unit and flag word if not ok |
| Steps | Troubleshooting steps (`st_action` / `st_result`) in order |
| Most likely fault | `fd_most_likely`, then repairs, parts, recommendations, unit left status |
| Possible causes from readings | Ranked list (§5.9), off by default |
| Flags | Watch/alert/critical items with the target text and status |

Example (copy text):

```
Jake · 2026-12-06 14:20 · Troubleshooting
Acme Plaza, 123 Main St
RTU-3 · Packaged RTU gas/electric · <make> <model> s/n <serial> · R-410A

Readings
- Outdoor air 85 F
- Voltage 470 / 462 / 455 V, imbalance 1.7% (watch)
- Circuit 1: suction 105 psig, SST 32.7 F @ 5,000 ft, SH 29.3 F; liquid 330 psig, SCT 102.0 F, SC -2.0 F (low)
- Circuit 2: suction 118 psig, SH 13.3 F; SC 10.2 F

Steps
1. Checked filters: clean
2. Leak search circuit 1: oil at liquid line flare

Most likely fault: circuit 1 low charge from leak at liquid line flare
Unit left: running, follow-up needed
```

Keep it to what the toggles select; no paragraph text, no sources in the report body (the app keeps them).

---

## 12. Import and versioning

The app ships with the bundled files and can import more **without a rebuild**:

- **Templates:** a `.json` with `format: fieldapp.template` (or a `.zip` of several, or a `fieldapp.template_index`). Validate against `schema/template.schema.json`, then run the integrity checks that `tools/build_templates.py` runs (every referenced field, asset key and ref id resolves; no duplicate ids). Show errors by path; reject on any error.
- **Refrigerants:** `format: fieldapp.refrigerant`, validated against `schema/refrigerant.schema.json`; the table must be monotonic in pressure.
- **Versioning:** templates have `id` + semver `version`. Importing a higher version makes it the active one for new checks. **Existing checks keep the version they started with** (stored JSON). Importing the same id+version again asks before replacing.
- **`extends`:** a manufacturer template can name `base-id@version` and add or replace fields, sections, targets, rules or known issues by id (child wins). `manufacturer.make`/`models` (globs like `ZP*K5`) let the template picker suggest it when the asset matches.
- **References:** an import may include new reference entries; ids must be unique.
- Export: any template, refrigerant, or a check (JSON) for backup. A full backup = zip of the Room DB export + photos.

---

## 13. Equipment types and bundled templates

| equipment_type ids | Template | File |
|---|---|---|
| `rtu` | Packaged rooftop unit, gas heat / electric cooling | `checklists/rtu-gas-electric.json` |
| `rtu_heat_pump` | Packaged rooftop heat pump | `checklists/rtu-heat-pump.json` |
| `split_ac`, `split_heat_pump` | Split system AC / heat pump | `checklists/split-ac-hp.json` |
| `furnace` | Gas furnace | `checklists/furnace-gas.json` |
| `boiler_hot_water` | Hot water boiler | `checklists/boiler-hot-water.json` |
| `boiler_steam` | Low-pressure steam boiler | `checklists/boiler-steam-low-pressure.json` |
| `chiller_water_cooled` | Water-cooled chiller (with tower) | `checklists/chiller-water-cooled.json` |
| `chiller_air_cooled` | Air-cooled chiller | `checklists/chiller-air-cooled.json` |
| `crac`, `crah` | CRAC / CRAH | `checklists/crac-crah.json` |
| `ahu` | Air handling unit | `checklists/ahu.json` |
| `walk_in`, `reach_in` | Commercial refrigeration | `checklists/refrigeration-walkin-reachin.json` |
| `vfd` | Variable frequency drive | `checklists/vfd.json` |

`checklists/index.json` lists them with field/section/rule counts and status counts. Every template has incoming power and low-voltage/control power. Static pressure is on every air-moving template (RTUs, split, furnace, AHU, CRAC/CRAH); it is left off boilers, chillers, walk-in/reach-in refrigeration and the VFD.

---

## 14. Testing

- Port `tools/reference_impl.py` and make every case in `tests/golden-cases.json` pass: altitude, saturation lookups checked against Daikin's published 40 F point, imbalance, TESP, hydronic fill, relief, DC bus, BPI draft, heater amps, transformer load, psychrometrics (expected values from CoolProp), and two end-to-end template cases (training-diagram static pressure; a two-circuit RTU at 5,000 ft with per-circuit computes, auto trend fill and a matched rule).
- Validate every bundled file against its schema in a unit test.
- `python3 tools/build_templates.py` rebuilds and checks all templates; `python3 tools/reference_impl.py` runs the golden cases.

---

## 15. What is not verified (show these honestly in the app)

Each template's `status_note` and the `.md` files list counts by status. The main open items:

- Emerson 2018ECT-3 diagnostic table disagrees with TruTech/Tomczyk on 4 rows; the checklist sheet's superheat footnote is reversed (the app uses line temperature − saturation).
- Training sheet "rated TESP × 140% = max recommended" conflicts with NCI's 100%; the filter-out ".50 / .4 in." steps were not found elsewhere.
- ANSI C84.1 208 V maximum (228 vs about 218–220 V).
- Lennox igniter resistance values conflict between sources; Heatcraft LVCM defrost termination 80 F vs 50 F; ABB input frequency tolerance.
- Freeze stat setting, boiler return temperature and delta T, glycol percentage, CSD-1 items, steam header height, underfloor static, VFD output imbalance and carrier frequency, ABB fault codes: unverified.
- Charge tolerances (±5 F superheat, ±3 F subcooling) come from California Title 24 RA3.2 and are used only when the IOM gives none.
- No target temperature split table is shipped (the Title 24/Carrier lookup table was not captured).
