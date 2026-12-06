import json, glob, os, csv, math, sys
import numpy as np
D = os.environ.get("REFRIG_RAW", "refrig_out")  # raw output of gen_refrigerants.py + fill_gaps.py
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(OUT,'printable-csv'), exist_ok=True)
ATM0 = 14.695949
def p_atm(ft): return ATM0 * (1 - 6.8754e-6*ft) ** 5.2559
P5000 = p_atm(5000)
SRC = {
 'daikin': {"title":"A1 vs. A2L Pressure Temperature Chart (PM-A2LPTC-USA_04-24); values provided by Weitron","publisher":"Daikin Comfort Technologies North America","url":"https://www.chadwellsupply.com/globalassets/articles-pk/a2l/a2lptc-usa_04-24.pdf","basis":"sea level psig"},
 'arkema5000': {"title":"Forane Refrigerants Pressure Temperature Chart, High Elevation (5,000 ft.)","publisher":"Arkema","url":"https://forane.arkema.com/files/live/sites/fluorogases_forane_arkema/files/downloads/literature/forane-refrigerants-pressure-temperature-high-elevation-chart.pdf","basis":"psig at 5,000 ft; computed side uses psia - 12.23"},
 'hon448': {"title":"Solstice N40 (R-448A) Pressure-Temperature chart, TCS-24-11-EN (05/24)","publisher":"Honeywell","url":"https://meiersupply.com/customer/docs/skudocs/Document_Links/Vendors/Chemours/R-448A/R-448APTCHART.pdf","basis":"saturation temperature (F) at a listed sea-level psig"},
 'chem449': {"title":"Opteon XP40 data sheet, Temperature-Pressure Data (Eng), C-10270 (7/23)","publisher":"Chemours","url":"https://meiersupply.com/customer/docs/skudocs/Document_Links/Vendors/Chemours/R-449A/R-449ADATASHEET.pdf","basis":"sea level psig"},
 'chem513': {"title":"Opteon XP10 Temperature-Pressure chart, C-10306 (9/15)","publisher":"Chemours","url":"https://meiersupply.com/customer/docs/skudocs/Document_Links/Vendors/Chemours/R-513A/R-513ATEMPCHART.pdf","basis":"sea level psig"},
 'hudsonyf': {"title":"R-1234yf Pressure Temperature Chart","publisher":"hosted by Hudson Technologies (publisher not printed on page)","url":"https://www.hudsontech.com/pdfs/pt-charts/R-1234yf-Pressure-Temperature-Chart.pdf","basis":"sea level psig"},
 'hudsonze': {"title":"R-1234ze Pressure Temperature Chart","publisher":"hosted by Hudson Technologies (publisher not printed on page)","url":"https://www.hudsontech.com/pdfs/pt-charts/R-1234ze-Pressure-Temperature-Chart.pdf","basis":"sea level psig (negative = in. Hg vacuum converted)"},
 'irpc': {"title":"Ammonia temperature pressure chart","publisher":"IRPC (trade source; data source not credited)","url":"https://irpc.ca/blogs/ammonia-refrigeration/ammonia-temperature-pressure-chart","basis":"sea level psig"},
}
# (refrigerant, source, T_F, side, published value) side: bubble/dew/single ; for hon448 value is T at psig
PUB = [
 ('R-22','daikin',-20,'single',10.20),('R-22','daikin',40,'single',68.60),('R-22','daikin',100,'single',195.90),
 ('R-22','arkema5000',40,'single',71.0),('R-22','arkema5000',100,'single',198.4),
 ('R-410A','daikin',40,'bubble',118.80),('R-410A','daikin',40,'dew',118.40),('R-410A','daikin',100,'bubble',318.60),('R-410A','daikin',100,'dew',317.60),
 ('R-410A','arkema5000',40,'bubble',121.2),('R-410A','arkema5000',100,'bubble',321.0),
 ('R-32','daikin',40,'single',121.00),('R-32','daikin',100,'single',325.70),('R-32','arkema5000',40,'single',123.4),('R-32','arkema5000',100,'single',328.1),
 ('R-454B','daikin',-20,'bubble',24.90),('R-454B','daikin',-20,'dew',23.00),('R-454B','daikin',40,'bubble',113.30),('R-454B','daikin',40,'dew',107.70),('R-454B','daikin',100,'bubble',303.60),('R-454B','daikin',100,'dew',291.60),
 ('R-404A','arkema5000',40,'bubble',89.3),('R-404A','arkema5000',100,'bubble',239.2),
 ('R-134a','arkema5000',40,'single',37.5),('R-134a','arkema5000',100,'single',126.6),
 ('R-407C','arkema5000',40,'bubble',82.7),('R-407C','arkema5000',40,'dew',65.6),('R-407C','arkema5000',100,'bubble',227.9),('R-407C','arkema5000',100,'dew',198.6),
 ('R-507A','arkema5000',40,'single',91.7),('R-507A','arkema5000',100,'single',244.7),
 ('R-123','arkema5000',100,'single',8.5),
 ('R-449A','chem449',-20,'bubble',16.4),('R-449A','chem449',-20,'dew',9.9),('R-449A','chem449',40,'bubble',87.4),('R-449A','chem449',40,'dew',71.8),('R-449A','chem449',100,'bubble',240.1),('R-449A','chem449',100,'dew',213.1),('R-449A','chem449',120,'bubble',316.3),('R-449A','chem449',120,'dew',286.3),
 ('R-513A','chem513',0,'bubble',9.3),('R-513A','chem513',40,'bubble',39.7),('R-513A','chem513',100,'bubble',131.5),('R-513A','chem513',120,'bubble',179.3),
 ('R-1234yf','hudsonyf',40,'single',38.4),('R-1234yf','hudsonyf',70,'single',73.9),('R-1234yf','hudsonyf',100,'single',125.0),
 ('R-1234ze(E)','hudsonze',20,'single',9.7),('R-1234ze(E)','hudsonze',40,'single',22.2),('R-1234ze(E)','hudsonze',70,'single',49.5),('R-1234ze(E)','hudsonze',100,'single',89.9),
 ('R-717','irpc',-20,'single',3.6),('R-717','irpc',0,'single',15.7),('R-717','irpc',40,'single',58.6),('R-717','irpc',100,'single',197.2),
]
HON448 = [(67.0,26.5,36.7),(83.0,36.5,46.6),(101.0,46.5,56.3),(212.0,90.5,99.3),(229.0,95.7,104.3),(246.0,100.7,109.1)]
SAFETY = {
 'R-22':('A1','Daikin PM-A2LPTC-USA_04-24'),'R-410A':('A1','Daikin PM-A2LPTC-USA_04-24'),'R-32':('A2L','Daikin PM-A2LPTC-USA_04-24'),'R-454B':('A2L','Daikin PM-A2LPTC-USA_04-24; ASHRAE/UNEP refrigerant fact sheet'),
 'R-448A':('A1','ASHRAE/UNEP refrigerant fact sheet'),'R-449A':('A1','ASHRAE/UNEP refrigerant fact sheet'),'R-513A':('A1','ASHRAE/UNEP refrigerant fact sheet'),'R-1234ze(E)':('A2L','ASHRAE/UNEP refrigerant fact sheet'),
 'R-134a':('A1',None),'R-404A':('A1',None),'R-407C':('A1',None),'R-507A':('A1',None),'R-123':('B1',None),'R-1234yf':('A2L',None),'R-717':('B2L',None)}
ACC = {
 'R-448A': "Bubble-point temperatures agree with Honeywell's chart within 0.2 F. Dew-point temperatures from this file run about 0.5 F WARMER than Honeywell's (dew pressures about 1-2 psi low), so superheat computed from this file reads about 0.5 F low. For close charging work use the manufacturer chart.",
 'R-449A': "Bubble pressures agree with Chemours within about 0.6 psi. Dew pressures run 0.2-1.9 psi LOW versus Chemours (about 0.4-0.5 F warmer dew temperature), so superheat computed from this file reads about 0.5 F low. For close charging work use the manufacturer chart.",
}
index = []
for fn in sorted(glob.glob(os.path.join(D,'r-*.json'))):
    d = json.load(open(fn)); rid = d['id']
    rows = np.array(d['saturation']['rows'], float)
    def at(t, side):
        col = 1 if side in ('bubble','single') else 2
        return float(np.interp(t, rows[:,0], rows[:,col]))
    val = []
    for r, s, t, side, pub in PUB:
        if r != rid: continue
        psia = at(t, side)
        comp = psia - (12.23 if s == 'arkema5000' else 14.696)
        val.append({"source": s, "T_F": t, "side": side, "published_psig": pub, "computed_psig": round(comp,2), "deviation_psi": round(comp-pub,2)})
    if rid == 'R-448A':
        for psig, tb, td in HON448:
            p = psig + 14.696
            cb = float(np.interp(p, rows[:,1], rows[:,0])); cd = float(np.interp(p, rows[:,2], rows[:,0]))
            val.append({"source":"hon448","psig":psig,"published_bubble_F":tb,"computed_bubble_F":round(cb,2),"published_dew_F":td,"computed_dew_F":round(cd,2),"deviation_dew_F":round(cd-td,2),"deviation_bubble_F":round(cb-tb,2)})
    used = sorted({v['source'] for v in val})
    maxdev = max([abs(v.get('deviation_psi',0)) for v in val] + [0])
    sc = SAFETY[rid]
    d['safety_class'] = {"value": sc[0], "source": sc[1] or "ASHRAE Standard 34 designation; not re-checked against a primary source in this pass", "status": "verified" if sc[1] else "unverified"}
    d['validation'] = {"method": "Spot-checked against published manufacturer/trade pressure-temperature charts. Arkema's 5,000 ft chart is compared using psia - 12.23 psia, which also validates the altitude correction.",
                       "sources": {k: SRC[k] for k in used}, "points": val,
                       "max_abs_deviation_psi": round(maxdev,2)}
    d['accuracy_note'] = ACC.get(rid, f"All spot-check points agree within {maxdev:.2f} psi of the published charts listed under validation." if val else "No published chart was checked for this refrigerant.")
    out = os.path.join(OUT, os.path.basename(fn))
    json.dump(d, open(out,'w'), separators=(',',':'))
    # printable CSV
    with open(os.path.join(OUT,'printable-csv', os.path.basename(fn).replace('.json','.csv')),'w',newline='') as f:
        w = csv.writer(f)
        glide = d['has_glide']
        w.writerow([f"# {rid} pressure-temperature table generated with CoolProp {d['generated']['coolprop_version']} ({d['generated']['coolprop_fluid']}). Negative psig = below atmospheric (vacuum). 5,000 ft columns assume standard atmosphere {P5000:.2f} psia."])
        if glide:
            w.writerow(["T_F","bubble_psig_sea_level","dew_psig_sea_level","bubble_psig_5000ft","dew_psig_5000ft"])
        else:
            w.writerow(["T_F","psig_sea_level","psig_5000ft"])
        for r in d['saturation']['rows']:
            t, pb, pd = r[0], r[1], r[2]
            if glide: w.writerow([t, f"{pb-ATM0:.1f}", f"{pd-ATM0:.1f}", f"{pb-P5000:.1f}", f"{pd-P5000:.1f}"])
            else: w.writerow([t, f"{pb-ATM0:.1f}", f"{pb-P5000:.1f}"])
    index.append({"id": rid, "file": os.path.basename(fn), "type": d['type'], "safety_class": sc[0], "has_glide": d['has_glide'],
                  "T_range_F": [d['saturation']['rows'][0][0], d['saturation']['rows'][-1][0]],
                  "validated_against": used, "max_abs_deviation_psi": round(maxdev,2), "accuracy_note": d['accuracy_note']})
    print(rid, used, maxdev)
json.dump({"format":"fieldapp.refrigerant-index","schema_version":"1.0.0","refrigerants":index}, open(os.path.join(OUT,'index.json'),'w'), indent=1)
# altitude table
alt = {"format":"fieldapp.altitude","schema_version":"1.0.0",
 "formula":"p_atm_psia = 14.696 * (1 - 6.8754e-6 * Z_ft) ^ 5.2559  (ASHRAE Handbook Fundamentals standard atmosphere; SI form p = 101.325 (1 - 2.25577e-5 Z_m)^5.2559 kPa)",
 "use":"Saturation lookups: psia = gauge_psig + p_atm_local. Most analog gauges and many digital manifolds read relative to local atmosphere. Some digital manifolds have a barometric/altitude setting or an absolute sensor; if the gauge already compensates, do not correct twice. Weather-service barometric readings are corrected to sea level and must NOT be used as p_atm.",
 "validation":"Arkema's Forane 5,000 ft chart matches sea-level CoolProp values shifted by 12.23 psia within 0.05 psi (R-22, R-410A, R-32, R-134a, R-404A, R-407C, R-507A).",
 "rows":[{"elevation_ft": z, "p_atm_psia": round(p_atm(z),3), "offset_vs_sea_level_psi": round(ATM0-p_atm(z),3)} for z in range(0, 12001, 250)]}
json.dump(alt, open(os.path.join(OUT,'altitude.json'),'w'), indent=1)
print('5000 ft', round(P5000,3))
