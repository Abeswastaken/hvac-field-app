# Rheem furnace add-on: Split system with a gas furnace indoor unit

Overlay `split-ac-hp--rheem-furnace` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

The phase 2 Rheem gas furnace entries (furnace-gas--rheem 1.0.0), placed on the indoor unit of a split system. Applies when the indoor unit's make is Rheem and its type is a gas furnace (or not yet entered). Entry text, models, values and sources are those of furnace-gas--rheem; only the asset keys are renamed to the indoor unit's keys.

**Matches make:** Rheem (also: Ruud, Rheem Manufacturing).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Applies only when:** indoor.type is empty or furnace_gas (a tech can still add it by hand).

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** EcoNet IFC.

**Scope:** Families the research looked at for Rheem: Renaissance RKNL (package gas/electric, 6-12.5 ton); RGEC package gas/electric 3-6 ton; EcoNet communicating gas heat (residential package units; IFC alarm set ending _F); EcoNet inverter outdoor units (drive board + VSODC); RA20 variable-speed AC with EcoNet; RQNL/RQPL package heat pump 2-4 ton; Renaissance RKKN 6 ton package gas/electric; R801T 80% single-stage furnace, Ultra Low NOx version; R802V / 80MDV two-stage communicating 80% furnace; RLNL-C / RLNL-H Commercial Classic 15-25 ton package AC (gas variants RLNL? not confirmed). Each entry carries its own model scope; an entry applies only to the models its source covers. Ruud is matched as an alias. No Ruud-branded document was read; some Rheem documents print a brand-letter placeholder in the model number. Phase 3: same entries as furnace-gas--rheem, read against the split system's indoor unit.

## Coverage

- **sourced:** This overlay: 11 items from 3 document(s): 4 fault / alarm codes, 1 tables, 2 known issues, 1 manufacturer checks, 3 setpoints, specs, parameters and notes.
- **sourced:** All Rheem research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU gas/electric: Renaissance RKKN 6 ton and RKNL 7.5-12.5 ton IFC flash codes 1-5 (two docs agree), lockout/reset, sequence timings (model-specific), gas pressures, 4%/1,000 ft derate, HPS 610 psig, subcooling charge method; RGEC 3-6 ton gas pressures and altitude warning; RLNL-C/H RTU-C controller description, HPS 610, ambient limits, freeze sensors; EcoNet residential-package gas-heat alarm list (38 codes). RTU heat pump: RQNL/RQPL and RQRM/RQPM/RQNM demand defrost (LED table, 70 F termination w/ jumper options, 14 min max, 34 min/35 F initiation, 6 h backup), HPS 610/420, LPS 15/40, coil sensor ~30k ohm at 35 F, TEST pin procedure. Split AC/HP: RA20 EcoNet charging (charge mode, subcool per chart, 55 F min, 15 ft factory line, oz/ft table). Furnace: R802V/80MDV manifold high/low fire NG+LP, supply ranges, 4%/1,000 ft derate, LP orifice-by-altitude table; R801T Ultra Low NOx: max 2,000 ft, NG only; EcoNet IFC detail for T045_F, A022_F.
- **unverified:** All Rheem research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): None included as unverified. Several EcoNet portal detail pages (drive-board A9xx_O codes, A033_F, A013_F, A003_O) and some RKKN timings/charging are marked secondary because they were read once or the text was partly garbled.
- **missing:** All Rheem research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): RTU-C (ClearControl) alarm list; Renaissance unit control board / Clear Control fault codes; commercial Renaissance heat pump (RLPN/RLQN, RKPN) defrost data; RGEC/RGED alarm code list (M.2); economizer controller checks; EcoNet outdoor (VSODC) status/diagnostic code tables and coil/ambient/discharge thermistor resistance tables for RA14-RA20/RP14-RP20; furnace IFC LED/7-segment code tables for R96V, R95T, R801T, R92P (all in back half of IOMs); igniter specs; furnace pressure switch setpoints and high-altitude pressure switch kits; NG orifice table for R802V (row labels not alignable); Rheem/Ruud service bulletins (none found - rheem.com tech-bulletin pages are water-heater focused); Ruud-branded document copies; WeatherKing / Sure Comfort.
- **blocked:** All Rheem research (rtu-gas-electric, rtu-heat-pump, split-ac-hp, furnace-gas): Truncated by fetch length limit (diagnostics not reached): RKNL 92-23577-80-06 (stops p. 20), RGEC 92-106691-01-02 (stops ~p. 38 of 115), RA20 92-104921-12-07 (stops p. 30; codes pp. 40-66), RP17 92-105074-05-08, RP14AZ 92-104921-26-05, RP14 92-105074-04-15, R801T 92-24161-164-01 (codes pp. 30-41), RGFG 92-24161-104-01 and RGFE/RGGE/RGJF 92-24161-75-04 (codes pp. 74-105), RLNL/RLPL 92-23577-76-05. Refused: manualslib.com (IP blocked) e.g. https://www.manualslib.com/manual/836282/Rheem-Rknl-13-Seer-Series.html ; manualshive.com (Anubis bot wall) e.g. https://manualshive.com/en/manual/rheem/rkkl-series/1451284?page=44 ; Gemaire client errors on https://resource.gemaire.com/is/content/Watscocom/Gemaire/rheem_rknl-b151dl15edng_article_4901791418379922_en_ii.pdf , rheem_racczr060ajt000aaaa0 II and rheem_rgedzr090-120_ii.pdf. MyRheem A011_F detail page loaded blank.

Documents read:
- MyRheem Portal - Residential Package Alarms and Alerts (EcoNet, _F = Furnace), portal page econet_resipackalarms, accessed 2026-12-06, my.rheem.com <https://my.rheem.com/static/private/portal/ea1d949a-14c5-4c2d-86d9-13237b1b3a1e.html>
- Installation Instructions for Upflow/Horizontal Single Stage Ultra Low NOx (Less Than 14 ng/J) Gas Furnaces with Constant-Torque Air Circulation Blower, (-)801T Upflow Series, 92-24161-164-01 (ST-A1252-26-00), -01, resource.bakerdist.com (Watsco distributor) <https://resource.bakerdist.com/is/content/Watscocom/Gemaire/rheem_r801ta050317mua_article_3173828736967392_en_ii.pdf>
- Installation Instructions for Upflow/Horizontal Two Stage, Communicating Gas Furnaces with ECM Blower, (-)802V and (-)(-)80MDV Upflow/Horizontal Series, 92-24161-148-04 (ST-A1220-01-X0), -04 (supersedes -03), inspectapedia.com (copy of Rheem manual) <https://inspectapedia.com/heat/Rheem-Gas-Furnace-802V-80MDV-Manual.pdf>

## Known issues (only on the models named)

### ULTRA LOW NOx R801T: NOT to be used above 2,000 ft (no high-altitude derate allowed) - does not fit a 5,000 ft site

- **Applies to:** Document covers (-)801T Upflow Series ULTRA LOW NOx (<14 ng/J) furnaces only; standard R801T not checked.
- **What:** max elevation 2,000 ft Read twice. Same doc: natural gas only, not certified for LP. Models as printed: (-)801T Ultra Low NOx (e.g. R801TA050317MUA).
- **Status:** verified. **Source:** P2-RHEE-RHM-050, p. 23

### ULTRA LOW NOx R801T: natural gas only, not certified for LP - do not convert

- **Applies to:** Document covers (-)801T Upflow Series ULTRA LOW NOx (<14 ng/J) furnaces only; standard R801T not checked.
- **What:** ULTRA LOW NOx R801T: natural gas only, not certified for LP - do not convert Models as printed: (-)801T Ultra Low NOx.
- **Status:** verified. **Source:** P2-RHEE-RHM-051, pp. 20-21

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| T045_F | T045_F inducer low pressure switch won't close: Low pressure switch open when inducer energized at high speed; must close before ignition. 80+: 5-min lockout (T047_F) if not closed within 14 s / after 6 cycles; 90+: up to 3 cycles then 5-min lockout (T045_F + T047_F). Gas heat locked out, cooling still works. | Check vent for blockage and proper termination / Check spec sheet/II and remove excess vent length/elbows / Repair/replace inducer, its wiring and connections / Replace control board (inducer relay) / Check wiring and connections / Replace split/blocked/disconnected pressure switch hoses / Confirm proper termination; determine if a high altitude kit may be necessary / Replace pressure switch | EcoNet IFC | EcoNet communicating gas heat. models as printed: EcoNet furnaces / residential package (unnamed); page distinguishes 80+ and 90+ furnaces. Source scope: Rheem portal detail page; names no models, only 80+ and 90+ furnaces with EcoNet IFC. | verified | P2-RHEE-RHM-021, detail page T045_F (econet portal) |
| A022_F | A022_F main limit / HALC switch open: Limit (or heat-assisted limit control) tripped 4 times in one heat call, or stayed open > 150 s. Open > 150 s also logs A061_F and leads to 1-hour soft lockout (A111_F) after it recloses. T022_F is the single-trip alert. | Check blower runs in heat and other modes (motor wiring, then motor) / Check airflow: ducts, filters, static pressure vs published max; jumper R-W/W1 and check temp rise and outlet temp vs nameplate / Replace limit if faulty / Check wiring/connections / Check orifice size and high-fire manifold pressure vs nameplate / Reduce input if too high | EcoNet IFC | EcoNet communicating gas heat. models as printed: EcoNet furnaces / residential package (unnamed). Source scope: Rheem portal detail page; names no models. | verified | P2-RHEE-RHM-022, detail page A022_F (econet portal) |
| A033_F | A033_F roll-out switch (MRLC) open - manual reset; gas heat locked out: Manual-reset rollout limit open (flame/heat rolled out of heat exchanger into burner compartment). Control drops igniter/gas valve, runs inducer and blower at high heat; after reset, 10 s inducer postpurge then normal. | Confirm pressure switch(es) not welded closed or bypassed / Confirm inducer at proper RPM and vent within max length; check vent for obstruction; inducer-to-panel/heat exchanger gaskets sealed / Check wiring/connections / Burner assembly correct; burner/blower compartment seals and burner door seals tight / Inspect heat exchanger for crushed tubes or breached collector box | EcoNet IFC | EcoNet communicating gas heat. models as printed: EcoNet furnaces / residential package (unnamed). Source scope: Rheem MyRheem portal EcoNet gas-heat detail page; names no models (EcoNet IFC on furnaces/residential package units). | secondary | P2-RHEE-RHM-066, portal detail page A033_F |
| A013_F | T013_F / A013_F flame lost after established (4 in one heat call -> A013_F or A114_F 1-hour lockout): Flame signal lost after proving; blower runs 90 s off-delay, inducer stays on, ignition retried; 4 losses in one call = alarm / 1-hour lockout (A114_F). | Clean flame sensor with steel wool or a dollar bill - no sandpaper/emery / Check flame rod mounting / Confirm furnace ground / Check flame pattern / Verify gas line sizing / Confirm external regulator works / Check whether any gas safety check valve has tripped | EcoNet IFC | EcoNet communicating gas heat. models as printed: EcoNet furnaces / residential package (unnamed). Source scope: Rheem MyRheem portal EcoNet gas-heat detail page; names no models (EcoNet IFC on furnaces/residential package units). | secondary | P2-RHEE-RHM-067, portal detail page A013_F |

## Tables

### LP orifice/input per burner by altitude (80+ models, 25,000 Btuh/burner at sea level)

Kind specs. Scope: models ?802V*, ??80MDV*; R802V / 80MDV two-stage communicating 80% furnace. Source scope: Document covers (-)802V and (-)(-)80MDV upflow/horizontal two-stage communicating 80% furnaces; other models not checked. 80+ models only per the table note.. Status verified. Source P2-RHEE-RHM-056, Table 9, p. 34.

| Altitude (ft) | Input per burner (Btuh) | LP orifice |
|---|---|---|
| 0-2,000 | 25000 | #54 |
| 2,000-3,000 | 24000 | #54 |
| 3,000-4,000 | 23000 | #54 |
| 4,000-5,000 | 22000 | #54 |
| 5,000-6,000 | 21000 | #54 |
| 6,000-7,000 | 20000 | #54 |
| 7,000-8,000 | 19000 | #55 |
| 8,000-9,000 | 18000 | #55 |
| 9,000-10,000 | 17000 | #55 |

Read twice, rows agree. Doc: sea-level input still reduced 4% per 1,000 ft for LP.

## Setpoints, specs, parameters and notes

| Kind | Item | Value | Scope | Status | Source |
|---|---|---|---|---|---|
| spec | NG supply 6-10.5 in. w.c.; manifold 3.5 in. w.c. | Natural gas supply pressure must be 6" to 10.5" w.c.; manifold 3.5" w.c. | R801T 80% single-stage furnace, Ultra Low NOx version. models as printed: (-)801T Ultra Low NOx. Source scope: Document covers (-)801T Upflow Series ULTRA LOW NOx (<14 ng/J) furnaces only; standard R801T not checked. | secondary | P2-RHEE-RHM-052, pp. 22-23 |
| setpoint | Manifold: NG 3.5 (+/-0.3) high / 1.8 (+/-0.1) low fire; LP 10.0 (+/-0.5) high / 4.9 (+/-0.2) low fire, in. w.c. | NG 3.5" (± .3) high, 1.8" (± .1) low; LP 10.0" (± .5) high, 4.9" (± .2) low | models ?802V*, ??80MDV*; R802V / 80MDV two-stage communicating 80% furnace. Source scope: Document covers (-)802V and (-)(-)80MDV upflow/horizontal two-stage communicating 80% furnaces; other models not checked. | verified | P2-RHEE-RHM-053, p. 26 |
| spec | Gas supply: NG 5-10.5 in. w.c. (6-7 recommended); LP 11-13 in. w.c. | Natural gas supply pressure must be 5" to 10.5" w.c. LP gas supply pressure must be 11" to 13" w.c. | models ?802V*, ??80MDV*; R802V / 80MDV two-stage communicating 80% furnace. Source scope: Document covers (-)802V and (-)(-)80MDV upflow/horizontal two-stage communicating 80% furnaces; other models not checked. | verified | P2-RHEE-RHM-054, p. 25 |

## Checklist items added

### Rheem furnace: manufacturer checks (modes: troubleshooting, comprehensive)

- [ ] **80+ furnace above 2,000 ft: derate 4% per 1,000 ft via orifice change per Table 8 (NG) / Table 9 (LP); 80+ tables only, never for 90+** (verified; P2-RHEE-RHM-055). Value: 4% per thousand feet. Applies to: R802V / 80MDV two-stage communicating 80% furnace. Source scope: Document covers (-)802V and (-)(-)80MDV upflow/horizontal two-stage communicating 80% furnaces; other models not checked. Source: pp. 32-34.

