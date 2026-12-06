# Field Checks app: review of the first draft

- **Date:** 2026-12-06
- **Repo:** github.com/Abeswastaken/hvac-field-app at 5e019a1. Only README.md changed after af8b50d, the commit the "latest" APK was built from.
- **APK:** field-checks.apk 0.1.4, versionCode 4.
- **Reviewer:** Claude (Duet), with seven review passes: app code, engine logic, data accuracy, checklist content, charts, workflow/UX/report, and spec coverage.
- **Repo access:** read-only clone. Nothing was pushed, and no issues or PRs were opened.

**How to use this file:** it stands alone, so you can paste it into the app project. Issue IDs (C1, H3, M12, L4) are stable, so you can refer to them by ID. The longer per-area findings, with probe code paths, reproductions and 38 chart renders, are in the detail pack (`work/*.md` and `work/charts/`) next to this file.

Marks used throughout:

- **Confirmed:** reproduced by a test or script run during this review.
- **Read in code:** found by reading the source; not run.
- **Unverified:** not checked against a source or a device. Treat as a lead, not a fact.

---

## 1. Summary

The core is accurate:

- P-T tables match CoolProp within 0.025%.
- Psychrometrics match CoolProp HAPropsSI at 5,000 ft (wet bulb within ±0.03 F).
- Altitude handling and the dew/bubble choice for superheat and subcooling are correct.
- The Title 24 table, NEMA, BPI and B&G formulas all check out.
- The overlay engine passes all 44 phase-2 golden cases.

The biggest risks are not in the math. They are:

1. **Losing data.** Each CI build is signed with a new debug key (C1), so every update needs an uninstall, which wipes the app. There is also no backup (H1), no migration plan (H2), and form state is lost on rotation (H3) and on a fast back gesture (H4).
2. **History that rewrites itself.** Old checks re-evaluate against the asset as it is today, the refrigerant library as it is today and the gauge setting as it is today (C2).
3. **A few safety-relevant flags and steps:**
   - 70 ppm ambient CO shows "ventilate", not "evacuate" (C3).
   - ABB DC-bus warnings are hidden on OEM-branded drives (H5).
   - Rating-plate manifold pressure is read by OCR as the altitude spec, which nudges the tech to raise gas pressure (H6).
   - The steam boiler sheet has no safety valve check (H11).
   - Ambient CO and gas odor come last on fuel-fired sheets (H12).
4. **The report is about 6x longer than the spec example** (H8). It is the feature Jake called the main purpose of the app.

**Fix first, in this order:** C1, H1, C2, C3, H4, H3, H5, H6, H11, H12, then H8.

## 2. What ran and what didn't

- **Ran:**
  - Engine unit tests: 13/13 pass (`gradlew -PengineOnly :engine:test`).
  - Golden cases: all phase-1 and phase-2 cases pass.
  - Extra JVM probe tests, written in scratch copies of the repo, for each finding marked Confirmed: engine logic, data accuracy, charts, report output and spec probes.
  - CoolProp 8.1.0 comparisons for refrigerant and psychrometric values.
  - A line-by-line Python port of the chart drawing code, checked against the Kotlin engine to the last digit, then rendered to PNG at phone and tablet sizes.
  - The APK unpacked (androguard, unzip) for its certificate, permissions, sizes and bundled assets.
- **Did not run:**
  - The Android app itself. There was no Android SDK (dl.google.com is blocked here) and no emulator (no KVM).
  - Everything about screens, taps, keyboards, rotation and contrast comes from reading the Compose code. It is marked "Read in code" or "Unverified".
  - Screenshots or a screen recording from Jake's phone would confirm the UX items.
- **Not readable:** ASME IV, ASME CSD-1, NFPA 54, ASHRAE 15, NEMA MG-1 and the ASHRAE TC 9.9 book are paywalled. Values attributed to them come from documents that quote them, and are marked that way.

---

## 3. Issues

### Critical

#### C1. Every CI build is signed with a new throwaway debug key, so every update needs an uninstall that wipes all data
- **Where:**
  - `app/build.gradle.kts:23-37` (`signingConfig = signingConfigs.findByName("release") ?: signingConfigs.getByName("debug")`)
  - `.github/workflows/build.yml` (decode key, publish to "latest")
  - README "Install on the phone"
- **What's wrong:**
  - With the four `FIELDAPP_*` secrets unset, the build falls back to the debug key.
  - GitHub runners are ephemeral, so each run makes a new `~/.android/debug.keystore`. The shipped APK's certificate is `CN=Android Debug`, created 2026-12-06 12:11:52 UTC, which is the build time.
  - Android refuses an update from a different signer, so the only way to update is uninstall then install.
  - Uninstalling deletes `field.db` (sites, assets, revisions, checks, imports), every photo and all settings.
  - Every push to `main`, README-only commits included, publishes a new incompatible APK.
- **Why it matters:** the first update after real jobs are logged erases the unit history, which is the core value of the app.
- **Fix:**
  1. Create one release keystore: `keytool -genkeypair -v -keystore fieldapp.jks -alias fieldapp -keyalg RSA -keysize 4096 -validity 36500`. Keep it and its passwords in a password manager.
  2. Add the four repo secrets.
  3. Make the publish step fail on `main` when no release key is set, instead of shipping a debug-signed APK.
  4. Add `paths-ignore: ['README.md','docs/**']` to the push trigger.
  5. Tell Jake that moving from today's debug-signed install to the release-signed one needs one last uninstall. Do it before real data goes in, or after H1 exists so he can export first.
- **Source:** Android docs, "Sign your app" (updates must use the same certificate). The certificate was read from the APK.
- **Confidence:** Confirmed for the certificate and the code path. That each run gets a different key is inferred from the certificate date plus ephemeral runners, and is very likely.

#### C2. Old checks re-calculate against today's asset, today's refrigerant library and today's gauge setting
- **Where:**
  - `app/.../data/Repo.kt:171-180`: `openCheck` passes `dao.assetNow(...).engineMap()`.
  - `Repo.kt:99`: `computer()` uses the current `settings.gaugeReadsLocal` and the live library.
  - `ui/ReportScreen.kt:55-58`: the report header comes from `dao.assetNow`.
  - `Repo.kt:117`: `snapshotJson` is written and never read.
  - `Db.kt:82`: `reportSnapshot` is never written.
- **What's wrong:** `saveAsset` writes a full revision snapshot, and each check stores `assetRevision`, but nothing reads either. These all use asset keys:
  - saturation (`asset:refrigerant`)
  - voltage targets (`asset:nameplate_volts_min/max`)
  - %RLA (`asset:compressor_rla`)
  - metering device
  - overlay scope (make/model)

  The engine test `AssetDriftCheck` used the same readings with the asset edited afterwards from R-22 at 208-230 V to R-407C at 460 V:

  | Value | When logged | After the asset edit |
  |---|---|---|
  | Superheat | 18.0 F | 14.0 F |
  | Subcooling | 15.4 F | 5.6 F |
  | 231 V flag | OK | ALERT |

  An imported refrigerant file that replaces a bundled one, or flipping the gauge setting, causes the same drift. The template JSON, overlay JSON and elevation *are* snapshotted per check, correctly.
- **Why it matters:** this is Jake's own example: "we add a drive to an old piece of equipment, i want to keep the old logs but update the new one." After a retrofit, every earlier record shows different numbers and flags than the tech saw, and old reports print the new serial and refrigerant.
- **Fix:**
  1. Add the DAO query `revision(assetId, rev)`.
  2. In `openCheck`, build the engine's asset map from that revision's `snapshotJson`. Fall back to the current asset only if the row is missing.
  3. Use the same snapshot for the report header and for the P-H refrigerant pick.
  4. Store on `CheckEntity` (with a migration, see H2): `gaugeReadsLocal` at creation, and the refrigerant JSON (or id plus version plus hash) used at creation.
  5. Write `reportSnapshot` when a check is marked complete.
  6. On an old check, show "Done against r3 (R-22); current is r4", with an explicit "Use current nameplate" action.
- **Source:** APP-SPEC §2.3; Jake's original request.
- **Confidence:** Confirmed by the JVM engine test, plus a code read of `openCheck` and `ReportScreen`.

#### C3. Readings exactly on a band boundary land in the wrong band (70 ppm CO shows "ventilate", not "evacuate")
- **Where:**
  - Engine: `engine/.../CheckEngine.kt:234-238`. Bands are inclusive at both ends and the first match wins, per APP-SPEC §5.6.
  - `cb_ambient_co`: `data/templates/furnace-gas.json:2189`, `boiler-hot-water.json:2072`, `boiler-steam-low-pressure.json:2009`, `rtu-gas-electric.json:4844`.
  - `gh_flame_ua`: `furnace-gas.json:1431` and 3 copies.
  - `it_inlet_db` and `it_inlet_dp`: `crac-crah.json:1380` and `:1462`.
  - `cp_net_oil`: `refrigeration-walkin-reachin.json:2734`.
  - `drv_ambient`: `vfd.json:918`.
- **What's wrong:** adjacent bands share their edge value, so the edge always goes to whichever band is listed first. Results from the engine probe:

  | Reading | App shows | Level the cited source gives |
  |---|---|---|
  | Ambient CO 70 ppm | ALERT, "36-69 ppm: elevated CO, ventilate" | Critical: "70 ppm or more: terminate, evacuate" (BPI, ref C6c) |
  | Ambient CO 36 ppm | WATCH | Alert |
  | Ambient CO 9 ppm | OK, while the `gte 9` hint fires | Watch |
  | Resideo S8610U flame 1.0 µA | CRITICAL | Watch (1 µA is the minimum) |
  | Resideo S8610U flame 2.0 µA | WATCH | OK ("2 µA or more") |
  | Lennox SureLight flame 1.5 µA | WATCH | OK ("normal 1.5 µA") |
  | IT inlet 59.0 F | CRITICAL | Watch (A1 allowable starts at 59 F) |
  | IT inlet 64.4 F | WATCH | OK (recommended range starts at 64.4 F) |
  | Net oil 10 psi | CRITICAL | Watch |
  | Net oil 30 psi | WATCH | OK |
  | Drive ambient 5 F | CRITICAL | OK (ABB allows down to -15 C) |

  A sweep of every other banded target found no other edge mismatches. Flue CO at 25/100/400 ppm and NEMA unbalance at 1/2/5% are correct.
- **Why it matters:** CO meters read whole ppm, so 70 is an ordinary reading. At that reading the app downgrades a life-safety action. The other edges produce false criticals or false watches in customer reports.
- **Fix:**
  - This is a spec and data defect; the engine follows the spec, and the Python reference behaves the same.
  - Add optional `min_exclusive` and `max_exclusive` to bands (schema, `Template.kt`, `evaluate()`). Set them so each edge lands where its source puts it:
    - CO: ok `<9`, watch `9-35`, alert `36-69`, critical `>=70`.
    - Flame current: critical `<1.0`, watch `1.0` to `<2.0`, ok `>=2.0`.
    - Same approach for the IT inlet, net oil and drive ambient bands.
  - Add a Validator check that flags adjacent bands sharing an inclusive edge.
  - Add one golden case per band edge.
  - Update APP-SPEC §5.6, and send the change back to the handoff reference implementation.
- **Source:** handoff refs C6c (BPI ANSI/BPI-1200), C4 (Resideo, Lennox), B11a (ASHRAE TC 9.9), D10 (Copeland), E7b (ABB). Each target's own text quotes the same numbers.
- **Confidence:** Confirmed by the engine probe.

### High

#### H1. No backup, export or restore
- **Where:** absent from the app. `res/xml/file_paths.xml` declares `cache-path exports/`, but nothing uses it. APP-SPEC §12 asks for a JSON export plus a full backup zip (DB plus photos).
- **What's wrong:**
  - A release build can't be reached with `adb backup` or `run-as`.
  - Auto Backup is capped at 25 MB per app, which photos will exceed (see L-section, `allowBackup`).
  - A lost phone, a reset, or the forced uninstall in C1 loses everything.
- **Fix:**
  - Settings > "Back up all data": checkpoint the WAL or close the DB, then zip `field.db` (or a JSON dump of all tables), `photos/*` and a `manifest.json` (versionCode, schema version, date). Save it through `CreateDocument("application/zip")`.
  - "Restore": use `OpenDocument`, validate the manifest, confirm "replaces all data", migrate if older, then restart.
  - Store photo paths as relative names. `Photos.kt:93` stores `f.absolutePath`, which breaks a restore on another device.
  - Show the last backup date on the Sites screen.
  - Add a per-check export (JSON plus photos).
- **Confidence:** Read in code.

#### H2. Room schema is version 1 with `exportSchema = false` and no migration plan
- **Where:** `data/Db.kt:147-148,154`. `app/build.gradle.kts` has no `room.schemaLocation`.
- **What's wrong:** the spec already needs new columns (`photo.ocr_applied`, check snapshot fields for C2). Bumping the version without a Migration crashes the app on launch. "Fixing" that with `fallbackToDestructiveMigration()` silently wipes the data.
- **Fix:**
  1. Set `exportSchema = true` and add `ksp { arg("room.schemaLocation", "$projectDir/schemas") }`.
  2. Commit the v1 schema JSON now, from the shipped entities, before any change.
  3. Use `AutoMigration` or a manual `Migration` for every step. Never use destructive fallback.
  4. Add a `MigrationTestHelper` test for each step.
  5. Run H1's backup automatically before the first migration.
- **Source:** Android docs, "Migrate your Room database".
- **Confidence:** Read in code.

#### H3. Unsaved form state lives in `remember{}`, so rotation, process death or a camera round trip loses the asset form and orphans its data tag photos
- **Where:**
  - `ui/AssetScreens.kt:115-121`: `asset`, `attrs`, `template` and `tempOwner = remember { assetId ?: newId() }`.
  - `ui/SitesScreens.kt:90-93`.
  - `ui/Photos.kt:71`: the camera's `pending` file is held in `remember`.
  - No `rememberSaveable`, ViewModel or `SavedStateHandle` anywhere. No `configChanges` in the manifest.
- **What's wrong:**
  - Rotating, switching dark mode, or Android killing the process while the camera app is open recreates the activity.
  - The half-filled nameplate form comes back blank, and `tempOwner` gets a new id.
  - Data tag photos already taken are saved under the old owner id, so they become invisible orphans.
  - After process death, `pending` is null when the camera returns, so the photo is dropped (`Photos.kt:73-74`).
  - Back has no "discard changes?" prompt.
- **Why it matters:** on a roof, one-handed, the phone rotates constantly. Re-typing a nameplate invites errors, and a lost tag photo means climbing back to the unit.
- **Fix:**
  - Put edit state in a ViewModel with `SavedStateHandle`, or at least `rememberSaveable` with Savers.
  - Use `rememberSaveable` for `tempOwner` and for `pending`.
  - Add `BackHandler(enabled = dirty)` with Discard / Keep editing / Save.
  - On startup, sweep orphaned photos older than 24 h.
  - Optionally autosave asset drafts the way checks are autosaved.
- **Source:** Android docs, "Save UI states".
- **Confidence:** Read in code. This is standard lifecycle behaviour; not run on a device.

#### H4. Check autosave can drop the last reading on system back, and can roll back the mode, overlays or asset revision
- **Where:**
  - `ui/CheckScreen.kt:96-99`: `persist()` runs `delay(500)` in `rememberCoroutineScope`.
  - `CheckScreen.kt:119`: only the top-bar arrow flushes.
  - `data/Repo.kt:189-197`: `saveCheck` upserts the whole row with REPLACE.
- **What's wrong:**
  - **Back gesture:** there is no `BackHandler`. A system back within 500 ms of the last keystroke cancels the scope, and with it the pending save. The last reading is lost silently.
  - **Stale overwrite:** the debounced job writes the whole row from a stale entity. Example: type a reading, then tap a mode chip, "Update asset" or "Apply add-on" within 0.5 s. The old job then writes back the old mode, `assetRevision` or `overlaysJson`. The UI shows the new state until the check is reopened.
- **Fix:**
  - Use targeted DAO updates: one for values/overrides/summary/flags, and separate single-column updates for mode, completion, overlays and revision.
  - Flush in a `BackHandler`, and on `ON_STOP`, using an application-scoped coroutine scope held by `Repo` so screen disposal can't cancel it.
- **Source:** Compose docs (a `rememberCoroutineScope` is cancelled when it leaves composition).
- **Confidence:** Read in code.

#### H5. Manufacturer notes and known issues vanish when the make is an alias or comes from a component key (ABB DC-bus warnings included)
- **Where:** `engine/.../CheckEngine.kt:380-388` (`makeMatches`). It is used for known issues and notes at `:406-411` and shown at `CheckScreen.kt:351-352`.
- **What's wrong:** `makeMatches` reads only `asset["make"]` and the merged template's base manufacturer, which is usually null. It never uses the owning overlay's `aliases` or `match_asset` keys. Overlay *selection* (`Overlays.kt:39-52`) does use them, so the overlay applies but its notes disappear. Confirmed cases:

  | Make entered | Overlay | Notes shown | Notes with the canonical make |
  |---|---|---|---|
  | Liebert | Vertiv | 0 | 8 |
  | Johnson Controls (York chiller) | York | 0 | 25 |
  | Ruud | Rheem | 0 known issues | 2 |
  | Trane unit, `drive_make` ABB | ABB | 0 | 17 |

  - The base VFD known issues `ki_abb_wait` ("wait 5 minutes … verify UDC+/UDC- near 0 V") and `ki_abb_no_megger` show only when the asset make itself is ABB.
  - Component-keyed items, `ki_zp_windings` (Copeland compressor) and `ec_ki_jade_default` (Honeywell economizer), can never show on host equipment of another make.
  - 56 of 65 overlays declare aliases, carrying 311 notes and 16 known issues.
- **Why it matters:** missing the DC-bus discharge or no-megger warning on an OEM-branded drive can injure the tech or destroy the drive.
- **Fix:**
  - Resolve each note to its owning overlay (`overlayFor(entryId)` exists). Match against that overlay's make plus aliases, read through its `match_asset.make` keys, and read the model through `match_asset.model`.
  - For base items keyed to a component, add an `applies_to` asset key (`compressor_make`, `drive_make`, `economizer_controller`).
  - Add tests with alias makes.
- **Source:** APP-SPEC-phase2 A2 and A5; APP-SPEC §5.11.
- **Confidence:** Confirmed (probe tests).

#### H6. At altitude, OCR puts the sea-level rating-plate manifold pressure into the "spec at this altitude" field, so a correctly derated burner flags BELOW
- **Where:** asset field `manifold_high_inwc`, label "...(spec at this altitude)", with `ocr_keys ["MANIFOLD","MANIFOLD PRESS"]`, near lines 111-116 of `furnace-gas.json`, `rtu-gas-electric.json`, `boiler-hot-water.json` and `boiler-steam-low-pressure.json`. It feeds the `gh_manifold_high` relative target (±0.3 in. w.c., status verified, default severity alert). OCR path: `Ocr.kt:28-33`.
- **What's wrong:**
  - Nothing adjusts the OCR value or warns about it.
  - Example: a furnace properly set to NG 3.0 in. w.c. at about 5,000 ft, against a plate value of 3.5, reads BELOW at ALERT with "verified" status.
  - The obvious "fix" is to raise manifold pressure, which over-fires the burner and raises CO. The target's own text says the manufacturer warns against that.
- **Fix:**
  - Remove the OCR keys from `manifold_*_inwc`, or route the OCR value to a separate `manifold_plate_inwc` field.
  - When site elevation is over 2,000 ft and spec equals plate, show "derate per the manufacturer's altitude table", or cap the target at watch.
- **Source:** template labels and target text; APP-SPEC §7.1 and §10.
- **Confidence:** Read in code.

#### H7. "What to check next" ignores all 216 pass/fail fields and has no complaint or symptom entry point
- **Where:** template `rules` in all 12 bases; `CheckEngine.kt:339`; `CheckScreen.kt:300-326`.
- **What's wrong:**
  - No rule in any template reads a pass/fail field. Script count: 0 of 216 used; RTU uses 0 of 24, furnace 0 of 13.
  - Rules fire only on numeric readings that leave their targets.
  - `complaint` is free text, so "no heat", "short cycling" or "high head" can't start a path.
  - Some sheets are thin: VFD 5 rules, air-cooled chiller 5, water-cooled chiller 6, AHU 6.
  - A failed igniter, a pitted contactor or a dirty coil gives "No rule matched the readings so far", which reads as "all clear".
- **Why it matters:** Jake asked for "a full database of troubleshooting steps that can help narrow down the right path".
- **Fix:**
  1. Data (handoff project): add a `complaint_type` multichoice per base (for RTU: no cooling, insufficient cooling, no heat, short cycling, noisy, water leak, tripping breaker, alarm or fault code). Add rules keyed on it, with ordered `suggest_checks` (power, then controls, then airflow, then refrigerant or combustion).
  2. Data: add rules on `fail` for the key safety and component items, with sources.
  3. App, now: change the HintsPanel text to "Rules only cover out-of-range readings so far".
  4. No engine change is needed.
- **Confidence:** Confirmed by script.

#### H8. The report is about 6x longer than the spec example and doesn't read as the "basic bullet" report Jake asked for
- **Where:** `engine/.../Report.kt:57-101, 121-134`; prefill at `Repo.kt:156-160`; templates (missing `short_label`, `report:false`).
- **What's wrong:** a realistic one-circuit RTU service call prints 3,561 characters (about 40 lines). The APP-SPEC §11 example is about 560. The causes:
  1. Nameplate and setup values print as readings, because `asset_link` fields are prefilled into the check: "Compressor RLA (nameplate) 15.60 A", "Control transformer VA 75 VA", "Metering device TXV". In Operational, the "Condenser fan:" and "Supply fan:" bullets hold only the nameplate FLA.
  2. Condition-only computes print: "Minimum draft for outdoor temp (BPI) -0.6 Pa" lands in a cooling call's report from OAT alone. Auto trend fields print as well.
  3. Every passed item prints.
  4. Items are joined with ", " although many labels contain commas ("Compressor amps, % of RLA 72%").
  5. Long labels appear wherever `short_label` is missing, and one refrigerant circuit spreads over 5 bullets.
  6. Flags repeat the "(alert)" already shown on the readings and add status jargon ("alert, practice").
  7. The complaint is buried mid-bullet. A typed "85" prints "85.0 F".
- **Why it matters:** Jake pastes this into his work report, and today it needs hand-trimming every time.
- **Fix (in order of payoff):**
  - Skip `assetLink` fields unless a new "Nameplate" toggle is on (default off).
  - Skip `pass`, `false` and auto/trend values. Skip computes whose arguments are only `asset:`/`setting:`/condition fields, or mark them `report:false` (`cb_draft_min`, `sp_supply_pct`, `sp_return_pct`, `air_target_split`, and others).
  - Join items with "; ".
  - Collapse 3-phase sets ("474/470/466 V, imb 0.9%").
  - Group a circuit's sections into one "Circuit 1:" bullet, through a section `report_group` or a code map.
  - Add `short_label` to every reported field; lint for it in the handoff tooling.
  - Print "Complaint:" on its own line.
  - Default the Flags block off, and drop the status words from it.
  - Print numbers as typed.
  - Print "(saturation at N ft)" only when the sheet has refrigerant fields.
  - Add a golden report-text test (one RTU case, one boiler case).
- **Target output for the same RTU call** (hand-written, about 1,000 characters):
  ```
  Tech Name · 2026-12-06 14:20 · Troubleshooting
  Example Plaza, 123 Main St, Loveland CO
  RTU-3 · Packaged RTU gas/electric · Carrier 48FCEM12 s/n 1234X56789 · R-410A
  Complaint: Space warm, unit running (running on arrival)

  Readings (5,000 ft)
  - Conditions: OAT 85 F; space 78 F / setpoint 72 F
  - Power: 474/470/466 V, imb 0.9%
  - Controls: R-C 26.1 VAC; coil 25.4 VAC; xfmr 42% load; calls G/Y1/Y2
  - Airflow: ESP 0.80 in. w.c. (alert, 133% of rated); filter drop 0.18; 3600 CFM (360/ton)
  - Air temps: RA 75/62 F; SA 61 F; split 14 F vs 20 target (alert)
  - Circuit 1: disch 300 psig, DLT 205 F; suct 98 psig, SST 29.3 F, SH 34.7 F; liq 292 psig, SCT 93.4 F, SC -2.6 F (watch); sight glass bubbles
  - Compressor 1: 11.2/11.5/11.0 A (72% RLA), imb 2.4%
  - Fans: cond 2.4 A (86% FLA); supply 3.9 A (85% FLA), belt OK

  Steps
  1. Checked filters and belt: clean, tension OK
  2. Leak search circuit 1: oil and bubbles at liquid line access valve core

  Most likely fault: Low charge from leaking liquid line access valve core
  Repairs: Replaced valve core, added 2 lb R-410A
  Recommendations: Recheck charge at next PM
  Unit left: Running, normal · Follow-up needed
  ```
  The actual generated report for this data is in `work/workflow-ux.md`.
- **Confidence:** Confirmed (engine output from a scratch test).

#### H9. Inside a check the asset tag never shows, and the asset can't be edited from the check
- **Where:** `CheckScreen.kt:119-120`. The title is the template title; the subtitle is the date, elevation and overlay make.
- **What's wrong:**
  - The title reads "Packaged RTU (gas heat / electric cool)", not "RTU-3".
  - There is no asset card (tag, make, model, serial, refrigerant) and no Edit asset action. Only the 4-11 `asset_link` fields can push values back.
  - Jake asked: "each document should include the basic asset info, prefilled from the asset info", with the "ability to edit the main asset".
- **Why it matters:** with 6-20 units on a roof, entering RTU-2's readings into RTU-3's check is easy and invisible.
- **Fix:**
  - Title = asset tag (fallback "(no tag)"); subtitle = short template title · date.
  - Add a collapsible Asset card at the top (tag, make/model, s/n, refrigerant, location, data tag thumbnail) with an Edit asset button that navigates to `assetEdit/{siteId}/{assetId}` and reloads the engine's asset on return.
- **Confidence:** Read in code.

#### H10. VFD-driven motors aren't tied to the equipment they drive
- **Where:**
  - `AssetScreens.kt:71-75` (`drive_make`, `drive_model`, `controller` as extra asset fields).
  - `AssetScreens.kt:329`: a new check always uses the asset's own template.
  - The RTU/AHU/CRAC fan sections have only free-text `*_setting`.
- **What's wrong:** Jake asked that VFDs "fall in line when setting up an asset with the first document, whether VFD-driven motors or not". Today:
  - A drive make only feeds VFD overlay matching, and VFD overlays extend only the `vfd` sheet.
  - An AHU check has no drive readings (output Hz, output amps, DC bus, last fault) and no ABB or Danfoss fault lookup.
  - A VFD asset can't be linked to the unit it serves.
- **Fix (simplest first):**
  - (a) On "+ New check", when `drive_make` is set, offer "VFD (drive on this unit)", running the VFD sheet against the same asset with prefill.
  - (b) Add a `parent_asset_id` so drives list under their unit and the reverse. This overlaps with the split-system design in section 6.
  - (c) Handoff project: add `fan_drive_type` (direct / belt / ECM / VFD) to the air-moving bases, with a `show_if` group of drive readings.
- **Confidence:** Read in code and data.

#### H11. The low-pressure steam template has no safety valve check
- **Where:** `boiler-steam-low-pressure.json`, section `steam` (line 293). It has a limit, LWCOs, the Pressuretrol and the gauge glass. A grep for "safety valve" or "relief" finds nothing. The hot-water sheet has `hw_relief_psig` and `hw_relief_ok`.
- **What's wrong:** every LP steam heating boiler must have a spring pop-type safety valve set at no more than 15 psig. As shipped, a Comprehensive check reads as a complete safety inspection when it isn't one.
- **Fix:** add these to `steam`:
  - `st_safety_valve_psig`: max 15, critical above 15, also `max_from asset:mawp_psig`.
  - `st_safety_valve_ok`: passfail. "Present, ASME stamped, set ≤ 15 psig, sealed, not weeping; discharge piped to a safe point, not reduced, capped or valved."
  - `st_safety_valve_tested`: passfail, try-lever test per the valve maker. The try-lever minimum pressure is **unverified** until read in a valve maker's document.
- **Source:** Virginia 16VAC25-50-370 E (a state adoption of ASME requirements): "adjusted to discharge at a pressure not to exceed 15 psig", spring pop-type, sealed. ASME Section IV itself was not read (paywalled).
- **Confidence:** Gap confirmed by grep. Value confirmed in the state code.

#### H12. Ambient CO and gas odor come last on fuel-fired sheets; they should come first
- **Where:**
  - `cb_ambient_co` is the 32nd to 34th field of `gas_heat`: `furnace-gas.json:2189`, `boiler-hot-water.json:2072`, `boiler-steam-low-pressure.json:2009`, `rtu-gas-electric.json:4844`.
  - `gh_leak_ok` comes after it and is not in Operational.
- **What's wrong:** the sheet has the tech fire the appliance, set gas pressures, check flame current, run combustion analysis and check draft before it asks for ambient CO. BPI's procedure is to monitor from entry and stop at 70 ppm or more.
- **Fix:**
  - Move `cb_ambient_co` and a new `gh_odor_ok` ("No gas odor at appliance or meter; CO alarm present") into `job` as the first readings, in all modes.
  - Help text: "Meter on and zeroed outside, carried in on entry, kept running during the visit."
  - Optionally keep a second "ambient CO during firing" field.
  - Apply to the AHU too when it has gas heat.
- **Source:** BPI procedure as quoted in references.json C6c.
- **Confidence:** Read in code.

#### H13. The Operational check isn't the "very basic check and condition assessment" Jake defined
- **Where:** section and field `modes` in every template. Operational field counts:

  | Template | Operational fields |
  |---|---|
  | AHU | 29 |
  | HW boiler | 28 |
  | Steam boiler | 21 |
  | Air-cooled chiller | 35 |
  | Water-cooled chiller | 41 |
  | CRAC | 50 |
  | Furnace | 30 |
  | Walk-in | 42 |
  | RTU gas | 54 |
  | RTU HP | 46 |
  | Split | 46 |
  | VFD | 26 |

- **What's wrong:**
  1. **No condition items.** `filters`, `drain`, `cond_coil`, `economizer` and `chiller_maint` are Troubleshooting/Comprehensive only. There is no overall condition field (good / fair / poor / end of life).
  2. **Intrusive readings.** Operational asks for refrigerant gauges (discharge, suction, liquid, SH/SC), manifold pressure (a manometer on the valve) and flame current (a microammeter in series).
- **Fix:**
  - Add a `condition` section to every template with modes `[operational, comprehensive]`: filters, belts/sheaves, coil condition, drain pan/trap/line, cabinet/insulation/corrosion, noise/vibration, visible oil or refrigerant leaks, flue/vent (fuel-fired), water leaks (boilers, chillers), safety devices in place, and `overall_condition` plus notes.
  - Move gauges, manifold pressure and flame current out of Operational.
  - Keep in Operational: voltage, control voltage, clamp amps, supply/return temperatures with split or rise, ambient CO (fuel-fired), status and alarms, left-as status.
- **Confidence:** Confirmed by script (per-mode field lists).

#### H14. The P-H screen crashes on an imported refrigerant without enthalpy columns (which the schema allows) or with a ragged grid
- **Where:**
  - `ui/Charts.kt:130` (`ref.hVapor.filter { !it.isNaN() }.max() + 70`)
  - `Refrigerant.kt` `gridLookup`
  - `Validator.kt:143-160`
  - `data/schema/refrigerant.schema.json`: "A minimal import may give only T_F, P_bubble_psia, P_dew_psia (the P-H chart is then unavailable for it)"
- **What's wrong:**
  - A 3-column import passes validation. `max()` on the empty filtered list then throws `NoSuchElementException` during drawing.
  - The P-H tab opens on the same refrigerant setting the P-T tab writes, so picking that import on P-T and then tapping P-H crashes every time.
  - A ragged `superheated_vapor` grid passes validation and throws `ArrayIndexOutOfBoundsException` in "Plot on P-H chart".
- **Fix:**
  - Show "P-H chart needs enthalpy columns for this refrigerant" when there are fewer than 2 finite h values.
  - Use `maxOrNull()` and finite filters, and wrap `cycleFrom` in `runCatching`.
  - In `Validator.refrigerant`, check grid shape, increasing pressures and finite h columns.
- **Confidence:** Confirmed (JUnit probe).

#### H15. The P-H cycle path joins whatever points exist, so a missing reading draws false lines
- **Where:** `Charts.kt:161-165`. Points are drawn in list order, and the path closes only when there are 4.
- **What's wrong:**
  - No discharge line temperature (common): the chart draws 1 → 3 diagonally across the dome and leaves the cycle open.
  - No liquid pressure: it draws 2 → 4 diagonally.
- **Why it matters:** the picture shows processes that don't exist, and trainees read the shape.
- **Fix:** use a fixed 4-slot array and draw only 1→2, 2→3, 3→4 and 4→1 where both ends exist. Optionally draw an estimated segment dashed and labelled.
- **Confidence:** Confirmed (render from the port).

#### H16. Chillers can never plot a P-H cycle
- **Where:** `Charts.kt:65-77` reads only `cs_psig`, `cs_temp`, `cx_disch_psig`, `cx_dlt`, `cl_psig` and `cl_temp`. The chiller templates use `chc_suct_psig`, `chc_disch_psig`, `chc_disch_temp` and `chc_liq_temp`, and have no suction line temperature.
- **What's wrong:** "Plot on P-H chart" from a chiller check (York YK, Trane CenTraVac and the like) shows an empty dome and "Point 1 needs suction pressure and suction line temperature", even with every reading entered.
- **Fix:**
  - Map fields by role, for example `chart_role: "suction_psig"` in the schema, instead of hard-coded ids.
  - Fall back to saturated vapor at the evaporator dew point, labelled "assumed (flooded evaporator)".
  - Handoff project: add `chc_suct_temp`.
  - Show "Plot on P-H" only on sheets that have the roles. Today it shows on boilers, furnaces and VFDs, where it draws an empty dome.
- **Confidence:** Read in code and templates.

#### H17. The psych chart can't plot AHU points, outdoor air or CRAC supply, and manual points aren't saved
- **Where:**
  - `Charts.kt:180-194`: a point needs `<prefix>_db` plus `_wb` or `_rh`.
  - `ahu.json` has `ahu_ma_db`, `ahu_lc_db`, `ahu_sa_db`, `ahu_ra_db` and `outdoor_db`, with no humidity fields.
  - No template has outdoor WB or RH.
  - `crac-crah.json` `crac_sa_db` has no humidity field.
  - `Charts.kt:201`: manual points are held in memory only.
- **What's wrong:**
  - An AHU check gives an empty chart, and dry bulbs without a humidity partner are dropped silently.
  - The process line is drawn only Return → Supply.
  - APP-SPEC §9 asks for return, mixed, leaving coil and IT inlet with a coil process line.
- **Fix:**
  - Data: add `_wb`, `_rh` or `_dp` for `outdoor`, `ahu_ma`, `ahu_lc`, `ahu_sa`, `ahu_ra` and `crac_sa`.
  - App: draw the process line through Outdoor > Mixed > Leaving coil > Supply, using whichever points exist.
  - List the skipped dry bulbs under the chart ("Mixed air 78 F: add WB or RH to plot").
  - Save manual points in the check's values (for example `_psy_points`).
- **Confidence:** Confirmed by port and template read.

#### H18. Chart text is sized in raw pixels, has low contrast and can't be zoomed
- **Where:** `Charts.kt:49-57` (`textSize` in px; calls around lines 136-171 and 251-289). There is no `pointerInput` or `transformable` anywhere in `ui/`.
- **What's wrong:**
  - **Text size:** at 2.625 density, 22 px tick labels are 8.4 dp, 18 px curve labels are 6.9 dp and 26 px point labels are 9.9 dp. They are smaller on QHD phones, and they ignore the system font scale. The Material minimum is 11-12 sp.
  - **Lines:** 1 px wide.
  - **Contrast on light backgrounds:** WB lines #B0BEC5 1.8:1; RH #90A4AE 2.5:1; grid #CAC4D0 1.6:1; the "Supply" label #EF6C00 2.9:1.
  - **Contrast in dark mode:** NRE/HOC labels 3.2-3.3:1; psych point 4 colour 2.0:1.
  - **Overlap:** isotherm labels run together at the bottom, and "gr/lb" collides with "280".
- **Fix:**
  - Size text in sp through `LocalDensity` (12 sp ticks, 11 sp minimum, 14 sp bold points) and strokes in dp.
  - Use line colours of at least 3:1 and text colours of at least 4.5:1, taken from the theme.
  - Add pinch-zoom and pan, plus tap-to-read (P, T, h on P-H; DB, WB, RH, W on psych).
  - Add a full-screen or landscape mode.
  - Stagger the isotherm labels.
- **Source:** WCAG 2.1 contrast formula; Material 3 type scale.
- **Confidence:** Calculated from code; not seen on a device. Renders are in `work/charts/` (`*_legibility_vs_12sp_*`).

### Medium

**M1. The condenser split uses the bubble point, so it reads 4-9 F low on R-407C, R-448A and R-449A.**
- **Where:** `cc_split = cl_sat - cc_air_in`, with `cl_sat` computed on the bubble side: `crac-crah.json:2311`, `refrigeration-walkin-reachin.json:1984`, `rtu-gas-electric.json:2260`, `rtu-heat-pump.json:2152`, `split-ac-hp.json:2682`. Chillers: `chc_sct` is also bubble (`chiller-air-cooled.json:1208`, `chiller-water-cooled.json:1455`).
- **What's wrong:** glide at condensing (bubble 105 F) is R-407C 8.8 F, R-448A 8.9 F, R-449A 8.4 F. With R-448A at a bubble SCT of 110 F and 80 F entering air, the app shows a 30.0 F split as OK. The dew split is 38.7 F and the midpoint split is 34.4 F.
- **Fix:** add a `mid` side to `sat_temp` and use it, or dew, for the condenser split and approach. Keep bubble for subcooling.
- **Source:** Heatcraft LK air-cooled condenser bulletin LK-TB-C-AIRCOOLED-1-26, Table 4/5 footnote: "Based on midpoint condensing temperature".
- **Confidence:** Confirmed (engine probe).

**M2. The rated-volts prefill reads "208/230-1-60" as a 0.9 V minimum.**
- **Where:** `AssetScreens.kt:229-232`, the "Fill min/max" button, which takes the min and max of every number in the text.
- **What's wrong:**

  | Typed text | Minimum | Maximum |
  |---|---|---|
  | "208/230-1-60" | 0.90 V | 253 V |
  | "460-3-60" | 2.70 V | 506 V |

  With a minimum that low, low voltage never flags.
- **Fix:** accept only numbers of 90 or more, or cut the text at the first phase/Hz token. Reject a minimum under 100 V, and show the range for confirmation.
- **Confidence:** Confirmed (the regex copied into a JVM test).

**M3. Combustion O2/CO2 targets are natural-gas furnace values that disagree with each other, flag LP appliances, and don't fit mod-con boilers.**
- **Where:** `cb_o2`, `cb_co2` and `cb_stack` in `furnace-gas.json:1750/1835/1993`, `boiler-hot-water.json:1633/1718/1876`, `boiler-steam-low-pressure.json:1570/1655/1813` and `rtu-gas-electric.json:4405/4490/4648`. Ref C8 (Testo).
- **What's wrong:**
  - **Pairs disagree** (NG, CO2max ≈ 11.7%):
    - Condensing: O2 5-7% means CO2 8.9-7.8%, but the CO2 target is 7.0-8.5%.
    - Power burner: O2 3-6% means CO2 10.0-8.3%, but the target is 8.5-11.0%.
  - **No fuel condition on CO2.** LP (CO2max ≈ 13.7%) flags high when it is set correctly.
  - **Furnace numbers applied to boilers.** A Lochinvar Knight set to its own table (NG O2 3.0-6.5%, CO2 8.0-10%) flags both. The condensing-boiler stack "below 125 F" flags a normal 140-180 F reset.
- **Fix:**
  - Flag only on O2, and make CO2 info (or compute it from O2 and fuel).
  - Add LP variants where a source gives them.
  - Add Knight `target_overrides` to the Lochinvar overlay.
  - Make the boiler stack max info.
  - In the boiler templates, mark the furnace Testo ranges practice or info.
- **Source:** ref C8 (Testo; Lochinvar Knight Table 3-5). CO2max values are standard combustion chemistry.
- **Confidence:** Confirmed by calculation.

**M4. Expected electric-heat amps use the rated kW at the measured voltage.**
- **Where:** `split-ac-hp.json:4010` and `rtu-heat-pump.json:3680`, through `Compute.kt:79-83`.
- **What's wrong:** a 10 kW heater rated at 240 V and measured at 208 V draws 36.1 A, but the app expects 48.1 A (33% high).
- **Fix:** add the heater's rated volts. Single phase: I = kW·1000·V_meas / V_rated². Three phase: divide that by √3.
- **Confidence:** Confirmed (engine probe).

**M5. Low-pressure chillers (R-123) can't hold a 1-2 F approach target from a compound gauge.**
- **Where:** `chiller-water-cooled.json:1388-1397`; the approach max is 5 F (watch).
- **What's wrong:** R-123 changes about 0.14 psi per F at 40 F.
  - Each 1,000 ft of elevation error costs 3.2 F.
  - The normal ±0.3 psi weather swing costs 2.1 F.
  - The 5,000 ft default used at a 9,000 ft site costs 12.2 F.
- **Fix:** warn on SST for near-atmospheric refrigerants. Accept the panel's saturated temperature or a psia reading, and optionally a local station barometer.
- **Confidence:** Confirmed by calculation.

**M6. P-H points near the dome or off the grid disappear, with a note that blames missing inputs.**
- **Point 1 at 0-5 F superheat.** `Refrigerant.kt:146-158` (`rowValue` returns null at line 151 when the bracketing row is inside the dome). R-410A at 60 psig has no point at 0.5-3 F superheat; R-448A at 60 psig up to 4 F.
- **Flooded suction.** A suction line at or below saturation plots on the dew line and looks normal (`gridLookup`: `if (tF <= tSat) return interpByT(...)`).
- **High head.** The grid tops out near 140 F saturation; for R-410A that is 543.9 psig at 5,000 ft. A 560 psig head drops point 2 with "Point 2 needs discharge pressure…".
- **Fix:**
  - Interpolate between saturated vapor and the first valid grid row.
  - Mark superheat ≤ 0 as "possible floodback; point can't be located from P and T", and hide NRE/HOC.
  - Word off-grid notes as "outside this refrigerant's data (above X psig)".
  - Extend the grid (see M30).
- **Confidence:** Confirmed (engine probe and port).

**M7. The Title 24 split deviation flags "alert" at altitude, although its own text says it is only a prompt there.**
- **Where:** `split-ac-hp.json` `air_split_dev` (no `severity_when_out`, so it defaults to ALERT at `CheckEngine.kt:240`).
- **Fix:** add a first target entry `when setting:site_elevation_ft gte 2000` with `severity_when_out: watch`.
- **Confidence:** Confirmed (at 5,000 ft, a 4.7 F deviation gives ALERT).

**M8. The Validator doesn't validate against the JSON schema, so a typo silently disables a limit.**
- **Where:** `Validator.kt:24-44, 46-141`; `Template.kt:13` (`ignoreUnknownKeys = true`).
- **Accepted (confirmed):**
  - `schema_version "9.0.0"`
  - a `"maxx"` target key (the limit is silently gone)
  - `min > max` (everything between reads BELOW)
  - a compute with the wrong argument count (the field stays null forever)
  - field modes wider than the section's modes
  - an unknown refrigerant id in a condition
  - `show_iff` and `severity_when_outt` (the field always shows, and severity falls back to alert)
- **Fix:** strict-walk the JsonObject against the allowed property names from `template.schema.json` `$defs`, or bundle a JSON-schema validator. Add checks for compute arity, `min ≤ max`, field modes as a subset of section modes, refrigerant ids, and the band-overlap check from C3.
- **Confidence:** Confirmed (probe tests).

**M9. Imports replace data silently, and a same id+version import stores the *bundled* JSON in checks.**
- **Where:**
  - `Library.kt:96`: `jsonOf` takes the first match, and bundled entries come first.
  - `Library.kt:81-84`: `newest()` prefers the import on a version tie.
  - `Library.kt:106-112`: the refrigerant provider takes `lastOrNull()` by id.
  - `Repo.kt:220-221, 245-249`: upsert with no prompt.
  - `Library.kt:91-92`: overlays are filtered by major version.
- **What's wrong:**
  - New checks are built from the imported sheet but store the bundled JSON.
  - Re-importing overwrites with no prompt (APP-SPEC §12 says ask).
  - A higher-major base silently drops every overlay.
  - An imported refrigerant changes saved checks (part of C2).
- **Fix:**
  - Carry the `LibEntry` through, and store `entry.json`.
  - Confirm on any id collision.
  - Reject a same id@version whose content differs from the bundled file.
  - After a base import, re-check overlays and list what dropped.
- **Confidence:** Read in code.

**M10. Removing an imported sheet that an asset uses makes "New check" crash.**
- **Where:** `LibraryScreens.kt:97` (Remove, no confirm); `Repo.kt:149` (`error(...)`); `AssetScreens.kt:329` (no catch).
- **Fix:** count users before deleting and refuse or warn; confirm every Remove; make `createCheck` return a result with "re-import Sheet X".
- **Confidence:** Read in code.

**M11. Checks and assets can't be deleted; a deleted photo leaves its file; orphans pile up.**
- **Where:** `Db.kt:124,133` (`deleteAsset` and `deleteCheck` are never called); `Photos.kt:112` (deletes the row only, no confirm); `SitesScreens.kt:161-172` (site delete requires an empty site, and "Delete if empty" silently does nothing otherwise).
- **Why it matters:** an abandoned "Save and start check" always leaves an empty check behind.
- **Fix:**
  - Add Delete asset (confirm with check and photo counts; one transaction that also removes files and revisions) and Delete check (confirm).
  - Delete the file with the photo row, behind a confirm dialog.
  - Show a reason in the site dialog.
  - Optionally auto-delete a check that is still empty when leaving it.
- **Confidence:** Read in code.

**M12. The APK is 57 MB, about 75% avoidable.**
- **Where:** `app/build.gradle.kts:36` (`isMinifyEnabled = false`), plus `material-icons-extended`, plus ML Kit for all ABIs.
- **What's wrong:** 22 MiB of x86/x86_64 OCR libraries (emulator-only) ship to the phone. The dex is 45 MiB uncompressed.
- **Fix:**
  - `ndk { abiFilters += listOf("arm64-v8a") }`.
  - R8 with resource shrinking, plus keep rules for the engine's serializable classes.
  - Replace `material-icons-extended` with `material-icons-core` plus the few icons used.
  - Smoke-test the minified build. Expected size about 15-18 MB (estimate).
- **Confidence:** Confirmed (sizes measured).

**M13. The "offline" app ships with INTERNET and ACCESS_NETWORK_STATE, merged in from ML Kit.**
- **Where:** the shipped manifest (the source manifest declares none). APP-SPEC §1 says "no network permission needed".
- **Fix:** add `tools:node="remove"` for both permissions, then confirm OCR works in airplane mode.
- **Confidence:** Confirmed that the permissions are in the APK. What ML Kit actually sends is unverified.

**M14. OCR decodes the full-resolution photo, catches only `Exception`, and never closes the recognizer.**
- **Where:** `Photos.kt:55-64`.
- **What's wrong:** a 12 MP decode is about 48 MB, and `OutOfMemoryError` is not an Exception, so it crashes the app.
- **Fix:**
  - Sample down to a 2,000-2,500 px long edge and apply EXIF rotation.
  - Catch `Throwable`.
  - Keep one recognizer and close it.
  - Run on `Dispatchers.Default`.
  - Keep the full ML Kit `Text` result with bounding boxes, not just `.text`. Request R3 in section 5 needs the boxes.
- **Confidence:** Read in code.

**M15. Number inputs use `KeyboardType.Number`, commas are dropped, and bad text silently stores null.**
- **Where:** `FieldInputs.kt:51-79`; also `SitesScreens.kt:110`, `LibraryScreens.kt:145`, `PtScreen.kt:57-64`, `Charts.kt:208-228`. `AssetScreens.kt:243` correctly uses `Decimal`.
- **What's wrong:**
  - Some keyboards show no "." key.
  - "12,5" becomes "125".
  - "1.2.3" shows in the box while the stored value is null.
- **Fix:** use `KeyboardType.Decimal`; map "," to "."; allow one leading "-" and one "."; show `isError` with "Not a number".
- **Confidence:** Read in code. Keyboard behaviour is unverified on Jake's phone.

**M16. With edge-to-edge (target 35) and no `imePadding`, the keyboard can cover the field being typed.**
- **Where:** `MainActivity.kt` `enableEdgeToEdge()`; all Scaffolds and LazyColumns.
- **Fix:** add `Modifier.imePadding()`, or `contentWindowInsets = WindowInsets.safeDrawing`. Test on Android 15.
- **Confidence:** Unverified (not run).

**M17. Per-component and per-instance asset values are broken.**
- **No `compressor_make` field** (`AssetScreens.kt:71-75`). The Copeland overlay auto-applies only when the unit make is Copeland.
- **List values break overlay matching.** A per-instance `compressor_model` list is stringified to "[ZP25…, ZP25…]" (`Overlays.kt:30-31`), so Copeland items are scoped OUT. Confirmed.
- **Prefill skips list values** (`Repo.kt:156-160`), so compressor 2's RLA is never prefilled.
- **"Update asset" overwrites the array.** On compressor 2 it replaces `[32.1, 28.0]` with one number, so compressor 1's limit is lost (`CheckScreen.kt:168-177, 270-281`; `Repo.kt:123-136`). The "differs" test compares a list with a scalar, so the button always shows.
- **Fix:**
  - Add `compressor_make` and `compressor_model` fields.
  - Match any list element for status; use the instance's element for scope.
  - Prefill `field[n]` from element n.
  - Update only index n.
- **Confidence:** Confirmed for scope; the rest read in code.

**M18. Repeat "−" does nothing once the last instance has any value.**
- **Where:** `CheckEngine.kt:73-83` (`max(default, fromValues, 1)`); `CheckScreen.kt:160`. The stale values stay in the report and feed rules.
- **Fix:** confirm "Remove Circuit 2 and its N readings?" and clear the `[n]` keys.
- **Confidence:** Confirmed.

**M19. "Possible causes" merges circuits with no attribution.**
- **Where:** `CheckEngine.kt:350-355`; `Report.kt:136-141`. Circuit 1 low charge plus circuit 2 overcharge gives "Undercharge / leak, Overcharge, …".
- **Fix:** rank per instance and prefix "Circuit n:".
- **Confidence:** Confirmed.

**M20. Every computed blank shows the same "Calculated when its inputs are filled" message.**
- **Where:** `CheckEngine.kt:145-153`; `Compute.kt:52`; `CheckScreen.kt:247`. Out of chart range, an unknown refrigerant and a wrong arity all look like missing inputs. §7.2 asks for "out of chart range".
- **Fix:** return a reason with the result.
- **Confidence:** Confirmed.

**M21. OCR: false positives, a buried entry point, no field pick on shared labels, no revision reason, and no make detection.**
- **False positives (confirmed):**
  - "SER. NO. 123" gives model/serial "NO.".
  - ABB "U1 3~ 380...480 V" gives volts = 1.
  - "RPM 1,760" gives 1.760.
  - R-1234yf gives "R-123".
  - "40VA 24V" gives VA = 24.
- **Where the code is:** `Ocr.kt:13-14, 31, 37, 48, 49, 51`.
- **Entry point:** OCR runs only from Edit asset (`AssetScreens.kt:170-181`). The asset screen photo strip and check photo fields don't offer it, and an existing photo can't be re-read.
- **Shared labels:** one "FLA" line pre-ticks the same value for every FLA key (`Ocr.kt:20-43`; `AssetScreens.kt:249`).
- **Revision reason:** accepted values are saved as "edited on asset screen", not "OCR from photo <id>" (APP-SPEC §10).
- **Fix:**
  - Locale-aware thousands separators; take `after` from the regex match end; skip "NO." tokens.
  - Refrigerant suffix `[A-Z]{0,2}(\([A-Z]\))?`, preferring the longest library id.
  - Single-letter keys need numeric context.
  - Make lookup against overlay makes plus aliases.
  - Multi-key proposals get a radio pick with no default.
  - Pass the revision reason through.
  - Request R3 in section 5 (tap-to-select) replaces most of the auto-matcher's risk.
- **Confidence:** Confirmed (probes) and read in code.

**M22. Failed pass/fail items never appear as flags.**
- **Where:** `CheckEngine.kt:250-262` (`flags()` skips non-numeric values at :258); `Report.kt:121-132`. A "FAIL" contactor shows under Readings but not in Flags, the header counts or `topFlags`. With Readings toggled off, it vanishes from the report.
- **Fix:** add fails as alert flags (or a per-field `fail_severity`), print "- label: FAIL", and count them in the header. Pairs with request R6 (fail notes).
- **Confidence:** Confirmed.

**M23. The CRAC IT-inlet A1 allowable upper limit isn't derated for altitude.**
- **Where:** `crac-crah.json:1380` (critical starts at 89.6 F).
- **What's wrong:** ASHRAE derates A1/A2 allowable max dry bulb by 1 C per 300 m above 900 m. At 5,000 ft that gives about 85.8 F.
- **Fix:** compute from `setting:site_elevation_ft`. The recommended band is not derated.
- **Source:** an IBM document quoting ASHRAE (footnote 3). The ASHRAE book itself was not read.
- **Confidence:** Value from a secondary source; calculation confirmed.

**M24. Front Range gas: there's no way to clock input, and the 20% derate text can be misread.**
- **Where:** `gh_altitude_ok` (`furnace-gas.json:1322` and copies); known issue `gh_ki_altitude`.
- **What's wrong:** Xcel supplies reduced-heating-value gas. Westminster CO's gas piping submittal sheet says 831 Btu/ft³ and that its codes "do not incorporate the use of an altitude derate factor". A 20% derate on top of that under-fires the appliance.
- **Fix:**
  - Add fields: `gh_meter_clock_s`, `gh_dial_cuft`, `gh_heating_value` (help text "Xcel Front Range about 830, confirm locally"), computed `gh_input_btuh`, and `gh_input_pct` (info).
  - Reword the help to: "Follow the manufacturer's altitude instructions and the local utility's heating value. Do not derate by lowering manifold pressure unless the manufacturer's table says to."
- **Source:** Westminster CO "Gas Pipe Plan Submittal Req 2024" (fetched). Other utilities and areas are unverified.
- **Confidence:** Read in code.

**M25. The Vertiv "HIGH HEAD PRESSURE: above 360 psig" fault code applies to every Vertiv unit, R-410A units included.**
- **Where:** `overlays/crac-crah--vertiv.json:242`. All 12 codes have `models: null`; the R-407C scope lives only in prose.
- **What's wrong:** R-410A at 110 F saturation is 366.5 psig (CoolProp), so 360 psig is a normal running head on R-410A Liebert units.
- **Fix:** scope by model, or by `asset:refrigerant eq R407C`. The R-410A switch setting is unverified.
- **Confidence:** Read in code; physics confirmed.

**M26. Capacitor discharge and DC-bus wait warnings are missing on de-energised tests.**
- **Where:** every `*_cap_meas` except `cp_cap_meas` has no safety text. `vfd.json` `dm_terminals_ok` (line 1209) and heatsink cleaning have none either.
- **Fix:**
  - Copy the `cp_cap_meas` safety string to every capacitor field.
  - Add to drive maintenance: "LOTO, wait at least 5 minutes (ABB; follow the drive label), verify UDC+/UDC- and L1-L3 to PE near 0 V".
  - Add one LOTO line to `job`.
- **Confidence:** Confirmed by script.

**M27. Coverage gaps in manufacturer overlays.**
- The York water-cooled (YK) overlay has no fault codes. The only OptiView codes are YVAM-scoped, correctly.
- Stulz has 0 codes. Navien, Carrier chillers and Yaskawa are empty. Cleaver-Brooks is thin.
- **Fix:** add YK OptiView messages, Stulz alarms and Yaskawa codes from the manuals. Until then, show "no codes loaded for this make/model".
- **Confidence:** Read in code.

**M28. Commercial boiler safety tests are thin.**
- There are no fields for: relief valve test or age, low/high gas pressure switch tests, flame-failure response, safety shutoff valve test, combustion air proving or purge, or a manual-reset high limit trip test.
- **Fix:** add a Comprehensive `boiler_safeties` section of pass/fail items with "per the manufacturer and ASME CSD-1 as adopted locally".
- **Confidence:** Read in code. The device list is from general knowledge and unverified, and CSD-1 was not read.

**M29. Chillers have no refrigerant machinery room safety step.**
- **Fix:** add monitor reading, alarm status and ventilation running in all modes, plus calibration date in Comprehensive.
- **Source:** ASHRAE 15 (not read; unverified).
- **Confidence:** Read in code.

**M30. P-H chart scaling.**
- **Flat-topped dome.** The dome stops at 150 F and is closed with a flat line, while the axis goes to 1.05 × critical pressure. The empty band above the flat line is R-22 15%, R-134a 17%, R-717 24%, R-123 52% of plot height.
- **R-123 overflow.** The dome and isotherms draw about 260 px below the canvas, over other UI. There is no `clipRect`.
- **R-717.** Enthalpy ticks every 20 Btu/lb give 37 overlapping labels, and a 220 F discharge plots off the canvas.
- **Where:** `Charts.kt:127-146`; generator `gen_refrigerants.py:22-36, 78` (tmax 150).
- **Fix:**
  - Regenerate the data with the dome to about Tc − 0.5 F plus the critical point, and extend the grid. Or leave the dome open with a "table ends at 150 F" mark.
  - Compute axis ranges from what is drawn.
  - Pick nice tick steps.
  - Add `clipRect`.
- **Confidence:** Confirmed (renders).

**M31. An asset with no refrigerant silently plots on the P-T tab's last refrigerant.**
- **Where:** `Charts.kt:90-95`.
- **Fix:** show a banner and don't draw until a refrigerant is picked. Offer "Save to asset".
- **Confidence:** Read in code.

**M32. Psych points below 32 F are dropped silently, and points above 110 F draw off the chart.**
- **Where:** `Psychro.kt:17, 78`; `Charts.kt:190, 230-234, 245`. APP-SPEC §9 says to show "out of range". A winter outdoor reading of 28/25 F gives nothing; a 125 F heating supply draws off-canvas.
- **Fix:** add saturation over ice (Hyland-Wexler; constants checked against CoolProp, listed in `work/charts.md`). Extend the range, and list skipped readings with the reason.
- **Confidence:** Confirmed.

**M33. The psych chart has no labelled wet-bulb lines and no enthalpy scale (APP-SPEC §9).**
- **Where:** `Charts.kt:268-281`.
- **Fix:** label WB lines at saturation every 5 F, add an enthalpy scale, and show the elevation and psia inside the canvas.
- **Confidence:** Read in code.

**M34. Charts aren't "tabbed within the asset, and all saved per document".**
- **Where:** `MainActivity.kt:72-73, 114-121` (charts are global tabs); `Charts.kt:201-202` (state is in memory only); the report has no chart output.
- **Fix:**
  - Add P-H and Psych tabs inside the check.
  - Persist manual points and overrides in the check.
  - Add a Charts view on the asset, with the previous visit overlaid.
  - Add an "Include charts" report toggle that renders a bitmap.
- **Confidence:** Read in code.

**M35. The P-H chart falls short of the training-website look Jake asked for.**
- **Missing:** the derived saturation points (7 state points in the reference), isotherms inside the dome, temperature labels on the dome, LIQUID / VAPOR region labels, entropy lines, and NRE/HOC bars with values under the axis.
- **Where:** `Charts.kt:121-174`; reference `field-app-handoff/reference/ph-chart-training-website.png`.
- **Fix:** add points 3', 4' and 7 with SH/SC labels; draw dome isotherms (they slope for blends, which shows glide); draw entropy lines from the shipped `shS` grid; move the NRE/HOC bars under the axis.
- **Confidence:** Read in code.

**M36. TESP = |out| + |in| is wrong when both readings have the same sign.**
- **Where:** `Compute.kt:39`; `StaticPressure.kt:62`.
- **What's wrong:** an AHU with inlet +0.10 and outlet +1.20 in. w.c. shows 1.30, but the true TESP is 1.10 (18% over).
- **Fix:** compute out − in, and warn when in > 0 or out < 0.
- **Source:** definition of ESP as outlet minus inlet static.
- **Confidence:** Confirmed by calculation.

**M37. The static pressure strip draws the "in" port after the blower, and it is display-only.**
- **Where:** `StaticPressure.kt:34-37`. The UA diagram puts the inlet port between the filter and the blower.
- **What's wrong:** there are no tap targets on the ports and no budget % on the strip (APP-SPEC §6). The budget text "supply 20%, return 20%" differs from the training sheet's "ducts combined 40%".
- **Fix:**
  - Reorder to Return, [rd], Filter, [af], [in], Furnace/blower, [out], Coil, [ac], Supply.
  - Make the ports tappable.
  - Show the drops and budgets.
  - Add units to TESP.
  - Add a gas-train diagram for manifold and inlet readings.
- **Confidence:** Read in code.

**M38. The sticky mode-chip row overflows on 360-393 dp phones and crushes the severity counts.**
- **Where:** `CheckScreen.kt:131-135`.
- **Fix:** use a segmented button with short labels, and move the counts to their own row as tappable chips.
- **Confidence:** Unverified (width estimate).

**M39. Comprehensive isn't a superset of Troubleshooting, and switching mode relabels the check.**
- **Where:** for example `fd_most_likely` `modes: ["troubleshooting"]`; `CheckScreen.kt:108-111`.
- **What's wrong:** troubleshooting-only fields include `fd_most_likely`, `ctl_calls`, `ctl_safety_open`, `pw_v_drop_start`, `gh_sequence_fail_step`, `circ_pattern`, `gh_ps_*` and `sp_tesp_no_filter`. Troubleshooting carries about 89% of Comprehensive's fields, so it isn't the narrower sheet its description promises.
- **Fix:**
  - Add `comprehensive` to those fields.
  - Make the mode chips a view filter separate from the recorded mode, or confirm on the first switch.
  - Trim Troubleshooting.
- **Confidence:** Confirmed by script.

**M40. A 150-200 field sheet has no section jump, collapse or progress, and "What to check next" sits at the bottom.**
- **Where:** `CheckScreen.kt:138-183` (flat LazyColumn); `Common.kt:95` (`SectionHeader` has no click).
- **Fix:**
  - Collapsible headers with "3/11 filled" and a severity dot. Jake asked for this directly; see request R2.
  - A Sections bottom sheet.
  - Tappable severity counts that jump to flagged fields.
  - A "Next checks (n)" FAB that opens the hints.
- **Confidence:** Read in code.

**M41. Bulk asset setup takes about 6 taps and 2 scrolls per unit, then bounces to the asset screen.**
- **Where:** `AssetScreens.kt:157-208`; `MainActivity.kt:99-103`.
- **Fix:**
  - Pin Save in a bottom bar.
  - Return to the site after saving.
  - Add "Save and add another".
  - Put identity fields first and collapse the rest.
  - Suggest the next tag.
  - Add "Duplicate asset".
- **Confidence:** Read in code.

**M42. Help text and the "why flagged" text are cut at 2 lines with no ellipsis.**
- **Where:** `FieldInputs.kt:184`; `CheckScreen.kt:268-269`. 68 of 209 help texts and 77 of 205 target texts are longer.
- **Fix:** add an ellipsis and tap-to-expand; show the band text first.
- **Confidence:** Confirmed by count.

**M43. Sunlight readability.**
- **Contrast:** the WATCH chip (white on #F9A825) is 1.97:1; the ALERT chip (white on #EF6C00) is 3.08:1; `secondary` #B8860B text is 3.17:1.
- **Missing:** a high-contrast theme, a theme toggle, and keep-screen-on.
- **Theme flash:** `themes.xml` uses a dark parent.
- **Where:** `Common.kt:49-55` (severity colours) and `Common.kt:39-47` (theme). [Corrected in the second pass: this line first read `Common.kt:163-201`, but the file has 127 lines. See WORKFLOW-REVIEW.md §10.]
- **Fix:**
  - Black text on amber.
  - #B23C00 with white for ALERT.
  - Text colours of 4.5:1 or more.
  - 14 sp minimum body text.
  - A theme setting with a high-contrast option.
  - `keepScreenOn` while a check is open.
  - A light splash parent.
- **Confidence:** Contrast computed; sunlight behaviour unverified.

**M44. There's no Next key between readings.**
- **Where:** `FieldInputs.kt:59-70`.
- **Fix:** `ImeAction.Next` with `moveFocus(Down)` plus bring-into-view.
- **Confidence:** Read in code.

**M45. "+ New check" can't choose a sheet; one asset is locked to one document type.**
- **Where:** `AssetScreens.kt:93-106, 329`.
- **What's wrong:** APP-SPEC §3 asks for a template picker filtered by `equipment_types`. Without it, an imported model-specific sheet with its own id can't be used on an existing asset.
- **Fix:** list the matching bases with the asset's own sheet pre-selected.
- **Confidence:** Read in code.

**M46. There's no in-app way to request a new sheet or refrigerant.**
- **Where:** `LibraryScreens.kt:86` (static text).
- **Fix:** "Request a sheet for this unit" builds a share package (data tag photos, OCR text, asset fields JSON, sheet id/version, note) through FileProvider (`cache-path exports/` is already declared).
- **Confidence:** Read in code.

### Low

Short entries. Full detail is in the work files.

- **L1. Import robustness** (`Repo.kt:202-232`, `LibraryScreens.kt:57-62`):
  - a zip with an overlay before its base fails;
  - imported references can't correct bundled ones (`putIfAbsent`), and duplicate ids are ignored silently;
  - `lastPathSegment` gives names like "document:1234";
  - files are read on Main with no size cap;
  - the library reloads after every file in a zip.
- **L2. Elevation "5,280" is silently ignored.**
  - Where: `SitesScreens.kt:115`, `LibraryScreens.kt:144`, `PtScreen.kt:43` (falls back to 0 ft). The P-T hint at `PtScreen.kt:86` is wrong when the gauge setting is off.
  - Fix: strip commas and show an error state.
- **L3. Double-tapping Save runs the save twice.** "Save and start check" makes two checks (`AssetScreens.kt:151-155, 204-205`; `SitesScreens.kt:115-118`).
- **L4. Performance is fine now.** About 2.4 ms per keystroke on the JVM for the largest sheet; expect 5-20x on a phone. Cheap wins: load the library once (`MainActivity.kt:58`), and parse templates off Main.
- **L5. Latent crashes with imported data:**
  - an empty `equipment_types` list hits `.first()` (`AssetScreens.kt:148,161`);
  - unparseable stored JSON after an engine update;
  - duplicate field ids across two applied overlays.
- **L6. CI hygiene:**
  - the "latest" tag doesn't move;
  - no lint step;
  - actions are pinned by tag, not SHA;
  - no APK checksum in the release.
- **L7. Small correctness items:**
  - `saveAsset` isn't in a transaction;
  - `topFlags` omit the instance;
  - the WebView leaks in `ReportScreen.kt:98,124-125`;
  - Mark complete doesn't lock the sheet;
  - an existing asset can switch sheets with no warning.
- **L8. `allowBackup="true"` with no rules.** Customer contacts go to Google backup, and the 25 MB quota stops the backup once photos exceed it. Decide on purpose: either turn it off and rely on H1, or exclude photos.
- **L9. Report details:**
  - flags lack target text (`Report.kt:131`);
  - numbers depend on locale (`Report.kt:40, 157`);
  - section order differs from the §11 table.
- **L10. Engine leftovers:**
  - `Computer.call` has no `table_lookup_2d` branch; it works only through `CheckEngine.kt:146`, so direct UI calls would get null;
  - `TemplateMerge` (`Validator.kt:169-202`) is dead code that disagrees with `Overlays.merge`; delete it;
  - the item-scope fallback uses the first overlay's keys.
- **L11. Superheat target assumes TXV when the metering device is empty** (`ce_sh` 8-12 F). Show an "enter metering device" info target first.
- **L12. Data notes:**
  - R-454B follows CoolProp and Daikin, but Chemours' Opteon XL41 table differs by up to about 1% (0.6 F bubble). Disclose this in the accuracy note.
  - The `tsat_F` metadata in R-410A and R-507A doesn't match its rows. The app doesn't read it.
  - `has_glide: true` on R-507A and R-513A is cosmetic.
  - R-1233zd(E) and R-514A aren't bundled.
  - `chc_sc` uses discharge pressure.
- **L13. Golden test:** R-454B glide is expected at 1.6 F with tolerance 1.2, but the real value is 2.68 F (`GoldenTest.kt:28-29`); set 2.7 ± 0.3. Phase-1 golden cases are hand-copied, not read from `golden-cases.json`.
- **L14. Drive output limit is fixed at the 5,000 ft derate** (`vfd.json:893`, 95%). Compute 100 − max(0, (elev_m − 1000)/100).
- **L15. Refrigeration sheet carries AC charging rules** (`refrigeration-walkin-reachin.json:1704, 2088`): a Title 24 AC tolerance for cap tubes, and an AC 8-12 F fallback. Make both info targets.
- **L16. `ce_sh` falls back to compressor suction pressure without saying so.** It reads high by the line drop. Label it.
- **L17. Live-voltage fields carry a dead-test reminder** (`pw_v_l1_l2` safety). Replace it with live-work PPE text, and move live-dead-live to the de-energised tests.
- **L18. Comprehensive omits a few Troubleshooting readings:** `pw_v_drop_start`, `cp_contactor_drop`, `gh_ps_*`, `pi_v_drop_start`, `sp_tesp_no_filter`.
- **L19. Boiler templates reuse furnace-only help and choices:** the blower-delay sequence text, and Lennox board choices on boilers.
- **L20. Value notes:**
  - `cb_co_airfree` attributes "air-free" to Lochinvar, which its text doesn't say;
  - the air-cooled chiller uses a water-cooled 5 F approach (unverified for air-cooled);
  - the steam watch threshold starts at 2 psig;
  - the Copeland megger 0.5 MΩ value stays secondary.
- **L21. P-T screen:**
  - headers are misaligned (`PtScreen.kt:91, 98-99`);
  - vacuum shows as negative psig instead of inHg;
  - there's no ± button.
- **L22. The P-H tab has no manual cycle entry** (`Charts.kt:116`).
- **L23. Polish:**
  - natural sort for tags (RTU-2 before RTU-10);
  - asset search inside a site;
  - the nameplate card pushes "+ New check" below the fold;
  - check rows show a raw template id and version;
  - the ⓘ button is 36 dp wide;
  - the report action is an unlabeled icon;
  - ChipChoice clears on a second tap (a gloved double-tap erases the choice);
  - offer ranked causes as chips for Most likely fault;
  - the merge log is stored but never shown;
  - "offer" overlays are never prompted;
  - overlay check fields lack the "model not entered" flag;
  - revision history shows only key names.
- **L24. Practice, secondary and training-sheet targets flag at full severity** (for example `ctl_load_pct` at 130% gives ALERT). That's by design, but the README should say so.
- **L25. Large subcooling deviation flags only watch.** SC −2.6 F against a 10 F design, with bubbles in the sight glass, gives watch (`severity_when_out: watch` on `cl_sc`). Consider escalating on a large deviation. This needs a source; unverified.
- **L26. The repo README's printable PDFs aren't in the APK.** There is no in-app access to the PDFs, and their order is O > C > T, the reverse of what Jake asked for. The handoff README asks Jake whether to flip it.

---

## 4. Spec gaps (from the feature matrix)

Full matrix: `work/spec-coverage.md`, section 1. Items that are not Done:

| Item | Status | Gap |
|---|---|---|
| J1 Checklists for all systems | Partial | No ductless mini-split/VRF, water-source HP, MAU/DOAS, unit heaters, standalone tower/pumps, ERV/HRV, exhaust fans, ice machines or evaporative coolers. Split systems with two units are modelled as one unit (section 6). |
| J2 Manufacturer add-ons | Partial | 11 overlays are stubs; the AHU has none (M27). |
| J3 Printable PDFs | Diverges | Order is O > C > T (L26). |
| J5 Data tag OCR | Partial | M21, plus requests R3 and R5. |
| J6 Troubleshooting database | Partial | H7. |
| J11 Asset auto-created on first sheet save | Diverges | The asset is written before the check, and backing out leaves an empty asset (M11). |
| J15/J16 Asset info on each document; edit asset from a sheet | Partial | H9. |
| J17 Keep old logs after an asset edit | Partial | C2. |
| J18 One scrolling sheet, T > C > O | Diverges | Mode chips filter one list. Backfill works. Ask Jake whether chips are acceptable, or add an "All" view. |
| J20 Operational with condition assessment | Partial | H13. |
| J22/J25 Request a new sheet or refrigerant | Missing | M46. |
| J24 P-H chart | Partial | H14-H16, M6, M30, M35. |
| J26 Psych chart in the asset, saved per document | Partial | H17, M32-M34. |
| J29 VFD-driven motors tied in | Mostly missing | H10. |
| J30 Static pressure visual aids | Partial | M37. |
| J31 As many readings as possible | Partial | No custom "Other reading" group (label, value, unit). |
| J32 Offline | Diverges | INTERNET permission (M13). |
| SPEC §2.5 `photo.ocr_applied` | Missing | Needed for R3 and M21. |
| SPEC §3 New check template picker | Missing | M45. |
| SPEC §12 Strict schema validation; ask before replacing | Missing | M8, M9. |
| SPEC §12 Export and backup | Missing | H1. |

---

## 5. Jake's new requests (2026-12-06)

His words, as written:

> Add the dev panel from other projects, request addtional information if needed to replicate (health fitness app best example of dev panel)
>
> Make all "headers" collaspable, default expanded.
> can we work on OCR with the pictures? i want to be able to click on a line to populate that text field? so click on model field: click camera icon which opens the exisiting data tag and OCT highlights the text i can select.
>
> some split systems will have 2 data tags (indoor and outdoor) as well as 2 items to troubleshoot/pm (indoor unit, outdoor unit) for split systems, its most often a furnace and condenser, a heat put can sometimes be a furnace/condenser, but often a fan coil unit/condenser. refrigeration would be evaporator/condensor. etc YOU DUET Can do a review to add for that. to update the files as such.
>
> cant zoom in on  saved datatags
>
> on items with pass | fail | NA, add a text field for fail for specific notes, if left blank than handle as is.

Notes for the app project, one per request:

**R1. Dev panel, modelled on the one in his health/fitness app.**
- This review hasn't seen that app, so what its dev panel contains is unknown here.
- **Action for the app project:** ask Jake for screenshots or a list of what his health/fitness app's dev panel shows and does, or for access to that project's code. Then match it.
- Candidates that fit this app, to offer him (not taken from the other app):
  - build info: versionCode, commit, signing certificate fingerprint (makes C1 visible);
  - DB stats and schema version;
  - library contents with versions and bundled-vs-imported;
  - the overlay merge log;
  - raw values JSON for the open check;
  - an engine trace (which target and band matched each field, and why a compute is blank, see M20);
  - raw OCR text with boxes;
  - a "force backup now" button;
  - an error log with export.
- Put it behind a hidden gesture or a Settings toggle.

**R2. All headers collapsible, expanded by default.**
- **Scope:** check sections, the hints panel, known issues and notes, asset-form groups, settings groups, and the report preview blocks if useful.
- **Implementation:** a clickable `SectionHeader` (`Common.kt:95`) with a chevron; collapsed ids in `rememberSaveable`, persisted per check so they survive a reopen. Default is expanded, per his words.
- **Header contents:** "filled/total" and a severity dot, so a collapsed section still shows whether it needs attention (M40).
- Collapsed sections must not hide flags. The header counts carry them.

**R3. OCR tap-to-select from the existing data tag photo.**
- **His flow:** tap the Model field, tap its camera icon, the saved data tag photo opens with the OCR text highlighted, and tapping a line fills Model.
- **Implementation:**
  - Keep ML Kit's full `Text` result (blocks, lines, elements with bounding boxes and the rotation used), not just `.text`. Today `Photos.kt:59` keeps only `it.text`, and the viewer shows `ocrText.take(400)`.
  - Store the result per photo (a new column or a JSON sidecar) so it isn't re-run, and add `ocr_applied` (SPEC §2.5).
  - Viewer: full screen with pinch-zoom and pan (shared with R5). Draw boxes mapped from image to view coordinates, accounting for EXIF rotation and scale.
  - Tap a line to select it. Tap more words to join them. Long-press for word-level selection.
  - Show the selected text in an editable preview, then "Fill Model". For number fields, parse the number and strip units (handle "1,760", ranges like "380...480 V", and "208/230", see M2 and M21).
  - Put the camera icon on every asset field and on every `asset_link` field inside checks.
  - With no photo yet, the icon takes one first. With several tag photos (split systems, compressor tags), show a picker labelled by component (section 6).
  - Accepted values write an asset revision with reason "OCR from photo <id>" (SPEC §10).
  - Keep the auto-matcher as an optional "suggest all" step with the M21 fixes, but tap-to-select should be the main path, because it avoids wrong-key guesses.

**R4. Split systems: two data tags and two units.** See section 6.

**R5. Saved data tags can't be zoomed.**
- **Where:** `Photos.kt:109-121`. The viewer is an `AlertDialog` with `AsyncImage(fillMaxWidth)` and no gestures.
- **Fix:**
  - A full-screen viewer with pinch-zoom, pan, double-tap zoom and rotate, through a transformable modifier or a zoomable-image library.
  - Load a large enough decode (Coil `size(Size.ORIGINAL)` or subsampling) so text stays sharp when zoomed.
  - The same viewer hosts R3.
  - Add a delete confirm while there (M11).

**R6. A notes field when a pass/fail/NA item is set to Fail.**
- **Where:** `CheckScreen.kt:259`: `"passfail" -> ChipChoice(listOf("pass" to "Pass", "fail" to "Fail", "na" to "N/A"), ...)`.
- **Fix:**
  - When the value is `fail`, show an optional one-line text field under the chips.
  - Store it generically, with no template change, for example under `"<fieldId>[n]__note"` in the values map or in a separate notes map.
  - Blank: report and flags behave exactly as now.
  - Filled: the report prints "label: FAIL (note)".
  - Combine with M22, so failed items appear in Flags with their note, and with H7, so fails can trigger "what to check next".
  - Keep the note if the value changes away from fail and back. Don't print it unless the value is fail.

---

## 6. Split systems: design review (two data tags, two units)

### Pairings to support

| System | Indoor unit | Outdoor unit |
|---|---|---|
| Split AC with gas heat | Gas furnace | Condenser |
| Dual-fuel heat pump | Gas furnace | Heat pump |
| Heat pump with air handler or fan coil | Air handler / fan coil (often electric heat) | Heat pump |
| AC with fan coil | Fan coil | Condenser |
| Refrigeration | Evaporator / unit cooler (one or more) | Condensing unit |

Other pairings worth covering with the same model, not raised by Jake:
- a DX split AHU with a remote condensing unit;
- a CRAC with a remote air-cooled condenser or drycooler;
- a ductless mini-split, with one outdoor unit and one or more heads (not covered at all today, J1).

### How the app handles it today
- **One asset is one sheet**, with one tag, make, model, serial and refrigerant (`Db.kt:35-51`). Photos and OCR belong to that one asset, and overlay matching uses its one make.
- **`split-ac-hp.json` describes itself** as "Outdoor condensing unit or heat pump with an indoor furnace or air handler". It has indoor power (`pi_power`), indoor volts/phase/MOCP asset fields, the indoor blower, electric heat and filters. But it has:
  - no indoor make, model or serial;
  - no gas heat section;
  - no second data tag.
- **A furnace plus condenser today** is either:
  - two unlinked assets (the furnace sheet plus the split sheet), which duplicates static, blower and filters, since both templates have `static`, `blw_motor` and `filters`, and splits the refrigerant and airflow diagnosis across two checks; or
  - one split asset with no gas heat checks.
- **`refrigeration-walkin-reachin.json`** covers the condensing unit and evaporator in one sheet with one make. A Heatcraft unit cooler on a Copeland condensing unit can only match one manufacturer overlay.
- **Overlay matching per component** exists only through `match_asset` keys (`drive_make`, `compressor_make`), and `compressor_make` has no input field (M17).

### Recommended model: one system asset with typed components
One asset row in the site list stands for the system (for example "AC-1"). It holds two or more **components**, each with its own identity:
- **role:** indoor or outdoor; for refrigeration, evaporator or condensing unit;
- **type:** furnace, air handler, fan coil, condenser, heat pump, evaporator, condensing unit;
- **make, model, serial, own tag** (optional; commercial sites often tag "AHU-1" and "CU-1" separately);
- **data tag photos and OCR;**
- **nameplate attributes:** volts, MOCP, FLA/RLA, and so on;
- **revision history.**

Refrigerant belongs to the system and is shown on the outdoor unit.

Why this rather than two linked assets:
- The refrigerant circuit, static pressure, split, superheat and subcooling diagnosis spans both boxes, and the call is done as one job. One check matches the work and gives one report.
- Each box still gets its own data tag, OCR, make for overlays, and serial history.
- Replacing one box ("condenser replaced 2027-05") becomes a component revision. Old checks keep the old component through the C2 snapshot fix.

The alternative is linked assets (`system_id` or `parent_asset_id`) plus a "system check" that spans two assets. It keeps the current one-asset-one-sheet model, but needs a check that references several assets and merged reports. That is more app work for the same result, though it does fit H10 (VFD linked to its unit). If the app project prefers it, the data changes below still apply.

### Changes, by layer

**Template data (handoff project; a separate task, see the end of this section):**
- Add a `components` declaration to the template schema, for example:
  ```json
  "components": [
    {"role": "outdoor", "label": "Outdoor unit", "types": ["condenser", "heat_pump"]},
    {"role": "indoor", "label": "Indoor unit", "types": ["furnace_gas", "air_handler", "fan_coil"]}
  ]
  ```
  For refrigeration, the evaporator role takes `repeat: count_from_asset` for multiple unit coolers.
- Add `component: "<role>"` on `asset_fields` and on sections. Sections without it are system-wide: job, static/airflow, refrigerant circuit, pattern, steps, findings.
- Namespace component asset keys, for example `outdoor.make`, `indoor.model`, `indoor.fla`. Map the existing `indoor_volts_min`, `indoor_volts_max`, `indoor_phase`, `indoor_mocp` and `blw_fla` onto the indoor component.
- Restructure `split-ac-hp` to be component-aware:
  - an `indoor.type` choice;
  - bring the furnace gas heat sections in from `furnace-gas` with `show_if asset:indoor.type eq furnace_gas`;
  - electric heat shown for air handler and fan coil;
  - heat pump sections shown for an outdoor heat pump.
  
  Keep `furnace-gas` standalone for furnace-only jobs.
- Make `refrigeration-walkin-reachin` component-aware: condensing unit (compressor, condenser fan, head pressure control) and evaporator(s) (evaporator fan, defrost, box).
- Overlays: allow `match_asset.make: ["indoor.make"]` or `["outdoor.make"]`, so a Carrier furnace overlay applies to the indoor unit and a Lennox or Copeland overlay to the outdoor unit. Known issues and notes then resolve per component (fixes the H5 pattern for components).
- Update the printable PDFs for the split and refrigeration sheets, with indoor and outdoor nameplate blocks.

**App:**
- **Storage:** a new `asset_component` table (id, assetId, role, index, type, tag, make, model, serial, attrsJson, currentRevision), or a components JSON on the asset. Needs a Room migration (H2). Asset revisions snapshot all components (C2).
- **Asset screen:** one card per component, each with its own data tag strip, OCR (R3), Edit and "Replace unit" (which starts a new component revision with a reason).
- **Site list row:** system tag on top, then "Carrier 59SC5A060 / Carrier 24ACC636".
- **New check:** "This visit covers: Both / Indoor only / Outdoor only". This hides the other component's sections, for example furnace only in winter. Suggest asking Jake whether he wants this.
- **Check screen:**
  - collapsible component headers ("Indoor unit · Carrier 59SC5A060 · s/n …"), expanded by default per R2;
  - system-wide sections stay unlabeled;
  - the H9 asset card shows both components.
- **Report:** the asset line lists both ("Indoor: Carrier 59SC5A060 s/n X · Outdoor: Carrier 24ACC636 s/n Y · R-410A"). Readings are grouped under Indoor / Outdoor / System.
- **OCR (R3):** the photo picker is labelled by component, and a tapped value fills that component's field.
- **Overlay apply:** run matching per component. Header chips show which unit each add-on came from.
- **Multiple evaporators or mini-split heads:** components repeat, and readings repeat per head, using the existing `repeat` mechanism.

**Migrating existing data:**
- An existing `split-ac-hp` asset: current make, model and serial become the **outdoor** component, because the template's nameplate fields are outdoor-centric (compressor, condenser fan). Add an empty indoor component. This is an inference; confirm with Jake before shipping.
- Two existing assets that are really one system (a furnace asset plus a split asset): offer "Combine into one system" on the site screen. Don't auto-merge.
- A walk-in asset: current make, model and serial become the condensing unit; add an empty evaporator.

### Questions for the app project to put to Jake
1. Does he tag split systems with one tag or two (for example "AC-1", or "FURN-1" plus "COND-1")? This decides what the site list shows.
2. Does he want to start a check on just one unit of a pair (furnace only in winter)?
3. On refrigeration jobs with several unit coolers on one condensing unit, does he want each evaporator as its own repeat instance with its own readings? The recommendation assumes yes.

**Separate task:** updating the handoff template files themselves (the `components` schema, the `split-ac-hp` and walk-in restructure, the PDFs) is a job of its own, outside this review. Jake's words for it: "YOU DUET Can do a review to add for that. to update the files as such."

---

## 7. Good, keep

- **Refrigerant data accuracy:**
  - All 15 bundled refrigerants match CoolProp 8.1.0 within 0.025% (worst case R-123), interpolation error under 0.001 F, superheat grid within 0.27 Btu/lb worst case.
  - Bundled data is byte-identical to the newest handoff.
- **Saturation rules:** superheat uses dew and subcooling uses bubble, everywhere. Glide is handled on the dome, in computes and on P-T.
- **Altitude:**
  - ASHRAE standard-atmosphere conversion (12.228 psia at 5,000 ft); `altitude.json` agrees within 0.0005 psi.
  - Default elevation 5,000 ft, shown on the check.
  - Vacuum psig entry works.
  - The P-H axis is honestly in psia, and the readout converts back.
- **Psychrometrics at site pressure:** agree with HAPropsSI at 84.31 kPa (RH ±0.03%, WB ±0.03 F, DP ±0.05 F, enthalpy within 0.1 Btu/lb). The chart is really redrawn at site pressure.
- **Tables and formulas:**
  - The Title 24 target split table matches the source in all 28 sampled cells, with nearest-point rounding and blank-cell handling.
  - NEMA unbalance, BPI draft, B&G fill and relief, transformer load, resistive amps formula, and DC bus with its caveat are all correct.
  - Flue CO bands match BPI 2012, including their edges.
- **Status honesty:**
  - Every target carries a status and a ref.
  - Unverified or conflicting targets are capped at watch (`CheckEngine.kt:243`).
  - Manufacturer targets without numbers never flag.
  - Causes are labelled "not a diagnosis".
  - The report's "Most likely fault" comes only from the tech.
- **Values and backfill:**
  - One value store per field id, so backfill across modes works. Every Operational field is visible in Troubleshooting in all 12 templates, and switching modes never deletes.
  - Nulls never count as 0.
- **Check stability:** each check stores the template and overlay JSON it started with, plus its elevation. Asset revisions are written on every change and only need reading (C2).
- **Overlays:**
  - The engine is a faithful port: glob, model prefix, version, merge, table lookup, fault lookup; all 44 phase-2 golden cases pass.
  - Fault codes are scoped by model with `applies_to_text`, for example the York YVAM thresholds "do NOT apply to YK".
- **Content:**
  - No wrong fault code meanings found in the spot checks. Carrier 48TC IGC, Heatcraft Beacon II and the Viessmann recall were confirmed against manufacturer documents.
  - Incoming power and 24 V control checks are on every template in all three modes.
  - Flame current is keyed to the control model.
  - Nameplate-relative voltage, MOCP and temperature rise targets.
  - Altitude-aware VFD notes; Copeland "never megger under vacuum"; the Rheem R801T "not above 2,000 ft" known issue.
- **OCR and permissions:**
  - The OCR model is bundled, so it runs offline with no Play Services download.
  - The OCR review never writes without acceptance.
  - No runtime permissions are needed, and the FileProvider is not exported.
- **Report mechanics:** toggles cover everything Jake listed, plus asset, flags and causes, and are remembered. Copy, Share and Print/PDF work in two taps. The "Short" and "Readings only" variants come out clean.
- **Workflow basics:**
  - A site needs only a name, and site search works.
  - Asset rows show the tag, then make/model and serial, newest check first, with "+ New check" on top.
  - Autosave runs at 500 ms.
- **CI:** versionCode comes from the run number, so it always increases. minSdk 26 with v2 signing is fine.

---

## 8. Tests to add

1. Band-edge golden cases for every banded target (C3).
2. Asset revision integrity: log a check, edit the asset (refrigerant, volts, add `drive_make`), reopen it; the values, flags and header are unchanged (C2). The engine half can be a JVM test today.
3. Room migration tests with `MigrationTestHelper` (H2).
4. A backup round trip (H1).
5. Recreation of the asset form with a photo taken (H3).
6. Autosave on back gesture, and mode-chip racing (H4).
7. Notes visibility with alias makes and `match_asset` keys (H5).
8. Report text golden tests (H8).
9. Validator negative cases (M8).
10. P-H cycle points: missing readings, near-dome, off-grid, chillers (H15, H16, M6).
11. Psych at or below 32 F.
12. Per-instance asset lists for scope, prefill and update (M17).
13. A minified release smoke test (M12).

## Appendix: detail pack

All files are in `field-app-review/work/`:

| File | Contents |
|---|---|
| `app-code.md` | Android code, data safety, build, APK facts |
| `engine-logic.md` | Engine, Validator, report and OCR logic, with probe tests |
| `data-accuracy.md` | CoolProp comparisons, a 40-item spot-check log of targets and rules |
| `content-values.md` | Checklist steps, safety items, overlays, about 46 values checked |
| `charts.md` | P-H, psych, P-T and static pressure, plus the image index |
| `workflow-ux.md` | Tap walkthroughs, the full generated report, UX findings |
| `spec-coverage.md` | Full feature matrix against Jake's request and both APP-SPECs |
| `charts/` | 38 PNG renders (phone and tablet, light and dark, CoolProp overlays) |

Note on line numbers: the photo viewer and camera lines in this file were re-checked against the source (`Photos.kt:55-64, 71, 93, 109-121`). `work/workflow-ux.md` cites Photos.kt lines above 122, which don't exist; use the lines given here.
