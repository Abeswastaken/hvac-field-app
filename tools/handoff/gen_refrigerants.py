"""Generate refrigerant data files for the field app from CoolProp.
Units: temperature F, pressure psia (absolute), enthalpy Btu/lb, entropy Btu/lb-R.
Reference state: ASHRAE convention, h=0 and s=0 for saturated liquid (bubble point) at -40 F.
"""
import json, math, sys, os, datetime
import CoolProp, CoolProp.CoolProp as CP
from CoolProp.CoolProp import PropsSI

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
PA_PER_PSI = 6894.757293168
J_PER_BTU_LB = 2326.0
J_PER_BTU_LBR = 4186.8
ATM = 14.695949

def F2K(f): return (f - 32) / 1.8 + 273.15
def K2F(k): return (k - 273.15) * 1.8 + 32
def psia(pa): return pa / PA_PER_PSI

REFS = [
 # id, coolprop fluid, type, composition(mass %), Tmin, Tmax, notes
 ("R-22","R22","pure",[("R-22",100)],-60,150,""),
 ("R-410A","R410A.mix","near-azeotropic blend",[("R-32",50),("R-125",50)],-60,150,""),
 ("R-454B","R454B.mix","zeotropic blend (small glide)",[("R-32",68.9),("R-1234yf",31.1)],-60,150,""),
 ("R-32","R32","pure",[("R-32",100)],-60,150,""),
 ("R-134a","R134a","pure",[("R-134a",100)],-60,150,""),
 ("R-404A","R404A.mix","near-azeotropic blend",[("R-125",44),("R-143a",52),("R-134a",4)],-60,150,""),
 ("R-407C","R407C.mix","zeotropic blend",[("R-32",23),("R-125",25),("R-134a",52)],-60,150,""),
 ("R-448A","R448A.mix","zeotropic blend",[("R-32",26),("R-125",26),("R-1234yf",20),("R-134a",21),("R-1234ze(E)",7)],-60,150,""),
 ("R-449A","R449A.mix","zeotropic blend",[("R-32",24.3),("R-125",24.7),("R-1234yf",25.3),("R-134a",25.7)],-60,150,""),
 ("R-507A","R507A.mix","azeotropic blend",[("R-125",50),("R-143a",50)],-60,150,""),
 ("R-123","R123","pure",[("R-123",100)],-20,150,"Low-pressure refrigerant: most of the operating range is below atmospheric pressure (vacuum)."),
 ("R-513A","R513A.mix","azeotropic blend",[("R-1234yf",56),("R-134a",44)],-60,150,""),
 ("R-1234yf","R1234yf","pure",[("R-1234yf",100)],-60,150,""),
 ("R-1234ze(E)","R1234ze(E)","pure",[("R-1234ze(E)",100)],-40,150,""),
 ("R-717","Ammonia","pure",[("R-717 (ammonia)",100)],-60,150,""),
]

def sat(fluid, tf, q):
    T = F2K(tf)
    p = PropsSI('P','T',T,'Q',q,fluid)
    h = PropsSI('H','T',T,'Q',q,fluid)
    s = PropsSI('S','T',T,'Q',q,fluid)
    return p, h, s

def dew_T_at_P(fluid, p_pa):
    return PropsSI('T','P',p_pa,'Q',1,fluid)

def round_or_none(x, n):
    return None if x is None or (isinstance(x,float) and math.isnan(x)) else round(x, n)

index = []
for rid, fluid, rtype, comp, tmin, tmax, note in REFS:
    # critical point (pseudo-critical for blends)
    try:
        tc = K2F(PropsSI('Tcrit', fluid)); pc = psia(PropsSI('pcrit', fluid))
    except Exception:
        tc = pc = None
    if tc is not None:
        tmax_eff = min(tmax, math.floor(tc - 5))
    else:
        tmax_eff = tmax
    # reference offsets at -40 F saturated liquid
    _, h0, s0 = sat(fluid, -40, 0)
    rows = []
    failures = []
    for tf in range(tmin, int(tmax_eff) + 1):
        try:
            pb, hl, sl = sat(fluid, tf, 0)
            pd, hv, sv = sat(fluid, tf, 1)
            rows.append([tf, round(psia(pb),3), round(psia(pd),3),
                         round((hl-h0)/J_PER_BTU_LB,3), round((hv-h0)/J_PER_BTU_LB,3),
                         round((sl-s0)/J_PER_BTU_LBR,5), round((sv-s0)/J_PER_BTU_LBR,5)])
        except Exception as e:
            failures.append(tf)
    glide = max(abs(r[1]-r[2]) for r in rows) > 0.05
    # superheated vapor grid
    grid_tsat = list(range(-40, min(141, int(tmax_eff)-4), 5))
    pressures, grid_labels = [], []
    for ts in grid_tsat:
        try:
            pressures.append(PropsSI('P','T',F2K(ts),'Q',1,fluid)); grid_labels.append(ts)
        except Exception:
            # Row left out; keep each label with its own pressure (audit PROPS-1: cutting the label list from the
            # end shifted every label after a gap). tools/review-fixes/fill_refrigerant_grid_gaps.py adds the row
            # after fill_gaps.py has filled the saturation table.
            pass
    temps = list(range(-40, 301, 5))
    H, S = [], []
    gfail = 0
    for p in pressures:
        tdew = K2F(dew_T_at_P(fluid, p))
        hrow, srow = [], []
        for tf in temps:
            if tf <= tdew + 0.5:
                hrow.append(None); srow.append(None); continue
            try:
                h = PropsSI('H','T',F2K(tf),'P',p,fluid); s = PropsSI('S','T',F2K(tf),'P',p,fluid)
                hrow.append(round((h-h0)/J_PER_BTU_LB,3)); srow.append(round((s-s0)/J_PER_BTU_LBR,5))
            except Exception:
                hrow.append(None); srow.append(None); gfail += 1
        H.append(hrow); S.append(srow)
    doc = {
      "format": "fieldapp.refrigerant",
      "schema_version": "1.0.0",
      "id": rid,
      "name": rid,
      "type": rtype,
      "composition_mass_pct": [{"component": c, "mass_pct": m} for c, m in comp],
      "has_glide": glide,
      "notes": note,
      "generated": {
        "tool": "CoolProp", "coolprop_version": CoolProp.__version__,
        "coolprop_fluid": fluid,
        "model": "HEOS mixture model from CoolProp's predefined mixture file" if fluid.endswith('.mix') else "HEOS pure-fluid equation of state",
        "date_utc": datetime.datetime.utcnow().strftime('%Y-%m-%d'),
        "temperatures_failed": failures,
        "superheat_points_failed": gfail
      },
      "units": {"temperature": "F", "pressure": "psia", "enthalpy": "Btu/lb", "entropy": "Btu/lb-R"},
      "reference_state": "ASHRAE: h = 0 Btu/lb and s = 0 Btu/lb-R for saturated liquid at -40 F (bubble point for blends). Use one refrigerant's data consistently; do not mix with charts that use the IIR reference (h = 86.0 Btu/lb at 32 F).",
      "pressure_note": "All pressures are ABSOLUTE (psia). Gauge pressure depends on local barometric pressure: psig_local = psia - p_atm_local. A sea-level PT chart uses p_atm = 14.696 psia. At 5,000 ft standard atmosphere p_atm = 12.23 psia, so a sea-level chart read with a gauge zeroed at 5,000 ft is off by about 2.5 psi. See altitude.json.",
      "critical_point": {"T_F": round_or_none(tc,2), "P_psia": round_or_none(pc,2), "note": "pseudo-critical estimate for blends" if fluid.endswith('.mix') else ""},
      "saturation": {
        "columns": ["T_F","P_bubble_psia","P_dew_psia","h_liquid_btu_lb","h_vapor_btu_lb","s_liquid_btu_lbR","s_vapor_btu_lbR"],
        "note": "For pure fluids and azeotropes bubble = dew. For zeotropic blends use DEW for superheat (suction) and BUBBLE for subcooling (liquid line). Liquid columns are at the bubble point and vapor columns at the dew point for the same temperature (so for blends they are at different pressures).",
        "rows": rows
      },
      "superheated_vapor": {
        "note": "h and s of superheated vapor on a grid. pressures_psia are the dew-point pressures at saturation temps tsat_F. null = not superheated (inside dome or liquid). Interpolate bilinearly in (log P, T). Subcooled liquid enthalpy can be taken as h_liquid at the liquid temperature (standard approximation).",
        "tsat_F": grid_labels,
        "pressures_psia": [round(psia(p),3) for p in pressures],
        "temps_F": temps,
        "h_btu_lb": H,
        "s_btu_lbR": S
      }
    }
    fn = rid.replace('(','').replace(')','').lower() + '.json'
    with open(os.path.join(OUT, fn), 'w') as f:
        json.dump(doc, f, separators=(',',':'))
    index.append({"id": rid, "file": fn, "type": rtype, "has_glide": glide,
                  "T_range_F": [rows[0][0], rows[-1][0]], "failed_temps": len(failures), "failed_grid": gfail,
                  "Tc_F": round_or_none(tc,1)})
    print(rid, fn, 'rows', len(rows), 'fail', len(failures), 'gridfail', gfail, 'Tc', round_or_none(tc,1), 'glide', glide, flush=True)

with open(os.path.join(OUT, '_generated_index.json'),'w') as f:
    json.dump(index, f, indent=1)
