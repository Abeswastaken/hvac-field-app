"""Shared helpers and section factories for the field app checklist templates.

Every template is assembled from these factories so the same reading has the
same id, label, unit, target and source everywhere. build_templates.py defines
the templates and writes checklists/*.json and checklists/*.md.
"""
import copy

T, C, O = "troubleshooting", "comprehensive", "operational"
ALL = [T, C, O]
TC = [T, C]
CO = [C, O]

MODES = [
    {"id": T, "title": "Troubleshooting", "description": "Complaint-driven. Power, controls and the readings that narrow the fault, plus steps taken and most likely fault."},
    {"id": C, "title": "Comprehensive", "description": "Full inspection / PM / startup. Every section."},
    {"id": O, "title": "Operational", "description": "Quick running check: key electrical, airflow and refrigerant or combustion readings."},
]

# ---------- conditions ----------
def cond(field, op, value=None):
    c = {"field": field, "op": op}
    if value is not None:
        c["value"] = value
    return c
def eq(f, v): return cond(f, "eq", v)
def ne(f, v): return cond(f, "ne", v)
def gt(f, v): return cond(f, "gt", v)
def gte(f, v): return cond(f, "gte", v)
def lt(f, v): return cond(f, "lt", v)
def lte(f, v): return cond(f, "lte", v)
def isin(f, v): return cond(f, "in", v)
def filled(f): return cond(f, "not_empty")
def above(f): return cond(f, "above_target")
def below(f): return cond(f, "below_target")
def outt(f): return cond(f, "out_of_target")
def AND(*c): return {"all": list(c)}
def OR(*c): return {"any": list(c)}
def NOT(c): return {"not": c}

PH3 = eq("asset:phase", "3")
PH1 = eq("asset:phase", "1")

# ---------- targets ----------
def tgt(kind, text, status, refs=None, **kw):
    t = {"kind": kind, "text": text, "status": status}
    if refs:
        t["refs"] = list(refs)
    t.update({k: v for k, v in kw.items() if v is not None})
    return t

def info(text, status="practice", refs=None, **kw):
    return tgt("info", text, status, refs, **kw)

def ex(text, ref=None, mn=None, mx=None):
    e = {"text": text}
    if mn is not None: e["min"] = mn
    if mx is not None: e["max"] = mx
    if ref: e["ref"] = ref
    return e

def band(severity, text, mn=None, mx=None):
    b = {"severity": severity, "text": text}
    if mn is not None: b["min"] = mn
    if mx is not None: b["max"] = mx
    return b

# ---------- standard asset attributes ----------
CH = lambda *pairs: [{"value": v, "label": l} for v, l in pairs]
ASSET_FIELDS = {
    "phase": {"label": "Phase", "type": "choice", "choices": CH(("1", "Single phase"), ("3", "Three phase")), "ocr_keys": ["PH", "PHASE"]},
    "hz": {"label": "Frequency", "type": "number", "unit": "Hz", "ocr_keys": ["HZ"]},
    "nameplate_volts": {"label": "Rated voltage (lower rating if dual, e.g. 208 of 208/230)", "type": "number", "unit": "V", "ocr_keys": ["VOLTS", "V", "VOLTAGE"]},
    "nameplate_volts_high": {"label": "Upper rated voltage if dual-rated (e.g. 230)", "type": "number", "unit": "V"},
    "nameplate_volts_min": {"label": "Minimum operating voltage (from tag; else rated -10%)", "type": "number", "unit": "V", "ocr_keys": ["MIN VOLTS", "VOLTAGE RANGE MIN"]},
    "nameplate_volts_max": {"label": "Maximum operating voltage (from tag; else upper rating +10%)", "type": "number", "unit": "V", "ocr_keys": ["MAX VOLTS", "VOLTAGE RANGE MAX"]},
    "mca": {"label": "Minimum circuit ampacity (MCA)", "type": "number", "unit": "A", "ocr_keys": ["MCA", "MIN CKT AMPS", "MIN. CIRCUIT AMPACITY"]},
    "mocp": {"label": "Max overcurrent protection (MOCP / max fuse)", "type": "number", "unit": "A", "ocr_keys": ["MOCP", "MOP", "MAX FUSE", "MAX OCPD", "MAX BREAKER"]},
    "refrigerant": {"label": "Refrigerant", "type": "refrigerant", "ocr_keys": ["REFRIGERANT", "REFRIG", "REFRIG."]},
    "factory_charge_lb": {"label": "Factory charge (per circuit)", "type": "number", "unit": "lb", "per_instance_of": "circuit", "ocr_keys": ["CHARGE", "FACTORY CHARGE", "LBS", "OZ"]},
    "nominal_tons": {"label": "Nominal cooling capacity", "type": "number", "unit": "tons"},
    "rated_tesp": {"label": "Rated / design external static pressure", "type": "number", "unit": "in. w.c.", "ocr_keys": ["ESP", "EXT. STATIC", "MAX EXT STATIC"]},
    "compressor_count": {"label": "Number of compressors", "type": "integer"},
    "circuit_count": {"label": "Number of refrigerant circuits", "type": "integer"},
    "compressor_model": {"label": "Compressor model", "type": "text", "per_instance_of": "compressor"},
    "compressor_serial": {"label": "Compressor serial", "type": "text", "per_instance_of": "compressor"},
    "compressor_rla": {"label": "Compressor RLA", "type": "number", "unit": "A", "per_instance_of": "compressor", "ocr_keys": ["RLA", "R.L.A.", "COMP RLA"]},
    "compressor_lra": {"label": "Compressor LRA", "type": "number", "unit": "A", "per_instance_of": "compressor", "ocr_keys": ["LRA", "L.R.A."]},
    "crankcase_heater_w": {"label": "Crankcase heater rating", "type": "number", "unit": "W", "per_instance_of": "compressor"},
    "metering_device": {"label": "Metering device", "type": "choice", "per_instance_of": "circuit", "choices": CH(("txv", "TXV"), ("eev", "EEV"), ("fixed", "Fixed orifice / piston"), ("captube", "Capillary tube"), ("axv", "Automatic expansion valve"))},
    "application": {"label": "Refrigeration application", "type": "choice", "choices": CH(("ac", "Air conditioning / heat pump"), ("medium_temp", "Medium temp (cooler, about 40 to 0 F evaporator)"), ("low_temp", "Low temp (freezer, about 0 to -40 F evaporator)"))},
    "system_type": {"label": "System type", "type": "choice", "choices": CH(("ac", "Cooling only"), ("heat_pump", "Heat pump"))},
    "aux_heat_kw": {"label": "Electric / auxiliary heat", "type": "number", "unit": "kW", "ocr_keys": ["KW", "HEATER KW"]},
    "transformer_va": {"label": "Control transformer rating", "type": "number", "unit": "VA", "ocr_keys": ["VA"]},
    "fuel": {"label": "Fuel", "type": "choice", "choices": CH(("ng", "Natural gas"), ("lp", "LP / propane"))},
    "heat_type": {"label": "Burner / venting type", "type": "choice", "choices": CH(("atmospheric", "Atmospheric (natural draft)"), ("induced", "Induced draft, non-condensing (80%)"), ("condensing", "Condensing / sealed combustion (90%+)"), ("power", "Power burner"))},
    "input_btuh": {"label": "Rated input", "type": "number", "unit": "Btu/h", "ocr_keys": ["INPUT", "INPUT BTUH", "BTU/HR INPUT"]},
    "temp_rise_min": {"label": "Rating plate temperature rise, minimum", "type": "number", "unit": "F", "ocr_keys": ["TEMP RISE", "AIR TEMP RISE"]},
    "temp_rise_max": {"label": "Rating plate temperature rise, maximum", "type": "number", "unit": "F"},
    "gas_inlet_min_inwc": {"label": "Gas inlet pressure, minimum (rating plate)", "type": "number", "unit": "in. w.c.", "ocr_keys": ["MIN INLET", "MIN SUPPLY PRESS"]},
    "gas_inlet_max_inwc": {"label": "Gas inlet pressure, maximum (rating plate)", "type": "number", "unit": "in. w.c.", "ocr_keys": ["MAX INLET", "MAX SUPPLY PRESS"]},
    "manifold_high_inwc": {"label": "Manifold pressure, high fire / single stage (spec at this altitude)", "type": "number", "unit": "in. w.c.", "ocr_keys": ["MANIFOLD", "MANIFOLD PRESS"]},
    "manifold_low_inwc": {"label": "Manifold pressure, low fire (spec at this altitude)", "type": "number", "unit": "in. w.c."},
    "flame_control": {"label": "Ignition / flame control", "type": "choice", "choices": CH(("wr_50e47", "White-Rodgers 50E47 universal HSI"), ("hon_s8610u", "Honeywell/Resideo S8610U (intermittent pilot)"), ("lennox_surelight", "Lennox SureLight"), ("other", "Other (enter spec)"))},
    "relief_valve_psig": {"label": "Relief valve setting", "type": "number", "unit": "psig"},
    "mawp_psig": {"label": "Boiler MAWP", "type": "number", "unit": "psig", "ocr_keys": ["MAWP", "MAX W.P."]},
    "static_height_ft": {"label": "Static height, fill point to top of system", "type": "number", "unit": "ft"},
    "motor_hp": {"label": "Motor horsepower", "type": "number", "unit": "hp", "ocr_keys": ["HP"]},
    "motor_fla": {"label": "Motor FLA", "type": "number", "unit": "A", "ocr_keys": ["FLA", "F.L.A."]},
    "motor_volts": {"label": "Motor rated voltage", "type": "number", "unit": "V"},
    "motor_rpm": {"label": "Motor rated speed", "type": "number", "unit": "rpm", "ocr_keys": ["RPM"]},
    "drive_model": {"label": "Drive model", "type": "text"},
    "drive_rated_amps": {"label": "Drive rated output current", "type": "number", "unit": "A"},
    "chiller_type": {"label": "Chiller type", "type": "choice", "choices": CH(("scroll", "Scroll"), ("screw", "Screw"), ("centrifugal_lp", "Centrifugal, low-pressure refrigerant (purge)"), ("centrifugal_hp", "Centrifugal, positive-pressure"), ("recip", "Reciprocating"))},
    "indoor_phase": {"label": "Indoor unit phase", "type": "choice", "choices": CH(("1", "Single phase"), ("3", "Three phase"))},
    "indoor_volts": {"label": "Indoor unit rated voltage (lower rating if dual)", "type": "number", "unit": "V"},
    "indoor_volts_min": {"label": "Indoor unit minimum operating voltage (from tag; else rated -10%)", "type": "number", "unit": "V"},
    "indoor_volts_max": {"label": "Indoor unit maximum operating voltage (from tag; else upper rating +10%)", "type": "number", "unit": "V"},
    "indoor_mocp": {"label": "Indoor unit MOCP / max fuse", "type": "number", "unit": "A"},
    "climate_zone": {"label": "ASHRAE climate zone", "type": "text"},
    "box_setpoint_f": {"label": "Box design temperature", "type": "number", "unit": "F"},
    "defrost_type": {"label": "Defrost type", "type": "choice", "choices": CH(("off_cycle", "Off-cycle / air"), ("electric", "Electric"), ("hot_gas", "Hot gas"), ("none", "None"))},
}
# motor FLA keys are added per motor prefix by the motor factory


class Builder:
    def __init__(self, tid, title, equipment_types, description, version="1.0.0"):
        self.t = {
            "format": "fieldapp.template", "schema_version": "1.0.0",
            "id": tid, "version": version, "title": title,
            "equipment_types": equipment_types, "description": description,
            "extends": None, "manufacturer": None, "units_system": "IP",
            "asset_fields": [], "modes": copy.deepcopy(MODES),
            "sections": [], "fields": [], "rules": [], "pattern_tables": [],
            "known_issues": [], "manufacturer_notes": [], "references": [],
        }
        self.fids = set()
        self.extra_assets = {}

    # field
    def f(self, fid, label, type="number", unit=None, **kw):
        if fid in self.fids:
            raise ValueError(f"{self.t['id']}: duplicate field {fid}")
        self.fids.add(fid)
        d = {"id": fid, "label": label, "type": type}
        if unit: d["unit"] = unit
        for k in ["short_label", "decimals", "choices", "modes", "required_in", "show_if", "compute", "auto_from",
                  "asset_link", "target", "help", "safety", "source_refs", "tags", "report"]:
            if kw.get(k) is not None:
                d[k] = kw[k]
        bad = set(kw) - {"short_label", "decimals", "choices", "modes", "required_in", "show_if", "compute", "auto_from",
                         "asset_link", "target", "help", "safety", "source_refs", "tags", "report"}
        if bad:
            raise ValueError(f"unknown field keys {bad}")
        self.t["fields"].append(d)
        return fid

    def comp(self, fid, label, fn, args, unit=None, **kw):
        return self.f(fid, label, "computed", unit, compute={"fn": fn, "args": list(args)}, **kw)

    def sec(self, sid, title, modes, fields, **kw):
        s = {"id": sid, "title": title, "modes": list(modes), "fields": list(fields)}
        for k in ["description", "group", "repeat", "show_if"]:
            if kw.get(k) is not None:
                s[k] = kw[k]
        self.t["sections"].append(s)
        return sid

    def rule(self, rid, title, when, status, checks=None, causes=None, refs=None, notes=None):
        r = {"id": rid, "title": title, "when": when, "status": status}
        if checks: r["suggest_checks"] = checks
        if causes: r["possible_causes"] = causes
        if refs: r["refs"] = refs
        if notes: r["notes"] = notes
        self.t["rules"].append(r)

    def issue(self, iid, title, text, status, refs=None, make=None, models=None):
        k = {"id": iid, "title": title, "text": text, "status": status}
        if make or models:
            k["applies_to"] = {}
            if make: k["applies_to"]["make"] = make
            if models: k["applies_to"]["models"] = models
        if refs: k["refs"] = refs
        self.t["known_issues"].append(k)

    def mnote(self, make, text, status, refs=None, models=None):
        n = {"make": make, "text": text, "status": status}
        if models: n["models"] = models
        if refs: n["refs"] = refs
        self.t["manufacturer_notes"].append(n)

    def add_asset(self, key, **d):
        self.extra_assets[key] = d

    def finish(self, status_note):
        t = self.t
        t["status_note"] = status_note
        # collect asset keys
        keys = []
        def scan(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "asset_link" and isinstance(v, str):
                        keys.append(v)
                    scan(v)
            elif isinstance(o, list):
                for v in o: scan(v)
            elif isinstance(o, str) and o.startswith("asset:"):
                keys.append(o[6:])
        scan(t["fields"]); scan(t["sections"]); scan(t["rules"]); scan(t.get("known_issues", []))
        for s in t["sections"]:
            c = (s.get("repeat") or {}).get("count_from_asset")
            if c:
                keys.append(c)
        seen = []
        for k in keys:
            if k not in seen:
                seen.append(k)
        af = []
        for k in seen:
            d = self.extra_assets.get(k) or ASSET_FIELDS.get(k)
            if d is None:
                raise ValueError(f"{t['id']}: asset key {k} not defined")
            af.append({"key": k, **d})
        t["asset_fields"] = af
        # collect refs
        refs = set()
        def rscan(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ("refs", "source_refs") and isinstance(v, list):
                        refs.update(v)
                    elif k == "ref" and isinstance(v, str):
                        refs.add(v)
                    else:
                        rscan(v)
            elif isinstance(o, list):
                for v in o: rscan(v)
        rscan(t)
        t["references"] = sorted(refs)
        # integrity: every section field exists once
        fids = [f["id"] for f in t["fields"]]
        used = [x for s in t["sections"] for x in s["fields"]]
        dup = {x for x in used if used.count(x) > 1}
        if dup: raise ValueError(f"{t['id']}: fields in more than one section: {dup}")
        missing = set(used) - set(fids)
        if missing: raise ValueError(f"{t['id']}: section references unknown fields {missing}")
        orphan = set(fids) - set(used)
        if orphan: raise ValueError(f"{t['id']}: fields not in any section: {orphan}")
        return t


# =====================================================================
# Section factories
# =====================================================================

def sec_job(b, heating=False, cooling=True):
    f = []
    f.append(b.f("visit_type", "Visit type", "choice", choices=CH(("service", "Service call"), ("pm", "Preventive maintenance"), ("startup", "Startup / commissioning"), ("followup", "Follow-up"), ("other", "Other"))))
    f.append(b.f("complaint", "Complaint / reason for call", "longtext", modes=TC, required_in=[T]))
    f.append(b.f("status_on_arrival", "Unit status on arrival", "choice", choices=CH(("running", "Running"), ("off", "Off, no call"), ("off_call", "Off with a call present"), ("tripped", "Tripped on a safety"), ("locked_out", "Locked out by control"), ("unknown", "Unknown"))))
    f.append(b.f("alarms_on_arrival", "Alarm / fault codes on arrival", "text", short_label="Codes on arrival"))
    f.append(b.f("outdoor_db", "Outdoor air temperature", "number", "F", decimals=1, short_label="OAT",
                 help="Shaded dry bulb near the unit's air inlet. Used for condenser split, charging limits and draft."))
    f.append(b.f("space_temp", "Space temperature", "number", "F", decimals=1, modes=TC))
    f.append(b.f("space_setpoint", "Thermostat / BAS setpoint", "number", "F", decimals=1, modes=TC))
    return b.sec("job", "Job and conditions", ALL, f)


def volt_target(asset="nameplate_volts"):
    return [
        tgt("relative", "Within the nameplate minimum/maximum operating voltage. If the tag does not print a range, the app pre-fills rated -10% / upper rating +10% (NEMA MG 1 motor tolerance).",
            "verified", ["A1", "A1-compressor"], min_from=f"asset:{asset}_min", max_from=f"asset:{asset}_max",
            examples=[ex("Copeland PFV (208-230/1/60) compressors: 197-253 V under maximum load", "A1-compressor", 197, 253),
                      ex("Tecumseh dual-rated 208-230/1/60: 187-254 V (codes DA, NA) or 197-254 V (XD, XN)", "A1-compressor", 187, 254),
                      ex("ANSI C84.1 Range A service voltage, 480 V system: 456-504 V", "A2", 456, 504),
                      ex("ANSI C84.1 Range A service voltage, 240 V system: 228-252 V", "A2", 228, 252)]),
    ]


def sec_power(b, prefix="pw", title="Incoming power (at unit disconnect)", phase_field=None, modes=ALL, vfd=False, volt_asset="nameplate_volts", mocp_asset="mocp"):
    """Supply voltage at the unit, voltage imbalance and protection. phase_field: condition for 3-phase legs."""
    p = prefix
    three = phase_field if phase_field is not None else PH3
    safety = "Verify absence of voltage with a rated tester checked on a known live source before and after (live-dead-live) before touching terminals."
    f = []
    vt = volt_target(volt_asset) if not vfd else [
        tgt("relative", "ABB ACH580/ACS580: 208-240 V or 380-480 V supply, +10% / -15% of nominal. Enter the drive's nominal supply voltage as rated voltage.",
            "verified", ["E1a"], relative_to=f"asset:{volt_asset}", min_pct=-15, max_pct=10)]
    f.append(b.f(f"{p}_v_l1_l2", "Voltage L1-L2 (running)", "number", "V", decimals=0, target=vt, short_label="V L1-L2",
                 help="Measure at the load side of the disconnect with the unit running at full load (all stages called).", safety=safety))
    f.append(b.f(f"{p}_v_l2_l3", "Voltage L2-L3 (running)", "number", "V", decimals=0, target=vt, show_if=three, short_label="V L2-L3"))
    f.append(b.f(f"{p}_v_l1_l3", "Voltage L1-L3 (running)", "number", "V", decimals=0, target=vt, show_if=three, short_label="V L1-L3"))
    f.append(b.comp(f"{p}_v_imbalance", "Voltage imbalance", "imbalance_pct", [f"{p}_v_l1_l2", f"{p}_v_l2_l3", f"{p}_v_l1_l3"], "%",
                    decimals=1, show_if=three, short_label="V imbalance",
                    target=tgt("max", "NEMA: % unbalance = max deviation from average / average x 100; above 1% motors need derating; do not operate above 5%. Trane Foundation RTU limit 2%. Use the equipment IOM limit where given.",
                               "verified", ["A3"], max=2,
                               bands=[band("ok", "1% or less", mx=1), band("watch", "Above 1%: NEMA motor derating applies", 1, 2),
                                      band("alert", "Above 2% (Trane RTU limit); check supply and connections", 2, 5),
                                      band("critical", "Above 5%: NEMA does not recommend operating", 5)])))
    f.append(b.f(f"{p}_v_l1_g", "Voltage L1-ground", "number", "V", modes=[C], show_if=None,
                 help="Leg-to-ground readings show a corner-grounded or high-leg delta service; matters for VFDs and single-phase loads.",
                 target=info("For context only.")))
    f.append(b.f(f"{p}_v_l2_g", "Voltage L2-ground", "number", "V", modes=[C], target=info("For context only.")))
    f.append(b.f(f"{p}_v_l3_g", "Voltage L3-ground", "number", "V", modes=[C], show_if=three, target=info("For context only.")))
    f.append(b.f(f"{p}_v_drop_start", "Lowest voltage during compressor/motor start", "number", "V", modes=[T],
                 help="Min/max capture on the meter while the largest motor starts.",
                 target=info("No numeric limit verified in this pass; compare with the running reading and the nameplate minimum.", "unverified")))
    f.append(b.f(f"{p}_ocpd_a", "Breaker / fuse size feeding the unit", "number", "A", modes=[C],
                 target=tgt("relative", "Not larger than the nameplate MOCP / max fuse.", "practice", max_from=f"asset:{mocp_asset}")))
    f.append(b.f(f"{p}_disconnect_ok", "Disconnect, fuses and lugs: no heat damage, tight", "passfail", modes=TC))
    f.append(b.f(f"{p}_ground_ok", "Equipment ground conductor landed and tight", "passfail", modes=[C],
                 target=info("No universal ohm limit was found. Under load, neutral-to-ground of about 2 V or less is typical (not pass/fail); 0 V N-G under load suggests an improper downstream bond.", "secondary", ["A12"])))
    b.sec(f"{p}_power", title, modes, f)
    b.rule(f"{p}_r_volt_range", "Supply voltage outside the nameplate range", OR(outt(f"{p}_v_l1_l2"), outt(f"{p}_v_l2_l3"), outt(f"{p}_v_l1_l3")),
           "verified", checks=["Measure at the service / panel to see whether the drop is in the building or the utility supply",
                               "Check for loose or heat-damaged lugs and undersized or long feeders",
                               "Confirm the transformer tap / utility voltage before condemning components"],
           causes=["Utility supply voltage", "Voltage drop in feeders or connections", "Wrong transformer tap"], refs=["A1", "A2"],
           notes="Running outside the nameplate range voids the motor tolerance assumption (NEMA MG 1 +/-10%).")
    b.rule(f"{p}_r_v_imb", "Voltage imbalance above 2%", gt(f"{p}_v_imbalance", 2), "verified",
           checks=["Re-measure all three legs at the panel and at the unit", "Check each phase connection and fuse for heat or high resistance",
                   "If the imbalance is at the service, it is a utility issue: document readings"],
           causes=["Loose / corroded connection on one leg", "Uneven single-phase loads on the building service", "Utility supply"], refs=["A3", "A4"],
           notes="Current imbalance on motors typically runs several times the voltage imbalance (Trane: 2% voltage can mean up to 20% current).")
    return f


def sec_control_power(b, vdc=False):
    f = []
    if not vdc:
        f.append(b.f("ctl_xfmr_va", "Control transformer VA", "number", "VA", modes=[C], asset_link="transformer_va",
                     target=info("A single NEC/UL Class 2 source at 24 V is limited to 100 VA.", "secondary", ["A5-NEC"])))
        f.append(b.f("ctl_v_primary", "Transformer primary voltage", "number", "V", modes=[C],
                     target=info("Confirm the primary tap matches the measured supply voltage.")))
        f.append(b.f("ctl_v_rc", "Control voltage R-C (secondary)", "number", "VAC", decimals=1, short_label="24 V R-C",
                     help="At the unit control board / terminal strip with the system calling.",
                     target=tgt("manufacturer", "Device-specific. Example: Resideo FocusPRO N100 thermostat 20-30 VAC. The app uses 20-30 VAC as a soft (watch) flag until the tech enters the control's own range.",
                                "verified", ["A5"], min=20, max=30, severity_when_out="watch",
                                examples=[ex("Resideo/Honeywell FocusPRO N100: 24 VAC nominal, 20-30 VAC", "A5", 20, 30)])))
        f.append(b.f("ctl_v_coil", "Voltage at contactor coil during a call", "number", "VAC", decimals=1, modes=TC,
                     target=info("Should be within the coil's rated range (contactor data sheet); no general value verified.", "unverified", ["A9"])))
        f.append(b.f("ctl_amps", "Transformer secondary current", "number", "A", decimals=2, modes=[C, T]))
        f.append(b.comp("ctl_load_pct", "Transformer load", "transformer_load_pct", ["ctl_amps", "ctl_v_rc", "ctl_xfmr_va"], "%", decimals=0, modes=[C, T],
                        target=tgt("max", "At or below the transformer's VA rating.", "practice", max=100)))
        f.append(b.f("ctl_fuse_ok", "Control fuse / breaker intact", "passfail", modes=TC))
        f.append(b.f("ctl_calls", "Calls confirmed at unit terminals", "multichoice", modes=[T],
                     choices=CH(("g", "G"), ("y1", "Y1"), ("y2", "Y2"), ("w1", "W1"), ("w2", "W2"), ("ob", "O/B"), ("bas", "BAS enable"))))
        f.append(b.f("ctl_safety_open", "Safety or limit found open (which)", "text", modes=[T]))
    else:
        f.append(b.f("ctl_aux_24vdc", "Drive auxiliary 24 VDC output", "number", "VDC", decimals=1,
                     target=info("Nominal 24 VDC; the drive's own tolerance was not verified in this pass.", "unverified")))
        f.append(b.f("ctl_run_enable", "Run enable / interlock input present", "passfail", modes=TC))
        f.append(b.f("ctl_sto", "Safe torque off (STO) inputs closed / healthy", "passfail", modes=TC))
        f.append(b.f("ctl_ref_signal", "Speed reference signal at drive", "text", modes=TC, help="e.g. 0-10 V, 4-20 mA or BACnet value, and what the drive displays for it."))
        f.append(b.f("ctl_ext_24v_supply", "External 120/24 VAC interlock circuit voltage (if used)", "number", "V", modes=[C]))
    b.sec("ctl_power", "Low voltage / control power", ALL, f)
    if not vdc:
        b.rule("ctl_r_low", "Control voltage low", below("ctl_v_rc"), "practice",
               checks=["Check transformer primary voltage and tap", "Measure transformer load; disconnect loads one at a time to find a shorted coil or valve",
                       "Check for voltage drop across safeties and long thermostat wire runs"],
               causes=["Overloaded or failing transformer", "Wrong primary tap / low supply voltage", "Partial short in a control load"])
    return f


def sec_static(b, layout="furnace", cooling=True, modes=ALL):
    """layout 'furnace' = split system with external filter and coil on the furnace/air handler (training diagram);
    'packaged' = RTU/AHU readings at the unit's duct connections."""
    f = []
    f.append(b.f("sp_rated", "Rated / design external static", "number", "in. w.c.", decimals=2, asset_link="rated_tesp",
                 help="From the nameplate, IOM or fan table at the airflow you expect. Typical residential fan rating 0.5 in. w.c.; commercial units use the fan table.",
                 target=info("Typical residential rating 0.5 in. w.c.; RTUs/AHUs use the nameplate or fan-table external static.", "secondary", ["B5"])))
    help_sign = "Enter the sign the manometer shows (supply side +, return side -)."
    if layout == "furnace":
        f.append(b.f("sp_return_duct", "Return duct, upstream of filter", "number", "in. w.c.", decimals=2, modes=TC, help="Training diagram point: -.07. " + help_sign))
        f.append(b.f("sp_after_filter", "Return, after filter (before equipment)", "number", "in. w.c.", decimals=2, modes=TC, help="Training diagram point: -.33."))
        f.append(b.f("sp_unit_in", "Equipment inlet (blower compartment)", "number", "in. w.c.", decimals=2, short_label="Return SP",
                     help="Training diagram point: -.46. TESP reading, return side."))
        f.append(b.f("sp_unit_out", "Equipment outlet (before coil)", "number", "in. w.c.", decimals=2, short_label="Supply SP",
                     help="Training diagram point: +.48. TESP reading, supply side. If the coil is inside the cabinet, read after the coil and leave 'after coil' empty."))
        f.append(b.f("sp_after_coil", "Supply plenum, after coil", "number", "in. w.c.", decimals=2, modes=TC, help="Training diagram point: +.37."))
        f.append(b.comp("sp_tesp", "Total external static (TESP)", "tesp", ["sp_unit_out", "sp_unit_in"], "in. w.c.", decimals=2, short_label="TESP",
                        target=tgt("relative", "At or below rated TESP (NCI). Training example: .48 + .46 = .94. See TESP % of rated for the graded check.", "secondary", ["B5", "TS-SP-DIAGRAM"],
                                   relative_to="sp_rated", max_pct=0, severity_when_out="watch")))
        f.append(b.comp("sp_filter_drop", "Filter pressure drop", "difference", ["sp_return_duct", "sp_after_filter"], "in. w.c.", decimals=2, modes=TC,
                        target=tgt("max", "Filter makers' recommended final (change-out) resistance: 1.0 in. w.g. (AAF PerfectPleat, Camfil AP-Thirteen). A residential system blows its budget long before that; see filter % of rated.", "verified", ["B6"], max=1.0)))
        f.append(b.comp("sp_coil_drop", "Coil pressure drop", "difference", ["sp_unit_out", "sp_after_coil"], "in. w.c.", decimals=2, modes=TC,
                        target=info("Compare with the coil maker's wet/dry pressure drop at the measured airflow.")))
        f.append(b.comp("sp_filter_pct", "Filter drop, % of rated TESP", "ratio_pct", ["sp_filter_drop", "sp_rated"], "%", decimals=0, modes=TC,
                        target=tgt("max", "Budget: filter 20% of rated TESP (NCI, matches the training sheet).", "secondary", ["B5", "TS-SP-BUDGET"], max=20)))
        f.append(b.comp("sp_coil_pct", "Coil drop, % of rated TESP", "ratio_pct", ["sp_coil_drop", "sp_rated"], "%", decimals=0, modes=TC,
                        target=tgt("max", "Budget: cooling coil 40% of rated TESP (NCI, matches the training sheet).", "secondary", ["B5", "TS-SP-BUDGET"], max=40)))
        f.append(b.comp("sp_supply_pct", "Supply duct static, % of rated TESP", "ratio_pct", ["sp_after_coil|sp_unit_out", "sp_rated"], "%", decimals=0, modes=TC,
                        target=tgt("max", "Budget: supply ducts 20% of rated (0.10 in. on a 0.5 in. system). Training flowchart flags supply plenum > .1 in.", "secondary", ["B5", "TS-SP-BUDGET"], max=20)))
        f.append(b.comp("sp_return_pct", "Return duct static, % of rated TESP", "ratio_pct", ["sp_return_duct", "sp_rated"], "%", decimals=0, modes=TC,
                        target=tgt("max", "Budget: return ducts 20% of rated (0.10 in. on a 0.5 in. system). Training flowchart flags return plenum > .1 in.", "secondary", ["B5", "TS-SP-BUDGET"], max=20)))
        sup, ret = "sp_supply_pct", "sp_return_pct"
    else:
        f.append(b.f("sp_unit_in", "Return static at unit inlet", "number", "in. w.c.", decimals=2, short_label="Return SP",
                     help="In the return duct within a few feet of the unit (outside the cabinet). " + help_sign))
        f.append(b.f("sp_unit_out", "Supply static at unit outlet", "number", "in. w.c.", decimals=2, short_label="Supply SP",
                     help="In the supply duct within a few feet of the unit, before any branch."))
        f.append(b.comp("sp_tesp", "External static (ESP)", "tesp", ["sp_unit_out", "sp_unit_in"], "in. w.c.", decimals=2, short_label="ESP",
                        target=tgt("relative", "At or below the design ESP from the fan schedule / nameplate. Check whether the fan table already includes filter and accessory (economizer, heat section) drops.", "practice",
                                   relative_to="sp_rated", max_pct=0)))
        f.append(b.f("sp_filter_drop", "Filter bank pressure drop (across filters)", "number", "in. w.c.", decimals=2, modes=TC,
                     target=tgt("max", "Filter makers' recommended final resistance 1.0 in. w.g. (AAF, Camfil); use the installed filter's own rating if different.", "verified", ["B6"], max=1.0)))
        f.append(b.f("sp_coil_drop", "Cooling coil pressure drop", "number", "in. w.c.", decimals=2, modes=[C],
                     target=info("Compare with the coil selection data at the measured airflow.")))
        f.append(b.comp("sp_supply_pct", "Supply duct static, % of design", "ratio_pct", ["sp_unit_out", "sp_rated"], "%", decimals=0, modes=TC,
                        target=info("NCI budget splits duct static 20% supply / 20% return of rated on residential systems; commercial duct design sets its own split.", "secondary", ["B5"])))
        f.append(b.comp("sp_return_pct", "Return duct static, % of design", "ratio_pct", ["sp_unit_in", "sp_rated"], "%", decimals=0, modes=TC,
                        target=info("See supply.", "secondary", ["B5"])))
        sup, ret = "sp_supply_pct", "sp_return_pct"
    f.append(b.comp("sp_tesp_pct", "TESP, % of rated", "ratio_pct", ["sp_tesp", "sp_rated"], "%", decimals=0,
                    target=tgt("max", "NCI: keep at or below 100% of rated. The training sheet's 'rated x 140% = max recommended' conflicts with NCI, so 100-140% is only a watch; above 140% is over both. measureQuick uses 140% as a sign the ducts are the main restriction.",
                               "secondary", ["B5", "TS-SP-BUDGET"], max=100,
                               bands=[band("ok", "At or below rated (NCI)", mx=100),
                                      band("watch", "Above rated (NCI); the training sheet still calls up to 140% the maximum recommended. Sources conflict.", 100, 140),
                                      band("alert", "Above 140%: over both NCI and the training sheet's maximum", 140)])))
    if layout == "furnace":
        f.append(b.f("sp_tesp_no_filter", "TESP with filter removed (training flowchart step)", "number", "in. w.c.", decimals=2, modes=[T],
                     target=tgt("max", "Training flowchart: if still above .4 in. with the filter out, look at the ducts and coil; if not, the filter/grille or ducts are undersized. The .50/.4 steps were not found in another source.",
                                "unverified", ["TS-SP-BUDGET", "B5"], max=0.4)))
    f.append(b.f("air_cfm", "Measured / estimated airflow", "number", "CFM", decimals=0, modes=TC,
                 help="From the fan table at measured TESP and speed, a flow hood/grid, or a duct traverse. Note the method in 'airflow method'."))
    f.append(b.f("air_cfm_method", "Airflow method", "choice", modes=TC, choices=CH(("fan_table", "Fan table at measured TESP"), ("hood", "Flow hood / grid"), ("traverse", "Duct traverse"), ("temp_rise", "Temperature rise (heating)"))))
    if cooling:
        f.append(b.comp("air_cfm_ton", "Airflow per ton", "cfm_per_ton", ["air_cfm", "asset:nominal_tons"], "CFM/ton", decimals=0, modes=TC,
                        target=info("400 CFM/ton is a rule of thumb; ACCA staff: about 350 in hot-humid, about 450 in dry climates; follow OEM tables.", "secondary", ["B4"])))
    f.append(b.f("blower_setting", "Blower speed tap / ECM setting / sheave", "text", modes=TC))
    b.sec("static", "Static pressure and airflow", modes, f)

    # Rules from the training flowchart, expressed against rated TESP
    b.rule("sp_r_high", "Static pressure above rated", gt("sp_tesp_pct", 100), "conflicting",
           checks=["Check filter condition and drop first (training flowchart: re-measure TESP with the filter out)",
                   "Compare return-side and supply-side duct static against their 20% budgets",
                   "If both duct sides are within budget, inspect the evaporator coil and blower wheel"],
           causes=["Dirty or undersized filter / filter grille", "Restricted or undersized return", "Restricted or undersized supply", "Plugged evaporator coil", "Dirty blower wheel"],
           refs=["B5", "TS-SP-BUDGET"], notes="NCI limit is 100% of rated; the training sheet tolerates up to 140%.")
    b.rule("sp_r_return", "Return duct over its budget", gt(ret, 20), "secondary",
           checks=["Inspect return grilles, filter grille free area and return duct sizing", "Look for closed / blocked returns and crushed flex"],
           causes=["Undersized or restricted return"], refs=["B5", "TS-SP-BUDGET"],
           notes="Training flowchart: return plenum vs ambient > .1 in. = undersized/restricted return (agrees with NCI 20% of 0.5).")
    b.rule("sp_r_supply", "Supply duct over its budget", gt(sup, 20), "secondary",
           checks=["Inspect supply registers, dampers and trunk sizing", "Look for closed dampers, crushed flex, undersized trunk"],
           causes=["Undersized or restricted supply"], refs=["B5", "TS-SP-BUDGET"],
           notes="Training flowchart: supply plenum vs ambient > .1 in. = undersized/restricted supply.")
    if layout == "furnace":
        b.rule("sp_r_filter", "Filter over its budget", gt("sp_filter_pct", 20), "secondary",
               checks=["Replace filter and re-measure", "If a clean filter still exceeds 20%, filter face area or MERV is too restrictive for the airflow"],
               causes=["Dirty filter", "Undersized filter / high-MERV filter for the airflow"], refs=["B5", "B6"])
        b.rule("sp_r_coil", "Coil over its budget", gt("sp_coil_pct", 40), "secondary",
               checks=["Inspect the coil face (both sides if accessible) for dirt or ice", "Check coil size vs airflow"],
               causes=["Dirty or iced evaporator coil", "Undersized coil for the airflow"], refs=["B5"])
        b.rule("sp_r_coil_flowchart", "High TESP with both duct sides in budget (training flowchart end point)",
               AND(gt("sp_tesp_pct", 100), lte("sp_return_pct", 20), lte("sp_supply_pct", 20)), "training_sheet",
               checks=["Inspect evaporator coil", "Inspect blower wheel"], causes=["Plugged evaporator coil"], refs=["TS-SP-BUDGET"])
    return f


def sec_airside_cooling(b, modes=ALL):
    f = []
    f.append(b.f("ra_db", "Return air dry bulb", "number", "F", decimals=1, short_label="RA DB"))
    f.append(b.f("ra_wb", "Return air wet bulb", "number", "F", decimals=1, short_label="RA WB", help="Needed for fixed-orifice superheat charts and target split."))
    f.append(b.f("sa_db", "Supply air dry bulb", "number", "F", decimals=1, short_label="SA DB", help="In the supply plenum or trunk, out of line of sight of the coil."))
    f.append(b.f("sa_wb", "Supply air wet bulb", "number", "F", decimals=1, modes=[C]))
    f.append(b.comp("air_split", "Temperature split (return DB - supply DB)", "difference", ["ra_db", "sa_db"], "F", decimals=1, short_label="Split",
                    target=info("No universal range. Compare with the target split from a return DB/WB table (Title 24 / CheckMe!) or manufacturer data; the common 16-22 F rule was not found from an authoritative source.", "secondary", ["B3"])))
    f.append(b.f("air_target_split", "Target split (from table / manufacturer data)", "number", "F", decimals=1, modes=TC,
                 help="Look up with return DB and WB. The app does not ship a target-split table yet (table values were not confirmed)."))
    f.append(b.comp("air_split_dev", "Split vs target", "difference", ["air_split", "air_target_split"], "F", decimals=1, modes=TC,
                    target=tgt("range", "Within +/-3 F of target: airflow probably OK. More than 3 F above target suggests low airflow; more than 3 F below suggests low capacity from another fault.", "secondary", ["B3"], min=-3, max=3)))
    f.append(b.comp("ra_rh", "Return air RH (from DB/WB)", "psy_rh_from_wb", ["ra_db", "ra_wb", "setting:site_elevation_ft"], "%", decimals=0, modes=[C],
                    target=info("Computed at local barometric pressure.", "verified", ["B13"])))
    b.sec("airside", "Indoor air temperatures", modes, f)
    b.rule("air_r_split_high", "Split more than 3 F above target", gt("air_split_dev", 3), "secondary",
           checks=["Measure static pressure and airflow", "Check filter, blower speed setting and coil face"], causes=["Low indoor airflow"], refs=["B3"])
    b.rule("air_r_split_low", "Split more than 3 F below target", lt("air_split_dev", -3), "secondary",
           checks=["Check refrigerant circuit readings (charge, metering, compressor)", "Check for excess airflow or duct leakage pulling in unconditioned air"],
           causes=["Low capacity from a refrigerant-side fault", "Excess airflow"], refs=["B3"])
    return f


def _sat(b, fid, label, pfield, curve, **kw):
    return b.comp(fid, label, "sat_temp", [pfield, curve, "asset:refrigerant", "setting:site_elevation_ft"], "F", decimals=1, **kw)


def sec_dx_circuit(b, app="ac", modes=ALL, max_circuits=4):
    """Refrigerant circuit readings in the Emerson 2018ECT-3 layout. app: 'ac' (comfort cooling / heat pump in cooling)
    or 'refrig' (walk-in / reach-in / CRAC with refrigeration-style readings)."""
    rep = lambda label: {"label": "Circuit", "group": "circuit", "min": 1, "max": max_circuits, "count_from_asset": "circuit_count"}
    is_txv = isin("asset:metering_device", ["txv", "eev"])
    is_fixed = isin("asset:metering_device", ["fixed", "captube"])
    sections = []

    # Design point summary
    f = []
    f.append(b.f("cd_metering", "Metering device", "choice", asset_link="metering_device", modes=TC,
                 choices=ASSET_FIELDS["metering_device"]["choices"]))
    f.append(b.f("cd_refrigerant_confirm", "Refrigerant confirmed on tag / label", "passfail", modes=[C]))
    if app == "refrig":
        f.append(b.f("cd_evap_setpoint", "Evaporator / box set point", "number", "F", modes=TC))
        f.append(b.f("cd_defrost_type", "Type of defrost", "choice", asset_link="defrost_type", modes=TC, choices=ASSET_FIELDS["defrost_type"]["choices"]))
        f.append(b.f("cd_pumpdown", "Pump down / control set points", "text", modes=[C]))
        f.append(b.f("cd_oil_type", "Oil type", "text", modes=[C]))
    sections.append(b.sec("circ_design", "Design point summary", [C, T], f, group="Refrigerant circuit", repeat=rep("Circuit")))

    # Discharge
    f = []
    f.append(b.f("cx_disch_psig", "Discharge pressure", "number", "psig", decimals=0, short_label="Disch",
                 help="At the compressor discharge service port. On systems without one, the liquid line pressure is a close stand-in for head pressure (leave this empty)."))
    f.append(_sat(b, "cx_sat_disch", "Saturated discharge temp (dew)", "cx_disch_psig", "dew", short_label="SDT"))
    f.append(b.f("cx_dlt", "Discharge line temperature (6 in. from compressor)", "number", "F", decimals=0, short_label="DLT",
                 target=tgt("max", "Copeland AE17-1260: keep at or below 225 F measured six inches from the compressor; 250 F is a danger level; 275 F means certain failure.",
                            "verified", ["B8"], max=225,
                            bands=[band("ok", "225 F or less", mx=225), band("alert", "Above 225 F (Copeland limit)", 225, 250),
                                   band("critical", "Above 250 F: danger level", 250, 275), band("critical", "Above 275 F: certain-failure condition", 275)])))
    f.append(b.comp("cx_disch_sh", "Discharge superheat", "superheat", ["cx_disch_psig", "cx_dlt", "asset:refrigerant", "setting:site_elevation_ft"], "F", decimals=0, modes=TC,
                    target=info("Calculated (Emerson sheet). No general range verified; trend it.", "training_sheet", ["TS-EMERSON-CHECKLIST"])))
    sections.append(b.sec("circ_discharge", "Readings at compressor discharge", modes, f, group="Refrigerant circuit", repeat=rep("Circuit")))

    # Suction at compressor
    f = []
    f.append(b.f("cs_psig", "Suction pressure (at compressor / service valve)", "number", "psig", decimals=1, short_label="Suct"))
    f.append(_sat(b, "cs_sat", "Saturated suction temp (dew)", "cs_psig", "dew", short_label="SST"))
    f.append(b.f("cs_temp", "Suction line temperature (at the same point)", "number", "F", decimals=1, short_label="Suct line"))
    sh_targets = [
        tgt("relative", "Fixed orifice / piston: charge to the manufacturer's target superheat for the measured indoor wet bulb and outdoor dry bulb (enter it below). Flag: more than 5 F from that target (California Title 24 RA3.2 installer tolerance; the IOM's tolerance governs).", "verified", ["B1", "B1b"],
            when=is_fixed, relative_to="cs_target_sh", min_offset=-5, max_offset=5, severity_when_out="watch"),
    ]
    if app == "refrig":
        sh_targets.append(info("Some systems require at least 20 F suction superheat at the compressor (Heatcraft note); compressor maker's minimum governs.", "secondary", ["D9", "D10"]))
    else:
        sh_targets.append(info("TXV/EEV systems: judge the valve by superheat at the evaporator outlet (bulb); charge by subcooling.", "verified", ["B1"]))
    f.append(b.comp("cs_sh", "Superheat at compressor / service valve", "superheat", ["cs_psig", "cs_temp", "asset:refrigerant", "setting:site_elevation_ft"], "F", decimals=1,
                    short_label="SH", target=sh_targets,
                    help="Superheat = suction line temperature - saturated (dew) temperature. (The training sheet's footnote has this reversed.)"))
    f.append(b.f("cs_target_sh", "Target superheat from manufacturer chart (fixed orifice)", "number", "F", decimals=0, modes=TC, show_if=is_fixed))
    if app == "refrig":
        f.append(b.f("cs_sump_temp", "Compressor sump temperature", "number", "F", modes=[C, T]))
        f.append(b.f("cs_lpco", "Low pressure cut-out set point", "text", modes=[C]))
    sections.append(b.sec("circ_suction", "Readings at compressor suction", modes, f, group="Refrigerant circuit", repeat=rep("Circuit")))

    # Condenser (air-cooled)
    f = []
    f.append(b.f("cc_air_in", "Condenser entering air temperature", "number", "F", decimals=1, short_label="Cond in",
                 help="At the coil face; may be warmer than ambient if air recirculates."))
    f.append(b.f("cc_air_out", "Condenser leaving air temperature", "number", "F", decimals=1, modes=TC))
    f.append(b.f("cc_liq_or_disch", "Pressure used for condensing temp", "choice", modes=[C],
                 choices=CH(("liquid", "Liquid line (default)"), ("discharge", "Discharge")), help="The app uses the liquid line pressure unless only discharge was taken."))
    sections.append(b.sec("circ_condenser", "Readings at condenser (air-cooled)", modes, f, group="Refrigerant circuit", repeat=rep("Circuit")))

    # Liquid line
    f = []
    f.append(b.f("cl_drier_in", "Temperature at drier inlet", "number", "F", decimals=1, modes=TC))
    f.append(b.f("cl_drier_out", "Temperature at drier outlet", "number", "F", decimals=1, modes=TC))
    f.append(b.comp("cl_drier_drop", "Temperature drop across drier", "difference", ["cl_drier_in", "cl_drier_out"], "F", decimals=1, modes=TC,
                    target=info("A temperature drop across the drier points to a restriction; no numeric limit was verified in this pass.", "unverified")))
    f.append(b.f("cl_psig", "Liquid line pressure", "number", "psig", decimals=0, short_label="Liq"))
    f.append(_sat(b, "cl_sat", "Saturated condensing temp (bubble)", "cl_psig", "bubble", short_label="SCT"))
    f.append(b.f("cl_temp", "Liquid line temperature", "number", "F", decimals=1, short_label="Liq line"))
    sc_targets = [
        tgt("relative", "TXV/EEV: nameplate or IOM design subcooling (Trane adds a line-length/lift correction); enter it below. Flag: more than 3 F from that target (California Title 24 RA3.2 installer tolerance; the IOM's tolerance governs). Goodman IO-258R example: 7-9 F. A universal 8-12 F range was not verified.", "verified", ["B1", "B1b"],
            when=is_txv, relative_to="cl_target_sc", min_offset=-3, max_offset=3, severity_when_out="watch",
            examples=[ex("Goodman IO-258R (2013) TXV systems: 7-9 F", "B1", 7, 9)]),
        info("Fixed orifice: charge by superheat; subcooling is for diagnosis.", "verified", ["B1"]),
    ]
    f.append(b.comp("cl_sc", "Subcooling", "subcooling", ["cl_psig", "cl_temp", "asset:refrigerant", "setting:site_elevation_ft"], "F", decimals=1, short_label="SC",
                    target=sc_targets, help="Subcooling = saturated (bubble) temperature - liquid line temperature."))
    f.append(b.f("cl_target_sc", "Design subcooling (nameplate / IOM)", "number", "F", decimals=0, modes=TC, show_if=is_txv))
    f.append(b.comp("cc_split", "Condenser split (SCT - entering air)", "difference", ["cl_sat", "cc_air_in"], "F", decimals=1, modes=TC, short_label="Cond split",
                    target=tgt("manufacturer", "Splits run about 10-30 F; standard-efficiency air-cooled condensers normally 20-30 F, higher efficiency lower. Manufacturer expanded performance data is the real check. Soft flag 10-30 F.",
                               "secondary", ["B7"], min=10, max=30, severity_when_out="watch")))
    f.append(b.f("cl_sight_glass", "Sight glass", "choice", modes=TC,
                 choices=CH(("none", "No sight glass"), ("clear", "Clear"), ("bubbles", "Bubbles"), ("flashing", "Flashing / milky"), ("moist", "Moisture indicator: wet / caution"))))
    sections.append(b.sec("circ_liquid", "Readings at liquid line / expansion valve inlet", modes, f, group="Refrigerant circuit", repeat=rep("Circuit")))

    # Evaporator outlet
    f = []
    f.append(b.f("ce_psig", "Suction pressure at evaporator outlet", "number", "psig", decimals=1, modes=TC,
                 help="Leave empty to use the compressor suction pressure (short line sets, packaged units)."))
    f.append(_sat(b, "ce_sat", "Saturated suction temp at evaporator (dew)", "ce_psig", "dew", modes=TC))
    f.append(b.f("ce_temp", "Suction line temperature at evaporator outlet (TXV bulb)", "number", "F", decimals=1, modes=TC))
    evsh = []
    if app == "refrig":
        evsh += [
            tgt("range", "Sporlan suggested superheat, commercial refrigeration (evaporator 40 to 0 F): 6-8 F, when the system manufacturer gives no value.", "verified", ["D9"], min=6, max=8,
                when=eq("asset:application", "medium_temp"), severity_when_out="watch"),
            tgt("range", "Sporlan suggested superheat, low temperature (evaporator 0 to -40 F): 4-6 F, when the system manufacturer gives no value.", "verified", ["D9"], min=4, max=6,
                when=eq("asset:application", "low_temp"), severity_when_out="watch"),
        ]
    else:
        evsh += [info("Fixed orifice / piston: superheat changes with indoor wet bulb and outdoor temperature; judge charge at the outdoor unit against the manufacturer chart (compressor suction superheat).", "verified", ["B1"], when=is_fixed)]
    evsh += [tgt("range", "Sporlan suggested superheat, air conditioning / heat pump (evaporator 50 to 40 F): 8-12 F, when the system manufacturer gives no value.", "verified", ["D9"], min=8, max=12, severity_when_out="watch")]
    f.append(b.comp("ce_sh", "Superheat at evaporator outlet", "superheat", ["ce_psig|cs_psig", "ce_temp", "asset:refrigerant", "setting:site_elevation_ft"], "F", decimals=1, modes=TC,
                    short_label="Evap SH", target=evsh,
                    help="'ce_psig|cs_psig' means: use evaporator outlet pressure if entered, else compressor suction pressure."))
    if app == "refrig":
        f.append(b.f("ce_box_temp", "Current box temperature", "number", "F", decimals=1, short_label="Box"))
        f.append(b.comp("ce_td", "Evaporator TD (box - saturated suction)", "difference", ["ce_box_temp", "ce_sat|cs_sat"], "F", decimals=1, modes=TC,
                        target=info("Design TD sets box humidity (Heatcraft); the TD-vs-RH table was not retrieved. Heatcraft refers to systems with a 10 F design TD giving 6-10 F superheat.", "unverified", ["D8", "D9"])))
    sections.append(b.sec("circ_evap", "Readings at evaporator outlet", modes, f, group="Refrigerant circuit", repeat=rep("Circuit")))

    # Pattern check
    f = []
    trend = CH(("high", "High"), ("normal", "Normal"), ("low", "Low"))
    f.append(b.f("pt_disch", "Discharge (head) pressure is", "choice", choices=trend, auto_from="cc_split", modes=[T],
                 help="Auto-set from condenser split vs its range when available; confirm against the manufacturer's expected pressure for the conditions."))
    f.append(b.f("pt_suct", "Suction pressure is", "choice", choices=trend, modes=[T], help="Compare with the manufacturer charging chart / expected pressure for the conditions."))
    f.append(b.f("pt_sh", "Superheat is", "choice", choices=trend, auto_from="ce_sh" if app == "refrig" else "cs_sh|ce_sh", modes=[T]))
    f.append(b.f("pt_sc", "Subcooling is", "choice", choices=trend, auto_from="cl_sc", modes=[T]))
    f.append(b.f("pt_amps", "Compressor amps are", "choice", choices=trend, modes=[T], help="Against the manufacturer's expected amps at the conditions (RLA is a maximum rating, not an expected value)."))
    sections.append(b.sec("circ_pattern", "Pattern check (Emerson table)", [T], f, group="Refrigerant circuit", repeat=rep("Circuit"),
                          description="Set each to high / normal / low; the app scores the Emerson 2018ECT-3 rows and shows the best matches with their source notes."))
    _emerson_table(b)

    # Refrigerant log (EPA)
    f = []
    f.append(b.f("cr_added_lb", "Refrigerant added this visit", "number", "lb", decimals=2, modes=TC))
    f.append(b.f("cr_recovered_lb", "Refrigerant recovered this visit", "number", "lb", decimals=2, modes=TC))
    f.append(b.f("cr_leak_found", "Leak found (location)", "text", modes=TC))
    f.append(b.f("cr_leak_repaired", "Leak repaired", "boolean", modes=TC))
    sections.append(b.sec("circ_refrig_log", "Refrigerant added / recovered", TC, f, group="Refrigerant circuit", repeat=rep("Circuit"),
                          description="EPA: Section 608 leak repair applies to 50 lb+ ODS appliances; AIM Act 40 CFR 84.106 applies from Jan 1, 2026 to 15 lb+ HFC (or GWP > 53 substitute) appliances. Thresholds 20% commercial refrigeration / 30% industrial process / 10% comfort cooling; repair within 30 days. The app records adds so a leak rate can be calculated."))

    # Rules
    b.rule("dx_r_dlt", "Discharge line temperature above 225 F", gt("cx_dlt", 225), "practice",
           checks=["Check superheat at the compressor (high return gas temperature)", "Check head pressure / condenser airflow and suction pressure (compression ratio)",
                   "Check charge and for a restriction", "Check compressor valves / internal bypass"],
           causes=["High suction superheat (undercharge, restriction, starved evaporator)", "High head pressure", "Low suction pressure"],
           refs=["B8"], notes="Limit verified (Copeland AE17-1260); the checks are general practice.")
    b.rule("dx_r_sh_hi_sc_lo", "Superheat high and subcooling low", AND(OR(above("cs_sh"), above("ce_sh"), eq("pt_sh", "high")), OR(below("cl_sc"), eq("pt_sc", "low"))), "conflicting",
           checks=["Leak search before adding refrigerant", "Check for a liquid line restriction: temperature drop across the drier, flashing sight glass",
                   "Confirm charging conditions (ambient above the manufacturer minimum)"],
           causes=["Undercharge / leak", "Liquid line restriction (drier)"], refs=["TS-EMERSON-TABLE", "B2"],
           notes="Emerson table: both rows show superheat up, subcooling down. TruTech shows subcooling UP for a liquid restriction.")
    b.rule("dx_r_sh_lo_sc_hi", "Superheat low and subcooling high", AND(OR(below("cs_sh"), below("ce_sh"), eq("pt_sh", "low")), OR(above("cl_sc"), eq("pt_sc", "high"))), "conflicting",
           checks=["Check indoor airflow first (filter, static, blower, coil)", "Then check charge against the nameplate method"],
           causes=["Low evaporator airflow", "Overcharge", "Low outdoor ambient (head pressure)"], refs=["TS-EMERSON-TABLE", "B2"],
           notes="Emerson table: overcharged and low evaporator airflow both show superheat down, subcooling up; TruTech shows subcooling DOWN for low airflow on fixed orifice.")
    b.rule("dx_r_cond_split_hi", "Condenser split above 30 F", gt("cc_split", 30), "secondary",
           checks=["Inspect and clean the condenser coil", "Check condenser fan(s), rotation and blade pitch; check for recirculation",
                   "Check for overcharge or non-condensables"],
           causes=["Dirty condenser coil", "Condenser fan / airflow problem", "Overcharge", "Non-condensables"], refs=["B7"])
    if app == "ac":
        b.rule("dx_r_charge_ambient", "Outdoor temperature below charging minimum", lt("outdoor_db", 60), "verified",
               checks=["Do not make final charge adjustments by subcooling below the manufacturer's minimum ambient", "Use the manufacturer's low-ambient or weigh-in method"],
               causes=[], refs=["B1"], notes="Trane A4AC5: subcooling method above 55 F; Goodman IO-258R: 60 F or higher for final charge adjustment.")
    else:
        b.rule("dx_r_head_low", "Condensing temperature below 90 F on a TXV system", AND(lt("cl_sat", 90), is_txv), "verified",
               checks=["Check head pressure control (flooding valve / fan cycling) and its setting", "Check receiver liquid seal and flooding charge"],
               causes=["Head pressure control not holding", "Low charge for winter flooding"], refs=["D12"],
               notes="Sporlan targets about 90 F condensing temperature for TXV feed; not a universal minimum.")
    return sections


def _emerson_table(b):
    rows = [
        ("Overcharged", "high", "high", "low", "high", "high", "training_sheet", "Agrees with TruTech (fixed orifice); TruTech TXV: suction and superheat normal."),
        ("Undercharged", "low", "low", "high", "low", "low", "training_sheet", "Agrees with TruTech (fixed orifice); TruTech TXV: suction normal/low, superheat normal/high."),
        ("Liquid restriction (drier)", "low", "low", "high", "low", "low", "conflicting", "TruTech shows subcooling HIGH (both FO and TXV); other columns agree."),
        ("Low evaporator airflow", "low", "low", "low", "high", "low", "conflicting", "TruTech FO shows subcooling LOW; TruTech TXV: superheat and subcooling normal."),
        ("Dirty condenser", "high", "high", "high", "high", "high", "conflicting", "TruTech FO: superheat LOW and subcooling LOW; TXV: superheat, subcooling and suction normal. Tomczyk (TXV): superheat normal, subcooling normal to moderately high. Discharge and amps up agree everywhere."),
        ("Low outside ambient", "low", "low", "low", "high", "low", "conflicting", "TruTech FO: superheat HIGH (TXV normal). Tomczyk: superheat high if the TXV is not built for low head pressure."),
        ("Inefficient compressor", "low", "high", "high", "high", "low", "training_sheet", "TruTech identical; Tomczyk agrees except subcooling 'a bit low'."),
        ("TXV bulb loose", "high", "high", "low", "low", "high", "training_sheet", "TruTech TXV table identical."),
        ("TXV bulb lost charge", "low", "low", "high", "high", "low", "training_sheet", "TruTech TXV table identical."),
        ("Poorly insulated TXV bulb", "high", "high", "low", "low", "high", "training_sheet", "TruTech TXV table identical."),
    ]
    cols = [("pt_disch", "Discharge"), ("pt_suct", "Suction"), ("pt_sh", "Superheat"), ("pt_sc", "Subcooling"), ("pt_amps", "Amps")]
    b.t["pattern_tables"].append({
        "id": "emerson_2018ect3", "title": "Emerson 2018ECT-3 system diagnostic table",
        "columns": [{"field": c, "label": l} for c, l in cols],
        "rows": [{"label": r[0], "cells": dict(zip([c for c, _ in cols], r[1:6])), "status": r[6], "notes": r[7]} for r in rows],
        "refs": ["TS-EMERSON-TABLE", "B2"], "status": "training_sheet",
        "notes": "Transcribed from the training copy; the original Emerson form was not retrieved. Four rows disagree with TruTech/Tomczyk; the app shows each matched row's note so the tech sees the disagreement.",
    })


def sec_compressor(b, refrig=False, semi_hermetic=False, max_comp=4, modes=ALL, single_phase_possible=True):
    rep = {"label": "Compressor", "group": "compressor", "min": 1, "max": max_comp, "count_from_asset": "compressor_count"}
    three = PH3
    f = []
    f.append(b.f("cp_model", "Compressor model", "text", asset_link="compressor_model", modes=[C]))
    f.append(b.f("cp_rla", "Compressor RLA (nameplate)", "number", "A", asset_link="compressor_rla", modes=ALL,
                 target=info("Rated load amps: a rating, not the expected running current.")))
    f.append(b.f("cp_a_l1", "Compressor amps L1 (common on single phase)", "number", "A", decimals=1, short_label="Comp A"))
    f.append(b.f("cp_a_l2", "Compressor amps L2", "number", "A", decimals=1, show_if=three))
    f.append(b.f("cp_a_l3", "Compressor amps L3", "number", "A", decimals=1, show_if=three))
    f.append(b.comp("cp_a_pct_rla", "Compressor amps, % of RLA", "ratio_pct", ["cp_a_l1", "cp_rla"], "%", decimals=0,
                    target=tgt("max", "At or below nameplate RLA. Running current varies with load; compare with the manufacturer's expected amps at the conditions.", "practice", max=100, severity_when_out="watch")))
    f.append(b.comp("cp_a_imbalance", "Compressor current imbalance", "imbalance_pct", ["cp_a_l1", "cp_a_l2", "cp_a_l3"], "%", decimals=1, show_if=three, modes=TC,
                    target=tgt("manufacturer", "Manufacturer-specific. Copeland 7-15 ton ZR/ZP: investigate above 15%; 1.5-5 ton ZP: above 20%. The common '10%' figure was not found in any standard or manufacturer document. Soft flag 15%.",
                               "verified", ["A4"], max=15, severity_when_out="watch",
                               examples=[ex("Copeland 7-15 ton ZR/ZP KC: investigate above 15%", "A4", mx=15), ex("Copeland 1.5-5 ton ZP: investigate above 20%", "A4", mx=20)])))
    f.append(b.f("cp_v_term", "Voltage at compressor terminals (running)", "number", "V", modes=[T, C]))
    # windings
    f.append(b.f("cp_r_cr", "Winding resistance C-R", "number", "ohm", decimals=2, modes=TC, show_if=PH1 if single_phase_possible else None,
                 safety="Power off, locked out, verified zero voltage. Discharge capacitors."))
    f.append(b.f("cp_r_cs", "Winding resistance C-S", "number", "ohm", decimals=2, modes=TC, show_if=PH1))
    f.append(b.f("cp_r_sr", "Winding resistance S-R", "number", "ohm", decimals=2, modes=TC, show_if=PH1))
    f.append(b.comp("cp_r_check", "S-R minus (C-S + C-R)", "difference", ["cp_r_sr", "cp_r_cs+cp_r_cr"], "ohm", decimals=2, modes=TC, show_if=PH1,
                    target=info("Single phase: S-R = S-C + R-C; R-C lowest, S-R highest. Internal overload open: S-C and R-C read OL while S-R reads. Compare with the manufacturer's published values.", "verified", ["A8"])))
    f.append(b.f("cp_r_t1t2", "Winding resistance T1-T2", "number", "ohm", decimals=3, modes=TC, show_if=three,
                 safety="Power off, locked out, verified zero voltage."))
    f.append(b.f("cp_r_t2t3", "Winding resistance T2-T3", "number", "ohm", decimals=3, modes=TC, show_if=three))
    f.append(b.f("cp_r_t1t3", "Winding resistance T1-T3", "number", "ohm", decimals=3, modes=TC, show_if=three))
    f.append(b.comp("cp_r_imbalance", "Winding resistance imbalance", "imbalance_pct", ["cp_r_t1t2", "cp_r_t2t3", "cp_r_t1t3"], "%", decimals=1, modes=TC, show_if=three,
                    target=info("Conventional three-phase motors read equal; Copeland ZP20K5-ZP31K5 three-phase motors can differ up to 30% leg to leg by design. Compare with published values.", "verified", ["A8"])))
    f.append(b.f("cp_megger", "Insulation resistance, windings to ground", "number", "Mohm", decimals=1, modes=TC,
                 safety="Never megger (or start) a compressor while the system is under vacuum (Copeland).",
                 help="Fluke tests compressors at 500 VDC.",
                 target=tgt("min", "Copeland (AE4-1294, as quoted): readings as low as 0.5 Mohm to ground are acceptable on hermetic compressors. Generic motor rules (IEEE 43: 5 Mohm, random-wound < 1 kV) do not fit refrigerant-cooled motors.",
                            "secondary", ["A7-compressor", "A7-IEEE43"], min=0.5)))
    f.append(b.f("cp_oil_level", "Oil level in sight glass", "choice", modes=TC if (refrig or semi_hermetic) else [C],
                 choices=CH(("none", "No sight glass"), ("low", "Below 1/4"), ("q", "1/4"), ("half", "1/2"), ("tq", "3/4"), ("full", "Full"), ("foam", "Foaming")),
                 target=info("Copeland general guidance: at or slightly above the center of the sight glass.", "secondary", ["D10"])))
    if semi_hermetic:
        f.append(b.f("cp_oil_psig", "Oil pump outlet pressure", "number", "psig", decimals=0, modes=TC))
        f.append(b.f("cp_crank_psig", "Crankcase pressure", "number", "psig", decimals=0, modes=TC))
        f.append(b.comp("cp_net_oil", "Net oil pressure", "difference", ["cp_oil_psig", "cp_crank_psig"], "psi", decimals=0, modes=TC,
                        target=tgt("min", "Copeland (older service manual): 30-40 psi normal; adequate lubrication down to about 10 psi.", "secondary", ["D10"], min=10,
                                   bands=[band("critical", "Below about 10 psi (Copeland minimum)", mx=10), band("watch", "Below Copeland's quoted normal of 30-40 psi", 10, 30),
                                          band("ok", "Copeland quoted normal 30-40 psi", 30)])))
    f.append(b.f("cp_ccheater_ok", "Crankcase heater working", "passfail", modes=[C],
                 target=info("Energize before start: Copeland 7-15 ton ZR/ZP at least 12 h; Trane Foundation RTU at least 8 h. How to verify was not found in a manufacturer document (check amps near watts/volts or resistance; shell warm).", "verified", ["A10"])))
    f.append(b.f("cp_cc_amps", "Crankcase heater amps", "number", "A", decimals=2, modes=[C]))
    f.append(b.comp("cp_cc_expected", "Expected heater amps (watts / volts)", "expected_amps_resistive", ["asset:crankcase_heater_w", "pw_v_l1_l2", 1, "W"], "A", decimals=2, modes=[C],
                    target=info("Ohm's law estimate using the unit supply voltage (enter the heater's own voltage if it differs). Example (unverified arithmetic): 90 W at 240 V is about 0.38 A. Self-regulating heaters vary with temperature; some heaters are cycled by a thermostat or the board, so 0 A is not always a failure.", "unverified", ["A10"])))
    f.append(b.f("cp_contactor_ok", "Contactor contacts and coil condition", "passfail", modes=TC,
                 target=info("No published contact-drop limit found; any measurable drop across closed contacts that rises with load means contact resistance.", "unverified", ["A9"])))
    f.append(b.f("cp_contactor_drop", "Voltage drop across closed contacts (each pole)", "number", "V", decimals=2, modes=[T]))
    f.append(b.f("cp_cap_rated", "Run capacitor rating", "number", "uF", decimals=1, modes=TC, show_if=PH1))
    f.append(b.f("cp_cap_tol", "Run capacitor tolerance (label)", "number", "%", decimals=0, modes=TC, show_if=PH1,
                 target=info("From the capacitor label. Supco CR/CD +/-5%; Genteq GEM III +/-6%; +/-10% exists on some products (not confirmed).", "verified", ["A6-run"])))
    f.append(b.f("cp_cap_meas", "Run capacitor measured", "number", "uF", decimals=1, modes=TC, show_if=PH1,
                 safety="Power off, discharge through a resistor, remove a lead, test each section of a dual capacitor separately."))
    f.append(b.comp("cp_cap_dev", "Capacitor deviation from rating", "deviation_pct", ["cp_cap_meas", "cp_cap_rated"], "%", decimals=1, modes=TC, show_if=PH1,
                    target=tgt("relative", "Within the label tolerance.", "verified", ["A6-run"], abs=True, max_from="cp_cap_tol")))
    f.append(b.f("cp_start_assist", "Start components (start cap / relay / kit)", "text", modes=[C]))
    f.append(b.f("cp_protection", "Protection module / controller status and alarms", "text", modes=TC,
                 help="e.g. Copeland TW/TE electronic module trips and stays off at least 30 minutes; internal (TF) overload needs cool-down time.", source_refs=["A8"]))
    b.sec("compressor", "Compressor electrical", modes, f, group="Compressors", repeat=rep)
    b.rule("cp_r_megger", "Compressor insulation resistance below 0.5 Mohm", lt("cp_megger", 0.5), "practice",
           checks=["Confirm the system was not under vacuum and the test leads/meter are good",
                   "Check terminal block and leads separately from the windings",
                   "Compare with the compressor maker's guidance before condemning (liquid refrigerant in the shell lowers readings)"],
           causes=["Winding insulation breakdown", "Contaminated / wet terminal block", "Refrigerant/oil in shell lowering the reading"], refs=["A7-compressor"])
    b.rule("cp_r_amps_high", "Compressor amps above RLA", gt("cp_a_pct_rla", 100), "practice",
           checks=["Check supply voltage at the compressor", "Check head pressure and condenser airflow", "Check for a mechanical problem (locked or dragging)"],
           causes=["High head pressure", "Low voltage", "Mechanical wear"])
    return f


def sec_motor(b, p, title, kind="fan", modes=ALL, belt_possible=True, group=None, repeat=None, phase_choice=True):
    """Fan / blower / pump motor. p = field prefix."""
    b.add_asset(f"{p}_fla", label=f"{title} FLA", type="number", unit="A", ocr_keys=["FLA", "F.L.A."])
    f = []
    ph = None
    if phase_choice:
        f.append(b.f(f"{p}_phase", f"{title}: motor phase", "choice", choices=CH(("1", "Single phase"), ("3", "Three phase")), modes=[C, T]))
        ph = eq(f"{p}_phase", "3")
    f.append(b.f(f"{p}_type", f"{title}: motor type", "choice", modes=[C, T],
                 choices=CH(("psc", "PSC"), ("ecm", "ECM / EC"), ("3ph", "Three-phase induction"), ("vfd", "On a VFD"), ("sp", "Shaded pole"))))
    f.append(b.f(f"{p}_fla", f"{title} FLA (nameplate)", "number", "A", asset_link=f"{p}_fla"))
    f.append(b.f(f"{p}_a_l1", f"{title} amps L1", "number", "A", decimals=1, short_label=f"{title} A"))
    if ph:
        f.append(b.f(f"{p}_a_l2", f"{title} amps L2", "number", "A", decimals=1, show_if=ph, modes=TC))
        f.append(b.f(f"{p}_a_l3", f"{title} amps L3", "number", "A", decimals=1, show_if=ph, modes=TC))
    f.append(b.comp(f"{p}_a_pct", f"{title} amps, % of FLA", "ratio_pct", [f"{p}_a_l1", f"{p}_fla"], "%", decimals=0,
                    target=tgt("max", "At or below nameplate FLA (service factor amps, if marked, are the absolute limit).", "practice", max=100, severity_when_out="watch")))
    psc = eq(f"{p}_type", "psc")
    f.append(b.f(f"{p}_cap_rated", f"{title} capacitor rating", "number", "uF", decimals=1, modes=TC, show_if=psc))
    f.append(b.f(f"{p}_cap_tol", f"{title} capacitor tolerance (label)", "number", "%", modes=TC, show_if=psc,
                 target=info("From the label (Supco +/-5%, Genteq +/-6% examples).", "verified", ["A6-run"])))
    f.append(b.f(f"{p}_cap_meas", f"{title} capacitor measured", "number", "uF", decimals=1, modes=TC, show_if=psc))
    f.append(b.comp(f"{p}_cap_dev", f"{title} capacitor deviation", "deviation_pct", [f"{p}_cap_meas", f"{p}_cap_rated"], "%", decimals=1, modes=TC, show_if=psc,
                    target=tgt("relative", "Within the label tolerance.", "verified", ["A6-run"], abs=True, max_from=f"{p}_cap_tol")))
    f.append(b.f(f"{p}_setting", f"{title}: speed tap / ECM program / VFD Hz", "text", modes=TC))
    if belt_possible:
        f.append(b.f(f"{p}_drive", f"{title}: drive", "choice", modes=[C, T], choices=CH(("direct", "Direct"), ("belt", "Belt"))))
        belt = eq(f"{p}_drive", "belt")
        f.append(b.f(f"{p}_belt_span", f"{title}: belt span length", "number", "in", decimals=1, modes=[C], show_if=belt))
        f.append(b.comp(f"{p}_belt_defl_target", f"{title}: target deflection (span / 64)", "scale", [f"{p}_belt_span", 0.015625], "in", decimals=2, modes=[C], show_if=belt,
                        target=info("Gates: 1/64 in. deflection per inch of span, at the belt maker's deflection force for that belt (new belts need more tension).", "verified", ["B12a"])))
        f.append(b.f(f"{p}_belt_ok", f"{title}: belt condition, tension and sheave alignment", "passfail", modes=[C], show_if=belt,
                     target=info("Gates alignment limit 0.5 degree for V-belts (about 8.7 thousandths per inch), 0.25 degree for synchronous belts.", "verified", ["B12a"])))
        f.append(b.f(f"{p}_belt_size", f"{title}: belt size / quantity", "text", modes=[C], show_if=belt))
    f.append(b.f(f"{p}_bearings_ok", f"{title}: bearings quiet, no play; rotation correct", "passfail", modes=[C, T]))
    f.append(b.f(f"{p}_wheel_ok", f"{title}: wheel / blade clean and tight", "passfail", modes=[C]))
    kw = {}
    if group: kw["group"] = group
    if repeat: kw["repeat"] = repeat
    b.sec(f"{p}_motor", title, modes, f, **kw)
    return f


def sec_gas_heat(b, appliance="furnace", modes=ALL, group="Heating"):
    """appliance: furnace | rtu | boiler | unit_heater"""
    f = []
    ng, lp = eq("asset:fuel", "ng"), eq("asset:fuel", "lp")
    f.append(b.f("gh_fuel", "Fuel", "choice", asset_link="fuel", choices=ASSET_FIELDS["fuel"]["choices"]))
    inlet_t = [
        tgt("relative", "Within the rating-plate minimum/maximum inlet pressure.", "practice", min_from="asset:gas_inlet_min_inwc", max_from="asset:gas_inlet_max_inwc",
            when=AND(filled("asset:gas_inlet_min_inwc"), filled("asset:gas_inlet_max_inwc"))),
        tgt("manufacturer", "Natural gas: rating plate governs. Examples below.", "verified", ["C1", "C13"], when=ng,
            examples=[ex("Goodman 80% furnaces (*M(H,S)8 etc.): NG 5.0-10.0 in. w.c.", "C1", 5.0, 10.0), ex("Lennox EL180UHE: NG 4.5 minimum, 13.0 maximum", "C1", 4.5, 13.0),
                      ex("Trane staged-gas RTU: NG 4.5-14.0", "C13", 4.5, 14.0), ex("Modine PDP/BDP unit heaters: NG 6-7, 14 max", "C13", 6, 14)]),
        tgt("manufacturer", "LP: rating plate governs. Examples below.", "verified", ["C1", "C13"],
            examples=[ex("Goodman 80% furnaces: LP 11.0-13.0", "C1", 11.0, 13.0), ex("Trane staged-gas RTU: LP 11.0-14.0 (running min 10)", "C13", 11.0, 14.0)]),
    ]
    f.append(b.f("gh_inlet_static", "Gas inlet pressure, static (no burners)", "number", "in. w.c.", decimals=1, modes=TC, target=inlet_t,
                 safety="Isolate the gas valve from test pressures at or above 1/2 psig (Lennox); above 13 in. w.c. can damage the valve (Goodman)."))
    f.append(b.f("gh_inlet_run", "Gas inlet pressure, firing (all appliances on the line running)", "number", "in. w.c.", decimals=1, short_label="Inlet", target=inlet_t))
    mt_high = [tgt("relative", "Within 0.3 in. w.c. of the specified manifold pressure for this altitude (Goodman tolerance; other makers may differ).", "verified", ["C1"],
                   relative_to="asset:manifold_high_inwc", min_offset=-0.3, max_offset=0.3, when=filled("asset:manifold_high_inwc")),
               tgt("manufacturer", "Set to the rating plate / altitude table. Examples at 0-2,000 ft: NG 3.5, LP 10.0 (Goodman, Lennox). Lennox EL180UHE NG 2.7-3.0 at 4,501-7,500 ft with pressure switch kit. Goodman warns against raising manifold pressure.",
                   "verified", ["C1", "C2"], examples=[ex("Goodman / Lennox NG single-stage at 0-2,000 ft: 3.5", "C1"), ex("Goodman / Lennox LP: 10.0", "C1"), ex("Trane staged RTU NG: single 3.3; two-stage high 3.5 / low 1.8 (not field adjustable)", "C13")])]
    f.append(b.f("gh_manifold_high", "Manifold pressure, high fire / single stage", "number", "in. w.c.", decimals=1, short_label="Manifold", target=mt_high))
    f.append(b.f("gh_manifold_low", "Manifold pressure, low fire", "number", "in. w.c.", decimals=1, modes=TC,
                 target=[tgt("relative", "Within 0.3 in. w.c. of the specified low-fire pressure (Goodman tolerance).", "verified", ["C1"], relative_to="asset:manifold_low_inwc", min_offset=-0.3, max_offset=0.3,
                             when=filled("asset:manifold_low_inwc")),
                         tgt("manufacturer", "Rating plate / altitude table. Example: Goodman two-stage NG low 1.9, LP low 6.0.", "verified", ["C1"])]))
    f.append(b.f("gh_altitude_ok", "Altitude conversion / derate per manufacturer (orifices, pressure switch kit)", "passfail", modes=[C],
                 help="Code rule as quoted by manufacturers: above 2,000 ft reduce input 4% per 1,000 ft above sea level (about 20% at 5,000 ft) unless the manufacturer says otherwise.",
                 target=info("Practice varies: Goodman 80% furnaces naturally derate (no kit for NG to 7,000 ft); Lennox EL180UHE lowers manifold pressure and needs a pressure switch kit above 4,500 ft; Rheem R97V/R98V 2% per 1,000 ft above 2,000 ft.", "secondary", ["C2"])))
    if appliance in ("furnace", "rtu", "unit_heater"):
        f.append(b.f("gh_ra_temp", "Return air temperature (heating)", "number", "F", decimals=0, modes=ALL))
        f.append(b.f("gh_sa_temp", "Supply air temperature (heating)", "number", "F", decimals=0, modes=ALL,
                     help="After 10-15 minutes of operation; probe shielded from the heat exchanger's radiant heat."))
        f.append(b.comp("gh_rise", "Temperature rise", "difference", ["gh_sa_temp", "gh_ra_temp"], "F", decimals=0, short_label="Rise",
                        target=tgt("relative", "Inside the rating-plate temperature rise range.", "verified", ["C3"], min_from="asset:temp_rise_min", max_from="asset:temp_rise_max",
                                   examples=[ex("Lennox EL180UHE 070: 40-70 F", "C3", 40, 70), ex("Modine BDP unit heaters: 40-70 F", "C3", 40, 70)])))
    fs = [
        tgt("min", "White-Rodgers 50E47: 2 uA DC minimum to ensure detection.", "verified", ["C4"], min=2.0, when=eq("asset:flame_control", "wr_50e47")),
        tgt("min", "Resideo S8610U: 1 uA DC steady minimum; 2 uA or more for reliable operation.", "verified", ["C4"], min=1.0, when=eq("asset:flame_control", "hon_s8610u"),
            bands=[band("critical", "Below 1 uA minimum", mx=1.0), band("watch", "1-2 uA: below reliable level", 1.0, 2.0), band("ok", "2 uA or more", 2.0)]),
        tgt("min", "Lennox SureLight: normal 1.5 uA; low 0.5-1.4; drop-out 0.4.", "verified", ["C4"], min=1.5, when=eq("asset:flame_control", "lennox_surelight"),
            bands=[band("critical", "At or below 0.4 uA: drop-out", mx=0.4), band("watch", "Low (0.5-1.4 uA)", 0.4, 1.5), band("ok", "Normal (1.5 uA)", 1.5)]),
        tgt("manufacturer", "Control-specific; thresholds differ about 5x between controls. Use the board's spec.", "verified", ["C4"]),
    ]
    f.append(b.f("gh_flame_control", "Ignition / flame control", "choice", asset_link="flame_control", modes=TC, choices=ASSET_FIELDS["flame_control"]["choices"]))
    f.append(b.f("gh_flame_ua", "Flame signal", "number", "uA DC", decimals=1, short_label="Flame uA", target=fs))
    f.append(b.f("gh_igniter_type", "Igniter type", "choice", modes=TC,
                 choices=CH(("sic", "Hot surface, silicon carbide"), ("sin", "Hot surface, silicon nitride"), ("spark", "Spark / DSI"), ("pilot", "Intermittent pilot"))))
    f.append(b.f("gh_igniter_ohms", "Igniter cold resistance", "number", "ohm", decimals=0, modes=TC,
                 target=tgt("manufacturer", "Part-number specific; the common 'nitride = 11-17 ohm' rule contradicts Lennox's 39-70 ohm spec for its nitride igniter and 45-90 ohm Glowfly/Kyocera parts. Use the OEM or igniter maker's value.",
                            "conflicting", ["C5"], examples=[ex("Lennox EL180UHE nitride igniter: 39-70 ohm", "C5", 39, 70)])))
    f.append(b.f("gh_ps_close_s", "Pressure switch closes after inducer start", "number", "s", modes=TC,
                 target=info("Board-specific. Ecoer FG7SA: within 10 s; Lennox EL180UHE: within 2.5 min or 5-min Watchguard. A manometer procedure against the switch rating was not found.", "unverified", ["C7b"])))
    f.append(b.f("gh_sequence_ok", "Sequence of operation correct", "passfail", modes=TC,
                 help="Call > inducer > pressure switch proves > prepurge > igniter warm-up > gas valve trial > flame proven > blower on delay; end of call > post-purge and blower off delay. Timings vary by board.",
                 target=info("Sequence verified in Ecoer and Lennox IOMs; timings are board-specific.", "verified", ["C11"])))
    f.append(b.f("gh_sequence_fail_step", "Sequence stops at", "choice", modes=[T],
                 choices=CH(("inducer", "Inducer"), ("ps", "Pressure switch"), ("igniter", "Igniter"), ("valve", "Gas valve"), ("flame", "Flame proving"), ("blower", "Blower"), ("limit", "Limit / rollout trip"))))
    f.append(b.f("gh_flash_code", "Control board flash / fault code", "text", modes=TC))
    f.append(b.f("gh_limits_ok", "High limit and rollout switches closed / tested", "passfail", modes=[C, T]))
    # combustion
    ht = lambda v: eq("asset:heat_type", v)
    f.append(b.f("cb_type", "Burner / venting type", "choice", asset_link="heat_type", modes=[C], choices=ASSET_FIELDS["heat_type"]["choices"]))
    f.append(b.f("cb_o2", "O2", "number", "%", decimals=1, modes=[C, T],
                 target=[tgt("range", "Testo typical, atmospheric: 7-9% (manufacturer specs take precedence).", "verified", ["C8"], min=7, max=9, when=ht("atmospheric"), severity_when_out="watch"),
                         tgt("range", "Testo typical, induced draft 80%: 7.0-9.0%.", "verified", ["C8"], min=7, max=9, when=ht("induced"), severity_when_out="watch"),
                         tgt("range", "Testo typical, sealed combustion 90+: 5.0-7.0%. Lochinvar Knight boiler (NG): 3.0-6.5%.", "verified", ["C8"], min=5, max=7, when=ht("condensing"), severity_when_out="watch"),
                         tgt("range", "Testo typical, gas power burner: 3.0-6.0%.", "verified", ["C8"], min=3, max=6, when=ht("power"), severity_when_out="watch"),
                         info("Set burner / venting type for a typical range.", "verified", ["C8"])]))
    f.append(b.f("cb_co2", "CO2", "number", "%", decimals=1, modes=[C, T],
                 target=[tgt("range", "Testo typical, atmospheric: 6.5-8.0%.", "verified", ["C8"], min=6.5, max=8.0, when=ht("atmospheric"), severity_when_out="watch"),
                         tgt("range", "Testo typical, induced draft 80%: 6.5-8.0%.", "verified", ["C8"], min=6.5, max=8.0, when=ht("induced"), severity_when_out="watch"),
                         tgt("range", "Testo typical, sealed combustion 90+: 7.0-8.5%. Lochinvar Knight boiler NG 8.0-10%, LP 9.0-11%.", "verified", ["C8"], min=7.0, max=8.5, when=ht("condensing"), severity_when_out="watch"),
                         tgt("range", "Testo typical, gas power burner: 8.5-11.0%.", "verified", ["C8"], min=8.5, max=11.0, when=ht("power"), severity_when_out="watch"),
                         info("Set burner / venting type for a typical range.", "verified", ["C8"])]))
    f.append(b.f("cb_co_asmeasured", "CO in flue, as measured (undiluted, steady state)", "number", "ppm", decimals=0, modes=[C, T], short_label="Flue CO",
                 target=tgt("max", "Lennox EL180UHE: should not exceed 100 ppm; Testo typical under 100 ppm. BPI 2012 (as measured): 0-25 proceed; 26-100 recommend repair; above 100 requires clean and tune; 100-400 with draft failure = stop work; above 400 = stop work. ANSI Z21.47's 400 ppm air-free is a lab certification limit, not a field OK value.",
                            "secondary", ["C6b", "C6a", "C8"], max=100,
                            bands=[band("ok", "0-25 ppm (BPI: proceed)", mx=25), band("watch", "26-100 ppm (BPI: recommend fixing)", 25, 100),
                                   band("alert", "Above 100 ppm: clean and tune required (BPI); Lennox maximum exceeded", 100, 400),
                                   band("critical", "Above 400 ppm: BPI stop work", 400)])))
    f.append(b.f("cb_co_airfree", "CO in flue, air-free", "number", "ppm", decimals=0, modes=[C],
                 target=tgt("manufacturer", "Use the appliance maker's air-free limit. Example: Lochinvar Knight boiler under 150 ppm at full fire.", "verified", ["C8", "C6a"],
                            examples=[ex("Lochinvar Knight 81-286: under 150 ppm", "C8", mx=150)])))
    f.append(b.f("cb_stack", "Stack / flue gas temperature", "number", "F", decimals=0, modes=[C],
                 target=[tgt("range", "Testo typical, atmospheric: 325-500 F.", "verified", ["C8"], min=325, max=500, when=ht("atmospheric"), severity_when_out="watch"),
                         tgt("range", "Testo typical, induced draft 80%: 325-400 F.", "verified", ["C8"], min=325, max=400, when=ht("induced"), severity_when_out="watch"),
                         tgt("max", "Testo typical, sealed combustion 90+: below 125 F.", "verified", ["C8"], max=125, when=ht("condensing"), severity_when_out="watch"),
                         tgt("range", "Testo typical, gas power burner: 320-570 F.", "verified", ["C8"], min=320, max=570, when=ht("power"), severity_when_out="watch"),
                         info("Set burner / venting type.", "verified", ["C8"])]))
    nat = eq("asset:heat_type", "atmospheric")
    f.append(b.comp("cb_draft_min", "Minimum draft for outdoor temp (BPI)", "bpi_min_draft_pa", ["outdoor_db"], "Pa", decimals=1, modes=[C, T], show_if=nat,
                    target=info("BPI 2012: below 10 F: -2.5 Pa; 10-90 F: (T/40) - 2.75 Pa; above 90 F: -0.5 Pa.", "verified", ["C7a"])))
    f.append(b.f("cb_draft_pa", "Draft (Category I natural draft), steady state", "number", "Pa", decimals=1, modes=[C, T], show_if=nat,
                 help="1-2 ft downstream of the draft diverter.",
                 target=tgt("relative", "At least as negative as the BPI minimum for the outdoor temperature.", "verified", ["C7a"], max_from="cb_draft_min")))
    f.append(b.f("cb_draft_inwc", "Draft", "number", "in. w.c.", decimals=3, modes=[C], show_if=OR(nat, ht("induced")),
                 target=tgt("range", "Testo typical for atmospheric and induced-draft furnaces: -0.02 to -0.04 in. w.c.", "verified", ["C7a"], min=-0.04, max=-0.02, severity_when_out="watch")))
    f.append(b.f("cb_spillage_ok", "Spillage test passed", "passfail", modes=[C, T], show_if=nat,
                 target=info("BPI 2016 (ANSI/BPI-1200): assess at 5 min of main burner operation for cold vents, 2 min for warm vents, after setting worst-case CAZ depressurization. BPI 2012 used 60 s.", "verified", ["C7a"])))
    f.append(b.f("cb_ambient_co", "Ambient CO (living space / mechanical room)", "number", "ppm", decimals=0, short_label="Ambient CO",
                 target=tgt("max", "BPI (ANSI/BPI-1200): 9-35 ppm advise occupant, check sources, ventilate; 36-69 ppm elevated, ventilate; 70+ terminate, evacuate, call emergency services from outside. OSHA PEL 50 ppm 8-h; NIOSH REL 35 ppm.",
                            "verified", ["C6c"], max=9,
                            bands=[band("ok", "Below 9 ppm", mx=9), band("watch", "9-35 ppm: advise occupant, check sources, open windows/doors", 9, 36),
                                   band("alert", "36-69 ppm: elevated CO, ventilate", 36, 70), band("critical", "70 ppm or more: terminate, evacuate, call emergency services from outside", 70)])))
    f.append(b.f("cb_hx_ok", "Heat exchanger inspection (flame observation, visual, O2 with blower start)", "passfail", modes=[C, T],
                 target=info("Testo three-part method; no method is foolproof. Lennox requires the AHRI heat exchanger inspection procedure.", "secondary", ["C12a"])))
    f.append(b.f("cb_o2_shift_on_blower", "O2 changed when the blower started", "boolean", modes=[C, T]))
    f.append(b.f("cb_vent_ok", "Vent, combustion air and flue connections sound", "passfail", modes=[C]))
    f.append(b.f("gh_leak_ok", "Gas leak check on the appliance piping", "passfail", modes=[C, T],
                 target=info("Leak-test method and NFPA 54 test pressures were not verified in this pass.", "unverified", ["C12b"])))
    if appliance == "furnace":
        f.append(b.f("gh_condensate_ok", "Condensate trap, drain and neutralizer (condensing)", "passfail", modes=[C], show_if=eq("asset:heat_type", "condensing")))
    b.sec("gas_heat", "Gas heat and combustion", modes, f, group=group)
    # rules
    b.rule("gh_r_inlet_low", "Gas inlet pressure low", below("gh_inlet_run"), "practice",
           checks=["Compare static vs firing inlet pressure (a big drop points to undersized piping or a restriction)", "Check other appliances on the line running",
                   "Check the meter / service regulator with the gas supplier"],
           causes=["Undersized or restricted gas piping", "Service regulator", "Supply pressure"])
    b.rule("gh_r_flame_low", "Flame signal below the control's minimum", below("gh_flame_ua"), "verified",
           checks=["Clean the flame rod / sensor", "Check burner ground and wiring", "Check flame quality and that the flame envelops the sensor"],
           causes=["Dirty / oxidized flame sensor", "Poor ground", "Weak or lifting flame"], refs=["C4"])
    b.rule("cb_r_ambient_co", "Ambient CO detected", gte("cb_ambient_co", 9), "verified",
           checks=["Follow the BPI action level shown", "Find the source before continuing work"], causes=[], refs=["C6c"])
    b.rule("cb_r_flue_co", "Flue CO above 100 ppm as measured", gt("cb_co_asmeasured", 100), "secondary",
           checks=["Clean and tune per BPI; check manifold pressure, orifices, burner condition, combustion air and venting"],
           causes=["Overfiring", "Dirty / misaligned burners", "Insufficient combustion air", "Flue blockage"], refs=["C6b", "C8"])
    b.rule("cb_r_hx", "O2 changed when the blower started", eq("cb_o2_shift_on_blower", True), "secondary",
           checks=["Inspect the heat exchanger per the manufacturer / AHRI procedure", "Repeat the test to rule out draft changes"],
           causes=["Heat exchanger breach"], refs=["C12a"])
    if appliance in ("furnace", "rtu", "unit_heater"):
        b.rule("gh_r_rise_high", "Temperature rise above the rating plate", above("gh_rise"), "practice",
               checks=["Check filter and static pressure", "Check blower speed and wheel", "Check manifold pressure for overfiring"],
               causes=["Low airflow", "Overfiring"], refs=["C3"])
        b.rule("gh_r_rise_low", "Temperature rise below the rating plate", below("gh_rise"), "practice",
               checks=["Check manifold and inlet pressure (underfiring)", "Check blower speed for excess airflow", "Confirm all burners lit / correct stage"],
               causes=["Underfiring", "Excess airflow"], refs=["C3"])
    if appliance != "boiler":
        b.issue("gh_ki_altitude", "Altitude derate at 5,000 ft", "Above 2,000 ft the code rule quoted by manufacturers reduces input 4% per 1,000 ft of elevation above sea level (about 20% at 5,000 ft). Goodman 80% furnaces naturally derate without a kit for NG up to 7,000 ft; Lennox EL180UHE needs a pressure switch kit above 4,500 ft and lower manifold pressure; Goodman GR9S96 needs a 3-inch vent at or above 5,000 ft.", "secondary", ["C2"])
    return f


def sec_findings(b):
    f = []
    f.append(b.f("st_action", "Step / test performed", "text"))
    f.append(b.f("st_result", "Result", "text"))
    b.sec("steps", "Troubleshooting steps", TC, f, repeat={"label": "Step", "group": "step", "min": 1, "max": 40},
          description="One row per test or action, in order. Feeds the report's 'steps' block.")
    f = []
    f.append(b.f("fd_most_likely", "Most likely fault", "text", modes=[T], required_in=[T],
                 help="Your call. The app shows ranked possible causes from the hints next to this field; pick or type."))
    f.append(b.f("fd_repairs", "Repairs made", "longtext", modes=ALL))
    f.append(b.f("fd_parts", "Parts used / needed", "longtext", modes=TC))
    f.append(b.f("fd_recommend", "Recommendations", "longtext", modes=ALL))
    f.append(b.f("fd_mfr_notes", "Manufacturer-specific notes", "longtext", modes=TC))
    f.append(b.f("fd_photos", "Photos", "photo", modes=ALL))
    f.append(b.f("fd_left_status", "Unit left", "choice", modes=ALL, choices=CH(("running", "Running, normal"), ("running_issue", "Running, issue noted"), ("off", "Off"), ("locked_out", "Locked out / tagged"))))
    f.append(b.f("fd_followup", "Follow-up needed", "boolean", modes=ALL))
    b.sec("findings", "Findings and close-out", ALL, f)
    return f


def sec_filters(b, modes=TC):
    f = []
    f.append(b.f("fl_size", "Filter size / type / MERV / quantity", "text", modes=[C]))
    f.append(b.f("fl_condition", "Filter condition", "choice", choices=CH(("clean", "Clean"), ("dirty", "Dirty"), ("plugged", "Plugged / collapsed"), ("missing", "Missing"))))
    f.append(b.f("fl_replaced", "Filters replaced", "boolean"))
    b.sec("filters", "Filters", modes, f)


def sec_drain(b, draw_through=True, modes=[C, T]):
    f = []
    f.append(b.f("dr_pan_ok", "Drain pan clean, draining, no corrosion", "passfail"))
    f.append(b.f("dr_trap_ok", "Trap primed and clear; condensate switch / pump works", "passfail"))
    if draw_through:
        f.append(b.f("dr_neg_static", "Static at the drain pan (worst case, loaded filters)", "number", "in. w.c.", decimals=2, modes=[C]))
        f.append(b.comp("dr_trap_h", "Required trap H (Trane: 1 in. per in. of negative pressure + 1 in.)", "abs_plus", ["dr_neg_static", 1], "in", decimals=1, modes=[C],
                        target=info("Trane draw-through trap: H = 1 in. per in. of negative pressure + 1 in.; J = H/2; L = H + J + pipe diameter. Other makers differ; follow the IOM.", "verified", ["B12c"])))
        f.append(b.comp("dr_trap_j", "Required trap J (H / 2)", "scale", ["dr_trap_h", 0.5], "in", decimals=1, modes=[C],
                        target=info("Trane formula.", "verified", ["B12c"])))
    b.sec("drain", "Condensate drain", modes, f)


def sec_economizer(b, modes=[C, T]):
    f = []
    f.append(b.f("ec_controller", "Economizer controller", "choice", choices=CH(("jade", "Honeywell JADE W7220"), ("zip", "Belimo ZIP"), ("econx", "Carrier EconoMi$er X"), ("other", "Other / BAS"))))
    f.append(b.f("ec_hl_type", "High-limit control type", "choice", choices=CH(("fdb", "Fixed dry bulb"), ("ddb", "Differential dry bulb"), ("fe", "Fixed enthalpy + fixed dry bulb"), ("de", "Differential enthalpy"))))
    f.append(b.f("ec_zone", "ASHRAE climate zone of the site", "text", asset_link="climate_zone", help="Fort Collins / Front Range: 5B."))
    zone75 = isin("ec_zone", ["1B", "2B", "3B", "3C", "4B", "4C", "5B", "5C", "6B", "7", "8"])
    f.append(b.f("ec_hl_setpoint", "Fixed dry-bulb high-limit setting", "number", "F", decimals=0, show_if=eq("ec_hl_type", "fdb"),
                 target=[tgt("range", "ASHRAE 90.1 fixed dry-bulb high limit for zones 1B, 2B, 3B, 3C, 4B, 4C, 5B, 5C, 6B, 7, 8: shut off above 75 F. Confirm the edition your jurisdiction adopted.", "verified", ["B10a"], min=75, max=75, when=zone75, severity_when_out="watch"),
                         tgt("range", "ASHRAE 90.1 zones 5A, 6A: 70 F.", "verified", ["B10a"], min=70, max=70, when=isin("ec_zone", ["5A", "6A"]), severity_when_out="watch"),
                         tgt("range", "ASHRAE 90.1 zones 1A, 2A, 3A, 4A: 65 F.", "verified", ["B10a"], min=65, max=65, when=isin("ec_zone", ["1A", "2A", "3A", "4A"]), severity_when_out="watch"),
                         info("Enter the climate zone.", "verified", ["B10a"])]))
    f.append(b.f("ec_min_pos", "Minimum position setting", "text", help="JADE default MIN POS 2.8 V (2-10 Vdc)."))
    f.append(b.f("ec_damper_open_ok", "Damper drives fully open (controller checkout)", "passfail"))
    f.append(b.f("ec_damper_close_ok", "Damper drives fully closed (controller checkout)", "passfail"))
    f.append(b.f("ec_free_cool_ok", "Free-cooling simulation passes", "passfail",
                 target=info("JADE: C7400S sensor DIP switches all ON then OFF makes it read 40 F / 40% RH for about 15 min; apply 24 Vac to Y1 In.", "verified", ["B10b"])))
    f.append(b.f("ec_sensors", "Sensor readings (OA, MA/DA, RA) and alarms", "text",
                 target=info("JADE STATUS menu; '--' = disconnected, shorted or out of range.", "verified", ["B10b"])))
    f.append(b.f("ec_linkage_ok", "Linkage, blades and seals", "passfail", modes=[C]))
    b.sec("economizer", "Economizer", modes, f, show_if=None)
    b.issue("ec_ki_jade_default", "JADE default dry-bulb setpoint below the zone 5B high limit",
            "Honeywell JADE default DRYBLB SET is 63 F, lower than the ASHRAE 90.1 fixed dry-bulb high limit of 75 F for zone 5B. Check that the configured high limit meets the adopted code.", "verified", ["B10b", "B10a"], make="Honeywell")


def sec_electric_heat(b, show_if=None, modes=[C, T], group="Heating"):
    f = []
    f.append(b.f("eh_kw", "Electric heat rating", "number", "kW", asset_link="aux_heat_kw"))
    f.append(b.f("eh_v", "Voltage at heater (energized)", "number", "V"))
    f.append(b.f("eh_a_total", "Total heater amps (all stages)", "number", "A", decimals=1, short_label="Heat A"))
    f.append(b.comp("eh_a_expected", "Expected amps (kW x 1000 / V, single phase)", "expected_amps_resistive", ["eh_kw", "eh_v", "asset:phase", "kW"], "A", decimals=1,
                    target=info("Ohm's law. Three-phase: kW x 1000 / (V x 1.732). Rated kW is usually at a stated voltage; amps scale with voltage.")))
    f.append(b.f("eh_stages_ok", "All stages / sequencers energize; limits closed", "passfail"))
    b.sec("elec_heat", "Electric heat", modes, f, show_if=show_if, group=group)


def sec_heat_pump(b, show_if=None, modes=[C, T]):
    f = []
    f.append(b.f("hp_rv_ok", "Reversing valve shifts both ways", "passfail"))
    f.append(b.f("hp_heat_disch_psig", "Heating: discharge / vapor line pressure", "number", "psig", decimals=0))
    f.append(b.f("hp_heat_suct_psig", "Heating: suction pressure", "number", "psig", decimals=1))
    f.append(b.f("hp_heat_ra", "Heating: return air", "number", "F", decimals=0))
    f.append(b.f("hp_heat_sa", "Heating: supply air (before aux heat)", "number", "F", decimals=0))
    f.append(b.comp("hp_heat_rise", "Heating temperature rise (heat pump only)", "difference", ["hp_heat_sa", "hp_heat_ra"], "F", decimals=0,
                    target=info("No manufacturer heat-pump heating rise value was found; compare with the manufacturer's heating performance data.", "unverified", ["B9"])))
    f.append(b.f("hp_defrost_ok", "Defrost test (forced defrost) passes", "passfail",
                 target=info("Board-specific. Trane/American Standard 2002 demand defrost example: enabled at outdoor 52 F or less and coil 36 F or less; terminates at coil 47 F (outdoor above 22 F); max 10-15 min. Instructional document, not current setpoints.", "verified", ["B9"])))
    f.append(b.f("hp_defrost_term", "Observed defrost termination (coil temp or time)", "text"))
    f.append(b.f("hp_od_coil_ok", "Outdoor coil clean, draining, not iced", "passfail"))
    b.sec("heat_pump", "Heat pump (heating mode and defrost)", modes, f, show_if=show_if, group="Heating")
