# Field Checks (hvac-field-app)

Personal, sideloaded Android app for HVACR field work: sites → assets → checks (Troubleshooting / Comprehensive /
Operational on one shared sheet), live flags against sourced normal values, "what to check next" hints, a short
copy/print report, P-T (site elevation and sea level side by side), P-H and psychrometric charts, data-tag photos with
on-device OCR, manufacturer add-ons with fault-code lookup, and import of new sheets/refrigerants without a rebuild.
Works fully offline.

## Install on the phone

Open the **latest** release on the phone (Releases → "Field Checks (latest build)"), download `field-checks.apk`,
and allow installs from the browser when Android asks. Each push to `main` rebuilds it.

Updates install over the old version only if every build is signed with the same key. See
`/mnt/project-files/signing/README-signing.md` in the Claude project for the four repository secrets to add
(FIELDAPP_KEYSTORE_B64, FIELDAPP_KEYSTORE_PASSWORD, FIELDAPP_KEY_ALIAS, FIELDAPP_KEY_PASSWORD). Until they are set,
builds use a throwaway key and an update needs an uninstall first (which clears the app's data).

## Layout

| Path | What |
|---|---|
| `engine/` | Pure Kotlin engine (no Android): templates, computes, targets/flags, rules, causes, pattern tables, overlays, fault lookup, refrigerant P-T/P-H, psychrometrics, report text, import validation, OCR matching. |
| `engine/src/test` | Golden cases from the Duet handoff (phase 1 and phase 2), bundled-data validation, OCR test. |
| `app/` | Android app (Jetpack Compose, Room). |
| `data/` | Bundled sheets (`templates/`), manufacturer add-ons (`overlays/`), refrigerants, `references.json`, schemas. Packaged as app assets. |
| `docs/handoff*`, `docs/printable/` | Duet handoff specs, readable checklists, printable fill-in PDFs (master file included). |

## Build

- Engine tests anywhere with a JDK 17+: `./gradlew -PengineOnly :engine:test`
- Full APK (needs the Android SDK): `./gradlew :app:assembleRelease`. GitHub Actions does this on every push.

## Accuracy rules

Every normal value comes from a sheet target with a source id and a status (verified, secondary, training_sheet,
practice, unverified, conflicting). Unverified and conflicting targets never flag above "watch". The hints list
**possible causes from readings**, never a diagnosis; the tech's "Most likely fault" is what the report calls the fault.
