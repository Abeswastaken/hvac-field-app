"""Build printable/ from the final base templates: phase 2 checklists where a base changed,
phase 1 checklists for the rest (the two chillers), in phase 1's index order.

Run:  python3 tools/build_printable.py      (phase 1 folder must sit next to this one)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
P1C, P2C = os.path.join(P1, "checklists"), os.path.join(ROOT, "checklists")

idx1 = json.load(open(os.path.join(P1C, "index.json")))
tmp = tempfile.mkdtemp()
entries = []
for e in idx1["templates"]:
    f = e.get("file") or f"{e['id']}.json"
    src = os.path.join(P2C, f) if os.path.exists(os.path.join(P2C, f)) else os.path.join(P1C, f)
    shutil.copy(src, os.path.join(tmp, f))
    t = json.load(open(src))
    entries.append({"id": t["id"], "version": t["version"], "file": f})
    print(f"{t['id']:30s} {t['version']}  from {'phase 2' if src.startswith(P2C) else 'phase 1'}")
json.dump({"format": "fieldapp.template_index", "templates": entries}, open(os.path.join(tmp, "index.json"), "w"))
out = os.path.join(ROOT, "printable")
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
r = subprocess.run([sys.executable, os.path.join(HERE, "build_pdfs.py"), tmp, out], env=env)
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(r.returncode)
