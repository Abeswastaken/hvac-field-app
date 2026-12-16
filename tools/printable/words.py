"""Template wording helpers for the printable sheets: labels, conditions, condition tags, formula hints.

Ported from the phase 2 builder (build_pdfs.py: Ctx, cond_words, formula_hint) and the phase 3 component
patches (p3_components.py: scope stripping, "type not recorded", unit names), so tools/printable is
self-contained. Nothing here reads or prints target values or normal ranges.
"""
import re

SCOPE_FIELD = "jb_scope"


class Ctx:
    def __init__(self, t):
        self.t = t
        self.fields = {f["id"]: f for f in t.get("fields", [])}
        self.assets = {a["key"]: a for a in t.get("asset_fields", [])}
        self.comps = {c["role"]: c for c in t.get("components", []) or []}

    def label(self, name):
        if name.startswith("asset:"):
            a = self.assets.get(name[6:])
            return a["label"] if a else name[6:].replace("_", " ")
        f = self.fields.get(name)
        return f["label"] if f else name.replace("_", " ")

    def short(self, name, limit=26):
        if name.startswith("setting:"):
            return "site elevation" if "elevation" in name else name[8:].replace("_", " ")
        f = None if name.startswith("asset:") else self.fields.get(name)
        s = self.label(name)
        if len(s) > limit:
            s2 = re.sub(r"\s*\([^)]*\)", "", s).strip()
            if s2:
                s = s2
        if len(s) > limit and f and f.get("short_label") and len(f["short_label"]) <= limit + 6:
            return f["short_label"]
        if len(s) > limit:
            cut = s[:limit].rsplit(" ", 1)[0]
            s = (cut or s[:limit]).rstrip(",;:-/ ") + "…"
        return s

    def choice_label(self, name, value):
        src = self.assets.get(name[6:]) if name.startswith("asset:") else self.fields.get(name)
        for c in (src or {}).get("choices", []) or []:
            if c.get("value") == str(value):
                return c.get("label", str(value))
        return str(value)


# ---------------------------------------------------------------- conditions (phase 2 words)
def _base_words(ctx, c):
    if c is None:
        return ""
    if "all" in c:
        return " and ".join(_base_words(ctx, x) for x in c["all"])
    if "any" in c:
        return " or ".join(_base_words(ctx, x) for x in c["any"])
    if "not" in c:
        return "not (" + _base_words(ctx, c["not"]) + ")"
    name, op, v = c.get("field", ""), c.get("op"), c.get("value")
    base = name[6:] if name.startswith("asset:") else name
    if base.endswith("phase") and op == "eq" and str(v) in ("1", "3"):
        return f"{v}-phase"
    lab = ctx.short(name, 60)
    if isinstance(v, bool) and op in ("eq", "ne"):
        return lab if (v == (op == "eq")) else f"not: {lab}"
    if isinstance(v, list):
        vl = " / ".join(ctx.choice_label(name, x) for x in v)
    elif v is not None:
        vl = ctx.choice_label(name, v)
    else:
        vl = ""
    sym = {"gt": ">", "gte": "≥", "lt": "<", "lte": "≤"}
    if op in ("eq", "in"):
        return f"{lab}: {vl}"
    if op in ("ne", "not_in"):
        return f"{lab} not {vl}"
    if op in sym:
        return f"{lab} {sym[op]} {vl}"
    if op == "not_empty":
        return f"{lab} filled in"
    if op == "empty":
        return f"{lab} empty"
    return f"{lab} {str(op).replace('_', ' ')}"


# ---------------------------------------------------------------- conditions (phase 3: components)
def _refs_scope(c):
    if not isinstance(c, dict):
        return False
    if c.get("field") == SCOPE_FIELD:
        return True
    for k in ("all", "any"):
        if k in c:
            return all(_refs_scope(x) for x in c[k])
    return False


def strip_scope(c):
    """Drop the 'Units worked on this visit' parts of a condition; None if nothing is left."""
    if c is None or _refs_scope(c):
        return None
    for k in ("all", "any"):
        if k in c:
            rest = [strip_scope(x) for x in c[k]]
            rest = [x for x in rest if x is not None]
            if not rest:
                return None
            return rest[0] if len(rest) == 1 else {k: rest}
    return c


def leaves(c):
    if not isinstance(c, dict):
        return []
    out = []
    for k in ("all", "any"):
        for x in c.get(k, []):
            out += leaves(x)
    if "not" in c:
        out += leaves(c["not"])
    if "field" in c:
        out.append(c)
    return out


def _leaf_words(ctx, c):
    """Name the unit when a condition reads a unit's key: 'Unit type: Heat pump' -> 'Outdoor unit type: Heat pump'."""
    w = _base_words(ctx, c)
    name = c.get("field", "")
    key = name[6:] if name.startswith("asset:") else ""
    a = ctx.assets.get(key) if key else None
    comps = {x["role"]: x["label"] for x in ctx.t.get("components", []) or []}
    if not a or a.get("component") not in comps:
        return w
    unit, lab = comps[a["component"]], ctx.short(name, 60)
    if not w.startswith(lab) or unit.lower() in lab.lower():
        return w
    if lab.startswith("Unit "):
        return unit + w[4:]
    return f"{unit} {lab[:1].lower()}{lab[1:]}" + w[len(lab):]


def _type_is_words(ctx, c):
    xs = c.get("any") or []
    if len(xs) != 2:
        return None
    emp = [x for x in xs if x.get("op") == "empty"]
    hit = [x for x in xs if x.get("op") in ("eq", "in")]
    if len(emp) != 1 or len(hit) != 1 or emp[0].get("field") != hit[0].get("field"):
        return None
    return _leaf_words(ctx, hit[0]) + " (or type not recorded)"


def _phase_of_unit_words(c):
    vals = set()
    for b in c.get("any") or []:
        ph = [x for x in leaves(b) if x.get("field", "").endswith(".phase") and x.get("op") == "eq"]
        if "all" not in b or len(ph) != 1:
            return None
        vals.add(str(ph[0]["value"]))
    return f"{vals.pop()}-phase" if len(vals) == 1 else None


def cond_words(ctx, c):
    """Plain words for a show_if condition, with the scope parts dropped."""
    if c is None:
        return ""
    c = strip_scope(c)
    if c is None:
        return ""
    if "any" in c:
        w = _type_is_words(ctx, c) or _phase_of_unit_words(c)
        if w:
            return w
        return " or ".join(cond_words(ctx, x) for x in c["any"])
    if "all" in c:
        return " and ".join(w for w in (cond_words(ctx, x) for x in c["all"]) if w)
    return _leaf_words(ctx, c)


# ---------------------------------------------------------------- condition tags (short form + legend)
# (pattern on the condition words, tag, legend text or None to use the condition words)
TAG_RULES = [
    (r"^3-phase$", "3-ph", "3-phase unit or motor"),
    (r"^1-phase$", "1-ph", "single-phase unit or motor"),
    (r"motor type: PSC$", "PSC", "this section's motor type is PSC"),
    (r"drive: Belt$", "belt", "this section's drive is belt"),
    (r"Burner / venting type: Atmospheric \(natural draft\) or .*Burner / venting type: Induced draft", "atm/80%",
     "burner / venting type is atmospheric (natural draft) or induced draft, non-condensing (80%)"),
    (r"Burner / venting type: Atmospheric \(natural draft\)$", "atm", "burner / venting type is atmospheric (natural draft)"),
    (r"Burner / venting type: Condensing / sealed combustion \(90%\+\)$", "90%+",
     "burner / venting type is condensing / sealed combustion (90%+)"),
    (r"Metering device: Fixed orifice / piston / Capillary tube$", "fixed", "metering device is fixed orifice / piston / capillary tube"),
    (r"Metering device: TXV / EEV$", "TXV", "metering device is TXV / EEV"),
    (r"^Indoor unit type: Gas furnace .*\(or type not recorded\)$", "gas", None),
    (r"^Outdoor unit type: Heat pump$", "HP", None),
    (r"^Indoor unit type: Air handler .*Fan coil \(or type not recorded\)$", "AH/FC", None),
    (r"^Cooling type: DX, air-cooled condenser / DX, water / glycol-cooled and Cooling type: DX, air-cooled condenser$", "DX-air",
     "cooling type is DX, air-cooled condenser"),
    (r"^Cooling type: DX, air-cooled condenser / DX, water / glycol-cooled$", "DX", None),
    (r"^Cooling type: Chilled water \(CRAH\)$", "CHW", None),
    (r"^Cooling type: DX, water / glycol-cooled$", "DX-water", None),
    (r"^Box type: Walk-in freezer / Reach-in freezer$", "frz", None),
    (r"^Defrost type: Electric$", "elec-def", None),
    (r"^Defrost type not None$", "defrost", "defrost type is not None"),
    (r"^Head pressure control: Flooding valve", "flood", None),
    (r"^Bypass: Bypass fitted$", "bypass", None),
    (r"^Drive or spare not powered for 1 year or more$", "stored", None),
    (r"^Glycol: ", "glycol", None),
    (r"^Chiller type: Centrifugal, low-pressure refrigerant \(purge\)$", "LP-cent", None),
    (r"^Indoor unit position: Above the outdoor unit / Below the outdoor unit$", "lift", None),
    (r"^High-limit control type: Fixed dry bulb$", "fixed-DB", None),
]


class Tags:
    """Collects the condition tags used on one sheet, for the legend."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.used = {}      # tag -> legend text
        self.order = []
        self.auto = 0

    def tag(self, cond):
        w = cond_words(self.ctx, cond)
        if not w:
            return ""
        for pat, tag, legend in TAG_RULES:
            if re.search(pat, w, re.I):
                self._use(tag, legend or w)
                return tag
        for tg, lg in self.used.items():
            if lg == w:
                return tg
        self.auto += 1
        tg = f"c{self.auto}"
        self._use(tg, w)
        return tg

    def _use(self, tag, legend):
        if tag not in self.used:
            self.used[tag] = legend
            self.order.append(tag)
        elif self.used[tag] != legend and legend not in self.used[tag].split(" | "):
            self.used[tag] += " | " + legend

    def legend(self):
        return [(t, self.used[t]) for t in self.order]


# ---------------------------------------------------------------- formula hints (no targets)
def _arg_name(ctx, a, names):
    if isinstance(a, (int, float)):
        return "%g" % a
    if names and a in names:
        return names[a]
    if "|" in a:
        return " (or ".join(_arg_name(ctx, p, names) for p in a.split("|")) + ")" * a.count("|")
    if "+" in a:
        return "(" + " + ".join(_arg_name(ctx, p, names) for p in a.split("+")) + ")"
    if a in ("dew", "bubble", "mid", "W", "kW"):
        return a
    if a.startswith("setting:"):
        return ctx.short(a)
    f = None if a.startswith("asset:") else ctx.fields.get(a)
    if f and f.get("short_label"):
        return f["short_label"]
    return ctx.short(a, 34)


def _common_prefix_names(ctx, args, names):
    plain = []
    for a in args:
        if isinstance(a, str) and a in ctx.fields and not (names and a in names) and a not in plain:
            plain.append(a)
    if len(plain) < 2:
        return names
    labs = [re.sub(r"\s*\([^)]*\)", "", ctx.fields[a]["label"]).strip().split() for a in plain]
    n = 0
    while all(len(l) > n + 1 for l in labs) and len({l[n].lower().rstrip(":") for l in labs}) == 1:
        n += 1
    if n < 2:
        return names
    out = dict(names or {})
    for a, l in zip(plain, labs):
        out[a] = " ".join(l[n:])
    return out


def formula_hint(ctx, f, names=None):
    comp = f.get("compute") or {}
    fn, args = comp.get("fn"), comp.get("args", [])
    names = _common_prefix_names(ctx, args, names)
    w = [_arg_name(ctx, a, names) for a in args]

    def g(i):
        return w[i] if i < len(w) else "?"

    table = {
        "difference": lambda: f"= {g(0)} − {g(1)}",
        "abs_difference": lambda: f"= |{g(0)} − {g(1)}|",
        "sum": lambda: "= " + " + ".join(w),
        "ratio_pct": lambda: f"= |{g(0)}| ÷ |{g(1)}| × 100",
        "deviation_pct": lambda: f"= ({g(0)} − {g(1)}) ÷ {g(1)} × 100",
        "abs_deviation_pct": lambda: f"= |{g(0)} − {g(1)}| ÷ {g(1)} × 100",
        "sat_temp": lambda: (f"= midpoint of dew and bubble temps of {g(0)}, P-T at site elev." if g(1) == "mid"
                             else f"= sat. temp of {g(0)} ({g(1)}), P-T at site elev."),
        "superheat": lambda: f"= {g(1)} − sat. temp of {g(0)} (dew)",
        "subcooling": lambda: f"= sat. temp of {g(0)} (bubble) − {g(1)}",
        "imbalance_pct": lambda: "= max deviation from avg of the 3 ÷ avg × 100",
        "tesp": lambda: f"= {g(0)} − {g(1)} (inlet reads −: add, ignore signs; both +: subtract)",
        "cfm_per_ton": lambda: f"= {g(0)} ÷ {g(1)}",
        "expected_amps_resistive": lambda: (f"= {g(0)} × ({g(1)} ÷ {g(4)})² ÷ {g(1)} (1-ph), ÷ (1.732 × V) (3-ph)"
                                            if len(w) > 4 else f"= {g(0)} ÷ {g(1)} (1-ph), ÷ (1.732 × V) (3-ph)"),
        "max_ratio_pct": lambda: f"= highest of {', '.join(w[:-1])} ÷ {g(len(w) - 1)} × 100",
        "gas_input_clocked": lambda: f"= 3,600 × {g(0)} × {g(2)} ÷ {g(1)}",
        "linear_derate": lambda: f"= {g(0)} − {g(3)} × ({g(1)} − {g(2)}), when {g(1)} > {g(2)}",
        "heat_strip_cfm": lambda: f"= {g(0)} × {g(1)} (× 1.732 3-ph) × 3.412 ÷ (1.08 × density ratio × {g(3)})",
        "transformer_load_pct": lambda: f"= {g(0)} × {g(1)} ÷ {g(2)} × 100",
        "hydronic_fill_psig": lambda: f"= {g(0)} ÷ 2.31 + 4",
        "max_operating_psig_for_relief": lambda: f"= {g(0)} − 10% (at least 5 psi)",
        "dc_bus_expected": lambda: f"= 1.414 × {g(0)}",
        "bpi_min_draft_pa": lambda: f"= BPI minimum draft for {g(0)}",
        "psy_dewpoint": lambda: f"= dew point from {g(0)} and {g(1)}",
        "psy_rh_from_wb": lambda: f"= RH from {g(0)} and {g(1)} at site elev.",
        "psy_enthalpy": lambda: f"= enthalpy from {g(0)} and {g(1)}",
        "scale": lambda: f"= {g(0)} × {g(1)}",
        "abs_plus": lambda: f"= |{g(0)}| + {g(1)}",
        "table_lookup_2d": lambda: f"= table look-up at {g(1)} and {g(2)}",
    }
    return table[fn]() if fn in table else f"= {fn}(" + ", ".join(w) + ")"


def is_trend(f):
    vals = sorted(str(c.get("value")) for c in f.get("choices", []) or [])
    return vals == ["high", "low", "normal"]


def choice_labels(f):
    return [str(c.get("label", c.get("value"))) for c in f.get("choices", []) or []]
