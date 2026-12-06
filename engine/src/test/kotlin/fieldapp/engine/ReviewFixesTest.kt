package fieldapp.engine

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

/** Fixes from the 2026-12-06 reviews (docs/review-2026-12-06): one test per finding, with the review's own probe values. */
class ReviewFixesTest {
    private fun ck(id: String, asset: Map<String, Any?>, values: Map<String, Any?>, overlays: List<String> = emptyList()): CheckEngine {
        val m = Overlays.merge(TestData.template(id), overlays.map { TestData.overlay(it) })
        return CheckEngine(m.template, asset, mapOf("site_elevation_ft" to 5000.0), values, computer = TestData.computer, overlays = m.applied)
    }

    private fun sev(id: String, fid: String, v: Double, asset: Map<String, Any?> = emptyMap()) =
        ck(id, asset, mapOf(fid to v)).evaluate(fid).severity

    /** C3: each band edge lands where its source puts it. */
    @Test fun bandEdges() {
        for (t in listOf("furnace-gas", "boiler-hot-water", "boiler-steam-low-pressure", "rtu-gas-electric")) {
            assertEquals(Severity.OK, sev(t, "cb_ambient_co", 8.0), t)
            assertEquals(Severity.WATCH, sev(t, "cb_ambient_co", 9.0), t)
            assertEquals(Severity.WATCH, sev(t, "cb_ambient_co", 35.0), t)
            assertEquals(Severity.ALERT, sev(t, "cb_ambient_co", 36.0), t)
            assertEquals(Severity.ALERT, sev(t, "cb_ambient_co", 69.0), t)
            assertEquals(Severity.CRITICAL, sev(t, "cb_ambient_co", 70.0), t)
        }
        val s8610 = mapOf("flame_control" to "hon_s8610u")
        assertEquals(Severity.CRITICAL, sev("furnace-gas", "gh_flame_ua", 0.9, s8610))
        assertEquals(Severity.WATCH, sev("furnace-gas", "gh_flame_ua", 1.0, s8610))
        assertEquals(Severity.OK, sev("furnace-gas", "gh_flame_ua", 2.0, s8610))
        assertEquals(Severity.OK, sev("furnace-gas", "gh_flame_ua", 1.5, mapOf("flame_control" to "lennox_surelight")))
        assertEquals(Severity.WATCH, sev("crac-crah", "it_inlet_db", 59.0))
        assertEquals(Severity.OK, sev("crac-crah", "it_inlet_db", 64.4))
        assertEquals(Severity.OK, sev("crac-crah", "it_inlet_db", 80.6))
        assertEquals(Severity.WATCH, sev("refrigeration-walkin-reachin", "cp_net_oil", 10.0))
        assertEquals(Severity.OK, sev("refrigeration-walkin-reachin", "cp_net_oil", 30.0))
        assertEquals(Severity.OK, sev("vfd", "drv_ambient", 5.0))
    }

    /** WF1: flame control picked in the check drives the flame current target. */
    @Test fun checkChoiceDrivesTarget() {
        val c = ck("furnace-gas", emptyMap(), mapOf("gh_flame_control" to "hon_s8610u", "gh_flame_ua" to 0.5))
        assertEquals(Severity.CRITICAL, c.evaluate("gh_flame_ua").severity)
    }

    /** WF2 / F2: a linked field with nothing entered reads the asset, per instance. */
    @Test fun linkedFieldReadsAsset() {
        val c = ck("furnace-gas", mapOf("blw_fla" to 4.1), emptyMap())
        assertEquals(4.1, CheckEngine.numberOf(c.get("blw_fla")))
        assertTrue(c.isFromAsset("blw_fla", null))
    }

    /** WF4: a reading hidden by a choice leaves the flags. */
    @Test fun hiddenReadingLeavesFlags() {
        val t = TestData.template("rtu-gas-electric")
        val f = t.fields.first { it.showIf != null && it.isNumeric && it.targets.any { tg -> tg.min != null || tg.max != null } && t.repeatOf[it.id] == null }
        val c = ck("rtu-gas-electric", emptyMap(), mapOf(f.id to -1.0e6))
        if (!c.cond(f.showIf)) assertTrue(c.flags().none { it.fieldId == f.id }, f.id)
    }

    /** H5: an ABB drive on another make's unit still shows ABB's base warnings. */
    @Test fun abbWarningsOnOemDrive() {
        val c = ck("vfd", mapOf("make" to "Trane", "drive_make" to "ABB"), emptyMap())
        val ids = c.applicableKnownIssues().map { it.id }
        assertTrue("ki_abb_wait" in ids && "ki_abb_no_megger" in ids, ids.toString())
        val other = ck("vfd", mapOf("make" to "Danfoss"), emptyMap()).applicableKnownIssues().map { it.id }
        assertTrue("ki_abb_wait" !in other, other.toString())
    }

    /** H5: Copeland ZP K5 windings note on a Carrier RTU with that compressor. */
    @Test fun copelandNoteOnOtherMake() {
        val c = ck("rtu-gas-electric", mapOf("make" to "Carrier", "compressor_make" to "Copeland", "compressor_model" to listOf("ZP25K5E-TF5")), emptyMap())
        assertEquals("show", c.knownIssueStatus(c.template.knownIssues.first { it.id == "ki_zp_windings" }))
    }

    /** H11: steam safety valve above 15 psig is critical. */
    @Test fun steamSafetyValve() {
        assertEquals(Severity.OK, sev("boiler-steam-low-pressure", "st_sv_psig", 15.0))
        assertEquals(Severity.CRITICAL, sev("boiler-steam-low-pressure", "st_sv_psig", 30.0))
    }

    /** C8: fail note printed only while the item is Fail. */
    @Test fun failNote() {
        val c = ck("furnace-gas", emptyMap(), mapOf("cb_hx_ok" to "fail", "cb_hx_ok__note" to "crack at burner 2"))
        assertEquals("crack at burner 2", c.failNote("cb_hx_ok", null))
        c.setEntered("cb_hx_ok", null, "pass")
        assertNull(c.failNote("cb_hx_ok", null))
    }

    /** H8 / C9 / R6: short report: no nameplate copies, no passed items, fail notes, unit lines, complaint on its own line. */
    @Test fun shortReport() {
        val t = TestData.template("split-ac-hp")
        val asset = mapOf("tag" to "AC-2", "refrigerant" to "R-410A", "outdoor.make" to "Trane", "outdoor.model" to "4TWR4036",
            "indoor.type" to "air_handler", "indoor.make" to "Trane", "indoor.blw_fla" to 4.1, "outdoor.nameplate_volts_min" to 197.0, "outdoor.nameplate_volts_max" to 253.0)
        val c = CheckEngine(t, asset, mapOf("site_elevation_ft" to 5000.0),
            mapOf("complaint" to "No cooling", "pw_v_l1_l2" to 231.0, "ls_insulation_ok" to "fail", "ls_insulation_ok__note" to "torn at wall", "ts_calls_ok" to "pass"),
            computer = TestData.computer)
        val h = ReportHeader("Jake", "2026-12-06 14:20", "Troubleshooting", "Site", null, "AC-2", t.title, null, null, null, "R-410A", 5000.0,
            Components.unitLines(t, asset))
        val r = ReportBuilder.build(c, h, ReportToggles())
        assertTrue("Complaint: No cooling" in r, r)
        assertTrue("FAIL (torn at wall)" in r, r)
        assertTrue("Outdoor unit: Trane 4TWR4036" in r, r)
        assertTrue("4.1" !in r, r)              // blower FLA is nameplate, not a reading
        assertTrue("pass" !in r.lowercase().replace("bypass", ""), r)
    }
}
