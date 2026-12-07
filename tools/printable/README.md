# Printable field checklists

Builds one dense landscape PDF per base template, the master PDF and a coverage report.

## Run

From the repo root:

```
python3 tools/printable/build_printable.py data/templates docs/printable
```

Set `BUILD_DATE=2026-12-07` (any ISO date) to fix the date on the cover and in the report; without it, today's date is used.

Output in `docs/printable/`:

* `<template id>.pdf`, one per base template in `data/templates/index.json` (overlays are skipped);
* `MASTER-field-checklists.pdf`: cover, linked contents page, bookmarks, then every sheet, with master page numbers;
* `coverage-report.txt`.

The build exits non-zero, after writing the report, if any template has a missing, duplicate or unknown id.

## Needs

* Python 3 (built with 3.13.18)
* `reportlab` (built with 5.0.1) and `pypdf` (built with 6.17.0): `python3 -m pip install reportlab pypdf`
* DejaVu Sans and DejaVu Sans Bold. Default folder `/usr/share/fonts/truetype/dejavu`; set `DEJAVU_DIR` to use another.

## Coverage check

Expected ids per template: every field listed in a section (`field:<id>`) and every asset field (`asset:<key>`), the same set the previous builder printed. Each row records its id as it is drawn; `coverage.py` compares the two lists. Any id missing, printed twice or not in the template fails the build.

To print the last report without rebuilding:

```
python3 tools/printable/coverage.py data/templates docs/printable
```

## Modules

| File | Does |
|---|---|
| `build_printable.py` | entry point: builds each sheet, runs coverage, builds the master, writes the report |
| `sheet.py` | one template to one PDF: page 1 header, job band, circuit panel, column flow, close-out band, footer |
| `layout.py` | page geometry (landscape letter, 3 columns), fonts and sizes, row types (field, group, grid, table, safety, notes) |
| `words.py` | condition tags and their legend, formula hints, label wording helpers |
| `diagrams.py` | refrigeration circuit diagram with circled test points; static pressure diagram with port badges |
| `master.py` | cover, linked contents page, bookmarks, master page numbers |
| `coverage.py` | expected ids and the check |

This replaces `build_pdfs.py` and `p3_components.py` from the previous builder; neither is used any more.
