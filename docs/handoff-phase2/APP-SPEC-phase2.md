# Field service app: build spec, phase 2 addendum

Adds to `APP-SPEC.md`; where the two differ, this file wins. The reference implementation is `tools/overlay_impl.py` (it extends phase 1's `tools/reference_impl.py`); the app must pass `tests/golden-cases-phase2.json` as well as phase 1's `tests/golden-cases.json`.

## A1. Schema 1.1.0

All additions are optional, so phase 1 files load unchanged. New keys: `template_kind`, `extends`, `manufacturer.aliases / controllers / scope_note / match_asset`, `fault_codes`, `data_tables`, `target_overrides`, `coverage`, `section.after`, condition ops `glob` / `not_glob`, compute `table_lookup_2d`, pattern cells `normal_or_high` / `normal_or_low`. Import validation as in APP-SPEC 12, plus: an overlay must have `extends` and `manufacturer.make`; a base must have at least one mode and no `target_overrides`.

## A2. Model and make matching

- **Glob** (`glob`, `not_glob`, model lists): `*` any run, `?` one character. Before matching, upper-case both sides and remove spaces, hyphens, slashes and dots. `ACH580-01*` matches `ACH580-01-12A7-4` and `ach58001-12a7`. A plain glob is a full match.
- **Model lists** (`manufacturer.models`, item `models`): each entry is a prefix, so it gets an implicit trailing `*`. `G61MP-36B-045` matches `G61MP-36B-045-07`.
- **Make**: compare lower-case letters and digits only (`Data Aire` = `dataaire`).
- **Which asset field**: `manufacturer.match_asset` names the asset keys to read, first filled wins. Default `make` / `model`. VFD overlays read `drive_make` then `make`, and `drive_model` then `model`, so a Trane unit with an ABB drive picks up the ABB overlay. Copeland reads `compressor_make` then `make`.
- Ranges printed in documents (for example `KBN081-KBN286`, `48TC*04-07`) are kept as text in `applies_to_text`, never turned into globs.

## A3. Picking overlays for a check

For each overlay whose `extends` is compatible with the check's base (A4):

1. Make or alias matches (A2), and either no model is entered or `manufacturer.models` matches it (or the overlay has no model list): **apply** automatically.
2. Otherwise, if the asset's `controller` matches one of `manufacturer.controllers` (either contains the other, both at least 3 characters, after the make normalisation): **offer** it; the tech taps to add.
3. Otherwise not listed, but the tech can add any compatible overlay by hand from the template picker.

Sister brands are not aliases. Show the applied overlays on the check header with a remove button. Store the overlay ids and versions in the check like the base version (existing checks keep what they started with).

## A4. Version compatibility

`extends: "<id>@<x.y.z>"` is compatible with a base when the id matches, the major version matches and the base version is equal or newer. `vfd@1.1.0` fits `vfd` 1.1.0 and 1.4.2, not 1.0.0 or 2.0.0. The chiller overlays extend `@1.0.0` because the chiller bases did not change.

## A5. Merge

Apply overlays in the order picked, onto a copy of the base:

- `sections`: insert after the section named in `after`; if none, before the base's last section (close-out stays last). Same id replaces.
- `fields`, `fault_codes`, `data_tables`, `known_issues`, `manufacturer_notes`, `rules`: same id replaces, otherwise added.
- `asset_fields`: a new key is added; a key the base already has keeps the base definition.
- `target_overrides`: each `{field, targets[]}` is put in front of that field's existing targets; the first target whose `when` matches is the one evaluated. An override for a field the base does not have is skipped and logged.
- `references`: union.

Keep a merge log (applied / skipped and why) on the check for support.

## A6. Item scope

Overlay entries with a `models` list are evaluated per asset:

- model entered and in the list: show.
- model entered and not in the list: hide (in fault lookup, list it under "other models" so the tech can still see it).
- model not entered: show with a "model not entered" flag.

Every scoped item has a scope note that says what it does not cover. Show it with the item.

## A7. Overlay checks and maintenance

Manufacturer special checks and maintenance items are pass/fail fields with an `info` target (status and refs, no limits). Special checks show in Troubleshooting and Comprehensive; maintenance items in Comprehensive. Their `show_if` already applies A6.

## A8. Fault lookup

One search box per check, across the merged template's `fault_codes`:

1. Normalise the query to upper-case letters and digits. Exact match on any entry's `match` keys (these include alternates such as `2310` for ABB `A2B1 / 2310`, `8`, `W8`, `A8` for Danfoss Warning/Alarm 8, and `3`, `3FLASH` for "3 flashes").
2. Then first-column matches in `data_tables` of kind `fault_list`.
3. Then substring matches in code and title.

Each hit shows code, title, meaning, checks, reset, controller, page, status and scope (A6). Codes not in the list: say "not in the documents read; use the manual". Never guess a meaning.

## A9. Table lookup

`table_lookup_2d(table:<id>, row, col)` reads a `lookup_grid` data table. Each input rounds to the nearest grid value (halves up) on an even grid; on an uneven grid, to the nearest value within half the local spacing. Outside the grid, or a blank cell, gives no value (and the template's rule tells the tech to remeasure). The rounding is the app's choice, not the source's. Example: split-ac-hp `air_target_split_t24`, return 75 F DB / 62 F WB gives 19.3 F. `air_split_dev` uses `air_target_split|air_target_split_t24`, so a target the tech types wins over the table.

## A10. Pattern cells

`normal_or_high` matches a reading of normal or high; `normal_or_low` likewise. `any`, and any cell whose reading is blank, is not scored (it adds to neither the match count nor the total). Rank by matches (most first), then by fewer scored cells; remaining ties keep table order (phase 1 rule).

## A11. Coverage block

Each overlay's `coverage` lists sourced / unverified / missing / blocked in words. Show it on the overlay's info page so the tech knows what the overlay does not cover. A stub overlay (no items) exists so the picker can say "no manufacturer data for this brand yet; use the manual" instead of showing nothing.
