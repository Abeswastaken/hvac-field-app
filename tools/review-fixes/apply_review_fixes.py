#!/usr/bin/env python3
"""Data fixes from the 2026-12-06 reviews (docs/review-2026-12-06), applied to data/ in place.
Idempotent. Each change is listed in docs/DATA-CHANGES.md.
  C3  band edges: max_exclusive so each edge lands where its source puts it
  H6  no OCR keys on 'manifold ... spec at this altitude' asset fields (plate value is sea level)
  H11 low-pressure steam safety valve check (16VAC25-50-370 E, quoted by fetch 2026-12-06)
  H12 ambient CO is the first reading of the job section on fuel-fired sheets
  T1  Troubleshooting holds every line of Comprehensive and Operational (Jake 2026-12-06: "the troubleshooting
      should be the biggest sheet, so it should in theory cover all the other bases"; original spec T > C > O)
"""
import json, glob, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data")

def load(p):
    s = open(p).read()
    d = json.loads(s)
    ea = json.dumps(d, indent=1, ensure_ascii=True) == s.rstrip("\n")
    return d, ea, s.endswith("\n")

def save(p, d, ea, nl):
    open(p, "w").write(json.dumps(d, indent=1, ensure_ascii=ea) + ("\n" if nl else ""))

# field id -> how many leading bands (of each banded target) get max_exclusive
EXCL = {"cb_ambient_co": 3, "gh_flame_ua": 2, "it_inlet_db": 2, "it_inlet_dp": 2, "cp_net_oil": 2, "drv_ambient": 1}
log = []

# targets C3 must not touch: Lennox SureLight's 0.4 uA is itself the drop-out value (audit GAS-3, apply_audit_fixes.py)
EXCL_SKIP = {"gh_flame_ua": lambda tg: "lennox_surelight" in json.dumps(tg.get("when"))}

def fix_bands(tid, fid, tg):
    if fid in EXCL_SKIP and EXCL_SKIP[fid](tg):
        return
    n = EXCL[fid]
    for b in tg.get("bands", [])[:n]:
        if b.get("max") is not None and not b.get("max_exclusive"):
            b["max_exclusive"] = True
            log.append(f"{tid}: {fid} band ending {b['max']} now excludes its edge")

REF_ID = "VA-16VAC25-50-370"
SV_FIELDS = [
    {"id": "st_sv_psig", "label": "Safety valve set pressure (from the valve tag)", "short_label": "Safety valve set",
     "type": "number", "unit": "psig", "decimals": 0, "modes": ["troubleshooting", "comprehensive"],
     "target": {"kind": "max", "max": 15, "status": "secondary", "refs": [REF_ID],
                "text": "Low-pressure steam boiler safety valve: spring pop type, set to discharge at not more than 15 psig (Virginia 16VAC25-50-370 E.1, a state adoption of the ASME rule; ASME Section IV itself not read).",
                "bands": [{"severity": "ok", "text": "15 psig or less", "max": 15},
                          {"severity": "critical", "text": "Set above 15 psig: not a low-pressure steam safety valve", "min": 15, "min_exclusive": True}]}},
    {"id": "st_sv_ok", "label": "Safety valve: ASME stamped spring pop type, seal intact, not weeping; no valve between it and the boiler or on its discharge; discharge full size with an open drain, piped to a safe point",
     "short_label": "Safety valve", "type": "passfail", "modes": ["troubleshooting", "comprehensive", "operational"],
     "source_refs": [REF_ID],
     "help": "16VAC25-50-370 E.1 and E.8. A try-lever test interval or minimum pressure is not given here: follow the valve maker's instructions (not read)."},
]

def add_reference():
    p = os.path.join(ROOT, "references.json")
    d, ea, nl = load(p)
    if any(r["id"] == REF_ID for r in d["references"]):
        return
    d["references"].append({
        "id": REF_ID,
        "topic": "Low-pressure steam heating boiler safety valves",
        "value": "One or more ASME stamped, National Board rated safety valves of the spring pop type, set to discharge at not more than 15 psig; sealed; no valve between safety valve and boiler or on the discharge; discharge full size with an open drain, piped so as not to endanger people.",
        "unit": "psig",
        "conditions": "Steam heating boilers (low pressure). State regulation adopting ASME Section IV requirements; ASME Section IV itself not read (paywalled).",
        "status": "secondary",
        "sources": [{"title": "16VAC25-50-370 Heating boilers (steel or cast iron), section E",
                     "publisher": "Virginia Administrative Code (Safety and Health Codes Board)",
                     "url": "https://law.lis.virginia.gov/admincode/title16/agency25/chapter50/section370/",
                     "quote": "E.1: 'of the spring pop type adjusted to discharge at a pressure not to exceed 15 psig.' E.8: 'No valve of any description shall be placed between the safety valve and the boiler, nor on the discharge pipe between the safety valve and the atmosphere.'"}],
        "origin": "app project review fix H11, fetched 2026-12-06",
    })
    save(p, d, ea, nl)
    log.append(f"references.json: added {REF_ID}")

def main():
    add_reference()
    for p in sorted(glob.glob(os.path.join(ROOT, "templates", "*.json")) + glob.glob(os.path.join(ROOT, "overlays", "*.json"))):
        if p.endswith("index.json"):
            continue
        d, ea, nl = load(p)
        tid = d["id"]
        before = json.dumps(d)
        for f in d.get("fields", []):
            if f["id"] in EXCL and f.get("target"):
                for tg in (f["target"] if isinstance(f["target"], list) else [f["target"]]):
                    fix_bands(tid, f["id"], tg)
        for o in d.get("target_overrides", []):
            if o["field"] in EXCL:
                for tg in o["targets"]:
                    fix_bands(tid, o["field"], tg)
        # T1
        for sec in d.get("sections", []):
            if "troubleshooting" not in sec["modes"]:
                sec["modes"] = ["troubleshooting"] + sec["modes"]
                log.append(f"{tid}: section {sec['id']} added to Troubleshooting")
        for f in d.get("fields", []):
            if f.get("modes") and "troubleshooting" not in f["modes"]:
                f["modes"] = ["troubleshooting"] + f["modes"]
                log.append(f"{tid}: field {f['id']} added to Troubleshooting")
        for a in d.get("asset_fields", []):
            if "manifold" in a["key"] and a.get("ocr_keys"):
                a.pop("ocr_keys")
                log.append(f"{tid}: removed OCR keys from {a['key']}")
        if d.get("template_kind", "base") == "base":
            secs = {s["id"]: s for s in d["sections"]}
            fields = {f["id"]: f for f in d["fields"]}
            # H12: ambient CO first in job
            if "cb_ambient_co" in fields and "job" in secs and "cb_ambient_co" not in secs["job"]["fields"]:
                for s in d["sections"]:
                    if "cb_ambient_co" in s["fields"]:
                        src = s
                        s["fields"].remove("cb_ambient_co")
                f = fields["cb_ambient_co"]
                if src.get("show_if") and not f.get("show_if"):
                    f["show_if"] = src["show_if"]
                f["modes"] = ["troubleshooting", "comprehensive", "operational"]
                f["help"] = ((f.get("help") or "") + " Meter on and zeroed outdoors, carried in on entry and kept running during the visit (review H12).").strip()
                secs["job"]["fields"].insert(0, "cb_ambient_co")
                log.append(f"{tid}: cb_ambient_co moved from {src['id']} to the top of job, all modes")
            # H11
            if tid == "boiler-steam-low-pressure" and "st_sv_ok" not in fields:
                st = secs["steam"]["fields"]
                i = st.index("st_limit_ok") + 1 if "st_limit_ok" in st else len(st)
                st[i:i] = [x["id"] for x in SV_FIELDS]
                d["fields"].extend(json.loads(json.dumps(SV_FIELDS)))
                if REF_ID not in d.get("references", []):
                    d.setdefault("references", []).append(REF_ID)
                log.append(f"{tid}: added st_sv_psig and st_sv_ok to steam")
        if json.dumps(d) != before:
            save(p, d, ea, nl)
    print("\n".join(log) or "nothing to change")

main()
