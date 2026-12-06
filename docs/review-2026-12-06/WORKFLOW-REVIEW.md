# Field Checks app: second review, workflow and use on the job

- **Date:** 2026-12-06
- **Repo:** github.com/Abeswastaken/hvac-field-app, HEAD 5e019a1 (read-only clone; nothing pushed, no issues or PRs opened)
- **What this is:** a second, separate pass that looks at how a tech actually uses the app: entering readings, moving between screens, changing entries, what the app could fill or suggest, and how it looks on a roof. It builds on the first review (REVIEW.md, IDs C1-C3, H1-H18, M1-M46, L1-L26, R1-R6, W1-W19) and doesn't repeat it. New findings here are **WF1-WF35**; automation ideas are **A1-A28**.
- **Marks:**
    - **Confirmed:** seen in a test run, an engine probe or a render of the real screens.
    - **Read in code:** follows from the source; not run.
    - **Unverified:** not confirmed; a guess, a field-practice claim or a source I couldn't open.
- **Where the detail is:** six area reports in `work2/` (journeys, entry-editing, automation, visuals, screens, benchmark), 86 screen renders, 8 mockups, and the probe code. Section 11 lists them.

---

## 1. Short version

1. **A choice made in the check doesn't change its targets (WF1).** Flame control, burner type, metering device, fuel and defrost type picked in the check are ignored by 120 targets and conditions until the tech taps a small "Update asset" link. Probe: furnace flame current 0.5 µA with the flame control set in the check gives **no flag**; with it on the asset it is CRITICAL. A 3-line engine fix is prototyped and the engine suite passes. Confirmed.
2. **Fixing a nameplate value mid-check sets a trap (WF2).** The check keeps the old copy, and the button under the field offers to write the old value back over the fix. Confirmed.
3. **Typos and swapped probes become confident faults (WF3).** Swapped gauges give −52 °F superheat with no flag; an L-G reading in an L-L field gives "32.7% voltage imbalance, CRITICAL"; swapped return and supply give an ALERT plus low-capacity causes. Confirmed.
4. **Readings the tech can no longer see still go in the report and the flag counts (WF4).** Switch a fan from PSC to ECM and the report still prints a failed capacitor and belt. Confirmed.
5. **The tag reader pre-ticks wrong values (WF5).** "MIN/MAX VOLTS 187/253" sets maximum voltage to 187 and leaves minimum empty; one tap accepts all 11 proposals. Confirmed on a synthetic tag.
6. **A 12-RTU PM day costs about 756 taps, 1,500 typed characters, 300 swipes and 12 separate pastes (WF9).** A site PM run with "Next unit" and one site report brings that to about 158 taps on a first visit and 65 on a return visit. Read in code; counts estimated.
7. **The check screen is hard to work (WF10, WF11).** The sticky header takes 204 of 800 dp and still hides the flag counts; the title is the sheet name, not "RTU-3"; Troubleshooting is 46 screens long at 360 dp; suction is 11 screens down and "What to check next" 39. Selected chips are 1.2:1 against the page and every normal reading wears a green "ok" chip. Confirmed on desktop renders.
8. **There's no undo, no history, no record of what was sent, no as-found / after-repair and no way to move a check to the right unit (WF6, WF7, WF8).** Read in code.
9. **The sheet order fights the walk (WF13).** An RTU Comprehensive check changes physical phase 35 times down the sheet against 7 needed, and two-circuit units interleave circuit 1 and 2. A "Walk order" view fixes it without touching data. Confirmed by probe; phase mapping is judgement.
10. **Recommended order:** a week of small bug fixes first (section 8, phase 0), then the data-model changes behind the H2 migration plan, then the check screen rebuild with the design tokens in section 6.

---

## 2. What ran, and what didn't

| Ran | Didn't run |
|---|---|
| The real Compose screens rendered on desktop (Compose Multiplatform 1.6.0-beta02, Skia) with Android stubs and seeded data: 86 images at 360x800 and 411x891, plus scroll distances measured from the semantics tree | No phone, emulator or Android SDK: dl.google.com is blocked here. Fonts, insets, keyboard and system bars in the renders are approximations |
| JVM probes against the real engine and the 12 bundled templates (7 probe files); the 13 existing engine tests still pass with the F1/F2 prototype | No TalkBack, real keyboard, WebView print, camera or ML Kit run |
| Contrast ratios computed from the colour values in code and from rendered pixels | Taps, typing and swipes per journey are counted from the code; swipes are estimates from a layout-height model |
| Web research on 15 HVAC field apps and on field UX guidance (sources linked in `work2/benchmark.md` and `work2/automation.md`) | No hands-on use of any other app; their behaviour is from their own pages and manuals |
| Mockups drawn as SVG/PNG and labelled "proposal" | No proposal was built into the app |

Installs (Compose Multiplatform, fonts in a scratch folder) were in the review container only. Nothing was written to the repo.

---

## 3. Findings, ranked

### 3.1 Index

| ID | Finding | Pri | Effort | Confidence | Links |
|---|---|---|---|---|---|
| WF1 | A choice made in the check doesn't drive its targets | P1 | S | Confirmed | C2, M3 |
| WF2 | Stale nameplate prefill, and "Update asset" writes the old value back | P1 | M | Confirmed | C2, H9, M17 |
| WF3 | Impossible readings pass, or produce confident wrong flags | P1 | M | Confirmed | M20, M36, C3 |
| WF4 | Hidden readings still reported and counted as flags | P1 | M | Confirmed | M18, L23 |
| WF5 | Tag reader pre-ticks wrong values | P1 | S | Confirmed (synthetic tag) | M21, H6, R3 |
| WF6 | A check on the wrong unit can't be moved, copied or deleted | P1 | M | Read in code | M11 |
| WF7 | No undo, change history or record of what was sent | P1 | L | Read in code, probe | H2, H4, L7 |
| WF8 | No as-found / after-repair readings | P1 | M-L | Read in code | H8, C2 |
| WF9 | A 12-unit PM day: ~756 taps, 12 pastes, no visit | P1 | M-L | Read in code (estimates) | M41, L23 |
| WF10 | Check screen: 204 dp header, 46 screens long, no unit name | P1 | M | Confirmed (render) | M38, M40, H9 |
| WF11 | Selection and severity hard to see; "ok" chips on every row | P1 | S-M | Confirmed | M43, W12 |
| WF12 | Dark-mode safety text at about 3:1 | P1 | S | Confirmed | M43 |
| WF13 | Sheet order fights the walk; circuits interleave | P2 | M | Confirmed (probe) | M40, M44 |
| WF14 | About 143 config fields retyped every visit; blanks turn flags off | P2 | M | Confirmed (probe) | M17, M41 |
| WF15 | Last visit invisible, old checks open editable, no trends | P2 | M | Read in code | M34, C2 |
| WF16 | Hints panel noise and gaps | P2 | S-M | Confirmed (probe) | H7, M22, M40, L23 |
| WF17 | P-T side trip and small state losses | P2 | S-M | Read in code | L21, H3, H4 |
| WF18 | Report output: global toggles, long lines, SMS cost, print layout | P2 | M | Confirmed | H8, W3 |
| WF19 | Entry controls: Next key, rounding, sign, No/N/A/OL, dates, units | P2 | S-M | Confirmed / Read in code | M15, M44, M36 |
| WF20 | Silent states: saves, OCR, report, completed checks | P2 | S | Read in code | L7, W9 |
| WF21 | Thumb reach and gloves | P2 | S-M | Read in code, measured | L23, W10 |
| WF22 | Theme half-applied; no type scale; auto-picks look manual | P2 | M | Confirmed | M43 |
| WF23 | Site and asset screens | P2 | M | Confirmed (render) | L23, M41 |
| WF24 | Screen readers can't name the inputs | P2 | S | Read in code | |
| WF25 | ⓘ dialog shows engine syntax, not the tech's numbers | P2 | S | Confirmed (render) | |
| WF26 | Split and VFD visits are two or three checks and reports | P2 | M-L | Read in code | R4, REVIEW §6 |
| WF27 | Estimated voltage limits look like tag values | P2 | S | Confirmed (probe) | M2 |
| WF28 | Photos stuck where taken; no captions or gallery import | P3 | S-M | Read in code | R5, W18 |
| WF29 | A file someone sends can't be opened into the app | P3 | S-M | Read in code | M9 |
| WF30 | Day one never asks for the tech's name | P3 | S | Read in code | |
| WF31 | The same physical reading is asked twice | P3 | S | Read in code | |
| WF32 | Fixing the make doesn't bring in the matching add-on | P3 | S | Read in code | L23 |
| WF33 | 2-fan units need a "+" and retyped FLA every check | P3 | S | Read in code | M17 |
| WF34 | Small visual faults: static strip, insets, P-T emphasis | P3 | S | Confirmed (render) / Unverified (insets) | M37 |
| WF35 | No run time or stabilization timer before refrigerant readings | P3 | S | Read in code | |

### 3.2 P1 findings

#### WF1. A choice made in the check doesn't drive its targets
- **Where:** `CheckEngine.kt:110-114` (an `asset:K` reference reads only the asset map); `CheckScreen.kt:270-281` (the 12 sp "Update asset (now X)" text button); `CheckScreen.kt:167-176` (the asset changes only on that tap).
- **Now:**
    - Five asset keys have a check field linked to them: `heat_type`, `metering_device`, `flame_control`, `fuel`, `defrost_type` (plus `motor_fla`). Across 9 templates, 120 targets and show_if conditions read the asset key, not the check's own field.
    - On a first visit the asset is often half filled, so the tech answers the question where it is asked: in the check. The sheet stays on "unknown".
    - Probe results before the fix:

| Case | In the check | On the asset | Result |
|---|---|---|---|
| Furnace flame current 0.5 µA | flame control = Honeywell S8610U | blank | **no flag** (CRITICAL below 1.0 once the asset is set) |
| Furnace O2 8.0% | burner = condensing | blank | no band, info only |
| Furnace O2 6.0% | burner = condensing | atmospheric (unit replaced, asset not edited) | WATCH below 7-9 (the atmospheric band) |
| RTU superheat 35.4 °F | circuit 1 metering = fixed | blank | target SH field hidden; SH info only |

- **Fix:** the check's own linked field wins. In `get("asset:K", inst)`, return the entered value of the linked field first; keep the "Update asset" prompt so the asset catches up. Prototyped in 3 lines (`work2/probes/f1-prototype.diff`); all four cases then give the right band and the 13 engine tests pass. The O2 band values themselves are M3.
- **Effort:** S. **Confidence:** Confirmed (probe before and after, full engine suite).

#### WF2. Stale nameplate prefill, and "Update asset" writes the old value back
- **Where:** `Repo.kt:155-160` (`createCheck` copies each scalar `asset_link` value into the check as if typed); `Repo.kt:171-178` (`openCheck` loads today's asset but never refreshes the copy); `CheckScreen.kt:271-281` (button shown whenever check and asset differ); `CheckScreen.kt:167-177` (button writes the check value to the asset).
- **Now (probe):**
    1. Asset RLA 14, so the check starts with RLA 14. 15 A on L1 shows 107% RLA, WATCH.
    2. The tech sees the tag says 16, fixes the asset (it can't be edited from the check), reopens the check.
    3. The check still uses 14: 107% WATCH, when it would be 94%.
    4. Under the RLA row a button now reads **"Update asset (now 16)"**. Pressing it writes 14 back over the fix.
- Also: a check started before the nameplate is filled ("Save and start check") never gets RLA, FLA or kW, so %RLA, %FLA and expected amps stay blank for the life of the check, with no reason given. The copy prints as a reading. Per-instance values (compressor 2 RLA, fan 2 FLA) are skipped (M17). On the RTU, 11 fields arrive this way.
- **Fix:**
    - Stop copying. Resolve a linked field at read time: entered value, else the check's asset-revision snapshot (C2), shown grey with "from asset r3". The F2 half of the prototype does this in a 6-line fallback; probe: compressor RLA [16, 12] now reaches both compressors (91.3% / 91.7%).
    - When the tech types a different value, replace the single button with two chips: **This check only** (default) and **Also fix the asset**.
    - When the asset changed since the check started and the field wasn't overridden, show one banner: "RTU-7 nameplate changed: Compressor RLA 14 → 16. [Use new values] [Keep]". Same banner for a refrigerant change (today that silently recalculates every SH/SC, C2).
- **Effort:** M. **Confidence:** Confirmed (engine probe; the "differs" test copied from `CheckScreen.kt:273-278`).

#### WF3. Impossible readings pass, or produce confident wrong flags
- **Where:** no plausibility layer in number entry (`FieldInputs.kt:61-65`); the engine's conditions compare a field with a constant only (`CheckEngine.kt:301-304`); templates have no input range keys.
- **Now (probes on an R-410A RTU at 5,000 ft):**

| Slip | What the app shows |
|---|---|
| Gauges swapped: suction 380, liquid 120 psig | SH −52.4 °F, SC −55.6 °F, **no flag** |
| Suction 140 above discharge 120 | SH 7.0, discharge SH 130.4, **no flag** |
| Liquid 3180 (missed decimal) | saturation and SC blank; hint says inputs aren't filled; **no flag** |
| Suction 130 psig at 35 °F | SH −8.9 °F, **no flag** |
| Return 57, supply 75 in cooling (swapped) | split −18 °F, **ALERT**, plus the rule "Split more than 3 F below target" with low-capacity causes |
| Return WB 80 above DB 75 | RH blank, no message |
| 277 / 480 / 478 V in the L-L fields | voltage unflagged; **imbalance 32.7% CRITICAL** |
| Compressor 150 A (meant 15.0), RLA 14 | 1,071% RLA, **WATCH** only, same as 107% |
| Return static +0.40, supply +0.50 | TESP 0.90, same as entering −0.40 (M36) |

- **Why:** a swapped pair that produces a confident ALERT and a list of causes is worse than no flag. In the DOE/NREL field study of a probe-fed app, only 32.7% of tune-up snapshots were free of identifiable user errors (source in `work2/benchmark.md` §1); hand-typed entry on a roof is unlikely to do better (inference).
- **Fix:** a soft "Check this value?" line under the field that never blocks, never changes a value and never counts as a flag, with **It's right** and **Edit**. The acknowledgement is stored and logged. Rules that need no source because they're physics or definitions: suction ≥ discharge or ≥ liquid; suction sat above liquid sat; supply warmer than return in cooling; WB above DB; negative heat rise; manifold above inlet; negative SH or SC; value outside the refrigerant table; RH outside 0-100. Rules that need a team choice or a source: liquid above discharge (gauge tolerance), L-G in an L-L field (√3 check, wye only), positive return static, amps above 3× RLA (or above LRA where entered). This needs a field-to-field operator in the engine.
- **Effort:** M. **Confidence:** Confirmed (probes for every "now" row); rules are proposals.

#### WF4. Hidden readings still reported and counted as flags
- **Where:** `CheckEngine.kt:250-263` (`flags()` ignores show_if and mode); `Report.kt:79-95` (readings loop ignores visibility); `Repo.kt:190-196` (top flags on the asset's check row come from the same `flags()`); `FieldInputs.kt:87` (a second tap clears a chip).
- **Now (probe):** enter supply fan PSC, capacitor 5 µF rated / 3.5 measured, belt drive, belt Fail. Change the type to ECM (correcting a mis-tap) and clear the drive chip. The capacitor and belt rows disappear, but the header still shows 1 ALERT (capacitor −30%) and the report prints the capacitor deviation "(alert)" and "belt condition ... FAIL" on a direct-drive ECM unit. The header counts also include fields hidden by the current mode.
- **Fix:** `isShown(fid, inst)` in the engine; `flags()`, the report and the rules skip values that aren't shown. Keep the values stored so switching back restores them. Keep mode-hidden values in the report, as the spec says, but make the header count say "2 alert (1 in other modes)". When a choice hides filled readings, a snackbar: "Direct drive hides 4 belt readings. They're kept but left out of the report. Undo".
- **Effort:** M. **Confidence:** Confirmed (probe).

#### WF5. Tag reader pre-ticks wrong values
- **Where:** `AssetScreens.kt:249` (every proposal for a blank field starts ticked); `Ocr.kt:30` (a key matches after any non-letter, so "/" counts as a boundary); `Ocr.kt:31, 48` (value taken after the key).
- **Now:** on a test tag (synthetic text), 3 of 11 proposals are wrong and all are ticked:
    - `MIN/MAX VOLTS 187/253`: "MAX VOLTS" matches, so maximum voltage = **187**; "MIN VOLTS" doesn't match "MIN/", so minimum stays empty. Every normal 208 V reading would flag high and low voltage would never flag.
    - The condenser fan's FLA 1.5 is offered as the supply fan FLA (the tag says 5.2).
    - The sea-level manifold pressure is offered as "spec at this altitude".
    - At 360 dp only about 5 of 11 rows fit, so the wrong ones sit below the fold. "Accept checked" takes all of them in one tap. Picture: `work2/screens/A2-ocr-review-annotated--360.png`.
- **Fix:** start every proposal unticked; button "Accept N values", enabled after one tick. In the matcher, parse paired forms first (`MIN/MAX`, `MIN-MAX`, `MIN ... MAX` followed by `a/b`), and don't let a compound label satisfy a single key. When one line yields one number for two fields, show the line's numbers as chips under both rows and tick neither. Never pre-fill at-altitude fields (H6). Add JVM tests for these lines. Tap-to-select (R3) should become the main path.
- **Effort:** S. **Confidence:** Confirmed by render and matcher output. Whether a given maker prints exactly "MIN/MAX VOLTS a/b" is Unverified.

#### WF6. A check on the wrong unit can't be moved, copied or deleted
- **Where:** no move, copy or delete for checks in `Repo.kt` or the check menu (`CheckScreen.kt:123-129`); M11 covered delete.
- **Now:** on a roof of twelve identical RTUs, picking RTU-2 instead of RTU-3 (the tag list sorts as text, L23) means re-entering every reading on the right unit and leaving a wrong check that can't be removed.
- **Fix:**
    - Check menu **Move to another asset...**: same-sheet assets on the site, natural sort, with model and last check date. Confirm: "Move this check (23 readings) from RTU-2 to RTU-3? Nameplate values you didn't edit will come from RTU-3." 3 taps.
    - Section menu **Copy readings to...** another open check of the same sheet.
    - **Delete check** with its photos and files in one transaction, then a 10-second "Check deleted · Undo" (soft delete, purged later).
- **Effort:** M. **Confidence:** Read in code.

#### WF7. No undo, change history or record of what was sent
- **Where:** every edit overwrites `valuesJson` (`Repo.kt:189-197`); `reportSnapshot` is declared at `Db.kt:82` and nothing writes it; Copy, Share and PDF store nothing (`ReportScreen.kt:88-96`); "Mark complete" doesn't lock (L7).
- **Now:**
    - No undo for a chip cleared by a second tap, a removed circuit, an "Update asset" press or an add-on change.
    - A report copied at 10:42, then suction retaken at 10:51: nothing says the pasted report is stale.
    - Adding the Goodman add-on after an igniter reading of 30 Ω turns "no target" into ALERT with no message (probe).
    - If the office questions a report, there's no copy of what was sent.
- **Fix:** an edit log (`check_edit`: key, old, new, time, source, after-copy), keystrokes merged per field on focus loss or Next. Snackbar undo after every destructive single action; "Undo last change (Suction 121 → 118)" in the menu; per-field history in the ⓘ dialog. A `report_sent` record on Copy, Share and PDF (time, channel, preset, text, hash of values), a "sent · changed since" badge, and a banner on the report: "Changed since you copied at 10:42: Suction 118 → 121. [Copy again]". An add-on change shows its effect before applying. All of this needs the H2 migration path and the H4 save flush.
- **Effort:** L. **Priority:** P1 for undo and the sent record; P2 for the history view. **Confidence:** Read in code; the add-on case Confirmed by probe.

#### WF8. No as-found / after-repair readings
- **Where:** one `valuesJson` per check, no phase and no link between checks (`Db.kt:64-85`).
- **Now:** after finding low charge and fixing it, the tech either types the new pressures over the old ones, which erases the evidence and the flags that justified the repair, or starts an unlinked second check with a second report. The no-cooling journey (J3) loses the as-found compressor amps this way.
- **Benchmark:** every comparable tool has this step: measureQuick Test In / Test Out, Fieldpiece Pre Work / Post Work, iManifold test-in/out, Bacharach as-found / as-left (sources in `work2/benchmark.md`).
- **Fix (recommended):** a linked re-test check. "Re-test after repair" in the check menu and in Findings once Repairs has text. It creates a check on the same asset, sheet, add-ons, mode and elevation, copies the context (visit type, complaint, steps, repairs) but no readings, and links the two. Each reading row shows "As found: 98 psig (14:20)", display only. The report prints one line per reading entered in both: "SC −2.6 → 9.1 °F", and "Cleared: SC (watch); still open: ESP (alert)". The alternative, an "after repair" layer inside one check, needs more engine change. Question 3 in section 9 asks which fits Jake's work.
- **Effort:** M-L. **Confidence:** Read in code.

#### WF9. A 12-unit PM day: ~756 taps, 12 pastes, no visit
- **Where:** checks are per asset with no visit or run concept; `MainActivity.kt:86-124`, `SitesScreens.kt:123-174`.
- **Now (counted from code, swipes estimated):**
    - First visit (asset, data tag photo, Operational PM and report on each of 12 RTUs): **756 taps, 1,488 typed characters, ~312 swipes, 84 screen changes, 36 backs, 12 reports totalling about 29,900 characters**.
    - Return visit: **468 taps, 1,080 characters, ~264 swipes, 60 screens, 36 backs, 12 reports**.
    - The site list shows 12 identical rows with no status (WF23), and the nameplate is retyped 12 times on identical units.
- **Fix:** a site PM run (section 4.2): pick units and mode once, "RTU-3 · 3 of 12" in the title, a bottom bar with Prev / Skip / **Next unit**, unit chips with status, a "Resume" card, and one site report at the end. Estimated **~158 taps first visit, 65 return visit, 1 paste**. Needs a `visit` table and `check_record.visitId` after the H2 migration plan.
- **Effort:** M-L. **Confidence:** Read in code; counts are estimates.

#### WF10. Check screen: 204 dp header, 46 screens long, no unit name
- **Where:** sticky header and title `CheckScreen.kt:110-143`; render loop `CheckScreen.kt:144-180`; row layout `CheckScreen.kt:226-284`.
- **Now (desktop renders, RTU-3 Troubleshooting):**
    - The sticky header ends at 204 dp of an 800 dp screen at 360 dp wide; at 360 the flag chips and counts vanish, at 411 the ALERT chip wraps to "aler/t". The title is "Packaged rooftop ..." and "RTU-3" appears nowhere on the screen (H9).
    - The first control is at 384 dp; the first typed reading is 1.4 screens down.
    - A number reading costs 117 dp, 165 dp with a 2-line help text: 4-5 readings per screen, about 2 with the keyboard up.

| Field | Screens down at 360 | at 411 | at 411, font 1.3 |
|---|---|---|---|
| Suction pressure | 11.3 | 9.4 | 11.7 |
| Subcooling | 14.0 | 11.6 | 14.5 |
| Compressor amps L1 | 18.9 | 15.7 | 19.7 |
| Most likely fault | 36.7 | 30.5 | 37.7 |
| What to check next | 38.7 | 32.2 | 39.6 |
| Whole list | 46.1 | 38.0 | 49.1 |

- **Fix:** title = unit tag, subtitle = mode and date, "Saved 14:21". A slim header: a collapsing asset card, tappable "2 alert / 3 watch" chips that jump to the next flag, and a filled/total progress bar. Collapsible section headers with filled/total and flag shapes (R2). Label left, value right on one line for short readings. A "Next checks (n)" button instead of a panel 39 screens down (M40). A bottom bar: Sections, Flags, Report, Done. Mockup: `work2/visuals/a_check_screen_light_proposal.png`.
- **Effort:** M. **Confidence:** Confirmed on desktop renders; the keyboard figure is estimated.

#### WF11. Selection and severity hard to see; "ok" chips on every row
- **Where:** `FieldInputs.kt:84-90` (chips), `CheckScreen.kt:131-135` (mode chips), `ReportScreen.kt:66-75` (report toggles), `MainActivity.kt:77-84` (nav bar); `Common.kt:39-47` leaves `secondaryContainer` at Material's default; `CheckScreen.kt:233`.
- **Now:**
    - A selected chip is #E8DEF8 on a #FEF7FF page: **1.23:1** (1.26:1 measured from the render); 2.00:1 in dark. No check icon. WCAG 1.4.11 asks 3:1 for a state cue. With glare, "Fail" set and "Fail" not set look the same, and the report toggles decide what reaches the customer.
    - Severity is shown by colour only. WATCH chip 1.97:1, ALERT 3.08:1 (first pass, M43).
    - `CheckScreen.kt:233` is meant to hide the OK chip: `SeverityChip(ev.severity?.takeIf { it != Severity.OK } ?: ev.severity, ...)`. The elvis puts OK straight back, so every normal reading wears a green "ok" chip and the real flags don't stand out.
- **Fix:** `secondaryContainer` = navy (#1F4E79, white text, 8.7:1) plus a check icon on selected chips. Severity chips with an icon by shape (diamond, triangle, octagon) and an uppercase word, in the token colours from section 6; alert and critical rows get a tint and a 4 dp leading bar, and the reason prints at 14 sp under the value. Drop the elvis so OK shows nothing. An unverified target gets a "No verified limit" tag and no invented severity. Pass / Fail / N/A as a 56 dp segmented control with 8 dp gaps, no tap-to-clear, and a haptic confirm (benchmark U1-U3, U13). Before and after: `work2/visuals/h_chip_states_current_vs_proposal.png`, including colour-blind simulations.
- **Effort:** S-M. **Confidence:** Confirmed (ratios computed; the `takeIf` no-op read in code).

#### WF12. Dark-mode safety text at about 3:1
- **Where:** `CheckScreen.kt:237` (#C62828 at 12 sp, hard-coded); `FieldInputs.kt:112` (dialog); `Charts.kt:111-112` (P-H result labels).
- **Now:** the live-dead-live and lockout lines are 3.31:1 on the dark page (3.05:1 measured on the card surface), 2.55:1 in the dialog; the P-H chart's NRE and HOC labels are about 2.1:1. Dark mode is what techs use in attics, crawlspaces and at night, and the safety line is the one line that has to be read.
- **Fix:** a theme `safety` colour (#A31212 light, 7.6:1; #FF8A80 dark, 8.2:1) with a warning icon, and the other hard-coded colours moved into the theme (WF22).
- **Effort:** S. **Confidence:** Confirmed.

### 3.3 P2 findings

#### WF13. Sheet order fights the walk; circuits interleave
- **Where:** render loop `CheckScreen.kt:144-180` (section first, then instance: `for (s in visible) { for (inst in insts) ... }`); section order in each template.
- **Now:** each entry field was given the phase in which it's physically taken (arrive, running with panels on, gauges on, running with panel open, locked out, mode tests, close-out). The phase per field is my judgement; field practice varies.

| Sheet | Phase changes down the sheet | Fewest possible | Rows travelled (sheet lengths) |
|---|---|---|---|
| RTU gas/electric, Comprehensive | 35 | 7 | 1,322 (7.3) |
| RTU, 2 circuits + 2 compressors | 43 | 7 | 1,825 (7.9) |
| RTU, Troubleshooting | 31 | 7 | 948 (6.0) |
| RTU, Operational | 10 | 6 | 190 (3.5) |
| Split AC/HP | 30 | 7 | 1,084 (7.0) |
| Walk-in freezer | 29 | 7 | 971 (6.8) |

- The split sheet also moves between indoor and outdoor 9 times, the walk-in between box and condensing unit 6 times; grouped, each needs 1-2.
- On a 2-circuit unit the order is circuit 1 discharge, circuit 2 discharge, circuit 1 suction, circuit 2 suction ... With one gauge set moved circuit to circuit, the tech scrolls the circuit block three times. Picture: `work2/journeys/rtu-operational-layout.png`.
- **Fix:**
    - Render consecutive sections of the same repeat group instance-first: all of circuit 1, then circuit 2, under a "Circuit 1" parent header. Put compressor N and condenser fan N under circuit N when the counts match. Estimated travel through the circuit block drops from about 7,990 dp to 3,280 dp on Operational and from 27,200 to 9,560 dp on Troubleshooting.
    - A **Sheet order | Walk order** toggle (recommended). Add an optional `phase` to each field (defaulted per section). Walk order groups rows under phase headers with a component prefix ("Compressor · Amps L1") and puts nameplate and setting fields in a collapsed "From the tag" group. Values, flags and the report don't change. No migration. Next follows the walk.
    - Small reorders worth doing anyway, ids unchanged: suction and liquid first in the circuit block; running readings before a "Locked out" sub-header in compressor and motor sections; ambient CO first in gas heat; split sheet in an outdoor block and an indoor block. Full table in `work2/entry-editing.md` §2.
- **Effort:** M. **Confidence:** Confirmed (probe replays the real render loop); phase mapping is judgement. Pictures: `work2/entry-editing/walk-order-zigzag.png`, `location-switches.png`.

#### WF14. About 143 config fields retyped every visit; blanks turn flags off
- **Where:** fields that hold a setting, size, rating or type but have no `asset_link` (script count over all 12 templates: RTU gas 18, split 13, walk-in 21, water-cooled chiller 14, AHU 20). Examples: capacitor rating and tolerance, rated ESP, design subcooling, filter size, belt size, economizer set points, chilled water set point.
- **Now (probe):** RTU capacitor measured 40.2 µF against a 45 µF rating (−10.7%). With the tolerance blank: **no flag**. With the label's 6% typed: ALERT. A weak capacitor is flagged only if the tech re-reads the label and retypes the tolerance every visit. Rated ESP behaves the same for TESP %.
- **Fix:** now, a "Same as last time" offer on an allowlist of these fields only: a small `↺ 16x25x2 (14 Jun)` chip, one tap to fill, source stored as "last visit". A per-section "Review carried values" sheet, all unticked by default; no "fill all". Later, move them onto the asset with `asset_link` in the handoff data (per-compressor ones need M17 first). Readings are never on the list (section 5.2).
- **Effort:** M. **Confidence:** Confirmed for the capacitor case; the count is a script heuristic.

#### WF15. Last visit invisible, old checks open editable, no trends
- **Where:** `openCheck` loads only the current check (`Repo.kt:171-180`); past checks open in the same editable screen; `dao.checks(assetId)` already returns them newest first (`Db.kt:129`).
- **Now:** to compare suction with last month the tech backs out, opens the old check, scrolls 6-20 screens, and comes back: per reading. The old check is fully editable, so a stray tap changes history. There's no trend view on the asset.
- **Fix:** under each reading, small grey "Last: 118 psig · 14 Jun", from the newest earlier check of the same asset and sheet, display only, never in the input box, shown once the field has focus or a value so it doesn't anchor the first look. A "Compare" toggle adds the delta. Past checks open read-only with an "Edit" button that asks once. A "Trends" card on the asset with small lines for SH, SC, %RLA, ESP and split. Needs C2 fixed first, so old values evaluate against their own asset revision.
- **Effort:** M. **Confidence:** Read in code.

#### WF16. Hints panel noise and gaps
- **Where:** RTU, RTU heat pump, AHU and CRAC templates (`sp_supply_pct` = supply static ÷ rated ESP; `sp_return_pct` = return static ÷ rated ESP; rules fire above 20%); hints panel `CheckScreen.kt:301-379`; "Most likely fault" help in all 12 templates.
- **Now (probes on two no-cooling cases):**
    - **Duct cards fire on almost every packaged unit.** On these units the two static readings are the whole external static, so the two percentages add up to TESP %. Any unit above 40% of rated static (0.24 in. w.c. on a 0.60 rating) fires at least one card. In both probe cases (ESP 0.58 against 0.60), "Return duct over its budget" and "Supply duct over its budget" were 2 of the 3 cards. The RTU template's own target text says the 20/20 split applies "on residential systems; commercial duct design sets its own split" (`rtu-gas-electric.json:1554`).
    - **Nothing for a compressor not running with a call.** Case: Y1/Y2 present, contactor coil 25.4 VAC, compressor amps 0/0/0, contactor Fail, suction and discharge near equal. Result: the same three airflow and split cards as a low-charge case. Nothing on the contactor, protection or windings. None of the 24 RTU rules reads amps = 0 with a call.
    - The "Most likely fault" help says "The app shows ranked possible causes from the hints next to this field". Nothing shows there.
    - "Possible causes" lists the same cause twice ("Restricted or undersized return" and "Undersized or restricted return"); the pair appears in 6 templates.
- **Fix:** drop or re-base the two duct rules on packaged sheets (the content owner should source which budget applies); mark both computes `report: false`. Add a rule "Compressor not running with a cooling call" pointing at contactor coil and contacts, protection or lockout, overload, windings and megger (content needs a source). Merge the duplicate causes. Either show ranked causes as chips under Most likely fault (L23) or change the help. Show hints as a "Next checks (n)" button (M40).
- **Effort:** S-M. **Confidence:** Confirmed by probe for the output; the rule content is Unverified until sourced.

#### WF17. P-T side trip and small state losses
- **Where:** no route to P-T from a check (`MainActivity.kt:77-85`, `CheckScreen.kt:123-129`); P-T elevation from the setting (`PtScreen.kt:39`); Sites search and P-T inputs in `remember`; the hidden-modes note returns on every open (`CheckScreen.kt:83, 139-143`).
- **Now:** a P-T lookup mid-check is about 8 taps, 3 backs and 8 screen changes. The check reopens at its top, P-T uses the default elevation rather than the site's, system back on the way out can drop the last reading (H4), and the Sites search and typed P-T pressure are cleared on the way.
- **Fix:** a P-T bottom sheet inside the check using the check's refrigerant, elevation and gauge setting: 3 taps, no navigation, nothing written to the check. Store `lastFieldKey` on the check and reopen at that row. `rememberSaveable` for the search and P-T inputs; remember the dismissed note.
- **Effort:** S-M. **Confidence:** Read in code; scroll reset on reopen Unverified on device.

#### WF18. Report output: global toggles, long lines, SMS cost, print layout
- **Where:** `ReportScreen.kt:52-63` (toggles in global prefs), `:93-96` (share without subject), `:103-133` (print HTML), `:129` (PDF job name); `Report.kt`.
- **Now:**
    - Turning Flags off for a customer turns it off for the next internal report. Subjects are typed by hand. Twelve PDFs a day are all "Report RTU-n".
    - The default RTU report is 3,513 characters and 37 lines, longest line 427 characters. The "·" separators force UCS-2 in a text message: **53 SMS segments, against 23 with "-"**.
    - The printed page has no title and no labelled header, and with causes on, 4 lines spill to an unlabelled page 2.
    - The preview wraps at about 32 characters at 360 dp, so it doesn't show what gets pasted.
- **Fix:** Internal / Customer / Custom presets, remembered per site. A **Short** format: one fact per line, flags and Found / Done / Left / Next first (target text for the RTU case is 560 characters, 9 segments, 4 in plain ASCII: `work2/visuals/e_short_report_target.txt`). An "ASCII for text" option. Share subject "PM · Example Center · RTU-7 · 2026-07-14"; PDF job name "2026-07-14 Example Center RTU-7 PM". A print layout with a title, labelled header and page break control. The sent log is in WF7; the site report in section 4.7. Mockup: `work2/visuals/e_report_preview_proposal.png`.
- **Effort:** M. **Confidence:** Confirmed (engine output counted by script; print HTML rendered).

#### WF19. Entry controls
- **Where:** `FieldInputs.kt:50-80` (number input), `CheckScreen.kt:260-262` (yes/no switch), `CheckScreen.kt:293-298` (text input); no `ImeAction`, `FocusRequester` or `imePadding` anywhere in the app.
- **Now:**
    - **No Next key** (M44): every reading costs a focus tap and often a scroll.
    - **Rounding:** a reading redisplays at 2 decimals once the row scrolls off and back. Draft −0.035 shows "−0.04", winding 0.452 Ω shows "0.45", while the report prints the full value. Five fields use 3 decimals. Confirmed by probe.
    - **± flips what's shown, not what's stored:** tapping ± on a redisplayed "−0.04" stores +0.04. Confirmed by probe.
    - **No "No", N/A, OL or "no call":** the yes/no switch stores true or blank, so "O2 did not shift when the blower started" (the pass) looks like "not checked"; 31 yes/no fields. A megger "OL" can't be entered. The calls list has no "None".
    - **Model and serial** use the text keyboard with autocorrect and suggestions; dates are free text (9 date fields).
    - **Units:** R-123 vacuum is read in inHg but must be typed as negative psig, converted by hand.
- **Fix:** decimal keyboard with Next that follows the visible (or walk) order and scrolls the next row into view. Display with each field's own decimals; ± negates the stored value. Yes / No chips. A ⋮ on number fields with N/A, OL and Not taken, stored as tagged values that every compute treats as empty, never 0. "None" in calls. Characters keyboard with autocorrect off for tag, model and serial; sentence case for notes; a date picker with "Today" and "Not known". An inHg / psig toggle on vacuum fields.
- **Effort:** S-M. **Confidence:** Confirmed (probe) for rounding and ±; Read in code for the rest; keyboard behaviour Unverified on Jake's phone.

#### WF20. Silent states
- **Where:** `CheckScreen.kt:83-99`, `AssetScreens.kt:133, 211, 282`, `Photos.kt:54-63`, `ReportScreen.kt:62-91`, `LibraryScreens.kt:144`, `Charts.kt:230-234`.
- **Now:** autosave is invisible. OCR that finds no text, or fails, ends with nothing after "Reading tag...". Asset screens are blank while loading. Copy works on empty text and still says "Report copied". A completed check looks the same as an open one (L7). Settings and the psych chart ignore bad input without a word.
- **Fix:** "Saved 14:21" in the check subtitle; "No text found. Try closer, or tap the values on the photo" after OCR; loading indicators; Copy disabled until text exists; a "Completed" banner and read-only look; inline errors.
- **Effort:** S. **Confidence:** Read in code.

#### WF21. Thumb reach and gloves
- **Where:** Report icon and Mark complete in the top bar and overflow (`CheckScreen.kt:117-129`); chips 6 dp apart (`FieldInputs.kt:85, 95`); ⓘ 36 dp wide (`FieldInputs.kt:180`); source links about 22-28 dp tall; − next to + on the circuit header (`CheckScreen.kt:160-161`); second tap clears a chip (`FieldInputs.kt:87`).
- **Now:** the end-of-visit actions sit in the top-right corner, the hardest reach for a right thumb. A gloved double-tap on Fail sets then clears it. "Remove circuit" sits directly beside "add circuit".
- **Fix:** a bottom bar (Sections, Flags, Report, Done). Touch targets at least 48 dp with 8 dp gaps; a "Large targets" setting for gloves at 56 dp and 12 dp. Replace tap-to-clear with a trailing × or long-press Clear plus Undo. Move − into the circuit header's menu. A tip in Help: on Samsung phones, Settings > Display > Touch sensitivity helps with gloves (Samsung's own page).
- **Effort:** S-M. **Confidence:** Read in code; spacing from code; glove behaviour Unverified.

#### WF22. Theme half-applied; no type scale; auto-picks look manual
- **Where:** `Common.kt:39-47` sets a few colours and leaves the rest at Material's default lavender; hard-coded colours at `Common.kt:49-55, 63, 74`, `CheckScreen.kt:234, 237`, `FieldInputs.kt:112, 132`, `Charts.kt`, `StaticPressure.kt:44-45`; 0 uses of `typography` and 124 `fontSize` literals (76 at 12 sp or below).
- **Now:** navy mixed with lavender. The "inferred / not entered" labels use `secondary` #B8860B as text: 3.09:1 on the page, 2.5-2.7:1 on cards and dialogs, the faintest text in the app for the most important caveat. A choice the app filled from readings (the pattern rows that drive ranked causes) looks the same as one the tech picked; the only cue is a 12 sp grey hint.
- **Fix:** the full token set in section 6 (light, dark and a Sunlight theme) and a type scale with nothing under 12 sp and reading values at 20 sp semibold with tabular figures. Auto-picked chips get a dashed outline and an "A" mark until confirmed. Default to light with a manual theme choice; keep the screen on during a check (setting, default on).
- **Effort:** M. **Confidence:** Confirmed (ratios computed, renders).

#### WF23. Site and asset screens
- **Where:** `SitesScreens.kt:124-188` (asset rows), `AssetScreens.kt` (nameplate card, asset form).
- **Now (renders at 360x800):**
    - The site list shows **4 units per screen**: each row repeats the full sheet name and wraps to two lines. A half-done check reads the same as a finished one, with no flag count. RTU-10 to 12 sort before RTU-2.
    - On the asset screen the nameplate card fills the first screen; labels wrap to three lines and are cut at 28 characters ("Rated / design external stat"). Photos, New check and history are a full screen down.
    - In the asset form 14 of 26 RTU labels are over 40 characters and float across the field border. "Metering device, one per circuit, comma separated" is a single-choice dropdown, so a 2-circuit unit can hold only one. Save is at the bottom of a 3,300 dp form (M41).
- **Fix:** 72 dp site rows (8 units per screen) with tag, model and a status chip: "Open · 3 alerts", "Done 11-18" or "No checks"; natural sort; site card collapsed to one line. Asset screen: 4 identity lines and a "Nameplate (22) ▾" toggle, labels above values with `short_label`, "New check" as an extended button. Asset form: short labels with the explanation as supporting text, one dropdown per circuit, Save pinned at the bottom. Mockups: `work2/visuals/c_site_roof_12rtu_proposal.png`, `d_asset_two_components_proposal.png`.
- **Effort:** M. **Confidence:** Confirmed (renders).

#### WF24. Screen readers can't name the inputs
- **Where:** number and text inputs without a semantic label; photo tiles `Photos.kt:105, 116`.
- **Now:** a number field is announced as "Edit box, 474" with no field name. Headings can't be jumped between, and chip groups aren't announced as a single choice. This also matters for voice control.
- **Fix:** `semantics { contentDescription = label }` or a real `label` on each input, `heading()` on section headers, `selectableGroup()` and `Role.RadioButton` on choice chips.
- **Effort:** S. **Confidence:** Read in code; not run with TalkBack.

#### WF25. ⓘ dialog shows engine syntax, not the tech's numbers
- **Where:** `FieldInputs.kt:114, 130, 135-136`.
- **Now:** superheat's dialog opens with "Calculated: superheat(cs_psig, cs_temp, asset:refrigerant, setting:site_elevation_ft)". The voltage imbalance dialog shows "Limits used: - to 2 %" but not the 2.9% reading or the word ALERT. Source links are about 22 dp tall. Pictures: `work2/screens/16-check-info-dialog--360.png`, `16b-check-flag-info--360.png`.
- **Fix:** "Your reading: 2.9% · ALERT" first; "From: Suction 98 psig · Suction line 68 °F · R-410A · 5,000 ft", with "(empty)" for a missing input; limits as "up to 2%" or "187 to 253 V"; source ids as 48 dp chips; the raw formula behind the dev panel (R1).
- **Effort:** S. **Confidence:** Confirmed (render).

#### WF26. Split and VFD visits are two or three checks and reports
- **Where:** one asset per check; REVIEW.md §6 proposed a system asset with components.
- **Now:** a split system visit is two assets, two checks and two reports; shared inputs (job, static, findings, steps) are entered twice, 13 in Operational to 36 in Troubleshooting or Comprehensive. Switching between units reopens each check at its top.
- **Fix:** on the §6 system asset, tabs "Outdoor | Indoor | VFD" under the mode chips; shared sections entered once; one report.
- **Effort:** M-L. **Confidence:** Read in code.

#### WF27. Estimated voltage limits look like tag values
- **Where:** `AssetScreens.kt:195-197` stores a "pre-filled" marker and shows a note on the asset form only.
- **Now (probe):** min/max filled as ±10% of rated (414/506); a 410 V reading gives **ALERT BELOW 414**. The check and the report show the band with no hint that it's an estimate, so a customer reading "ALERT" assumes the tag said 414.
- **Fix:** label the band "est. ±10% of rated" in the field hint and the report's flag line; offer "Use tag values". M2 covers the parsing bug.
- **Effort:** S. **Confidence:** Confirmed (probe).

### 3.4 P3 findings

- **WF28. Photos stuck where taken; no captions or gallery import.** A photo taken in a check stays in the check; asset-form photos are all called "Data tag"; the viewer shows a tag about 270 dp wide (text about 7 dp tall); delete sits beside Close with no confirm; photos can only come from the in-app camera. Fix: type chips at capture (Data tag, Indoor tag, Outdoor tag, Compressor, Unit, Other) shown as captions; long-press "Move to..."; the asset's tag photos as a thumbnail row inside the check; full-screen zoom (R5); gallery import through the system photo picker (no permission needed). S-M. Read in code, render.
- **WF29. A file someone sends can't be opened into the app.** No `ACTION_VIEW` or `ACTION_SEND` intent filter, so a sheet or refrigerant file from email has to be saved outside the app and imported through Library: about 14-15 taps. Fix: open-with for JSON and zip, an import preview listing "new" or "replaces vN, used by 3 assets" (M9), then "Use on..." for a refrigerant. About 3-4 taps. S-M. Read in code.
- **WF30. Day one never asks for the tech's name.** The name goes on every report, but nothing prompts it. Fix: a first-run card on the empty Sites screen with "Your name for reports" and "Default elevation". S. Read in code.
- **WF31. The same physical reading is asked twice.** Walk-in: space temperature and set point at the top, then box set point and box temperature again further down. Atmospheric RTU: one analyzer draft reading has to be typed in Pa and again in in. w.c., or one target never evaluates. Fix: hide or relabel the walk-in job fields (needs Jake's word on which he means); one draft field with a unit toggle; a "Same as outdoor (88 °F)?" offer on condenser entering air, never auto-filled. S. Read in code.
- **WF32. Fixing the make doesn't bring in the matching add-on.** Correct the make on the asset and the open check never learns the manufacturer add-on now applies. Fix: run the overlay status check on open and after asset edits, with a "Carrier add-on now matches this unit. [Add]" card (also covers L23's never-offered add-ons). S. Read in code.
- **WF33. 2-fan units need a "+" and retyped FLA every check.** There's no condenser fan count on the asset, and per-instance prefill is skipped (M17). Fix: a `cond_fan_count` asset field and M17's per-instance prefill. S. Read in code.
- **WF34. Small visual faults.** Static pressure strip labels break mid-word at 10 sp (`StaticPressure.kt`); a probable double bottom inset, and the Sites FAB covers the last row (Unverified on device); the P-T answer is not the largest thing on the P-T screen. S. Confirmed (render) except the inset.
- **WF35. No run time or stabilization timer before refrigerant readings.** Neither the tech nor the report knows whether the unit had settled. Fix: a "Cooling 7:40 / 20 min TXV" timer chip started from the check, with times only from references already in the data (B1, B3), and a run-time line in the report. S. Read in code.

---

## 4. Proposed flows

### 4.1 Today against proposed

Counted from the code with the proposals below in place; swipes are estimates; a phone of 412 x 915 dp is assumed. Detail per step in `work2/journeys.md` §4-5.

| Journey | Today: taps / typed / swipes / screens / backs | Proposed | Biggest risk today |
|---|---|---|---|
| First launch to first report, 1 RTU | 71 / 173 / ~27 / 12 / 4 | ~31 / ~173 / ~4 / 9 / 0-3 | No prompt for the tech name; form lost on rotation (H3) |
| PM day, 12 RTUs, first visit | 756 / 1,488 / ~312 / 84 / 36; 12 reports, ~29,900 chars | ~158 / ~1,110 / ~41 / ~40 / 0; 1 site report | Nameplate retyped 12 times; 12 pastes |
| PM day, 12 RTUs, return visit | 468 / 1,080 / ~264 / 60 / 36; 12 reports | 65 / 1,080 / ~24 / ~15 / 0; 1 report | Wrong unit picked from a list sorted as text |
| Service call, no cooling, known site | 45 / 189 / ~25 / 5 / 3 | ~28 / ~167 / ~6 / 4 / 0-3 | Hints silent on a dead compressor; after-repair readings overwrite the evidence |
| Compare a reading with last visit | 2 taps + 2 backs + 6-20 swipes, per reading | 0 (shown inline) | Old check opens editable |
| Correct a mistake (8 cases) | 3 taps (rename) up to full re-entry (wrong unit) | 2-4 taps each | No move, copy or delete; stale-prefill revert |
| Split system or VFD visit | 2 assets, 2 checks, 2 reports | 1 check, 1 report | Each unit reopens at the top |
| Import a file someone sent | ~14-15 taps, plus saving it outside the app | ~3-4 | No "Open with" |
| P-T lookup mid-check | ~7-9 / 3-7 / ~4-22 / 8 / 3 | 3 / 3 / 0 / 0 / 0 | Check reopens at its top; P-T uses the default elevation |
| Report: copy, share, PDF | Copy 2; Share 3 + typed subject; PDF ~6 | Copy 2; Share 2 with subject; PDF named | Nothing records what was sent |

Typed characters stay about the same: readings still have to be typed. The proposed figures add one Next key press per reading (336 on the 12-unit day), which replaces a focus tap and a scroll.

### 4.2 Site PM run (WF9)
- **Start:** "PM run" on the Site screen opens a sheet: units with checkboxes in natural sort, "Select all", the mode (default Operational), "Start run (12)". 3 taps.
- **In the run:**
    - Title "RTU-3 · 3 of 12". A bottom bar with Prev, Skip (with a reason) and a primary **Next unit**, which saves, creates the next unit's check and opens it.
    - A thin row of unit chips with status dots (not started, in progress, done, flagged) to jump around.
    - Visit type is set to "Preventive maintenance", labelled "from PM run", one tap to change. Observations such as status on arrival stay a tap.
- **First visit:** unit 1's asset as today. Units 2-12 through "Save and add another" (M41) with the nameplate copied from the previous unit, shown as "Copied from RTU-1. Check against the tag" with one "Matches this unit's tag" checkbox. Serial, tag and photos are never copied.
- **Resume:** the Sites screen shows "PM run: Example Center, 7 of 12 · Resume".
- **Finish:** "Finish run" opens the site report (4.7).
- **Data:** `visit(id, siteId, kind, mode, startedAt, finishedAt, assetOrder, currentIndex)` and a nullable `check_record.visitId`, after the H2 migration plan.
- Mockup: `work2/visuals/c_site_roof_12rtu_proposal.png`.

### 4.3 Home: Continue and recent units (WF17)
- A "Continue" card at the top of Sites: "RTU-7 · Troubleshooting · started 10:42 · 23 readings". It opens the check **at the row last edited** (`check_record.lastFieldKey`).
- A row of "Recent units" chips below it.
- No-cooling call on a known unit: 3 taps to a new check (recent chip, New check, mode) instead of 5 taps, 4 characters and 2 swipes.

### 4.4 Check screen (WF10, WF11, WF13, WF19, WF21)
- **Top:** title is the unit tag; subtitle mode and date; "Saved 14:21". A collapsing asset card (tag thumbnail, model, serial, refrigerant, volts, elevation, Edit). Flag chips "2 alert / 3 watch" that jump to the next flag; a filled/total progress bar.
- **Body:**
    - Collapsible section headers with filled/total and flag shapes (R2).
    - Circuit-first order: all of circuit 1, then circuit 2.
    - A "Sheet order | Walk order" toggle.
    - Label left, value right on one line for short readings; unit inside the field.
    - A flagged row gets a tint, a leading bar, a shaped severity chip and the reason at 14 sp. No chip for OK.
    - Computed values in a filled box with "calculated"; values from the asset in grey with "from asset r3"; last visit in small grey text under the field, never in it.
- **Keyboard:** decimal keypad with Next; Next follows the visible or walk order and scrolls the next row into view.
- **Bottom bar:** Sections, Flags (with count), Report, Done. "Next checks (4)" sits just above it.
- Mockups: `work2/visuals/a_check_screen_light_proposal.png` (light), `f_check_screen_sunlight_proposal.png`, `g_check_screen_dark_proposal.png`; reading row states in `b_reading_row_states_proposal.png`.

### 4.5 As found and after repair (WF8)
- "Re-test after repair" in the check menu and in Findings once Repairs has text.
- Creates a linked check on the same asset, sheet, add-ons, mode and elevation. Copies visit type, complaint, steps and repairs; copies no readings.
- Each reading row shows "As found: 98 psig (14:20)", display only.
- Report: "SC −2.6 → 9.1 °F"; "Cleared: SC (watch); still open: ESP (alert)". The asset shows the pair as one row.
- Data: `phase` (single, as_found, as_left) and `pairedCheckId` on the check, after H2.

### 4.6 Editing model (WF2, WF4, WF6, WF7)
- **Every change is logged:** key, old value, new value, time, source (typed, chip, clear, hide, prefill, carry, OCR, add-on, mode, asset update, undo), and whether it came after a report copy. Keystrokes in one field merge into one entry.
- **Undo:** a snackbar after any destructive single action ("Removed Circuit 2 (8 readings). Undo"); "Undo last change" in the menu; per-field history in the ⓘ dialog.
- **Hidden readings:** kept, left out of the report and flags, with "Hidden readings (4) · Show · Clear" at the bottom of the section.
- **Nameplate:** read at view time from the check's asset revision; "This check only / Also fix the asset" when the tech types something else; a banner when the asset changed.
- **Move, copy, delete** as in WF6, with a 10-second undo on delete.
- **After a report was copied:** "Changed since you copied at 10:42: Suction 118 → 121. [Copy again]".
- **After Mark complete:** editing still allowed, with "Edited after completion" and log entries.

### 4.7 Reports (WF7, WF18)
- **Presets:** Internal | Customer | Custom, each with its own toggles, remembered per site.
- **Short format:** for the RTU test case, 560 characters:

```
RTU-3 · Troubleshooting · Dec 6, 2026 14:20
Site: Example Plaza, 123 Main St, Loveland CO
Unit: Carrier 48FCEM12 · s/n 1234X56789 · R-410A
Tech: Tech Name

Flags (5)
- External static 0.80 in. w.c., design 0.60: ALERT
- Split 6.0 F below target (14.0 vs 20.0 F): ALERT
- TESP 133% of rated: WATCH
- Subcooling -2.6 F, design 10 F: WATCH
- Condenser split 8.4 F: WATCH

Fault and repair
Found: Low charge, leaking liquid line access valve core
Done: Replaced valve core, added 2 lb R-410A
Left: Running, normal
Next: Recheck charge at next PM (follow-up needed)
```

- That's a target layout written for the test case (`work2/visuals/e_short_report_target.txt`), not engine output. As written it is 9 SMS segments; with "-" in place of "·" it fits in 4.
- **Site report** for a PM day, about 150 characters a unit (roughly 2,000 for 12, estimate):

```
<Tech> · <date> · PM (Operational) · <Site>, <address>
12 units checked. Needs attention: <tag> (<reason>), <tag> (<reason>).

- <tag> <make model>: <left status>; <flags in plain words>; <repairs>
  (one line per unit; a second line only for a unit with flags or repairs)

Recommendations
- <tag>: <recommendation>
```

- **Customer preset:** flags in plain words ("Air pressure in the ducts is above the unit's rating: 0.80 in. w.c., rated 0.60"); no readings unless asked; no "practice/secondary" wording.
- **Sent log:** each Copy, Share and PDF stores the text, preset, channel and a hash of the values; "Sent Jul 14 10:42 (copy) · View"; a "sent · changed since" badge on the check row.
- Mockup: `work2/visuals/e_report_preview_proposal.png`.

---

## 5. Automation

### 5.1 The rule
**Nothing fills a reading.** Anything the app suggests stays visibly a suggestion until the tech taps to accept it. Once accepted, the value carries its source (asset revision, last visit, import, voice, OCR or estimate), and the report can print that source.

### 5.2 What may carry from visit to visit

| Carry (as an offer or an asset value) | Never carry |
|---|---|
| Nameplate: model, serial, refrigerant, RLA, FLA, kW, rated volts, capacitor ratings and tolerance | Any pressure, temperature, amp, volt, static, CO/O2, µA, megger or approach reading |
| Filter size, type and quantity; belt size; sheave notes | Pass/fail results |
| Set points: space, economizer high limit and minimum position, chilled water, HPC setting, defrost settings | Filter condition, belt condition, "replaced" answers |
| Design values: design SC, rated ESP, rated capacity, charge | Findings, repairs, parts |
| Metering device, burner type, flame control, fuel, defrost type (better as asset values, WF1) | Status and alarms on arrival |
| Site elevation, tech name, date and time (already automatic) | Photos |

### 5.3 Ranked ideas (A1-A28)

Effort S/M/L; priority P1-P3. Detail, savings and guards per idea in `work2/automation.md` §1.

| # | Idea | Effort | Pri |
|---|---|---|---|
| A1 | WF1/WF2 fix: the check's own choice drives targets; linked fields read the asset (prototyped) | S | P1 |
| A2 | Ask Jake for one sample export from each tool app he owns | none | P1 |
| A3 | Last-visit value under each reading, shown and never filled (WF15) | S-M | P1 |
| A4 | "Est." label on estimated voltage limits (WF27) | S | P2 |
| A5 | Date picker with a "Today" chip (9 date fields) | S | P2 |
| A6 | "Resume open check" card and recent units (4.3) | S | P2 |
| A7 | Stabilization timer chip (WF35) | S | P2 |
| A8 | Findings draft from flags and fails, inserted only on tap, labelled "Draft from flags" | S | P2 |
| A9 | "Add as step" on a next-check suggestion | S | P3 |
| A10 | "Same as last time" on allowlisted config fields (WF14) | M | P1 |
| A11 | Source stored per value (typed, asset rN, last visit, estimate, import, voice, OCR); the guard for A1, A3, A10, A19, A25, A26 | M | P1 |
| A12 | Move config fields onto the asset in the handoff data | M | P2 |
| A13 | Compare-to-last-visit card and a history line in the ⓘ dialog | M | P2 |
| A14 | Follow-ups list with an optional local reminder, only on the tech's tap | M | P2 |
| A15 | PM interval per asset with "due by the interval you set" badges | M | P2 |
| A16 | Site PM run (4.2) | M | P2 |
| A17 | Phone barometer for measured station pressure: matters for R-123 (up to about 2 °F saturation error per ±0.3 psi weather swing), about 0.1-0.5 °F elsewhere | M | P2 (R-123) / P3 |
| A18 | Scheduled backup, after H1 | S | P2 |
| A19 | Barcode/QR scan for serial and model, decoded text shown before accepting | S-M | P3 |
| A20 | Copy nameplate from an exact same-model asset; never serial, tag or photos | S | P3 |
| A21 | Phrase bank from the tech's own past steps, repairs and parts | S-M | P3 |
| A22 | Today screen: units done, flags, follow-ups, copy | S-M | P3 |
| A23 | GPS: suggest site elevation and put the nearby site first (opt-in, rounded, confirmed) | M | P3 |
| A24 | "My usual PM" presets (mode, add-ons, sections), never holding readings | M | P3 |
| A25 | Import from tool apps through the Android share sheet: column mapping, unit check, tick-to-accept preview | L | P2 once samples exist |
| A26 | Voice entry with a confirm card; never auto-accepted | L | P3 |
| A27 | OCR of a digital gauge screen, one field at a time; accuracy Unverified | L | P3 |
| A28 | Target superheat table for fixed orifice so a target can be suggested; data task, Unverified until sourced | M | P3 |

### 5.4 Tool apps
- No maker publishes a public SDK or Bluetooth protocol for its HVAC app that I could find. Fieldpiece Job Link, testo Smart, Yellow Jacket, Fluke Connect, UEi HUB, myNAVAC and Bacharach all export a file (PDF, CSV, XLS or XML) through the phone's share sheet, per their own pages (table with links in `work2/automation.md` §5).
- **Realistic path (A25):** register Field Checks as a share target; pick the open check; map columns once per source app; check units (psig vs psia, °F vs °C, in. w.c. vs Pa); preview with each value ticked; stamp "import: file, time"; attach PDFs as documents, not parsed. Take the latest row per channel or one the tech picks; never average a logged session silently.
- **Blocker:** column names aren't documented publicly, so the mapper needs one real export from each tool Jake owns (A2).
- Direct Bluetooth would mean reverse-engineering undocumented protocols. Not recommended.

---

## 6. Visual design

### 6.1 Tokens (proposal)

Ratios against the role's own background. Full table and a pasteable `FieldColors` / `ThemeMode` block for `Common.kt` in `work2/visuals.md` §9 (not compiled: no Android SDK here).

| Role | Light | Dark | Sunlight |
|---|---|---|---|
| Page / surface | #F8FAFC | #0F1215 | #FFFFFF |
| Text | #111417 (17.7) | #E4E8EC (15.3) | #000000 (21) |
| Secondary text | #3F4851 (8.9) | #B5BEC7 (10.0) | #1F1F1F (16.4) |
| Primary | #1F4E79 (8.3) | #9CC3E6 (10.2) | #00315F |
| Selected chip, segment, nav indicator | #1F4E79, white text (8.7) | #9CC3E6, dark text (8.4) | #000000, white text |
| OK | #1B6E2A (6.3) | #7BC67E (8.3) | #0B5D1E (8.1) |
| Watch | #FFC940, dark text (12.0), #8A6400 edge | #FFC940 (12.0) | #FFD000 (14.3), black edge |
| Alert | #B23C00 (5.9) | #FF9E66 (9.5) | #9E3100 (7.3) |
| Critical | #A31212 (7.9) | #FF7A7A (8.0) | #8B0000 (10.0) |
| Safety text | #A31212 (7.6) | #FF8A80 (8.2) | #8B0000 |
| Unverified / inferred text | #6B4E00 (7.4) | #E0C27A (10.9) | #4A3500 |
| Last visit / hints | #55606B (6.1) | #9AA5B0 (7.5) | #333333 |

- **Type:** titleLarge 22/28, titleMedium 16/22 (section headers), bodyLarge 16/22 (labels), bodyMedium 14/20 (help and reasons), labelMedium 13/18 bold (chip words), reading values 20/26 semibold with tabular figures. Nothing below 12 sp. Sunlight adds 2 sp to every style.
- **Spacing:** 4, 8, 12, 16, 24, 32 dp. **Shape:** 4, 8, 12, 16 dp.
- **Touch:** 48 dp minimum with 8 dp gaps; bottom bar 56 dp; a gloves setting at 56 dp with 12 dp gaps.
- **Theme choice:** Light (default), Dark, Sunlight, or follow the system. Light by default follows NN/g's finding that light mode performs better for most people with normal vision, and the field-tech heuristic of high contrast outdoors (sources in `work2/benchmark.md` §3, U7-U8).

### 6.2 Mockups (all labelled "proposal", 360 x 800 dp)

| File in `work2/visuals/` | Shows |
|---|---|
| `a_check_screen_light_proposal.png` | Check screen as in 4.4 |
| `b_reading_row_states_proposal.png` | 10 reading-row states: normal, focused, flagged, computed, unverified target, last-visit ghost, change since last visit, nameplate mismatch, pass/fail segmented with a Fail note, auto-filled awaiting confirm |
| `c_site_roof_12rtu_proposal.png` | Site with 12 RTUs and a PM run card |
| `d_asset_two_components_proposal.png` | Split system with indoor and outdoor components (REVIEW §6) |
| `e_report_preview_proposal.png` | Report presets, preview with structure, character count, bottom actions |
| `f_check_screen_sunlight_proposal.png` | Mockup a in the Sunlight theme |
| `g_check_screen_dark_proposal.png` | Mockup a in the dark theme |
| `h_chip_states_current_vs_proposal.png` | Current and proposed chips with ratios and colour-blind simulations |

---

## 7. What established apps do (benchmark)

15 apps studied from their own pages, manuals and store listings: measureQuick, Fieldpiece Job Link, testo Smart, iManifold, Yellow Jacket ManTooth, NAVAC, Sauermann, UEi, Fluke Connect, Bacharach and several job-management apps. Detail and sources in `work2/benchmark.md`.

- **Adopt now:**
    - Entry checks for swapped and impossible readings (WF3).
    - As found / as left with a delta line in the report (WF8).
    - A visit with progress, "Next unit" and one report (WF9).
    - A glove-proof pass/fail control: 56 dp, 8 dp gaps, no tap-to-clear, haptic confirm (WF11, WF21).
    - Keep the screen on during checks, a Resume card, a light high-contrast default (WF17, WF22).
    - Gallery import and caption chips for photos (WF28).
    - Carry-forward offers for filter and belt sizes (WF14).
- **Adopt later:**
    - Last-visit values and a Trends card, after C2 (WF15).
    - Computed target superheat and CO air-free / CO2 cross-checks, after the accuracy decisions below.
    - Run-time field (WF35); photo markup; barcode/QR to open a unit; barometer or GPS elevation; a minimal PDF layout.
- **Skip:**
    - Bluetooth probe integration: proprietary links and the top review complaint across these apps.
    - Signatures and customer copies: his employer's system does customer paperwork.
    - Cloud sync and remote look-in: no server by design; backup (H1) covers data safety.
    - A score or grade: it hides readings and implies certainty.
    - Time-series logging: needs live instruments.
    - A step-by-step wizard replacing the sheet: reviews call guided tools "too complicated"; extend "what to check next" instead.
- **Already better than most, keep:**
    - Works fully offline with no account, server or Bluetooth.
    - Targets are never fed a silent default (Fieldpiece's computed target superheat defaults indoor wet bulb to 60 °F).
    - Saturation at site elevation and at sea level side by side.
    - A plain-text report built for pasting.
    - Check-to-asset write-back as a visible action.
    - Each check stores its sheet and add-ons at creation.
    - No score.
- **Questions for the accuracy work, not decided here** (detail in `work2/benchmark.md` §4):
    - Q1. Pressure reference at altitude: does an absolute-sensor manifold display psig against local pressure, and should the phone barometer or GPS be offered?
    - Q2. Fixed-orifice target superheat: compute it, and from which source? Never from a default wet bulb.
    - Q3. TXV subcooling with no design value: keep "enter design subcooling" or offer a labelled generic value?
    - Q4. Which saturation to show for zeotropic blends on the condenser split and P-T screen?
    - Q5. Condenser split band: one 10-30 °F band, or by efficiency or maker?
    - Q6. CO air-free and CO2: compute or cross-check from O2? Which CO2max? Analyzer accuracy at 5,000 ft?
    - Q7. Plausibility thresholds for commercial RTUs need their own source; the DOE/NREL filters were built for residential systems.

---

## 8. Suggested build order

- **Phase 0: small fixes, no data-model change (about a week of S items)**
    - WF1 engine fix (3 lines, prototyped).
    - Drop the elvis at `CheckScreen.kt:233` so OK chips go (WF11).
    - Tag reader: start unticked, paired MIN/MAX parsing, tests (WF5).
    - `secondaryContainer` navy and a check icon on selected chips (WF11).
    - Theme safety colour with an icon (WF12).
    - Title = unit tag; slimmer header (WF10, H9).
    - Engine `isShown()` so hidden readings leave the report and flags (WF4).
    - Display with each field's decimals; ± negates the stored value (WF19).
    - Decimal keyboard with Next (WF19, M44).
    - "Est." label on estimated voltage limits (WF27).
    - Duct-budget rules `report: false`, merged duplicate causes, corrected Most likely fault help (WF16).
    - `rememberSaveable` for search and P-T; remember the dismissed note (WF17).
    - Saved time, OCR no-text message, Copy disabled when empty (WF20).
    - Share subject and dated PDF name (WF18).
- **Phase 1: data model, after the H2 migration plan**
    - Asset-revision snapshot per check, read at view time (WF2 with C2).
    - Edit log and undo (WF7).
    - `report_sent` (WF7, WF18).
    - `visit` and `check_record.visitId` (WF9).
    - Re-test pair: `phase`, `pairedCheckId` (WF8).
    - `lastFieldKey` (WF17).
    - Soft delete and move (WF6).
    - Tagged N/A, OL and Not taken values (WF19).
    - Engine field-to-field operator and plausibility acknowledgements (WF3).
    - Source per value (A11).
- **Phase 2: screens, rebuilt on the tokens**
    - Tokens, type scale, theme choice (WF22).
    - Check screen layout and bottom bar (WF10, WF21).
    - Circuit-first order and Walk order (WF13).
    - Site list status and asset screen (WF23).
    - Last-visit values (WF15).
    - Report presets, Short format, site report (WF18).
    - ⓘ dialog in plain numbers (WF25); screen-reader labels (WF24); P-T sheet in the check (WF17).
    - Screenshot tests in CI so layout regressions show up (setup in `work2/screens.md` §7: Roborazzi 1.38.0 and Robolectric 4.14.1).
- **Phase 3: automation extras**
    - Same as last time (WF14); findings draft (A8); timer (WF35); date picker (A5); photos (WF28); open-with (WF29); first-run card (WF30).
    - Tool import once sample files exist (A25); barometer for R-123 (A17); voice and gauge OCR last (A26, A27).

---

## 9. Questions for Jake

1. Which app or system do you paste the report into, and into which field? Is there a character limit, and does it keep line breaks and "- " bullets?
2. On a PM day, does your company want one entry per site or one per unit?
3. On service calls, do you need as-found and after-repair readings in the report? Would a linked re-test check suit you, or one check with an "after repair" layer?
4. Do you gauge both circuits at once, or move one manifold circuit to circuit? (This sets how much WF13 costs you.)
5. Which tool apps do you use? Could you send one real export file from each (A25)?
6. Do PDFs get attached to work orders or emailed to customers? Is there a naming rule?
7. Does the report need a work order or PO number, your tech number, or the unit's roof location?
8. Do you ever need to prove what you sent (warranty, a dispute)? How far back?
9. When you fix a nameplate mid-check, should old checks keep the old nameplate (C2)? This review assumes yes.
10. On walk-ins, are "space temperature" and "set point" at the top of the sheet the room around the box, or the box itself (WF31)?

---

## 10. Corrections to the first review

- **M43:** the line numbers were wrong. REVIEW.md cited `Common.kt:163-201`; the file has 127 lines. The severity colours are at `Common.kt:49-55` and the theme at `Common.kt:39-47`. The finding itself stands, and is wider than stated (WF11, WF12, WF22). REVIEW.md and the first doc now carry a correction note.
- **M38:** worse than estimated. Not only at 360-393 dp: at 411 the ALERT chip wraps to "aler/t" and both counts are invisible; the header is 204 dp at 360 (WF10).
- **M40:** now measured: Troubleshooting is 46.1 screens at 360 dp, 38.0 at 411 (WF10).
- **M42:** confirmed, and the help text is also double-spaced (12 sp text on a 24 sp line).
- **H9, H18, M41, L23, L7:** confirmed by the renders. No first-pass finding was contradicted.

---

## 11. Appendix

### 11.1 Files

| Path (in the review folder) | What |
|---|---|
| `WORKFLOW-REVIEW.md` | This report |
| `REVIEW.md` | First review |
| `work2/journeys.md` | Every job end to end with counts; proposed flows; navigation map |
| `work2/entry-editing.md` | Field inventory per sheet and mode; walk order; entry and editing findings |
| `work2/automation.md` | Automation findings, ranked ideas, carry model, sensors, tool apps, prototype |
| `work2/visuals.md` | Design system audit, states, report output, design tokens, mockup notes |
| `work2/screens.md` | 86 real screen renders, measured scroll distances, findings, CI screenshot test setup |
| `work2/benchmark.md` | 15 apps, pattern table, UX rules U1-U16 with sources, accuracy questions |
| `work2/screens/` | The renders (PNG), with annotated versions |
| `work2/visuals/` | Mockups (PNG and SVG), contrast table, report renders |
| `work2/journeys/`, `work2/entry-editing/` | Navigation map, layout and walk-order charts |
| `work2/probes/` | Engine probe tests, the F1/F2 prototype diff, the render harness, and a README on re-running them |

### 11.2 Images to look at first
1. `work2/screens/A1-check-top-annotated--360.png`: today's check screen top, annotated (header, title, first reading).
2. `work2/visuals/a_check_screen_light_proposal.png`: the proposed check screen.
3. `work2/screens/A2-ocr-review-annotated--360.png`: the tag reader pre-ticking 187 V as the maximum.
4. `work2/visuals/c_site_roof_12rtu_proposal.png`: the 12-RTU site with a PM run.
5. `work2/entry-editing/walk-order-zigzag.png`: how far the sheet makes you jump.
6. `work2/screens/10-check--360--overview.png`: the whole Troubleshooting check at 360 dp in one strip.
7. `work2/visuals/h_chip_states_current_vs_proposal.png`: chips today and proposed, with colour-blind views.

### 11.3 Re-running
See `work2/probes/README.md`. Engine probes run with `./gradlew --offline --max-workers=1 -PengineOnly :engine:test` after copying them into a clone. The render harness needs Maven Central for Compose Multiplatform and the repo's `engine/` and `data/` copied in.
