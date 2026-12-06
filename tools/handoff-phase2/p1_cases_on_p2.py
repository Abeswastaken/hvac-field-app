"""Run phase 1's golden cases (tools/reference_impl.py) against the phase 2 base templates.

Phase 2 checklists/ holds only the bases that changed; the rest are read from phase 1.
Run:  python3 tools/p1_cases_on_p2.py      (phase 1 folder must sit next to this one)
Writes nothing into the phase 1 folder.
"""
import os
import sys
import tempfile
import shutil

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
sys.path.insert(0, os.path.join(P1, "tools"))
import reference_impl as r1  # noqa: E402

tmp = tempfile.mkdtemp()
for d in (os.path.join(P1, "checklists"), os.path.join(ROOT, "checklists")):
    for f in os.listdir(d):
        if f.endswith(".json") and f != "index.json":
            shutil.copy(os.path.join(d, f), os.path.join(tmp, f))  # phase 2 copied last, so it wins
r1.CHECK_DIR = tmp
if "--write" in sys.argv:
    sys.exit("refusing --write: this runner never rewrites phase 1 golden cases")
try:
    r1.main()
finally:
    shutil.rmtree(tmp, ignore_errors=True)
