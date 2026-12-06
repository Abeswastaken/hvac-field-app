# Field app handoff, phase 3: split systems

Phase 3 makes three base templates component-aware, so one system asset holds two units with their own data tags, make, model, serial and nameplate data, and one check covers both. It follows the design in the review (REVIEW.md section 6) and Jake's request: "some split systems will have 2 data tags (indoor and outdoor) as well as 2 items to troubleshoot/pm".

| Template | Units |
|---|---|
| `split-ac-hp` 2.0.0 | Outdoor: condensing unit (cooling only) or heat pump. Indoor: gas furnace, air handler (includes electric furnaces and commercial DX air handlers) or fan coil. Covers split AC with gas heat, dual fuel, heat pump with air handler or fan coil, and AC with fan coil. |
| `refrigeration-walkin-reachin` 2.0.0 | Condensing unit plus 1 to 6 evaporators (unit coolers), each its own repeat instance. |
| `crac-crah` 2.0.0 | CRAC / CRAH unit plus an optional remote air-cooled condenser, remote condensing unit or drycooler. |

Accuracy rules as in phases 1 and 2. No new numeric value, target, band or source was added. `references.json` is phase 2's, unchanged. Every reading keeps its phase 2 id, label, target, status and source. What changed is which unit an asset key, a section or an overlay entry belongs to. The new gas heat section is phase 2's `furnace-gas` section, copied with its ids, targets and sources. The new second-unit power and fan sections are phase 2's own section factories applied to the second unit's nameplate keys. `CHANGELOG.md` lists every change, and its section 5 lists the seven changes that alter a result.

## How it fits on top of phases 1 and 2

Load phase 1, then phase 2, then phase 3. A phase 3 file replaces the phase 2 file with the same id. Everything else stays where it is. The two indexes in this folder are complete: they list all 12 templates and all 76 overlays, with paths relative to the index (`../../field-app-phase2/...`, `../../field-app-handoff/...`) and `shipped_in` naming the folder.

| Path | Phase 3 content |
|---|---|
| `schema/template.schema.json` | 1.2.0. Every phase 1 and phase 2 file still validates. All additions are optional (CHANGELOG section 1). |
| `checklists/` | The 3 re-built bases (JSON plus a readable .md each) and the complete `index.json`. The other 9 bases are unchanged phase 2 (7) or phase 1 (2) files. |
| `overlays/` | 28 overlays for the 3 re-built bases and the complete `index.json` (76 overlays). Phase 2's 16 overlays for these bases extend `@1.1.0` and no longer fit the 2.0.0 bases; the 48 for the other bases are phase 2's, unchanged. |
| `printable/` | Fill-in PDFs for the 3 re-built bases (one nameplate block per unit, the unit named on each section) and `MASTER-field-checklists.pdf` with all 12 (104 pages, was 98). The other 9 single PDFs are phase 2's. |
| `tests/golden-cases-phase3.json` | 65 cases for the new engine parts. Phase 1 and phase 2 cases still pass on the phase 3 files (see How it was checked). |
| `APP-SPEC-phase3.md` | Addendum to `APP-SPEC.md` and `APP-SPEC-phase2.md`: components, asset keys, migration, overlays per unit, per-instance arrays, units worked on, fail notes, report. |
| `CHANGELOG.md` | Every change against phase 2. |
| `tools/` | Build scripts and the reference engine (`tools/component_impl.py`). Run from this folder with phase 1 and phase 2 beside it. Don't copy over phase 1's or phase 2's `tools/`. |
| `build/` | `p3-bases.json`, the build record of the re-built bases. |

`references.json` and `refrigerants/` are not in this folder: phase 2's `references.json` and phase 1 / 2 refrigerant files are current.

The overlay item count rises from 988 to 1,158 with no new sourced item. The extra 170 are copies: phase 2's furnace overlay entries reused on the split's indoor unit (111), and Heatcraft controller entries kept in both the condensing unit and evaporator files (59).

## Defaults picked for the review's questions

The review left three questions for Jake (REVIEW.md section 6) and flagged the migration as an inference to confirm. Each was given a default so the files could be built; each can be changed in the build scripts.

| # | Question | Default | Alternative |
|---|---|---|---|
| 1 | One tag or two (Q1) | One system tag (the asset's own tag, for example "AC-1") on the site list, plus an optional tag per unit (`outdoor.tag`, `indoor.tag`, `evaporator.tag` per evaporator, and so on). | Two tags as the primary identity ("FURN-1" plus "COND-1"), with the site list showing both. |
| 2 | Check on one unit only (Q2) | New job field `jb_scope` "Units worked on this visit": Whole system / Outdoor unit only / Indoor unit only (the refrigeration and CRAC names likewise). Blank means whole system. One unit hides the other unit's sections; values already entered are kept. | No choice: every check shows both units. |
| 3 | Several unit coolers (Q3) | Each evaporator is its own repeat instance, 1 to 6, counted from `evaporator_count`, with its own nameplate, power, evaporator and defrost readings. Evaporator fans stay phase 2's per-fan repeat, with a new "on evaporator #" field; fan FLA stays one system key. | One evaporator block for all unit coolers. |
| 4 | Migrating saved assets | Split: make, model and serial go to the outdoor unit and the control transformer to the indoor unit, marked inferred (the app asks the tech to confirm). The other keys follow the phase 2 section titles and are not inferred. Walk-in: make, model, serial and supply electrical keys go to the condensing unit, marked inferred. CRAC: everything goes to the room unit, not inferred (phase 2's asset was the room unit). | Leave the old keys unassigned and ask the tech to sort them on first open. |
| 5 | Which sections follow the unit type | Gas heat shows for a gas furnace, electric heat for an air handler or fan coil; both show while the indoor type is not entered. Heat pump shows only when the outdoor type is heat pump, as phase 2 showed it only for system type heat pump. | Hide gas and electric heat until the indoor type is entered. |
| 6 | Furnace overlays on a split | Separate `split-ac-hp--<brand>-furnace` files built from phase 2's `furnace-gas--<brand>` entries, applied to the indoor unit only when it is a gas furnace (or the type is not entered). | Let `furnace-gas` overlays apply across bases (needs a cross-base rule in the app). |
| 7 | Heatcraft entries for both units | Beacon II / intelliGen controller entries and hc-006 are in both the condensing unit and evaporator files, identical, and listed once after merging. | Keep them in one file only. |
| 8 | Refrigeration controller | Stays a system key (`controller`). | A controller key per unit. |
| 9 | CRAC compressor | Compressor readings stay system-level. Phase-limited compressor fields follow the unit that holds the compressor: the remote condensing unit when the condenser type says so, otherwise the room unit. | Move the compressor section to the condenser unit. |
| 10 | Copeland on a condensing unit | Reads the condensing unit's compressor make, then its unit make (models likewise). | Unit make only. |
| 11 | Mini-split | Not built: there is no mini-split base in phase 1 or 2, and building one needs new sourced values. | A new `mini-split` base with outdoor plus repeated heads, once sources are read. |
| 12 | Chiller remote evaporator | Not componentized. | A second unit on the air-cooled chiller base. |
| 13 | DX split air handler with remote condensing unit | Not done; `ahu` is unchanged. The split template's indoor type "air handler" covers commercial DX air handlers (belt drive and 3-phase blower fields added). | Componentize `ahu`. |
| 14 | `furnace-gas` | Unchanged, for furnace-only jobs. | Retire it in favour of the split template. |
| 15 | Fail note (R6) | A schema field: every pass/fail item gets an optional note shown when Fail is picked, stored as `<field>__note`, printed as "label: FAIL (note)" when not blank. No template change needed. | A note field per item written into each template. |
| 16 | Self-contained reach-in | Enter the cabinet's data tag on the condensing unit; leave the evaporator blank. | A separate self-contained component type. |
| 17 | Paper PDFs | No per-line fail-note box. Fail notes go in the findings lines. | A note line under every pass/fail item (longer printouts). |

Refrigerant stays a system value, shown on the report's first line, as the review recommends.

## Open items

- **Indoor coil tag.** A cased coil on a furnace carries its own data tag. Phase 3 has no coil make / model / serial keys; the coil belongs to the indoor unit. Adding `indoor.coil_model` and `indoor.coil_serial` would be record fields with no target.
- **Carried over from phase 2, not shipped here:**
  - `rtu-heat-pump` keeps the old electric heat label "(kW x 1000 / V, single phase)". Its calculation is correct; only the label is misleading.
  - The RTU bases still compare the Copeland ZP K5 windings known issue with the unit make (review H5). Phase 3 fixes it in its three re-built bases; APP-SPEC-phase3 section C7 says how the app should handle the rest.
- **Left to the app project:** the other requests from Jake's feedback (dev panel R1, collapsible headers R2, OCR tap-to-fill R3, zoom on saved data tags R5). APP-SPEC-phase3 says what the components change for OCR and headers.

## How it was checked

- `tools/component_impl.py`: 65 of 65 phase 3 golden cases pass. Every expected value was checked by hand (for example 15 kW at 480 V 3-phase = 15000 / (480 x 1.732) = 18.04 A).
- The same run executes all 44 phase 2 golden cases with the phase 3 engine and files (saved assets migrated first): 44 pass with their phase 2 expectations unchanged.
- `tools/p1_cases_on_p3.py`: phase 1's golden cases on the phase 3 bases, 0 failures. 2 CoolProp cross-checks skip, as in phases 1 and 2, because CoolProp is not installed here.
- `tools/validate_all_p3.py`: every phase 1, 2 and 3 template and overlay validates against schema 1.2.0, 0 invalid.
- `tools/build_overlays_p3.py` checks that every phase 2 entry for the three bases is carried into a phase 3 overlay, none lost and no unexpected duplicates.
- The CHANGELOG's claims were checked against the files: gas heat fields match phase 2 `furnace-gas` except the asset key rename; second-unit power and fan fields match the phase 2 factories except the unit's keys and the label; no phase 2 section, field or rule was removed or reordered.
- Phase 1 and phase 2 folders were not written to.

## Rebuilding

```
PYTHONDONTWRITEBYTECODE=1 python3 tools/build_all.py
```

Runs, in order: schema, base templates, template index, overlays and overlay index, schema check of every file, phase 3 and phase 2 golden cases, phase 1 golden cases, PDFs, CHANGELOG. Needs phase 1 beside this folder as `field-app-handoff/` and phase 2 as `field-app-phase2/`, Python 3.9+, `jsonschema`, `reportlab` and `pypdf`. Nothing is written into the phase 1 or phase 2 folders. `python3 tools/component_impl.py --write` regenerates the golden cases; review the diff by hand.
