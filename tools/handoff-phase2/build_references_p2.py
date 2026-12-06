"""Build phase 2 references.json.

Run:  python3 tools/build_references_p2.py
Reads ../field-app-handoff/references.json (phase 1, never modified) and tools/research/*.json.
Writes references.json (phase 1 refs, some updated, plus one P2-* ref per research item)
and build/ref-changes.json (every phase 1 ref change, old and new, for CHANGELOG.md).

Every changed phase 1 value below is restated from a research item that has its own P2-* ref,
listed in see_also; nothing is added that a research item does not support.
"""
import copy
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p2_common as c  # noqa: E402

P1_REFS = os.path.join(c.P1, "references.json")
OUT = os.path.join(c.P2, "references.json")
LOG = os.path.join(c.P2, "build", "ref-changes.json")

# Open item number (phase 1 README "Main open items") each update belongs to.
UPDATES = {
    # ---- open item 6: safety classes -------------------------------------------------
    "R-SAFETY-CLASS": dict(item=6, status="verified",
        value="See each refrigerant file's safety_class block. All 15 bundled classes confirmed: R-22 A1, R-32 A2L, R-123 B1, R-134a A1, R-1234yf A2L, R-1234ze(E) A2L, R-404A A1, R-407C A1, R-410A A1, R-448A A1, R-449A A1, R-454B A2L, R-507A A1, R-513A A1, R-717 B2L.",
        notes="Phase 2: the 7 classes phase 1 left unverified (R-123, R-134a, R-1234yf, R-404A, R-407C, R-507A, R-717) were read in IMC Table 1103.1 as adopted by the 2021 Seattle and 2022 New York City mechanical codes, which tabulate ASHRAE 34 classes, plus ASHRAE Factsheet 1. ASHRAE 34 itself was not read (paywalled).",
        see_also=["P2-O1-O1-120"] + [f"P2-O1-O1-1{n:02d}" for n in range(1, 16)]),

    # ---- open item 4: igniter --------------------------------------------------------
    "C5": dict(item=4, status="verified",
        value="Hot surface igniter cold resistance is part-number specific; there is no reliable range by material. Manufacturer values (room temperature): Lennox EL296UHE, EL296DFE, EL296DFV(X), SL280UHNV, ML180UHE(X), ML180DFE, ML180UHV and EL180UHE: 39-70 ohm. Goodman p/n 0130F00008: 37-68 ohm (RS6612022r1/RS6612301 call it silicon carbide, RS6621301 calls the same part silicon nitride). Goodman carbide mini p/n 20165703: 30-300 ohm. Goodman GM9C80/GC9C80 120 V silicon nitride igniter: 37-68 ohm, 0.37-0.68 A at 120 V. Lennox G61MP (2004 literature, voltage-ramping SureLight): 10.9-19.7 ohm (secondary).",
        notes="Phase 2 resolution of phase 1 open item 4 (igniter): the conflict was between generic material-based charts, and the manufacturer documents show why. Lennox's own nitride igniters read 39-70 ohm on current furnaces and 10.9-19.7 ohm on the 2004 G61MP, and Goodman labels one part number both carbide and nitride with one range. Use the value printed for the exact furnace or igniter part. The generic 'nitride 11-17 ohm' and 'carbide 40-90 ohm' charts are not manufacturer values: do not use them as limits. Make-specific values are in the furnace overlays.",
        see_also=["P2-LENN-LNX-016", "P2-LENN-LNX-017", "P2-LENN-LNX-018", "P2-LENN-LNX-019", "P2-LENN-LNX-020", "P2-LENN-LNX-021", "P2-LENN-LNX-022", "P2-LENN-LNX-023", "P2-DKGD-GDM-004", "P2-DKGD-GDM-009", "P2-DKGD-GDM-022"]),

    # ---- open item 5: unverified list -------------------------------------------------
    "C7b": dict(item=5, status="verified",
        value="Manufacturer method (Goodman, verified): power off, remove the wires from the pressure switch, remove the pressure hose from the switch and connect a manometer in its place; with a call for heat and the inducer running, check across the switch with an ohmmeter. The switch should close. If it stays open, compare the manometer's negative reading with the closing point on the switch label or in the furnace's pressure switch trip-point chart: at or beyond the rating = switch defective; short of the rating = not enough draft to close it (check venting, inducer, hose, drain). Timing examples kept from phase 1: Ecoer FG7SA switch must close within 10 s of inducer start; Lennox EL180UHE within 2.5 min or the control enters a 5-min Watchguard.",
        notes="Phase 2: sourced from Goodman service manuals RS6612022r1 and RS6612301 (single-stage 92/96% furnaces) and RS6621007r2 (GM9C80/GC9C80); the same method appears for the RS6621301 80% furnaces (secondary). Other makers' trip-point values are in their furnace overlays where found. Ecoer and Modine timing sources are as in phase 1.",
        see_also=["P2-DKGD-GDM-001", "P2-DKGD-GDM-021", "P2-DKGD-GDM-008", "P2-DKGD-GDM-002", "P2-DKGD-GDM-003", "P2-DKGD-GDM-007"]),
    "C9d": dict(item=5, status="verified",
        value="Natural gas flue gas dew point about 127 F at 5% O2 (30% excess air) and 117 F at 10% O2 (Cleaver-Brooks). Return water must be below the dew point for a condensing boiler to begin condensing.",
        notes="Phase 2: replaces the unverified 'about 130 F'. Source is a Cleaver-Brooks technical paper; the value depends on excess air. Not checked against Caleffi idronics.",
        see_also=["P2-BOIL-GEN-001"]),
    "C9e": dict(item=5, status="verified",
        value="No universal design delta T; use the boiler's own table. Design rise (examples): Weil-McLain Evergreen Series 2 suggests 20 F (sizes 110/155), 25 F (220/299/300), 30 F (399); Lochinvar Knight 81-286 pump tables are built for 20, 25 and 35 F rise. High delta T / low-flow action (examples): Knight 81-286 modulates down at 55 F and turns the burner off at 60 F; Crest 751-6001 at 70/80 F; Evergreen S2 reduces firing at 50 F; Burnham MPC maximum 80 F supply-return (an operating limit, not a control action).",
        notes="Phase 2: the Knight 60 F shutdown that phase 1 asked to confirm is read directly in Lochinvar service manual KBII-SER Rev K. Each figure applies only to the models named.",
        see_also=["P2-BOIL-GEN-002", "P2-BOIL-GEN-003"]),
    "C9g": dict(item=5, status="unverified",
        value="Maximum glycol concentration and a refractometer test method: NOT found in a manufacturer source. Glycol type rules are verified but differ by maker: Lochinvar Knight 81-286 and Crest: use only inhibited propylene glycol formulated for hydronic systems, test yearly; Weil-McLain Evergreen: never automotive or standard glycol, including glycol made for hydronic systems; only fluids Weil-McLain lists.",
        notes="Phase 2: type rules sourced (see_also); concentration still unverified, so the status stays unverified. Weil-McLain's fluid list (Evergreen manual p. 92) and the Navien and Viessmann manuals were out of reach.",
        see_also=["P2-BOIL-GEN-004"]),
    "C10c": dict(item=5, status="unverified",
        value="Verified: Weil-McLain EG/PEG Series 7 and Series 5: 24 in. minimum from water line to bottom of header. Skimming new steam boilers (procedures differ by maker): Weil-McLain EG/PEG/EGH Series 5: 1-1/2 in. skim pipe, water line at the midpoint of the skim tapping, heat below steaming until the water runs clear, then steam 15 min; Burnham Independence: 1-1/4 NPT from tapping L, boil about 5 h without producing steam. Still NOT verified: Hartford loop dimension, and a main vent / steam trap test method (Weil-McLain says only 'check traps and air vents for proper operation').",
        notes="Phase 2: header and skimming now sourced (P2-BOIL-GEN-006, P2-BOIL-GEN-008). The '2 in. below water line' Hartford loop figure could not be read in a legible manufacturer figure; Burnham V-9 says only to give particular attention to the Hartford loop and to attach the equalizer to the bottom of the header. Status stays unverified because those two items are still open; the template cites the verified parts by their own refs.",
        see_also=["P2-BOIL-GEN-006", "P2-BOIL-GEN-007", "P2-BOIL-GEN-008", "P2-BOIL-GEN-009"]),
    "C10a": dict(item=5, status=None,
        value=None,
        notes_append=" Phase 2: manufacturer pressure limit settings found for specific boilers: Burnham Independence (IN3I-IN12): L404A1354 cut-out 2 psi with differential below 2 psi, or L404A1651 / L404F1367 cut-out 1 psi with 0.5 psi differential, max allowable 15 psi; Burnham V-9 commercial: PA404 Pressuretrol cut-in 3 psi, differential 2 psi (secondary, 1995 OCR manual). These replace the forum figures for those models only.",
        see_also=["P2-BOIL-GEN-010", "P2-BOIL-BUR-003", "P2-BOIL-BUR-008"]),
    "C10d": dict(item=5, status=None, value=None,
        notes_append=" Phase 2: still not found. Burnham MPC and V11H manuals cite CSD-1, but the readable pages have no test schedule; Massachusetts 522 CMR 4 lists annual external inspection only; Navien's CSD-1 form could not be downloaded.",
        see_also=["P2-BOIL-GEN-005"]),
    "B12b": dict(item=5, status="verified",
        value="Freezestat manufacturer factory settings: Honeywell L482A factory set 35 F (adjustable 35-55 F, 5 F additive differential, manual reset); Johnson Controls A11 cutout range 35-45 F, and most A11 controls used for coil protection are set and sealed at 35 F; JCI A70HA-1C1 low cutout stop sealed at 35 F (secondary). No manufacturer read recommends the commonly quoted 35-38 F band, and no AHU maker's setpoint was found: confirm against the controls submittal.",
        notes="Phase 2: the factory values are verified for those controls only. Element mounting (JCI A11): serpentine across the coil face, sloping gently downhill (max 5 deg), no kinks, last run within 6 in. of the coil bottom; trips on the lowest temperature along any 14-16 in. of element.",
        see_also=["P2-O2-O2-092", "P2-O2-O2-020", "P2-O2-O2-021", "P2-O2-O2-022", "P2-O2-O2-023"]),
    "E1c": dict(item=5, status="verified",
        value="ABB: max +/-3% of nominal phase-to-phase input voltage.",
        conditions="Read in the ACH580-31 / ACQ580-31 208/230 V ULH hardware manual supplement, Electrical power network specification; the research also lists ACS580-01. The ACH580-01 hardware manual itself was not read for this figure.",
        notes="Phase 2: confirms the figure phase 1 expected.",
        see_also=["P2-VFD-ABB-061"]),
    "E6": dict(item=5, status="verified",
        value="__E6__",
        notes="Phase 2: codes were read in ABB documents, not trade sites. The full list, with meanings and checks, is in the ABB VFD overlay (vfd--abb). Codes not found stay out of the app.",
        see_also=["__ABB_CODES__"]),
    "E3c": dict(item=5, status=None, value=None,
        notes_append=" Phase 2: re-read; the year columns of the maintenance schedule still could not be read through the fetch tool, so no intervals are given.",
        see_also=["P2-VFD-ABB-070"]),
    "E7e": dict(item=5, status="unverified",
        value="No general limits. Manufacturer examples (each verified for its models only): Schneider ATV212: motor cable over 50 m (164 ft) needs output filters; nominal switching frequency 12 kHz up to HD15M3X/HD15N4, 8 kHz HD18M3X-HD30M3X and HD18N4-HD75N4, settable 6-16 kHz. Schneider ATV630/650: frames 1-4 2-12 kHz (rated 4 kHz), larger frames 1-8 kHz (rated 2.5 kHz). ABB ACH580-31 208/230 V: raising 97.02 Minimum switching frequency requires derating; changing 97.01 does not. Danfoss FC 102: protection mode drops switching frequency to 4 kHz. Still NOT found: ABB motor cable length limits, output phase balance tolerance, bypass test procedure.",
        notes="Phase 2: status stays unverified because the general limits are still unsourced; the examples are in the VFD overlays.",
        see_also=["P2-VFD-SE-003", "P2-VFD-SE-002", "P2-VFD-SE-012", "P2-VFD-ABB-065", "P2-VFD-ABB-064", "P2-VFD-DAN-035", "P2-VFD-ABB-066"]),

    # ---- open item 4: ABB input frequency (still conflicting) --------------------------
    "E1b": dict(item=4, status="conflicting",
        value="ABB documents disagree on the lower limit: ACS580-01 hardware manual 47-63 Hz; ACH580-31 208/230 V ULH supplement and ACH580-01 product data page 47.5-63 Hz; ACH580 catalog and flyer 48-63 Hz; ACS580 flyer 50/60 Hz +/-5%. All cover a 60 Hz US supply with margin.",
        notes="Phase 2: the 47-63 Hz figure phase 1 recalled is now read in the ACS580-01 hardware manual (manualslib copy). The ACH580-01 hardware manual itself was not read. Still conflicting between ABB documents; irrelevant on a utility 60 Hz supply, matters only on generator power.",
        see_also=["P2-VFD-ABB-058", "P2-VFD-ABB-059", "P2-VFD-ABB-060"]),
    # ---- open item 4: LVCM (still conflicting) --------------------------------------
    "D11": dict(item=4, status=None, value=None,
        notes_append=" Phase 2: LVCM re-read in H-IM-CU-0926 and in three issues of H-IM-UC (Jun 2020, Jul 2020, Jun 2026): 80 F appears in H-IM-CU and the first block of H-IM-UC, 50 F in a second H-IM-UC block, unchanged since 2020. Still conflicting: use the nameplate or the unit's controller setting.",
        see_also=["P2-REFR-HC-001", "P2-REFR-HC-002", "P2-REFR-HC-003", "P2-REFR-HC-004", "P2-REFR-HC-005", "P2-REFR-HC-015", "P2-REFR-HC-021"]),

    # ---- open item 3: 208 V (still conflicting) --------------------------------------
    "A2-208": dict(item=3, status="conflicting",
        value="ANSI C84.1 208Y/120 V (read through utility reproductions that cite it: PacifiCorp, LADWP, Con Ed): Range A 197-218 V, Range B 191-220 V, service and utilization maximum. AHRI 110 (2016, and the current 2024 edition) prints 228 V as the maximum for 208 V nameplate equipment in both ranges, says its data derives from C84.1, and gives no reason for the difference. Minimums unchanged: service 197 (A) / 191 (B); utilization 191 / 184 (cord and plug) and 187 / 180 (all other).",
        notes="Phase 2: still conflicting between documents, but the C84.1 side is now clear from several reproductions; C84.1 itself is paywalled. App logic: on a 208Y/120 service flag above 218 V as above Range A and above 220 V as outside Range B; do not use 228 V as a pass limit for supply voltage. The equipment's own nameplate or IOM voltage range governs the equipment.",
        see_also=["P2-O1-O1-001", "P2-O1-O1-002", "P2-O1-O1-003"]),

    # ---- open item 1: Emerson table -------------------------------------------------
    "B2": dict(item=1, status="conflicting",
        value="__B2__",
        notes="Phase 2: the handout photo was re-read and matches the phase 1 transcription, so the differences are real. Rows 1 and 2 now rest on manufacturer statements; rows 3 and 4 have none either way. Fixed orifice vs TXV: the Goodman statement has no metering limit, Sporlan is TXV only, Carrier 48TC units are TXV. Trane's quick refrigeration troubleshooting guide uses the same row names but its arrows are images and were not read.",
        see_also=["P2-O1-O1-210", "P2-O1-O1-201", "P2-O1-O1-202", "P2-O1-O1-203", "P2-O1-O1-204", "P2-O1-O1-205", "P2-O1-O1-206", "P2-O1-O1-207"]),
    "TS-EMERSON-TABLE": dict(item=1, status=None, value=None,
        notes_append=" Phase 2: photo re-read, transcription confirmed. The app's pattern table now shows liquid restriction subcooling as normal to high (Goodman) and low ambient superheat as high on a TXV system without head pressure control (Sporlan); see B2.",
        see_also=["P2-O1-O1-201", "P2-O1-O1-210"]),

    # ---- open item 2: 140% -------------------------------------------------------------
    "B5": dict(item=2, status="secondary",
        value="__B5__",
        notes="__B5N__",
        see_also=["P2-O1-O1-310", "P2-O1-O1-301", "P2-O1-O1-302", "P2-O1-O1-303"]),
    "TS-SP-BUDGET": dict(item=2, status=None, value=None,
        notes_append=" Phase 2: the only published description of a 140% rule (measureQuick) uses it as a diagnostic flag ('ductwork is the primary restriction') and treats the rated maximum as the design limit, so the sheet's 'Rated TESP x 140% = Max recommended' misstates it. No origin of the 140% figure was found. The flowchart thresholds remain sourced only to this sheet.",
        see_also=["P2-O1-O1-301", "P2-O1-O1-302", "P2-O1-O1-310"]),

    # ---- open item 7: target split, HP heating airflow ------------------------------
    "B3": dict(item=7, status="secondary",
        value="No universal range. Target split is read from a table indexed by return-air dry bulb and wet bulb. The app ships California Title 24 2008 Reference Appendices Table RA3.2-3 (return DB 70-84 F x return WB 50-76 F, target = return DB - supply DB). Actual minus target within +/-3 F (installer) or +/-4 F (HERS rater) passes; more than 3 F above target = low airflow; 3 F or more below target after remeasuring passes airflow but capacity is likely low. Expected split can also be computed as sensible capacity / (1.08 x CFM) from manufacturer performance data.",
        conditions="Outdoor air 55 F or higher (55-65 F: keep return DB above 70 F); run 15 min; supply DB at the supply plenum, return DB and WB at the return plenum; calibrated sensors. The table states no altitude correction, and the 1.08 constant assumes sea-level standard air.",
        notes="Phase 2: table captured from the CEC 2008 Reference Appendices (CEC-400-2008-004-CMF, p. RA3-20) with three agreeing reads; secondary because the edition is superseded (the 2013 and 2022 RA3.2 dropped the temperature split method). The phase 1 example values (18.7 F at 70/58, 19.3 F at 75/62, 18.3 F at 80/67) match the table. Altitude: the table does not cover it; at about 5,000 ft treat a deviation as a prompt to check airflow, not a verdict. ACCA calls a fixed 15-20 F split not universal (phase 1).",
        see_also=["P2-O2-O2-001", "P2-O2-O2-002", "P2-O2-O2-003", "P2-O2-O2-090"]),
    "B4": dict(item=7, status=None, value=None,
        notes_append=" Phase 2: heat pump heating airflow is still not sourced as a single number; no manufacturer document read states a heating CFM/ton distinct from cooling. Manufacturer examples (each for its own equipment): Carrier Infinity HP heat selections Comfort (default, varies), EFF325, EFF350, Max = fixed 400 CFM/ton; Carrier FE4 fan coil 350 CFM/ton nominal; Lennox CBK45UHET/CBK43UHET 400 CFM per nominal ton cooling, and RDS mitigation minimum factory set 350 CFM/ton; Goodman ComfortBridge non-communicating airflow = tonnage x 400 with HP heating trim -10% to +10% (secondary); Daikin DP14 about 400 CFM/ton, 350-425 by application, never below 350; Trane 5TEM4 HP heating uses the same high-stage tap as cooling, first stage about 75%; Rheem ducts sized at 400 scfm per nominal ton.",
        see_also=["P2-O2-O2-091", "P2-O2-O2-010", "P2-O2-O2-011", "P2-O2-O2-013", "P2-O2-O2-014", "P2-O2-O2-015", "P2-O2-O2-016", "P2-O2-O2-017", "P2-O2-O2-018"]),
    # ---- open item 5: contactor (not researched) ----------------------------------
    "A9": dict(item=5, status=None, value=None,
        notes_append=" Phase 2: not researched (the shared search budget ran out before this item). Status unchanged.",
        see_also=["P2-O2-O2-093"]),
}


def b2_value(old):
    return ("Emerson form 2018ECT-3 (training copy) vs TruTech / Tomczyk and manufacturer statements, four disputed rows. "
            "(1) Liquid restriction, subcooling: Goodman S-112 says 'normal to high subcooling' (verified), agreeing with TruTech and against Emerson's DOWN; the app shows normal to high. "
            "(2) Low outside ambient, superheat: Sporlan says low condensing pressure starves a TXV (superheat too high, suction low; verified), agreeing with TruTech (fixed orifice) and Tomczyk and against Emerson's DOWN; the app shows high on a TXV system without head pressure control, normal if head pressure control holds. "
            "(3) Low evaporator airflow, subcooling and (4) dirty condenser, superheat and subcooling: still unresolved; no manufacturer document read gives superheat or subcooling directions for these, only pressures (Carrier 48TC, Goodman), which agree in all charts. The app keeps both readings for these two rows. "
            "Rows that agreed in phase 1 (overcharged, undercharged, TXV bulb faults and the rest) are unchanged.")


def b5_value(old):
    return ("TESP = supply (discharge) static + return static, signs ignored, measured where air enters and leaves the air-moving equipment. "
            "Design limit: the equipment's rated (nameplate or IOM) maximum external static, i.e. 100% of rated; NCI and measureQuick agree on this. "
            "140% of rated: measureQuick's diagnostic flag that the ductwork is almost certainly the main restriction, not a limit. "
            "NCI budget (trade training source): filter <=20%, cooling coil <=40%, ducts 40% of rated TESP. "
            "Flowchart thresholds (>0.50 in., >0.4 in. with filter out, >0.1 in. per duct side) are sourced only to the UA training sheet. "
            "Commercial RTUs and AHUs: use the unit's fan table or nameplate ESP.")


B5_NOTES = ("Phase 2: the phase 1 conflict was the training sheet's 'Rated TESP x 140% = Max recommended TESP' against NCI's 100%. "
            "The only published description of the 140% rule (measureQuick) uses it as a diagnostic flag and treats the rated maximum as the limit, so it agrees with NCI and the sheet misstates it. "
            "Status moves from conflicting to secondary: both sources are trade sources, no manufacturer or standard statement was read either way, and no furnace or air-handler IOM maximum-ESP statement was read (search budget ran out). "
            "The 140% flag and the flowchart steps stay unverified guidance (TS-SP-BUDGET, P2-O1-O1-310).")


def main():
    p1 = json.load(open(P1_REFS))
    items = c.prepare_items()
    by_ref = {it["_ref"]: it for it in items}
    new_refs = [c.make_reference(it) for it in items]
    p2_by_id = {r["id"]: r for r in new_refs}
    assert len(p2_by_id) == len(new_refs), "duplicate P2 ref ids"

    abb_codes = [it for it in items if it["_make"] == "ABB" and it["kind"] == "fault_code"]
    requested = ["2310", "2330", "3130", "3181", "3210", "3220", "4210", "4310", "5090", "7122", "7310", "80A0", "9081", "AFF6", "A2A1"]
    found = [w for w in requested if any(w in (it.get("code") or "") for it in abb_codes)]
    missing = [w for w in requested if w not in found]
    nver = sum(1 for it in abb_codes if it["_status"] == "verified")
    e6_value = (f"{len(abb_codes)} ABB ACH580 fault and warning codes are now read in ABB documents ({nver} verified, {len(abb_codes) - nver} secondary): "
                "the ACH580 Ultra-Low Harmonic drives IOM manual (covers ACH580 HVAC drives, E-Clipse bypass and packaged drives) and the ACH580-01 IP66 quick installation and start-up guide. "
                f"Of the codes phase 1 asked for, found: {', '.join(found)}. Not found in any document read: {', '.join(missing)}; they stay out of the app. "
                "The STO / run enable / start interlock messages are covered only where the overlay lists them.")

    refs, log = [], []
    for r0 in p1["references"]:
        r = copy.deepcopy(r0)
        u = UPDATES.get(r["id"])
        if u:
            see = [x for x in u.get("see_also", []) if x != "__ABB_CODES__"]
            if "__ABB_CODES__" in u.get("see_also", []):
                see += [it["_ref"] for it in abb_codes]
            for s in see:
                assert s in p2_by_id, f"{r['id']}: see_also {s} is not a P2 ref"
            change = {"id": r["id"], "open_item": u["item"], "topic": r["topic"], "fields": {}}
            val = u.get("value")
            if val == "__E6__":
                val = e6_value
            elif val == "__B2__":
                val = b2_value(r["value"])
            elif val == "__B5__":
                val = b5_value(r["value"])
            notes = u.get("notes")
            if notes == "__B5N__":
                notes = B5_NOTES
            if val is not None and val != r["value"]:
                change["fields"]["value"] = {"old": r["value"], "new": val}
                r["value"] = val
            if u.get("conditions") and u["conditions"] != r.get("conditions"):
                change["fields"]["conditions"] = {"old": r.get("conditions"), "new": u["conditions"]}
                r["conditions"] = u["conditions"]
            if notes is not None:
                newn = notes + (" Phase 1 note: " + r["notes"] if r.get("notes") else "")
                change["fields"]["notes"] = {"old": r.get("notes"), "new": newn}
                r["notes"] = newn
            if u.get("notes_append"):
                newn = (r.get("notes") or "") + u["notes_append"]
                change["fields"]["notes"] = {"old": r.get("notes"), "new": newn}
                r["notes"] = newn
            if u.get("status") and u["status"] != r["status"]:
                change["fields"]["status"] = {"old": r["status"], "new": u["status"]}
                r["status"] = u["status"]
            # add the sources of the research items this change rests on (deduplicated by url + quote)
            # With many see_also refs (E6, R-SAFETY-CLASS) add each document once; the per-item quotes stay on the P2 refs.
            many = len(see) > 10
            keyf = (lambda s: s.get("url")) if many else (lambda s: (s.get("url"), s.get("quote")))
            have = {keyf(s) for s in r.get("sources", [])}
            added = 0
            for s_id in see:
                for s in p2_by_id[s_id]["sources"]:
                    key = keyf(s)
                    if key not in have and (u.get("status") or u.get("value")):
                        s2 = dict(s, via=s_id)
                        if many:
                            s2["quote"] = "Item quotes are on the see_also refs."
                            s2.pop("page", None)
                            s2["via"] = "see_also"
                        r.setdefault("sources", []).append(s2)
                        have.add(key)
                        added += 1
            r["see_also"] = see
            r["phase2"] = "changed" if (change["fields"].get("value") or change["fields"].get("status")) else "note_added"
            change["see_also"] = see
            change["sources_added"] = added
            log.append(change)
        refs.append(r)

    missing_updates = set(UPDATES) - {x["id"] for x in log}
    assert not missing_updates, missing_updates
    out = {
        "format": "fieldapp.references",
        "schema_version": "1.1.0",
        "generated": datetime.date.today().isoformat(),
        "note": p1["note"] + " Phase 2: references with ids starting 'P2-' come from the phase 2 manufacturer research (tools/research/); their quotes were captured through an automated fetch-and-read tool and a 55-item sample was re-read independently (53 matched, 2 partial matches corrected). Optional fields added in 1.1.0: see_also (related P2 refs), phase2 ('changed' or 'note_added' on phase 1 refs), sources[].via (the P2 ref a source came from), sources[].doc_number/revision/date/hosted_by/page.",
        "status_legend": p1["status_legend"],
        "references": refs + new_refs,
    }
    ids = [r["id"] for r in out["references"]]
    assert len(ids) == len(set(ids)), "duplicate ref ids"
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    json.dump({"changes": log, "p2_refs": len(new_refs)}, open(LOG, "w"), indent=1, ensure_ascii=False)
    from collections import Counter
    print(f"phase 1 refs: {len(p1['references'])} ({len(log)} touched: "
          f"{sum(1 for x in log if 'status' in x['fields'])} status changes, {sum(1 for x in log if 'value' in x['fields'])} value changes)")
    print("P2 refs:", len(new_refs), dict(Counter(r["status"] for r in new_refs)))
    print("total:", len(ids))


if __name__ == "__main__":
    main()
