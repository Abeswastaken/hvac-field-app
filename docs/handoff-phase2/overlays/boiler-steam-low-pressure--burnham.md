# Burnham add-on: Low-pressure steam boiler

Overlay `boiler-steam-low-pressure--burnham` v1.0.0, extends `boiler-steam-low-pressure@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Burnham add-on for Low-pressure steam boiler: 12 entries read in Burnham documents (3 verified, 9 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Burnham (also: U.S. Boiler Company, US Boiler Company, Burnham Commercial, Burnham Hydronics).

**Scope:** Families the research looked at for Burnham: Independence; V-9 Series; MPC; V11H. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 12 items from 3 document(s): 1 tables, 5 manufacturer checks, 1 maintenance items, 5 setpoints, specs, parameters and notes.
- **sourced:** All Burnham research (boiler-steam-low-pressure, boiler-hot-water): Steam: boil-out/skimming procedures (Independence, V-9), water quality table, pressure limit settings, LWCO test, altitude derate, spillage/flame current. Commercial hot water: MPC min return/max delta T/min supply limits, breech pressure; V11H min return 135 F; altitude derate.
- **missing:** All Burnham research (boiler-steam-low-pressure, boiler-hot-water): Alpine and K2 condensing (fault codes, combustion), Series 2/3 and V8H steam, current Burnham Commercial manuals; Hartford loop dimension and header height not printed in text of the manuals read (piping figures are images). MPC 'Recommended Periodic Testing' table (Section VI pp. 80-81) not reached by text extraction.
- **blocked:** All Burnham research (boiler-steam-low-pressure, boiler-hot-water): none hit; not attempted for Alpine/K2 due to budget

Documents read:
- Installation, Operating and Service Instructions for INDEPENDENCE Residential (steam) boiler, 9700609 / 103538-10, 2022-03, res.cloudinary.com (distributor/CDN copy of manufacturer manual) <https://res.cloudinary.com/dzhpkjoqj/US%20Boiler%20-%20Burnham/Independence_IO_Manual_frzo3r.pdf>
- Installation and Operating Instructions for V-9 Series Cast Iron Hydronic Heating Unit, 8142927R1, R1, 1995-10, burnhamcommercial.com <https://www.burnhamcommercial.com/wp-content/uploads/2020/09/V9Series_IOManual_8142927R1-10-95.pdf>
- Installation, Operating and Service Instructions for V11H Series Commercial Cast Iron Boiler, 8142621, R4, 2021-05, burnhamcommercial.com <https://www.burnhamcommercial.com/wp-content/uploads/2019/08/V11H_8142621R4-5-21.pdf>

## Targets this overlay puts in front of the base targets

- `st_ptrol_main` when {"field": "asset:model", "op": "glob", "value": ["IN3*", "IN4*", "IN5*", "IN6*", "IN7*", "IN8*", "IN9*", "IN10*", "IN11*", "IN12*"]}: **manufacturer** psi. Burnham Independence IN3-IN12: the setting depends on the pressure limit fitted. The manual allows varying it to suit the system; maximum allowable 15 psi. (verified; P2-BOIL-BUR-003, C10a)
- `st_ptrol_main` when {"field": "asset:model", "op": "glob", "value": ["V-903*", "V-904*", "V-905*", "V-906*", "V-907*", "V-908*", "V-909*", "V-910*", "V-911*", "V-912*"]}: **manufacturer** psi. Burnham V-9 steam (V-903 to V-912, 1995 manual; current V9A / V9H manuals not checked): PA404 Pressuretrol cut-in 3 psi, differential 2 psi. (secondary; P2-BOIL-BUR-008, C10a)

## Tables

### Steam boiler water quality (Table 11): make-up water chlorides <= 30 mg/L, hardness <= 100 mg/L; boiler water chlorides <= 100 mg/L, hardness <= 200 mg/L; pH 7.0-11.0

Kind specs. Scope: Independence (residential steam). models as printed: IN3I-IN12. Source scope: document covers Independence IN3I-IN12 (2022 revision); other Burnham steam lines (Series 2, MegaSteam, commercial) not checked. Status verified. Source P2-BOIL-BUR-002, p. 41, Table 11.

| Parameter | Make-up water | Boiler water |
|---|---|---|
| Chlorides (mg/L) | <= 30 | <= 100 |
| Hardness as CaCO3 (mg/L) | <= 100 | <= 200 |
| pH | 7.0-11.0 | 7.0-11.0 |

Read twice, values agree (fetch tool would not quote the table verbatim).

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Pressure limit (L404) settings: L404A1354 cut-out (MAIN) 2 psi, differential below 2 psi; L404A1651 or L404F1367 cut-out 1 psi, differential 0.5 psi; may be varied to suit system; max allowable 15 psi | L404A1354: cut-out 2 psi, diff < 2 psi; L404A1651/L404F1367: cut-out 1 psi, diff 0.5 psi | Independence (residential steam). models as printed: IN3I-IN12. Source scope: document covers Independence IN3I-IN12 (2022 revision); other Burnham steam lines (Series 2, MegaSteam, commercial) not checked | verified | P2-BOIL-BUR-003, p. 33 (Start-up); p. 27 |
| note | High altitude: boilers for above 2,000 ft are specially orificed; input reduced 4% per 1,000 ft above sea level; high-altitude model shown by third digit of model suffix on rating label | 4% per 1,000 ft | Independence (residential steam). models as printed: IN3I-IN12. Source scope: document covers Independence IN3I-IN12 (2022 revision); other Burnham steam lines (Series 2, MegaSteam, commercial) not checked | secondary | P2-BOIL-BUR-005, p. 21 |
| setpoint | V-9 steam: set PA404 Pressuretrol cut-in 3 lb, differential 2 lb | cut-in 3 psi, differential 2 psi | models V-903, V-904, V-905, V-906, V-907, V-908, V-909, V-910, V-911, V-912; V-9 Series (commercial cast iron, power burner). Source scope: document covers V-9 Series V-903 to V-912 (1995 manual, older revision; current V9A/V9H manuals not checked) | secondary | P2-BOIL-BUR-008, Section IV, Item 3.B (about p. 24) |
| note | V-9: particular attention to Hartford loop construction on steam boilers; use reducing elbow or attach equalizer to bottom of header |  | models V-903, V-904, V-905, V-906, V-907, V-908, V-909, V-910, V-911, V-912; V-9 Series (commercial cast iron, power burner). Source scope: document covers V-9 Series V-903 to V-912 (1995 manual, older revision; current V9A/V9H manuals not checked) | secondary | P2-BOIL-BUR-011, Section III, Fig. 16 |
| spec | V11H: MAWP 15 psi steam / 80 psi water; relief valve steam 15 psi, water 50 psi (optional 30 or 80); hydro test steam not less than 45 psig, water 1-1/2 x relief MAWP |  | V11H (commercial cast iron). models as printed: V1104H-V1123H. Source scope: document covers V11H Series V1104H-V1123H; other models not checked | secondary | P2-BOIL-BUR-016, pp. 6, 11, 23 |

## Checklist items added

### Burnham: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Boil out / skim new steam boiler: 1-1/4 NPT pipe from skimming tapping 'L' to open drain, boil about 5 hours without producing steam, trickle overflow until clear** (verified; P2-BOIL-BUR-001). Steps: 1) Initial cleaning: fill to normal water line, run with steam several days, drain wet return until clean. 2) Turn off gas; pipe 1-1/4 NPT from skimming tapping 'L' to open drain. 3) Fill to top of gauge glass; remove safety valve, add boil-out compound, reinstall valve. 4) Fire about 5 hours without producing steam; open fill valve for steady trickle out skimming pipe until clear. 5) Turn off gas, drain, wash out through drain tapping, refill; repeat if gauge glass water not clear. 6) Remove skimming pipe; plug tapping 'L' (1-1/4 NPT). 7) Add treatment; heat water to 180 F. 8) If water line still unsteady: flush returns using Hartford loop gate valve and return-main drains, repeat. Applies to: Independence (residential steam). models as printed: IN3I-IN12. Source scope: document covers Independence IN3I-IN12 (2022 revision); other Burnham steam lines (Series 2, MegaSteam, commercial) not checked Source: Section 9M Clean Heating System, pp. 39-41.
- [ ] **LWCO test: main burners must go off when water level drops below the LWCO; do not drain below gauge glass; probe LWCO needs annual inspection (works with up to 0.2 in. contamination)** (secondary; P2-BOIL-BUR-004). Applies to: Independence (residential steam). models as printed: IN3I-IN12. Source scope: document covers Independence IN3I-IN12 (2022 revision); other Burnham steam lines (Series 2, MegaSteam, commercial) not checked Source: pp. 3, 38, 42.
- [ ] **Spillage test at draft hood relief opening after 5 minutes of main burner operation; flames with clearly defined inner cones, no yellow tipping; pilot flame current 2 uA or greater** (secondary; P2-BOIL-BUR-006). Value: spill test at 5 min; flame current >= 2 uA. Applies to: Independence (residential steam). models as printed: IN3I-IN12. Source scope: document covers Independence IN3I-IN12 (2022 revision); other Burnham steam lines (Series 2, MegaSteam, commercial) not checked Source: pp. 24, 37.
- [ ] **V-9 steam boil-out through surface blowoff; check boiler water pH with hydrion paper: above 7 and below 11** (secondary; P2-BOIL-BUR-009). Value: pH > 7 and < 11. Steps: 1) Drain until water just visible in gauge glass; temporary pipe from surface blowoff to safe discharge, no valve. 2) Add boil-out compound. 3) Boil slowly, feeding water so it overflows through surface blowoff until clear. 4) Stop burner, drain, refill to normal water line; repeat if glass not clear. 5) Remove temp piping, plug tapping, reinstall safety valve; heat to about 180 F. 6) Test pH with hydrion paper: above 7, below 11. Applies to: V-9 Series (commercial cast iron, power burner). Source scope: document covers V-9 Series V-903 to V-912 (1995 manual, older revision; current V9A/V9H manuals not checked) Source: Section IV, Item 6 (pp. 24-26 per TOC).
- [ ] **V-9 LWCO check: open boiler drain, let level drop to bottom of sight glass until LWCO shuts burner down; float LWCO blowoff valve opened once a month in heating season; probe and float LWCO annual inspection** (secondary; P2-BOIL-BUR-010). Applies to: V-9 Series (commercial cast iron, power burner). Source scope: document covers V-9 Series V-903 to V-912 (1995 manual, older revision; current V9A/V9H manuals not checked) Source: Section IV Item 5.C (p. 25); Section V.

### Burnham: manufacturer maintenance (modes: comprehensive)

- [ ] **If water must be added more than once a month, find and fix the leak (fresh water causes oxygen corrosion)** (secondary; P2-BOIL-BUR-007). Applies to: Independence (residential steam). models as printed: IN3I-IN12. Source scope: document covers Independence IN3I-IN12 (2022 revision); other Burnham steam lines (Series 2, MegaSteam, commercial) not checked Source: p. 2.

