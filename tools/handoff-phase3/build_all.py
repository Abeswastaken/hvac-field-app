"""Rebuild everything in phase 3, in order, and stop at the first failure.

Run from anywhere:  python3 tools/build_all.py
Needs: 'field-app-handoff' (phase 1) and 'field-app-phase2' next to this folder (read only; nothing is
written there), python packages jsonschema, reportlab, pypdf.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P2 = os.path.join(os.path.dirname(ROOT), "field-app-phase2")
PY = sys.executable
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", BUILD_DATE=os.environ.get("BUILD_DATE", "2026-12-06"))
STEPS = [
    ("schema 1.2.0", [PY, "tools/build_schema_p3.py", os.path.join(P2, "schema", "template.schema.json"), "schema/template.schema.json"]),
    ("base templates (split-ac-hp, refrigeration-walkin-reachin, crac-crah)", [PY, "tools/base/build_templates_p3.py"]),
    ("complete template index", [PY, "tools/ship_index_p3.py"]),
    ("overlays (re-targeted, split, furnace-derived) + overlay index", [PY, "tools/build_overlays_p3.py"]),
    ("schema check of every phase 1, 2 and 3 file", [PY, "tools/validate_all_p3.py"]),
    ("phase 3 golden cases + phase 2 golden cases on phase 3 files", [PY, "tools/component_impl.py"]),
    ("phase 1 golden cases on phase 3 bases", [PY, "tools/p1_cases_on_p3.py"]),
    ("printable PDFs (3 changed + master)", [PY, "tools/build_pdfs_p3.py"]),
    ("CHANGELOG.md", [PY, "tools/build_changelog_p3.py"]),
]
for name, cmd in STEPS:
    print(f"== {name}", flush=True)
    r = subprocess.run(cmd, cwd=ROOT, env=ENV)
    if r.returncode:
        sys.exit(f"FAILED at: {name}")
print("all steps passed")
