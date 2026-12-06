# Trane add-on: Air-cooled chiller

Overlay `chiller-air-cooled--trane` v1.0.0, extends `chiller-air-cooled@1.0.0`. Generated from tools/research by tools/build_overlays.py.

Trane add-on for Air-cooled chiller: 4 entries read in Trane documents (4 secondary). Known issues apply only to the models named in their scope.

**Matches make:** Trane (also: Trane Technologies, Trane Commercial).

**Controllers with entries:** CH530.

**Scope:** Families the research looked at for Trane: Trane Series R RTHD; Trane Series R RTAC air-cooled; Trane CenTraVac CVHE/CVHF/CVHG. Each entry carries its own model scope; an entry applies only to the models its source covers. American Standard is a separate overlay; shared Trane / American Standard documents are listed in both where the research read them for both.

## Coverage

- **sourced:** This overlay: 4 items from 1 document(s): 4 fault / alarm codes.
- **sourced:** All Trane research (chiller-water-cooled, chiller-air-cooled): RTHD water-cooled screw UC800 diagnostics (RLC-SVU006B-GB, 2020): HPC 180/135 psig, low/high differential refrigerant pressure, low oil flow, LERT, flow lost/overdue, low evap water temp, phase loss/reversal, over/under voltage, loss of oil, starter failed - with hex code, severity, persistence, reset. RTAC (RTAC-SVX01F, older, via manualsonline, secondary): low diff pressure 35 psid, LRTC, low oil flow, low chilled water temp. CenTraVac CVHE/F/G (CVHE-SVX005E, 2026): oil/refrigerant pairing (R-123 OIL00022; R-514A OIL00379/380), 9 gal oil, >3 psid differential at all times, 104 F max room, 150/300 psig waterside.
- **missing:** All Trane research (chiller-water-cooled, chiller-air-cooled): CenTraVac Symbio/UC800 diagnostics list, CenTraVac recommended maintenance/oil change/purge intervals, operator log and annual inspection list (all past the fetch-tool cutoff at ~p. 41 of the IOM). CGAM, RTWD, RTAF, CVHH not reached. No sensor tables. Phase 1 already holds Trane purge (D5) and approach (D2) values.
- **blocked:** All Trane research (chiller-water-cooled, chiller-air-cooled): CVHE-SVX005E-EN text cut at ~103k characters (p. ~41 of ~103). Web search budget for the session ran out before Trane CenTraVac diagnostics, CGAM and RTWD documents could be located. support.trane.com section pages list article titles without links.

Documents read:
- RTAC air-cooled Series R chiller manual (140-500 ton, 60 Hz), Diagnostics section, RTAC-SVX01F-EN, F, not shown on page, auto.manualsonline.com (manual-hosting site; page view of the Trane document) <https://auto.manualsonline.com/manuals/mfg/trane/rtac_140500_ton_units_60_hz.html?p=131>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| 1AE / 1AF Low Differential Refrigerant Pressure | Low differential refrigerant pressure, circuit 1 / 2: Circuit differential pressure below 35 psid for more than 2000 psid-sec (ignored first 1 min single-compressor circuit, 2.5 min manifolded). Immediate, latch, remote reset. |  | CH530 | models RTAC*; Trane Series R RTAC. Source scope: RTAC 140-500 ton 60 Hz per RTAC-SVX01F-EN p. 131 (older revision, CH530-era controls); other Trane models and newer UC800 RTAC firmware not checked | secondary | P2-CHIL-TRN-015, p. 131 Diagnostics |
| 194 / 195 Low Evaporator Refrigerant Temperature | Low evaporator refrigerant temperature, circuit 1 / 2: Saturated evaporator temp below the Low Refrigerant Temperature Cutout setpoint for 120 F-sec (8 F-sec max rate, min trip 15 s); minimum LRTC setpoint -5 F (18.7 psia). Immediate, latch, remote reset. |  | CH530 | models RTAC*; Trane Series R RTAC. Source scope: RTAC 140-500 ton 60 Hz per RTAC-SVX01F-EN p. 131 (older revision, CH530-era controls); other Trane models and newer UC800 RTAC firmware not checked | secondary | P2-CHIL-TRN-016, p. 131 Diagnostics |
| 198-19B Low Oil Flow | Low oil flow, compressor 1A/1B/2A/2B: Intermediate oil pressure transducer out of acceptable range for 15 s (with circuit delta P above 35 psid); ratio limit 0.50 first 2.5 min, 0.25 after. Immediate, latch, local reset. |  | CH530 | models RTAC*; Trane Series R RTAC. Source scope: RTAC 140-500 ton 60 Hz per RTAC-SVX01F-EN p. 131 (older revision, CH530-era controls); other Trane models and newer UC800 RTAC firmware not checked | secondary | P2-CHIL-TRN-017, p. 131 Diagnostics |
| C6 Low Chilled Water Temp: Unit On | Low chilled water temperature, unit on: Chilled water below the cutout setpoint for 30 F-sec while compressor running; auto-resets 2 min above cutout; does not de-energize the evaporator pump. |  | CH530 | models RTAC*; Trane Series R RTAC. Source scope: RTAC 140-500 ton 60 Hz per RTAC-SVX01F-EN p. 131 (older revision, CH530-era controls); other Trane models and newer UC800 RTAC firmware not checked | secondary | P2-CHIL-TRN-018, p. 131 Diagnostics |

