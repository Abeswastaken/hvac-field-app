#!/usr/bin/env python3
"""Phase 3: re-target the manufacturer overlays of the three bases that gained components.

usage: python3 tools/build_overlays_p3.py     (phase 1 and 2 folders next to this folder; run build_templates_p3 first)

Reads the phase 2 overlays (../field-app-phase2/overlays/*.json) and writes overlays/<id>.json and .md plus a
complete overlays/index.json (every overlay of phases 2 and 3, each with shipped_in). No entry text, value, model
list or reference is changed: entries are moved between files, their asset keys are renamed to the unit that
carries them, and scope keys are added where an entry is scoped by a controller or thermostat model.

  split-ac-hp--<brand>            2.0.0  outdoor unit (all phase 2 entries except those about the indoor unit)
  split-ac-hp--<brand>-indoor     1.0.0  indoor unit entries moved out of the brand file (air handler, fan coil, UI)
  split-ac-hp--<brand>-furnace    1.0.0  the phase 2 furnace-gas--<brand> entries, on the split's indoor furnace
  refrigeration-walkin-reachin--copeland / danfoss / heatcraft   2.0.0  condensing unit
  refrigeration-walkin-reachin--heatcraft-evaporator             1.0.0  unit cooler entries (per evaporator)
  crac-crah--<brand>              2.0.0  CRAC / CRAH room unit

Each overlay is validated against schema 1.2.0, merged onto its base alone and with every other overlay of the
same base, and the merged templates are run through the base integrity checks.
"""
import collections
import copy
import importlib.util
import json
import os
import re
import sys

sys.dont_write_bytecode = True  # keep the phase 1 and 2 folders free of __pycache__
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P2 = os.path.join(os.path.dirname(ROOT), "field-app-phase2")
sys.path.insert(0, os.path.join(P2, "tools"))
import jsonschema  # noqa: E402
import overlay_impl as oi  # noqa: E402  phase 2 merge (generic)

_spec = importlib.util.spec_from_file_location("build_templates_p3", os.path.join(HERE, "base", "build_templates_p3.py"))
bt3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bt3)
bt2 = bt3.bt2
_spec = importlib.util.spec_from_file_location("p2_build_overlays", os.path.join(P2, "tools", "build_overlays.py"))
bo2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bo2)

SCHEMA = json.load(open(os.path.join(ROOT, "schema", "template.schema.json")))
REFS = {r["id"]: r for r in json.load(open(os.path.join(P2, "references.json")))["references"]}
P2O = os.path.join(P2, "overlays")
OUT = os.path.join(ROOT, "overlays")
BASES = ("split-ac-hp", "refrigeration-walkin-reachin", "crac-crah")
ENTRY_KINDS = ("fault_codes", "data_tables", "manufacturer_notes", "known_issues")


def load(p):
    return json.load(open(p))


def p2_overlay(oid):
    return load(os.path.join(P2O, oid + ".json"))


def base3(bid):
    return load(os.path.join(ROOT, "checklists", bid + ".json"))


def base2(bid):
    return load(os.path.join(P2, "checklists", bid + ".json"))


def jb_scope_if(role):
    return {"any": [{"field": "jb_scope", "op": "empty"}, {"field": "jb_scope", "op": "in", "value": ["all", role]}]}


def type_is(role, *values):
    k = f"asset:{role}.type"
    one = {"field": k, "op": "eq", "value": values[0]} if len(values) == 1 else {"field": k, "op": "in", "value": list(values)}
    return {"any": [{"field": k, "op": "empty"}, one]}


def rename_asset_keys(obj, keymap):
    """Rename 'asset:<key>' references (show_if, target 'when', computes) everywhere in obj."""
    s = json.dumps(obj)

    def rep(m):
        k = m.group(1)
        return '"asset:' + keymap.get(k, k) + '"'
    return json.loads(re.sub(r'"asset:([A-Za-z0-9_.]+)"', rep, s))


def entry_status(kind, e):
    if kind == "fields":
        return e["target"]["status"]
    return e["status"]


def entries(ov):
    for k in ENTRY_KINDS:
        for e in ov.get(k, []):
            yield k, e
    for f in ov.get("fields", []):
        yield "fields", f


def used_refs(ov):
    used = []
    for k, e in entries(ov):
        for r in (e.get("source_refs") if k == "fields" else e.get("refs")) or []:
            if r not in used:
                used.append(r)
    for o in ov.get("target_overrides", []):
        for t in o["targets"]:
            for r in t.get("refs", []):
                if r not in used:
                    used.append(r)
    return used


def item_count(ov):
    return sum(1 for _ in entries(ov))


def retarget(src, *, new_id, version, base_id, role, label, keymap, match_asset, controller_field, keep=None,
             scope_keys=None, section_names=None, section_after=None, section_repeat=None, applies_when=None,
             title=None, description=None, scope_note_extra="", controllers=None, component_on_entries=True, shared=()):
    """Copy a phase 2 overlay onto a phase 3 base component. keep = set of entry / field ids to keep (None = all)."""
    ov = copy.deepcopy(src)
    b = base3(base_id)
    ov["schema_version"] = "1.2.0"
    ov["id"] = new_id
    ov["version"] = version
    ov["extends"] = f"{base_id}@{b['version']}"
    ov["equipment_types"] = b["equipment_types"]
    # entries
    for k in ENTRY_KINDS:
        ov[k] = [e for e in ov.get(k, []) if keep is None or e["id"] in keep]
        if not ov[k]:
            ov.pop(k)
    ov["fields"] = [f for f in ov.get("fields", []) if keep is None or f["id"] in keep]
    kept_f = {f["id"] for f in ov["fields"]}
    secs = []
    for s in ov.get("sections", []):
        s["fields"] = [x for x in s["fields"] if x in kept_f]
        if not s["fields"]:
            continue
        if section_names and s["id"] in section_names:
            s["id"], s["title"] = section_names[s["id"]]
        s["component"] = role
        s["show_if"] = jb_scope_if(role) if not s.get("show_if") else {"all": [s["show_if"], jb_scope_if(role)]}
        if section_after:
            s["after"] = section_after
        if section_repeat:
            s["repeat"] = copy.deepcopy(section_repeat)
        secs.append(s)
    ov["sections"] = secs
    # target overrides are not tied to an entry id; files that are split (keep given) have none
    assert keep is None or not ov.get("target_overrides"), new_id
    # keys
    ov = rename_asset_keys(ov, keymap)
    afs = []
    for a in src.get("asset_fields", []):
        a = copy.deepcopy(a)
        if a["key"] == "controller":
            if controller_field is None:
                continue
            a = dict(controller_field)
        elif a["key"] in keymap:
            a["key"] = keymap[a["key"]]
            a["component"] = role
        afs.append(a)
    ov["asset_fields"] = afs
    # entries shared by two files (Heatcraft controller) stay unit-neutral so both copies are identical
    for e in ov.get("manufacturer_notes", []):
        if component_on_entries and e["id"] not in shared:
            e["component"] = role
    for e in ov.get("known_issues", []):
        if component_on_entries and e["id"] not in shared:
            e["applies_to"]["component"] = role
    for k, e in entries(ov):
        if scope_keys and e["id"] in scope_keys and k != "fields":
            e["scope_keys"] = scope_keys[e["id"]]
    m = ov["manufacturer"]
    m["component"] = role
    m["match_asset"] = match_asset
    if applies_when:
        m["applies_when"] = applies_when
    if controllers is not None:
        if controllers:
            m["controllers"] = controllers
        else:
            m.pop("controllers", None)
    m["scope_note"] = m.get("scope_note", "") + scope_note_extra
    if title:
        ov["title"] = title
    if description:
        ov["description"] = description
    ov["references"] = used_refs(ov)
    st = collections.Counter(entry_status(k, e) for k, e in entries(ov))
    ov.setdefault("coverage", {})["items_by_status"] = {s: st[s] for s in bo2.STATUS_ORDER if st.get(s)}
    ov["status_note"] = (src.get("status_note", "") + f" Phase 3: entries of the {label.lower()} only; make, model and controller are "
                         f"read from that unit's data tag ({', '.join(match_asset['make'])} / {', '.join(match_asset['model'])}).").strip()
    order = ["format", "schema_version", "template_kind", "id", "version", "title", "extends", "equipment_types", "units_system",
             "manufacturer", "asset_fields", "modes", "sections", "fields", "target_overrides", "fault_codes", "data_tables",
             "known_issues", "manufacturer_notes", "references", "coverage", "description", "status_note"]
    return {k: ov[k] for k in order if k in ov} | {k: v for k, v in ov.items() if k not in order}


def controllers_of(ov):
    out = []
    for _, e in entries(ov):
        c = e.get("controller")
        if c and c not in out:
            out.append(c)
    return out


# =====================================================================
# Split systems
# =====================================================================
SPLIT_BRANDS = ["american-standard", "bryant", "carrier", "daikin", "goodman", "lennox", "rheem", "trane", "york"]
# entries about the indoor unit (air handler / fan coil / system UI), read in the phase 2 entries' own scope text
SPLIT_INDOOR = {
    "carrier": {"carrier-o2-010", "carrier-o2-011"},   # Infinity UI airflow selections (thermostat); FE4 fan coil airflow
    "goodman": {"goodman-o2-015"},                      # AVPTC air handler airflow
    "lennox": {"lennox-o2-013", "lennox-o2-014"},       # CBK45UHET / CBK43UHET air handler airflow and RDS minimum airflow
    "trane": {"trane-o2-017"},                          # 5TEM4 air handler speed taps
}
SPLIT_SCOPE_KEYS = {"carrier-o2-010": ["thermostat_model"]}  # models list is the Infinity control (SYSTXCCITC01*), not a unit model
FURNACE_BRANDS = ["american-standard", "daikin", "goodman", "lennox", "rheem", "trane", "york"]  # bryant, carrier: no entries

OUT_KEYS = {"model": "outdoor.model", "make": "outdoor.make"}
IN_KEYS = {"model": "indoor.model", "make": "indoor.make"}
OUT_MATCH = {"make": ["outdoor.make"], "model": ["outdoor.model"], "controller": ["outdoor.controller"]}
IN_MATCH = {"make": ["indoor.make"], "model": ["indoor.model"], "controller": ["indoor.controller"]}
OUT_CTL = {"key": "outdoor.controller", "label": "Outdoor unit control / defrost board", "type": "text", "component": "outdoor"}
IN_CTL = {"key": "indoor.controller", "label": "Indoor unit control board / system control", "type": "text", "component": "indoor"}


def split_scope_note(brand, has_indoor):
    """Name only the sibling files that are actually built for this brand."""
    others = []
    if has_indoor:
        others.append(f"indoor unit entries are in split-ac-hp--{brand}-indoor")
    if brand in FURNACE_BRANDS:
        others.append(f"gas furnace entries (from furnace-gas--{brand}) are in split-ac-hp--{brand}-furnace")
    note = " Phase 3: this file holds the outdoor unit (condenser / heat pump) entries"
    if others:
        note += "; " + " and ".join(others)
    return note + "."


def build_split():
    out = []
    for brand in SPLIT_BRANDS:
        src = p2_overlay(f"split-ac-hp--{brand}")
        make = src["manufacturer"]["make"]
        ind = SPLIT_INDOOR.get(brand, set())
        all_ids = {e["id"] for _, e in entries(src)}
        assert ind <= all_ids, (brand, ind - all_ids)
        outdoor = retarget(
            src, new_id=src["id"], version="2.0.0", base_id="split-ac-hp", role="outdoor", label="Outdoor unit",
            keymap=OUT_KEYS, match_asset=OUT_MATCH, controller_field=OUT_CTL, keep=all_ids - ind, scope_keys=SPLIT_SCOPE_KEYS,
            title=f"{make} add-on (outdoor unit): Split system air conditioner / heat pump",
            description=(src["description"] + f" Phase 3: applies when the outdoor unit's make is {make}; entries scoped by model "
                         "are compared with the outdoor unit's model."),
            scope_note_extra=split_scope_note(brand, bool(ind)))
        if ind:
            ind_ctls = [c for c in controllers_of({k: [e for e in src.get(k, []) if e["id"] in ind] for k in ENTRY_KINDS})]
            out_ctls = controllers_of(outdoor)
            outdoor["manufacturer"]["controllers"] = [c for c in src["manufacturer"].get("controllers", [])
                                                      if not (c in ind_ctls and c not in out_ctls)]
        out.append(outdoor)
        if ind:
            indoor = retarget(
                src, new_id=f"split-ac-hp--{brand}-indoor", version="1.0.0", base_id="split-ac-hp", role="indoor",
                label="Indoor unit", keymap=IN_KEYS, match_asset=IN_MATCH, controller_field=IN_CTL, keep=ind,
                scope_keys=SPLIT_SCOPE_KEYS, controllers=ind_ctls,
                title=f"{make} add-on (indoor unit): Split system air handler / fan coil",
                description=(f"{make} entries about the indoor unit of a split system (air handler, fan coil or system control), moved out "
                             f"of split-ac-hp--{brand} in phase 3 with their text, scope and sources unchanged. Applies when the indoor unit's "
                             f"make is {make}."),
                scope_note_extra=" Phase 3: indoor unit entries only.")
            out.append(indoor)
    for brand in FURNACE_BRANDS:
        src = p2_overlay(f"furnace-gas--{brand}")
        make = src["manufacturer"]["make"]
        slug = brand.replace("-", "_")
        names = {s["id"]: (f"{slug}_furnace_mfg_checks", f"{make} furnace: manufacturer checks") for s in src.get("sections", [])}
        fur = retarget(
            src, new_id=f"split-ac-hp--{brand}-furnace", version="1.0.0", base_id="split-ac-hp", role="indoor",
            label="Indoor gas furnace", keymap=IN_KEYS, match_asset=IN_MATCH, controller_field=IN_CTL,
            section_names=names, section_after="gas_heat", applies_when=type_is("indoor", "furnace_gas"),
            title=f"{make} furnace add-on: Split system with a gas furnace indoor unit",
            description=(f"The phase 2 {make} gas furnace entries (furnace-gas--{brand} {src['version']}), placed on the indoor unit of a split "
                         f"system. Applies when the indoor unit's make is {make} and its type is a gas furnace (or not yet entered). Entry "
                         "text, models, values and sources are those of furnace-gas--" + brand + "; only the asset keys are renamed to the "
                         "indoor unit's keys."),
            scope_note_extra=" Phase 3: same entries as furnace-gas--" + brand + ", read against the split system's indoor unit.")
        out.append(fur)
    return out


# =====================================================================
# Refrigeration
# =====================================================================
CU = "condensing_unit"
CU_KEYS = {"model": f"{CU}.model", "make": f"{CU}.make", "compressor_model": f"{CU}.compressor_model",
           "compressor_make": f"{CU}.compressor_make"}
EV_KEYS = {"model": "evaporator.model", "make": "evaporator.make"}
SYS_CTL = {"key": "controller", "label": "Controller / control board", "type": "text"}  # walk-in controller stays system-level
HC_CU = {"heatcraft_hc_013", "heatcraft_hc_014", "heatcraft-hc-007", "heatcraft-hc-008", "heatcraft-hc-009", "heatcraft-hc-010",
         "heatcraft-hc-011", "heatcraft-hc-012"}
HC_EV = {"heatcraft_hc_015", "heatcraft_hc_017", "heatcraft-hc-020", "heatcraft-hc-001", "heatcraft-hc-002", "heatcraft-hc-003",
         "heatcraft-hc-004", "heatcraft-hc-005", "heatcraft-hc-016", "heatcraft-hc-018", "heatcraft-hc-019", "heatcraft-hc-021"}
# in both files: hc-006 (evaporator superheat at the DOE test point, a system setting) and every Beacon II / intelliGen controller
# entry (that control has a condensing unit board and an evaporator board / sits in the unit cooler and drives both)


def build_refrig():
    out = []
    b = base3("refrigeration-walkin-reachin")
    evap_repeat = [s for s in b["sections"] if s["id"] == "evap_unit"][0]["repeat"]
    src = p2_overlay("refrigeration-walkin-reachin--copeland")
    dixell = {e["id"]: ["controller"] for _, e in entries(src) if str(e.get("controller", "")).startswith("Dixell")}
    out.append(retarget(
        src, new_id=src["id"], version="2.0.0", base_id="refrigeration-walkin-reachin", role=CU, label="Condensing unit",
        keymap=CU_KEYS, match_asset={"make": [f"{CU}.compressor_make", f"{CU}.make"], "model": [f"{CU}.compressor_model", f"{CU}.model"],
                                     "controller": ["controller"]},
        controller_field=SYS_CTL, scope_keys=dixell, component_on_entries=False,
        description=src["description"] + (" Phase 3: compressor keys are the condensing unit's; Dixell controller entries are scoped by the "
                                          "controller model (scope_keys), not the compressor model."),
        scope_note_extra=" Phase 3: Dixell XR06CX / XR70CX entries compare their model list with the asset 'controller' value."))
    src = p2_overlay("refrigeration-walkin-reachin--danfoss")
    out.append(retarget(
        src, new_id=src["id"], version="2.0.0", base_id="refrigeration-walkin-reachin", role=CU, label="Condensing unit",
        keymap=CU_KEYS, match_asset={"make": [f"{CU}.make"], "model": [f"{CU}.model"], "controller": ["controller"]},
        controller_field=SYS_CTL, description=src["description"] + " Phase 3: matched on the condensing unit's make."))
    src = p2_overlay("refrigeration-walkin-reachin--heatcraft")
    all_ids = {e["id"] for _, e in entries(src)}
    both = {"heatcraft-hc-006"} | {e["id"] for _, e in entries(src) if str(e.get("controller", "")).startswith(("Beacon II", "intelliGen"))}
    missing = all_ids - HC_CU - HC_EV - both
    extra = (HC_CU | HC_EV) - all_ids
    assert not missing and not extra, (missing, extra)
    assert not (HC_CU & HC_EV)
    out.append(retarget(
        src, new_id=src["id"], version="2.0.0", base_id="refrigeration-walkin-reachin", role=CU, label="Condensing unit",
        keymap=CU_KEYS, match_asset={"make": [f"{CU}.make"], "model": [f"{CU}.model"], "controller": ["controller"]},
        controller_field=SYS_CTL, keep=HC_CU | both, shared=both,
        title="Heatcraft add-on (condensing unit): Walk-in / reach-in refrigeration",
        description=src["description"] + (" Phase 3: condensing unit entries; unit cooler entries moved to "
                                          "refrigeration-walkin-reachin--heatcraft-evaporator. hc-006 and the Beacon II / intelliGen "
                                          "controller entries are in both files (same ids, same text) because that control spans both units."),
        scope_note_extra=" Phase 3: condensing unit entries and the shared controller entries."))
    out.append(retarget(
        src, new_id="refrigeration-walkin-reachin--heatcraft-evaporator", version="1.0.0", base_id="refrigeration-walkin-reachin",
        role="evaporator", label="Evaporator (unit cooler)", keymap=EV_KEYS,
        match_asset={"make": ["evaporator.make"], "model": ["evaporator.model"], "controller": ["controller"]},
        controller_field=SYS_CTL, keep=HC_EV | both, shared=both, section_names={"heatcraft_mfg_checks": ("heatcraft_evap_mfg_checks", "Heatcraft unit cooler: manufacturer checks")},
        section_repeat=evap_repeat,
        title="Heatcraft add-on (unit cooler): Walk-in / reach-in refrigeration",
        description=("Heatcraft unit cooler (evaporator) entries, moved out of refrigeration-walkin-reachin--heatcraft in phase 3 with their "
                     "text, scope and sources unchanged. Applies when any evaporator's make is Heatcraft; its checks repeat per evaporator. "
                     "hc-006 and the Beacon II / intelliGen controller entries are also in the condensing unit file (same ids, same text)."),
        scope_note_extra=" Phase 3: unit cooler entries and the shared controller entries."))
    return out


# =====================================================================
# CRAC
# =====================================================================
def build_crac():
    out = []
    for brand in ("vertiv", "stulz", "data-aire", "schneider-electric"):
        src = p2_overlay(f"crac-crah--{brand}")
        out.append(retarget(
            src, new_id=src["id"], version="2.0.0", base_id="crac-crah", role="indoor", label="CRAC / CRAH unit",
            keymap=IN_KEYS, match_asset=IN_MATCH,
            controller_field={"key": "indoor.controller", "label": "Unit controller", "type": "text", "component": "indoor"},
            description=src["description"] + " Phase 3: matched on the room unit's make and model (indoor.make / indoor.model)."))
    return out


# =====================================================================
# checks
# =====================================================================
def asset_refs(obj):
    return set(re.findall(r'"asset:([A-Za-z0-9_.]+)"', json.dumps(obj)))


def check_overlay(ov):
    errs = []
    V = jsonschema.Draft202012Validator(SCHEMA)
    for e in V.iter_errors(ov):
        errs.append(f"schema: {e.message[:200]} at {list(e.absolute_path)}")
    for r in ov.get("references", []):
        if r not in REFS:
            errs.append(f"reference {r} missing from references.json")
    if set(used_refs(ov)) - set(ov.get("references", [])):
        errs.append("refs used but not listed")
    ids = [e["id"] for _, e in entries(ov)]
    dup = [i for i, n in collections.Counter(ids).items() if n > 1]
    if dup:
        errs.append(f"duplicate ids {dup}")
    bid = ov["extends"].split("@")[0]
    base = base3(bid)
    bf = {f["id"] for f in base["fields"]}
    bs = {s["id"] for s in base["sections"]}
    for f in ov.get("fields", []):
        if f["id"] in bf:
            errs.append(f"field {f['id']} collides with a base field")
    for s in ov.get("sections", []):
        if s["id"] in bs:
            errs.append(f"section {s['id']} collides with a base section")
        if s.get("after") and s["after"] not in bs:
            errs.append(f"section {s['id']}: after {s['after']} not in base")
    for o in ov.get("target_overrides", []):
        if o["field"] not in bf:
            errs.append(f"override for missing base field {o['field']}")
        for tg in o["targets"]:
            if "when" not in tg:
                errs.append(f"override on {o['field']} has no 'when'")
    merged, log = oi.merge(base, [ov])
    if any("skipped" in x for x in log):
        errs.append("merge: " + "; ".join(log))
    merged["template_kind"] = "base"
    merged.pop("manufacturer", None)
    errs += ["merged: " + e for e in bt2.check_template(merged)]
    errs += ["merged: " + e for e in bt3.check_components(merged, base2(bid))]
    keys = {a["key"] for a in merged["asset_fields"]}
    m = ov["manufacturer"]
    need = asset_refs(ov) | set(sum(m["match_asset"].values(), []))
    for _, e in entries(ov):
        need |= set(e.get("scope_keys", []))
    for k in sorted(need - keys):
        errs.append(f"asset key {k} not in merged asset_fields")
    comp_roles = {c["role"] for c in base["components"]}
    if m.get("component") not in comp_roles:
        errs.append(f"manufacturer.component {m.get('component')} not a base component")
    for k in m["match_asset"]["make"] + m["match_asset"]["model"]:
        if "." in k and k.split(".")[0] != m["component"]:
            errs.append(f"match key {k} is not on component {m['component']}")
    for s in ov.get("sections", []):
        if s.get("component") != m["component"]:
            errs.append(f"section {s['id']}: component differs from the overlay's")
    secf = [x for s in ov.get("sections", []) for x in s["fields"]]
    if sorted(secf) != sorted(f["id"] for f in ov.get("fields", [])):
        errs.append("fields and sections do not match")
    # no phase 2 base key left behind
    old = {"model", "make", "compressor_model", "compressor_make", "phase", "system_type"}
    for k in asset_refs(ov):
        if k in old:
            errs.append(f"un-renamed asset key {k}")
    return errs


def check_family(ovs, bid):
    """Every overlay of one base merged together: no id clashes except the shared Heatcraft controller entries."""
    errs = []
    base = base3(bid)
    seen = {}
    for ov in ovs:
        for k, e in entries(ov):
            key = (k, e["id"])
            if key in seen and seen[key][1] != e:
                errs.append(f"{ov['id']}: {k} {e['id']} differs from the copy in {seen[key][0]}")
            seen.setdefault(key, (ov["id"], e))
        for s in ov.get("sections", []):
            if ("section", s["id"]) in seen:
                errs.append(f"{ov['id']}: section {s['id']} also in {seen[('section', s['id'])][0]}")
            seen[("section", s["id"])] = (ov["id"], s)
    merged, log = oi.merge(base, ovs)
    if any("skipped" in x for x in log):
        errs.append("merge all: " + "; ".join(x for x in log if "skipped" in x))
    merged["template_kind"] = "base"
    errs += ["merged all: " + e for e in bt2.check_template(merged)]
    errs += ["merged all: " + e for e in bt3.check_components(merged, base2(bid))]
    return errs, merged


def to_md(ov):
    md = bo2.to_md(ov).replace("Generated from tools/research by tools/build_overlays.py.",
                               "Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).")
    m = ov["manufacturer"]
    lab = {c["role"]: c["label"] for c in base3(ov["extends"].split("@")[0])["components"]}[m["component"]]
    add = [f"**Unit:** {lab} (component `{m['component']}`). Make from {' then '.join(m['match_asset']['make'])}; model from "
           f"{' then '.join(m['match_asset']['model'])}; controller from {' then '.join(m['match_asset'].get('controller', ['controller']))}. "
           "Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.", ""]
    if m.get("applies_when"):
        aw = m["applies_when"]
        try:
            k = aw["any"][0]["field"].split(":", 1)[1]
            v = aw["any"][1]["value"]
            txt = f"{k} is empty or {v if isinstance(v, str) else ' / '.join(v)}"
        except (KeyError, IndexError, TypeError):
            txt = json.dumps(aw)
        add += [f"**Applies only when:** {txt} (a tech can still add it by hand).", ""]
    sk = [(e["id"], e["scope_keys"]) for _, e in entries(ov) if e.get("scope_keys")]
    if sk:
        add += ["**Entries scoped by another key:** " + "; ".join(f"{i} by {', '.join(k)}" for i, k in sk) + ".", ""]
    marker = "**Matches make:**"
    i = md.index(marker)
    j = md.index("\n\n", i) + 2
    return md[:j] + "\n".join(add) + "\n" + md[j:]


def main():
    os.makedirs(OUT, exist_ok=True)
    built = build_split() + build_refrig() + build_crac()
    bad = 0
    for ov in built:
        errs = check_overlay(ov)
        if errs:
            bad += 1
            print("ERRORS", ov["id"])
            for e in errs[:15]:
                print("   ", e)
    fam_errs = []
    for bid in BASES:
        ovs = [o for o in built if o["extends"].startswith(bid + "@")]
        e, merged = check_family(ovs, bid)
        fam_errs += e
        print(f"{bid}: {len(ovs)} overlays merge together -> {len(merged['sections'])} sections, {len(merged['fields'])} fields, "
              f"{sum(len(merged.get(k, [])) for k in ENTRY_KINDS)} entries")
    for e in fam_errs:
        print("FAMILY", e)
    # write
    p2_index = load(os.path.join(P2O, "index.json"))
    new_ids = {o["id"] for o in built}
    index = []
    for e in p2_index["overlays"]:
        if e["id"] in new_ids:
            continue
        e = dict(e)
        e["shipped_in"] = "phase2"
        e["file"] = "../../field-app-phase2/overlays/" + e["file"]
        e["readable"] = "../../field-app-phase2/overlays/" + e["readable"]
        index.append(e)
    p2_by_id = {e["id"]: e for e in p2_index["overlays"]}
    for ov in built:
        with open(os.path.join(OUT, ov["id"] + ".json"), "w") as f:
            json.dump(ov, f, indent=1, ensure_ascii=False)
            f.write("\n")
        with open(os.path.join(OUT, ov["id"] + ".md"), "w") as f:
            f.write(to_md(ov))
        m = ov["manufacturer"]
        cnt = {k: len(ov.get(k, [])) for k in ("fault_codes", "data_tables", "known_issues", "manufacturer_notes", "fields", "target_overrides")}
        prev = p2_by_id.get(ov["id"])
        index.append({"id": ov["id"], "version": ov["version"], "base": ov["extends"].split("@")[0], "extends": ov["extends"],
                      "make": m["make"], "aliases": m.get("aliases", []), "component": m["component"],
                      "applies_when": m.get("applies_when"), "file": ov["id"] + ".json", "readable": ov["id"] + ".md",
                      "items": item_count(ov), "counts": cnt, "items_by_status": ov["coverage"]["items_by_status"],
                      "stub": item_count(ov) == 0, "shipped_in": "phase3",
                      "replaces": f"{prev['id']}@{prev['version']}" if prev else None,
                      "derived_from": None if prev else ("furnace-gas--" + ov["id"].split("--")[1][:-len("-furnace")] if ov["id"].endswith("-furnace")
                                                         else ov["id"].rsplit("-", 1)[0] if ov["id"].endswith(("-indoor", "-evaporator")) else None)})
    for e in index:
        if e.get("applies_when") is None:
            e.pop("applies_when", None)
    json.dump({"format": "fieldapp.overlay_index", "schema_version": "1.2.0",
               "note": ("Complete overlay list after phase 3. shipped_in says which folder holds the file (paths are relative to this "
                        "index). Phase 3 files replace the phase 2 file of the same id. An overlay with a component reads make, model "
                        "and controller from that unit's keys; applies_when, if present, must also hold. See APP-SPEC-phase3.md."),
               "overlays": index}, open(os.path.join(OUT, "index.json"), "w"), indent=1, ensure_ascii=False)
    # every phase 2 entry of the re-targeted overlays is in exactly one phase 3 file (or both Heatcraft files, by design)
    lost = []
    srcs = [f"split-ac-hp--{b}" for b in SPLIT_BRANDS] + [f"furnace-gas--{b}" for b in FURNACE_BRANDS] + \
           [f"refrigeration-walkin-reachin--{b}" for b in ("copeland", "danfoss", "heatcraft")] + \
           [f"crac-crah--{b}" for b in ("vertiv", "stulz", "data-aire", "schneider-electric")]
    have = collections.Counter((k, e["id"]) for ov in built for k, e in entries(ov))
    for sid in srcs:
        for k, e in entries(p2_overlay(sid)):
            if have[(k, e["id"])] == 0:
                lost.append(f"{sid}: {e['id']}")
    twice = [i for (k, i), n in have.items() if n > 1 and not re.match(r"heatcraft-hc-0", i)]
    print(f"{len(built)} phase 3 overlays written, {sum(item_count(o) for o in built)} entries (shared Heatcraft entries counted twice); "
          f"index lists {len(index)} overlays")
    print("phase 2 entries not carried:", lost or "none", "| unexpected duplicates:", twice or "none")
    sys.exit(1 if bad or fam_errs or lost or twice else 0)


if __name__ == "__main__":
    main()
