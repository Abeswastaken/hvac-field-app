#!/usr/bin/env python3
"""Build the troubleshooting-only printable checklists from data/templates into docs/printable/.

Run from the repo root:  python3 tools/printable/build_printable.py
Needs reportlab and pypdf, and DejaVu fonts in /usr/share/fonts/truetype/dejavu.
"""
import os
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import p3_components  # noqa: E402,F401  (applies the component patches)
import build_pdfs as bp  # noqa: E402

if __name__ == "__main__":
    os.environ.setdefault("PDF_SCRATCH", tempfile.mkdtemp(prefix="printable-scratch-"))
    sys.exit(bp.main(["build_pdfs.py", os.path.join(ROOT, "data", "templates"), os.path.join(ROOT, "docs", "printable")]))
