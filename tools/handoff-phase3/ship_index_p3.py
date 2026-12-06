"""Write checklists/index.json: the complete base template index after phase 3.

Order and entries come from the phase 2 index. The three bases re-built in phase 3 point at this
folder (shipped_in 'phase3', with changed_from giving the phase 2 counts); the others point at the
phase 2 or phase 1 file that is still current, by a path relative to this index.
Run after tools/base/build_templates_p3.py:  python3 tools/ship_index_p3.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P2C = os.path.join(os.path.dirname(ROOT), "field-app-phase2", "checklists")
REL = {"phase2": "../../field-app-phase2/checklists/", "phase1": "../../field-app-handoff/checklists/"}

idx2 = json.load(open(os.path.join(P2C, "index.json")))
p3 = {e["id"]: e for e in json.load(open(os.path.join(ROOT, "build", "p3-bases.json")))}
entries = []
for e in idx2["templates"]:
    if e["id"] in p3:
        n = dict(p3[e["id"]])
        n["changed_from"] = {"version": e["version"], "fields": e["fields"], "sections": e["sections"], "rules": e["rules"],
                             "target_status_counts": e["target_status_counts"], "shipped_in": e["shipped_in"]}
        n["shipped_in"] = "phase3"
        assert os.path.exists(os.path.join(ROOT, "checklists", n["file"])), n["file"]
    else:
        n = {k: v for k, v in e.items() if k != "changed_from"}
        n["file"] = REL[e["shipped_in"]] + e["file"]
        n["readable"] = REL[e["shipped_in"]] + e["readable"]
        assert os.path.exists(os.path.normpath(os.path.join(ROOT, "checklists", n["file"]))), n["file"]
    entries.append(n)
assert set(p3) <= {e["id"] for e in entries}
out = {"format": "fieldapp.template_index", "schema_version": "1.2.0",
       "note": ("Complete index of the base templates after phase 3. shipped_in 'phase3': the file is in this folder "
                "(re-built with units/components; changed_from gives the phase 2 counts). 'phase2' and 'phase1': the file "
                "in that folder is still current; file paths are relative to this index. Overlays are listed in "
                "overlays/index.json. Templates without components load exactly as before."),
       "templates": entries}
json.dump(out, open(os.path.join(ROOT, "checklists", "index.json"), "w"), indent=1)
for n in entries:
    print(f"{n['id']:30s} {n['version']:6s} {n['shipped_in']}")
