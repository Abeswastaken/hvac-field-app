# Weil-McLain add-on: Hot water boiler (closed loop)

Overlay `boiler-hot-water--weil-mclain` v1.0.0, extends `boiler-hot-water@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Weil-McLain add-on for Hot water boiler (closed loop): 6 entries read in Weil-McLain documents (4 verified, 2 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Weil-McLain.

**Scope:** Families the research looked at for Weil-McLain: EG/PEG Series 7; EG/PEG/EGH Series 5; Evergreen Series 2. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 6 items from 1 document(s): 1 tables, 1 manufacturer checks, 4 setpoints, specs, parameters and notes.
- **sourced:** All Weil-McLain research (boiler-hot-water, boiler-steam-low-pressure): Steam: header height, skimming procedure (resolves open item), gauge glass levels, LWCO blowdown piping, hydro test. Evergreen S2: min flow table, design temperature rise by size and 50 F firing-rate reduction, glycol restriction, altitude parameter.
- **missing:** All Weil-McLain research (boiler-hot-water, boiler-steam-low-pressure): Combustion CO2/CO targets (Evergreen boiler manual 550-100-579 and Evergreen 70-155 manual pp. 91-92 beyond extraction cap); Evergreen fault/lockout code list; Hartford loop dimension (figure label '2"' garbled); Ultra, SlimFit, CGa not researched; sensor resistance tables; approved freeze fluid list and max %.
- **blocked:** All Weil-McLain research (boiler-hot-water, boiler-steam-low-pressure): Evergreen-Series-2-Boiler-Manual-0126.pdf (weil-mclain.com) returned client error; partstown copy WLCM-220-299-300-399_iom.pdf client error; long Weil-McLain PDFs truncated by fetch text cap at about 100k characters.

Documents read:
- Evergreen Series 2 Condensing Gas Boiler Advanced Manual, sizes 110/155/220/299/300/399, 550-100-581, 0325, 2025-03, weil-mclain.com <https://www.weil-mclain.com/wp-content/uploads/Evergreen-S2-550100581_0325-Advanced-Manual.pdf>

## Tables

### Evergreen S2 minimum water flow (GPM) high fire / low fire: 110: 5.0/2.1; 155: 7.0/2.9; 220: 10/2.4; 299/300: 13/3.2; 399: 18/4.0

Kind specs. Scope: Evergreen Series 2. models as printed: EVG 110; EVG 155; EVG 220; EVG 299; EVG 300; EVG 399. Source scope: document covers Evergreen Series 2 sizes 110-399; Evergreen Series 1/Pro not checked. Status verified. Source P2-BOIL-WM-007, p. 12.

| Size | Min flow high fire (GPM) | Min flow low fire (GPM) |
|---|---|---|
| 110 | 5.0 | 2.1 |
| 155 | 7.0 | 2.9 |
| 220 | 10 | 2.4 |
| 299/300 | 13 | 3.2 |
| 399 | 18 | 4.0 |

Read twice, values agree.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Evergreen S2 suggested design temperature rise: 20 F (110/155), 25 F (220/299/300), 30 F (399); firing rate reduces at 50 F differential; rises above 35 F not recommended in high temp systems | design rise 20/25/30 F by size; firing reduction at 50 F; >35 F not recommended (high temp systems) | Evergreen Series 2. models as printed: EVG 110; EVG 155; EVG 220; EVG 299; EVG 300; EVG 399. Source scope: document covers Evergreen Series 2 sizes 110-399; Evergreen Series 1/Pro not checked | verified | P2-BOIL-WM-008, p. 12 |
| note | Evergreen: never use automotive or standard glycol antifreeze, including glycol made for hydronic systems; use only freeze-protection fluids listed by Weil-McLain | only Weil-McLain-listed freeze-protection fluids | Evergreen Series 2. models as printed: EVG 110; EVG 155; EVG 220; EVG 299; EVG 300; EVG 399. Source scope: Evergreen Series 2 (Advanced Manual p. 4) and Evergreen 70/110/155 (Boiler Manual p. 7); approved list (p. 92) not reached | verified | P2-BOIL-WM-009, WM-S3 p. 4; WM-S4 p. 7 |
| note | Evergreen S2: boiler model, altitude and fuel type are critical parameters and must be entered correctly at set-up (altitude option shown 0-2000 FEET) |  | Evergreen Series 2. models as printed: EVG 110; EVG 155; EVG 220; EVG 299; EVG 300; EVG 399. Source scope: document covers Evergreen Series 2 sizes 110-399; Evergreen Series 1/Pro not checked | verified | P2-BOIL-WM-010, pp. 4, 14 |
| note | Evergreen S2 flame failure: gas valve closes, post-purge, retry; after five failures waits 60 minutes before trying again | 5 failures then 60 min wait | Evergreen Series 2. models as printed: EVG 110; EVG 155; EVG 220; EVG 299; EVG 300; EVG 399. Source scope: document covers Evergreen Series 2 sizes 110-399; Evergreen Series 1/Pro not checked | secondary | P2-BOIL-WM-011, p. 9 |

## Checklist items added

### Weil-McLain: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Evergreen S2 force high fire for combustion test: Contractor menu > Diagnostics > Manual Test Mode > FORCE RATE = HIGH > SAVE** (secondary; P2-BOIL-WM-012). Applies to: Evergreen Series 2. models as printed: EVG 110; EVG 155; EVG 220; EVG 299; EVG 300; EVG 399. Source scope: document covers Evergreen Series 2 sizes 110-399; Evergreen Series 1/Pro not checked Source: p. 11.

