#!/usr/bin/env python3
"""Data fixes from the 2026-12-15 accuracy audit, applied to data/ in place.
Idempotent; rerun after a Duet import (with apply_review_fixes.py). Each change is listed in docs/DATA-CHANGES.md.
  ELEC-1  compressor insulation resistance: 0.5 Mohm is Copeland's condemn limit, not an "acceptable" reading;
          0.5-20 Mohm on an installed compressor = clean the system (Copeland AE4-1294 R1, June 2024)
  DX-2    the three TXV-bulb rows of the Emerson pattern table are scored only when the circuit's metering device
          is a TXV or not entered (a piston, capillary, EEV or AXV has no bulb)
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

def main():
    fix_reference()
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
        if json.dumps(d) != before:
            save(p, d, ea, nl)
    print("\n".join(log) or "nothing to change")

main()
