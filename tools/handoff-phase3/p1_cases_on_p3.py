"""Run phase 1's golden cases (tools/reference_impl.py) against the phase 3 base templates.

Phase 3 checklists/ holds only the three bases that changed (split-ac-hp, refrigeration-walkin-reachin,
crac-crah); the rest come from phase 2, then phase 1. Phase 1's split-system case uses phase 1 asset
keys (system_type, nameplate_volts_*); its checked values (static pressure, CFM per ton) read no
unit keys, so they still apply. The same asset, migrated to 2.0.0 keys, is case ev-5 in
tests/golden-cases-phase3.json, which also checks the supply-voltage severity.
Run:  python3 tools/p1_cases_on_p3.py      (phase 1 and phase 2 folders must sit next to this one)
Writes nothing into the phase 1 or phase 2 folders.
"""
import os
import sys
import tempfile
import shutil

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(os.path.dirname(ROOT), "field-app-handoff")
P2 = os.path.join(os.path.dirname(ROOT), "field-app-phase2")
sys.path.insert(0, os.path.join(P1, "tools"))
import reference_impl as r1  # noqa: E402

if "--write" in sys.argv:
    sys.exit("refusing --write: this runner never rewrites phase 1 golden cases")
tmp = tempfile.mkdtemp()
for d in (os.path.join(P1, "checklists"), os.path.join(P2, "checklists"), os.path.join(ROOT, "checklists")):
    for f in os.listdir(d):
        if f.endswith(".json") and f != "index.json":
            shutil.copy(os.path.join(d, f), os.path.join(tmp, f))  # later phases copied last, so they win
r1.CHECK_DIR = tmp
try:
    r1.main()
finally:
    shutil.rmtree(tmp, ignore_errors=True)
