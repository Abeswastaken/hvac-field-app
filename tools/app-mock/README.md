# App density mock

Builds the static phone mocks and the before/after reading counts for `APP-DENSITY-SPEC.md`.

## Run

From the repo root:

```
python3 tools/app-mock/mockgen.py data/templates docs/app-density
python3 tools/app-mock/count.py data/templates docs/app-density
```

`mockgen.py` writes the HTML mocks, `mock-plan.json` (scenario and groups) and `groups-static.txt` (groups in all templates). `count.py` lays the pages out, writes `counts.json` and renders the PNGs. The count step takes about three minutes.

## Needs

* Python 3 (built with 3.13.18)
* `weasyprint` (built with 70.0) and `Pillow` (built with 13.0.0): `python3 -m pip install weasyprint pillow`
* `pdftoppm` from poppler-utils, for the PNGs
* DejaVu Sans fonts at `/usr/share/fonts/truetype/dejavu` (used to measure label wrapping; Roboto was not available, and DejaVu is wider, so wrapping in the mock is conservative)

## What it shows

* Scenario: split system, Troubleshooting mode, single-phase condensing unit, gas furnace (induced draft), TXV. Conditions are evaluated as the app would, so 23 sections and 191 fields show.
* `check-after.html` / `check-before.html`: the whole check screen at 412 dp. Open with `#empty` or `#filled` at the end of the address to switch states. "00.0" and "Text" are placeholders, not readings.
* "Before" emulates the sizes in the supplied `CheckScreen.kt`, `FieldInputs.kt` and `Common.kt`; it is not a device capture.
* The static pressure strip is a 96 dp placeholder in both designs (its code was not supplied).

The PNGs are the reference renders. The HTML was laid out for WeasyPrint with explicit widths, so a desktop browser may differ by a few pixels.
