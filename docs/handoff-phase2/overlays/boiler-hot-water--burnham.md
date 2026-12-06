# Burnham add-on: Hot water boiler (closed loop)

Overlay `boiler-hot-water--burnham` v1.0.0, extends `boiler-hot-water@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Burnham add-on for Hot water boiler (closed loop): 4 entries read in Burnham documents (2 verified, 2 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Burnham (also: U.S. Boiler Company, US Boiler Company, Burnham Commercial, Burnham Hydronics).

**Scope:** Families the research looked at for Burnham: Independence; V-9 Series; MPC; V11H. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 4 items from 2 document(s): 4 setpoints, specs, parameters and notes.
- **sourced:** All Burnham research (boiler-steam-low-pressure, boiler-hot-water): Steam: boil-out/skimming procedures (Independence, V-9), water quality table, pressure limit settings, LWCO test, altitude derate, spillage/flame current. Commercial hot water: MPC min return/max delta T/min supply limits, breech pressure; V11H min return 135 F; altitude derate.
- **missing:** All Burnham research (boiler-steam-low-pressure, boiler-hot-water): Alpine and K2 condensing (fault codes, combustion), Series 2/3 and V8H steam, current Burnham Commercial manuals; Hartford loop dimension and header height not printed in text of the manuals read (piping figures are images). MPC 'Recommended Periodic Testing' table (Section VI pp. 80-81) not reached by text extraction.
- **blocked:** All Burnham research (boiler-steam-low-pressure, boiler-hot-water): none hit; not attempted for Alpine/K2 due to budget

Documents read:
- Burnham Commercial Model MPC Cast Iron Commercial Boilers, Installation, Operating and Service Instructions, 101786-01, R10, 2021-07, burnhamcommercial.com <https://www.burnhamcommercial.com/wp-content/uploads/2019/08/101786-01-MPC-IO-Manual-R10_07-21.pdf>
- Installation, Operating and Service Instructions for V11H Series Commercial Cast Iron Boiler, 8142621, R4, 2021-05, burnhamcommercial.com <https://www.burnhamcommercial.com/wp-content/uploads/2019/08/V11H_8142621R4-5-21.pdf>

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | MPC hot water operating limits: minimum return water 80 F, maximum supply-return delta T 80 F, minimum supply water 130 F (beyond these: sustained condensing in combustion chamber) | min return 80 F; max delta T 80 F; min supply 130 F | MPC (commercial cast iron). models as printed: MPC4-MPC18. Source scope: document covers Burnham Commercial MPC4-MPC18; other Burnham commercial lines not checked | verified | P2-BOIL-BUR-012, p. 4 |
| spec | MPC: maintain positive 0.1 in. w.c. at breech (cast iron flue collector) at high fire; ratings based on 10.2% CO2 natural gas, 13.2% oil | +0.1 in. w.c. at breech, high fire; rating basis 10.2% CO2 (NG) | MPC (commercial cast iron). models as printed: MPC4-MPC18. Source scope: document covers Burnham Commercial MPC4-MPC18; other Burnham commercial lines not checked | verified | P2-BOIL-BUR-013, pp. 15, 18 |
| note | MPC / V11H high altitude: ratings apply to 2,000 ft on gas (1,000 ft oil); reduce 4% per 1,000 ft above sea level | 4% per 1,000 ft | MPC (commercial cast iron). models as printed: MPC4-MPC18. Source scope: MPC (BUR-S3 p. 15) and V11H (BUR-S4 p. 11) | secondary | P2-BOIL-BUR-014, p. 15 |
| spec | V11H: return water not below 135 F for prolonged periods; do not introduce return water more than 40 F below idle boiler temperature (thermal shock) | min return 135 F (prolonged); max 40 F below idle boiler temp | V11H (commercial cast iron). models as printed: V1104H-V1123H. Source scope: document covers V11H Series V1104H-V1123H; other models not checked | secondary | P2-BOIL-BUR-015, p. 3 |

