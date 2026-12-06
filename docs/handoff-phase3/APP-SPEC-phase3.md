# Field service app: build spec, phase 3 addendum (components)

Adds to `APP-SPEC.md` and `APP-SPEC-phase2.md`; where they differ, this file wins. The reference implementation is `tools/component_impl.py` (it extends phase 2's `tools/overlay_impl.py`, which extends phase 1's `tools/reference_impl.py`). The app must pass `tests/golden-cases-phase3.json` as well as the phase 1 and phase 2 golden cases. Case ids are given in brackets.

## C1. Schema 1.2.0

All additions are optional, so phase 1 and phase 2 files load unchanged. New keys: `components`, role-prefixed asset keys, `asset_field.component`, `asset_field.per_instance_of` for a repeating unit, `section.component`, `asset_key_migrations`, overlay `manufacturer.component` / `applies_when` / `match_asset.controller`, `scope_keys` on fault codes, data tables, notes and known issues, `manufacturer_note.component`, `known_issue.applies_to.component`, and `fail_note` / `fail_note_hint` on pass/fail fields. CHANGELOG section 1 describes each.

## C2. Components and asset keys

- A template with `components` describes one system asset made of units. Each component has a `role` (`outdoor`, `indoor`, `condensing_unit`, `evaporator`, `condenser`), a label, an optional `<role>.type` choice, and may be `optional` or `repeat` (evaporators: 1 to 6, count from `evaporator_count`).
- A unit's keys are written `<role>.<key>`: `outdoor.make`, `indoor.nameplate_volts_min`, `evaporator.model`. Keys without a prefix are system keys (refrigerant, nominal tons, metering device, thermostat model, circuit count).
- Each unit has its own optional tag, make, model, serial, data tag photos and nameplate keys. `asset_field.component` says which unit's card and data tag a key belongs to.
- **Primary unit.** The component with `primary: true` (split: outdoor; refrigeration: condensing unit; CRAC: room unit) mirrors its make, model and serial into the asset's core make / model / serial columns, so site lists, search and existing code keep working.
- **Repeating unit.** Every key of a repeating component carries `per_instance_of: "evaporator"` and is stored as a list, one element per evaporator. Phase 2's per-compressor keys work the same way (`per_instance_of: "compressor"`).
- **Storage.** Either an `asset_component` table (asset id, role, index, type, tag, make, model, serial, attributes JSON, revision) or the role-prefixed keys in the asset's attributes JSON. Both need a Room migration and both must be snapshotted with the asset revision (review C2), so replacing one unit is a new revision with a reason.
- **Asset screen.** One card per unit, each with its own data tag photo strip and Edit. The site list row shows the system tag, then each unit's make and model.
- **OCR (R3).** The photo picker is labelled by unit. A value picked from a unit's photo fills that unit's field (`asset_field.component`).

## C3. Migrating saved assets

`asset_key_migrations[{from_major, map}]` says how an asset saved under an older major version maps onto the new keys. When an asset saved under 1.x is opened with a 2.0.0 template:

1. For each map entry whose `from` key holds a value: move it to `to`, translating through `values` if given (`system_type: ac` becomes `outdoor.type: condenser`). A value for a per-instance key becomes a one-element list. Keys with no entry stay as they are.
2. Mirror the primary unit into core make / model / serial (C2).
3. List the keys whose entry has `inferred: true` and ask the tech to confirm them on the asset screen. Split: make, model, serial (to outdoor) and transformer VA (to indoor). Walk-in: make, model, serial and the supply electrical keys (to the condensing unit).
4. Save the result once as a new asset revision with reason "migrated to <template id> <version>". Earlier revisions and checks are untouched.

[mig-1 to mig-4]

The review also suggests a "Combine into one system" action for two old assets that are really one system (a furnace plus a split). Offer it on the site screen; never merge automatically.

## C4. Sections, units worked on and unit headers

- `section.component` names the unit a section checks. Draw sections under collapsible unit headers ("Indoor unit · Carrier 59SC5A060 · s/n …"), expanded by default (R2). Sections with no component are system-wide and stay unlabelled.
- A section on a repeating unit repeats per instance ("Evaporator 2").
- **Units worked on.** The job field `jb_scope` ("Units worked on this visit") is an ordinary choice field. Every unit section's `show_if` includes it: blank or "Whole system" shows everything, one unit hides the other unit's sections. Hiding keeps the values already entered. [vis-1, vis-4, vis-5]
- **Unit type.** Gas heat shows for an indoor gas furnace, electric heat for an air handler or fan coil, and both while the indoor type is empty. The heat pump section shows only for an outdoor heat pump. [vis-1 to vis-4]
- **Optional unit.** The CRAC remote condenser sections show only for air-cooled or glycol-cooled DX (`crac_cooling`), so a chilled water CRAH has none. [vis-7]
- A furnace overlay's check section is drawn right after gas heat (`section.after`, phase 2). [vis-6]
- **CRAC compressor fields** that depend on phase follow the unit holding the compressor: the remote condensing unit when `condenser.type` is `condensing_unit`, otherwise the room unit. The template states this in each field's `show_if`; nothing app-specific is needed. [vis-8 to vis-10]

## C5. Per-instance asset keys in conditions and computes

- Inside an instance of the key's own repeat group, `asset:<key>` resolves to that instance's element. Evaporator 2's power readings are judged against evaporator 2's nameplate.
- Outside that group, a value read resolves only when the list has exactly one element; otherwise it is empty.
- Outside that group, a condition is true when any entered instance makes it true. For the negative operators (`ne`, `not_in`, `not_glob`) every entered instance must make it true. `empty` is true when every instance is empty. A value test with no instance entered is false.
- Rules whose fields all belong to one repeat group are evaluated per instance and reported as `rule[n]`.
- A repeat with `count_from_asset` shows at least that many instances.

[ev-1 to ev-5, cmp-1, cmp-2, rule-1, rule-2]

## C6. Overlays per unit

- `manufacturer.component` makes an overlay read that unit's keys: make from `<component>.make`, model from `<component>.model`, controller from `<component>.controller`. `match_asset` still overrides, first filled key wins (Copeland on a condensing unit reads `condensing_unit.compressor_make`, then `condensing_unit.make`). `match_asset.controller` names the controller key (Dixell scoping uses the system `controller`).
- For a list key (a repeating unit), the overlay matches when any instance matches.
- `applies_when` is a condition over asset keys. When it is false the overlay is neither applied nor offered; the tech can still add it by hand. The `split-ac-hp--<brand>-furnace` overlays use it: they apply only when the indoor type is a gas furnace or not entered.
- Otherwise phase 2's A3 rules hold: make or alias match applies the overlay, a controller match offers it.
- Several overlays can apply to one check, one per unit and brand (Carrier outdoor, Carrier indoor, Lennox furnace) [merge-1]. Show a chip per overlay with the unit it came from.
- Merge as phase 2 A5: an entry with the same id replaces. The Heatcraft condensing unit and evaporator files share their controller entries with identical ids and text, so they appear once [fault-2].
- **Version.** Phase 2's overlays for these three bases extend `@1.1.0` and are skipped on the 2.0.0 bases [merge-2]. A check started on a 1.1.0 base keeps that base and its overlays (phase 2 A3, review C2); new checks use 2.0.0 with the phase 3 overlays.

[sel-1 to sel-14]

## C7. Item scope and known issues

- An entry's `models` list is compared with the keys in its `scope_keys` if present (a controller, thermostat or compressor model), else with the overlay's model keys from C6. Any instance matching puts it in scope. No value entered gives "model not entered" (shown with a flag); a value that does not match hides it. Model matching is phase 2's A2. [scope-1 to scope-9]
- **Known issues in an overlay.** The overlay match already settled the make, so only item scope applies.
- **Known issues in a base.** If the issue has `scope_keys`, compare its models with them and do not compare the make. Otherwise compare `applies_to.make` with `<component>.make` and the models with `<component>.model`. This fixes review H5 in the three re-built bases: the Copeland ZP K5 windings note is compared with the compressor model (`outdoor.compressor_model`, `condensing_unit.compressor_model`, `compressor_model`) and shows on any unit with that compressor. The RTU, AHU and VFD bases still carry make-only items (`ki_zp_windings`, `ec_ki_jade_default`, `ki_abb_wait`, `ki_abb_no_megger`); handle them as review H5 says: resolve overlay entries to their owning overlay, and compare base items keyed to a component with that component's key. [ki-1 to ki-8]
- Fault lookup is phase 2's, with this scope. [fault-1, fault-2]

## C8. Fail notes (R6)

- Every pass/fail field gets a text box when the value is Fail, unless the field has `fail_note: false`. `fail_note_hint` is the placeholder text.
- Store the note as `<field id>__note`, or `<field id>[n]__note` in a repeat.
- A blank note is handled as before. A note left behind after the value changes from Fail is kept but not printed.
- Report line: "label: FAIL (note)" when the value is Fail and the note is not blank; otherwise "label: PASS", "label: FAIL", "label: N/A" or "label: not checked". [fn-1 to fn-5]

## C9. Report

- First line: system tag · equipment type · refrigerant.
- Then one line per unit with a tag, make, model or serial entered: unit label, then tag, type, make and model, and serial, each only if entered. The unit type uses the choice label without its bracketed part ("Air handler", "Gas furnace"). A repeating unit gets one line per instance. From case hdr-1:
  ```
  AC-2 · split_heat_pump · R-410A
  Outdoor unit: Heat pump · Trane 4TWR4036 · s/n OD123
  Indoor unit: Air handler · Trane TEM4A0C36
  ```
  [hdr-1, hdr-2]
- Group the readings under each unit's label, then System.

## C10. Tests

`python3 tools/component_impl.py` runs the 65 phase 3 cases and the 44 phase 2 cases on the phase 3 files; `python3 tools/p1_cases_on_p3.py` runs phase 1's cases on the phase 3 bases. Case kinds: migrate, overlay_status, item_scope, known_issue, evaluate, computed, visible, fields_visible, rules, report_line, report_header, merge_log, fault_lookup. Each case has a `why`.
