# Viessmann add-on: Hot water boiler (closed loop)

Overlay `boiler-hot-water--viessmann` v1.0.0, extends `boiler-hot-water@1.1.0`. Generated from tools/research by tools/build_overlays.py.

Viessmann add-on for Hot water boiler (closed loop): 6 entries read in Viessmann documents (6 verified). Known issues apply only to the models named in their scope.

**Matches make:** Viessmann (also: Viessmann Manufacturing Company).

**Controllers with entries:** Vitotronic; burner control unit.

**Scope:** Families the research looked at for Viessmann: Vitodens 200-W; Vitodens 100-W; Vitocrossal 200 CM2 / 300 CU3A. Each entry carries its own model scope; an entry applies only to the models its source covers.

## Coverage

- **sourced:** This overlay: 6 items from 6 document(s): 1 fault / alarm codes, 4 known issues, 1 setpoints, specs, parameters and notes.
- **sourced:** All Viessmann research (boiler-hot-water): Known issues and fault codes from manufacturer TSBs and recall notice with exact model scope (Vitodens 200-W/222-F HX recall; Vitocrossal F4/F6/F8; Vitodens 85/120 burner alignment).
- **missing:** All Viessmann research (boiler-hot-water): Combustion CO2 targets, fault code tables, sensor resistance tables, altitude settings for Vitodens/Vitocrossal (service instruction PDFs not readable).
- **blocked:** All Viessmann research (boiler-hot-water): https://www.viessmann-us.com/doc/b2he/vitodens_200-b2he_si.pdf and https://www.viessmann-us.com/doc/b1he/vitodens_100-b1he_is.pdf returned client error.

Documents read:
- Safety notice / voluntary recall: Vitodens 200-W B2HB and Vitodens 222-F B2TB heat exchanger, 2019-04-25, viessmann-us.com <https://www.viessmann-us.com/en/services/vitodens-2xx-recall.html>
- TSB-010 Burner is locked out with fault code F6 (Vitocrossal 300 CU3A), TSB-010, 02, 2017-11-24, viessmann-us.com <https://www.viessmann-us.com/en/services/tsb/tsb-010.html>
- TSB-008 Burner is locked out with fault code F8 (Vitocrossal 200 CM2), TSB-008, 02, 2017-11-24, viessmann-us.com <https://www.viessmann-us.com/en/services/tsb/tsb-008.html>
- TSB-012 Burner is locked out with fault code F4 (Vitocrossal 200 CM2), TSB-012, 01, 2020-03-24, viessmann-us.com <https://www.viessmann-us.com/en/services/tsb/tsb-012.html>
- TSB-016 Burner tube misalignment can lead to faults (Vitodens 100-W/200-W 85 and 120), TSB-016, 01, 2026-05-05, viessmann-us.com <https://www.viessmann-us.com/en/services/tsb/tsb-016.html>
- TSB-009 Detailed fault codes at coding address 38 (Vitodens 200/222), TSB-009, 02, 2017-11-30, viessmann-us.com <https://www.viessmann-us.com/en/services/tsb/tsb-009.html>

## Known issues (only on the models named)

### Heat exchanger back plate can corrode through (condensate leak; rare flue gas leak/CO) on units built Sep 1 2014 - Apr 13 2017; inspect/replace HX under voluntary recall

- **Applies to:** Known issue on Vitodens 200-W B2HB models 19/26/35 and 222-F B2TB models 19/35 manufactured September 1, 2014 to April 13, 2017 (check serial with Viessmann's tool); not stated for other Viessmann lines
- **What:** Heat exchanger back plate can corrode through (condensate leak; rare flue gas leak/CO) on units built Sep 1 2014 - Apr 13 2017; inspect/replace HX under voluntary recall Notice dated April 25, 2019. Remedy: Viessmann inspects and replaces the heat exchanger via a licensed contractor. Models as printed: B2HB 19; B2HB 26; B2HB 35; B2TB 19; B2TB 35.
- **Status:** verified. **Source:** P2-BOIL-VIE-001, recall page

### F8 lockout / repeated flame loss in phase 6-7: check combustion air, gas pressure/fuel/pipe and regulator sizing, burner dust; pack insulation wool around burner tube and electrodes; give each boiler its own regulator close to boiler

- **Applies to:** TSB-008 applies to Vitocrossal 200 CM2 models 400 to 620; other models not covered
- **What:** Repeated flame loss during phase 6 or 7. Models as printed: CM2 400; CM2 500; CM2 620.
- **Checks:** 1) Ensure combustion air not contaminated; verify gas pressure, fuel type, gas pipe and regulator sizing; check burner cylinder for dust 2) Pack supplied insulation wool around burner tube and electrodes where they pass through burner door refractory (prevents condensate on flame sensing electrode) 3) Ensure each boiler has its own gas regulator installed as close to the boiler as possible
- **Status:** verified. **Source:** P2-BOIL-VIE-003, TSB-008

### F4 recurring lockout (no flame signal during safety time): pre-August 2019 units have older ionization electrode; replace with nickel-iron electrode part 7861491

- **Applies to:** Known issue on Vitocrossal 200 CM2 models 400, 500, 620 produced before August 2019; later units already have NiFe electrode Known on the models listed in the source; not documented for other Viessmann models in the documents read.
- **What:** Flame does not build during safety time; no ionization signal. Models as printed: CM2 400; CM2 500; CM2 620.
- **Checks:** 1) If built before August 2019 with older electrode and symptoms present, replace ionization electrode with NiFe electrode p/n 7861491
- **Status:** verified. **Source:** P2-BOIL-VIE-004, TSB-012

### After service, misaligned burner tube (door pin vs flame body alignment hole) or poorly sealed gasket causes F.380/F.381 faults or safety shutdown and can overheat burner door: check alignment and gasket seating

- **Applies to:** TSB-016 applies to Vitodens 100-W B1HE/B1KE and 200-W B2HE models 85 and 120; other sizes not covered
- **What:** After service, misaligned burner tube (door pin vs flame body alignment hole) or poorly sealed gasket causes F.380/F.381 faults or safety shutdown and can overheat burner door: check alignment and gasket seating Models as printed: B1HE 85; B1HE 120; B1KE 85; B1KE 120; B2HE 85; B2HE 120.
- **Checks:** 1) Confirm burner door pin and flame body alignment hole are aligned 2) Verify gasket seated, aligned and sealed 3) Follow 'Checking the Burner Gasket and Flame Body Assembly' in model service instructions
- **Status:** verified. **Source:** P2-BOIL-VIE-005, TSB-016

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| F6 | F6 lockout: faulty boiler water temperature sensor (dual-element sensor elements read too far apart): Burner locked out; faulty boiler water temperature sensor; dual elements disagree. | Test boiler water temperature sensor; replace per Vitocrossal 300 CU3A service instructions | Vitotronic | models CU3A*; Vitocrossal 300 CU3A. Source scope: TSB-010 applies to Vitocrossal 300 CU3A Series (all models); other Vitocrossal not covered | verified | P2-BOIL-VIE-002, TSB-010 |

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| note | Detailed fault codes are stored at coding address 38; listings are in the latest Start-up and Service Instructions and Viessmann's Fault Code Checker |  | models WB2B*, B2HA*, B2HB*, B2TA*, B2TB*; Vitodens 200 / 200-W / 222-F. Source scope: TSB-009 applies to Vitodens 200 WB2B, 200-W B2HA/B2HB, 222-F B2TA/B2TB (all models) | verified | P2-BOIL-VIE-006, TSB-009 |

