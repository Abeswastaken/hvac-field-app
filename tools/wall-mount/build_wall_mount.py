#!/usr/bin/env python3
"""Builds the wall-mount packaged AC base template (optional electric heat) and its Bard and Marvair overlays.

Base: derived from rtu-heat-pump.json (same power / controls / airflow / Emerson refrigerant / motor / drain /
steps / findings sections), minus the heat-pump section and the Honeywell JADE economizer section, plus:
  - electric heat: heat rise, airflow by heat-rise method, limits/TCO, wiring
  - ventilation (fresh-air damper / economizer / ERV / CRV)
  - wall-mount items (wall seal, condensate hose, outdoor coil recirculation, voltage tap, phase monitor, lead/lag)
Overlays: facts read 2026-12-08 in Bard 2100-789C and Marvair P/N 01655 Rev. 22 (see REFS below).

Idempotent: rewrites data/templates/wall-mount-ac.json, the two overlays, both index entries and the WM-*
reference entries. Run from the repo root:  python3 tools/wall-mount/build_wall_mount.py
"""
import collections, copy, json, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")
P = lambda *a: os.path.join(ROOT, *a)
TODAY = "2026-12-08"
BASE_ID, BASE_VER = "wall-mount-ac", "1.0.0"
TS = ["troubleshooting", "comprehensive"]
TCO = ["troubleshooting", "comprehensive", "operational"]


_FMT = {}


def load(p):
    s = open(p).read()
    d = json.loads(s)
    _FMT[os.path.abspath(p)] = json.dumps(d, indent=1, ensure_ascii=True) == s.rstrip("\n")
    return d


def save(p, d):
    ea = _FMT.get(os.path.abspath(p), True)  # keep each existing file's escaping style
    open(p, "w").write(json.dumps(d, indent=1, ensure_ascii=ea) + "\n")


# ---------------------------------------------------------------- references
BARD_SRC = {"title": "Installation Instructions, 11EER WA Series Wall Mount Air Conditioner (W18AY-W36AY, W18LY-W36LY)",
            "publisher": "Bard Manufacturing Company, Inc.", "url": "https://www.bardwallmount.com/files/2100-789.pdf",
            "doc_number": "2100-789C", "revision": "C (supersedes 2100-789B)", "date": "2024-05-07",
            "hosted_by": "bardwallmount.com (Bard)"}
MARV_SRC = {"title": "ComPac Installation & Operation Manual (AVPA 12-72, HVEA 24-60, AVHA 12-60, HVESA 36-60, AVHSA72)",
            "publisher": "Marvair (Airxcel)", "url": "https://marvair.com/doc/73/ComPac%20AVPAAVHAHVEAHVESAAVHSA%20Manual%20Rev.22",
            "doc_number": "P/N 01655", "revision": "Rev. 22", "date": "2019-03", "hosted_by": "marvair.com (Marvair)"}
READ_NOTE = ("Read 2026-12-08 through an automated text extraction of the manufacturer PDF; quote is as extracted. "
             "Confirm on the unit's own label / manual revision before treating as a hard limit.")


def ref(rid, topic, value, unit, conditions, src, page, quote, status="verified", notes=READ_NOTE):
    s = dict(src); s["page"] = page; s["quote"] = quote
    return {"id": rid, "topic": topic, "value": value, "unit": unit, "conditions": conditions, "status": status,
            "notes": notes, "sources": [s], "origin": f"wall-mount-ac build, fetched {TODAY}"}


BARD_SCOPE = "Bard 11EER WA series W18AY-W36AY / W18LY-W36LY (R-410A) per 2100-789C. Other Bard wall-mount series and revisions differ."
MARV_SCOPE = "Marvair ComPac AVPA / AVHA / HVEA / HVESA / AVHSA72 (R-410A) per P/N 01655 Rev. 22."

REFS = [
    ref("WM-SENS-HEAT", "Airflow by electric heat temperature rise (sensible heat equation)",
        "CFM = watts x 3.412 / (1.08 x density ratio x temperature rise F). 1.08 = 60 min/h x 0.075 lb/ft3 x 0.24 Btu/lb-F (standard air); density ratio = local barometric pressure / 14.696 psia.",
        "CFM", "Only the heater's heat is counted: measure V and total A with only the heaters and blower running; blower motor heat adds a little rise (reads slightly low CFM). Standard-air constant corrected for site elevation.",
        {"title": "Standard air sensible heat relation (60 x 0.075 x 0.24 = 1.08)", "publisher": "derived (physics; no single document)", "url": ""},
        "", "", status="practice",
        notes="Physics relation, no single source read. The app corrects the 1.08 constant for elevation with the same barometric formula it uses for gauges (ICAO standard atmosphere)."),
    ref("WM-BARD-789C-001", "Bard WA series electric heat options", "04, 05, 06, 08, 09, 10, 12, 15 kW (00 / 0Z = no heat)", "kW", BARD_SCOPE, BARD_SRC, "p. 11",
        "'04 - 4KW Electric Heat' through '15 - 15KW Electric Heat'"),
    ref("WM-BARD-789C-002", "Bard WA series 208/230 V transformer taps", "240 V tap: 253-216 V; 208 V tap: 215-197 V; ships on the 240 V tap", "V", BARD_SCOPE, BARD_SRC, "p. 23",
        "'Tap: 240 Range: 253 - 216' and 'Tap: 208 Range: 215 - 197'"),
    ref("WM-BARD-789C-003", "Bard WA series high pressure switch", "Opens 650 +/-15 psig, closes 520 +/-15 psig", "psig", BARD_SCOPE, BARD_SRC, "p. 29",
        "'Opens 650 +/- 15 PSI, Closes 520 +/- 15 PSI'"),
    ref("WM-BARD-789C-004", "Bard WA series compressor control module: low pressure, delay-on-make, delay-on-break",
        "Low pressure switch open > 2 min de-energizes the compressor for the delay-on-break time, second trip in the same Y call locks out with alarm; delay-on-break adjustable 30 s-5 min (default 2 min); delay-on-make 2 min plus 10% of delay-on-break.",
        "min", BARD_SCOPE, BARD_SRC, "pp. 31-32",
        "'If the low pressure switch remains open for more than 2 minutes, the CCM will de-energize the compressor'; delay-on-make '2 minutes plus 10% of the delay-onbreak time period'; delay-on-break 'adjustable from 30 seconds to 5 minutes'"),
    ref("WM-BARD-789C-005", "Bard WA series charging", "Recover, evacuate and weigh in the serial-plate charge; pressure charts on the inner control panel cover are a guideline; R-410A charged as liquid",
        "", BARD_SCOPE, BARD_SRC, "p. 29",
        "'This unit was charged at the factory with the quantity of refrigerant listed on the serial plate'; 'utilizing the pressure charts on the inner control panel cover as a guideline'"),
    ref("WM-BARD-789C-006", "Bard WA series three-phase rotation and phase monitor",
        "Correct rotation: suction drops and discharge rises when the compressor starts. Phase monitor: green LED = correct phasing; red fault LED = reversed / fault, compressor inhibited.",
        "", BARD_SCOPE + " Three-phase models only.", BARD_SRC, "p. 30",
        "'suction pressure drops and discharge pressure rises when the compressor is energized'; 'the green LED will light'; 'the red fault LED will be lit and compressor operation is inhibited'"),
    ref("WM-BARD-789C-007", "Bard WA series condensate drain", "Clear flexible PVC hose 3/4 in. ID / 1 in. OD, extends 1-2 in. below the unit base", "in.", BARD_SCOPE, BARD_SRC, "p. 13",
        "'A clear, flexible PVC drain hose (3/4\" ID, 1\" OD)'; extends '1\" to 2\" below the unit base'"),
    ref("WM-BARD-789C-008", "Bard WA series filters", "1 in. throwaway standard; optional 2 in. MERV 8, 11, 13", "", BARD_SCOPE, BARD_SRC, "pp. 11-12",
        "'X - 1\" Throwaway (Standard)'"),
    ref("WM-BARD-789C-009", "Bard Balanced Climate ducted static limit", "0.20 in. w.c. ESP total (supply + return) when Balanced Climate is applied to ducted units", "in. w.c.",
        BARD_SCOPE + " Balanced Climate option only.", BARD_SRC, "p. 30",
        "'limited static of 0.20\" ESP (total including both supply and return statics)'"),
    ref("WM-BARD-789C-010", "Bard WA series service hints", "Keep filters clean; periodic outdoor coil cleaning for unrestricted airflow is essential", "", BARD_SCOPE, BARD_SRC, "p. 30",
        "'Periodic cleaning of the outdoor coil to permit full and unrestricted airflow circulation is essential.'"),
    ref("WM-MARV-01655-001", "Marvair ComPac electric heat options", "Field heat 2.2-6 kW; heater kits 8-15 kW (by model code)", "kW", MARV_SCOPE, MARV_SRC, "p. 5",
        "'022 = 2.2 kW' through '060 = 6 kW'; heater kits '080 = 8 kW' through '150 = 15 kW'"),
    ref("WM-MARV-01655-002", "Marvair ComPac operating voltage", "208/230 V: 197-253 V; 460 V: 414-506 V", "V", MARV_SCOPE, MARV_SRC, "p. 24 (Table 6)",
        "Minimum 197 / maximum 253 (208/230 V); minimum 414 / maximum 506 (460 V)"),
    ref("WM-MARV-01655-003", "Marvair ComPac pressure controls",
        "High pressure lockout at 650 psig, manual reset (contacts reclose near 450 psig); low pressure opens 40 psig, resets 60 psig, 3 min start bypass; low ambient fan control: fan on 400 psig, off 290 psig",
        "psig", MARV_SCOPE, MARV_SRC, "pp. 7-8", "high pressure lockout when pressure 'rises to 650 PSIG'; manual reset required"),
    ref("WM-MARV-01655-004", "Marvair ComPac compressor time delays", "Delay on break 3 min; delay on make adjustable 0.03-10 min, factory recommended 3 min", "min", MARV_SCOPE, MARV_SRC, "p. 8",
        "delay on make '0.03 to 10 minutes', factory recommended 3 minutes"),
    ref("WM-MARV-01655-005", "Marvair ComPac maximum external static", "Table 7, by model: e.g. 0.25 in. (AVPA/AVHA12), 0.40 in. (AVPA/AVHA30/36), 0.50 in. (most larger models)", "in. w.c.",
        MARV_SCOPE, MARV_SRC, "p. 28 (Table 7)", "e.g. '.25' AVPA/AVHA12, '.40' AVPA/AVHA30/36, '.50' most larger models",
        status="secondary", notes=READ_NOTE + " Only three of the table's rows were extracted; read the full table for other models."),
    ref("WM-MARV-01655-006", "Marvair ComPac filters", "2 in. filters, size by model (Table 2); MERV 8 standard, MERV 11/13/14 optional", "", MARV_SCOPE, MARV_SRC, "p. 6 (Table 2), p. 11",
        "e.g. '36 1/2 x 22 x 2' for AVPA/AVHA42/48/60 and HVEA30/36/42"),
    ref("WM-MARV-01655-007", "Marvair ComPac outdoor air / economizer", "Manual outdoor air damper 0-15% standard; economizer minimum position potentiometer 0-100%, factory set 50%", "%",
        MARV_SCOPE, MARV_SRC, "pp. 5, 20, 29", "manual outdoor air damper '0-15%'; minimum position potentiometer '0% to 100%', factory set to 50%"),
    ref("WM-MARV-01655-008", "Marvair crankcase heater before start", "Apply power at least 24 h before starting the compressor", "h", MARV_SCOPE, MARV_SRC, "p. 32",
        "power must be applied 'for at least 24 hours' before starting the compressor"),
    ref("WM-MARV-01655-009", "Marvair ComPac maintenance", "Service a minimum of twice a year (before heating and cooling seasons); check primary and secondary condensate drains", "",
        MARV_SCOPE, MARV_SRC, "p. 40", "service 'a minimum of twice a year'"),
    ref("WM-MARV-01655-010", "Marvair lead/lag controllers", "CommStat Touch, CommStat 4, CommStat 3", "", MARV_SCOPE, MARV_SRC, "p. 25",
        "CommStat Touch, CommStat 4, and CommStat 3 HVAC Controllers"),
    ref("WM-MARV-01655-011", "Marvair heater thermal limit (troubleshooting)", "No heat: check continuity across the thermal limit switch (normally closed)", "", MARV_SCOPE, MARV_SRC, "p. 38",
        "troubleshooting cause 'Thermal limit open'; remedy: check continuity across the thermal limit switch",
        status="secondary", notes=READ_NOTE + " Limit temperature is in Appendix A, which was not extracted (unverified). Older P/81024 (9/04) p. 37 also says the TCO 'is normally closed'."),
]
REF_IDS = {r["id"] for r in REFS}

# ---------------------------------------------------------------- base template


def info(text, status, refs=None):
    t = {"kind": "info", "text": text, "status": status}
    if refs: t["refs"] = refs
    return t


NEW_FIELDS = [
    # electric heat additions
    {"id": "eh_ra", "label": "Heat mode: return air (heaters on)", "short_label": "Heat RA", "type": "number", "unit": "F", "decimals": 0},
    {"id": "eh_sa", "label": "Heat mode: supply air (heaters on, 5+ min)", "short_label": "Heat SA", "type": "number", "unit": "F", "decimals": 0,
     "help": "Read out of sight of the heater elements (radiant heat reads high), after temperatures settle."},
    {"id": "eh_rise", "label": "Electric heat temperature rise", "type": "computed", "unit": "F", "decimals": 0,
     "compute": {"fn": "difference", "args": ["eh_sa", "eh_ra"]},
     "target": info("Compare with the rise range on the unit or heater-kit label if one is printed. No Bard or Marvair rise limit was found in the manuals read (unverified).", "unverified", ["WM-SENS-HEAT"])},
    {"id": "eh_cfm", "label": "Airflow by heat-rise method", "type": "computed", "unit": "CFM", "decimals": 0,
     "compute": {"fn": "heat_strip_cfm", "args": ["eh_v", "eh_a_total", "asset:phase", "eh_rise", "setting:site_elevation_ft"]},
     "target": info("Sensible heat equation with measured watts, corrected for site elevation. Compare with the unit's rated airflow (Bard 2100-789C airflow table; Marvair Table 7). Low CFM: dirty filter / coil, blower, high static.", "practice", ["WM-SENS-HEAT"])},
    {"id": "eh_limits_ok", "label": "High limits / TCO closed (power off, continuity)", "type": "passfail",
     "target": info("Limits are normally closed; open = no heat on that element. Find why it tripped (airflow) before replacing.", "secondary", ["WM-MARV-01655-011"])},
    {"id": "eh_wiring_ok", "label": "Heater terminals and wiring tight, no heat discoloration", "type": "passfail"},
    {"id": "eh_fan_ok", "label": "Blower runs with every heat call (and post-purge)", "type": "passfail"},
    # ventilation
    {"id": "vt_type", "label": "Ventilation option", "type": "choice", "choices": [
        {"value": "none", "label": "None / blank-off"}, {"value": "manual", "label": "Manual fresh-air damper"},
        {"value": "motorized", "label": "Motorized damper"}, {"value": "economizer", "label": "Economizer"},
        {"value": "erv", "label": "ERV"}, {"value": "crv", "label": "CRV / commercial ventilator"}, {"value": "other", "label": "Other"}]},
    {"id": "vt_setting", "label": "Minimum position / vent setting", "type": "text",
     "show_if": {"field": "vt_type", "op": "not_in", "value": ["none"]},
     "help": "Record what you found (blade position, pot %, Vdc, controller setting) before changing it."},
    {"id": "vt_damper_ok", "label": "Damper drives open and closed; linkage tight; blades seal", "type": "passfail",
     "show_if": {"field": "vt_type", "op": "in", "value": ["motorized", "economizer", "crv", "other"]}},
    {"id": "vt_ec_ok", "label": "Economizer changeover / free cooling works (controller checkout)", "type": "passfail",
     "show_if": {"field": "vt_type", "op": "eq", "value": "economizer"}},
    {"id": "vt_ec_controller", "label": "Economizer controller and changeover setting", "type": "text",
     "show_if": {"field": "vt_type", "op": "eq", "value": "economizer"}},
    {"id": "vt_erv_ok", "label": "ERV / CRV blower(s), wheel and filters OK", "type": "passfail",
     "show_if": {"field": "vt_type", "op": "in", "value": ["erv", "crv"]}},
    {"id": "vt_hood_ok", "label": "Outdoor air hood, screens and mist eliminator clean", "type": "passfail",
     "show_if": {"field": "vt_type", "op": "not_in", "value": ["none"]}},
    # wall-mount items
    {"id": "wm_volt_tap", "label": "Transformer voltage tap (208/230 V units)", "type": "choice",
     "choices": [{"value": "240", "label": "240 / 230 V tap"}, {"value": "208", "label": "208 V tap"}, {"value": "na", "label": "N/A (460 V or single tap)"}],
     "target": info("Tap must match the measured supply. Example: Bard WA series 240 V tap 216-253 V, 208 V tap 197-215 V; ships on 240 V.", "verified", ["WM-BARD-789C-002"])},
    {"id": "wm_phase_mon", "label": "Phase monitor LED", "type": "choice",
     "show_if": {"field": "asset:phase", "op": "eq", "value": "3"},
     "choices": [{"value": "green", "label": "Green (OK)"}, {"value": "red", "label": "Red (fault)"}, {"value": "off", "label": "Off"}, {"value": "none", "label": "No monitor"}],
     "target": info("Bard: green = correct phasing; red = reversed or lost phase, compressor inhibited. Confirm rotation by gauges: suction drops and discharge rises at compressor start.", "verified", ["WM-BARD-789C-006"])},
    {"id": "wm_wall_ok", "label": "Wall seal / flashing / sleeve intact; no air or water leaks at the wall", "type": "passfail"},
    {"id": "wm_cond_hose_ok", "label": "Condensate hose clear, open, ends below the base; secondary drain clear", "type": "passfail",
     "target": info("Bard WA: clear 3/4 in. ID hose ending 1-2 in. below the base. Marvair: check primary and secondary drains.", "verified", ["WM-BARD-789C-007", "WM-MARV-01655-009"])},
    {"id": "wm_od_coil_ok", "label": "Outdoor coil clean; nothing blocking discharge or causing recirculation", "type": "passfail",
     "target": info("Recirculation (fences, units side by side, snow, vegetation) raises head pressure. Bard: periodic outdoor coil cleaning is essential.", "verified", ["WM-BARD-789C-010"])},
    {"id": "wm_lead_lag", "label": "Lead/lag controller (model)", "type": "text",
     "help": "e.g. Bard MC series, Marvair CommStat. Leave blank for a single unit on a thermostat."},
    {"id": "wm_lead_lag_ok", "label": "Lead/lag rotation and failover to the lag unit tested", "type": "passfail",
     "show_if": {"field": "wm_lead_lag", "op": "not_empty"}},
    {"id": "wm_alarm_ok", "label": "Alarm contacts / remote alarm reporting tested", "type": "passfail",
     "show_if": {"field": "wm_lead_lag", "op": "not_empty"}},
]

NEW_SECTIONS = {
    "wall_mount": {"id": "wall_mount", "title": "Wall-mount unit", "modes": TCO,
                   "fields": ["wm_volt_tap", "wm_phase_mon", "wm_wall_ok", "wm_od_coil_ok", "wm_cond_hose_ok", "wm_lead_lag", "wm_lead_lag_ok", "wm_alarm_ok"]},
    "vent": {"id": "vent", "title": "Ventilation (fresh air / economizer / ERV)", "modes": TS,
             "fields": ["vt_type", "vt_setting", "vt_damper_ok", "vt_ec_controller", "vt_ec_ok", "vt_erv_ok", "vt_hood_ok"]},
}
EH_FIELDS = ["eh_kw", "eh_v", "eh_a_total", "eh_a_expected", "eh_stages_ok", "eh_ra", "eh_sa", "eh_rise", "eh_cfm",
             "eh_limits_ok", "eh_wiring_ok", "eh_fan_ok"]
EH_SHOW = {"any": [{"field": "asset:aux_heat_kw", "op": "empty"}, {"field": "asset:aux_heat_kw", "op": "gt", "value": 0}]}

NEW_RULES = [
    {"id": "wm_r_phase_fault", "title": "Phase monitor shows a fault", "when": {"field": "wm_phase_mon", "op": "eq", "value": "red"},
     "status": "verified", "refs": ["WM-BARD-789C-006"],
     "suggest_checks": ["Measure all three line voltages and the imbalance", "Swap two incoming legs only if the phasing is reversed and all three legs are present"],
     "possible_causes": ["Reversed phase rotation", "Lost phase / blown fuse", "Low or unbalanced voltage"]},
    {"id": "wm_r_eh_low_cfm", "title": "Electric heat on with limits open or low airflow",
     "when": {"any": [{"field": "eh_limits_ok", "op": "eq", "value": "fail"}]}, "status": "practice", "refs": ["WM-MARV-01655-011", "WM-SENS-HEAT"],
     "suggest_checks": ["Filter, indoor coil and blower wheel", "Airflow by heat-rise method vs the unit's rated airflow", "External static vs the unit's maximum"],
     "possible_causes": ["Low airflow tripping the limit", "Failed limit"]},
]


def build_base():
    src = load(P("templates", "rtu-heat-pump.json"))
    t = copy.deepcopy(src)
    drop_sections = {"heat_pump", "economizer"}
    drop_fields = set()
    for s in src["sections"]:
        if s["id"] in drop_sections:
            drop_fields |= set(s["fields"])
    t["id"], t["version"] = BASE_ID, BASE_VER
    t["title"] = "Wall-mount packaged AC (optional electric heat)"
    t["equipment_types"] = ["wall_mount_ac"]
    t["description"] = ("Wall-mount packaged air conditioner (Bard, Marvair and similar) with optional electric heat and "
                        "ventilation package. Cooling-mode refrigerant readings use the Emerson layout. Electric heat lines "
                        "show when the asset's heat kW is blank or above 0.")
    t["fields"] = [f for f in t["fields"] if f["id"] not in drop_fields] + copy.deepcopy(NEW_FIELDS)
    t["known_issues"] = [k for k in t["known_issues"] if not k["id"].startswith(("ec_", "hp_"))]  # economizer / heat-pump issues
    for a in t["asset_fields"]:
        if a["key"] == "aux_heat_kw":
            a["label"] = "Electric heat (0 = none installed)"
    secs = []
    for s in t["sections"]:
        if s["id"] in drop_sections:
            continue
        if s["id"] == "elec_heat":
            s = dict(s); s["fields"] = EH_FIELDS; s["show_if"] = EH_SHOW; s["modes"] = TS
            s["description"] = "Hidden when the asset's electric heat is 0 kW."
        secs.append(s)
        if s["id"] == "ctl_power":
            secs.append(copy.deepcopy(NEW_SECTIONS["wall_mount"]))
        if s["id"] == "elec_heat":
            secs.append(copy.deepcopy(NEW_SECTIONS["vent"]))
    t["sections"] = secs
    t["rules"] = [r for r in t["rules"] if not (set(json.dumps(r).split('"')) & drop_fields)] + copy.deepcopy(NEW_RULES)
    # field label tweaks that say "rooftop"
    for f in t["fields"]:
        for k in ("label", "help"):
            if isinstance(f.get(k), str):
                f[k] = f[k].replace("rooftop unit", "unit").replace("RTU", "unit")
    used = set()
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("refs", "source_refs") and isinstance(v, list): used.update(v)
                elif k == "ref" and isinstance(v, str): used.add(v)
                else: walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(t["fields"]); walk(t["rules"]); walk(t["known_issues"]); walk(t["pattern_tables"])
    t["references"] = sorted(used)
    c = collections.Counter()
    for f in t["fields"]:
        tg = f.get("target"); tgs = tg if isinstance(tg, list) else ([tg] if tg else [])
        for g in tgs: c[g.get("status", "unverified")] += 1
    order = ["verified", "secondary", "training_sheet", "practice", "unverified", "conflicting"]
    t["status_note"] = ("Normal values by status: " + ", ".join(f"{k} {c[k]}" for k in order if c[k]) +
                        ". 'verified' = read in a manufacturer, standard or code document; 'secondary' = trade or quoted source; "
                        "'practice' = general field practice with no single source; 'unverified' and 'conflicting' are shown with a "
                        "warning and never raise an alert above 'watch'. Manufacturer-specific limits are examples only: the nameplate / IOM value governs.")
    return t, c


# ---------------------------------------------------------------- overlays


def mfg_field(fid, label, refs, help_, status, models):
    return {"id": fid, "label": label, "type": "passfail", "source_refs": refs, "tags": ["manufacturer"], "help": help_,
            "target": info(label, status, refs),
            "show_if": {"any": [{"field": "asset:model", "op": "empty"}, {"field": "asset:model", "op": "glob", "value": models}]}}


def note(make, nid, kind, title, value, models, applies, page, text, refs, status="verified"):
    return {"make": make, "id": nid, "kind": kind, "title": title, "value": value, "models": models,
            "applies_to_text": applies, "page": page, "text": text, "refs": refs, "status": status}


BARD_MODELS = ["W18AY*", "W24AY*", "W30AY*", "W36AY*", "W18LY*", "W24LY*", "W30LY*", "W36LY*"]
MARV_MODELS = ["AVPA*", "AVHA*", "HVEA*", "HVESA*", "AVHSA*"]


def overlay(make, slug, aliases, models, scope, src, fields, notes, refs):
    oid = f"{BASE_ID}--{slug}"
    c = collections.Counter(n["status"] for n in notes) + collections.Counter(f["target"]["status"] for f in fields)
    for f in fields: f["tags"] = ["manufacturer", slug]
    return {
        "format": "fieldapp.template", "schema_version": "1.1.0", "template_kind": "overlay", "id": oid, "version": "1.0.0",
        "title": f"{make} add-on: Wall-mount packaged AC", "extends": f"{BASE_ID}@{BASE_VER}", "equipment_types": ["wall_mount_ac"],
        "units_system": "IP",
        "manufacturer": {"make": make, "models": ["*"], "aliases": aliases, "scope_note": scope},
        "asset_fields": [{"key": "controller", "label": "Controller / lead-lag", "type": "text"}], "modes": [],
        "sections": [{"id": f"{slug}_mfg_checks", "title": f"{make}: manufacturer checks",
                      "description": f"Checks from {make} documents. Each shows only for the models its source covers (or when the model is not entered).",
                      "modes": TS, "fields": [f["id"] for f in fields]}],
        "fields": fields, "manufacturer_notes": notes, "references": refs,
        "coverage": {"items_by_status": dict(c), "documents_read": [src],
                     "sourced": [f"This overlay: {len(fields) + len(notes)} items from 1 document read {TODAY}."],
                     "missing": [], "blocked": []},
        "description": f"{make} add-on for wall-mount packaged AC: {len(fields) + len(notes)} entries read in {make} documents.",
        "status_note": "Entry statuses: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) +
                       ". 'verified' = read in the manufacturer's own document; 'secondary' = single read, partial extraction or inferred scope; "
                       "'unverified' / 'conflicting' are never flagged above watch.",
    }, c


def build_bard():
    M, S = BARD_MODELS, "W18-W36 AY/LY, 2100-789C."
    fields = [
        mfg_field("bard_wm_001", "Charge: recover, evacuate, weigh in the serial-plate charge (pressure charts on the inner control panel cover are a guide only)",
                  ["WM-BARD-789C-005"], "Source: 2100-789C p. 29. Applies to: " + S, "verified", M),
        mfg_field("bard_wm_002", "3-phase: phase monitor green; suction drops and discharge rises at compressor start",
                  ["WM-BARD-789C-006"], "Source: 2100-789C p. 30. Three-phase models. Applies to: " + S, "verified", M),
        mfg_field("bard_wm_003", "Voltage tap matches supply: 240 V tap 216-253 V, 208 V tap 197-215 V",
                  ["WM-BARD-789C-002"], "Source: 2100-789C p. 23. Ships on the 240 V tap. Applies to: " + S, "verified", M),
        mfg_field("bard_wm_004", "Condensate hose 3/4 in. ID, open end 1-2 in. below the base",
                  ["WM-BARD-789C-007"], "Source: 2100-789C p. 13. Applies to: " + S, "verified", M),
    ]
    A = "W18-W36 AY/LY (R-410A) per 2100-789C."
    notes = [
        note("Bard", "bard-wm-hps", "setpoint", "High pressure switch: opens 650 +/-15 psig, closes 520 +/-15 psig", "650 / 520 psig", M, A, "p. 29",
             "'Opens 650 +/- 15 PSI, Closes 520 +/- 15 PSI'.", ["WM-BARD-789C-003"]),
        note("Bard", "bard-wm-ccm", "setpoint", "CCM: LP open > 2 min stops compressor; 2nd trip in same call = lockout. Delay-on-break 30 s-5 min (default 2 min); delay-on-make 2 min + 10% of DOB",
             "LP 2 min; DOB 0.5-5 min (2 default); DOM 2 min + 10% DOB", M, A, "pp. 31-32",
             "A short-cycle complaint can be the CCM timers; a lockout clears by removing the Y call. Other Bard series (e.g. W18-36AB, 2100-766) use different CCM timings.",
             ["WM-BARD-789C-004"]),
        note("Bard", "bard-wm-heat", "spec", "Electric heat options 4, 5, 6, 8, 9, 10, 12, 15 kW", "04-15 kW", M, A, "p. 11",
             "Model code heat options; 00 / 0Z = no electric heat.", ["WM-BARD-789C-001"]),
        note("Bard", "bard-wm-filter", "spec", "Filter: 1 in. throwaway standard; 2 in. MERV 8/11/13 optional", "1 in. std", M, A, "pp. 11-12", "", ["WM-BARD-789C-008"]),
        note("Bard", "bard-wm-bc", "setpoint", "Balanced Climate on ducted units: 0.20 in. w.c. total ESP limit", "0.20 in. w.c.", M, A + " Balanced Climate option.", "p. 30",
             "Total of supply and return static.", ["WM-BARD-789C-009"]),
        note("Bard", "bard-wm-coil", "procedure", "Keep filters clean; periodic outdoor coil cleaning is essential", "", M, A, "p. 30", "", ["WM-BARD-789C-010"]),
    ]
    refs = sorted(r["id"] for r in REFS if r["id"].startswith("WM-BARD"))
    return overlay("Bard", "bard", ["Bard Manufacturing", "Bard HVAC"], M,
                   "Research covered the Bard 11EER WA series W18AY-W36AY / W18LY-W36LY (installation instructions 2100-789C, 5-7-24). "
                   "Other Bard wall-mount families (W**AB, I-TEC, Q-TEC, heat pumps) were not read for this overlay; each entry applies only to the models its source covers.",
                   BARD_SRC, fields, notes, refs)


def build_marvair():
    M, S = MARV_MODELS, "ComPac AVPA/AVHA/HVEA/HVESA/AVHSA72, P/N 01655 Rev. 22."
    fields = [
        mfg_field("marvair_wm_001", "Crankcase heater powered at least 24 h before starting the compressor",
                  ["WM-MARV-01655-008"], "Source: P/N 01655 Rev. 22 p. 32. Applies to: " + S, "verified", M),
        mfg_field("marvair_wm_002", "High pressure lockout reset (manual) and cause found before restart",
                  ["WM-MARV-01655-003"], "Source: P/N 01655 Rev. 22 p. 8: lockout at 650 psig, manual reset. Applies to: " + S, "verified", M),
        mfg_field("marvair_wm_003", "Primary and secondary condensate drains clear",
                  ["WM-MARV-01655-009"], "Source: P/N 01655 Rev. 22 p. 40. Applies to: " + S, "verified", M),
        mfg_field("marvair_wm_004", "Heater thermal limit continuity (normally closed) on a no-heat call",
                  ["WM-MARV-01655-011"], "Source: P/N 01655 Rev. 22 p. 38. Limit temperature not read (unverified). Applies to: " + S, "secondary", M),
    ]
    A = "ComPac AVPA/AVHA/HVEA/HVESA/AVHSA72 (R-410A) per P/N 01655 Rev. 22."
    notes = [
        note("Marvair", "marvair-wm-press", "setpoint", "HP lockout 650 psig (manual reset); LP opens 40 / resets 60 psig with 3 min start bypass; low-ambient fan on 400 / off 290 psig",
             "650; 40/60; 400/290 psig", M, A, "pp. 7-8", "", ["WM-MARV-01655-003"]),
        note("Marvair", "marvair-wm-delay", "setpoint", "Delay on break 3 min; delay on make 0.03-10 min (factory recommended 3 min)", "3 min / 0.03-10 min", M, A, "p. 8",
             "Lead/lag sites often stagger the delay-on-make between units.", ["WM-MARV-01655-004"]),
        note("Marvair", "marvair-wm-volt", "spec", "Operating voltage: 197-253 V (208/230), 414-506 V (460)", "197-253 / 414-506 V", M, A, "p. 24 (Table 6)", "", ["WM-MARV-01655-002"]),
        note("Marvair", "marvair-wm-esp", "spec", "Maximum external static by model, e.g. 0.25 (AVPA/AVHA12), 0.40 (AVPA/AVHA30/36), 0.50 in. (most larger)", "0.25-0.50 in. w.c.", M, A, "p. 28 (Table 7)",
             "Only three rows were extracted; read the table for other models.", ["WM-MARV-01655-005"], status="secondary"),
        note("Marvair", "marvair-wm-filter", "spec", "2 in. filters (size by model, Table 2); MERV 8 standard, 11/13/14 optional", "2 in.", M, A, "p. 6, p. 11", "", ["WM-MARV-01655-006"]),
        note("Marvair", "marvair-wm-oa", "setpoint", "Manual OA damper 0-15%; economizer min position pot 0-100%, factory 50%", "0-15%; 50%", M, A, "pp. 5, 20, 29", "", ["WM-MARV-01655-007"]),
        note("Marvair", "marvair-wm-heat", "spec", "Electric heat: field heat 2.2-6 kW, heater kits 8-15 kW", "2.2-15 kW", M, A, "p. 5", "", ["WM-MARV-01655-001"]),
        note("Marvair", "marvair-wm-ll", "spec", "Lead/lag controllers: CommStat Touch, CommStat 4, CommStat 3", "", M, A, "p. 25", "", ["WM-MARV-01655-010"]),
        note("Marvair", "marvair-wm-pm", "procedure", "Service at least twice a year, before heating and cooling seasons", "2x / year", M, A, "p. 40", "", ["WM-MARV-01655-009"]),
    ]
    refs = sorted(r["id"] for r in REFS if r["id"].startswith("WM-MARV"))
    return overlay("Marvair", "marvair", ["Marvair ComPac", "Airxcel Marvair", "ComPac"], M,
                   "Research covered the Marvair ComPac I/II manual P/N 01655 Rev. 22 (03/2019): AVPA (AC), AVHA (heat pump), HVEA/HVESA, AVHSA72. "
                   "AVHA heat-pump heating mode is not on this sheet. Older R-22 ComPac units (P/81024, AVP models) have different pressure settings.",
                   MARV_SRC, fields, notes, refs)


def main():
    t, c = build_base()
    save(P("templates", f"{BASE_ID}.json"), t)
    ti = load(P("templates", "index.json"))
    ti["templates"] = [x for x in ti["templates"] if x["id"] != BASE_ID] + [{
        "id": BASE_ID, "version": BASE_VER, "title": t["title"], "equipment_types": t["equipment_types"], "file": f"{BASE_ID}.json",
        "fields": len(t["fields"]), "sections": len(t["sections"]), "rules": len(t["rules"]),
        "target_status_counts": {k: c.get(k, 0) for k in ["verified", "secondary", "training_sheet", "practice", "unverified", "conflicting"]},
        "shipped_in": "wall-mount-2026-12-08"}]
    save(P("templates", "index.json"), ti)

    oi = load(P("overlays", "index.json"))
    oi["overlays"] = [x for x in oi["overlays"] if not x["id"].startswith(BASE_ID + "--")]
    for (o, oc) in (build_bard(), build_marvair()):
        save(P("overlays", o["id"] + ".json"), o)
        oi["overlays"].append({"id": o["id"], "version": o["version"], "base": BASE_ID, "extends": o["extends"],
                               "make": o["manufacturer"]["make"], "aliases": o["manufacturer"]["aliases"], "file": o["id"] + ".json",
                               "items": len(o["fields"]) + len(o["manufacturer_notes"]),
                               "counts": {"fault_codes": 0, "data_tables": 0, "known_issues": 0, "manufacturer_notes": len(o["manufacturer_notes"]),
                                          "fields": len(o["fields"]), "target_overrides": 0},
                               "items_by_status": dict(oc), "stub": False, "shipped_in": "wall-mount-2026-12-08"})
    save(P("overlays", "index.json"), oi)

    r = load(P("references.json"))
    r["references"] = [x for x in r["references"] if x["id"] not in REF_IDS] + REFS
    save(P("references.json"), r)
    print(f"{BASE_ID}: {len(t['fields'])} fields, {len(t['sections'])} sections, {len(t['rules'])} rules, targets {dict(c)}")


if __name__ == "__main__":
    main()
