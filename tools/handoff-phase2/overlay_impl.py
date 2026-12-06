#!/usr/bin/env python3
"""Reference implementation of the phase 2 additions (APP-SPEC-phase2.md).

Builds on the phase 1 reference implementation (../field-app-handoff/tools/reference_impl.py),
which stays the reference for everything phase 1 defined. This file adds:

  - glob normalisation and the glob / not_glob condition ops
  - model-list matching (prefix semantics)
  - overlay selection (make / aliases / match_asset / controller), version compatibility
  - merging overlays onto a base template
  - item scope (in scope / model not entered / out of scope)
  - fault-code lookup (codes, match keys, fault_list tables, then text search)
  - table_lookup_2d
  - pattern-table cells normal_or_high / normal_or_low

  python3 tools/overlay_impl.py            # run tests/golden-cases-phase2.json, exit 1 on failure
  python3 tools/overlay_impl.py --write    # regenerate tests/golden-cases-phase2.json

Python 3.9+, standard library only.
"""
import copy
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
sys.dont_write_bytecode = True  # keep phase 1 folder unchanged (no __pycache__)
sys.path.insert(0, os.path.join(P1, "tools"))
import reference_impl as r1  # noqa: E402  phase 1 engine

GOLDEN = os.path.join(ROOT, "tests", "golden-cases-phase2.json")


# ---------------------------------------------------------------- text normalisation
def norm_glob_text(s):
    """Upper case; spaces, hyphens, slashes and dots removed (pattern and text alike)."""
    return re.sub(r"[\s\-/.]", "", str(s or "")).upper()


def norm_make(s):
    """Make / alias comparison: lower case letters and digits only."""
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


def norm_code(s):
    """Fault-code key: upper case letters and digits only."""
    return re.sub(r"[^A-Z0-9]", "", str(s or "").upper())


def _glob_re(pattern):
    out = []
    for ch in norm_glob_text(pattern):
        out.append(".*" if ch == "*" else "." if ch == "?" else re.escape(ch))
    return re.compile("^" + "".join(out) + "$")


def glob_match(patterns, text):
    """True when the text matches any pattern ('*' any run, '?' one character), after normalisation."""
    if text in (None, ""):
        return False
    if isinstance(patterns, str):
        patterns = [patterns]
    t = norm_glob_text(text)
    return any(_glob_re(p).match(t) for p in patterns)


def model_list_match(models, text):
    """Model lists match as prefixes: each entry gets an implicit trailing '*'."""
    return glob_match([m if m.endswith("*") else m + "*" for m in models], text)


# ---------------------------------------------------------------- versions
def parse_ver(v):
    return tuple(int(x) for x in v.split("."))


def version_compatible(extends, base_id, base_version):
    """extends = 'id@x.y.z': same id, same major, base version >= x.y.z."""
    eid, ever = extends.split("@")
    if eid != base_id:
        return False
    a, b = parse_ver(ever), parse_ver(base_version)
    return a[0] == b[0] and b >= a


# ---------------------------------------------------------------- overlay selection
def first_filled(asset, keys):
    for k in keys:
        v = asset.get(k)
        if v not in (None, ""):
            return v
    return None


def match_keys(overlay, which):
    ma = (overlay.get("manufacturer") or {}).get("match_asset") or {}
    return ma.get(which) or [which]


def overlay_status(overlay, base, asset):
    """-> 'apply' (make matches: applied automatically), 'offer' (only the controller matches:
    the app offers it), or None. A tech can always add any compatible overlay by hand."""
    if not version_compatible(overlay["extends"], base["id"], base["version"]):
        return None
    m = overlay["manufacturer"]
    make = first_filled(asset, match_keys(overlay, "make"))
    names = {norm_make(m["make"])} | {norm_make(a) for a in m.get("aliases", [])}
    if make is not None and norm_make(make) in names:
        models = m.get("models") or ["*"]
        model = first_filled(asset, match_keys(overlay, "model"))
        if model is None or model_list_match(models, model):
            return "apply"
        return None
    ctl = asset.get("controller")
    if ctl and any(_ctl_match(c, ctl) for c in m.get("controllers", [])):
        return "offer"
    return None


def _ctl_match(a, b):
    a, b = norm_make(a), norm_make(b)
    if len(a) < 3 or len(b) < 3:
        return a == b
    return a == b or a in b or b in a


def item_scope(models, overlay, asset):
    """For an entry with a 'models' list: 'in' | 'model_not_entered' | 'out'. No list = 'in'."""
    if not models:
        return "in"
    model = first_filled(asset, match_keys(overlay, "model"))
    if model is None:
        return "model_not_entered"
    return "in" if model_list_match(models, model) else "out"


# ---------------------------------------------------------------- merge
LIST_BY_ID = ("fault_codes", "data_tables", "known_issues", "manufacturer_notes", "rules")


def _put_by_id(lst, entry, key="id"):
    for i, e in enumerate(lst):
        if e.get(key) is not None and e.get(key) == entry.get(key):
            lst[i] = entry
            return
    lst.append(entry)


def merge(base, overlays):
    """Apply overlays (in the given order) to a base template. Returns (merged, log).

    - sections: inserted right after 'after', else before the last base section
    - fields, fault_codes, data_tables, known_issues, manufacturer_notes, rules: same id replaces, else added
    - asset_fields: new keys added; a key the base already has keeps the base definition
    - target_overrides: placed in front of the base field's targets (first matching 'when' wins);
      an override for a field the base does not have is skipped and logged
    - references: union
    """
    t = copy.deepcopy(base)
    log = []
    for k in LIST_BY_ID + ("asset_fields", "references", "pattern_tables"):
        t.setdefault(k, [])
    base_last = base["sections"][-1]["id"]
    for ov in overlays:
        if not version_compatible(ov["extends"], base["id"], base["version"]):
            log.append(f"{ov['id']}: not compatible with {base['id']}@{base['version']}, skipped")
            continue
        akeys = {a["key"] for a in t["asset_fields"]}
        for a in ov.get("asset_fields", []):
            if a["key"] not in akeys:
                t["asset_fields"].append(copy.deepcopy(a))
        for f in ov.get("fields", []):
            _put_by_id(t["fields"], copy.deepcopy(f))
        for s in ov.get("sections", []):
            s = copy.deepcopy(s)
            s.pop("after", None)
            ids = [x["id"] for x in t["sections"]]
            if s["id"] in ids:
                t["sections"][ids.index(s["id"])] = s
                continue
            after = None
            for x in ov.get("sections", []):
                if x["id"] == s["id"]:
                    after = x.get("after")
            if after and after in ids:
                pos = ids.index(after) + 1
            else:
                pos = ids.index(base_last) if base_last in ids else len(ids)
            t["sections"].insert(pos, s)
        for k in LIST_BY_ID:
            for e in ov.get(k, []):
                _put_by_id(t[k], copy.deepcopy(e))
        fmap = {f["id"]: f for f in t["fields"]}
        for o in ov.get("target_overrides", []):
            f = fmap.get(o["field"])
            if f is None:
                log.append(f"{ov['id']}: override for missing field {o['field']} skipped")
                continue
            old = f.get("target")
            old = [] if old is None else (old if isinstance(old, list) else [old])
            f["target"] = copy.deepcopy(o["targets"]) + old
        for r in ov.get("references", []):
            if r not in t["references"]:
                t["references"].append(r)
        log.append(f"{ov['id']}: applied")
    t.pop("target_overrides", None)
    return t, log


# ---------------------------------------------------------------- table lookup
def table_lookup_2d(table, row_v, col_v):
    """Round each input to the nearest grid step (halves up); outside the grid or blank = None."""
    g = table["grid"]

    def idx(values, v):
        if v is None:
            return None
        if len(values) == 1:
            return 0 if v == values[0] else None
        steps = {round(values[i + 1] - values[i], 9) for i in range(len(values) - 1)}
        if len(steps) == 1:
            st = steps.pop()
            i = math.floor((v - values[0]) / st + 0.5)
            return i if 0 <= i < len(values) else None
        # uneven grid: nearest value, ties to the higher value, at most half the local spacing away
        best = None
        for i, x in enumerate(values):
            d = abs(v - x)
            if best is None or d < best[0] or (d == best[0] and x > values[best[1]]):
                best = (d, i)
        i = best[1]
        lo_gap = values[i] - values[i - 1] if i > 0 else values[1] - values[0]
        hi_gap = values[i + 1] - values[i] if i < len(values) - 1 else values[-1] - values[-2]
        if v < values[i] - lo_gap / 2 or v >= values[i] + hi_gap / 2:
            return None
        return i

    i, j = idx(g["row_values"], row_v), idx(g["col_values"], col_v)
    if i is None or j is None:
        return None
    return g["cells"][i][j]


# ---------------------------------------------------------------- check engine with phase 2 ops
class Check2(r1.Check):
    """Phase 1 Check plus glob ops, table_lookup_2d and normal_or_high / normal_or_low cells."""

    def get(self, ref, inst=None):
        if isinstance(ref, str) and ref.startswith("table:"):
            return ref
        return super().get(ref, inst)

    def run_computes(self):
        tables = {d["id"]: d for d in self.t.get("data_tables", [])}

        def tl(tref, r, c):
            v = table_lookup_2d(tables[tref[6:]], r, c)
            if v is None:
                raise ValueError("outside grid or blank")
            return v

        saved = r1.COMPUTE.get("table_lookup_2d")
        r1.COMPUTE["table_lookup_2d"] = tl
        try:
            super().run_computes()
        finally:
            if saved is None:
                r1.COMPUTE.pop("table_lookup_2d", None)
            else:
                r1.COMPUTE["table_lookup_2d"] = saved

    def cond(self, c, inst=None):
        if "op" in c and c["op"] in ("glob", "not_glob"):
            v = self.get(c["field"], inst)
            hit = glob_match(c["value"], v)
            return hit if c["op"] == "glob" else (v not in (None, "") and not hit)
        return super().cond(c, inst)

    def pattern_scores(self, table_id, inst=1):
        tb = [p for p in self.t.get("pattern_tables", []) if p["id"] == table_id][0]
        res = []
        for row in tb["rows"]:
            hits = n = 0
            for col in tb["columns"]:
                cell = row["cells"].get(col["field"], "any")
                obs = self.get(col["field"], inst)
                if cell == "any" or obs is None:
                    continue
                n += 1
                if cell == "normal_or_high":
                    hits += obs in ("normal", "high")
                elif cell == "normal_or_low":
                    hits += obs in ("normal", "low")
                else:
                    hits += obs == cell
            res.append((row["label"], hits, n))
        return sorted(res, key=lambda x: (-x[1], x[2]))


# ---------------------------------------------------------------- fault lookup
def fault_lookup(template, query, overlay_of=None, asset=None):
    """Search a merged template's fault codes.

    1. exact: the normalised query equals the normalised code or one of its match keys
    2. else: a fault_list data table row whose first cell normalises to the query
    3. else: substring of the normalised code or title (query of 2+ characters)
    Each hit is (kind, entry id, code text, scope) with scope from item_scope().
    overlay_of: {entry id -> overlay} for scope; asset: asset values.
    """
    q = norm_code(query)
    if not q:
        return []
    asset = asset or {}
    out = []

    def scope(e):
        ov = (overlay_of or {}).get(e["id"])
        return item_scope(e.get("models") or [], ov or {}, asset)

    for e in template.get("fault_codes", []):
        keys = {norm_code(e["code"])} | {norm_code(k) for k in e.get("match", [])}
        if q in keys:
            out.append(("code", e["id"], e["code"], scope(e)))
    if out:
        return out
    for d in template.get("data_tables", []):
        if d["kind"] != "fault_list" or "rows" not in d:
            continue
        for row in d["rows"]:
            if row and norm_code(row[0]) == q:
                out.append(("table_row", d["id"], str(row[0]), scope(d)))
    if out or len(q) < 2:
        return out
    for e in template.get("fault_codes", []):
        if q in norm_code(e["code"]) or q in norm_code(e["title"]):
            out.append(("text", e["id"], e["code"], scope(e)))
    return out


# ---------------------------------------------------------------- golden cases
def load(path):
    return json.load(open(path))


def base_path(tid):
    p2 = os.path.join(ROOT, "checklists", f"{tid}.json")
    return p2 if os.path.exists(p2) else os.path.join(P1, "checklists", f"{tid}.json")


def overlay_path(oid):
    return os.path.join(ROOT, "overlays", f"{oid}.json")


def run_case(c):
    k = c["kind"]
    if k == "glob":
        return glob_match(c["patterns"], c["text"])
    if k == "model_list":
        return model_list_match(c["models"], c["text"])
    if k == "version":
        return version_compatible(c["extends"], c["base_id"], c["base_version"])
    if k == "overlay_status":
        return overlay_status(load(overlay_path(c["overlay"])), load(base_path(c["base"])), c["asset"])
    if k == "table_lookup":
        t = load(base_path(c["template"]))
        tb = [d for d in t["data_tables"] if d["id"] == c["table"]][0]
        return table_lookup_2d(tb, c["row"], c["col"])
    if k == "evaluate":
        base = load(base_path(c["base"]))
        ovs = [load(overlay_path(o)) for o in c.get("overlays", [])]
        t, _ = merge(base, ovs)
        ch = Check2(t, c["asset"], c.get("settings", {}), c["values"])
        ch.run_computes()
        sev, pos, text, tg = ch.evaluate(c["field"])
        out = {"severity": sev, "position": pos, "target_kind": tg["kind"] if tg else None,
               "target_status": tg["status"] if tg else None}
        if c.get("report_value"):
            v = ch.get(c["report_value"])
            out["value"] = round(v, 3) if isinstance(v, float) else v
        return out
    if k == "pattern":
        t = load(base_path(c["base"]))
        ch = Check2(t, {}, {}, c["values"])
        return [list(x) for x in ch.pattern_scores(c["table"])[:c.get("top", 3)]]
    if k == "fault_lookup":
        base = load(base_path(c["base"]))
        ov = load(overlay_path(c["overlay"]))
        t, _ = merge(base, [ov])
        owner = {e["id"]: ov for k2 in ("fault_codes", "data_tables") for e in ov.get(k2, [])}
        return [list(x) for x in fault_lookup(t, c["query"], owner, c.get("asset", {}))][:c.get("top", 5)]
    if k == "merge_log":
        base = load(base_path(c["base"]))
        ovs = [load(overlay_path(o)) for o in c["overlays"]]
        return merge(base, ovs)[1]
    raise ValueError(k)


def build_cases():
    """Inputs only; expected values are filled by --write from this implementation and then
    reviewed by hand (the review notes are in each case's 'why')."""
    C = []
    add = lambda **kw: C.append(kw)
    # glob / model lists
    add(id="glob-1", kind="glob", patterns=["ACH580-01*"], text="ACH580-01-12A7-4", why="hyphens ignored on both sides")
    add(id="glob-2", kind="glob", patterns=["ACH580-01*"], text="ach58001-12a7", why="case and hyphens ignored")
    add(id="glob-3", kind="glob", patterns=["ACH580-31*"], text="ACH580-01-12A7-4", why="different series must not match")
    add(id="glob-4", kind="glob", patterns=["?801T*"], text="R801TA050317MUA", why="'?' is one character")
    add(id="glob-5", kind="glob", patterns=["G61MP-36B-045"], text="G61MP-36B-045-07", why="a plain glob is a full match (no implicit '*')")
    add(id="model-1", kind="model_list", models=["G61MP-36B-045"], text="G61MP-36B-045-07", why="model lists match as prefixes")
    add(id="model-2", kind="model_list", models=["GM9S92*"], text="GM9S920603BN", why="explicit '*'")
    add(id="model-3", kind="model_list", models=["GM9S92*"], text="GM9C800603BN", why="other family")
    # versions
    add(id="ver-1", kind="version", extends="vfd@1.1.0", base_id="vfd", base_version="1.1.0", why="equal")
    add(id="ver-2", kind="version", extends="vfd@1.1.0", base_id="vfd", base_version="1.0.0", why="base older than overlay")
    add(id="ver-3", kind="version", extends="vfd@1.1.0", base_id="vfd", base_version="1.4.2", why="newer minor")
    add(id="ver-4", kind="version", extends="vfd@1.1.0", base_id="vfd", base_version="2.0.0", why="new major")
    add(id="ver-5", kind="version", extends="chiller-water-cooled@1.0.0", base_id="chiller-water-cooled", base_version="1.0.0", why="chillers stay at phase 1 1.0.0")
    # overlay selection
    add(id="sel-1", kind="overlay_status", overlay="crac-crah--vertiv", base="crac-crah", asset={"make": "Liebert", "model": "DS070AU"}, why="alias")
    add(id="sel-2", kind="overlay_status", overlay="crac-crah--vertiv", base="crac-crah", asset={"make": "Stulz"}, why="other make")
    add(id="sel-3", kind="overlay_status", overlay="vfd--abb", base="vfd", asset={"make": "Trane", "model": "CSAA012", "drive_make": "ABB", "drive_model": "ACH580-01-12A7-4"}, why="drive_make read before the host unit's make")
    add(id="sel-4", kind="overlay_status", overlay="vfd--abb", base="vfd", asset={"make": "ABB", "model": "ACH580-01-12A7-4"}, why="falls back to make when drive_make is empty")
    add(id="sel-5", kind="overlay_status", overlay="vfd--abb", base="vfd", asset={"make": "Trane", "drive_make": "Danfoss"}, why="drive make is Danfoss")
    add(id="sel-6", kind="overlay_status", overlay="refrigeration-walkin-reachin--copeland", base="refrigeration-walkin-reachin", asset={"make": "Heatcraft", "controller": "Dixell XR06CX"}, why="controller match only: offered, not applied")
    add(id="sel-7", kind="overlay_status", overlay="furnace-gas--rheem", base="furnace-gas", asset={"make": "RUUD"}, why="Ruud is an alias of the Rheem overlay")
    add(id="sel-8", kind="overlay_status", overlay="furnace-gas--lennox", base="furnace-gas", asset={"make": "Armstrong Air"}, why="sister brands are not auto-applied")
    # T24 table
    for rid, row, col, why in [("t24-1", 75, 62, "read from Table RA3.2-3"), ("t24-2", 80, 67, "read from Table RA3.2-3"),
                               ("t24-3", 74.5, 61.5, "halves round up to 75 / 62"), ("t24-4", 75.4, 61.6, "rounds to 75 / 62"),
                               ("t24-5", 84.5, 67, "rounds to 85: outside the grid"), ("t24-6", 69.4, 60, "rounds to 69: outside"),
                               ("t24-7", 70, 70, "blank cell in the source table"), ("t24-8", 84, 76, "last cell")]:
        add(id=rid, kind="table_lookup", template="split-ac-hp", table="t24_target_split", row=row, col=col, why=why)
    add(id="t24-dev", kind="evaluate", base="split-ac-hp", asset={"make": "Carrier", "system_type": "ac"},
        values={"ra_db": 75, "ra_wb": 62, "sa_db": 51}, field="air_split_dev", report_value="air_split_dev",
        why="split 24 vs table 19.3: 4.7 F above target, out of +/-3 F")
    add(id="t24-dev-manual", kind="evaluate", base="split-ac-hp", asset={},
        values={"ra_db": 75, "ra_wb": 62, "sa_db": 55, "air_target_split": 20}, field="air_split_dev", report_value="air_split_dev",
        why="a manual target wins over the table: 20 vs 20")
    # target overrides
    add(id="ovr-1", kind="evaluate", base="furnace-gas", overlays=["furnace-gas--lennox"],
        asset={"make": "Lennox", "model": "EL296UH070XE36B"}, values={"gh_igniter_ohms": 30}, field="gh_igniter_ohms",
        why="Lennox EL296UHE 39-70 ohm: 30 is below")
    add(id="ovr-2", kind="evaluate", base="furnace-gas", overlays=["furnace-gas--lennox"],
        asset={"make": "Lennox", "model": "G61MP-60C-090-05"}, values={"gh_igniter_ohms": 15}, field="gh_igniter_ohms",
        why="G61MP 10.9-19.7 ohm (secondary)")
    add(id="ovr-3", kind="evaluate", base="furnace-gas", overlays=["furnace-gas--lennox"],
        asset={"make": "Lennox", "model": "SL297NV045V36A"}, values={"gh_igniter_ohms": 30}, field="gh_igniter_ohms",
        why="model not in any Lennox list: base manufacturer target, no flag")
    add(id="ovr-4", kind="evaluate", base="vfd", overlays=["vfd--abb"],
        asset={"make": "ABB", "drive_model": "ACH580-31-046A-2"}, values={"pw_v_imbalance": 2.5}, field="pw_v_imbalance",
        why="ABB ACH580-31: max 3 %")
    add(id="ovr-5", kind="evaluate", base="vfd", overlays=["vfd--abb"],
        asset={"make": "ABB", "drive_model": "ACH580-01-12A7-4"}, values={"pw_v_imbalance": 2.5}, field="pw_v_imbalance",
        why="ACH580-01 hardware manual not read: base target (alert above 2 %)")
    add(id="ovr-6", kind="evaluate", base="furnace-gas", overlays=["furnace-gas--goodman"],
        asset={"make": "Amana", "model": "AM9S960804CN"}, values={"gh_igniter_ohms": 70}, field="gh_igniter_ohms",
        why="Goodman/Amana single-stage 92/96 %: 37-68 ohm")
    # pattern table
    add(id="pat-1", kind="pattern", base="split-ac-hp", table=_pattern_id("split-ac-hp"),
        values={"pt_disch": "low", "pt_suct": "low", "pt_sh": "high", "pt_sc": "high", "pt_amps": "low"}, top=3,
        why="three rows match all five cells: liquid restriction (SC normal_or_high), low outside ambient (SH normal_or_high), TXV bulb lost charge; ties keep table order")
    # fault lookup
    add(id="fault-1", kind="fault_lookup", base="vfd", overlay="vfd--abb", query="2310", asset={"drive_model": "ACH580-01-12A7-4"}, why="numeric code of A2B1")
    add(id="fault-2", kind="fault_lookup", base="vfd", overlay="vfd--abb", query="a2b1", asset={}, why="aux code, model not entered")
    add(id="fault-3", kind="fault_lookup", base="vfd", overlay="vfd--danfoss", query="8", asset={}, why="Danfoss Warning/Alarm 8")
    add(id="fault-4", kind="fault_lookup", base="furnace-gas", overlay="furnace-gas--lennox", query="e227", asset={"model": "ML180UH070E36A"}, why="SL280UHNV code on another furnace: out of scope")
    add(id="fault-5", kind="fault_lookup", base="refrigeration-walkin-reachin", overlay="refrigeration-walkin-reachin--heatcraft", query="E1", asset={}, why="Heatcraft display code")
    add(id="merge-1", kind="merge_log", base="chiller-water-cooled", overlays=["chiller-water-cooled--york"], why="phase 1 chiller base 1.0.0")
    return C


def _pattern_id(tid):
    t = load(base_path(tid))
    return t["pattern_tables"][0]["id"] if t.get("pattern_tables") else None


def main():
    if "--write" in sys.argv:
        cases = build_cases()
        for c in cases:
            c["expected"] = run_case(c)
        os.makedirs(os.path.dirname(GOLDEN), exist_ok=True)
        json.dump({"format": "fieldapp.golden-cases-phase2", "note": "Phase 2 engine cases. Run: python3 tools/overlay_impl.py",
                   "cases": cases}, open(GOLDEN, "w"), indent=1)
        print(f"wrote {len(cases)} cases")
        return
    cases = load(GOLDEN)["cases"]
    bad = 0
    for c in cases:
        got = run_case(c)
        if got != c["expected"]:
            bad += 1
            print("FAIL", c["id"], "expected", c["expected"], "got", got)
    print(f"{len(cases) - bad}/{len(cases)} phase 2 cases pass")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
