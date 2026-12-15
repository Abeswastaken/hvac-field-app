#!/usr/bin/env python3
"""Data fixes from the 2026-12-15 accuracy audit, applied to data/ in place.
Idempotent; rerun after a Duet import (with apply_review_fixes.py). Each change is listed in docs/DATA-CHANGES.md.
  ELEC-1  compressor insulation resistance: 0.5 Mohm is Copeland's condemn limit, not an "acceptable" reading;
          0.5-20 Mohm on an installed compressor = clean the system (Copeland AE4-1294 R1, June 2024)
  DX-2    the three TXV-bulb rows of the Emerson pattern table are scored only when the circuit's metering device
          is a TXV or not entered (a piston, capillary, EEV or AXV has no bulb)
Duet sweep (field-app-audit-03), each finding re-read at its source first: GAS-1..5, ELEC-1, ELEC-3, XCHECK-1, XCHECK-2,
VFD-1..3, BOIL-1, BOIL-2, DX-1 (Duet's), AIR-1, CHIL-1, CHIL-2, REFCRAC-1, and Dec 6 review items M4, M7, M23, M25, M26.
Run after apply_review_fixes.py.
"""
import json, glob, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")

def load(p):
    s = open(p).read()
    d = json.loads(s)
    ea = json.dumps(d, indent=1, ensure_ascii=True) == s.rstrip("\n")
    return d, ea, s.endswith("\n")

def save(p, d, ea, nl):
    open(p, "w").write(json.dumps(d, indent=1, ensure_ascii=ea) + ("\n" if nl else ""))

log = []

# ---------------------------------------------------------------- ELEC-1
AE4_1294 = {
    "title": "AE4-1294 R1: Megohm Values of Copeland Compressors (June 2024)",
    "publisher": "Copeland",
    "url": "https://webapps.copeland.com/online-product-information/Publication/LaunchPDF?Index=aeb&PDF=AE4-1294_R1.pdf",
    "quote": "'Megohm values equal to or greater than 1000 ohms per volt are probably acceptable.' 'for simplicity, Copeland has set the limit at 0.5 megohms before a compressor is condemned.' 'a single megohm reading cannot be used to condemn a compressor' Figure 1: '0.5-20 Megohm Clean System (Filter, Oil Change, Etc.)'; '20-50 Megohm O.K.'; '< 0.5 Megohm Condemn'.",
    "read": "2026-12-15, Copeland's own site, text extraction (Figure 1 box text read; its arrows were not recoverable)",
}
MEGGER_TARGET = {
    "kind": "min", "min": 0.5, "status": "verified", "refs": ["A7-compressor", "A7-IEEE43"],
    "text": "Copeland AE4-1294 R1: 0.5 Mohm is the limit before a compressor is condemned (rounded up from 1,000 ohms per volt). "
            "Installed compressor: 0.5-20 Mohm = clean the system (filter-drier, oil change); 20-50 Mohm = OK, trend the readings. "
            "One reading alone does not condemn a compressor. Generic motor rules (IEEE 43: 5 Mohm, random-wound < 1 kV) "
            "do not fit refrigerant-cooled motors.",
    "bands": [
        {"severity": "alert", "max": 0.5, "max_exclusive": True,
         "text": "Below 0.5 Mohm: Copeland's condemn limit. Remove the terminal bars, check terminal torque, clean the terminals and re-test (never under vacuum) before condemning"},
        {"severity": "watch", "min": 0.5, "max": 20, "max_exclusive": True,
         "text": "0.5-20 Mohm on an installed compressor: Copeland says clean the system (filter-drier, oil change); trend the readings"},
        {"severity": "ok", "min": 20, "text": "20 Mohm or more"},
    ],
}

def fix_reference():
    p = os.path.join(ROOT, "references.json")
    d, ea, nl = load(p)
    r = next(x for x in d["references"] if x["id"] == "A7-compressor")
    if any(s.get("url") == AE4_1294["url"] for s in r["sources"]):
        return
    r["value"] = ("Copeland AE4-1294 R1: 1,000 ohms per volt is probably acceptable; Copeland sets 0.5 megohm as the limit "
                  "before a compressor is condemned. Installed compressor: 0.5-20 megohm = clean the system (filter, oil "
                  "change); 20-50 megohm = OK, trend if desired; below 0.5 megohm = condemn. A single reading cannot condemn a "
                  "compressor. Never hipot/megger or start a compressor under vacuum (Copeland AE4-1303, Fluke). Fluke uses "
                  "500 VDC test voltage for compressor IR tests.")
    r["status"] = "verified"
    r["notes"] = ("AE4-1294 R1 read on Copeland's site 2026-12-15 (accuracy audit ELEC-1). The earlier paraphrase 'readings as "
                  "low as 0.5 megohm are acceptable' (HVAC School) overstates it: 0.5 megohm is the condemn line. Figure 1's "
                  "arrows did not survive text extraction; 0.5-20 and 20-50 megohm are read as the installed-compressor "
                  "outcomes because the bulletin says a new compressor needs no clean-up 'so long as the megohm reading is "
                  "above 0.5'. The bulletin gives no test voltage. Fluke's article applies the generic IEEE '1 megohm + 1 "
                  "megohm per kV' rule and notes submerged motors 'may need to use lower values as recommended by the "
                  "manufacturer'. Danfoss/Bitzer guidance not checked.")
    r["sources"].insert(0, {k: v for k, v in AE4_1294.items() if k != "read"})
    save(p, d, ea, nl)
    log.append("references.json: A7-compressor now quotes Copeland AE4-1294 R1 (verified)")

# ---------------------------------------------------------------- DX-2
TXV_ROWS = {"TXV bulb loose", "TXV bulb lost charge", "Poorly insulated TXV bulb"}
TXV_WHEN = {"any": [{"field": "asset:metering_device", "op": "empty"},
                    {"field": "asset:metering_device", "op": "in", "value": ["txv"]}]}


# ================================================================ Duet audit 03 (field-app-audit-03, 2026-12-15)
# Findings checked at source before fixing; see docs/DATA-CHANGES.md "2026-12-15, accuracy audit (Duet sweep)".

def _f(d, fid):
    return next((f for f in d.get("fields", []) if f["id"] == fid), None)

def _tl(f):
    """Target as a list (a single target object becomes a one-item list)."""
    t = f.get("target")
    return t if isinstance(t, list) else ([t] if t else [])

def _insert_after(d, new_field, after_id, tid):
    """Add new_field to d.fields and to the section holding after_id, right after it (once)."""
    if _f(d, new_field["id"]):
        return False
    for s in d["sections"]:
        if after_id in s["fields"]:
            i = s["fields"].index(after_id) + 1
            s["fields"].insert(i, new_field["id"])
            d["fields"].append(json.loads(json.dumps(new_field)))
            log.append(f"{tid}: new field {new_field['id']} after {after_id}")
            return True
    raise SystemExit(f"{tid}: {after_id} not in any section")

def _add_refs(d, ids):
    if "references" in d:
        for i in ids:
            if i not in d["references"]:
                d["references"].append(i)

# ---------------------------------------------------------------- GAS-1 flue CO: BPI 2012 "stop work" from 100 ppm
CO_TEXT = ("Lennox EL180UHE: should not exceed 100 ppm; Testo typical under 100 ppm. BPI 2012 (as measured): 0-25 proceed; "
           "26-100 recommend repair; above 100 = stop work until the appliance is serviced and the CO corrected, whatever the "
           "draft result (clean and tune required); above 400 with a draft or spillage failure = emergency: shut off the fuel "
           "to the appliance. ANSI Z21.47's 400 ppm air-free is a lab certification limit, not a field OK value.")
CO_BANDS = [
    {"severity": "ok", "text": "0-25 ppm (BPI: proceed)", "max": 25},
    {"severity": "watch", "text": "26-100 ppm (BPI: recommend fixing)", "min": 25, "max": 100},
    {"severity": "critical", "text": "Above 100 ppm: BPI stop work until the appliance is serviced (clean and tune); Lennox maximum exceeded", "min": 100, "max": 400},
    {"severity": "critical", "text": "Above 400 ppm: BPI stop work; if draft or spillage also fails: emergency, shut off the fuel to the appliance", "min": 400},
]
CO_CHECK = "Stop work until the appliance is serviced and the CO is corrected (BPI 2012); above 400 ppm with a draft or spillage failure: shut off the fuel (emergency)"

def gas1(tid, d):
    f = _f(d, "cb_co_asmeasured")
    if not f:
        return
    t = f["target"]
    if t.get("text") != CO_TEXT or t.get("bands") != CO_BANDS:
        t["text"] = CO_TEXT; t["bands"] = json.loads(json.dumps(CO_BANDS))
        log.append(f"{tid}: cb_co_asmeasured 101-400 ppm is BPI stop work (critical); >400 band names the emergency step (GAS-1)")
    for r in d.get("rules", []):
        if r["id"] == "cb_r_flue_co" and CO_CHECK not in r["suggest_checks"]:
            r["suggest_checks"].insert(0, CO_CHECK)
            log.append(f"{tid}: rule cb_r_flue_co suggests the BPI stop-work step (GAS-1)")

# ---------------------------------------------------------------- GAS-2 draft: one rule per appliance type
def gas2(tid, d):
    f = _f(d, "cb_draft_inwc")
    if not f:
        return
    ts = _tl(f)
    if any(t.get("kind") == "info" for t in ts):
        return
    key = f["show_if"]["any"][0]["field"]  # asset:heat_type or asset:indoor.heat_type
    rng = ts[0]
    rng["when"] = {"field": key, "op": "eq", "value": "induced"}
    rng["text"] = "Testo typical for induced-draft (Category I fan-assisted) furnaces: -0.02 to -0.04 in. w.c."
    info = {"when": {"field": key, "op": "eq", "value": "atmospheric"}, "kind": "info", "status": "verified", "refs": ["C7a"],
            "text": "Testo typical for atmospheric burners: -0.02 to -0.04 in. w.c., not a pass/fail limit. On a draft-hood appliance "
                    "BPI's minimum draft for the outdoor temperature (the Pa reading) governs: at 50 F it is -1.5 Pa (-0.006 in. w.c.). "
                    "1 in. w.c. = 249 Pa."}
    f["target"] = [info, rng]
    log.append(f"{tid}: cb_draft_inwc is info on atmospheric appliances (BPI Pa minimum governs); Testo range kept for induced (GAS-2)")

# ---------------------------------------------------------------- GAS-3 Lennox SureLight: 0.4 uA is drop-out
LENNOX_BANDS = [
    {"severity": "critical", "text": "0.4 uA or less: drop-out", "max": 0.4},
    {"severity": "watch", "text": "Low (above 0.4, below 1.5 uA; Lennox low 0.5-1.4)", "min": 0.4, "min_exclusive": True, "max": 1.5, "max_exclusive": True},
    {"severity": "ok", "text": "Normal (1.5 uA or more)", "min": 1.5},
]
def gas3(tid, d):
    f = _f(d, "gh_flame_ua")
    if not f:
        return
    for t in _tl(f):
        if "lennox_surelight" in json.dumps(t.get("when")) and t.get("bands") != LENNOX_BANDS:
            t["bands"] = json.loads(json.dumps(LENNOX_BANDS))
            log.append(f"{tid}: gh_flame_ua Lennox 0.4 uA is drop-out (critical), watch above 0.4 to below 1.5 (GAS-3)")

# ---------------------------------------------------------------- GAS-4 ambient CO 36-69 ppm: BPI action
AMB_TEXT = ("BPI (ANSI/BPI-1200): 9-35 ppm advise occupant, check sources, ventilate; 36-69 ppm open windows and doors, turn off "
            "all possible CO sources; 70+ terminate, evacuate, call emergency services from outside. OSHA PEL 50 ppm 8-h; NIOSH REL 35 ppm.")
AMB_BAND = "36-69 ppm: open windows and doors, turn off suspected CO sources (BPI); find the source before continuing"
def gas4(tid, d):
    f = _f(d, "cb_ambient_co")
    if not f:
        return
    t = f["target"]
    b = next(b for b in t["bands"] if b.get("min") == 36)
    if b["text"] != AMB_BAND or t["text"] != AMB_TEXT:
        b["text"] = AMB_BAND; t["text"] = AMB_TEXT
        log.append(f"{tid}: cb_ambient_co 36-69 ppm says turn off the sources (GAS-4)")

# ---------------------------------------------------------------- GAS-5 inlet gas pressure: LP text only for LP
def gas5(tid, d):
    for fid in ("gh_inlet_static", "gh_inlet_run"):
        f = _f(d, fid)
        if not f:
            continue
        ts = _tl(f)
        ng = next((t for t in ts if (t.get("when") or {}).get("value") == "ng"), None)
        lp = next((t for t in ts if t.get("text", "").startswith("LP:")), None)
        if not ng or not lp or lp.get("when"):
            continue
        lp["when"] = {"field": ng["when"]["field"], "op": "eq", "value": "lp"}
        ts.append({"kind": "info", "status": "practice", "text": "Set the fuel (asset) to see natural gas or LP examples; the rating plate governs."})
        f["target"] = ts
        log.append(f"{tid}: {fid} LP examples only when fuel = LP; neutral text when fuel is blank (GAS-5)")

# ---------------------------------------------------------------- ELEC-1 net oil pressure: Copeland TI D7.8.1
NET_OIL = {
    "kind": "range", "min": 15, "max": 61, "status": "verified", "refs": ["D10b", "D10"],
    "text": "Copeland semi-hermetics (TI D7.8.1, 2005): normal net oil pressure 1.05-4.2 bar (15-61 psi) above crankcase; the oil "
            "pressure switch cuts out below 0.63 bar (9 psi) after 120 s and cuts back in at 0.95 bar (14 psi). Copeland's 1970 "
            "Refrigeration Manual gave 30-40 psi as normal, adequate down to 10 psi. Other makes: use their manual.",
    "bands": [
        {"severity": "critical", "text": "Below 9 psi: under the oil switch cut-out (0.63 bar); it trips after 120 s", "max": 9, "max_exclusive": True},
        {"severity": "watch", "text": "9-15 psi: below Copeland's normal (1.05 bar), near the switch cut-in (0.95 bar)", "min": 9, "max": 15, "max_exclusive": True},
        {"severity": "ok", "text": "15-61 psi: Copeland normal (1.05-4.2 bar)", "min": 15, "max": 61},
        {"severity": "watch", "text": "Above 61 psi: above Copeland's normal (4.2 bar); check the gauges and the oil pump", "min": 61, "min_exclusive": True},
    ],
}
def elec1(tid, d):
    f = _f(d, "cp_net_oil")
    if f and f.get("target") != NET_OIL:
        f["target"] = json.loads(json.dumps(NET_OIL))
        _add_refs(d, ["D10b"])
        log.append(f"{tid}: cp_net_oil bands per Copeland TI D7.8.1: <9 critical, 9-15 watch, 15-61 ok, >61 watch (ELEC-1)")

# ---------------------------------------------------------------- ELEC-3 amps vs nameplate: highest leg
def elec3(tid, d):
    ids = {f["id"] for f in d.get("fields", [])}
    for f in d.get("fields", []):
        c = f.get("compute")
        if not c or c["fn"] != "ratio_pct" or not isinstance(c["args"][0], str) or not c["args"][0].endswith("_l1"):
            continue
        base = c["args"][0][:-1]
        legs = [c["args"][0]] + [base + n for n in "23" if base + n in ids]
        if len(legs) == 1:
            continue
        f["compute"] = {"fn": "max_ratio_pct", "args": legs + [c["args"][1]]}
        if "highest leg" not in f["label"]:
            f["label"] = f["label"] + " (highest leg)"
        log.append(f"{tid}: {f['id']} uses the highest of {', '.join(legs)} (ELEC-3)")

# ---------------------------------------------------------------- XCHECK-1 head pressure vs the unit's own setting
HPC_SETTING = {
    "id": "hpc_setting_psig", "label": "Control holding pressure (psig)", "short_label": "HPC setting", "type": "number", "unit": "psig",
    "decimals": 0, "modes": ["troubleshooting", "comprehensive"],
    "show_if": {"not": {"field": "hpc_type", "op": "eq", "value": "none"}},
    "help": "The head pressure the control is set to hold, from the valve, the control or the unit IOM. Fan cycling set in F: leave blank.",
    "target": {"kind": "info", "status": "verified", "refs": ["P2-REFR-HC-009", "D12"],
               "text": "Heatcraft condensing units (H-IM-CU-0926 p. 6): dual valve 150 psig medium temp, 100 psig low temp; single valve about 145 psig "
                       "(low temp 100 or 145 by model); fan cycling off at about 70 F condensing. Sporlan sizes flooding charge for about 90 F condensing."},
}
HPC_MARGIN = {
    "id": "cl_hpc_margin", "label": "Head pressure minus control setting", "short_label": "vs HPC setting", "type": "computed", "unit": "psi",
    "decimals": 0, "modes": ["troubleshooting", "comprehensive"],
    "compute": {"fn": "difference", "args": ["cl_psig", "hpc_setting_psig"]},
    "target": {"kind": "min", "min": -25, "severity_when_out": "watch", "status": "practice", "refs": ["D12", "P2-REFR-HC-009"],
               "text": "In cold weather a working control holds the head near its setting. More than about 25 psi below it: the control is not holding "
                       "or the flooding charge is short. A liquid-line reading sits somewhat under the discharge setting while the bypass valve is open; "
                       "25 psi is a practice allowance, not a published figure."},
}
HEAD_LOW = {
    "id": "dx_r_head_low",
    "title": "Condensing below 90 F on a TXV system: head control setting not entered",
    "when": {"all": [{"field": "cl_sat", "op": "lt", "value": 90},
                     {"field": "asset:metering_device", "op": "in", "value": ["txv", "eev"]},
                     {"field": "hpc_setting_psig", "op": "empty"},
                     {"not": {"field": "hpc_type", "op": "eq", "value": "none"}}]},
    "status": "practice",
    "suggest_checks": ["Read the head pressure control's set pressure (valve, control or unit IOM) and enter it under Head pressure control",
                       "Below 90 F can be normal: Heatcraft units hold 100-150 psig (about 46-69 F condensing on R-404A at 5,000 ft)"],
    "possible_causes": ["Head pressure control not holding (only if the head is below the control's own setting)"],
    "refs": ["D12", "P2-REFR-HC-009"],
    "notes": "Sporlan's 90 F is the condensing temperature its flooding-charge method designs for, not a minimum for every unit (D12). "
             "Heatcraft H-IM-CU-0926 p. 6: dual valve 150 psig MT / 100 psig LT; single valve about 145 psig; fan cycling off near 70 F condensing. "
             "Audit XCHECK-1: the old rule blamed the head control on units holding their designed head.",
}
HEAD_BELOW = {
    "id": "dx_r_head_below_setting",
    "title": "Head pressure more than 25 psi below the head control setting",
    "when": {"field": "cl_hpc_margin", "op": "lt", "value": -25},
    "status": "practice",
    "suggest_checks": ["Check the head pressure control valve or fan control and its setting",
                       "Flooding valve: check the receiver liquid seal and the winter flooding charge"],
    "possible_causes": ["Head pressure control not holding", "Short winter flooding charge (flooding valve)"],
    "refs": ["D12", "P2-REFR-HC-009"],
}
def xcheck1(tid, d):
    if tid != "refrigeration-walkin-reachin":
        return
    _insert_after(d, HPC_SETTING, "hpc_setting", tid)
    _insert_after(d, HPC_MARGIN, "cl_sat", tid)
    for i, r in enumerate(d["rules"]):
        if r["id"] == "dx_r_head_low" and r != HEAD_LOW:
            d["rules"][i] = json.loads(json.dumps(HEAD_LOW))
            log.append(f"{tid}: dx_r_head_low only when no head control setting is entered; practice; no 'winter flooding' cause (XCHECK-1)")
    if not any(r["id"] == HEAD_BELOW["id"] for r in d["rules"]):
        i = next(i for i, r in enumerate(d["rules"]) if r["id"] == "dx_r_head_low") + 1
        d["rules"].insert(i, json.loads(json.dumps(HEAD_BELOW)))
        log.append(f"{tid}: new rule dx_r_head_below_setting (XCHECK-1)")
    _add_refs(d, ["P2-REFR-HC-009"])

# ---------------------------------------------------------------- XCHECK-2 Copeland Comfort Alert vs CoreSense keys
COMFORT_ALERT = {f"copeland-cp-{n:03d}" for n in range(5, 14)}
CORESENSE = {f"copeland-cp-{n:03d}" for n in range(14, 23)}
def xcheck2(tid, d):
    if tid != "refrigeration-walkin-reachin--copeland":
        return
    for e in d["fault_codes"]:
        if e["id"] in COMFORT_ALERT and e.get("models") != ["Z*"]:
            e["models"] = ["Z*"]; e["scope_keys"] = ["condensing_unit.compressor_model"]
            log.append(f"{tid}: {e['id']} (Comfort Alert) scoped to Copeland scroll models Z* by compressor model (XCHECK-2)")
        if e["id"] in CORESENSE and e.get("scope_keys") != ["condensing_unit.compressor_model"]:
            e["scope_keys"] = ["condensing_unit.compressor_model"]
            log.append(f"{tid}: {e['id']} (CoreSense) scoped by compressor model (XCHECK-2)")

# ---------------------------------------------------------------- VFD-1 drive supply window from its rated range
DRIVE_CLASS = {"key": "drive_supply_class", "label": "Drive supply voltage class (from the drive tag)", "type": "choice",
               "choices": [{"value": "208_240", "label": "208-240 V"}, {"value": "380_480", "label": "380-480 V"}]}
def _vfd_targets(old_rel):
    return [
        {"when": {"field": "asset:drive_supply_class", "op": "eq", "value": "208_240"}, "kind": "range", "min": 176.8, "max": 264,
         "status": "verified", "refs": ["E1a"],
         "text": "ABB ACH580 208-240 V drive: +10/-15% of the rated range, 176.8-264 V (208 -15% to 240 +10%). Other makes: check the drive manual."},
        {"when": {"field": "asset:drive_supply_class", "op": "eq", "value": "380_480"}, "kind": "range", "min": 323, "max": 528,
         "status": "verified", "refs": ["E1a"],
         "text": "ABB ACH580/ACS580 380-480 V drive: +10/-15% of the rated range, 323-528 V (380 -15% to 480 +10%). Other makes: check the drive manual."},
        dict(old_rel, text="ABB ACH580/ACS580: +10% / -15% of the rated supply voltage. For a 208-240 or 380-480 V drive pick the supply "
                           "class on the asset; otherwise enter the drive's one rated voltage as rated voltage."),
    ]
def vfd1(tid, d):
    if tid != "vfd":
        return
    if not any(a["key"] == "drive_supply_class" for a in d["asset_fields"]):
        i = next(i for i, a in enumerate(d["asset_fields"]) if a["key"] == "nameplate_volts") + 1
        d["asset_fields"].insert(i, json.loads(json.dumps(DRIVE_CLASS)))
        log.append(f"{tid}: asset field drive_supply_class (VFD-1)")
    for fid in ("pw_v_l1_l2", "pw_v_l2_l3", "pw_v_l1_l3"):
        f = _f(d, fid)
        ts = _tl(f)
        if any((t.get("when") or {}).get("field") == "asset:drive_supply_class" for t in ts):
            continue
        rel = next(t for t in ts if t.get("kind") == "relative")
        f["target"] = _vfd_targets(rel)
        log.append(f"{tid}: {fid} window from the drive's rated range (208-240 V: 176.8-264 V) (VFD-1)")

# ---------------------------------------------------------------- VFD-2 output current limit from site elevation
DRV_LIMIT = {
    "id": "drv_out_limit_pct", "label": "Output current limit at this elevation", "short_label": "Limit at elev.", "type": "computed",
    "unit": "%", "decimals": 1, "modes": ["troubleshooting", "comprehensive"],
    "compute": {"fn": "linear_derate", "args": [100, "setting:site_elevation_ft", 3281, 0.003048]},
    "target": {"kind": "info", "status": "verified", "refs": ["E7a"],
               "text": "ABB ACS580: rated output current derates 1% per 100 m (328 ft) above 1000 m (3,281 ft): about 94.8% at 5,000 ft, "
                       "88.7% at 7,000 ft, 82.6% at 9,000 ft. Above 104 F ambient ABB derates a further 1% per C (1.8 F), not included here."},
}
DRV_PCT_TARGET = {
    "kind": "max", "max": 95, "max_from": "drv_out_limit_pct", "severity_when_out": "watch", "status": "verified", "refs": ["E7a", "E7b"],
    "text": "At or below the drive's rated output current derated for this site's elevation (ABB ACS580: 1% per 100 m above 1000 m; limit "
            "shown above). Above 104 F ambient ABB derates a further 1% per C (1.8 F); how the two combine was not confirmed.",
}
def vfd2(tid, d):
    if tid != "vfd":
        return
    _insert_after(d, DRV_LIMIT, "drv_rated_a", tid)
    f = _f(d, "drv_out_pct_drive")
    if f.get("target") != DRV_PCT_TARGET:
        f["target"] = json.loads(json.dumps(DRV_PCT_TARGET))
        log.append(f"{tid}: drv_out_pct_drive limit follows site elevation instead of a fixed 95% (VFD-2)")

# ---------------------------------------------------------------- VFD-3 drive input imbalance: the drive maker's limit
VFD_IMB = {
    "kind": "max", "max": 3, "status": "verified", "refs": ["A3", "E1c"],
    "text": "Drive input: the drive maker's limit governs (ABB: max +/-3% of nominal phase-to-phase voltage; other makes: see the drive "
            "manual). NEMA % unbalance = max deviation from average / average x 100. The drive feeds the motor its own balanced output, so "
            "NEMA motor derating (above 1%) applies only when the motor runs across the line in bypass; NEMA: do not run a motor above 5%.",
    "bands": [
        {"severity": "ok", "text": "1% or less", "max": 1},
        {"severity": "watch", "text": "Above 1%: a motor run in bypass needs derating (NEMA); within ABB's 3% drive limit", "min": 1, "max": 3},
        {"severity": "alert", "text": "Above 3%: over ABB's drive input limit; check supply and connections", "min": 3, "max": 5},
        {"severity": "critical", "text": "Above 5%: NEMA: do not run a motor in bypass; far over drive input limits", "min": 5},
    ],
}
def vfd3(tid, d):
    if tid != "vfd":
        return
    f = _f(d, "pw_v_imbalance")
    if f.get("target") != VFD_IMB:
        f["target"] = json.loads(json.dumps(VFD_IMB))
        log.append(f"{tid}: pw_v_imbalance alert at the drive maker's 3%, not a rooftop unit's 2% (VFD-3)")
    for r in d["rules"]:
        if r["id"] == "pw_r_v_imb" and r["when"].get("value") != 3:
            r["when"]["value"] = 3
            r["title"] = "Voltage imbalance above 3% (drive input limit)"
            r["refs"] = sorted(set(r["refs"]) | {"E1c"})
            log.append(f"{tid}: rule pw_r_v_imb fires above 3% (VFD-3)")
    _add_refs(d, ["E1c"])

# ---------------------------------------------------------------- BOIL-1 secondary low-water cutoff
LWCO_TEXT = ("Some jurisdictions require two automatic low-water fuel cutoffs on automatically fired, unattended steam boilers, with no "
             "input threshold (Virginia 16VAC25-50-440 A: at least two, the lower one with safety shutdown and lockout; miniature "
             "boilers excepted). Check the local boiler rules (Colorado's not checked). McDonnell & Miller recommend a secondary LWCO on "
             "all steam boilers. ASME CSD-1 requires at least one LWCO on steam boilers.")
def boil1(tid, d):
    f = _f(d, "st_lwco2_ok")
    if f and f["target"]["text"] != LWCO_TEXT:
        f["target"]["text"] = LWCO_TEXT
        f["target"]["refs"] = ["VA-16VAC25-50-440", "C10b", "C9f"]
        _add_refs(d, ["VA-16VAC25-50-440"])
        log.append(f"{tid}: st_lwco2_ok says some jurisdictions require two cutoffs (BOIL-1)")

# ---------------------------------------------------------------- BOIL-2 condensing threshold at altitude
BOIL2_ADD = (" At about 5,000 ft the flue gas dew point is about 7 F lower (calculated: roughly 120 F at 5% O2, 110 F at 10% O2).")
def boil2(tid, d):
    f = _f(d, "hw_return_temp")
    if not f:
        return
    t = next(t for t in _tl(f) if (t.get("when") or {}).get("value") == "condensing")
    if BOIL2_ADD.strip() not in t["text"]:
        t["text"] += BOIL2_ADD
        log.append(f"{tid}: hw_return_temp notes the lower dew point at 5,000 ft (BOIL-2)")

# ---------------------------------------------------------------- DX-1 walk-in superheat: no AC fallback, TXV/EEV only
METER_OK = {"any": [{"field": "asset:metering_device", "op": "empty"}, {"field": "asset:metering_device", "op": "in", "value": ["txv", "eev"]}]}
def dx1(tid, d):
    if tid != "refrigeration-walkin-reachin":
        return
    f = _f(d, "ce_sh")
    ts = _tl(f)
    if any(t.get("kind") == "info" for t in ts):
        return
    out = []
    for t in ts:
        app = (t.get("when") or {}).get("value", "ac")
        t["when"] = {"all": [{"field": "asset:application", "op": "eq", "value": app}, METER_OK]}
        out.append(t)
    out.append({"when": {"field": "asset:metering_device", "op": "in", "value": ["fixed", "captube", "axv"]}, "kind": "info", "status": "verified",
                "refs": ["D9"], "text": "Sporlan's superheat figures are TXV settings. Capillary tube, fixed orifice or AXV: use the equipment maker's charging spec."})
    out.append({"kind": "info", "status": "verified", "refs": ["D9"],
                "text": "Pick the refrigeration application (asset) to see Sporlan's suggested superheat; the unit cooler maker's value governs where it gives one."})
    f["target"] = out
    log.append(f"{tid}: ce_sh ranges need the application and a TXV/EEV; no AC fallback (DX-1)")
    g = _f(d, "cs_sh")
    for t in _tl(g):
        if t.get("relative_to") == "cs_target_sh" and "indoor wet bulb" in t["text"]:
            t["text"] = ("Fixed orifice / capillary tube: charge to the equipment maker's spec; if it gives a target suction superheat, enter it "
                         "below. Flag: more than 5 F from that target (a soft flag borrowed from the California Title 24 RA3.2 AC installer "
                         "tolerance; the maker's tolerance governs).")
            t["status"] = "practice"
            log.append(f"{tid}: cs_sh fixed-orifice text no longer cites the AC wet-bulb chart (DX-1)")

# ---------------------------------------------------------------- AIR-1 / M7 split vs target
SPLIT_TEXT = ("Title 24 RA3.2 (2008): within +/-3 F of the target split passes (installer tolerance; HERS raters use +/-4 F). More than 3 F "
              "above target: low airflow. More than 3 F below target after remeasuring: airflow passes, but capacity is likely low from "
              "another fault (charge, etc.).")
def _split_target(refs, high_sev, extra):
    return {"kind": "range", "min": -3, "max": 3, "status": "secondary", "refs": refs, "text": SPLIT_TEXT + extra,
            "bands": [{"severity": "watch", "text": "More than 3 F below target: airflow passes; check capacity (charge, etc.)", "max": -3, "max_exclusive": True},
                      {"severity": "ok", "text": "Within +/-3 F of target", "min": -3, "max": 3},
                      {"severity": high_sev, "text": "More than 3 F above target: low airflow" + (" likely (sea-level table; confirm airflow)" if high_sev == "watch" else ""),
                       "min": 3, "min_exclusive": True}]}
# Pressure ratio at the same temperature: 13.66 / 14.696 psia = 0.93 at 2,000 ft, 12.23 / 14.696 = 0.83 at 5,000 ft. For the same
# sensible load and cfm the split goes with 1 / density: 20 F / 0.83 = 24 F. The 2,000 ft cut-off is a judgment call, not a source.
SPLIT_ALT_TEXT = (" The table has no altitude correction. At the same temperature, air at 2,000 ft is about 7% thinner (about 17% at "
                  "5,000 ft), so the same airflow moves less air by weight and the split runs higher, by up to about 4 F on a 20 F split "
                  "at 5,000 ft. A deviation here is a prompt to check airflow, not a verdict.")
SPLIT_ALT_OLD = (" The table has no altitude correction: at 2,000 ft or more air is about 7% or more thinner, enough to "
                 "eat the 3 F tolerance, so a deviation here is a prompt to check airflow, not a verdict.")
def air1(tid, d):
    f = _f(d, "air_split_dev")
    if not f:
        return
    if isinstance(f.get("target"), list):
        t = f["target"][0]
        if SPLIT_ALT_OLD in t.get("text", ""):
            t["text"] = t["text"].replace(SPLIT_ALT_OLD, SPLIT_ALT_TEXT)
            log.append(f"{tid}: air_split_dev altitude note says how much thinner the air is and what that does to the split (AIR-1)")
        return
    refs = f["target"]["refs"]
    alt = _split_target(refs, "watch", SPLIT_ALT_TEXT)
    alt = dict({"when": {"field": "setting:site_elevation_ft", "op": "gte", "value": 2000}}, **alt)
    f["target"] = [alt, _split_target(refs, "alert", "")]
    log.append(f"{tid}: air_split_dev low side is watch; at 2,000 ft or more both sides watch (AIR-1, M7)")

# ---------------------------------------------------------------- CHIL-1 / CHIL-2 AIM Act leak rule wording
LEAK_INSP = ("AIM Act 40 CFR 84.106(g) (15 lb+ HFC): leak inspections are required after an appliance exceeds its leak-rate threshold: "
             "commercial and industrial process refrigeration 500 lb+ quarterly until four quarters in a row without excess leakage; "
             "15 to under 500 lb, and comfort cooling, annually until one year without it. Not required where an automatic leak "
             "detection system (audited or calibrated annually) monitors the appliance. Section 608 (50 lb+ ODS) has its own rules.")
AIM_OLD = "AIM Act 40 CFR 84.106 applies from Jan 1, 2026 to 15 lb+ HFC (or GWP > 53 substitute) appliances."
AIM_NEW = ("AIM Act 40 CFR 84.106 applies from Jan 1, 2026 to 15 lb+ HFC (or GWP > 53 substitute) appliances, except the residential "
           "and light commercial AC and heat pump subsector (84.106(a)(3)(ii)); check whether this unit falls in it.")
def chil(tid, d):
    f = _f(d, "cm_leak_insp_date")
    if f and f["target"]["text"] != LEAK_INSP:
        f["target"]["text"] = LEAK_INSP
        log.append(f"{tid}: cm_leak_insp_date: inspections follow an exceeded leak rate, not a standing schedule (CHIL-1)")
    if tid in ("split-ac-hp", "wall-mount-ac", "rtu-heat-pump", "rtu-gas-electric"):
        for s in d["sections"]:
            if s["id"] == "circ_refrig_log" and AIM_OLD in (s.get("description") or ""):
                s["description"] = s["description"].replace(AIM_OLD, AIM_NEW)
                log.append(f"{tid}: circ_refrig_log names the residential / light commercial AC-HP exclusion (CHIL-2)")

# ---------------------------------------------------------------- REFCRAC-1 Heatcraft unit cooler superheat
HC_SH = {"field": "ce_sh", "targets": [{
    "when": {"all": [{"field": "asset:application", "op": "in", "value": ["medium_temp", "low_temp"]}, METER_OK]},
    "kind": "range", "min": 6, "max": 10, "severity_when_out": "watch", "status": "verified", "refs": ["P2-REFR-HC-019"],
    "text": "Heatcraft unit coolers (H-IM-UC-0626 p. 6): 6-10 F superheat at a 10 F design TD; at higher TDs 12-15 F as required. "
            "A minimum compressor suction superheat of 20 F may override this on systems with short line runs."}]}
def refcrac1(tid, d):
    if tid != "refrigeration-walkin-reachin--heatcraft-evaporator":
        return
    ov = d.setdefault("target_overrides", [])
    if not any(o["field"] == "ce_sh" for o in ov):
        ov.append(json.loads(json.dumps(HC_SH)))
        log.append(f"{tid}: target_override ce_sh 6-10 F (Heatcraft unit coolers, 10 F TD) (REFCRAC-1)")

# ---------------------------------------------------------------- M23 IT inlet: A1 allowable top derated for elevation
A1_MAX = {
    "id": "it_inlet_a1_max", "label": "A1 allowable inlet maximum at this elevation", "short_label": "A1 max at elev.", "type": "computed",
    "unit": "F", "decimals": 1, "modes": ["troubleshooting", "comprehensive"],
    "compute": {"fn": "linear_derate", "args": [89.6, "setting:site_elevation_ft", 2953, 0.0018288]},
    "target": {"kind": "info", "status": "secondary", "refs": ["B11a"],
               "text": "ASHRAE class A1 allowable 89.6 F (32 C) at sea level, derated 1.8 F per 984 ft (1 C per 300 m) above 2,953 ft (900 m): "
                       "about 85.9 F at 5,000 ft (rule read in IBM's reproduction of the ASHRAE table)."},
}
def m23(tid, d):
    if tid != "crac-crah":
        return
    _insert_after(d, A1_MAX, "it_inlet_db", tid)
    t = _f(d, "it_inlet_db")["target"]
    up = [b for b in t["bands"] if b.get("min") == 80.6]
    top = [b for b in t["bands"] if b.get("min") == 89.6]
    if up and not up[0].get("max_from"):
        up[0]["max_from"] = "it_inlet_a1_max"
        up[0]["text"] = "Above recommended, inside A1 allowable (derated for elevation)"
        top[0]["min_from"] = "it_inlet_a1_max"; top[0]["min_exclusive"] = True
        top[0]["text"] = "Above A1 allowable (89.6 F at sea level, about 85.9 F at 5,000 ft)"
        t["text"] = ("ASHRAE TC 9.9 (5th ed.) recommended: 64.4-80.6 F (18-27 C) at the IT inlet. A1 allowable 59-89.6 F (15-32 C) at sea "
                     "level; the top derates 1.8 F per 984 ft above 2,953 ft (about 85.9 F at 5,000 ft).")
        log.append(f"{tid}: it_inlet_db A1 allowable top follows site elevation (85.9 F at 5,000 ft) (M23)")

# ---------------------------------------------------------------- M25 Vertiv high head pressure: no R-407C number on every unit
VRT1 = ("Head pressure switch opened the compressor contactor and signalled the control. The setting depends on the model: "
        "Challenger 3000 / ITR (R-407C) 360 psig; current Liebert DS 400 psig nominal (note vertiv-vrt-021); others: the unit tag or manual.")
def m25(tid, d):
    if tid != "crac-crah--vertiv":
        return
    e = next(e for e in d["fault_codes"] if e["id"] == "vertiv-vrt-001")
    if e["meaning"] != VRT1:
        e["meaning"] = VRT1
        log.append(f"{tid}: vertiv-vrt-001 no longer gives Challenger's 360 psig as every unit's cut-out (M25)")

# ---------------------------------------------------------------- M26 capacitor and drive terminal safety text
CAP_SAFETY = "Power off, discharge through a resistor, remove a lead, test each section of a dual capacitor separately."
DRV_SAFETY = ("Disconnect input power and wait the drive's discharge time (ABB: 5 minutes), then verify with a meter that L1, L2, L3 and "
              "UDC+, UDC- to PE are near 0 V before putting a tool on the power terminals.")
def m26(tid, d):
    for f in d.get("fields", []):
        if f["id"].endswith("_cap_meas") and not f.get("safety"):
            f["safety"] = CAP_SAFETY
            log.append(f"{tid}: {f['id']} safety text (M26)")
        if f["id"] == "dm_terminals_ok" and not f.get("safety"):
            f["safety"] = DRV_SAFETY
            f["source_refs"] = sorted(set(f.get("source_refs", [])) | {"E4"})
            _add_refs(d, ["E4"])
            log.append(f"{tid}: dm_terminals_ok discharge-wait safety text (M26)")

# ---------------------------------------------------------------- M4 heater amps at the measured voltage
EH_RATED = {"id": "eh_rated_v", "label": "Heater rated voltage (the voltage of the kW rating)", "short_label": "Heater rated V",
            "type": "number", "unit": "V", "decimals": 0,
            "help": "Heater kits list kW at a voltage, often 240 V (and again at 208 V). Leave blank if the kW is rated at the measured voltage."}
EH_TEXT = ("Resistive heater: power goes with voltage squared, so amps = rated kW x 1000 x (V / V rated)^2 / V (three phase: / (V x 1.732)). "
           "Example: 10 kW rated at 240 V draws about 36 A on 208 V, not 48 A. Without a rated voltage the kW is taken at the measured voltage.")
CC_TEXT_OLD = "Ohm's law estimate using the unit supply voltage (enter the heater's own voltage if it differs). Example (unverified arithmetic): 90 W at 240 V is about 0.38 A."
CC_TEXT_NEW = ("Ohm's law at the supply voltage, scaled from the heater's rated voltage (power goes with voltage squared): 90 W rated at 240 V "
               "is about 0.38 A on 240 V and 0.33 A on 208 V.")
EH_EXPECTED_LABEL = "Expected heater amps (at the measured voltage)"


def m4(tid, d):
    f = _f(d, "eh_a_expected")
    if f and len(f["compute"]["args"]) == 4:
        _insert_after(d, EH_RATED, "eh_kw", tid)
        f["compute"]["args"].append("eh_rated_v|eh_v")
        f["target"]["text"] = EH_TEXT
        log.append(f"{tid}: eh_a_expected scales rated kW to the measured voltage (M4)")
    if f and f.get("label") != EH_EXPECTED_LABEL:
        # the old labels spelled out kW x 1000 / V, and two said "single phase" although the compute follows the asset phase
        f["label"] = EH_EXPECTED_LABEL
        log.append(f"{tid}: eh_a_expected label no longer spells out a formula that leaves out the voltage correction (M4)")
    for fid, short in (("eh_kw", "Heater kW"), ("eh_v", "Heater V")):
        x = _f(d, fid) if f else None
        if x and not x.get("short_label"):
            x["short_label"] = short
            log.append(f"{tid}: {fid} short label '{short}' (shorter printed formula)")
    g = _f(d, "cp_cc_expected")
    if g and len(g["compute"]["args"]) == 4:
        wkey = g["compute"]["args"][0].removeprefix("asset:")
        vkey = wkey.replace("crankcase_heater_w", "crankcase_heater_v")
        wa = next(a for a in d["asset_fields"] if a["key"] == wkey)
        if not any(a["key"] == vkey for a in d["asset_fields"]):
            va = dict(wa, key=vkey, label="Crankcase heater rated voltage", unit="V")
            va.pop("ocr_keys", None)
            d["asset_fields"].insert(d["asset_fields"].index(wa) + 1, va)
        g["compute"]["args"].append(f"asset:{vkey}|pw_v_l1_l2")
        g["label"] = "Expected heater amps (at the supply voltage)"
        g["target"]["text"] = g["target"]["text"].replace(CC_TEXT_OLD, CC_TEXT_NEW)
        log.append(f"{tid}: cp_cc_expected scales the heater's rated watts to the supply voltage; asset {vkey} (M4)")


# ---------------------------------------------------------------- references for the Duet audit 03 fixes
D10B = {
    "id": "D10b",
    "topic": "Net oil pressure, Copeland semi-hermetic compressors (oil pressure safety control)",
    "value": "Normal net oil pressure 1.05-4.2 bar (15.2-60.9 psi) above crankcase pressure. The oil pressure switch trips when the "
             "differential stays below 0.63 bar (9.1 psi) for 120 s. OPS1 cut-out 0.63 +/- 0.15 bar, cut-in 0.95 +/- 0.15 bar (about "
             "14 psi); electro-mechanical switch cut-out 0.63 +/- 0.14 bar, cut-in 0.90 +/- 0.1 bar; SENTRONIC+ cut-out 0.55 +/- 0.1 bar, "
             "cut-in 0.9 +/- 0.1 bar, delay 120 +/- 15 s.",
    "unit": "bar / psi (net oil pressure)",
    "conditions": "Copeland semi-hermetic reciprocating compressors with oil pumps (DLH, D2-D8 in the document's tables); Application "
                  "Engineering Europe. 1 bar = 14.504 psi. Other makes (Bitzer, Carlyle) not checked.",
    "status": "verified",
    "notes": "Read 2026-12-15 through a fetch tool on Copeland's own media site (accuracy audit ELEC-1, Duet sweep). Its normal band "
             "replaces the 1970 Refrigeration Manual's '30 to 40 psi' (D10); both put the floor at about 9-10 psi.",
    "sources": [{"title": "Oil Pressure Safety Control for Semi-Hermetics, Technical Information D7.8.1/0704-0705/E (Jul-05)",
                 "publisher": "Copeland (Application Engineering Europe)",
                 "url": "https://media.copeland.com/af2a4d25-e3a9-4834-ae22-b16b01043bc8/EN_TI_D070801_OilPressureSafety.pdf",
                 "quote": "'Normal oil pressure is between 1.05 and 4.2 bar higher than crankcase pressure.' 'If the differential is lower "
                          "than 0.63 Bar, the oil pressure switch should trip.' '...the compressor will be stopped after a 120 seconds "
                          "delay.' OPS1: 'Cut-in pressure (fixed) 0,95 bar +/- 0,15 bar'; 'Cut-out pressure (fixed) 0,63 bar +/- 0,15 bar'."}],
    "origin": "accuracy audit 2026-12-15 (Duet finding ELEC-1, re-read by Claude)",
}
VA440 = {
    "id": "VA-16VAC25-50-440",
    "topic": "Automatic low-water fuel cutoffs on steam boilers (a state rule)",
    "value": "Automatically fired, unattended steam or vapor system boilers shall be equipped with at least two automatic low-water fuel "
             "cutoffs; the lower one causes safety shutdown and lockout (its manual reset may be built in). Miniature boilers excepted. "
             "Paragraph A sets no input threshold.",
    "unit": None,
    "conditions": "Virginia boiler and pressure vessel rules. Other states differ; many exempt private residences. Colorado's rules not "
                  "checked; ASME CSD-1 not read (paywalled).",
    "status": "verified",
    "notes": "Read 2026-12-15 through a fetch tool (accuracy audit BOIL-1), which summarized paragraph A instead of quoting it whole; "
             "Duet's read of the same paragraph agrees. The 400,000 Btu/h figure in this section is in paragraph D (forced-circulation "
             "coil or water-tube boilers).",
    "sources": [{"title": "16VAC25-50-440. Automatic low-water fuel cutoff and/or water-feeding device.",
                 "publisher": "Virginia Administrative Code (Safety and Health Codes Board)",
                 "url": "https://law.lis.virginia.gov/admincode/title16/agency25/chapter50/section440/",
                 "quote": "Paragraph A (as read): automatically fired, unattended steam or vapor system boilers 'shall be equipped with at "
                          "least two automatic low-water fuel cutoffs'; miniature boilers excepted; the lower cutoff causes safety shutdown "
                          "and lockout."}],
    "origin": "accuracy audit 2026-12-15 (Duet finding BOIL-1, re-read by Claude)",
}
D13_OLD = ("Leak inspections: commercial and IPR 500 lb or more quarterly; commercial and IPR 15 to under 500 lb annually; comfort "
           "cooling and other annually.")
D13_NEW = ("Leak inspections (84.106(g)), only after an appliance exceeds its leak-rate threshold: commercial and IPR 500 lb or more "
           "quarterly until four quarters in a row without excess leakage; commercial and IPR 15 to under 500 lb, and comfort cooling "
           "and other, annually until one year without it; not required where an automatic leak detection system audited or "
           "calibrated annually monitors the appliance.")
IBM_ASHRAE = {"title": "Environmental design criteria (ASHRAE classes, Tables 1 and 2)",
              "publisher": "IBM Documentation (reproduces the ASHRAE thermal guideline tables)",
              "url": "https://www.ibm.com/docs/P9ESS/p9ebe/p9ebe_tempandhumiditydesign.htm",
              "quote": "A1 allowable '15°C - 32°C (59°F - 90°F)'. Table 2, Note 1: 'derate maximum allowable dry-bulb temperature 1°C "
                       "(1.8°F) per 300 m (984 ft) above 900 m (2953 ft)'."}
B11A_OLD = "the derating rule was not verified here; check the book."
B11A_NEW = ("the derating rule was read 2026-12-15 in IBM's reproduction of the ASHRAE table (secondary): 1 C (1.8 F) per 300 m "
            "(984 ft) above 900 m (2,953 ft), so about 29.9 C (85.9 F) at 1,524 m (5,000 ft). The ASHRAE book itself not read.")

ACH580_01_HW = {"title": "ACH580-01 Hardware Manual (manualslib copy)",
                "publisher": "ABB",
                "url": "https://www.manualslib.com/manual/2936072/Abb-Ach580-01.html?page=287",
                "doc_number": "not visible", "revision": "not visible",
                "hosted_by": "manualslib.com (stored copy)",
                "page": "Technical data, Electrical power network specification (manualslib pp. 286-287)"}
# Read 2026-12-15 (fetch tool; quotes as captured). One source entry per reference, each with its own quote.
ABB_HW_QUOTES = {
    "E1a": ("ACH580-01-xxxx-2 drives: Input voltage range 3~ 208...240 V AC +10%...-15%. ACH580-01-xxxx-4 drives: "
            "Input voltage range 3~ 380...480 V AC +10%...-15%. ACH580-01-xxxx-6 drives: Input voltage range 3~ 525...600 V AC +10%...-15%.",
            "The ACH580-01 hardware manual's table now read (2026-12-15, manualslib copy p. 286) and agrees with the flyer; it also lists "
            "525-600 V (-6 drives) +10%/-15%. "),
    "E1b": ("47 to 63 Hz. This is indicated in the type designation label as typical input frequency level f1 (50/60 Hz).",
            "2026-12-15: the ACH580-01 hardware manual (manualslib copy p. 287) gives 47 to 63 Hz, the same as the ACS580-01 manual. "),
    "E1c": ("Imbalance: Max. \u00b1 3% of nominal phase to phase input voltage",
            "2026-12-15: now read in the ACH580-01 hardware manual itself (manualslib copy p. 287), same figure. "),
}


def fix_references_03():
    p = os.path.join(ROOT, "references.json")
    d, ea, nl = load(p)
    R = d["references"]
    before = json.dumps(d)
    ids = {r["id"] for r in R}
    for new in (D10B, VA440):
        if new["id"] not in ids:
            R.append(json.loads(json.dumps(new)))
            log.append(f"references.json: added {new['id']}")
    d13 = next(r for r in R if r["id"] == "D13")
    if D13_OLD in d13["value"]:
        d13["value"] = d13["value"].replace(D13_OLD, D13_NEW)
        log.append("references.json: D13 leak inspections follow an exceeded leak rate (CHIL-1)")
    b11 = next(r for r in R if r["id"] == "B11a")
    if not any(s.get("url") == IBM_ASHRAE["url"] for s in b11["sources"]):
        b11["sources"].append(json.loads(json.dumps(IBM_ASHRAE)))
        b11["notes"] = b11["notes"].replace(B11A_OLD, B11A_NEW)
        log.append("references.json: B11a quotes the A1 altitude derate (M23)")
    for rid, (quote, note) in ABB_HW_QUOTES.items():
        r = next(x for x in R if x["id"] == rid)
        if any(src.get("url", "").startswith(ACH580_01_HW["url"].split("?")[0]) for src in r["sources"]):
            continue
        src = json.loads(json.dumps(ACH580_01_HW))
        src["quote"] = quote
        r["sources"].insert(0, src)
        r["notes"] = note + r.get("notes", "")
        if rid == "E1c":
            r["conditions"] = ("Read in the ACH580-01 hardware manual and the ACH580-31 / ACQ580-31 208/230 V ULH hardware manual "
                               "supplement, Electrical power network specification; the research also lists ACS580-01.")
        log.append(f"references.json: {rid} quotes the ACH580-01 hardware manual")
    if json.dumps(d) != before:
        save(p, d, ea, nl)

FIXES_03 = [gas1, gas2, gas3, gas4, gas5, elec1, elec3, xcheck1, xcheck2, vfd1, vfd2, vfd3, boil1, boil2, dx1, air1, chil, refcrac1, m23, m25, m26, m4]


def main():
    fix_reference()
    fix_references_03()
    for p in sorted(glob.glob(os.path.join(ROOT, "templates", "*.json")) + glob.glob(os.path.join(ROOT, "overlays", "*.json"))):
        if p.endswith("index.json"):
            continue
        d, ea, nl = load(p)
        tid = d["id"]
        before = json.dumps(d)
        for f in d.get("fields", []):
            if f["id"] == "cp_megger" and f.get("target") != MEGGER_TARGET:
                f["target"] = json.loads(json.dumps(MEGGER_TARGET))
                log.append(f"{tid}: cp_megger target -> Copeland AE4-1294 R1 bands")
        for o in d.get("target_overrides", []):
            if o.get("field") == "cp_megger":
                log.append(f"{tid}: NOTE target_override on cp_megger left as is; check it by hand")
        assets = {a["key"] for a in d.get("asset_fields", [])}
        for pt in d.get("pattern_tables", []):
            for row in pt["rows"]:
                if row["label"] in TXV_ROWS and "when" not in row:
                    if "metering_device" not in assets:
                        log.append(f"{tid}: WARNING {pt['id']} row '{row['label']}' left unconditioned: no metering_device asset field")
                        continue
                    row["when"] = json.loads(json.dumps(TXV_WHEN))
                    log.append(f"{tid}: {pt['id']} row '{row['label']}' scored only for a TXV (or metering device not entered)")
        for fix in FIXES_03:
            fix(tid, d)
        if json.dumps(d) != before:
            save(p, d, ea, nl)
    print("\n".join(log) or "nothing to change")

main()
