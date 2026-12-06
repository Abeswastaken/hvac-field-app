#!/usr/bin/env python3
"""Reference implementation of the phase 3 additions (APP-SPEC-phase3.md): templates with components.

Builds on the phase 2 implementation (../field-app-phase2/tools/overlay_impl.py), which builds on phase 1
(../field-app-handoff/tools/reference_impl.py). Both stay the reference for what they defined. This file adds:

  - asset migration from an older major version (asset_key_migrations) and mirroring the primary unit's
    make / model / serial into the asset's core columns
  - per-instance asset arrays: inside an instance of the key's own repeat group a key resolves to that instance's
    element; outside, a condition is true when any instance makes it true (empty: every instance empty)
  - overlay selection with component keys, array keys, match_asset.controller and applies_when
  - item scope with scope_keys and array keys; known-issue matching with applies_to.component
  - fail notes on pass / fail items and the report line; the per-component report header
  - section visibility (show_if incl. 'Units worked on this visit')

  python3 tools/component_impl.py            # run tests/golden-cases-phase3.json and the phase 2 cases on phase 3 files
  python3 tools/component_impl.py --write    # regenerate tests/golden-cases-phase3.json (review the diff by hand)

Python 3.9+, standard library only.
"""
import copy
import json
import re
import os
import sys

sys.dont_write_bytecode = True  # keep the phase 1 and 2 folders free of __pycache__
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P2 = os.path.join(os.path.dirname(ROOT), "field-app-phase2")
P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
sys.path.insert(0, os.path.join(P2, "tools"))
import overlay_impl as oi  # noqa: E402  phase 2 engine
r1 = oi.r1                 # phase 1 engine

GOLDEN = os.path.join(ROOT, "tests", "golden-cases-phase3.json")
GOLDEN_P2 = os.path.join(P2, "tests", "golden-cases-phase2.json")


def filled(v):
    if isinstance(v, list):
        return any(x not in (None, "") for x in v)
    return v not in (None, "")


def values_of(asset, keys):
    """First filled key -> its non-empty values as a list (a scalar gives one value). [] when none is filled."""
    for k in keys:
        v = asset.get(k)
        if filled(v):
            return [x for x in v if x not in (None, "")] if isinstance(v, list) else [v]
    return []


def asset_defs(template):
    return {a["key"]: a for a in template.get("asset_fields", [])}


# ---------------------------------------------------------------- migration
def migrate_asset(template, asset, from_major=1):
    """Asset saved under an older major version -> (asset with this version's keys, [keys set by inference]).
    Keys with no entry are kept as they are. A value for a per-instance key becomes a one-element list."""
    out = copy.deepcopy(asset)
    inferred = []
    defs = asset_defs(template)
    for m in template.get("asset_key_migrations", []):
        if m["from_major"] != from_major:
            continue
        for e in m["map"]:
            if e["from"] not in out:
                continue
            v = out.pop(e["from"])
            if not filled(v):
                continue
            vals = e.get("values") or {}
            v = [vals.get(x, x) for x in v] if isinstance(v, list) else vals.get(v, v)
            if defs.get(e["to"], {}).get("per_instance_of") and not isinstance(v, list):
                v = [v]
            out[e["to"]] = v
            if e.get("inferred"):
                inferred.append(e["to"])
    return mirror_primary(template, out), inferred


def mirror_primary(template, asset):
    """Core make / model / serial follow the primary component's identity keys (site lists, search, OCR)."""
    prim = [c for c in template.get("components", []) if c.get("primary")]
    if not prim:
        return asset
    r = prim[0]["role"]
    for k in ("make", "model", "serial"):
        v = asset.get(f"{r}.{k}")
        if filled(v):
            asset[k] = v
    return asset


# ---------------------------------------------------------------- check with components
NEGATIVE_OPS = ("ne", "not_in", "not_glob")


class Check3(oi.Check2):
    """Phase 2 Check plus per-instance asset arrays and fail notes."""

    def __init__(self, template, asset, settings, values):
        super().__init__(template, asset, settings, values)
        self.akey_group = {a["key"]: a["per_instance_of"] for a in template.get("asset_fields", []) if a.get("per_instance_of")}
        self._grp = None   # repeat group of the field / rule being worked on

    def _asset_key(self, ref):
        if isinstance(ref, str) and ref.startswith("asset:") and "|" not in ref:
            return ref[6:]
        return None

    def _in_context(self, key, inst):
        return inst is not None and self._grp is not None and self.akey_group.get(key) == self._grp

    def get(self, ref, inst=None):
        k = self._asset_key(ref)
        if k is not None:
            v = self.asset.get(k)
            if isinstance(v, list):
                if self._in_context(k, inst):
                    return v[inst - 1] if 0 < inst <= len(v) else None
                return v[0] if len(v) == 1 else None   # outside its group: only a single instance is unambiguous
            return v
        return super().get(ref, inst)

    def cond(self, c, inst=None):
        if "field" in c and "op" in c:
            k = self._asset_key(c["field"])
            v = self.asset.get(k) if k else None
            if isinstance(v, list) and not self._in_context(k, inst):
                vals = [x for x in v if x not in (None, "")]
                if c["op"] == "empty":
                    return not vals
                if c["op"] == "not_empty":
                    return bool(vals)
                if not vals:
                    return False   # no instance entered: a value test cannot hold
                hits = []
                saved = self.asset
                try:
                    for x in vals:
                        self.asset = dict(saved)
                        self.asset[k] = x
                        hits.append(super().cond(c, inst))
                finally:
                    self.asset = saved
                return all(hits) if c["op"] in NEGATIVE_OPS else any(hits)
        return super().cond(c, inst)

    def evaluate(self, fid, inst=None):
        prev, self._grp = self._grp, self.repeat_of.get(fid)
        try:
            return super().evaluate(fid, inst)
        finally:
            self._grp = prev

    def run_computes(self):
        """Phase 1 fixed point, with the field's repeat group as context for asset arrays; table_lookup_2d as phase 2."""
        tables = {d["id"]: d for d in self.t.get("data_tables", [])}

        def tl(tref, r, c):
            v = oi.table_lookup_2d(tables[tref[6:]], r, c)
            if v is None:
                raise ValueError("outside grid or blank")
            return v
        compute = dict(r1.COMPUTE)
        compute["table_lookup_2d"] = tl
        for _ in range(10):
            changed = False
            for f in self.t["fields"]:
                c = f.get("compute")
                if not c:
                    continue
                grp = self.repeat_of.get(f["id"])
                insts = self.instances(grp) if grp else [None]
                for inst in insts:
                    self._grp = grp
                    try:
                        args = [self.get(a, inst) for a in c["args"]]
                    finally:
                        self._grp = None
                    if any(a is None for a in args):
                        v = None
                    else:
                        try:
                            v = compute[c["fn"]](*args)
                        except (TypeError, ValueError, ZeroDivisionError, KeyError):
                            v = None
                    k = self.key(f["id"], inst if inst is not None else 1)
                    if v is not None and self.values.get(k) != v:
                        self.values[k] = v
                        changed = True
            changed |= self.run_auto_from()
            if not changed:
                return

    def instances(self, group):
        n = set(super().instances(group))
        for s in self.t["sections"]:   # a repeat counted from the asset shows that many instances
            rep = s.get("repeat") or {}
            if rep.get("group", s["id"]) == group and rep.get("count_from_asset"):
                cnt = self.asset.get(rep["count_from_asset"])
                if isinstance(cnt, int) and cnt > 0:
                    n |= set(range(1, cnt + 1))
        return sorted(n) or [1]

    def matched_rules(self):
        out = []
        for r in self.t.get("rules", []):
            groups = self._rule_insts(r["when"], set())
            grp = next(iter(groups)) if len(groups) == 1 else None
            insts = self.instances(grp) if grp else [None]
            for inst in insts:
                self._grp = grp
                try:
                    if self.cond(r["when"], inst):
                        out.append((r, inst))
                finally:
                    self._grp = None
        return out

    # -- sections ---------------------------------------------------------
    def visible_sections(self, mode):
        out = []
        for s in self.t["sections"]:
            if mode not in s["modes"]:
                continue
            if s.get("show_if") and not self.cond(s["show_if"]):
                continue
            out.append(s["id"])
        return out

    # -- fail notes and report lines ----------------------------------------
    def note_key(self, fid, inst=None):
        return f"{fid}[{inst or 1}]__note" if fid in self.repeat_of else f"{fid}__note"

    def report_line(self, fid, inst=None):
        f = self.fields[fid]
        v = self.get(fid, inst)
        if f["type"] == "passfail":
            if v is None:
                return f"{f['label']}: not checked"
            word = {"pass": "PASS", "fail": "FAIL", "na": "N/A"}.get(v, str(v))
            note = self.values.get(self.note_key(fid, inst))
            if v == "fail" and f.get("fail_note", True) and note not in (None, "") and str(note).strip():
                return f"{f['label']}: FAIL ({str(note).strip()})"
            return f"{f['label']}: {word}"
        return f"{f['label']}: {'' if v is None else v}{(' ' + f['unit']) if f.get('unit') and v is not None else ''}"


def report_header(template, asset):
    """First line: tag · equipment type · refrigerant. Then one line per unit with any identity entered."""
    head = [x for x in (asset.get("tag"), asset.get("equipment_type"), asset.get("refrigerant")) if filled(x)]
    lines = [" · ".join(str(x) for x in head)]
    defs = {a["key"]: a for a in template.get("asset_fields", [])}

    def type_label(role, v):
        for ch in (defs.get(f"{role}.type") or {}).get("choices", []) or []:
            if ch.get("value") == v:
                return re.sub(r"\s*\(.*\)$", "", ch.get("label", v)) or v   # short form: 'Air handler', 'Gas furnace'
        return v
    for c in template.get("components", []):
        r = c["role"]
        keys = ["tag", "type", "make", "model", "serial"]
        vals = {k: asset.get(f"{r}.{k}") for k in keys}
        n = max([len(v) for v in vals.values() if isinstance(v, list)] or [1])
        for i in range(n):
            pick = {k: (v[i] if isinstance(v, list) and i < len(v) else (None if isinstance(v, list) else v)) for k, v in vals.items()}
            if not any(filled(pick[k]) for k in ("tag", "make", "model", "serial")):
                continue
            label = c["label"] + (f" {i + 1}" if c.get("repeat") else "")
            mm = " ".join(str(pick[k]) for k in ("make", "model") if filled(pick[k]))
            parts = [str(pick["tag"]) if filled(pick["tag"]) else None, str(type_label(r, pick["type"])) if filled(pick["type"]) else None,
                     mm or None, f"s/n {pick['serial']}" if filled(pick["serial"]) else None]
            lines.append(f"{label}: " + " · ".join(p for p in parts if p))
    return lines


# ---------------------------------------------------------------- overlays
def overlay_keys(ov, which):
    m = ov.get("manufacturer") or {}
    ma = m.get("match_asset") or {}
    if ma.get(which):
        return ma[which]
    if m.get("component"):
        return [f"{m['component']}.{which}"]
    return [which]


def overlay_status3(ov, base, asset):
    """-> 'apply' | 'offer' | None. Phase 2 rules, plus component keys, array keys (any instance), controller keys and applies_when."""
    if not oi.version_compatible(ov["extends"], base["id"], base["version"]):
        return None
    m = ov["manufacturer"]
    if m.get("applies_when") and not Check3(base, asset, {}, {}).cond(m["applies_when"]):
        return None
    names = {oi.norm_make(m["make"])} | {oi.norm_make(a) for a in m.get("aliases", [])}
    makes = values_of(asset, overlay_keys(ov, "make"))
    if any(oi.norm_make(x) in names for x in makes):
        models = values_of(asset, overlay_keys(ov, "model"))
        if not models or any(oi.model_list_match(m.get("models") or ["*"], x) for x in models):
            return "apply"
        return None
    ctls = values_of(asset, overlay_keys(ov, "controller"))
    if any(oi._ctl_match(c, x) for c in m.get("controllers", []) for x in ctls):
        return "offer"
    return None


def item_scope3(entry, ov, asset):
    """'in' | 'model_not_entered' | 'out'. Keys: the entry's scope_keys, else the overlay's model keys; any instance matching is 'in'."""
    models = entry.get("models") or (entry.get("applies_to") or {}).get("models") or []
    if not models:
        return "in"
    vals = values_of(asset, entry.get("scope_keys") or overlay_keys(ov or {}, "model"))
    if not vals:
        return "model_not_entered"
    return "in" if any(oi.model_list_match(models, v) for v in vals) else "out"


def known_issue_status(template, ki, asset, ov=None):
    """'show' | 'not_entered' | 'hide' for one known issue.
    condition first; in an overlay the overlay match settled the make, so only item scope applies; in a base the make is
    compared with '<component>.make' (unless scope_keys are given) and models with scope_keys or '<component>.model'."""
    at = ki.get("applies_to") or {}
    if at.get("condition") and not Check3(template, asset, {}, {}).cond(at["condition"]):
        return "hide"
    if ov is not None:
        s = item_scope3(ki, ov, asset)
        return {"in": "show", "model_not_entered": "not_entered", "out": "hide"}[s]
    comp = at.get("component")
    pending = False
    if at.get("make") and not ki.get("scope_keys"):
        mk = values_of(asset, [f"{comp}.make"] if comp else ["make"])
        if not mk:
            pending = True
        elif not any(oi.norm_make(x) == oi.norm_make(at["make"]) for x in mk):
            return "hide"
    if at.get("models"):
        vals = values_of(asset, ki.get("scope_keys") or ([f"{comp}.model"] if comp else ["model"]))
        if not vals:
            return "not_entered"
        if not any(oi.model_list_match(at["models"], v) for v in vals):
            return "hide"
    return "not_entered" if pending else "show"


def fault_lookup3(template, query, overlay_of=None, asset=None):
    """Phase 2 fault lookup with item_scope3."""
    q = oi.norm_code(query)
    if not q:
        return []
    asset = asset or {}
    out = []

    def scope(e):
        return item_scope3(e, (overlay_of or {}).get(e["id"]) or {}, asset)
    for e in template.get("fault_codes", []):
        keys = {oi.norm_code(e["code"])} | {oi.norm_code(k) for k in e.get("match", [])}
        if q in keys:
            out.append(("code", e["id"], e["code"], scope(e)))
    if out:
        return out
    for d in template.get("data_tables", []):
        if d["kind"] != "fault_list" or "rows" not in d:
            continue
        for row in d["rows"]:
            if row and oi.norm_code(row[0]) == q:
                out.append(("table_row", d["id"], str(row[0]), scope(d)))
    if out or len(q) < 2:
        return out
    for e in template.get("fault_codes", []):
        if q in oi.norm_code(e["code"]) or q in oi.norm_code(e["title"]):
            out.append(("text", e["id"], e["code"], scope(e)))
    return out


# ---------------------------------------------------------------- files
def load(p):
    return json.load(open(p))


def base_path(tid):
    for d in (ROOT, P2, P1):
        p = os.path.join(d, "checklists", f"{tid}.json")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(tid)


def overlay_path(oid):
    if oid.startswith("p2:"):
        return os.path.join(P2, "overlays", oid[3:] + ".json")
    p = os.path.join(ROOT, "overlays", f"{oid}.json")
    return p if os.path.exists(p) else os.path.join(P2, "overlays", f"{oid}.json")


def merged(base_id, overlay_ids):
    base = load(base_path(base_id))
    ovs = [load(overlay_path(o)) for o in overlay_ids]
    t, log = oi.merge(base, ovs)
    owner = {}
    for ov in ovs:
        for k in ("fault_codes", "data_tables", "known_issues", "manufacturer_notes"):
            for e in ov.get(k, []):
                owner[e["id"]] = ov
    return t, log, owner


def r3(v):
    return round(v, 3) if isinstance(v, float) else v


# ---------------------------------------------------------------- golden cases
def run_case(c):
    k = c["kind"]
    if k == "migrate":
        t = load(base_path(c["base"]))
        a, inf = migrate_asset(t, c["asset"], c.get("from_major", 1))
        return {"asset": dict(sorted(a.items())), "inferred": inf}
    if k == "overlay_status":
        return overlay_status3(load(overlay_path(c["overlay"])), load(base_path(c["base"])), c["asset"])
    if k == "item_scope":
        ov = load(overlay_path(c["overlay"]))
        e = [x for kk in ("fault_codes", "data_tables", "manufacturer_notes", "known_issues") for x in ov.get(kk, []) if x["id"] == c["entry"]][0]
        return item_scope3(e, ov, c["asset"])
    if k == "known_issue":
        t, _, owner = merged(c["base"], c.get("overlays", []))
        ki = [x for x in t["known_issues"] if x["id"] == c["issue"]][0]
        return known_issue_status(t, ki, c["asset"], owner.get(ki["id"]))
    if k == "evaluate":
        t, _, _ = merged(c["base"], c.get("overlays", []))
        ch = Check3(t, c["asset"], c.get("settings", {}), c["values"])
        ch.run_computes()
        sev, pos, _, tg = ch.evaluate(c["field"], c.get("inst"))
        out = {"severity": sev, "position": pos, "target_kind": tg["kind"] if tg else None, "target_status": tg["status"] if tg else None}
        if c.get("report_value"):
            out["value"] = r3(ch.get(c["report_value"], c.get("inst")))
        return out
    if k == "computed":
        t, _, _ = merged(c["base"], c.get("overlays", []))
        ch = Check3(t, c["asset"], c.get("settings", {}), c["values"])
        ch.run_computes()
        return {x: r3(ch.values.get(x)) for x in c["keys"]}
    if k == "visible":
        t, _, _ = merged(c["base"], c.get("overlays", []))
        ch = Check3(t, c["asset"], {}, c.get("values", {}))
        vis = ch.visible_sections(c["mode"])
        return [s for s in vis if s in c["watch"]] if c.get("watch") else vis
    if k == "fields_visible":
        t, _, _ = merged(c["base"], c.get("overlays", []))
        ch = Check3(t, c["asset"], {}, c.get("values", {}))
        return [x for x in c["watch"] if not ch.fields[x].get("show_if") or ch.cond(ch.fields[x]["show_if"], c.get("inst"))]
    if k == "rules":
        t, _, _ = merged(c["base"], c.get("overlays", []))
        ch = Check3(t, c["asset"], c.get("settings", {}), c["values"])
        ch.run_computes()
        return sorted(f"{r['id']}" + (f"[{i}]" if i else "") for r, i in ch.matched_rules() if not c.get("only") or r["id"] in c["only"])
    if k == "report_line":
        t, _, _ = merged(c["base"], c.get("overlays", []))
        ch = Check3(t, c.get("asset", {}), {}, c["values"])
        return ch.report_line(c["field"], c.get("inst"))
    if k == "report_header":
        return report_header(load(base_path(c["base"])), c["asset"])
    if k == "merge_log":
        return merged(c["base"], c["overlays"])[1]
    if k == "fault_lookup":
        t, _, owner = merged(c["base"], c["overlays"])
        return [list(x) for x in fault_lookup3(t, c["query"], owner, c.get("asset", {}))][:c.get("top", 5)]
    raise ValueError(k)


def build_cases():
    """Inputs only; expected values are written by --write from this implementation and then checked by hand
    against the 'why' of each case. Model numbers here are test inputs shaped like the lists they test."""
    C = []
    add = lambda **kw: C.append(kw)
    S, R, X = "split-ac-hp", "refrigeration-walkin-reachin", "crac-crah"
    # ---- migration of assets saved under 1.x
    add(id="mig-1", kind="migrate", base=S,
        asset={"tag": "AC-1", "make": "Carrier", "model": "25HCE436A003", "serial": "1234X", "system_type": "heat_pump", "phase": 1,
               "nameplate_volts_min": 197, "nameplate_volts_max": 253, "mocp": 30, "indoor_phase": 1, "indoor_volts_min": 104,
               "indoor_volts_max": 127, "blw_fla": 4.1, "transformer_va": 40, "refrigerant": "R-410A", "nominal_tons": 3},
        why="outdoor keys from the phase 2 outdoor sections, indoor_* to indoor.*; make/model/serial and transformer marked inferred; core make mirrored from outdoor")
    add(id="mig-2", kind="migrate", base=S, asset={"make": "Goodman", "system_type": "ac"}, why="system_type ac becomes outdoor.type condenser")
    add(id="mig-3", kind="migrate", base=R,
        asset={"make": "Heatcraft", "model": "TESTCU-1", "phase": 3, "nameplate_volts_min": 414, "nameplate_volts_max": 506,
               "compressor_model": ["ZS21KAE-PFV"], "compressor_count": 1, "defrost_type": "electric", "refrigerant": "R-448A"},
        why="condensing unit takes the single nameplate (inferred); per-instance compressor list kept as a list; system keys untouched")
    add(id="mig-4", kind="migrate", base=X, asset={"make": "Liebert", "model": "DS070AU", "phase": 3, "crac_cooling": "dx_air"},
        why="CRAC assets were the room unit: indoor.*, not inferred")
    # ---- overlay selection
    a = {"outdoor.make": "Carrier", "outdoor.model": "25HNB636A003", "indoor.make": "Goodman", "indoor.model": "AVPTC36C14"}
    add(id="sel-1", kind="overlay_status", overlay="split-ac-hp--carrier", base=S, asset=a, why="outdoor make Carrier")
    add(id="sel-2", kind="overlay_status", overlay="split-ac-hp--goodman", base=S, asset=a, why="Goodman is the indoor make: the outdoor file does not apply")
    add(id="sel-3", kind="overlay_status", overlay="split-ac-hp--goodman-indoor", base=S, asset=a, why="indoor make Goodman")
    add(id="sel-4", kind="overlay_status", overlay="split-ac-hp--goodman-furnace", base=S, asset=a, why="indoor type not entered: furnace file applies")
    add(id="sel-5", kind="overlay_status", overlay="split-ac-hp--goodman-furnace", base=S, asset=dict(a, **{"indoor.type": "air_handler"}),
        why="applies_when false (air handler): neither applied nor offered")
    add(id="sel-6", kind="overlay_status", overlay="split-ac-hp--lennox-furnace", base=S,
        asset={"indoor.make": "Lennox", "indoor.type": "furnace_gas", "indoor.model": "SL280UH070NV36A", "outdoor.make": "Trane"}, why="Lennox furnace under a Trane condenser")
    add(id="sel-7", kind="overlay_status", overlay="split-ac-hp--carrier-indoor", base=S,
        asset={"indoor.make": "Bryant", "indoor.controller": "Infinity UI"}, why="controller match on the indoor unit only: offered")
    add(id="sel-8", kind="overlay_status", overlay="split-ac-hp--carrier", base=S,
        asset={"outdoor.make": "Bryant", "indoor.controller": "HK32EA003"}, why="outdoor file reads outdoor.controller, not the indoor one")
    add(id="sel-9", kind="overlay_status", overlay="refrigeration-walkin-reachin--heatcraft-evaporator", base=R,
        asset={"condensing_unit.make": "Copeland", "evaporator.make": ["Bohn", "Heatcraft"], "evaporator_count": 2}, why="any evaporator instance matching applies")
    add(id="sel-10", kind="overlay_status", overlay="refrigeration-walkin-reachin--heatcraft", base=R,
        asset={"condensing_unit.make": "Copeland", "evaporator.make": ["Heatcraft"]}, why="condensing unit file reads only the condensing unit's make")
    add(id="sel-11", kind="overlay_status", overlay="refrigeration-walkin-reachin--copeland", base=R,
        asset={"condensing_unit.make": "Heatcraft", "condensing_unit.compressor_make": "Copeland",
               "condensing_unit.compressor_model": ["ZS21KAE-PFV", "ZS26KAE-PFV"]}, why="compressor make read before the unit make; models are a per-compressor list")
    add(id="sel-12", kind="overlay_status", overlay="refrigeration-walkin-reachin--copeland", base=R,
        asset={"condensing_unit.make": "Heatcraft", "controller": "Dixell XR06CX"}, why="as phase 2 sel-6: controller only, offered")
    add(id="sel-13", kind="overlay_status", overlay="crac-crah--vertiv", base=X, asset={"condenser.make": "Liebert"}, why="the Vertiv file reads the room unit, not the remote condenser")
    add(id="sel-14", kind="overlay_status", overlay="p2:split-ac-hp--carrier", base=S, asset={"make": "Carrier"}, why="phase 2 file (extends 1.1.0) is not compatible with base 2.0.0")
    # ---- item scope
    add(id="scope-1", kind="item_scope", overlay="split-ac-hp--carrier-indoor", entry="carrier-o2-010",
        asset={"indoor.model": "FE4ANB003", "thermostat_model": "SYSTXCCITC01-B"}, why="scoped by the thermostat model (scope_keys)")
    add(id="scope-2", kind="item_scope", overlay="split-ac-hp--carrier-indoor", entry="carrier-o2-010",
        asset={"indoor.model": "FE4ANB003"}, why="thermostat not entered: flagged, not hidden by the fan coil model")
    add(id="scope-3", kind="item_scope", overlay="split-ac-hp--carrier-indoor", entry="carrier-o2-011", asset={"indoor.model": "FE4ANB003"}, why="FE4* fan coil")
    add(id="scope-4", kind="item_scope", overlay="refrigeration-walkin-reachin--copeland", entry="copeland-cp-046",
        asset={"condensing_unit.compressor_model": ["ZS21KAE-PFV"], "controller": "XR06CX-5N0C1"}, why="Dixell entry compared with the controller, not the compressor (phase 2 said out)")
    add(id="scope-5", kind="item_scope", overlay="refrigeration-walkin-reachin--copeland", entry="copeland-cp-046",
        asset={"condensing_unit.compressor_model": ["ZS21KAE-PFV"]}, why="controller not entered: flagged")
    add(id="scope-6", kind="item_scope", overlay="refrigeration-walkin-reachin--copeland", entry="copeland-cp-039",
        asset={"condensing_unit.compressor_model": ["ZB38KCE-TFD", "ZS21KAE-PFV"]}, why="second compressor of the list matches ZS21KAE*")
    add(id="scope-7", kind="item_scope", overlay="refrigeration-walkin-reachin--heatcraft-evaporator", entry="heatcraft-hc-001",
        asset={"evaporator.model": ["LET060BJ", "LVCM060AJ"]}, why="one of two evaporators is an LVCM")
    add(id="scope-8", kind="item_scope", overlay="refrigeration-walkin-reachin--heatcraft-evaporator", entry="heatcraft-hc-001",
        asset={"evaporator.model": ["LET060BJ"]}, why="no LVCM: out")
    add(id="scope-9", kind="item_scope", overlay="split-ac-hp--york", entry="york-yk-303",
        asset={"indoor.model": "PC120"}, why="York PC/PD entries read the outdoor model; only the indoor model is entered")
    # ---- known issues
    add(id="ki-1", kind="known_issue", base=S, issue="ki_zp_windings",
        asset={"outdoor.make": "Trane", "outdoor.compressor_model": ["ZP25K5E-TF5"]}, why="compressor model in the ZP..K5 list; unit make not compared (scope_keys)")
    add(id="ki-2", kind="known_issue", base=S, issue="ki_zp_windings", asset={"outdoor.make": "Trane", "outdoor.model": "ZP25K5"},
        why="unit model is not compared: compressor model not entered")
    add(id="ki-3", kind="known_issue", base=S, issue="ki_lennox_igniter", asset={"indoor.make": "Lennox", "indoor.type": "air_handler"}, why="not a furnace")
    add(id="ki-4", kind="known_issue", base=S, issue="ki_lennox_igniter", asset={"indoor.make": "Lennox", "indoor.type": "furnace_gas"}, why="Lennox furnace")
    add(id="ki-5", kind="known_issue", base=S, issue="ki_lennox_igniter", asset={"outdoor.make": "Lennox", "indoor.make": "Goodman"}, why="Lennox outdoor unit, Goodman furnace")
    add(id="ki-6", kind="known_issue", base=R, issue="ki_lvcm_term", asset={"evaporator.make": ["Heatcraft", "Heatcraft"], "evaporator.model": ["LET060BJ", "LVCM060AJ"]},
        why="any evaporator instance")
    add(id="ki-7", kind="known_issue", base=X, issue="ki_crac_pm", asset={}, why="make not entered: shown with a flag")
    add(id="ki-8", kind="known_issue", base=R, overlays=["refrigeration-walkin-reachin--copeland"], issue="copeland-cp-042",
        asset={"condensing_unit.make": "Heatcraft", "condensing_unit.compressor_make": "Copeland", "condensing_unit.compressor_model": ["ZS15KAE-PFV"]},
        why="overlay issue: make settled by the overlay match (compressor make); models by the overlay model keys")
    # ---- readings that read unit keys
    add(id="ev-1", kind="evaluate", base=R, asset={"evaporator.nameplate_volts_min": [187, 414], "evaporator.nameplate_volts_max": [253, 506], "evaporator_count": 2},
        values={"pe_v_l1_l2[1]": 231, "pe_v_l1_l2[2]": 231}, field="pe_v_l1_l2", inst=1, why="evaporator 1 rated 187-253 V: 231 in range")
    add(id="ev-2", kind="evaluate", base=R, asset={"evaporator.nameplate_volts_min": [187, 414], "evaporator.nameplate_volts_max": [253, 506], "evaporator_count": 2},
        values={"pe_v_l1_l2[1]": 231, "pe_v_l1_l2[2]": 231}, field="pe_v_l1_l2", inst=2, why="evaporator 2 rated 414-506 V: 231 is below (alert)")
    add(id="ev-3", kind="evaluate", base=S, asset={"outdoor.nameplate_volts_min": 197, "outdoor.nameplate_volts_max": 253, "indoor.nameplate_volts_min": 104,
                                                  "indoor.nameplate_volts_max": 127}, values={"pi_v_l1_l2": 231}, field="pi_v_l1_l2",
        why="indoor power is judged against the indoor nameplate: 231 V on a 115 V air handler is above")
    add(id="ev-4", kind="evaluate", base=S, asset={"outdoor.phase": 1, "indoor.phase": 3}, values={"eh_kw": 15, "eh_v": 480}, field="eh_a_expected",
        report_value="eh_a_expected", why="electric heat amps use the indoor unit's phase: 15 kW at 480 V 3-ph = 18.04 A (phase 2 read the outdoor phase)")
    add(id="ev-5", kind="evaluate", base=S, asset=migrate_asset(load(base_path(S)), {"refrigerant": "R-410A", "phase": 1, "nominal_tons": 3, "system_type": "ac",
                                                                                     "nameplate_volts_min": 197, "nameplate_volts_max": 253})[0],
        values={"pw_v_l1_l2": 231}, field="pw_v_l1_l2", why="phase 1 template case asset, migrated: outdoor supply 231 V on 197-253 V is ok (same as phase 1)")
    add(id="cmp-1", kind="computed", base=R, asset={"condensing_unit.crankcase_heater_w": [90, 70], "condensing_unit.compressor_count": 2},
        values={"pw_v_l1_l2": 240, "cp_cc_amps[1]": 0.4, "cp_cc_amps[2]": 0.3}, keys=["cp_cc_expected[1]", "cp_cc_expected[2]"],
        why="per-compressor heater watts resolve per compressor instance: 90/240 = 0.375 A, 70/240 = 0.292 A")
    add(id="cmp-2", kind="computed", base=R, asset={"condensing_unit.crankcase_heater_w": [90]}, values={"pw_v_l1_l2": 240},
        keys=["cp_cc_expected[1]"], why="one compressor")
    # ---- sections shown
    W = ["pw_power", "pi_power", "ctl_power", "static", "compressor", "cfm_motor", "blw_motor", "gas_heat", "heat_pump", "elec_heat", "filters", "drain", "lineset"]
    add(id="vis-1", kind="visible", base=S, asset={}, values={"jb_scope": "outdoor"}, mode="troubleshooting", watch=W, why="outdoor only: indoor sections hidden; heat pump hidden (outdoor type not entered as heat_pump)")
    add(id="vis-2", kind="visible", base=S, asset={"indoor.type": "air_handler"}, values={}, mode="troubleshooting", watch=W, why="air handler: gas heat hidden, electric heat shown")
    add(id="vis-3", kind="visible", base=S, asset={}, values={}, mode="comprehensive", watch=W, why="nothing entered: both heat sections shown")
    add(id="vis-4", kind="visible", base=S, asset={"outdoor.type": "heat_pump", "indoor.type": "furnace_gas"}, values={"jb_scope": "indoor"}, mode="comprehensive",
        watch=W, why="dual fuel, indoor only: gas heat shown, heat pump (outdoor) hidden")
    add(id="vis-5", kind="visible", base=R, asset={}, values={"jb_scope": "evaporator"}, mode="troubleshooting",
        watch=["pw_power", "pe_power", "evap_unit", "compressor", "cfm_motor", "efm_motor", "defrost", "head_pressure", "box"], why="evaporator only")
    add(id="vis-6", kind="visible", base=S, overlays=["split-ac-hp--lennox-furnace"], asset={"indoor.make": "Lennox"}, values={}, mode="troubleshooting",
        watch=["gas_heat", "lennox_furnace_mfg_checks", "heat_pump", "elec_heat"], why="furnace checks drawn right after gas heat")
    add(id="vis-7", kind="visible", base=X, asset={"crac_cooling": "chw"}, values={}, mode="comprehensive", watch=["pc_power", "rcf_motor", "crah_chw", "compressor"],
        why="chilled water CRAH: no remote condenser sections")
    # ---- rules still fire per instance
    CP = ["cp_a_l2", "cp_r_cr"]
    add(id="vis-8", kind="fields_visible", base=X, asset={"crac_cooling": "dx_air", "condenser.type": "condensing_unit", "condenser.phase": "3",
                                                         "indoor.phase": "1"}, watch=CP, inst=1,
        why="compressors in a remote condensing unit: their 3-phase fields follow the condensing unit's phase, not the 1-phase room unit")
    add(id="vis-9", kind="fields_visible", base=X, asset={"crac_cooling": "dx_air", "condenser.type": "air_cooled", "condenser.phase": "1",
                                                         "indoor.phase": "3"}, watch=CP, inst=1,
        why="air-cooled condenser: compressors are in the room unit, so the room unit's 3-phase applies")
    add(id="vis-10", kind="fields_visible", base=X, asset={"crac_cooling": "dx_air", "indoor.phase": "1"}, watch=CP, inst=1,
        why="condenser type not entered: the room unit's phase applies (as in phase 2)")
    add(id="rule-1", kind="rules", base=R, asset={"evaporator.nameplate_volts_min": [187, 414], "evaporator.nameplate_volts_max": [253, 506], "evaporator_count": 2},
        values={"pe_v_l1_l2[1]": 231, "pe_v_l1_l2[2]": 231}, why="rules on evaporator power fire per evaporator (only the second here)")
    add(id="rule-2", kind="rules", base=R, asset={"evaporator_count": 2}, values={"bx_evap_coil[1]": "clean", "bx_evap_coil[2]": "iced"},
        only=["bx_r_iced"], why="coil condition moved from the box section to each evaporator: the iced rule fires for evaporator 2 only")
    # ---- fail notes
    add(id="fn-1", kind="report_line", base=S, values={"ls_insulation_ok": "fail", "ls_insulation_ok__note": "torn 3 ft at the wall penetration"},
        field="ls_insulation_ok", why="note printed in brackets")
    add(id="fn-2", kind="report_line", base=S, values={"ls_insulation_ok": "fail", "ls_insulation_ok__note": "  "}, field="ls_insulation_ok", why="blank note: handled as before")
    add(id="fn-3", kind="report_line", base=R, values={"bx_drain_ok[2]": "fail", "bx_drain_ok[2]__note": "heat tape open", "bx_drain_ok[1]": "pass"},
        field="bx_drain_ok", inst=2, why="per-evaporator note key")
    add(id="fn-4", kind="report_line", base=R, values={"bx_drain_ok[2]": "fail", "bx_drain_ok[2]__note": "heat tape open", "bx_drain_ok[1]": "pass"},
        field="bx_drain_ok", inst=1, why="instance 1 passed")
    add(id="fn-5", kind="report_line", base=S, values={"ls_insulation_ok": "pass", "ls_insulation_ok__note": "torn 3 ft at the wall penetration"},
        field="ls_insulation_ok", why="note kept from an earlier Fail is not printed once the item passes (review R6)")
    # ---- report header
    add(id="hdr-1", kind="report_header", base=S, asset={"tag": "AC-2", "equipment_type": "split_heat_pump", "refrigerant": "R-410A",
                                                         "outdoor.make": "Trane", "outdoor.model": "4TWR4036", "outdoor.serial": "OD123", "outdoor.type": "heat_pump",
                                                         "indoor.make": "Trane", "indoor.model": "TEM4A0C36", "indoor.type": "air_handler"},
        why="one line per unit")
    add(id="hdr-2", kind="report_header", base=R, asset={"tag": "WIC-1", "equipment_type": "walk_in", "refrigerant": "R-448A",
                                                         "condensing_unit.make": "Heatcraft", "condensing_unit.model": "TESTCU-1",
                                                         "evaporator.make": ["Heatcraft", "Heatcraft"], "evaporator.model": ["LET060BJ", ""], "evaporator.serial": ["E1", "E2"]},
        why="numbered evaporators")
    # ---- merges and lookups
    add(id="merge-1", kind="merge_log", base=S, overlays=["split-ac-hp--carrier", "split-ac-hp--carrier-indoor", "split-ac-hp--lennox-furnace"], why="three units' files on one split")
    add(id="merge-2", kind="merge_log", base=S, overlays=["p2:split-ac-hp--carrier"], why="phase 2 file skipped on the 2.0.0 base")
    add(id="fault-1", kind="fault_lookup", base=R, overlays=["refrigeration-walkin-reachin--copeland"], query="P1",
        asset={"condensing_unit.compressor_model": ["ZS21KAE-PFV"], "controller": "XR06CX-5N0C1"}, why="Dixell code in scope by the controller")
    add(id="fault-2", kind="fault_lookup", base=R, overlays=["refrigeration-walkin-reachin--heatcraft", "refrigeration-walkin-reachin--heatcraft-evaporator"], query="E1",
        asset={}, why="shared Beacon II / intelliGen codes listed once after merging both Heatcraft files")
    return [c for c in C if c is not None]


# ---------------------------------------------------------------- phase 2 cases on phase 3 files
P3_BASES = ("split-ac-hp", "refrigeration-walkin-reachin", "crac-crah")


def p2_case_on_p3(c):
    """Run a phase 2 golden case with this engine and the phase 3 files; assets of phase 3 bases are migrated first."""
    k = c["kind"]
    base_id = c.get("base") or c.get("template")

    def asset():
        a = c.get("asset", {})
        if base_id in P3_BASES:
            a = migrate_asset(load(base_path(base_id)), a)[0]
        return a
    if k in ("glob", "model_list", "version", "table_lookup", "pattern"):
        if k == "table_lookup":
            t = load(base_path(c["template"]))
            tb = [d for d in t["data_tables"] if d["id"] == c["table"]][0]
            return oi.table_lookup_2d(tb, c["row"], c["col"])
        if k == "pattern":
            ch = Check3(load(base_path(c["base"])), {}, {}, c["values"])
            return [list(x) for x in ch.pattern_scores(c["table"])[:c.get("top", 3)]]
        return oi.run_case(c)
    if k == "overlay_status":
        return overlay_status3(load(overlay_path(c["overlay"])), load(base_path(base_id)), asset())
    if k == "evaluate":
        t, _, _ = merged(base_id, c.get("overlays", []))
        ch = Check3(t, asset(), c.get("settings", {}), c["values"])
        ch.run_computes()
        sev, pos, _, tg = ch.evaluate(c["field"])
        out = {"severity": sev, "position": pos, "target_kind": tg["kind"] if tg else None, "target_status": tg["status"] if tg else None}
        if c.get("report_value"):
            out["value"] = r3(ch.get(c["report_value"]))
        return out
    if k == "fault_lookup":
        t, _, owner = merged(base_id, [c["overlay"]])
        return [list(x) for x in fault_lookup3(t, c["query"], owner, asset())][:c.get("top", 5)]
    if k == "merge_log":
        return merged(base_id, c["overlays"])[1]
    raise ValueError(k)


def p2_expected_on_p3(c):
    """The phase 2 expectation, with the version numbers of re-targeted overlays updated in merge logs."""
    return c["expected"]


def main():
    if "--write" in sys.argv:
        cases = build_cases()
        for c in cases:
            c["expected"] = run_case(c)
        os.makedirs(os.path.dirname(GOLDEN), exist_ok=True)
        json.dump({"format": "fieldapp.golden-cases-phase3", "note": "Phase 3 engine cases (components). Run: python3 tools/component_impl.py",
                   "cases": cases}, open(GOLDEN, "w"), indent=1, ensure_ascii=False)
        print(f"wrote {len(cases)} cases")
        return
    bad = 0
    cases = load(GOLDEN)["cases"]
    for c in cases:
        got = run_case(c)
        if got != c["expected"]:
            bad += 1
            print("FAIL", c["id"], "expected", c["expected"], "got", got)
    print(f"{len(cases) - bad}/{len(cases)} phase 3 cases pass")
    p2 = load(GOLDEN_P2)["cases"]
    bad2 = 0
    for c in p2:
        got = p2_case_on_p3(c)
        if got != p2_expected_on_p3(c):
            bad2 += 1
            print("FAIL p2", c["id"], "expected", c["expected"], "got", got)
    print(f"{len(p2) - bad2}/{len(p2)} phase 2 cases pass on the phase 3 files with the phase 3 engine (assets migrated)")
    sys.exit(1 if bad or bad2 else 0)


if __name__ == "__main__":
    main()
