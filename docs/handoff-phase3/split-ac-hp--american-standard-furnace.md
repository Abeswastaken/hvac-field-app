# American Standard furnace add-on: Split system with a gas furnace indoor unit

Overlay `split-ac-hp--american-standard-furnace` v1.0.0, extends `split-ac-hp@2.0.0`. Built by tools/build_overlays_p3.py from the phase 2 overlay files (entries unchanged, asset keys re-targeted).

The phase 2 American Standard gas furnace entries (furnace-gas--american-standard 1.0.0), placed on the indoor unit of a split system. Applies when the indoor unit's make is American Standard and its type is a gas furnace (or not yet entered). Entry text, models, values and sources are those of furnace-gas--american-standard; only the asset keys are renamed to the indoor unit's keys.

**Matches make:** American Standard (also: American Standard Heating & Air Conditioning, American Standard Heating and Air Conditioning).

**Unit:** Indoor unit (component `indoor`). Make from indoor.make; model from indoor.model; controller from indoor.controller. Its checks are drawn under that unit and hidden when 'Units worked on this visit' names the other unit.

**Applies only when:** indoor.type is empty or furnace_gas (a tech can still add it by hand).

**Asset keys read:** make from indoor.make; model from indoor.model.

**Controllers with entries:** IFC; IFC (red/amber/green LEDs).

**Scope:** Families the research looked at for American Standard: Shared Trane/American Standard documents. Each entry carries its own model scope; an entry applies only to the models its source covers. The Trane overlay can be added by hand; its items keep Trane's model scope. Phase 3: same entries as furnace-gas--american-standard, read against the split system's indoor unit.

## Coverage

- **sourced:** This overlay: 3 items from 2 document(s): 1 fault / alarm codes, 2 tables.
- **sourced:** All American Standard research (split-ac-hp, furnace-gas): Shared-document items copied as AMS-001..004: UD2/DD2 (model first letter A or T) gas pressures/timing and LED codes; S9X1/S9X2/S9B1 pressures, orifices, high-altitude rules; coil sensor relocation kit KIT19795 (names American Standard and RunTru/Tyler (Ameristar)). Furnace derate rule TRN-034 (conflicting) applies to these shared furnace docs too. S9V2 documents reference both brand websites but list only S9V2 model numbers.
- **missing:** All American Standard research (split-ac-hp, furnace-gas): No American Standard-branded heat pump or AC installer guide was found/read (4A6H/4A7A equivalents of 4TWR/4TTR not checked; the Trane 4TWR4/4TWR5/4TWA4 guides do not mention American Standard). Ameristar-specific documents not found. American Standard Silver/Gold/Platinum furnace E-code tables not captured (same truncation as Trane S9V2).
- **blocked:** All American Standard research (split-ac-hp, furnace-gas): Same PDF truncation as Trane entry; search budget exhausted before American Standard-specific documents could be located.

Documents read:
- Installer's Guide, Variable Speed 2-Stage Gas-Fired Furnaces 'Fan Assisted Combustion System' (UD2/DD2), 18-CD31D1-13-EN, 2020-05-13, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-CD31D1-13-EN_05132020.pdf>
- Installer's Guide, Single Stage/Two Stage Condensing Furnaces with High Efficiency Motor (S9X1/S9X2/S9B1), 18-CE12D1-1D-EN, Sept 2020, elibrary.tranetechnologies.com <https://elibrary.tranetechnologies.com/public/residential-hvac/Literature/Installation/18-CE12D1-1D-EN_09162020.pdf>

## Fault, alarm and flash codes

| Code | Title / meaning | Checks | Controller | Scope | Status | Source |
|---|---|---|---|---|---|---|
| Flash counts | UD2/DD2 integrated furnace control LED codes: see table |  | IFC (red/amber/green LEDs) | models AUD2*, ADD2*; Trane XV80 / American Standard 2-stage 80% (UD2/DD2). Source scope: 18-CD31D1-13-EN UD2/DD2 only. Other furnace families (S9V2, S9X2, S8X2) use a 7-segment display with E-codes - not captured. | secondary | P2-TRAN-AMS-002, diagnostics table (end of document) |
| | table: 1 / Flame sensed when no flame should be present; 2 / Pressure switch stuck closed; 3 / 1st stage pressure switch is open / not closing; 4 / Open thermal limit or open rollout; 5 / Open low voltage fuse; 6 / 1st stage pressure switch opened 5 times within one cycle - 1 hour lockout; 7 / System lockout - Retry; 8 / System lockout - Recycle; 9 / Reverse polarity or poor grounding; 10 / Gas valve energized without call for heat; 12 / Ignitor relay failure internal in board - replace IFC; Solid / Gas valve relay failure internal in board - replace IFC; 3 double / 2nd stage pressure switch open; reverts to 1st stage heat; Rapid / Low flame sense current; 1 (status) / 1st stage call for heat; 2 (status) / 2nd stage call for heat; 3 (status) / W2 call present without W1; 4 (status) / Y call present without G; 1 (status) / Standby mode or call for cooling | | | | | |

## Tables

### UD2/DD2 gas pressures and ignition timing

Kind specs. Scope: Trane XV80 / American Standard 2-stage 80% (UD2/DD2). models as printed: AUD2B060-AUD2D120 (A prefix of UD2); ADD2B060-ADD2D120 (A prefix of DD2). Source scope: 18-CD31D1-13-EN (May 2020) covers UD2/DD2 listed models, Trane and American Standard (first letter A or T).. Status verified. Source P2-TRAN-AMS-001, Gas piping; Table 9; sequence of operation.

| Item | NG | LP |
|---|---|---|
| Inlet min (in. w.c.) | 5.0 | 11.0 |
| Inlet max (in. w.c.) | 13.8 | 13.8 |
| Manifold 2nd stage (in. w.c.) | 3.5 | 10.5 |
| Manifold 1st stage (in. w.c.) | 1.7 | 6.0 |

Read twice, consistent. FNR-SVX001A (S9V2 VS) gives the same inlet limits (NG 5.0-13.8, LP 11.0-13.8). Same content as TRN-035 (shared Trane/American Standard document). Value as printed: Inlet NG 5.0-13.8, LP 11.0-13.8 in. w.c.; final manifold NG 3.5 (2nd) / 1.7 (1st), LP 10.5 / 6.0 in. w.c.; igniter heats ~20 s; 4 s ignition trial.

### S9X1/S9X2/S9B1 gas pressures and orifices

Kind specs. Scope: models S9X1*, S9X2*, S9B1*; Trane/American Standard S9X1/S9X2/S9B1 condensing furnaces. Source scope: 18-CE12D1-1D-EN (Sept 2020) covers S9X1, S9X2, S9B1 (Trane and American Standard). Single-stage S9X1/S9B1 listed with same 2nd/1st values as printed.. Status verified. Source P2-TRAN-AMS-003, pp. 24-25 Gas Valve Adjustment / High Altitude Derate.

| Item | NG | LP |
|---|---|---|
| Inlet min (in. w.c.) | 5.0 | 11.0 |
| Inlet max (in. w.c.) | 13.8 | 13.8 |
| Manifold 2nd stage (in. w.c.) | 3.5 | 10 |
| Manifold 1st stage (in. w.c.) | 1.7 | 6 |
| Main orifice drill (sea level) | 45 | 56 |

Read twice; tool inferred NG/LP labels of the manifold columns from order (values match the NG 3.5/1.7 pattern seen in other Trane furnaces). Newer FNR-SVX002A (Feb 2026) supersedes for S9X1/S9X2/S9B1 but its gas section was beyond the readable text. Same content as TRN-045 (shared Trane/American Standard document). Value as printed: Inlet NG 5.0-13.8, LP 11.0-13.8 in. w.c.; manifold NG 3.5 (2nd) / 1.7 (1st), LP 10 / 6 in. w.c.; orifice #45 NG, #56 LP.

