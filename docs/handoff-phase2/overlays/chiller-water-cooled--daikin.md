# Daikin add-on: Water-cooled chiller

Overlay `chiller-water-cooled--daikin` v1.0.0, extends `chiller-water-cooled@1.0.0`. Generated from tools/research by tools/build_overlays.py.

Daikin add-on for Water-cooled chiller: 3 entries read in Daikin documents (3 verified). Known issues apply only to the models named in their scope.

**Matches make:** Daikin (also: Daikin Comfort, Daikin Comfort Technologies, Daikin Applied, McQuay, Daikin McQuay).

**Controllers with entries:** MicroTech (Magnitude HMI).

**Scope:** Families the research looked at for Daikin: Daikin Magnitude WMC-D / TMC; Daikin Trailblazer AGZ-F; Daikin Pathfinder AWV-B. Each entry carries its own model scope; an entry applies only to the models its source covers. Goodman and Amana are a separate overlay.

## Coverage

- **sourced:** This overlay: 3 items from 1 document(s): 2 tables, 1 setpoints, specs, parameters and notes.
- **sourced:** All Daikin research (chiller-water-cooled, chiller-air-cooled): Magnitude WMC-D/TMC (IOM 1210-8, 2023): operating limits table (LCHW 38-60 F, ECWT 55-105 F running / 40 F min at startup), relief valve settings 200/225/200 psi, Lenient Flow timers. Trailblazer AGZ-F (IOM 1359-4, 2026, R-32): operating limits. Pathfinder AWV-B (IOM 1242-11, 2025): operating limits.
- **missing:** All Daikin research (chiller-water-cooled, chiller-air-cooled): MicroTech alarm tables (WMC p. 53, AGZ p. 44+, AWV p. 79) and maintenance schedules (WMC p. 66, AGZ p. 99, AWV p. 101) - all past the fetch-tool cutoff. WME, WMC-E, AWV-C, older AGZ vintages not read. No sensor tables.
- **blocked:** All Daikin research (chiller-water-cooled, chiller-air-cooled): All three Daikin IOM PDFs at tahoeweb.daikinapplied.com are readable only for roughly the first 32-40 pages (fetch tool truncation).

Documents read:
- Installation, Operation, and Maintenance Manual, Magnitude Magnetic Bearing Centrifugal Chillers, Model WMC-D / TMC, IOM 1210-8, 8, January 2023, tahoeweb.daikinapplied.com (linked from daikinapplied.com Magnitude page) <https://tahoeweb.daikinapplied.com/api/general/DownloadDocumentByName/media/IOM1210-8_WMC-D_01102023_HR.pdf/>

## Tables

### Operating limits (Table 1): leaving chilled water 38-60 F; entering condenser water 55-105 F running (40-105 F at startup); leaving condenser water max 111 F; equipment room 40-104 F

Kind specs. Scope: models WMC*-D, TMC*; Daikin Magnitude WMC. Source scope: Magnitude WMC-D (dual) / TMC, 86-400 tons, R-134a or R-513A, per IOM 1210-8; WME, WMC-E, WMT and other Daikin models not checked. Status verified. Source P2-CHIL-DKN-001, p. 6 Table 1.

| Condition | Parameter | Value (F) |
|---|---|---|
| Equipment room | Operating | 40-104 |
| Equipment room | Standby, water in vessels | 40-104 |
| Equipment room | Standby, no water in vessels | 0-104 |
| Standby | Max entering chilled water, R-134a | 115 |
| Standby | Max entering chilled water, R-513A | 112 |
| Startup | Max entering chilled water, R-134a | 90 |
| Startup | Max entering chilled water, R-513A | 90 |
| Startup | Max entering condenser water | 105 |
| Startup | Min entering condenser water | 40 |
| Operating | Max leaving chilled water, cooling | 60 |
| Operating | Min leaving chilled water, cooling | 38 |
| Operating | Max leaving condenser water, cooling | 111 |
| Operating | Max entering condenser water, cooling | 105 |
| Operating | Min entering condenser water, cooling | 55 |

Read twice, values agree. Second read noted the Startup/Standby column assignment for the condenser-water 105/40 F rows was inferred from layout; first read placed them under standby/startup. Free cooling: 'FREE COOLING INSTALLATIONS MUST PROVIDE CONDENSER WATER ABOVE 60°F BEFORE STARTING.' (p. 15 wiring note). Value as printed: LCHW 38-60 F; ECWT 55-105 F (operating), 40-105 F (startup).

### Relief valve settings: evaporator 200 psi, condenser 225 psi (2 valves), each suction line 200 psi

Kind specs. Scope: models WMC*-D, TMC*; Daikin Magnitude WMC. Source scope: Magnitude WMC-D (dual) / TMC, 86-400 tons, R-134a or R-513A, per IOM 1210-8; WME, WMC-E, WMT and other Daikin models not checked. Status verified. Source P2-CHIL-DKN-002, p. 11 Table 2.

| Valve | Location | Setting (psi) | Capacity (lb/min air) | Qty | Connection |
|---|---|---|---|---|---|
| Evaporator | Top of evaporator | 200 | 75.5 | 1 | 1.0 in FNPT |
| Condenser | Top of condenser | 225 | 84.4 | 2 | 1.0 in FNPT |
| Suction line | Each suction line | 200 | 6.9 | 1 per compressor | 3/8 in flare |

Read twice, agree. Value as printed: Evap 200 / Cond 225 / Suction 200 psi.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| setpoint | Lenient Flow logic (default On): evaporator flow-loss timer 3-12 s (default 12 s); condenser flow-loss timer 3-20 s (default 20 s) | evap 12 s default (3-12); cond 20 s default (3-20) | models WMC*-D, TMC*; Daikin Magnitude WMC. Source scope: Magnitude WMC-D (dual) / TMC, 86-400 tons, R-134a or R-513A, per IOM 1210-8; WME, WMC-E, WMT and other Daikin models not checked | verified | P2-CHIL-DKN-003, p. 32 |

