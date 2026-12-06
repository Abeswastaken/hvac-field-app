#!/usr/bin/env python3
"""Reference implementation of the template engine described in APP-SPEC.md.

Purpose: the app project ports this logic (Kotlin/Dart) and uses
tests/golden-cases.json as unit tests. Python 3.9+, standard library only.

  python3 tools/reference_impl.py            # run all golden cases, exit 1 on failure
  python3 tools/reference_impl.py --write    # regenerate tests/golden-cases.json

Covers: altitude, saturation lookup (dew/bubble, ln P interpolation), every compute fn
in template.schema.json, target selection/evaluation (bands, soft flags, status cap),
conditions, rules, cause ranking and pattern-table scoring.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFRIG_DIR = os.path.join(ROOT, "refrigerants")
CHECK_DIR = os.path.join(ROOT, "checklists")
GOLDEN = os.path.join(ROOT, "tests", "golden-cases.json")

SEVERITY_ORDER = ["ok", "watch", "alert", "critical"]
CAPPED_STATUS = {"unverified", "conflicting"}   # never above 'watch'
LITERALS = {"dew", "bubble", "W", "kW"}


# ---------------------------------------------------------------- altitude / refrigerants
def p_atm_psia(elev_ft):
    """ASHRAE standard atmosphere (refrigerants/altitude.json, ref B13)."""
    return 14.696 * (1.0 - 6.8754e-6 * elev_ft) ** 5.2559


_REF_CACHE = {}


def load_refrigerant(ref_id):
    if ref_id not in _REF_CACHE:
        idx = json.load(open(os.path.join(REFRIG_DIR, "index.json")))
        hit = [r for r in idx["refrigerants"] if r["id"] == ref_id]
        if not hit:
            raise KeyError(f"refrigerant {ref_id} not in index")
        _REF_CACHE[ref_id] = json.load(open(os.path.join(REFRIG_DIR, hit[0]["file"])))
    return _REF_CACHE[ref_id]


def _sat_rows(ref, side):
    cols = ref["saturation"]["columns"]
    ci = cols.index("P_dew_psia" if side == "dew" else "P_bubble_psia")
    return [(r[0], r[ci]) for r in ref["saturation"]["rows"]]


def sat_temp_f(psig, side, ref_id, elev_ft):
    """Saturation temperature (F) for a gauge reading at the site's elevation.
    Linear interpolation of T against ln(P_abs) between table rows (1 F steps).
    Returns None outside the table range (app shows 'out of chart range')."""
    p_abs = psig + p_atm_psia(elev_ft)
    if p_abs <= 0:
        return None
    rows = _sat_rows(load_refrigerant(ref_id), side)
    lp = math.log(p_abs)
    for (t1, p1), (t2, p2) in zip(rows, rows[1:]):
        if p1 <= p_abs <= p2:
            l1, l2 = math.log(p1), math.log(p2)
            return t1 + (t2 - t1) * (lp - l1) / (l2 - l1)
    return None


def sat_pressure_psig(t_f, side, ref_id, elev_ft):
    """Inverse lookup for the P-T tab: ln(P) interpolated linearly in T."""
    rows = _sat_rows(load_refrigerant(ref_id), side)
    for (t1, p1), (t2, p2) in zip(rows, rows[1:]):
        if t1 <= t_f <= t2:
            lp = math.log(p1) + (math.log(p2) - math.log(p1)) * (t_f - t1) / (t2 - t1)
            return math.exp(lp) - p_atm_psia(elev_ft)
    return None


# ---------------------------------------------------------------- psychrometrics (ref B13, SI inside)
def _f2c(f): return (f - 32.0) / 1.8
def _c2f(c): return c * 1.8 + 32.0
def _psia2kpa(p): return p * 6.894757


def pws_kpa(t_c):
    """Saturation pressure over liquid water, ASHRAE Fundamentals (ref B13), valid 0-200 C.
    Below 0 C the app should show 'out of range' (no ice formula is sourced in this package)."""
    if t_c < 0:
        return None
    T = t_c + 273.15
    c8, c9, c10, c11, c12, c13 = -5.8002206e3, 1.3914993, -4.8640239e-2, 4.1764768e-5, -1.4452093e-8, 6.5459673
    ln = c8 / T + c9 + c10 * T + c11 * T ** 2 + c12 * T ** 3 + c13 * math.log(T)
    return math.exp(ln) / 1000.0


def psy_dewpoint_f(db_f, rh_pct):
    """Dew point from dry bulb and RH (ref B13); pressure-independent."""
    if pws_kpa(_f2c(db_f)) is None or not rh_pct:
        return None
    pw = rh_pct / 100.0 * pws_kpa(_f2c(db_f))
    a = math.log(pw)
    td = 6.54 + 14.526 * a + 0.7389 * a ** 2 + 0.09486 * a ** 3 + 0.4569 * pw ** 0.1984
    if td < 0:
        td = 6.09 + 12.608 * a + 0.4959 * a ** 2
    return _c2f(td)


def _w_from_wb(db_c, wb_c, p_kpa):
    """Humidity ratio from wet bulb, t* >= 0 C (ref B13, 2001 edition constants)."""
    pws_star = pws_kpa(wb_c)
    if pws_star is None:
        return None
    ws_star = 0.62198 * pws_star / (p_kpa - pws_star)
    return ((2501 - 2.381 * wb_c) * ws_star - 1.006 * (db_c - wb_c)) / (2501 + 1.805 * db_c - 4.186 * wb_c)


def psy_rh_from_wb(db_f, wb_f, elev_ft):
    p = _psia2kpa(p_atm_psia(elev_ft))
    db, wb = _f2c(db_f), _f2c(wb_f)
    w = _w_from_wb(db, wb, p)
    if w is None or pws_kpa(db) is None:
        return None
    pw = w * p / (0.62198 + w)
    return 100.0 * pw / pws_kpa(db)


def psy_enthalpy_btu_lb(db_f, w_lb_lb):
    """h = 0.240 t + W (1061 + 0.444 t) Btu/lb dry air. I-P form of the B13 SI equation
    h = 1.006 t + W (2501 + 1.805 t) kJ/kg; converted here, not read in a source."""
    return 0.240 * db_f + w_lb_lb * (1061.0 + 0.444 * db_f)


def psy_w_from_rh(db_f, rh_pct, elev_ft):
    p = _psia2kpa(p_atm_psia(elev_ft))
    pw = rh_pct / 100.0 * pws_kpa(_f2c(db_f))
    return 0.62198 * pw / (p - pw)


# ---------------------------------------------------------------- compute functions
def fn_imbalance_pct(*vals):
    v = [x for x in vals if x is not None]
    if len(v) < 2:
        return None
    avg = sum(v) / len(v)
    return 100.0 * max(abs(x - avg) for x in v) / avg if avg else None


def fn_expected_amps_resistive(power, volts, phase, unit):
    if None in (power, volts, phase) or volts == 0:
        return None
    watts = power * 1000.0 if unit == "kW" else power
    return watts / (math.sqrt(3) * volts) if int(phase) == 3 else watts / volts


def fn_bpi_min_draft_pa(t_out_f):
    if t_out_f is None:
        return None
    if t_out_f < 10:
        return -2.5
    if t_out_f > 90:
        return -0.5
    return t_out_f / 40.0 - 2.75


COMPUTE = {
    "difference": lambda a, b: a - b,
    "abs_difference": lambda a, b: abs(a - b),
    "sum": lambda *a: sum(a),
    "ratio_pct": lambda a, b: 100.0 * abs(a) / abs(b) if b else None,
    "deviation_pct": lambda m, r: 100.0 * (m - r) / r if r else None,
    "abs_deviation_pct": lambda m, r: abs(100.0 * (m - r) / r) if r else None,
    "sat_temp": lambda p, side, ref, elev: sat_temp_f(p, side, ref, elev),
    "superheat": lambda p, t, ref, elev: (t - s) if (s := sat_temp_f(p, "dew", ref, elev)) is not None else None,
    "subcooling": lambda p, t, ref, elev: (s - t) if (s := sat_temp_f(p, "bubble", ref, elev)) is not None else None,
    "imbalance_pct": fn_imbalance_pct,
    "tesp": lambda out, inn: abs(out) + abs(inn),
    "cfm_per_ton": lambda cfm, tons: cfm / tons if tons else None,
    "expected_amps_resistive": fn_expected_amps_resistive,
    "transformer_load_pct": lambda a, v, va: 100.0 * a * v / va if va else None,
    "hydronic_fill_psig": lambda h: h / 2.31 + 4.0,
    "max_operating_psig_for_relief": lambda r: r - max(0.10 * r, 5.0),
    "dc_bus_expected": lambda v: 1.414 * v,
    "bpi_min_draft_pa": fn_bpi_min_draft_pa,
    "psy_dewpoint": psy_dewpoint_f,
    "psy_rh_from_wb": psy_rh_from_wb,
    "psy_enthalpy": psy_enthalpy_btu_lb,
    "scale": lambda a, k: a * k,
    "abs_plus": lambda a, k: abs(a) + k,
}
# Literal string args a fn needs as strings (not field ids); refrigerant arrives from asset.
NONNUMERIC_OK = {"sat_temp", "superheat", "subcooling", "expected_amps_resistive"}


# ---------------------------------------------------------------- engine
class Check:
    """One filled check: template + asset + settings + values {'field_id' or 'field_id[n]': value}."""

    def __init__(self, template, asset, settings, values):
        self.t = template
        self.asset = asset
        self.settings = settings
        self.values = dict(values)
        self.auto_set = set()        # keys filled by auto_from (tech overrides are kept)
        self.fields = {f["id"]: f for f in template["fields"]}
        self.repeat_of = {}          # field id -> repeat group of the section holding it
        for s in template["sections"]:
            rep = s.get("repeat")
            if rep:
                for fid in s["fields"]:
                    self.repeat_of[fid] = rep.get("group", s["id"])

    # -- value resolution -------------------------------------------------
    def instances(self, group):
        n = set()
        for k in self.values:
            if "[" in k and self.repeat_of.get(k.split("[")[0]) == group:
                n.add(int(k.split("[")[1].rstrip("]")))
        return sorted(n) or [1]

    def get(self, ref, inst=None):
        if isinstance(ref, (int, float, bool)) or ref is None:
            return ref
        if ref in LITERALS:
            return ref
        if "|" in ref:
            for part in ref.split("|"):
                v = self.get(part, inst)
                if v not in (None, ""):
                    return v
            return None
        if "+" in ref and not ref.startswith(("asset:", "setting:")):
            parts = [self.get(p, inst) for p in ref.split("+")]
            return None if any(p is None for p in parts) else sum(parts)
        if ref.startswith("asset:"):
            return self.asset.get(ref[6:])
        if ref.startswith("setting:"):
            return self.settings.get(ref[8:])
        if inst is not None and f"{ref}[{inst}]" in self.values:
            return self.values[f"{ref}[{inst}]"]
        return self.values.get(ref)   # non-repeat field: its single value, from any instance

    def key(self, fid, inst):
        return f"{fid}[{inst}]" if fid in self.repeat_of else fid

    # -- computes (fixed point; computes may depend on computes) ----------
    def run_computes(self):
        for _ in range(10):
            changed = False
            for f in self.t["fields"]:
                c = f.get("compute")
                if not c:
                    continue
                insts = self.instances(self.repeat_of[f["id"]]) if f["id"] in self.repeat_of else [None]
                for inst in insts:
                    args = [self.get(a, inst) for a in c["args"]]
                    if any(a is None for a in args):
                        v = None
                    else:
                        try:
                            v = COMPUTE[c["fn"]](*args)
                        except (TypeError, ValueError, ZeroDivisionError):
                            v = None
                    k = self.key(f["id"], inst if inst is not None else 1)
                    if v is not None and self.values.get(k) != v:
                        self.values[k] = v
                        changed = True
            changed |= self.run_auto_from()
            if not changed:
                return

    def run_auto_from(self):
        """Trend fields: fill high/normal/low from another field's target position, unless set by the tech."""
        changed = False
        for f in self.t["fields"]:
            src = f.get("auto_from")
            if not src:
                continue
            insts = self.instances(self.repeat_of[f["id"]]) if f["id"] in self.repeat_of else [None]
            for inst in insts:
                k = self.key(f["id"], inst if inst is not None else 1)
                if k in self.values and k not in self.auto_set:
                    continue          # tech's own choice wins
                for a in src.split("|"):
                    _, pos, _, _ = self.evaluate(a, inst)
                    if pos:
                        v = {"below": "low", "in": "normal", "above": "high"}[pos]
                        if self.values.get(k) != v:
                            self.values[k] = v
                            self.auto_set.add(k)
                            changed = True
                        break
        return changed

    # -- targets ----------------------------------------------------------
    def pick_target(self, f, inst):
        tg = f.get("target")
        if tg is None:
            return None
        for t in (tg if isinstance(tg, list) else [tg]):
            if "when" not in t or self.cond(t["when"], inst):
                return t
        return None

    def bounds(self, t, inst):
        lo, hi = t.get("min"), t.get("max")
        if t["kind"] == "relative" and t.get("relative_to"):
            r = self.get(t["relative_to"], inst)
            if r is not None:
                if "min_pct" in t: lo = r * (1 + t["min_pct"] / 100.0)
                if "max_pct" in t: hi = r * (1 + t["max_pct"] / 100.0)
                if "min_offset" in t: lo = r + t["min_offset"]
                if "max_offset" in t: hi = r + t["max_offset"]
        if t.get("min_from"):
            v = self.get(t["min_from"], inst)
            if v is not None: lo = v
        if t.get("max_from"):
            v = self.get(t["max_from"], inst)
            if v is not None: hi = v
        return lo, hi

    def evaluate(self, fid, inst=None):
        """-> (severity or None, position 'below'|'in'|'above'|None, band text, target)."""
        f = self.fields[fid]
        v = self.get(fid, inst)
        t = self.pick_target(f, inst)
        if v is None or t is None or t["kind"] == "info" or not isinstance(v, (int, float)) or isinstance(v, bool):
            return None, None, None, t
        x = abs(v) if t.get("abs") else v
        lo, hi = self.bounds(t, inst)
        if t["kind"] == "manufacturer" and lo is None and hi is None:
            return None, None, None, t
        pos = "below" if (lo is not None and x < lo) else "above" if (hi is not None and x > hi) else "in"
        if lo is None and hi is None:
            pos = None
        sev, text = None, None
        for b in t.get("bands", []):
            if ("min" not in b or x >= b["min"]) and ("max" not in b or x <= b["max"]):
                sev, text = b["severity"], b["text"]
                break
        if sev is None and pos is not None:
            sev = "ok" if pos == "in" else t.get("severity_when_out", "alert")
        if sev and t["status"] in CAPPED_STATUS and SEVERITY_ORDER.index(sev) > 1:
            sev = "watch"
        return sev, pos, text, t

    # -- conditions -------------------------------------------------------
    def cond(self, c, inst=None):
        if "all" in c: return all(self.cond(x, inst) for x in c["all"])
        if "any" in c: return any(self.cond(x, inst) for x in c["any"])
        if "not" in c: return not self.cond(c["not"], inst)
        op, ref, val = c["op"], c["field"], c.get("value")
        if op in ("out_of_target", "above_target", "below_target", "in_target"):
            _, pos, _, _ = self.evaluate(ref, inst)
            return {"out_of_target": pos in ("below", "above"), "above_target": pos == "above",
                    "below_target": pos == "below", "in_target": pos == "in"}[op]
        v = self.get(ref, inst)
        if op == "empty": return v in (None, "", [])
        if op == "not_empty": return v not in (None, "", [])
        if v is None: return False
        if op == "eq": return v == val
        if op == "ne": return v != val
        if op == "in": return v in val
        if op == "not_in": return v not in val
        try:
            return {"gt": v > val, "gte": v >= val, "lt": v < val, "lte": v <= val}[op]
        except TypeError:
            return False

    def _rule_insts(self, c, acc):
        if "field" in c:
            if c["field"] in self.repeat_of:
                acc.add(self.repeat_of[c["field"]])
        for k in ("all", "any"):
            for x in c.get(k, []):
                self._rule_insts(x, acc)
        if "not" in c:
            self._rule_insts(c["not"], acc)
        return acc

    def matched_rules(self):
        out = []
        for r in self.t.get("rules", []):
            groups = self._rule_insts(r["when"], set())
            insts = self.instances(next(iter(groups))) if len(groups) == 1 else [None]
            for inst in insts:
                if self.cond(r["when"], inst):
                    out.append((r, inst))
        return out

    def ranked_causes(self):
        """Score = sum over matched rules of (1 / position). Ties keep first-seen order."""
        score, order = {}, []
        for r, _ in self.matched_rules():
            for i, cause in enumerate(r.get("possible_causes", [])):
                if cause not in score:
                    order.append(cause)
                    score[cause] = 0.0
                score[cause] += 1.0 / (i + 1)
        return sorted(order, key=lambda c: -score[c])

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
                hits += obs == cell
            res.append((row["label"], hits, n))
        return sorted(res, key=lambda x: (-x[1], x[2]))


def load_template(tid):
    return json.load(open(os.path.join(CHECK_DIR, f"{tid}.json")))


# ---------------------------------------------------------------- golden cases
def build_cases():
    E = 5000
    cases = []

    def add(name, got, expect, tol, note=""):
        cases.append({"name": name, "expect": expect, "tolerance": tol, "note": note,
                      "got_reference_impl": got})

    add("p_atm at 5,000 ft (psia)", round(p_atm_psia(E), 3), 12.228, 0.002, "ASHRAE standard atmosphere")
    add("p_atm at sea level (psia)", round(p_atm_psia(0), 3), 14.696, 0.001)
    # Daikin R-410A published 118.8 psig bubble at 40 F, sea level (refrigerants/r-410a.json validation)
    add("R-410A bubble sat temp, 118.8 psig, sea level (F)", round(sat_temp_f(118.8, "bubble", "R-410A", 0), 2), 40.0, 0.1,
        "Daikin chart point used in validation")
    add("R-410A bubble sat temp, same absolute pressure read at 5,000 ft (F)",
        round(sat_temp_f(118.8 + 14.696 - p_atm_psia(E), "bubble", "R-410A", E), 2), 40.0, 0.1,
        "same psia, gauge reads 2.47 psi higher at 5,000 ft")
    add("R-410A gauge at 40 F sat, 5,000 ft (psig)", round(sat_pressure_psig(40, "bubble", "R-410A", E), 2), 121.27, 0.15,
        "Arkema 5,000 ft chart method: sea-level psig + 2.47")
    r454 = load_refrigerant("R-454B")
    add("R-454B has glide: dew T > bubble T at 120 psig, 5,000 ft",
        round(sat_temp_f(120, "dew", "R-454B", E) - sat_temp_f(120, "bubble", "R-454B", E), 2), 1.6, 1.2,
        "small-glide blend; expect roughly 1-2 F")
    add("superheat R-410A 110 psig suction, 50 F line, 5,000 ft (F)",
        round(COMPUTE["superheat"](110, 50, "R-410A", E), 2),
        round(50 - sat_temp_f(110, "dew", "R-410A", E), 2), 0.01, "definition check")
    add("voltage imbalance 460/467/450 (%)", round(fn_imbalance_pct(460, 467, 450), 3), 1.961, 0.001,
        "avg 459, max dev 9 -> 1.96% (NEMA method, ref A3)")
    add("TESP training diagram +.48 / -.46", COMPUTE["tesp"](0.48, -0.46), 0.94, 1e-9, "TS-SP-DIAGRAM")
    add("hydronic fill, 24 ft static (psig)", round(COMPUTE["hydronic_fill_psig"](24), 2), 14.39, 0.01,
        "B&G example in C9a prints 14.4")
    add("max operating for 30 psi relief (psig)", COMPUTE["max_operating_psig_for_relief"](30), 25.0, 1e-9, "C9b example")
    add("DC bus for 460 VAC (VDC)", round(COMPUTE["dc_bus_expected"](460), 1), 650.4, 0.1, "E2: 460 VAC about 650 VDC")
    add("BPI min draft at 50 F (Pa)", fn_bpi_min_draft_pa(50), -1.5, 1e-9, "C7a")
    add("BPI min draft at 0 F (Pa)", fn_bpi_min_draft_pa(0), -2.5, 1e-9, "C7a")
    add("crankcase heater 90 W at 240 V (A)", round(fn_expected_amps_resistive(90, 240, 1, "W"), 3), 0.375, 0.001, "A10 example")
    add("10 kW heat strip at 240 V 1-ph (A)", round(fn_expected_amps_resistive(10, 240, 1, "kW"), 2), 41.67, 0.01)
    add("15 kW heater at 480 V 3-ph (A)", round(fn_expected_amps_resistive(15, 480, 3, "kW"), 2), 18.04, 0.01)
    add("transformer 1.5 A at 26 V on 40 VA (%)", round(COMPUTE["transformer_load_pct"](1.5, 26, 40), 1), 97.5, 0.05)
    add("dew point 75 F / 50% RH (F)", round(psy_dewpoint_f(75, 50), 2), 55.1, 0.3, "cross-checked with CoolProp HAPropsSI below")
    add("RH from 75 F DB / 62 F WB at 5,000 ft (%)", round(psy_rh_from_wb(75, 62, E), 1), None, 0.5,
        "expect filled from CoolProp HAPropsSI cross-check")
    add("RH from 75 F DB / 62 F WB at sea level (%)", round(psy_rh_from_wb(75, 62, 0), 1), None, 0.5,
        "expect filled from CoolProp HAPropsSI cross-check")
    return cases


def crosscheck_coolprop(cases):
    """Fill psychrometric 'expect' values from CoolProp (independent implementation) if available."""
    try:
        from CoolProp.HumidAirProp import HAPropsSI
    except ImportError:
        return False
    for c in cases:
        if c["name"].startswith("RH from 75 F DB / 62 F WB"):
            elev = 5000 if "5,000" in c["name"] else 0
            P = p_atm_psia(elev) * 6894.757
            rh = HAPropsSI("R", "T", _f2c(75) + 273.15, "B", _f2c(62) + 273.15, "P", P) * 100
            c["expect"] = round(rh, 1)
            c["note"] = f"expect from CoolProp HAPropsSI at {P/1000:.2f} kPa"
        if c["name"].startswith("dew point 75 F / 50% RH"):
            td = HAPropsSI("D", "T", _f2c(75) + 273.15, "R", 0.5, "P", 101325) - 273.15
            c["expect"] = round(_c2f(td), 2)
            c["note"] = "expect from CoolProp HAPropsSI"
    return True


def template_cases():
    """End-to-end cases through real templates."""
    out = []
    # 1. Split system static pressure, training diagram values, rated 0.5 in.
    t = load_template("split-ac-hp")
    ck = Check(t, {"refrigerant": "R-410A", "phase": 1, "nominal_tons": 3, "system_type": "ac",
                   "nameplate_volts_min": 197, "nameplate_volts_max": 253},
               {"site_elevation_ft": 5000},
               {"sp_rated": 0.5, "sp_return_duct": -0.07, "sp_after_filter": -0.33, "sp_unit_in": -0.46,
                "sp_unit_out": 0.48, "sp_after_coil": 0.37, "air_cfm": 1050, "pw_v_l1_l2": 231})
    ck.run_computes()
    exp = {"sp_tesp": 0.94, "sp_filter_drop": 0.26, "sp_coil_drop": 0.11, "sp_tesp_pct": 188.0,
           "sp_filter_pct": 52.0, "sp_coil_pct": 22.0, "sp_supply_pct": 74.0, "sp_return_pct": 14.0, "air_cfm_ton": 350.0}
    vals = {k: round(ck.values.get(k), 3) if ck.values.get(k) is not None else None for k in exp}
    sev = {k: ck.evaluate(k)[0] for k in ("sp_tesp", "sp_tesp_pct", "sp_filter_pct", "pw_v_l1_l2")}
    out.append({"name": "split-ac-hp static pressure from the UA training diagram (rated 0.5 in.)",
                "template": "split-ac-hp", "inputs": {"values": {k: v for k, v in ck.values.items() if not k.startswith('sp_') or k in
                                                                ("sp_rated", "sp_return_duct", "sp_after_filter", "sp_unit_in", "sp_unit_out", "sp_after_coil")}},
                "expect_values": exp, "got_values": vals, "got_severity": sev,
                "matched_rules": [r["id"] for r, _ in ck.matched_rules()]})
    # 2. RTU circuit 1 of 2: undercharge-like readings, R-410A at 5,000 ft
    t = load_template("rtu-gas-electric")
    ck = Check(t, {"refrigerant": "R-410A", "phase": 3, "metering_device": "txv", "nominal_tons": 10,
                   "nameplate_volts_min": 414, "nameplate_volts_max": 506},
               {"site_elevation_ft": 5000},
               {"outdoor_db": 85, "pw_v_l1_l2": 470, "pw_v_l2_l3": 462, "pw_v_l1_l3": 455,
                "cs_psig[1]": 105, "cs_temp[1]": 62, "ce_temp[1]": 58, "cl_psig[1]": 330, "cl_temp[1]": 104, "cl_target_sc[1]": 10,
                "cs_psig[2]": 118, "cs_temp[2]": 52, "ce_temp[2]": 49, "cl_psig[2]": 360, "cl_temp[2]": 98, "cl_target_sc[2]": 10})
    ck.run_computes()
    keys = [k for k in ck.values if k.split("[")[0] in ("cs_sat", "cs_sh", "ce_sh", "cl_sat", "cl_sc", "pt_sh", "pt_sc", "pw_v_imbalance")]
    out.append({"name": "rtu-gas-electric two circuits, R-410A, 5,000 ft (repeat-group computes)",
                "template": "rtu-gas-electric",
                "got_values": {k: (round(ck.values[k], 2) if isinstance(ck.values[k], float) else ck.values[k]) for k in sorted(keys)},
                "top_pattern_rows_circuit_1": ck.pattern_scores(t["pattern_tables"][0]["id"], 1)[:3],
                "ranked_causes": ck.ranked_causes(),
                "matched_rules": [f"{r['id']}" + (f"[{i}]" if i else "") for r, i in ck.matched_rules()],
                "note": "Check that circuit 1 and circuit 2 compute independently and that pw_v_imbalance (non-repeat) is single."})
    return out


def main():
    cases = build_cases()
    have_cp = crosscheck_coolprop(cases)
    tcases = template_cases()
    fails = 0
    for c in cases:
        if c["expect"] is None:
            print(f"SKIP  {c['name']}: no independent expect (CoolProp missing)")
            continue
        ok = abs(c["got_reference_impl"] - c["expect"]) <= c["tolerance"]
        fails += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {c['name']}: got {c['got_reference_impl']} expect {c['expect']} +/- {c['tolerance']}")
    for c in tcases:
        if "expect_values" in c:
            for k, e in c["expect_values"].items():
                g = c["got_values"].get(k)
                ok = g is not None and abs(g - e) <= 0.01
                fails += not ok
                print(f"{'PASS' if ok else 'FAIL'}  {c['template']} {k}: got {g} expect {e}")
        print(f"INFO  {c['name']}: severity {c.get('got_severity')} rules {c['matched_rules']}")
        if "got_values" in c and "expect_values" not in c:
            print(f"      values {c['got_values']}")
    if "--write" in sys.argv:
        os.makedirs(os.path.dirname(GOLDEN), exist_ok=True)
        json.dump({"format": "fieldapp.golden-cases", "generated_by": "tools/reference_impl.py",
                   "psychrometric_crosscheck": "CoolProp HAPropsSI" if have_cp else "none",
                   "unit_cases": cases, "template_cases": tcases}, open(GOLDEN, "w"), indent=1)
        print("wrote", GOLDEN)
    print("failures:", fails)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
