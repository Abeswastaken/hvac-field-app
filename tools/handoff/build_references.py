#!/usr/bin/env python3
"""Build references.json for the field app handoff from the research pass files
plus training-sheet and refrigerant-data references."""
import json, sys, os

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "research")
OUT = sys.argv[1]

STATUS_LEGEND = {
    "verified": "Read in a primary source (manufacturer document, standard, or a regulator/standards body page). Quote captured.",
    "secondary": "Read in a secondary source quoting the primary (trade article, distributor copy, regulation adopting a standard), or the primary is old/superseded. Usable, but confirm before treating as a hard limit.",
    "training_sheet": "Taken from Jake's UA training material (images in reference/). Cross-checked where possible; see notes for agreement or conflict.",
    "practice": "Procedural step or comparison against nameplate/manufacturer data. Makes no numeric claim of its own.",
    "unverified": "Commonly quoted or best understanding, but no source was read that confirms it. Do not hard-code as a pass/fail limit.",
    "conflicting": "Sources disagree. Notes say how and which value the templates use.",
}

refs = []
for f in ["A-electrical.json", "B-airside-dx.json", "C-heating.json", "D-chiller-refrig.json", "E-vfd.json"]:
    for e in json.load(open(os.path.join(RES, f))):
        r = {
            "id": e["id"],
            "topic": e["topic"],
            "value": e["value"],
            "unit": e.get("unit"),
            "conditions": e.get("conditions"),
            "status": e["status"],
            "notes": e.get("notes"),
            "sources": e.get("sources", []),
            "origin": "research pass 2026-12 (web sources read by fetch tool; quotes as captured)",
        }
        refs.append(r)

extra = [
    {
        "id": "TS-PH",
        "topic": "Pressure-enthalpy chart layout (training website)",
        "value": "Log-scale pressure (psia) vs enthalpy (Btu/lb) chart with saturation dome, numbered cycle points 1-7, and NRE / heat-of-compression bars (example NRE 73.9 Btu/lb, HOC 17.0 Btu/lb).",
        "unit": None,
        "conditions": "Layout model for the app's P-H chart tab. Its enthalpy scale uses the ASHRAE reference (h = 0 for saturated liquid at -40 F), which the refrigerant files also use.",
        "status": "training_sheet",
        "notes": "Image: reference/ph-chart-training-website.png. Spot check: R-410A saturated vapor at 40 F is about 120.6 Btu/lb in the generated r-410a.json, consistent with the chart's scale.",
        "sources": [{"title": "Training website P-H chart (screenshot)", "publisher": "Jake's training website", "url": None, "quote": None}],
        "origin": "Jake upload 2026-12-05",
    },
    {
        "id": "TS-SP-BUDGET",
        "topic": "Static pressure budget and diagnostic flowchart (UA training sheet)",
        "value": "Max recommended TESP printed as '.03 to 0.5\"' (almost certainly .3 to .5). Budget: filter 20%, ducts 40%, evaporator 40%. 'Rated TESP x 140% = max recommended' (example .5 x 1.40 = .70). Flowchart: TESP at highest rated airflow > .50 in. -> remove filter and remeasure -> > .4 in.? No: filter/grill or ducts undersized. Yes: return plenum vs ambient > .1 in. = undersized/restricted return; else supply plenum vs ambient > .1 in. = undersized/restricted supply; else probable plugged evaporator coil.",
        "unit": "in. w.c.",
        "conditions": "Residential equipment rated 0.5 in. w.c.",
        "status": "training_sheet",
        "notes": "Cross-check (see B5): the 20/40/40 budget matches National Comfort Institute. The '140% = max recommended' line CONFLICTS with NCI, which says stay at or below 100% of rated TESP; measureQuick uses 140% only as a diagnostic threshold. The > .1 in. per duct side threshold agrees with NCI (20% of 0.5). The > .50 and > .4 filter-out steps were not found in any source. Image: reference/static-pressure-budget-sheet.jpg.",
        "sources": [{"title": "Static pressure budget sheet (photo)", "publisher": "UA HVACR training material", "url": None, "quote": None}],
        "origin": "Jake upload 2026-12-05",
    },
    {
        "id": "TS-SP-DIAGRAM",
        "topic": "Static pressure measurement points (UA training diagram)",
        "value": "Airflow order and example readings: return duct upstream of filter -.07; after filter -.33; blower compartment (equipment inlet) -.46; furnace outlet before coil +.48; after coil +.37; supply duct +.13. TESP = .48 + .46 = .94 in. w.c. Filter drop and coil drop are measured across each and subtracted out of the external budget.",
        "unit": "in. w.c.",
        "conditions": "Upflow gas furnace with cased coil on top and external filter rack.",
        "status": "training_sheet",
        "notes": "Consistent with B5 (TESP measured where air enters and leaves the air-moving equipment, magnitudes added). Image: reference/static-pressure-measurement-diagram.jpg.",
        "sources": [{"title": "Static pressure measurement diagram (photo)", "publisher": "UA HVACR training material", "url": None, "quote": None}],
        "origin": "Jake upload 2026-12-05",
    },
    {
        "id": "TS-EMERSON-TABLE",
        "topic": "Emerson form 2018ECT-3 system diagnostic table (training copy)",
        "value": "Directions of Discharge / Suction / Superheat / Subcooling / Amps for: Overcharged (up up down up up); Undercharged (down down up down down); Liquid restriction (drier) (down down up down down); Low evaporator airflow (down down down up down); Dirty condenser (up up up up up); Low outside ambient (down down down up down); Inefficient compressor (down up up up down); TXV bulb loose (up up down down up); TXV bulb lost charge (down down up up down); Poorly insulated TXV bulb (up up down down up).",
        "unit": None,
        "conditions": "Training-copy transcription; original Emerson form not retrieved.",
        "status": "training_sheet",
        "notes": "Cross-check B2 (conflicting): agrees with TruTech on 6 rows; differs on Liquid restriction (subcooling), Low evaporator airflow (subcooling), Dirty condenser (superheat, subcooling) and Low outside ambient (superheat on fixed orifice). Inefficient compressor subcooling: Tomczyk says slightly low. Image: reference/emerson-2018ECT-3-diagnostic-table.jpg.",
        "sources": [{"title": "Emerson Climate Technologies form 2018ECT-3, diagnostic table (training copy, photo)", "publisher": "Emerson Climate Technologies (now Copeland), via UA training", "url": None, "quote": None}],
        "origin": "Jake upload 2026-12-05",
    },
    {
        "id": "TS-EMERSON-CHECKLIST",
        "topic": "Emerson form 2018ECT-3 troubleshooting checklist layout (training copy)",
        "value": "Sections: header; readings at compressor discharge outlet; compressor electrical (1 or 3 phase); readings at compressor suction inlet; other notes; readings at condenser; design point summary; readings at liquid line / expansion valve inlet; readings at evaporator outlet.",
        "unit": None,
        "conditions": "Field layout used for the refrigeration and DX circuit sections.",
        "status": "training_sheet",
        "notes": "The sheet's footnote '*Suction pressure converted to temperature minus suction temperature' is reversed: superheat = suction line temperature minus saturated (dew) temperature. The '**' subcooling footnote is correct. Image: reference/emerson-2018ECT-3-troubleshooting-checklist.jpg.",
        "sources": [{"title": "Emerson Climate Technologies form 2018ECT-3, troubleshooting checklist (training copy, photo)", "publisher": "Emerson Climate Technologies (now Copeland), via UA training", "url": None, "quote": None}],
        "origin": "Jake upload 2026-12-05",
    },
    {
        "id": "R-DEWBUBBLE",
        "topic": "Which saturation curve to use for superheat and subcooling with zeotropic blends",
        "value": "Use the vapor (dew) pressure-temperature for superheat and the liquid (bubble) pressure-temperature for subcooling.",
        "unit": None,
        "conditions": "Zeotropic blends with separate liquid and vapor columns (R-407C, R-404A, R-448A, R-449A, R-454B, etc.). Single-component and azeotropic refrigerants have one curve.",
        "status": "verified",
        "notes": "Same convention used for discharge superheat (superheated vapor, dew curve).",
        "sources": [{"title": "Tech Tips: Liquid or Vapor Pressure?", "publisher": "Arkema (Forane)", "url": "https://forane.arkema.com/en/resources/tech-tips/liquid-or-vapor-pressure/", "quote": "use the vapor (dew) pressure for superheat and the liquid (bubble) pressure for subcooling calculations."}],
        "origin": "research pass 2026-12-06",
    },
    {
        "id": "R-COOLPROP",
        "topic": "Refrigerant property source for the P-T and P-H data",
        "value": "CoolProp 8.1.0, HEOS backend (Helmholtz-energy equations of state; predefined mixtures for blends). Values computed, not transcribed.",
        "unit": None,
        "conditions": "See each refrigerant file's 'generated' and 'validation' blocks.",
        "status": "verified",
        "notes": "Spot-checked against published manufacturer charts; results per refrigerant in refrigerants/index.json. Bell, Wronski, Quoilin, Lemort, 'Pure and Pseudo-pure Fluid Thermophysical Property Evaluation and the Open-Source Thermophysical Property Library CoolProp', Ind. Eng. Chem. Res. 2014, 53(6), 2498-2508.",
        "sources": [{"title": "CoolProp", "publisher": "CoolProp project", "url": "http://www.coolprop.org/", "quote": None}],
        "origin": "generation run 2026-12-05",
    },
    {
        "id": "R-PT-VALIDATION",
        "topic": "P-T table spot-check results",
        "value": "13 of 15 refrigerants within 0.33 psi of the published chart points checked (most within 0.07 psi); R-513A within 0.62 psi; R-449A dew pressures up to 1.93 psi low vs Chemours (about 0.5 F); R-448A dew about +0.5 F vs Honeywell, bubble within 0.17 F.",
        "unit": "psi / F",
        "conditions": "Points and sources listed in refrigerants/index.json and each file's 'validation' block.",
        "status": "verified",
        "notes": "For close charging on R-448A or R-449A use the refrigerant maker's chart; superheat computed from these files reads about 0.5 F low on those two.",
        "sources": [
            {"title": "Daikin A2L P-T chart PM-A2LPTC-USA_04-24", "publisher": "Daikin", "url": "https://www.chadwellsupply.com/globalassets/articles-pk/a2l/a2lptc-usa_04-24.pdf", "quote": None},
            {"title": "Forane Refrigerants Pressure-Temperature Chart, High Elevation (5,000 ft)", "publisher": "Arkema", "url": "https://forane.arkema.com/files/live/sites/fluorogases_forane_arkema/files/downloads/literature/forane-refrigerants-pressure-temperature-high-elevation-chart.pdf", "quote": None},
        ],
        "origin": "generation run 2026-12-05",
    },
    {
        "id": "R-SAFETY-CLASS",
        "topic": "ASHRAE 34 safety classes of the bundled refrigerants",
        "value": "See each refrigerant file's safety_class block (value, source, status).",
        "unit": None,
        "conditions": None,
        "status": "secondary",
        "notes": "8 classes read in Daikin or ASHRAE/UNEP documents; 7 not re-checked against ASHRAE 34 in this pass (marked unverified in the files).",
        "sources": [{"title": "ASHRAE/UNEP Refrigerant fact sheet", "publisher": "ASHRAE / UNEP", "url": "https://www.ashrae.org/file%20library/professional%20development/ashrae-unep/unep---ashrae-factsheet--english.pdf", "quote": None}],
        "origin": "generation run 2026-12-05",
    },
    {
        "id": "ALT-ATM",
        "topic": "Gauge-to-absolute conversion at altitude",
        "value": "p_atm(psia) = 14.696 x (1 - 6.8754e-6 x Z_ft)^5.2559 (12.23 psia at 5,000 ft). psia = psig + p_atm(local). Gauges read relative to local atmosphere, so a sea-level P-T chart reads high at altitude unless corrected.",
        "unit": "psia",
        "conditions": "ICAO/ASHRAE standard atmosphere (B13). Weather changes local pressure by roughly +/-0.3 psi; ignore for P-T work.",
        "status": "verified",
        "notes": "Validated: Arkema's 5,000 ft chart equals the sea-level CoolProp values minus 12.23 psia within 0.05 psi. Table in refrigerants/altitude.json.",
        "sources": [{"title": "See B13 (ASHRAE Fundamentals standard atmosphere) and Arkema high-elevation chart", "publisher": None, "url": None, "quote": None}],
        "origin": "generation run 2026-12-05",
    },
]
refs.extend(extra)
ids = [r["id"] for r in refs]
assert len(ids) == len(set(ids)), "duplicate ids"
doc = {
    "format": "fieldapp.references",
    "schema_version": "1.0.0",
    "generated": "2026-12-06",
    "note": "Every target in the checklist templates points here by id. 'quote' fields were captured by an automated fetch-and-read pass; re-read the source before treating a value as final. Sources may change after this date.",
    "status_legend": STATUS_LEGEND,
    "references": refs,
}
json.dump(doc, open(OUT, "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(refs), Counter(r["status"] for r in refs))
