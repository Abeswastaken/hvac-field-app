# Phase 3 changelog: split systems and other two-unit systems

Every change in this folder against phase 2. No new numeric value, target, band or source was added: references.json is phase 2's, unchanged. Readings keep their phase 2 id, label, target, status and source; what moved is which unit an asset key and a section belong to. Section 5 lists the changes that alter a result, each with the reason.

## 1. Schema 1.2.0 (`schema/template.schema.json`)

All additions are optional; every phase 1 (12) and phase 2 (10 bases, 64 overlays) file validates unchanged (`tools/validate_all_p3.py`).

- `components[]`: the units of one system asset. Each has `role`, `label`, optional `description`, `primary` (the unit whose make / model / serial the core keys mirror), `optional`, and `repeat` {`label`, `group`, `min`, `max`, `count_from_asset`} for a unit there can be several of (evaporators).
- Asset keys may carry a role prefix: `outdoor.make`, `evaporator.nameplate_volts_min` (`$defs/asset_key`). `asset_field.component` names the unit whose data tag prints the key.
- `section.component`: the unit a section checks. No component = whole system (refrigerant circuit, line set, airflow, job, steps).
- `asset_key_migrations[]` {`from_major`, `note`, `map[{from, to, values, inferred}]`}: how an asset saved under an older major version maps onto the new keys.
- Overlay `manufacturer.component`, `manufacturer.applies_when` (condition over asset keys; false = neither applied nor offered), `manufacturer.match_asset.controller` (default `controller`, or `<role>.controller` with a component).
- `scope_keys` on fault codes, data tables, manufacturer notes and known issues: the asset keys an item's `models` list is compared with, when that is not the unit model (a controller or thermostat model, a compressor model).
- `manufacturer_note.component`, `known_issue.applies_to.component`.
- Pass/fail fields: `fail_note` (default true) and `fail_note_hint` (Jake's request R6). The note is stored as `<field>__note` or `<field>[n]__note`; no template has to change to get it.
- `schema_version` description now reads 1.0.x, 1.1.x or 1.2.x (the pattern already allowed it).

## 2. Base templates (`checklists/`)

Three bases are re-built at 2.0.0 (major bump: asset keys moved). The other nine are unchanged; `checklists/index.json` lists all twelve and points at the phase 2 or phase 1 file where that is still current.

### split-ac-hp 1.1.0 -> 2.0.0

- Title: "Split system air conditioner / heat pump" -> "Split system: AC or heat pump with furnace, air handler or fan coil".
- Sections 23 -> 25, fields 186 -> 240, rules 22 -> 31, asset keys 22 -> 41. No phase 2 section, field or rule was removed or renumbered.
- Components:
  - `outdoor` "Outdoor unit": Condensing unit (cooling only) / Heat pump; primary (core make / model / serial mirror it).
  - `indoor` "Indoor unit": Gas furnace (with cased or uncased coil) / Air handler (includes electric furnaces and commercial DX air handlers) / Fan coil.
- Sections by unit (no unit = whole system):
  - Outdoor unit: `pw_power`, `compressor`, `cfm_motor`, `heat_pump`
  - Indoor unit: `pi_power`, `ctl_power`, `static`, `blw_motor`, `gas_heat`, `elec_heat`, `filters`, `drain`
  - System: `job`, `airside`, `lineset`, `circ_design`, `circ_discharge`, `circ_suction`, `circ_condenser`, `circ_liquid`, `circ_evap`, `circ_pattern`, `circ_refrig_log`, `steps`, `findings`
- New sections: `lineset` "Line set and thermostat (between the units)" (9 fields); `gas_heat` "Gas heat and combustion" (36 fields).
- New fields (54): `jb_scope`, `ls_length`, `ls_indoor_pos`, `ls_lift`, `ls_liquid_od`, `ls_suction_od`, `ls_insulation_ok`, `ts_model`, `ts_type`, `ts_calls_ok`, `blw_phase`, `blw_a_l2`, `blw_a_l3`, `blw_drive`, `blw_belt_span`, `blw_belt_defl_target`, `blw_belt_ok`, `blw_belt_size`, `gh_fuel`, `gh_inlet_static`, `gh_inlet_run`, `gh_manifold_high`, `gh_manifold_low`, `gh_altitude_ok`, `gh_ra_temp`, `gh_sa_temp`, `gh_rise`, `gh_flame_control`, `gh_flame_ua`, `gh_igniter_type`, `gh_igniter_ohms`, `gh_ps_close_s`, `gh_ps_rating_inwc`, `gh_ps_inwc`, `gh_sequence_ok`, `gh_sequence_fail_step`, `gh_flash_code`, `gh_limits_ok`, `cb_type`, `cb_o2`, `cb_co2`, `cb_co_asmeasured`, `cb_co_airfree`, `cb_stack`, `cb_draft_min`, `cb_draft_pa`, `cb_draft_inwc`, `cb_spillage_ok`, `cb_ambient_co`, `cb_hx_ok`, `cb_o2_shift_on_blower`, `cb_vent_ok`, `gh_leak_ok`, `gh_condensate_ok`.
- New rules (9): `gh_r_inlet_low`, `gh_r_flame_low`, `cb_r_ambient_co`, `cb_r_flue_co`, `cb_r_hx`, `gh_r_ps_draft_low`, `gh_r_ps_defective`, `gh_r_rise_high`, `gh_r_rise_low`.
- Section conditions that changed (besides the units-worked-on filter, which every unit section has):
  - `heat_pump`: system_type = heat_pump -> outdoor.type = heat_pump
  - `elec_heat`: always -> indoor.type = air_handler / fan_coil (or not entered)
- Other section changes: `pi_power` title "Indoor unit power (furnace / air handler)" -> "Indoor unit power (furnace / air handler / fan coil)"; `compressor` repeat count read from `outdoor.compressor_count` (was `compressor_count`).
- Fields whose only change is the asset key rename (36): `pw_v_l1_l2`, `pw_v_l2_l3`, `pw_v_l1_l3`, `pw_v_imbalance`, `pw_v_l3_g`, `pw_ocpd_a`, `pi_v_l1_l2`, `pi_v_l2_l3`, `pi_v_l1_l3`, `pi_v_imbalance`, `pi_v_l3_g`, `pi_ocpd_a`, `ctl_xfmr_va`, `sp_rated`, `air_cfm_ton`, `cp_model`, `cp_rla`, `cp_a_l2`, `cp_a_l3`, `cp_a_imbalance`, `cp_r_cr`, `cp_r_cs`, `cp_r_sr`, `cp_r_check`, `cp_r_t1t2`, `cp_r_t2t3`, `cp_r_t1t3`, `cp_r_imbalance`, `cp_cc_expected`, `cp_cap_rated`, `cp_cap_tol`, `cp_cap_meas`, `cp_cap_dev`, `cfm_fla`, `blw_fla`, `eh_kw`.
- Fields changed beyond the rename (1): `eh_a_expected` (section 5).
- Known issues added: `gh_ki_altitude` (from phase 2 `furnace-gas`, unchanged); `ki_lennox_igniter` (from phase 2 `furnace-gas`, limited to the indoor unit when it is a gas furnace or not entered).
- Known issues changed: `ki_vacuum` (unit `outdoor`); `ki_crankcase` (unit `outdoor`); `ki_zp_windings` (unit `outdoor`; models compared with `outdoor.compressor_model`, make not compared).
- Reference list: 26 added (B12a, C1, C11, C12a, C12b, C13, C2, C3, C4, C5, C6a, C6b, C6c, C7a, C7b, C8, P2-DKGD-GDM-004, P2-DKGD-GDM-009, P2-LENN-LNX-016, P2-LENN-LNX-017, P2-LENN-LNX-018, P2-LENN-LNX-019, P2-LENN-LNX-020, P2-LENN-LNX-021, P2-LENN-LNX-022, P2-LENN-LNX-023), 0 removed; all were already in phase 2 `references.json` and in the phase 2 templates the content was copied from.
- `description` rewritten to describe the units; `status_note` counts recomputed for the added fields, whose statuses are those of the phase 2 fields they copy.
- Asset key migration (an asset saved under 1.x is mapped on load; `inferred` = assigned by inference, the app asks the tech to confirm):

  | Old key (1.1.0) | New key (2.0.0) | Values | Inferred |
  |---|---|---|---|
  | `make` | `outdoor.make` |  | yes |
  | `model` | `outdoor.model` |  | yes |
  | `serial` | `outdoor.serial` |  | yes |
  | `system_type` | `outdoor.type` | ac -> condenser, heat_pump -> heat_pump |  |
  | `transformer_va` | `indoor.transformer_va` |  | yes |
  | `phase` | `outdoor.phase` |  |  |
  | `nameplate_volts_min` | `outdoor.nameplate_volts_min` |  |  |
  | `nameplate_volts_max` | `outdoor.nameplate_volts_max` |  |  |
  | `mocp` | `outdoor.mocp` |  |  |
  | `compressor_model` | `outdoor.compressor_model` |  |  |
  | `compressor_rla` | `outdoor.compressor_rla` |  |  |
  | `crankcase_heater_w` | `outdoor.crankcase_heater_w` |  |  |
  | `compressor_count` | `outdoor.compressor_count` |  |  |
  | `cfm_fla` | `outdoor.cfm_fla` |  |  |
  | `indoor_phase` | `indoor.phase` |  |  |
  | `indoor_volts_min` | `indoor.nameplate_volts_min` |  |  |
  | `indoor_volts_max` | `indoor.nameplate_volts_max` |  |  |
  | `indoor_mocp` | `indoor.mocp` |  |  |
  | `blw_fla` | `indoor.blw_fla` |  |  |
  | `aux_heat_kw` | `indoor.aux_heat_kw` |  |  |
  | `rated_tesp` | `indoor.rated_tesp` |  |  |

  Migration note in the file: Phase 1 / 2 split assets held one set of nameplate data. Electrical, compressor and outdoor fan keys were the outdoor unit's (the phase 2 sections were titled that way) and indoor_* keys the indoor unit's. Make / model / serial and the control transformer are assigned by inference (inferred: true): confirm them on the asset screen. Indoor make / model / serial start empty.

### refrigeration-walkin-reachin 1.1.0 -> 2.0.0

- Title: "Commercial refrigeration: walk-in / reach-in" -> "Commercial refrigeration: walk-in / reach-in (condensing unit + evaporators)".
- Sections 19 -> 21, fields 167 -> 180, rules 12 -> 14, asset keys 17 -> 30. No phase 2 section, field or rule was removed or renumbered.
- Components:
  - `condensing_unit` "Condensing unit": no type choice; primary (core make / model / serial mirror it).
  - `evaporator` "Evaporator (unit cooler)": no type choice; repeats as 'evaporator' (1-6, count from asset key evaporator_count).
- Sections by unit (no unit = whole system):
  - Condensing unit: `pw_power`, `compressor`, `cfm_motor`, `head_pressure`
  - Evaporator (unit cooler): `pe_power`, `evap_unit`, `defrost`
  - System: `job`, `ctl_power`, `box`, `circ_design`, `circ_discharge`, `circ_suction`, `circ_condenser`, `circ_liquid`, `circ_evap`, `circ_pattern`, `circ_refrig_log`, `efm_motor`, `steps`, `findings`
- New sections: `pe_power` "Evaporator power (at unit cooler disconnect)" (11 fields); `evap_unit` "Evaporator (unit cooler)" (4 fields).
- New fields (13): `jb_scope`, `pe_v_l1_l2`, `pe_v_l2_l3`, `pe_v_l1_l3`, `pe_v_imbalance`, `pe_v_l1_g`, `pe_v_l2_g`, `pe_v_l3_g`, `pe_v_drop_start`, `pe_ocpd_a`, `pe_disconnect_ok`, `pe_ground_ok`, `efm_evap_no`.
- New rules (2): `pe_r_volt_range`, `pe_r_v_imb`.
- Other section changes: `pw_power` title "Incoming power (at unit disconnect)" -> "Condensing unit power (at disconnect)"; `box`: `bx_evap_coil`, `bx_airflow_ok`, `bx_drain_ok`, `bx_drain_heater_ok` moved to `evap_unit` (now per evaporator); `compressor` repeat count read from `condensing_unit.compressor_count` (was `compressor_count`); `efm_motor` title "Evaporator fan" -> "Evaporator fans (every fan, all evaporators)"; `defrost` title "Defrost" -> "Defrost (per evaporator)"; `defrost` now repeats per evaporator (count from `evaporator_count`); `defrost` drawn under "Evaporator".
- Fields whose only change is the asset key rename (25): `pw_v_l1_l2`, `pw_v_l2_l3`, `pw_v_l1_l3`, `pw_v_imbalance`, `pw_v_l3_g`, `pw_ocpd_a`, `cp_model`, `cp_rla`, `cp_a_l2`, `cp_a_l3`, `cp_a_imbalance`, `cp_r_cr`, `cp_r_cs`, `cp_r_sr`, `cp_r_check`, `cp_r_t1t2`, `cp_r_t2t3`, `cp_r_t1t3`, `cp_r_imbalance`, `cp_cc_expected`, `cp_cap_rated`, `cp_cap_tol`, `cp_cap_meas`, `cp_cap_dev`, `cfm_fla`.
- Known issues changed: `ki_lvcm_term` (unit `evaporator`); `ki_vacuum` (unit `condensing_unit`); `ki_crankcase` (unit `condensing_unit`); `ki_zp_windings` (unit `condensing_unit`; models compared with `condensing_unit.compressor_model`, make not compared).
- `description` rewritten to describe the units; `status_note` counts recomputed for the added fields, whose statuses are those of the phase 2 fields they copy.
- Asset key migration (an asset saved under 1.x is mapped on load; `inferred` = assigned by inference, the app asks the tech to confirm):

  | Old key (1.1.0) | New key (2.0.0) | Values | Inferred |
  |---|---|---|---|
  | `make` | `condensing_unit.make` |  | yes |
  | `model` | `condensing_unit.model` |  | yes |
  | `serial` | `condensing_unit.serial` |  | yes |
  | `phase` | `condensing_unit.phase` |  | yes |
  | `nameplate_volts_min` | `condensing_unit.nameplate_volts_min` |  | yes |
  | `nameplate_volts_max` | `condensing_unit.nameplate_volts_max` |  | yes |
  | `mocp` | `condensing_unit.mocp` |  | yes |
  | `compressor_model` | `condensing_unit.compressor_model` |  |  |
  | `compressor_rla` | `condensing_unit.compressor_rla` |  |  |
  | `crankcase_heater_w` | `condensing_unit.crankcase_heater_w` |  |  |
  | `compressor_count` | `condensing_unit.compressor_count` |  |  |
  | `cfm_fla` | `condensing_unit.cfm_fla` |  |  |

  Migration note in the file: Phase 1 / 2 walk-in assets held one set of nameplate data. Compressor and condenser fan keys move to the condensing unit. Make / model / serial and the supply electrical keys are assigned to the condensing unit by inference (inferred: true): confirm them on the asset screen (move them to evaporator 1 if they were read from the unit cooler's tag). evaporator_count starts at 1 with an empty evaporator.

### crac-crah 1.1.0 -> 2.0.0

- Title: "Computer room air conditioner / air handler (CRAC / CRAH)" -> "Computer room air conditioner / air handler (CRAC / CRAH) with remote condenser".
- Sections 22 -> 24, fields 165 -> 191, rules 14 -> 16, asset keys 16 -> 30. No phase 2 section, field or rule was removed or renumbered.
- Components:
  - `indoor` "CRAC / CRAH unit": no type choice; primary (core make / model / serial mirror it).
  - `condenser` "Remote condenser / condensing unit / drycooler": Air-cooled condenser / Remote condensing unit (with compressor) / Drycooler / fluid cooler (glycol); optional.
- Sections by unit (no unit = whole system):
  - CRAC / CRAH unit: `pw_power`, `ctl_power`, `static`, `efm_motor`, `humid`, `filters`, `drain`
  - Remote condenser / condensing unit / drycooler: `pc_power`, `rcf_motor`
  - System: `job`, `room`, `circ_design`, `circ_discharge`, `circ_suction`, `circ_condenser`, `circ_liquid`, `circ_evap`, `circ_pattern`, `circ_refrig_log`, `compressor`, `crah_chw`, `glycol`, `steps`, `findings`
- New sections: `pc_power` "Remote condenser / condensing unit / drycooler power" (11 fields); `rcf_motor` "Remote condenser / drycooler fan" (14 fields).
- New fields (26): `jb_scope`, `pc_v_l1_l2`, `pc_v_l2_l3`, `pc_v_l1_l3`, `pc_v_imbalance`, `pc_v_l1_g`, `pc_v_l2_g`, `pc_v_l3_g`, `pc_v_drop_start`, `pc_ocpd_a`, `pc_disconnect_ok`, `pc_ground_ok`, `rcf_phase`, `rcf_type`, `rcf_fla`, `rcf_a_l1`, `rcf_a_l2`, `rcf_a_l3`, `rcf_a_pct`, `rcf_cap_rated`, `rcf_cap_tol`, `rcf_cap_meas`, `rcf_cap_dev`, `rcf_setting`, `rcf_bearings_ok`, `rcf_wheel_ok`.
- New rules (2): `pc_r_volt_range`, `pc_r_v_imb`.
- Other section changes: `pw_power` title "Incoming power (at unit disconnect)" -> "CRAC / CRAH power (at unit disconnect)".
- Fields whose only change is the asset key rename (9): `pw_v_l1_l2`, `pw_v_l2_l3`, `pw_v_l1_l3`, `pw_v_imbalance`, `pw_v_l3_g`, `pw_ocpd_a`, `ctl_xfmr_va`, `sp_rated`, `efm_fla`.
- Fields changed beyond the rename (15): `cp_a_l2`, `cp_a_l3`, `cp_a_imbalance`, `cp_r_cr`, `cp_r_cs`, `cp_r_sr`, `cp_r_check`, `cp_r_t1t2`, `cp_r_t2t3`, `cp_r_t1t3`, `cp_r_imbalance`, `cp_cap_rated`, `cp_cap_tol`, `cp_cap_meas`, `cp_cap_dev` (section 5).
- Known issues changed: `ki_crac_pm` (unit `indoor`); `ki_zp_windings` (models compared with `compressor_model`, make not compared).
- `description` rewritten to describe the units; `status_note` counts recomputed for the added fields, whose statuses are those of the phase 2 fields they copy.
- Asset key migration (an asset saved under 1.x is mapped on load; `inferred` = assigned by inference, the app asks the tech to confirm):

  | Old key (1.1.0) | New key (2.0.0) | Values | Inferred |
  |---|---|---|---|
  | `make` | `indoor.make` |  |  |
  | `model` | `indoor.model` |  |  |
  | `serial` | `indoor.serial` |  |  |
  | `phase` | `indoor.phase` |  |  |
  | `nameplate_volts_min` | `indoor.nameplate_volts_min` |  |  |
  | `nameplate_volts_max` | `indoor.nameplate_volts_max` |  |  |
  | `mocp` | `indoor.mocp` |  |  |
  | `transformer_va` | `indoor.transformer_va` |  |  |
  | `rated_tesp` | `indoor.rated_tesp` |  |  |
  | `efm_fla` | `indoor.efm_fla` |  |  |

  Migration note in the file: Phase 1 / 2 CRAC assets were the room unit; its make / model / serial and electrical keys move to the indoor component. The remote condenser starts empty.

Where the new split-ac-hp content comes from:

- `gas_heat` (gas heat and combustion, 36 fields, 9 rules): copied from phase 2 `furnace-gas` 1.1.0 with the same ids, labels, targets, bands, statuses and sources. Only the asset links were renamed to the indoor unit's keys (`fuel` -> `indoor.fuel`, `flame_control` -> `indoor.flame_control`, `heat_type` -> `indoor.heat_type`, manifold / inlet / rise keys likewise).
- Blower phase, L2 / L3 amps, drive and belt fields: from the phase 2 blower factory used by the RTU and AHU templates, same targets and sources (Gates belt deflection and alignment, B12a).
- `lineset` (line set length, lift, indoor position, line sizes, insulation, thermostat model / type / calls reach the right unit): record and pass/fail fields with no numeric target, so nothing to source.
- `jb_scope` "Units worked on this visit" (Whole system / <unit> only): blank = whole system.
- Refrigeration `pe_power` and CRAC `pc_power` are the phase 2 supply-power factory applied to the second unit, with that unit's nameplate keys; CRAC `rcf_motor` is the phase 2 fan-motor factory for the remote condenser / drycooler fan.

## 3. Overlays (`overlays/`)

Phase 2 overlays for the three re-built bases extend `@1.1.0` and are not compatible with 2.0.0 (major differs), so phase 3 replaces them; `overlays/index.json` lists all 76 overlays and says which folder holds each. Overlays for the other nine bases are phase 2's, unchanged. Entry text, models, values, statuses and sources are unchanged in every re-targeted or derived file; only asset keys, the unit, scope keys and the file an entry lives in changed. `tools/build_overlays_p3.py` checks that every phase 2 entry of the re-built bases is carried (none lost, no unexpected duplicates).

Items = fault codes + data tables + manufacturer notes + known issues + fields, counted as phase 2's index counts them.

| Overlay | Version | Unit | Change | Items |
|---|---|---|---|---|
| `split-ac-hp--american-standard` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--american-standard@1.0.0) | 1 |
| `split-ac-hp--bryant` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--bryant@1.0.0) | 3 |
| `split-ac-hp--carrier` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--carrier@1.0.0) | 37 |
| `split-ac-hp--carrier-indoor` | 1.0.0 | indoor | new: indoor-unit entries moved out of split-ac-hp--carrier | 2 |
| `split-ac-hp--daikin` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--daikin@1.0.0) | 9 |
| `split-ac-hp--goodman` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--goodman@1.0.0) | 3 |
| `split-ac-hp--goodman-indoor` | 1.0.0 | indoor | new: indoor-unit entries moved out of split-ac-hp--goodman | 1 |
| `split-ac-hp--lennox` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--lennox@1.0.0) | 26 |
| `split-ac-hp--lennox-indoor` | 1.0.0 | indoor | new: indoor-unit entries moved out of split-ac-hp--lennox | 2 |
| `split-ac-hp--rheem` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--rheem@1.0.0) | 10 |
| `split-ac-hp--trane` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--trane@1.0.0) | 7 |
| `split-ac-hp--trane-indoor` | 1.0.0 | indoor | new: indoor-unit entries moved out of split-ac-hp--trane | 1 |
| `split-ac-hp--york` | 2.0.0 | outdoor | re-targeted (replaces split-ac-hp--york@1.0.0) | 8 |
| `split-ac-hp--american-standard-furnace` | 1.0.0 | indoor | new: entries of furnace-gas--american-standard on the indoor unit; applies only to a gas furnace (or type not entered) | 3 |
| `split-ac-hp--daikin-furnace` | 1.0.0 | indoor | new: entries of furnace-gas--daikin on the indoor unit; applies only to a gas furnace (or type not entered) | 2 |
| `split-ac-hp--goodman-furnace` | 1.0.0 | indoor | new: entries of furnace-gas--goodman on the indoor unit; applies only to a gas furnace (or type not entered) | 11 |
| `split-ac-hp--lennox-furnace` | 1.0.0 | indoor | new: entries of furnace-gas--lennox on the indoor unit; applies only to a gas furnace (or type not entered) | 67 |
| `split-ac-hp--rheem-furnace` | 1.0.0 | indoor | new: entries of furnace-gas--rheem on the indoor unit; applies only to a gas furnace (or type not entered) | 11 |
| `split-ac-hp--trane-furnace` | 1.0.0 | indoor | new: entries of furnace-gas--trane on the indoor unit; applies only to a gas furnace (or type not entered) | 6 |
| `split-ac-hp--york-furnace` | 1.0.0 | indoor | new: entries of furnace-gas--york on the indoor unit; applies only to a gas furnace (or type not entered) | 11 |
| `refrigeration-walkin-reachin--copeland` | 2.0.0 | condensing_unit | re-targeted (replaces refrigeration-walkin-reachin--copeland@1.0.0) | 67 |
| `refrigeration-walkin-reachin--danfoss` | 2.0.0 | condensing_unit | re-targeted (replaces refrigeration-walkin-reachin--danfoss@1.0.0) | 5 |
| `refrigeration-walkin-reachin--heatcraft` | 2.0.0 | condensing_unit | re-targeted (replaces refrigeration-walkin-reachin--heatcraft@1.0.0) | 67 |
| `refrigeration-walkin-reachin--heatcraft-evaporator` | 1.0.0 | evaporator | new: evaporator (unit cooler) entries moved out of refrigeration-walkin-reachin--heatcraft, plus the controller entries and hc-006 it shares with the condensing unit file | 71 |
| `crac-crah--vertiv` | 2.0.0 | indoor | re-targeted (replaces crac-crah--vertiv@1.0.0) | 31 |
| `crac-crah--stulz` | 2.0.0 | indoor | re-targeted (replaces crac-crah--stulz@1.0.0) | 4 |
| `crac-crah--data-aire` | 2.0.0 | indoor | re-targeted (replaces crac-crah--data-aire@1.0.0) | 1 |
| `crac-crah--schneider-electric` | 2.0.0 | indoor | re-targeted (replaces crac-crah--schneider-electric@1.0.0) | 22 |

Details:

- Split brand files read `outdoor.make` / `outdoor.model` / `outdoor.controller`. Entries about the indoor unit moved to `<brand>-indoor` files that read `indoor.*`: `carrier-o2-010` (Infinity HP heating airflow selections: Comfort (default, varies), EFF...; models SYSTXCCITC01*); `carrier-o2-011` (FE4 fan coil nominal airflow 350 CFM/ton of nominal cooling capacity (...; models FE4*); `goodman-o2-015` (Non-communicating indoor airflow = tonnage selection x 400 CFM; heat p...; models AVPTC*14*); `lennox-o2-013` (Cooling speed set for 400 CFM per nominal ton at 0.5 in. static; adjus...; models CBK45UHET*, CBK43UHET*); `lennox-o2-014` (Minimum airflow when RDS initiates mitigation: factory set 350 CFM per...; models CBK45UHET*); `trane-o2-017` (5TEM4: heat pump heating uses the same high-stage speed tap as cooling...; models 5TEM4*).
- `carrier-o2-010` (Infinity UI airflow selections) is scoped by `thermostat_model`, because its model list is the thermostat's (SYSTXCCITC01*).
- Furnace files: phase 2 `furnace-gas--<brand>` entries placed on the split's indoor unit, with `applies_when` indoor type gas furnace or not entered, and their check section drawn right after `gas_heat` as `<brand>_furnace_mfg_checks`. `furnace-gas--carrier` and `furnace-gas--bryant` have no entries (phase 2 stubs), so no split furnace file is made for them. `furnace-gas` itself and its overlays are unchanged for furnace-only jobs.
- Copeland (refrigeration) reads the condensing unit's compressor make first, then its unit make; models likewise. The 22 Dixell XR06CX / XR70CX entries are scoped by the system `controller` key (section 5, item 1).
- Heatcraft is split into the condensing unit file and `heatcraft-evaporator` (unit cooler entries; its check section repeats per evaporator). Beacon II / intelliGen controller entries and hc-006 are in both files, identical, and are listed once after merging (case fault-2).
- Danfoss (refrigeration) and the four CRAC brands are re-targeted onto one unit with no entry moved.

## 4. Engine and tests

- `tools/component_impl.py`: phase 3 reference engine on top of the phase 2 engine (imported, unchanged). `tests/golden-cases-phase3.json`: 65 cases, each with its reason; the expected values were checked by hand.
- The same run executes all 44 phase 2 golden cases with the phase 3 engine and files (assets of the re-built bases migrated first): 44 pass with their phase 2 expectations unchanged.
- `tools/p1_cases_on_p3.py` runs phase 1's golden cases on the phase 3 bases: 0 failures (2 CoolProp cross-checks skip, as in phase 1 and 2, because CoolProp is not installed here).
- `tools/validate_all_p3.py`: every phase 1, 2 and 3 template and overlay validates against 1.2.0.
- Printables: `tools/build_pdfs_p3.py` (wraps phase 2's builder without editing it): split-ac-hp, refrigeration-walkin-reachin and crac-crah PDFs with one nameplate block per unit, a system tag header and the unit named on each section; the master rebuilt with all twelve (104 pages, was 98).

## 5. Changes that alter a result

1. **Dixell fault codes were hidden in phase 2.** The 22 Dixell XR06CX / XR70CX entries in the Copeland refrigeration overlay list controller models, but phase 2 compared them with the compressor or unit model, so with a compressor model entered a Dixell P1 (room probe failure) came back "out" and was hidden. Phase 3 compares them with the `controller` key (cases scope-4, fault-1; phase 2's engine gives "out" for the same input).
2. **Indoor-unit notes were compared with the outdoor model.** Carrier FE4 fan coil, Lennox CBK45/CBK43, Goodman AVPTC and Trane 5TEM4 entries were scoped against the single (outdoor) model in phase 2 and hid once a condenser model was entered. They now read `indoor.model` (cases scope-1 to scope-3, sel-3).
3. **Electric heat expected amps used the outdoor unit's phase.** `eh_a_expected` read `asset:phase` (the outdoor unit's) in phase 2; the heater is in the air handler, so it now reads `indoor.phase` (case ev-4: 15 kW at 480 V 3-phase = 18.04 A). The label said "single phase" though the calculation already used the phase; it now reads "kW x 1000 / V; three-phase: / (V x 1.732)". The same old label remains in phase 2 `rtu-heat-pump` (one unit, calculation correct); not shipped here.
4. **Copeland ZP K5 winding note never showed on another make's unit** (review H5). `ki_zp_windings` lists compressor models, but phase 2 also required the unit make to be Copeland. It is now compared with the compressor model only: `outdoor.compressor_model` (split), `condensing_unit.compressor_model` (walk-in), `compressor_model` (CRAC) (cases ki-1, ki-2). The RTU bases still carry the old form (not re-built here).
5. **CRAC compressor phase.** Compressor fields that show only on 1-phase or 3-phase now follow the phase of the unit that holds the compressor: the remote condensing unit when the condenser type says so, otherwise the room unit as before (cases vis-8 to vis-10).
6. **Electric heat section on a gas furnace.** Phase 2 showed `elec_heat` on every split; it now shows for an air handler or fan coil, or when the indoor type is not entered (case vis-2, vis-3). Gas heat shows for a gas furnace or when not entered.
7. **Evaporator coil, airflow and drain checks per evaporator.** `bx_evap_coil`, `bx_airflow_ok`, `bx_drain_ok` and `bx_drain_heater_ok` moved from the box section to each evaporator, so the iced-coil rule now fires for the evaporator that is iced (case rule-2).

