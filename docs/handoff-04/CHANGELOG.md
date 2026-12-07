# Changelog: field-app-handoff-04

Dense printables (Part A) and the app density spec (Part B). Built 2026-12-07.

## Targets

| Sheet | Target | Before (previous builder) | Now | Met |
|---|---|---|---|---|
| split-ac-hp | 4 or fewer | 12 | 4 | yes |
| rtu-gas-electric | 4 or fewer | 11 | 4 | yes |
| rtu-heat-pump | 4 or fewer | 10 | 4 | yes |
| crac-crah | 4 or fewer | 11 | 4 | yes |
| furnace-gas | 2 to 3 | 6 | 2 | yes |
| boiler-hot-water | 2 to 3 | 5 | 2 | yes |
| boiler-steam-low-pressure | 2 to 3 | 4 | 2 | yes |
| chiller-water-cooled | 2 to 3 | 7 | 3 | yes |
| chiller-air-cooled | 2 to 3 | 6 | 2 | yes |
| ahu | 2 to 3 | 6 | 3 | yes |
| vfd | 2 to 3 | 4 | 2 | yes |
| refrigeration-walkin-reachin | 2 to 3 | 10 | 4 | **no** |
| MASTER | 45 or fewer | 94 | 38 | yes |

**Missed: refrigeration-walkin-reachin, 4 pages.** It prints 210 ids, as many as the RTU heat pump, which also needs 4 pages. Getting to 3 needs roughly 450 pt less column height, which is about 35 rows. Hard rule 4 (0.8 in number space, 2.5 in text lines) and hard rule 5 (7 pt labels, 6 pt notes) set the row size, so the only ways left would break a rule or drop fields.

Coverage: 2007 of 2007 ids printed, 0 missing, 0 duplicates, 0 unknown (`docs/printable/coverage-report.txt`).

## Part A: printables

New builder in `tools/printable/` (see its README). Run: `python3 tools/printable/build_printable.py data/templates docs/printable`.

### Layout changes

* Landscape letter, 3 columns, 18 pt side margins. The previous builder was portrait.
* Page 1: one-line title, the header lines, one condition-tag legend, then the job section as a band across all 3 columns.
* Refrigeration sheets (split, both RTUs, CRAC, walk-in): a circuit panel on page 1 with the circuit diagram heading the middle column and the five test-point blocks around it: design, ① discharge and ⑤ suction on the left; diagram and ④ evaporator in the middle; ② condenser and ③ liquid line on the right. The pattern section, the pattern table and the refrigerant log follow, then the nameplates.
* Everything else flows down the columns in template order.
* Close-out band on the last page: rows-mode tables across the page (AHU sensors, 6 rows), then the steps table (2 columns wide, 5 rows, was 8) with the findings beside and below it.
* Phase and pair groups: L1/L2/L3, L1-L2/L2-L3/L1-L3, L1-ground, T1-T2, C-R/C-S/S-R, dry bulb/wet bulb, inlet/outlet, entering/leaving, supply/return, high/low and min/max print as one label with one writing space per reading. Each reading still has its own id and space.
* Conditions print as short tags after the label, explained once in the page 1 legend, instead of a sentence under each field.
* Units sit in the label, in grey ("Suction pressure (psig)"), so the writing space is all blank.
* Formula hints print at 6 pt.
* Pattern table: column labels turned 90 degrees, title in the corner cell.
* Static pressure diagram: ports shown as numbered badges; the separate port blank lines were dropped because each port is already a field row.
* Footer: one line with the form id, page n of m (and the sheet title from page 2 where it fits) and the note that normal values and sources are in the app.
* Master: cover, linked contents page, bookmarks and master page numbers, as before.
* `build_pdfs.py` and `p3_components.py` from the previous builder are no longer used. They are not in this package; archive them in the repo when you drop the new files in.

### Reordering (hard rule 3)

Section order now differs from template order only here:

| Sheets | Move | Why |
|---|---|---|
| split-ac-hp, rtu-gas-electric, rtu-heat-pump, crac-crah, refrigeration-walkin-reachin | circ_design, circ_discharge, circ_suction, circ_evap, circ_condenser, circ_liquid moved up to page 1 (circuit panel), ahead of the power, control, static, airside, room, box, evaporator-unit and lineset sections that come before them in the template | the readings sit around the diagram at the points they are taken, as on the Emerson 2018ECT-3 form |
| same | inside the panel, circ_evap prints after circ_suction and before circ_condenser and circ_liquid (template order: condenser, liquid, evap) | evaporator block sits under the diagram, where test point ④ is |
| same | circ_pattern, the pattern table and circ_refrig_log follow the panel, then the nameplates | keeps the circuit work together |
| ahu | sensors moved from between ahu_controls and economizer to the close-out band | it is a 6-row table and needs the full page width |
| refrigeration sheets above | nameplate blocks: previously right after the job section; now after the circuit block | page 1 room goes to the job band and circuit panel (on the other sheets the nameplates still follow the job section) |

The previous builder also regrouped sections into parts with banners; those banners are gone and sections follow template order apart from the moves above.

### Data

* "troubleshooting" added to `modes` wherever it was missing (as the brief asked; done in assembly, every template).
* split-ac-hp: `cb_ambient_co` (Ambient CO) is first in "Job and conditions". It took the indoor-type part of the gas-heat section's condition (indoor unit type empty or gas furnace) as its own `show_if`, so it still shows only where gas heat can apply; the scope part of that condition was not copied. This mirrors the split-ac-hp.pdf you attached, which shows it there; the phase 3 template in the project files still had it in gas heat. **UNVERIFIED** against your repo's JSON. If your `split-ac-hp.json` differs, use yours: the builder prints whatever is in `data/templates`.
* No other data changes.

### Hard rules

1. Every field and asset field prints exactly once: coverage passes, 2007 ids.
2. No target values or normal ranges. The NCI TESP budget caption on the static diagram was dropped because it states normal values. Units stay. SAFETY notes print in full, bold 6.5 pt.
3. Reordering: listed above.
4. Number writing space 58 pt (0.8 in is 57.6 pt). Text lines 181 pt (2.5 in is 180 pt) or the full column.
5. Labels 7 pt; notes, conditions and hints 6 pt.
6. Master, one PDF per template, per-unit nameplate blocks with one column per unit for repeats, circled test points and static port labels: all kept.

## Part B: app density spec

* `APP-DENSITY-SPEC.md`: exact dp and sp values for every field type, number groups (phase sets and pairs), help and safety handling, fail notes, repeats (tabs, compare grid, steps), section and unit headers with filled/total counts and severity chips, and the asset screen. Touch targets 48 dp, with three read-only exceptions listed in its section 10.
* Mock in `docs/app-density/`: split-system check screen at 412 dp (HTML and PNGs), before and after, a states sheet and the asset screen. Generators in `tools/app-mock/`.
* Readings fully visible on one screen at 412 × 915, averaged over four scroll positions: 3.5 before, 9.0 after (best position 4 → 12). Whole list: 35.4 screens before, 15.0 after. At 360 × 780: 2.75 → 6.5, and 44.3 → 19.2 screens.
* Grouping rule fixes found while checking all 12 templates: never cut a bracket ("Condenser water … (from tower)" stayed two rows instead of a broken caption), and never split a phase set (three-phase "Compressor amps L1 (common on single phase)" stays a row with L2 and L3 rather than one row plus a pair).
* No data, ids, conditions or engine behaviour changed.

UNVERIFIED in Part B: the "before" mock is an emulation of the supplied Kotlin sizes, not a device capture; some Material 3 defaults (chip 32 dp, Switch 52 × 32, SegmentedButton height) were not checked this session; text was measured with DejaVu Sans in place of Roboto. Details in the spec's section 11.

## Package

* `tools/printable/`: builder, coverage check, README
* `tools/app-mock/`: mock and count generators, README
* `docs/printable/`: 12 sheet PDFs, MASTER-field-checklists.pdf, coverage-report.txt
* `docs/app-density/`: mocks, PNGs, counts, groups list
* `data/templates/`: the templates these were built from
* `APP-DENSITY-SPEC.md`, `CHANGELOG.md`
