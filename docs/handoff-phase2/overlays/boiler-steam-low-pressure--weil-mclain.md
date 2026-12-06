# Weil-McLain add-on: Low-pressure steam boiler

Overlay `boiler-steam-low-pressure--weil-mclain` v1.0.0, extends `boiler-steam-low-pressure@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Weil-McLain add-on for Low-pressure steam boiler: 6 entries read in Weil-McLain documents (4 verified, 2 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Weil-McLain.

**Scope:** Families the research looked at for Weil-McLain: EG/PEG Series 7; EG/PEG/EGH Series 5; Evergreen Series 2. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 6 items from 2 document(s): 2 manufacturer checks, 4 setpoints, specs, parameters and notes.
- **sourced:** All Weil-McLain research (boiler-hot-water, boiler-steam-low-pressure): Steam: header height, skimming procedure (resolves open item), gauge glass levels, LWCO blowdown piping, hydro test. Evergreen S2: min flow table, design temperature rise by size and 50 F firing-rate reduction, glycol restriction, altitude parameter.
- **missing:** All Weil-McLain research (boiler-hot-water, boiler-steam-low-pressure): Combustion CO2/CO targets (Evergreen boiler manual 550-100-579 and Evergreen 70-155 manual pp. 91-92 beyond extraction cap); Evergreen fault/lockout code list; Hartford loop dimension (figure label '2"' garbled); Ultra, SlimFit, CGa not researched; sensor resistance tables; approved freeze fluid list and max %.
- **blocked:** All Weil-McLain research (boiler-hot-water, boiler-steam-low-pressure): Evergreen-Series-2-Boiler-Manual-0126.pdf (weil-mclain.com) returned client error; partstown copy WLCM-220-299-300-399_iom.pdf client error; long Weil-McLain PDFs truncated by fetch text cap at about 100k characters.

Documents read:
- EG/PEG Series 7 Natural Gas-Fired Boilers, Boiler Manual, 550-100-225, 0425, 2025-04, weil-mclain.com <https://www.weil-mclain.com/wp-content/uploads/EG-Series-7-Boiler-Manual-0425.pdf>
- EG/PEG/EGH Series 5 Gas-Fired Boilers, Boiler Manual (file EGH-Boiler-Manual.pdf; cover reads Control Supplement and Gas Control Parts), 550-142-905, 0319, 2019-03, weil-mclain.com <https://www.weil-mclain.com/wp-content/uploads/EGH-Boiler-Manual.pdf>

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | Steam header: minimum 24 in. from water line to bottom of header; steam supply on same end as controls; offset header to prevent bending at section tappings | 24 in. minimum, water line to bottom of header | models EG-*, PEG-*; EG/PEG Series 7 (steam). Source scope: document covers EG and PEG Series 7 gas steam/water boilers; other Weil-McLain steam lines not checked | verified | P2-BOIL-WM-001, p. 24, Table 7 note and Figure 21 |
| spec | Steam gauge glass level: fill to normal water line, halfway up gauge glass; operating no more than 1/2 glass and not less than 1/4 in. above bottom of glass | normal = 1/2 glass; operating limits: <= 1/2 glass, >= 1/4 in. above bottom | models EGH-*, EG-*, PEG-*; EG/PEG/EGH Series 5 (steam). Source scope: document covers EG/PEG/EGH Series 5 (EGH = steam); Series 7 and other lines not checked | verified | P2-BOIL-WM-003, pp. 24-25 |
| spec | Hydrostatic test steam boilers at 45-55 psi; inlet gas pressure 5-13 in. w.c.; manifold 3.5 in. w.c. (natural gas) | hydro test 45-55 psi; gas inlet 5 in. w.c. min / 13 in. w.c. max; manifold 3-1/2 in. w.c. | models EG-*, PEG-*; EG/PEG Series 7 (steam). Source scope: document covers EG and PEG Series 7 gas steam/water boilers; other Weil-McLain steam lines not checked | secondary | P2-BOIL-WM-004, p. 15 (hydro test); p. 30 (gas pressures) |
| spec | Steam limit control maximum setting 15 psi (240 F for water); test controls with burners firing (burners must go off) | max 15 psi steam limit | models EGH-*; EG/PEG/EGH Series 5 (steam). Source scope: document covers EG/PEG/EGH Series 5 (EGH = steam); Series 7 and other lines not checked | secondary | P2-BOIL-WM-006, p. 27 (checkout); p. 14 |

## Checklist items added

### Weil-McLain: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **Skim new steam boiler: 1-1/2 in. pipe from skim tapping to drain, water line at midpoint of skim tapping, fire below steaming rate, feed water, skim until discharge is clear (may take several hours)** (verified; P2-BOIL-WM-002). Steps: 1) Pipe 1-1/2 in. from skim tapping to floor drain. 2) Set water line to midpoint of skim tapping (Figure 5). 3) Fire boiler, keep temperature below steaming rate; cycle burners to prevent pressure rise. 4) Feed water to hold level; skim until discharge is clear (may take several hours). 5) Drain warm (not hot); flush interior under full pressure until clear. 6) Remove skim piping, plug tapping. 7) Refill with fresh water to water line; steam 15 min to drive off dissolved gases; stop burners. 8) Check traps and air vents. 9) Repeat after several weeks of operation if needed. Applies to: EG/PEG/EGH Series 5 (steam). Source scope: document covers EG/PEG/EGH Series 5 (EGH = steam); Series 7 and other lines not checked Source: p. 25, Start-up, cleaning steam boilers.
- [ ] **LWCO blowdown line piped near floor close to floor drain; never plugged, valved or obstructed; feeders not for primary low-water control** (verified; P2-BOIL-WM-005). Applies to: EG/PEG Series 7 (steam). Source scope: document covers EG and PEG Series 7 gas steam/water boilers; other Weil-McLain steam lines not checked Source: p. 28.

