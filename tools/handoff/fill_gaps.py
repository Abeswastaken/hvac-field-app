"""Fill isolated CoolProp flash failures in blend saturation tables by local cubic least-squares
fits of ln(P), h and s versus T (6 good points each side). Trailing failures are trimmed, not extrapolated.
Interpolated rows are listed in generated.interpolated_temps_F."""
import json, glob, math, sys, os
import numpy as np
from CoolProp.CoolProp import PropsSI
D = sys.argv[1]
def F2K(f): return (f-32)/1.8+273.15
PP = {'R410A.mix':'R410A','R404A.mix':'R404A','R407C.mix':'R407C','R507A.mix':'R507A'}
for fn in sorted(glob.glob(os.path.join(D,'r-*.json'))):
    d = json.load(open(fn)); g = d['generated']; fails = g['temperatures_failed']
    if not fails: continue
    rows = {r[0]: r for r in d['saturation']['rows']}
    good = sorted(rows)
    last_good = good[-1]
    trimmed = [t for t in fails if t > last_good]
    inner = [t for t in fails if t < last_good]
    interp_rows = []
    for t in inner:
        below = [x for x in good if x < t][-6:]; above = [x for x in good if x > t][:6]
        xs = np.array(below + above, float)
        new = [t]
        for ci in range(1, 7):
            ys = np.array([rows[x][ci] for x in below + above], float)
            if ci in (1, 2):
                c = np.polyfit(xs - t, np.log(ys), 3); v = math.exp(np.polyval(c, 0)); new.append(round(v, 3))
            else:
                c = np.polyfit(xs - t, ys, 3); v = float(np.polyval(c, 0)); new.append(round(v, 5 if ci >= 5 else 3))
        interp_rows.append(new)
    for r in interp_rows: rows[r[0]] = r
    d['saturation']['rows'] = [rows[k] for k in sorted(rows)]
    g['interpolated_temps_F'] = inner
    g['trimmed_temps_F'] = trimmed
    g['gap_fill_method'] = 'CoolProp flash did not converge at these temperatures; values filled by local cubic least-squares fit of ln(P), h and s vs T through 6 converged points on each side. Trailing non-converged temperatures were trimmed (not extrapolated).'
    # check against Lemmon pseudo-pure model where CoolProp has one
    pp = PP.get(g['coolprop_fluid'])
    if pp and inner:
        devs = []
        for r in interp_rows:
            pb = PropsSI('P','T',F2K(r[0]),'Q',0,pp)/6894.757293168; pd = PropsSI('P','T',F2K(r[0]),'Q',1,pp)/6894.757293168
            devs.append(max(abs(pb-r[1]), abs(pd-r[2])))
        g['gap_fill_check'] = f'Filled pressures compared with CoolProp pseudo-pure model {pp} (Lemmon 2003): max deviation {max(devs):.3f} psi.'
    json.dump(d, open(fn,'w'), separators=(',',':'))
    print(os.path.basename(fn), 'filled', inner, 'trimmed', trimmed, g.get('gap_fill_check',''))
