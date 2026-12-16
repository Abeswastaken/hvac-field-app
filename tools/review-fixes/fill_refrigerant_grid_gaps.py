#!/usr/bin/env python3
"""Audit PROPS-1 (2026-12-15): repair superheated-vapor grids whose rows were dropped by the generator.

tools/handoff/gen_refrigerants.py skipped a grid row when CoolProp's dew-point flash failed at that saturation
temperature (R-410A at 110 F; R-507A at 130 and 135 F) but then cut `tsat_F` to the number of pressures from the END,
so every label after the gap named the wrong row. The rows themselves follow `pressures_psia` (which the engine uses),
so app values were right, but the gap doubled the interpolation span (up to 0.16 Btu/lb on R-410A, 0.39 on R-507A).

For each refrigerant file this script:
  1. relabels every grid row with the dew temperature of its own pressure, from the file's saturation table;
  2. adds each missing 5 F row: pressure = the table's dew pressure at that temperature (the table row was already
     gap-filled, see generated.interpolated_temps_F), h and s from a CoolProp pressure-temperature flash of the same
     fluid model, offset to the file's ASHRAE reference (h = s = 0 for saturated liquid at -40 F) exactly as the
     generator does, same rounding, null where T <= dew + 0.5 F;
  3. first recomputes a neighbouring existing row the same way and stops unless it reproduces the file (so the new
     row is on the same basis as the rest).
Idempotent. Needs CoolProp (the files say which version made them). Usage: python3 fill_refrigerant_grid_gaps.py
"""
import json, glob, math, os, sys
import CoolProp
from CoolProp.CoolProp import PropsSI

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "refrigerants")
PA_PER_PSI = 6894.757293168
J_PER_BTU_LB = 2326.0
J_PER_BTU_LBR = 4186.8

def F2K(f): return (f - 32) / 1.8 + 273.15

def load(p):
    s = open(p).read()
    d = json.loads(s)
    ea = json.dumps(d, indent=1, ensure_ascii=True) == s.rstrip("\n")
    return d, ea, s.endswith("\n")

def save(p, d, ea, nl):
    open(p, "w").write(json.dumps(d, indent=1, ensure_ascii=ea) + ("\n" if nl else ""))

def dew_temp(rows, p):
    """Dew temperature (F) at absolute pressure p from the saturation table: T linear in ln P (as the engine)."""
    for a, b in zip(rows, rows[1:]):
        if a[2] <= p <= b[2]:
            return a[0] + (b[0] - a[0]) * (math.log(p) - math.log(a[2])) / (math.log(b[2]) - math.log(a[2]))
    return None

def grid_row(fluid, p_psia, tdew, temps, h0, s0):
    hrow, srow = [], []
    for tf in temps:
        if tf <= tdew + 0.5:
            hrow.append(None); srow.append(None); continue
        p = p_psia * PA_PER_PSI
        h = PropsSI("H", "T", F2K(tf), "P", p, fluid); s = PropsSI("S", "T", F2K(tf), "P", p, fluid)
        hrow.append(round((h - h0) / J_PER_BTU_LB, 3)); srow.append(round((s - s0) / J_PER_BTU_LBR, 5))
    return hrow, srow

def main():
    log = []
    for p in sorted(glob.glob(os.path.join(ROOT, "r-*.json"))):
        d, ea, nl = load(p)
        sv = d.get("superheated_vapor")
        if not sv:
            continue
        rows = d["saturation"]["rows"]
        sat = {r[0]: r for r in rows}
        labels = []
        for k, pr in enumerate(sv["pressures_psia"]):
            td = dew_temp(rows, pr)
            if td is None:  # below the saturation table (e.g. R-123 below -20 F): keep the generator's label
                labels.append(sv["tsat_F"][k]); continue
            if abs(td - round(td)) > 0.05:
                sys.exit(f"{d['id']}: grid row {k} at {pr} psia is not on a whole-degree dew point ({td:.3f} F)")
            labels.append(int(round(td)))
        missing = [t for t in range(labels[0], labels[-1] + 1, 5) if t not in labels]
        if labels == sv["tsat_F"] and not missing:
            continue
        fluid = d["generated"]["coolprop_fluid"]
        if missing and d["generated"].get("coolprop_version") != CoolProp.__version__:
            sys.exit(f"{d['id']}: made with CoolProp {d['generated'].get('coolprop_version')}, this is {CoolProp.__version__}")
        h0 = PropsSI("H", "T", F2K(-40), "Q", 0, fluid); s0 = PropsSI("S", "T", F2K(-40), "Q", 0, fluid)
        temps = sv["temps_F"]
        # basis check: an existing row next to each gap must come out identical
        for t in missing:
            k = max(i for i, lab in enumerate(labels) if lab < t)
            hrow, srow = grid_row(fluid, sv["pressures_psia"][k], labels[k], temps, h0, s0)
            dh = max((abs(a - b) for a, b in zip(hrow, sv["h_btu_lb"][k]) if a is not None and b is not None), default=0)
            ds = max((abs(a - b) for a, b in zip(srow, sv["s_btu_lbR"][k]) if a is not None and b is not None), default=0)
            if dh > 0.0015 or ds > 0.000015 or [x is None for x in hrow] != [x is None for x in sv["h_btu_lb"][k]]:
                sys.exit(f"{d['id']}: recomputed row {labels[k]} F differs from the file (dh {dh}, ds {ds}); not filling")
        for t in missing:
            if t not in sat:
                sys.exit(f"{d['id']}: no saturation row at {t} F")
            pr = sat[t][2]
            hrow, srow = grid_row(fluid, pr, t, temps, h0, s0)
            i = next(i for i, lab in enumerate(labels) if lab > t)
            labels.insert(i, t); sv["pressures_psia"].insert(i, pr)
            sv["h_btu_lb"].insert(i, hrow); sv["s_btu_lbR"].insert(i, srow)
            log.append(f"{d['id']}: added grid row tsat {t} F at {pr} psia")
        if labels != sv["tsat_F"]:
            log.append(f"{d['id']}: tsat_F labels corrected ({len(labels)} rows)")
        sv["tsat_F"] = labels
        if missing:
            d["generated"]["grid_rows_filled_tsat_F"] = missing
            d["generated"]["grid_fill_method"] = (
                "Audit PROPS-1 (2026-12-15): the generator had dropped these superheated-grid rows because the dew-point "
                "flash failed there, and its tsat_F labels were cut from the end, so labels after the gap named the wrong "
                "row. Rows added at the saturation table's (gap-filled) dew pressure with CoolProp pressure-temperature "
                "flashes of the same fluid model and the same -40 F reference offsets; a neighbouring existing row "
                "recomputed this way matched the file. Labels now equal each row's dew temperature.")
        save(p, d, ea, nl)
    print("\n".join(log) or "nothing to change")

main()
