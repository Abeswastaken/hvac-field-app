#!/usr/bin/env python3
"""Build the manufacturer overlay templates (phase 2, part 1).

Every entry comes from tools/research/*.json through p2_common.prepare_items(), which applies
the spot-check errata and the status caps. Nothing here adds a value. Targets that change how a
base field is flagged (target_overrides) are listed by hand in OVERRIDES below, each tied to the
research item that states it.

usage: python3 tools/build_overlays.py
writes overlays/<base>--<make>.json and .md, overlays/index.json, build/coverage.json,
then validates each overlay against the schema, merges it onto its base with
overlay_impl.merge() and runs the base integrity check on the merged template.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import jsonschema  # noqa: E402
from p2_common import prepare_items, brand_records, MAKE_OF_BRAND, item_value_text, STATUS_ORDER  # noqa: E402
import overlay_impl as oi  # noqa: E402
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("p2_base_build_templates", os.path.join(HERE, "base", "build_templates.py"))
bt = importlib.util.module_from_spec(_spec)  # phase 2 base builder (not phase 1's file of the same name)
_spec.loader.exec_module(bt)

P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
OUT = os.path.join(ROOT, "overlays")
SCHEMA = json.load(open(os.path.join(ROOT, "schema", "template.schema.json")))
REFS = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "references.json")))["references"]}

SPLIT = ["split-ac-hp", "rtu-gas-electric", "rtu-heat-pump", "furnace-gas"]
CHILL = ["chiller-water-cooled", "chiller-air-cooled"]
HW, ST = "boiler-hot-water", "boiler-steam-low-pressure"
REFR, VFD, CRAC = "refrigeration-walkin-reachin", "vfd", "crac-crah"

DRIVE_MATCH = {"make": ["drive_make", "make"], "model": ["drive_model", "model"]}
COMP_MATCH = {"make": ["compressor_make", "make"], "model": ["compressor_model", "model"]}

# One entry per make and group of bases. 'research' = research make names (after MAKE_OF_BRAND).
# Aliases are names the asset make may carry for the SAME products. Sister brands with their own
# model numbers (Payne, Armstrong Air, Coleman, Luxaire ...) are not aliases: the tech can still
# add an overlay by hand.
CONFIG = [
    dict(make="Vertiv", slug="vertiv", research=["Vertiv"], aliases=["Liebert", "Emerson Network Power", "Vertiv Liebert"], bases=[CRAC]),
    dict(make="Stulz", slug="stulz", research=["Stulz"], aliases=["STULZ Air Technology Systems"], bases=[CRAC]),
    dict(make="Data Aire", slug="data-aire", research=["Data Aire"], aliases=["DataAire", "Data Aire Inc."], bases=[CRAC]),
    dict(make="Schneider Electric", slug="schneider-electric", research=["Schneider Electric"],
         aliases=["APC", "APC by Schneider Electric"], bases=[CRAC]),
    dict(make="Carrier", slug="carrier", research=["Carrier"], aliases=["Carrier Commercial"], bases=SPLIT + CHILL,
         related="Bryant and Payne share many Carrier platforms but are separate overlays; items here keep Carrier's model scope."),
    dict(make="Bryant", slug="bryant", research=["Bryant"], aliases=[], bases=SPLIT,
         related="Only items read in Bryant-branded documents are here. The Carrier overlay can be added by hand; its items keep Carrier's model scope."),
    dict(make="Trane", slug="trane", research=["Trane"], aliases=["Trane Technologies", "Trane Commercial"], bases=SPLIT + CHILL,
         related="American Standard is a separate overlay; shared Trane / American Standard documents are listed in both where the research read them for both."),
    dict(make="American Standard", slug="american-standard", research=["American Standard"],
         aliases=["American Standard Heating & Air Conditioning", "American Standard Heating and Air Conditioning"], bases=SPLIT,
         related="The Trane overlay can be added by hand; its items keep Trane's model scope."),
    dict(make="Lennox", slug="lennox", research=["Lennox"], aliases=["Lennox International", "Lennox Commercial"], bases=SPLIT,
         related="Allied, Armstrong Air, Ducane and AirEase are not matched automatically (own model numbers)."),
    dict(make="York", slug="york", research=["York"], aliases=["YORK", "Johnson Controls", "JCI", "Johnson Controls Ducted Systems", "York International"],
         bases=SPLIT + CHILL, related="Coleman, Luxaire, Champion and Fraser-Johnston are not matched automatically; one furnace item names Coleman and Luxaire in its own scope."),
    dict(make="Daikin", slug="daikin", research=["Daikin"], aliases=["Daikin Comfort", "Daikin Comfort Technologies", "Daikin Applied", "McQuay", "Daikin McQuay"],
         bases=SPLIT + CHILL, related="Goodman and Amana are a separate overlay."),
    dict(make="Goodman", slug="goodman", research=["Goodman"], aliases=["Amana", "Janitrol", "Goodman Manufacturing"], bases=SPLIT,
         related="Goodman documents list the Amana model numbers alongside the Goodman ones; Daikin is a separate overlay."),
    dict(make="Rheem", slug="rheem", research=["Rheem"], aliases=["Ruud", "Rheem Manufacturing"], bases=SPLIT,
         related="Ruud is matched as an alias. No Ruud-branded document was read; some Rheem documents print a brand-letter placeholder in the model number."),
    dict(make="Lochinvar", slug="lochinvar", research=["Lochinvar"], aliases=["Lochinvar LLC"], bases=[HW]),
    dict(make="Weil-McLain", slug="weil-mclain", research=["Weil-McLain"], aliases=[], bases=[HW, ST]),
    dict(make="Burnham", slug="burnham", research=["Burnham"], aliases=["U.S. Boiler Company", "US Boiler Company", "Burnham Commercial", "Burnham Hydronics"], bases=[HW, ST]),
    dict(make="Navien", slug="navien", research=["Navien"], aliases=["KD Navien", "Navien Inc."], bases=[HW]),
    dict(make="Viessmann", slug="viessmann", research=["Viessmann"], aliases=["Viessmann Manufacturing Company"], bases=[HW]),
    dict(make="Cleaver-Brooks", slug="cleaver-brooks", research=["Cleaver-Brooks"], aliases=[], bases=[HW, ST]),
    dict(make="Heatcraft", slug="heatcraft", research=["Heatcraft"],
         aliases=["Bohn", "Larkin", "Climate Control", "Chandler", "Heatcraft Refrigeration Products", "Heatcraft Worldwide Refrigeration"], bases=[REFR]),
    dict(make="Copeland", slug="copeland", research=["Copeland"], aliases=["Emerson Climate Technologies", "Copeland Scroll"], bases=[REFR],
         match=COMP_MATCH, extra_asset=[{"key": "compressor_make", "label": "Compressor make", "type": "text"}],
         related="Matched on the compressor make first (asset compressor_make), then the unit make; offered when the controller is a CoreSense, Comfort Alert or Dixell module."),
    dict(make="Danfoss", slug="danfoss", research=["Danfoss"], aliases=["Danfoss Climate Solutions"], bases=[REFR]),
    dict(make="ABB", slug="abb", research=["ABB"], aliases=["ABB Drives"], bases=[VFD], match=DRIVE_MATCH,
         extra_asset=[{"key": "drive_make", "label": "Drive make", "type": "text"}]),
    dict(make="Danfoss", slug="danfoss", research=["Danfoss"], aliases=["Danfoss Drives", "VLT", "Danfoss VLT"], bases=[VFD], match=DRIVE_MATCH,
         extra_asset=[{"key": "drive_make", "label": "Drive make", "type": "text"}]),
    dict(make="Yaskawa", slug="yaskawa", research=["Yaskawa"], aliases=["Yaskawa America"], bases=[VFD], match=DRIVE_MATCH,
         extra_asset=[{"key": "drive_make", "label": "Drive make", "type": "text"}]),
    dict(make="Schneider Electric", slug="schneider-electric", research=["Schneider Electric"], aliases=["Square D", "Schneider", "Altivar"],
         bases=[VFD], match=DRIVE_MATCH, extra_asset=[{"key": "drive_make", "label": "Drive make", "type": "text"}]),
]

CONTROLLER_ASSET = {"key": "controller", "label": "Controller / control board", "type": "text"}

# ---------------------------------------------------------------- hand-listed target overrides
# Each: overlay id -> list of (field, targets). Values copied from the cited research items.
LNX_39_70 = ["P2-LENN-LNX-016", "P2-LENN-LNX-017", "P2-LENN-LNX-018", "P2-LENN-LNX-019", "P2-LENN-LNX-020", "P2-LENN-LNX-021", "P2-LENN-LNX-022"]


def _models_of(refs, items_by_ref):
    out = []
    for r in refs:
        for g in scope_of(items_by_ref[r])[0]:
            out.append(g if g.endswith("*") else g + "*")
    return out


def overrides_for(oid, items_by_ref):
    def when(pats, keys=("model",)):
        return {"any": [{"field": f"asset:{k}", "op": "glob", "value": pats} for k in keys]} if len(keys) > 1 else \
               {"field": f"asset:{keys[0]}", "op": "glob", "value": pats}
    if oid == "furnace-gas--lennox":
        return [("gh_igniter_ohms", [
            {"when": when(_models_of(["P2-LENN-LNX-023"], items_by_ref)), "kind": "range", "min": 10.9, "max": 19.7, "unit": "ohm",
             "severity_when_out": "watch",
             "text": "Lennox G61MP (2004 literature, voltage-ramping SureLight control): 10.9-19.7 ohm. Single older source.",
             "status": items_by_ref["P2-LENN-LNX-023"]["_status"], "refs": ["P2-LENN-LNX-023", "C5"]},
            {"when": when(_models_of(LNX_39_70, items_by_ref)), "kind": "range", "min": 39, "max": 70, "unit": "ohm",
             "text": "Lennox (EL296UHE, EL296DFE, EL296DFV, SL280UHNV, ML180 models listed): a good ignitor reads 39-70 ohm at room temperature.",
             "status": "verified", "refs": LNX_39_70 + ["C5"]}])]
    if oid == "furnace-gas--goodman":
        return [("gh_igniter_ohms", [
            {"when": when(_models_of(["P2-DKGD-GDM-004"], items_by_ref)), "kind": "range", "min": 37, "max": 68, "unit": "ohm",
             "text": "Goodman / Amana single-stage 92-96 % furnaces, igniter p/n 0130F00008: 37-68 ohm at room temperature.",
             "status": items_by_ref["P2-DKGD-GDM-004"]["_status"], "refs": ["P2-DKGD-GDM-004", "C5"]},
            {"when": when(_models_of(["P2-DKGD-GDM-022"], items_by_ref)), "kind": "range", "min": 37, "max": 68, "unit": "ohm",
             "text": "Goodman / Amana GM9C80, GC9C80, AM9C80, AC9C80: 37-68 ohm at room temperature (steady 0.37-0.68 A at 120 V).",
             "status": items_by_ref["P2-DKGD-GDM-022"]["_status"], "refs": ["P2-DKGD-GDM-022", "C5"]},
            {"when": when(_models_of(["P2-DKGD-GDM-009"], items_by_ref)), "kind": "manufacturer", "unit": "ohm",
             "text": "Goodman / Amana 80 % single-stage furnaces: two igniters are fitted depending on build. Identify by part number.",
             "examples": [{"text": "Carbide mini igniter p/n 20165703: 30-300 ohm", "min": 30, "max": 300, "ref": "P2-DKGD-GDM-009"},
                          {"text": "Igniter p/n 0130F00008: 37-68 ohm at room temperature", "min": 37, "max": 68, "ref": "P2-DKGD-GDM-009"}],
             "status": items_by_ref["P2-DKGD-GDM-009"]["_status"], "refs": ["P2-DKGD-GDM-009", "C5"]}])]
    if oid == "boiler-steam-low-pressure--burnham":
        ind = ["IN3*", "IN4*", "IN5*", "IN6*", "IN7*", "IN8*", "IN9*", "IN10*", "IN11*", "IN12*"]
        return [("st_ptrol_main", [
            {"when": when(ind), "kind": "manufacturer", "unit": "psi",
             "text": "Burnham Independence IN3-IN12: the setting depends on the pressure limit fitted. The manual allows varying it to suit the system; maximum allowable 15 psi.",
             "examples": [{"text": "L404A1354: cut-out (main scale) 2 psi, differential below 2 psi", "ref": "P2-BOIL-BUR-003"},
                          {"text": "L404A1651 or L404F1367: cut-out 1 psi, differential 0.5 psi", "ref": "P2-BOIL-BUR-003"}],
             "status": items_by_ref["P2-BOIL-BUR-003"]["_status"], "refs": ["P2-BOIL-BUR-003", "C10a"]},
            {"when": when(_models_of(["P2-BOIL-BUR-008"], items_by_ref)), "kind": "manufacturer", "unit": "psi",
             "text": "Burnham V-9 steam (V-903 to V-912, 1995 manual; current V9A / V9H manuals not checked): PA404 Pressuretrol cut-in 3 psi, differential 2 psi.",
             "examples": [{"text": "PA404: cut-in 3 psi, differential 2 psi", "ref": "P2-BOIL-BUR-008"}],
             "status": items_by_ref["P2-BOIL-BUR-008"]["_status"], "refs": ["P2-BOIL-BUR-008", "C10a"]}])]
    if oid == "vfd--abb":
        it = items_by_ref["P2-VFD-ABB-061"]
        pats = [g if g.endswith("*") else g + "*" for g in scope_of(it)[0]]
        return [("pw_v_imbalance", [
            {"when": when(pats, ("drive_model", "model")), "kind": "max", "max": 3, "unit": "%",
             "text": "ABB ACH580-31 (208/230 V supplement) and ACS580-01 hardware manual: input voltage imbalance max +/-3 % of nominal phase-to-phase voltage. "
                     "ABB states it against nominal voltage; this field computes NEMA unbalance against the measured average. The ACH580-01 hardware manual was not read.",
             "status": it["_status"], "refs": ["P2-VFD-ABB-061", "E1c"]}])]
    return []


# ---------------------------------------------------------------- scope helpers
def _is_range(g):
    if "/" in g:
        return True
    parts = g.split("-")
    if len(parts) != 2:
        return False
    a, b = parts
    if not a or not b:
        return False
    m = re.fullmatch(r"[A-Z]?\d+", b)
    if m and re.search(r"[A-Z]?\d+$", a) and len(re.search(r"[A-Z]?\d+$", a).group(0)) == len(b) and \
            (b[0].isdigit() == re.search(r"[A-Z]?\d+$", a).group(0)[0].isdigit()):
        return True
    if "*" in g:
        return False
    common = os.path.commonprefix([a, b])
    return len(common) >= 2 and a != b


def scope_of(it):
    """-> (globs, texts). Ranges such as 'KBN081-KBN286' or 'S9X1/S9X2' are kept as text, never globs."""
    globs, texts = [], list(it["_mtext"])
    for g in it["_globs"]:
        (texts if _is_range(g) else globs).append(g)
    return globs, texts


def applies_text(it, texts):
    parts = []
    if it.get("model_family"):
        parts.append(it["model_family"])
    if texts:
        parts.append("models as printed: " + "; ".join(texts))
    s = ". ".join(parts)
    if it.get("scope_note"):
        s = (s + ". " if s else "") + "Source scope: " + it["scope_note"]
    return s.strip()


def notes_text(it, extra=()):
    bits = [it.get("notes") or ""] + list(extra) + it["_audit"]
    return " ".join(b.strip() for b in bits if b and b.strip())


def model_show_if(globs, keys):
    pats = [g if g.endswith("*") else g + "*" for g in globs]
    empt = [{"field": f"asset:{k}", "op": "empty"} for k in keys]
    hits = [{"field": f"asset:{k}", "op": "glob", "value": pats} for k in keys]
    return {"any": ([{"all": empt}] if len(empt) > 1 else empt) + hits}


def fid(slug, item_id):
    return re.sub(r"[^a-z0-9_]", "_", f"{slug}_{item_id}".lower())


def eid(slug, item_id):
    return re.sub(r"[^a-z0-9_\-]", "-", f"{slug}-{item_id}".lower())


def clean_table(tb):
    rows = []
    for r in tb.get("rows", []):
        rows.append([c if isinstance(c, (int, float, str)) or c is None else str(c) for c in r])
    return {"columns": [str(c) for c in tb.get("columns", [])], "rows": rows}


def code_keys(code):
    c = (code or "").strip()
    keys = {oi.norm_code(c)}
    m = re.fullmatch(r"(?:Warning|Alarm|Warning/Alarm)\s+(\d+)", c, re.I)
    if m:
        n = m.group(1)
        keys |= {n, "W" + n, "A" + n, "WARNING" + n, "ALARM" + n}
    elif re.search(r"\s/\s|,|;", c):
        for p in re.split(r"\s*/\s*|\s*,\s*|\s*;\s*", c):
            keys.add(oi.norm_code(p))
    m = re.fullmatch(r"(?:[A-Za-z ]*?\s)?(\d+)\s*flash(?:es)?", c, re.I)
    if m:
        keys |= {m.group(1), m.group(1) + "FLASH", m.group(1) + "FLASHES"}
    m = re.match(r"^([0-9A-F]{2,3})((?:\s*/\s*[0-9A-F]{2,3})*)(?:-([0-9A-F]{2,3}))?\s+[A-Z][a-z]", c)
    if m:
        keys.add(m.group(1))
        for p in re.findall(r"[0-9A-F]{2,3}", m.group(2) or ""):
            keys.add(p)
        if m.group(3):
            keys.add(m.group(3))
    return sorted(k for k in keys if k)


TABLE_KIND = {"sensor_table": "sensor_resistance", "setpoint": "setpoints", "parameter": "parameters", "spec": "specs",
              "fault_code": "fault_list"}


# ---------------------------------------------------------------- build one overlay
def base_template(base_id):
    p2 = os.path.join(ROOT, "checklists", f"{base_id}.json")
    return json.load(open(p2 if os.path.exists(p2) else os.path.join(P1, "checklists", f"{base_id}.json")))


def coverage_records(cfg, base):
    recs = []
    for make, lst in brand_records().items():
        if make not in cfg["research"]:
            continue
        for fn, b in lst:
            if fn == "O1-open-items.json" or base not in b.get("base_templates", []):
                continue
            recs.append((fn, b))
    return recs


def build_overlay(cfg, base_id, items, items_by_ref):
    base = base_template(base_id)
    slug, make = cfg["slug"], cfg["make"]
    oid = f"{base_id}--{slug}"
    keys = (cfg.get("match") or {}).get("model", ["model"])
    mine = [it for it in items if it["_make"] in cfg["research"] and it["base_template"] == base_id and it["_file"] != "O1-open-items.json"]
    ov = {"format": "fieldapp.template", "schema_version": "1.1.0", "template_kind": "overlay",
          "id": oid, "version": "1.0.0", "title": f"{make} add-on: {base['title']}",
          "extends": f"{base_id}@{base['version']}", "equipment_types": base["equipment_types"],
          "units_system": base.get("units_system", "IP"),
          "manufacturer": {"make": make, "models": ["*"]},
          "asset_fields": [], "modes": [], "sections": [], "fields": [], "rules": [],
          "fault_codes": [], "data_tables": [], "known_issues": [], "manufacturer_notes": [], "target_overrides": [],
          "references": []}
    if cfg["aliases"]:
        ov["manufacturer"]["aliases"] = cfg["aliases"]
    if cfg.get("match"):
        ov["manufacturer"]["match_asset"] = cfg["match"]
    ctls = []
    for it in mine:
        c = (it.get("controller") or "").strip()
        if c and c not in ctls:
            ctls.append(c)
    if ctls:
        ov["manufacturer"]["controllers"] = ctls
    refs = []
    checks_fields, maint_fields = [], []
    by_kind = collections.Counter()
    for it in mine:
        globs, texts = scope_of(it)
        at = applies_text(it, texts)
        ref = it["_ref"]
        refs.append(ref)
        k = it["kind"]
        common_scope = {}
        if globs:
            common_scope["models"] = globs
        if at:
            common_scope["applies_to_text"] = at
        if it.get("table") and not (k == "fault_code" and it.get("code")):
            dt = {"id": eid(slug, it["id"]), "title": it["title"], "kind": TABLE_KIND.get(k, "other")}
            if it.get("controller"):
                dt["controller"] = it["controller"]
            dt.update(common_scope)
            dt.update(clean_table(it["table"]))
            dt.update({"page": it.get("page") or "", "refs": [ref], "status": it["_status"]})
            v = it.get("value") or it.get("meaning")
            n = notes_text(it, [f"Value as printed: {v}." if v else ""])
            if n:
                dt["notes"] = n
            ov["data_tables"].append(dt)
            by_kind["data_table"] += 1
            continue
        if k == "fault_code":
            fc = {"id": eid(slug, it["id"]), "code": it["code"], "match": code_keys(it["code"]), "title": it["title"]}
            if it.get("meaning"):
                fc["meaning"] = it["meaning"]
            elif it.get("value"):
                fc["meaning"] = str(it["value"])
            if it.get("checks"):
                fc["checks"] = it["checks"]
            if it.get("controller"):
                fc["controller"] = it["controller"]
            fc.update(common_scope)
            if it.get("table"):
                fc["table"] = clean_table(it["table"])
            fc.update({"page": it.get("page") or "", "refs": [ref], "status": it["_status"]})
            n = notes_text(it)
            if n:
                fc["notes"] = n
            ov["fault_codes"].append(fc)
            by_kind["fault_code"] += 1
        elif k == "known_issue":
            sn = (it.get("scope_note") or "").strip()
            if not re.search(r"\bnot\b", sn, re.I):
                sn = (sn + " " if sn else "") + f"Known on the models listed in the source; not documented for other {make} models in the documents read."
            ap = {"make": make, "scope_note": sn}
            if globs:
                ap["models"] = globs
            if it.get("controller"):
                ap["controllers"] = [it["controller"]]
            text = item_value_text(it)
            n = notes_text(it, ["Models as printed: " + "; ".join(texts) + "." if texts else ""])
            ki = {"id": eid(slug, it["id"]), "title": it["title"], "applies_to": ap,
                  "text": (text + (" " + n if n else "")).strip(), "refs": [ref], "status": it["_status"]}
            if it.get("checks"):
                ki["checks"] = it["checks"]
            if it.get("page"):
                ki["page"] = it["page"]
            ov["known_issues"].append(ki)
            by_kind["known_issue"] += 1
        elif k in ("special_check", "maintenance"):
            f = {"id": fid(slug, it["id"]), "label": it["title"], "type": "passfail", "source_refs": [ref],
                 "tags": ["manufacturer", slug]}
            help_bits = []
            if it.get("value"):
                help_bits.append(f"Value: {it['value']}.")
            if it.get("checks"):
                help_bits.append("Steps: " + " ".join(f"{i + 1}) {s.rstrip('.')}." for i, s in enumerate(it["checks"])))
            if it.get("controller"):
                help_bits.append(f"Controller: {it['controller']}.")
            if at:
                help_bits.append(f"Applies to: {at}")
            if it.get("page"):
                help_bits.append(f"Source: {it['page']}.")
            f["help"] = " ".join(help_bits)
            f["target"] = {"kind": "info", "text": str(it.get("value") or it["title"]), "status": it["_status"], "refs": [ref]}
            if globs:
                f["show_if"] = model_show_if(globs, keys)
            (checks_fields if k == "special_check" else maint_fields).append(f)
            by_kind[k] += 1
        else:
            mn = {"make": make, "id": eid(slug, it["id"]), "kind": k if k in ("setpoint", "spec", "maintenance", "parameter", "special_check", "note") else "note",
                  "title": it["title"]}
            v = it.get("value")
            if v not in (None, ""):
                mn["value"] = str(v)
            if it.get("code"):
                mn["title"] = f"{it['title']} (parameter {it['code']})" if k == "parameter" else mn["title"]
            if globs:
                mn["models"] = globs
            if it.get("controller"):
                mn["controller"] = it["controller"]
            if at:
                mn["applies_to_text"] = at
            if it.get("checks"):
                mn["checks"] = it["checks"]
            if it.get("page"):
                mn["page"] = it["page"]
            n = notes_text(it)
            mn["text"] = (str(v) if v not in (None, "") else it["title"]) + (" " + n if n else "")
            mn["refs"] = [ref]
            mn["status"] = it["_status"]
            ov["manufacturer_notes"].append(mn)
            by_kind[k] += 1
    if checks_fields:
        ov["sections"].append({"id": f"{slug.replace('-', '_')}_mfg_checks", "title": f"{make}: manufacturer checks",
                               "description": f"Checks from {make} documents. Each shows only for the models its source covers (or when the model is not entered).",
                               "modes": ["troubleshooting", "comprehensive"], "fields": [f["id"] for f in checks_fields]})
    if maint_fields:
        ov["sections"].append({"id": f"{slug.replace('-', '_')}_mfg_maint", "title": f"{make}: manufacturer maintenance",
                               "description": f"Maintenance items from {make} documents.",
                               "modes": ["comprehensive"], "fields": [f["id"] for f in maint_fields]})
    ov["fields"] = checks_fields + maint_fields
    # asset fields the overlay reads
    akeys = {a["key"] for a in base.get("asset_fields", [])}
    for a in (cfg.get("extra_asset") or []) + ([CONTROLLER_ASSET] if ctls else []):
        if a["key"] not in akeys:
            ov["asset_fields"].append(a)
    # overrides
    for field, targets in overrides_for(oid, items_by_ref):
        ov["target_overrides"].append({"field": field, "targets": targets})
        for tg in targets:
            for r in tg.get("refs", []):
                refs.append(r)
            for ex in tg.get("examples", []):
                if ex.get("ref"):
                    refs.append(ex["ref"])
    seen = set()
    ov["references"] = [r for r in refs if not (r in seen or seen.add(r))]
    # coverage
    recs = coverage_records(cfg, base_id)
    stat = collections.Counter(it["_status"] for it in mine)
    docs, dseen = [], set()
    for it in mine:
        for s in it["_sources"]:
            key = (s.get("title"), s.get("url"))
            if key in dseen:
                continue
            dseen.add(key)
            docs.append({k: s[k] for k in ("title", "doc_number", "revision", "date", "publisher", "url", "hosted_by") if s.get(k)})
    cov = {"items_by_status": {s: stat[s] for s in STATUS_ORDER if stat[s]}, "documents_read": docs,
           "sourced": [], "unverified": [], "missing": [], "blocked": []}
    if mine:
        parts = [f"{by_kind[k]} {lbl}" for k, lbl in [("fault_code", "fault / alarm codes"), ("data_table", "tables"),
                                                       ("known_issue", "known issues"), ("special_check", "manufacturer checks"),
                                                       ("maintenance", "maintenance items")] if by_kind[k]]
        nn = sum(v for k, v in by_kind.items() if k not in ("fault_code", "data_table", "known_issue", "special_check", "maintenance"))
        if nn:
            parts.append(f"{nn} setpoints, specs, parameters and notes")
        cov["sourced"].append(f"This overlay: {len(mine)} items from {len(docs)} document(s): " + ", ".join(parts) + ".")
    else:
        cov["missing"].append(f"No {make} document covering this equipment type was read in phase 2, so this overlay has no {make} values. Use the {make} manual.")
    for fn, b in recs:
        c = b.get("coverage") or {}
        tag = "Heat pump airflow research: " if fn == "O2-open-items.json" else f"All {make} research ({', '.join(b.get('base_templates', []))}): "
        for k in ("sourced", "unverified", "missing", "blocked"):
            v = (c.get(k) or "").strip()
            if v and v.lower() not in ("none", "none included", "nothing", "nothing.", "none.", "nothing new", "nothing (no values captured)"):
                cov[k].append(tag + v)
    ov["coverage"] = {k: v for k, v in cov.items() if v not in ([], {})}
    # scope note and text
    fams = []
    for fn, b in recs:
        for m in b.get("model_families", []):
            if m["name"] not in fams:
                fams.append(m["name"])
    sc = (f"Families the research looked at for {make}: " + "; ".join(fams) + ". " if fams else "") + \
         "Each entry carries its own model scope; an entry applies only to the models its source covers."
    if cfg.get("related"):
        sc += " " + cfg["related"]
    ov["manufacturer"]["scope_note"] = sc
    if mine:
        ov["description"] = (f"{make} add-on for {base['title']}: {len(mine)} entries read in {make} documents "
                             f"({', '.join(f'{v} {k}' for k, v in sorted(stat.items(), key=lambda x: STATUS_ORDER.index(x[0])))}). "
                             "Known issues apply only to the models named in their scope.")
    else:
        ov["description"] = f"{make} add-on for {base['title']}: no {make} document for this equipment was read; this overlay only says so."
    ov["status_note"] = ("Entry statuses: " + (", ".join(f"{k} {v}" for k, v in ov["coverage"].get("items_by_status", {}).items()) or "none") +
                         ". 'verified' = read in the manufacturer's own document; 'secondary' = single read, distributor copy or inferred scope; "
                         "'unverified' / 'conflicting' are never flagged above watch.")
    # drop empty optional lists
    for k in ("fault_codes", "data_tables", "known_issues", "manufacturer_notes", "target_overrides", "asset_fields", "rules"):
        if not ov[k]:
            del ov[k]
    return ov, mine


# ---------------------------------------------------------------- checks
def check_overlay(ov):
    errs = []
    V = jsonschema.Draft202012Validator(SCHEMA)
    for e in V.iter_errors(ov):
        errs.append(f"schema: {e.message[:200]} at {list(e.absolute_path)}")
    for r in ov.get("references", []):
        if r not in REFS:
            errs.append(f"reference {r} missing from references.json")
    used = set()
    for k in ("fault_codes", "data_tables", "known_issues", "manufacturer_notes"):
        for e in ov.get(k, []):
            for r in e.get("refs", []):
                used.add(r)
    for f in ov.get("fields", []):
        used |= set(f.get("source_refs", []))
    for r in used - set(ov.get("references", [])):
        errs.append(f"ref {r} used but not listed")
    ids = [e["id"] for k in ("fault_codes", "data_tables", "known_issues", "manufacturer_notes") for e in ov.get(k, [])]
    dup = [i for i, n in collections.Counter(ids).items() if n > 1]
    if dup:
        errs.append(f"duplicate entry ids {dup}")
    base = base_template(ov["extends"].split("@")[0])
    bf = {f["id"] for f in base["fields"]}
    for f in ov.get("fields", []):
        if f["id"] in bf:
            errs.append(f"field {f['id']} collides with a base field")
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
    errs += ["merged: " + e for e in bt.check_template(merged)]
    # every overlay field in exactly one section
    secf = [x for s in ov.get("sections", []) for x in s["fields"]]
    if sorted(secf) != sorted(f["id"] for f in ov.get("fields", [])):
        errs.append("fields and sections do not match")
    return errs


# ---------------------------------------------------------------- markdown
def md_esc(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


def scope_md(e):
    s = []
    if e.get("models"):
        s.append("models " + ", ".join(e["models"]))
    if e.get("applies_to_text"):
        s.append(e["applies_to_text"])
    return "; ".join(s) or "all models of the make"


def to_md(ov):
    m = ov["manufacturer"]
    L = [f"# {ov['title']}", "", f"Overlay `{ov['id']}` v{ov['version']}, extends `{ov['extends']}`. Generated from tools/research by tools/build_overlays.py.", "",
         ov["description"], "",
         f"**Matches make:** {m['make']}" + (f" (also: {', '.join(m['aliases'])})" if m.get("aliases") else "") + ".",
         ""]
    if m.get("match_asset"):
        L += [f"**Asset keys read:** make from {' then '.join(m['match_asset']['make'])}; model from {' then '.join(m['match_asset']['model'])}.", ""]
    if m.get("controllers"):
        L += ["**Controllers with entries:** " + "; ".join(m["controllers"]) + ".", ""]
    L += [f"**Scope:** {m['scope_note']}", "", "## Coverage", ""]
    cov = ov.get("coverage", {})
    for k in ("sourced", "unverified", "missing", "blocked"):
        for v in cov.get(k, []):
            L.append(f"- **{k}:** {v}")
    if cov.get("documents_read"):
        L += ["", "Documents read:"]
        for d in cov["documents_read"]:
            L.append("- " + ", ".join(str(d[x]) for x in ("title", "doc_number", "revision", "date", "hosted_by") if d.get(x)) +
                     (f" <{d['url']}>" if d.get("url") else ""))
    L.append("")
    if ov.get("known_issues"):
        L += ["## Known issues (only on the models named)", ""]
        for k in ov["known_issues"]:
            L += [f"### {k['title']}", "", f"- **Applies to:** {k['applies_to'].get('scope_note', '')}" +
                  (f" Models: {', '.join(k['applies_to']['models'])}." if k["applies_to"].get("models") else ""),
                  f"- **What:** {k['text']}"]
            if k.get("checks"):
                L.append("- **Checks:** " + " ".join(f"{i + 1}) {c}" for i, c in enumerate(k["checks"])))
            L += [f"- **Status:** {k['status']}. **Source:** {', '.join(k['refs'])}" + (f", {k['page']}" if k.get("page") else ""), ""]
    if ov.get("target_overrides"):
        L += ["## Targets this overlay puts in front of the base targets", ""]
        for o in ov["target_overrides"]:
            for t in o["targets"]:
                rng = (f"{t.get('min', '')}-{t.get('max', '')}" if t["kind"] == "range" else f"max {t['max']}" if t["kind"] == "max" else t["kind"])
                L.append(f"- `{o['field']}` when {json.dumps(t['when'])}: **{rng}** {t.get('unit', '')}. {t['text']} ({t['status']}; {', '.join(t['refs'])})")
        L.append("")
    if ov.get("fault_codes"):
        L += ["## Fault, alarm and flash codes", "", "| Code | Title / meaning | Checks | Controller | Scope | Status | Source |", "|---|---|---|---|---|---|---|"]
        for f in ov["fault_codes"]:
            mean = f["title"] + (f": {f['meaning']}" if f.get("meaning") and f["meaning"] != f["title"] else "")
            L.append(f"| {md_esc(f['code'])} | {md_esc(mean)} | {md_esc(' / '.join(f.get('checks', [])))} | {md_esc(f.get('controller', ''))} | "
                     f"{md_esc(scope_md(f))} | {f['status']} | {f['refs'][0]}, {md_esc(f.get('page', ''))} |")
            if f.get("table"):
                L.append(f"| | table: {md_esc('; '.join(' / '.join(str(c) for c in r) for r in f['table']['rows'][:30]))} | | | | | |")
        L.append("")
    if ov.get("data_tables"):
        L += ["## Tables", ""]
        for d in ov["data_tables"]:
            L += [f"### {d['title']}", "", f"Kind {d['kind']}. Scope: {scope_md(d)}. Status {d['status']}. Source {d['refs'][0]}, {d.get('page', '')}.", ""]
            L.append("| " + " | ".join(md_esc(c) for c in d["columns"]) + " |")
            L.append("|" + "---|" * len(d["columns"]))
            for r in d["rows"]:
                L.append("| " + " | ".join(md_esc(c) for c in r) + " |")
            if d.get("notes"):
                L += ["", d["notes"]]
            L.append("")
    if ov.get("manufacturer_notes"):
        L += ["## Setpoints, specs, parameters and notes", "", "| Kind | Item | Value | Scope | Status | Source |", "|---|---|---|---|---|---|"]
        for n in ov["manufacturer_notes"]:
            L.append(f"| {n['kind']} | {md_esc(n['title'])} | {md_esc(n.get('value', ''))} | {md_esc(scope_md(n))} | {n['status']} | {n['refs'][0]}, {md_esc(n.get('page', ''))} |")
        L.append("")
    if ov.get("fields"):
        L += ["## Checklist items added", ""]
        for s in ov["sections"]:
            L += [f"### {s['title']} (modes: {', '.join(s['modes'])})", ""]
            fm = {f["id"]: f for f in ov["fields"]}
            for x in s["fields"]:
                f = fm[x]
                L.append(f"- [ ] **{f['label']}** ({f['target']['status']}; {', '.join(f['source_refs'])}). {f.get('help', '')}")
            L.append("")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- main
def main():
    items = prepare_items()
    items_by_ref = {it["_ref"]: it for it in items}
    os.makedirs(OUT, exist_ok=True)
    index, bad, coverage, used_refs = [], 0, [], collections.Counter()
    for cfg in CONFIG:
        for base_id in cfg["bases"]:
            ov, mine = build_overlay(cfg, base_id, items, items_by_ref)
            for it in mine:
                used_refs[it["_ref"]] += 1
            errs = check_overlay(ov)
            if errs:
                bad += 1
                print("ERRORS", ov["id"])
                for e in errs[:12]:
                    print("   ", e)
            with open(os.path.join(OUT, ov["id"] + ".json"), "w") as f:
                json.dump(ov, f, indent=1)
                f.write("\n")
            with open(os.path.join(OUT, ov["id"] + ".md"), "w") as f:
                f.write(to_md(ov))
            cnt = {k: len(ov.get(k, [])) for k in ("fault_codes", "data_tables", "known_issues", "manufacturer_notes", "fields", "target_overrides")}
            index.append({"id": ov["id"], "version": ov["version"], "base": base_id, "extends": ov["extends"], "make": cfg["make"],
                          "aliases": cfg["aliases"], "file": ov["id"] + ".json", "readable": ov["id"] + ".md",
                          "items": len(mine), "counts": cnt, "items_by_status": ov["coverage"].get("items_by_status", {}),
                          "stub": not mine})
            coverage.append({"overlay": ov["id"], "make": cfg["make"], "base": base_id, "items": len(mine),
                             "items_by_status": ov["coverage"].get("items_by_status", {}), "counts": cnt,
                             "documents": len(ov["coverage"].get("documents_read", [])),
                             "coverage": {k: ov["coverage"].get(k, []) for k in ("sourced", "unverified", "missing", "blocked")}})
    json.dump({"format": "fieldapp.overlay_index", "schema_version": "1.1.0",
               "note": "Manufacturer overlays. An overlay applies automatically when the asset make (or an alias) matches and its base id and major version match; "
                       "it is offered when only the controller matches; the tech can add any compatible overlay by hand. See APP-SPEC-phase2.md.",
               "overlays": index}, open(os.path.join(OUT, "index.json"), "w"), indent=1)
    # research items not placed in any overlay (expected: open-item and general items, which went into the bases)
    left = [it for it in items if it["_ref"] not in used_refs]
    left_by = collections.Counter((it["_file"], it["_make"]) for it in left)
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    json.dump({"overlays": coverage, "not_in_overlays": {f"{a} | {b}": n for (a, b), n in sorted(left_by.items())}},
              open(os.path.join(ROOT, "build", "coverage.json"), "w"), indent=1)
    dupe = [r for r, n in used_refs.items() if n > 1]
    print(f"{len(index)} overlays, {sum(1 for i in index if i['stub'])} stubs, {sum(i['items'] for i in index)} items placed, errors in {bad}")
    print("items placed twice:", dupe[:10])
    print("not in overlays:", dict(left_by))
    sys.exit(1 if bad or dupe else 0)


if __name__ == "__main__":
    main()
