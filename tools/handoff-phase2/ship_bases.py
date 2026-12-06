#!/usr/bin/env python3
"""Copy the base templates that phase 2 changed from build/base-all/ into
checklists/, with a complete index of all base templates (changed ones point at the
phase 2 files, unchanged ones at the phase 1 files of the same name).

A template counts as changed when its JSON differs from the phase 1 file once
'version' and 'schema_version' are ignored. Unchanged templates stay phase 1
files (v1.0.0) and are not shipped here.

usage: python3 tools/ship_bases.py ../field-app-handoff
writes checklists/*.json, *.md, index.json and build/template-compare.json
"""
import json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "field-app-handoff"))
SRC = os.path.join(ROOT, "build", "base-all")
OUT = os.path.join(ROOT, "checklists")

def strip(t):
    t = dict(t)
    t.pop("version", None); t.pop("schema_version", None)
    return t

def main():
    os.makedirs(OUT, exist_ok=True)
    idx = json.load(open(os.path.join(SRC, "index.json")))
    p1idx = {e["id"]: e for e in json.load(open(os.path.join(P1, "checklists", "index.json")))["templates"]}
    shipped, same, entries = [], [], []
    for e in idx["templates"]:
        new = json.load(open(os.path.join(SRC, e["file"])))
        old = json.load(open(os.path.join(P1, "checklists", e["file"])))
        if strip(new) == strip(old):
            same.append(e["id"])
            o = dict(p1idx[e["id"]])
            o["shipped_in"] = "phase1"
            entries.append(o)
            continue
        for fn in (e["file"], e["readable"]):
            shutil.copyfile(os.path.join(SRC, fn), os.path.join(OUT, fn))
        o = p1idx[e["id"]]
        e = dict(e)
        e["changed_from"] = {"version": o["version"], "fields": o["fields"], "sections": o["sections"],
                             "rules": o["rules"], "target_status_counts": o["target_status_counts"]}
        e["shipped_in"] = "phase2"
        shipped.append(e)
        entries.append(e)
    out = {"format": idx["format"], "schema_version": idx["schema_version"],
           "note": ("Complete index of the base templates, replacing the phase 1 index. shipped_in 'phase2': "
                    "the file is in this folder (changed in phase 2, with changed_from giving the phase 1 counts). "
                    "shipped_in 'phase1': the phase 1 file of the same name is still current ("
                    + ", ".join(same) + ", version 1.0.0). Overlays are listed in overlays/index.json."),
           "templates": entries}
    json.dump(out, open(os.path.join(OUT, "index.json"), "w"), indent=1)
    json.dump({"changed": [e["id"] for e in shipped], "unchanged": same},
              open(os.path.join(ROOT, "build", "template-compare.json"), "w"), indent=1)
    print("shipped:", [e["id"] for e in shipped])
    print("unchanged (phase 1 stays):", same)

if __name__ == "__main__":
    main()
