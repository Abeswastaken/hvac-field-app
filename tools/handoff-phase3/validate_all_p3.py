"""Validate every template and overlay of phases 1, 2 and 3 against the phase 3 schema (1.2.0).

Shows that the schema bump is backward compatible: all older files stay valid unchanged.
Run:  python3 tools/validate_all_p3.py      (phase 1 and phase 2 folders must sit next to this one)
"""
import glob
import json
import os
import sys

import jsonschema

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PARENT = os.path.dirname(ROOT)
schema = json.load(open(os.path.join(ROOT, "schema", "template.schema.json")))
V = jsonschema.Draft202012Validator if schema.get("$schema", "").endswith("2020-12/schema") else jsonschema.validators.validator_for(schema)
V.check_schema(schema)
v = V(schema)
groups = [("phase 1 checklists", os.path.join(PARENT, "field-app-handoff", "checklists")),
          ("phase 2 checklists", os.path.join(PARENT, "field-app-phase2", "checklists")),
          ("phase 2 overlays", os.path.join(PARENT, "field-app-phase2", "overlays")),
          ("phase 3 checklists", os.path.join(ROOT, "checklists")),
          ("phase 3 overlays", os.path.join(ROOT, "overlays"))]
bad = 0
for name, d in groups:
    n = 0
    for p in sorted(glob.glob(os.path.join(d, "*.json"))):
        if os.path.basename(p) == "index.json":
            continue
        doc = json.load(open(p))
        if doc.get("format") != "fieldapp.template":
            continue
        errs = sorted(v.iter_errors(doc), key=lambda e: list(e.path))
        n += 1
        for e in errs[:3]:
            print(f"INVALID {os.path.relpath(p, PARENT)}: {'/'.join(map(str, e.path))}: {e.message[:200]}")
        bad += bool(errs)
    print(f"{name}: {n} files checked")
print(schema["title"], "- invalid files:", bad)
sys.exit(1 if bad else 0)
