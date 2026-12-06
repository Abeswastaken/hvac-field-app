#!/usr/bin/env python3
"""Phase 2 refrigerant update (open item 6).

Copies the phase 1 refrigerant files whose ASHRAE 34 safety class was
'unverified' into phase2/refrigerants/, sets status to 'verified' and the
source to the IMC Table 1103.1 reproductions read in phase 2, after checking
that each file's class equals the phase 2 reference value. Nothing else in the
files changes. index.json is not shipped: its contents do not change.

usage: python3 tools/build_refrigerants.py ../field-app-handoff
writes refrigerants/*.json and build/refrigerant-changes.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "field-app-handoff"))

# refrigerant id -> phase 2 reference id
REF_FOR = {
    "R-22": "P2-O1-O1-101", "R-32": "P2-O1-O1-102", "R-123": "P2-O1-O1-103",
    "R-134a": "P2-O1-O1-104", "R-1234yf": "P2-O1-O1-105", "R-1234ze(E)": "P2-O1-O1-106",
    "R-404A": "P2-O1-O1-107", "R-407C": "P2-O1-O1-108", "R-410A": "P2-O1-O1-109",
    "R-448A": "P2-O1-O1-110", "R-449A": "P2-O1-O1-111", "R-454B": "P2-O1-O1-112",
    "R-507A": "P2-O1-O1-113", "R-513A": "P2-O1-O1-114", "R-717": "P2-O1-O1-115",
}

def main():
    refs = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "references.json")))["references"]}
    idx = json.load(open(os.path.join(P1, "refrigerants", "index.json")))
    out_dir = os.path.join(ROOT, "refrigerants")
    os.makedirs(out_dir, exist_ok=True)
    changes, problems = [], []
    for e in idx["refrigerants"]:
        d = json.load(open(os.path.join(P1, "refrigerants", e["file"])))
        sc = d["safety_class"]
        rid = REF_FOR[d["id"]]
        ref_val = str(refs[rid]["value"]).strip()
        if ref_val != sc["value"] or ref_val != e["safety_class"]:
            problems.append(f'{d["id"]}: file {sc["value"]} index {e["safety_class"]} phase 2 ref {ref_val}')
            continue
        if sc["status"] == "verified":
            continue
        old = dict(sc)
        sc["status"] = "verified"
        sc["source"] = ("IMC Table 1103.1 as adopted in the 2021 Seattle Mechanical Code and the "
                        "2022 New York City Mechanical Code, which tabulates ASHRAE 34 classes; "
                        f"ASHRAE 34 itself not read (paywalled). See references {rid} and R-SAFETY-CLASS.")
        with open(os.path.join(out_dir, e["file"]), "w") as f:
            json.dump(d, f, indent=1)
            f.write("\n")
        changes.append({"id": d["id"], "file": e["file"], "value": sc["value"],
                        "old": old, "new": dict(sc), "ref": rid})
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    json.dump({"changes": changes, "problems": problems},
              open(os.path.join(ROOT, "build", "refrigerant-changes.json"), "w"), indent=1)
    for c in changes:
        print("updated", c["id"], c["value"], c["ref"])
    for p in problems:
        print("MISMATCH", p)
    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
