"""Rebuild everything in phase 2, in order, and stop at the first failure.

Run from anywhere:  python3 tools/build_all.py
Needs: phase 1 folder 'field-app-handoff' next to this folder (read only; nothing is written there),
python packages jsonschema, reportlab, pypdf; poppler (pdfinfo/pdftotext) for the PDF checks.
Inputs that are not rebuilt: tools/research/*.json (the research notes) and phase 1.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
PY = sys.executable
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", BUILD_DATE=os.environ.get("BUILD_DATE", "2026-12-06"))
STEPS = [
    ("schema 1.1.0", [PY, "tools/build_schema.py", os.path.join(P1, "schema", "template.schema.json"), "schema/template.schema.json"], ROOT),
    ("references.json", [PY, "tools/build_references_p2.py"], ROOT),
    ("base templates (all 12, into build/base-all)", [PY, "build_templates.py"], os.path.join(HERE, "base")),
    ("ship changed bases + full index", [PY, "tools/ship_bases.py", P1], ROOT),
    ("refrigerant files", [PY, "tools/build_refrigerants.py", P1], ROOT),
    ("overlays", [PY, "tools/build_overlays.py"], ROOT),
    ("phase 2 golden cases (compare)", [PY, "tools/overlay_impl.py"], ROOT),
    ("phase 1 golden cases on phase 2 bases", [PY, "tools/p1_cases_on_p2.py"], ROOT),
    ("printable PDFs", [PY, "tools/build_printable.py"], ROOT),
    ("CHANGELOG.md", [PY, "tools/build_changelog.py"], ROOT),
    ("README coverage table", [PY, "tools/build_readme.py"], ROOT),
]
for name, cmd, cwd in STEPS:
    print(f"== {name}", flush=True)
    r = subprocess.run(cmd, cwd=cwd, env=ENV)
    if r.returncode:
        sys.exit(f"FAILED at: {name}")
print("all steps passed")
