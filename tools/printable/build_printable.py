#!/usr/bin/env python3
"""Build the printable field checklists.

    python3 tools/printable/build_printable.py data/templates docs/printable

Writes one landscape PDF per base template (<id>.pdf) with its box layout (<id>.layout.json),
MASTER-field-checklists.pdf and coverage-report.txt. Each sheet PDF and layout is also copied to
data/sheets/ (next to the templates folder), which the app bundles for its sheet view.
Exits non-zero, after writing the report, if any template has a missing, duplicate or unknown id.
Needs reportlab, pypdf and the DejaVu Sans fonts (DEJAVU_DIR overrides /usr/share/fonts/truetype/dejavu).
BUILD_DATE overrides today's date on the cover and in the report.
"""
import datetime
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import coverage  # noqa: E402
from master import MASTER_NAME, build_master  # noqa: E402
from sheet import build_sheet  # noqa: E402


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    src, out_dir = argv[1], argv[2]
    os.makedirs(out_dir, exist_ok=True)
    index = json.load(open(os.path.join(src, "index.json")))
    built, results, pages = [], [], {}
    for e in index.get("templates", []):
        t = json.load(open(os.path.join(src, e.get("file") or f"{e['id']}.json")))
        if t.get("template_kind") == "overlay" or e.get("template_kind") == "overlay" or t.get("format") != "fieldapp.template":
            continue
        path = os.path.join(out_dir, f"{t['id']}.pdf")
        sheet, n, anchors = build_sheet(t, path)
        res = coverage.check(t, sheet.rec)
        results.append(res)
        pages[t["id"]] = n
        built.append((t, path, n, anchors))
        flag = "" if coverage.ok(res) else "  <-- COVERAGE ERROR"
        print(f"{t['id']}: {n} pages, {res['printed']}/{res['expected']} ids{flag}")
    build_date = os.environ.get("BUILD_DATE") or datetime.date.today().isoformat()
    with tempfile.TemporaryDirectory() as scratch:
        out, entries, total = build_master(out_dir, built, build_date, scratch)
    print(f"MASTER: {total} pages -> {out}")
    rep = coverage.report(results, pages, total, build_date)
    with open(os.path.join(out_dir, "coverage-report.txt"), "w") as fh:
        fh.write(rep)
    bad = [r["id"] for r in results if not coverage.ok(r)]
    if bad:
        print("Coverage failed for: " + ", ".join(bad), file=sys.stderr)
        return 1
    sheets = os.path.join(os.path.dirname(os.path.abspath(src)), "sheets")
    os.makedirs(sheets, exist_ok=True)
    import shutil
    for t, path, n, anchors in built:
        shutil.copy(path, os.path.join(sheets, os.path.basename(path)))
        shutil.copy(path[:-4] + ".layout.json", os.path.join(sheets, t["id"] + ".layout.json"))
    print(f"Sheets for the app: {len(built)} -> {sheets}")
    print("Coverage OK: missing=0 duplicates=0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
