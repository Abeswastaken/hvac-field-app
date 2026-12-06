# Daikin add-on: Air-cooled chiller

Overlay `chiller-air-cooled--daikin` v1.0.0, extends `chiller-air-cooled@1.0.0`. Generated from tools/research by tools/build_overlays.py.

Daikin add-on for Air-cooled chiller: 2 entries read in Daikin documents (2 verified). Known issues apply only to the models named in their scope.

**Matches make:** Daikin (also: Daikin Comfort, Daikin Comfort Technologies, Daikin Applied, McQuay, Daikin McQuay).

**Controllers with entries:** MicroTech (Magnitude HMI).

**Scope:** Families the research looked at for Daikin: Daikin Magnitude WMC-D / TMC; Daikin Trailblazer AGZ-F; Daikin Pathfinder AWV-B. Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman and Amana are a separate overlay.

## Coverage

- **sourced:** This overlay: 2 items from 2 document(s): 2 tables.
- **sourced:** All Daikin research (chiller-water-cooled, chiller-air-cooled): Magnitude WMC-D/TMC (IOM 1210-8, 2023): operating limits table (LCHW 38-60 F, ECWT 55-105 F running / 40 F min at startup), relief valve settings 200/225/200 psi, Lenient Flow timers. Trailblazer AGZ-F (IOM 1359-4, 2026, R-32): operating limits. Pathfinder AWV-B (IOM 1242-11, 2025): operating limits.
- **missing:** All Daikin research (chiller-water-cooled, chiller-air-cooled): MicroTech alarm tables (WMC p. 53, AGZ p. 44+, AWV p. 79) and maintenance schedules (WMC p. 66, AGZ p. 99, AWV p. 101) - all past the fetch-tool cutoff. WME, WMC-E, AWV-C, older AGZ vintages not read. No sensor tables.
- **blocked:** All Daikin research (chiller-water-cooled, chiller-air-cooled): All three Daikin IOM PDFs at tahoeweb.daikinapplied.com are readable only for roughly the first 32-40 pages (fetch tool truncation).

Documents read:
- Trailblazer AGZ-F Air-Cooled Scroll Chillers, Installation, Operation & Maintenance, IOM 1359-4, 4, August 2026, tahoeweb.daikinapplied.com (linked from daikinapplied.com Trailblazer page) <https://tahoeweb.daikinapplied.com/api/general/DownloadDocumentByName/media/IOM1359-4.pdf/>
- Pathfinder AWV Air-Cooled Screw Chillers, Installation, Operation & Maintenance, IOM 1242-11, 11, August 2025, tahoeweb.daikinapplied.com (linked from daikinapplied.com Pathfinder page) <https://tahoeweb.daikinapplied.com/api/general/DownloadDocumentByName/media/IOM1242-11.pdf/>

## Tables

### AGZ-F operating limits: ambient 32-125 F (to -10 F with low-ambient option); LCHW 40-65 F (15-65 F with glycol); evaporator delta-T 6-20 F; max evaporator inlet 85 F running, 100 F off

Kind specs. Scope: models AGZ*F; Daikin Trailblazer AGZ-F. Source scope: Trailblazer AGZ-F (30-230 tons, R-32) per IOM 1359-4; older AGZ vintages (A-E, R-410A/R-22) not checked. Status verified. Source P2-CHIL-DKN-004, p. 5 Table 1.

| Limit | Value |
|---|---|
| Max standby ambient | 130 F (54 C) |
| Max operating ambient | 125 F (52 C) |
| Min operating ambient, standard control | 32 F (0 C) |
| Min operating ambient, low-ambient option | -10 F (-23 C) |
| Leaving chilled water | 40-65 F (4-18 C) |
| Leaving chilled fluid with glycol | 15-65 F (-9 to 18 C) |
| Operating chilled water delta-T | 6-20 F (3.3-11.1 C) |
| Max evaporator inlet, operating | 85 F (29 C) |
| Max evaporator inlet, non-operating | 100 F (38 C) |

Read twice, agree. Scope: AGZ F vintage, R-32. Loop volume rule of thumb 'two to three times the chilled water gpm' (p. 21) is described as 'often used', not a Daikin requirement. Unit locks out on No Flow alarm and needs manual reset (p. 19-24 prose). Value as printed: LCHW 40-65 F; dT 6-20 F; ambient 32-125 F.

### AWV-B operating limits: LCHW 40-70 F (17-70 F with antifreeze; no unloading below 25 F leaving); delta-T 6-20 F; max evaporator inlet 88 F running, 100 F off; min ambient 32 F standard (to -10/-20/-30 F with low-ambient options)

Kind specs. Scope: models AWV*B; Daikin Pathfinder AWV. Source scope: Pathfinder AWV B-vintage (100-565 tons, R-134a/R-513A) per IOM 1242-11; AWV-C (IOM 1380-1) not checked. Status verified. Source P2-CHIL-DKN-005, p. 5 Table 1.

| Limit | Starting | Operating |
|---|---|---|
| Max standby ambient | 130 F (54.4 C) |  |
| Min ambient, standard control | 32 F (0 C) | 32 F (0 C) |
| Min ambient, low-ambient + VFD fans | -10 F (-23.3 C) | -20 F (-28.9 C) |
| Min ambient, low-ambient + VFD fans + IWSE (full IWSE mode) | -20 F (-28.9 C) | -20 F (-28.9 C) |
| Min ambient, low-ambient + high-static ECM/DCM fans + IWSE (heat trace on valves) | -30 F (-34.4 C) | -30 F (-34.4 C) |
| Leaving chilled water, water only |  | 40-70 F (4.4-21.1 C) |
| Leaving fluid with anti-freeze |  | 17-70 F (-8.3-21.1 C) |
| Chilled water delta-T |  | 6-20 F (3.3-11.1 C) |
| Max evaporator inlet, operating |  | 88 F (31.1 C) |
| Max evaporator inlet, non-operating |  | 100 F (38 C) |

Read twice, agree. Maximum operating ambient 'is determined by unit configuration' (not a fixed number). Value as printed: LCHW 40-70 F; dT 6-20 F; min ambient 32 F std.

