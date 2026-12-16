package fieldapp.engine

import kotlin.math.abs
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

/**
 * Open items left after the Duet sweep (M1, M3, M5, M24, M29, M36), researched and fixed 2026-12-16.
 * Sources and judgment calls: docs/DATA-CHANGES.md.
 */
class OpenItemsTest {
    private val gasTemplates = listOf("boiler-hot-water", "boiler-steam-low-pressure", "furnace-gas", "rtu-gas-electric", "split-ac-hp")
    private val splitTemplates = listOf("crac-crah", "refrigeration-walkin-reachin", "rtu-gas-electric", "rtu-heat-pump", "split-ac-hp", "wall-mount-ac")
    private val tespTemplates = listOf("ahu", "crac-crah", "furnace-gas", "rtu-gas-electric", "rtu-heat-pump", "split-ac-hp", "wall-mount-ac")

    private fun ck(t: Template, asset: Map<String, Any?>, values: Map<String, Any?>, elev: Double = 5000.0, overlays: List<Template> = emptyList()) =
        CheckEngine(t, asset, mapOf("site_elevation_ft" to elev), values, computer = TestData.computer, overlays = overlays)
    private fun ck(id: String, asset: Map<String, Any?> = emptyMap(), values: Map<String, Any?> = emptyMap(), elev: Double = 5000.0) =
        ck(TestData.template(id), asset, values, elev)
    private fun num(c: CheckEngine, fid: String, inst: Int? = null) = CheckEngine.numberOf(c.get(fid, inst))
    private fun near(exp: Double, got: Double?, tol: Double, msg: String = "") = assertTrue(got != null && abs(exp - got) <= tol, "$msg expected $exp got $got")
    private fun indoor(t: String, k: String) = if (t == "split-ac-hp") "indoor.$k" else k

    /** M1: the condenser split uses the midpoint of dew and bubble; subcooling keeps bubble. R-407C 250 psig at 5,000 ft: 106.5 / 115.2 F. */
    @Test fun splitUsesMidpointOnGlideBlends() {
        for (t in splitTemplates) {
            val c = ck(t, mapOf("refrigerant" to "R-407C"), mapOf("cl_psig" to 250.0, "cc_air_in" to 95.0))
            near(110.8, num(c, "cl_sat_mid", 1), 0.2, "$t mid")
            near(106.5, num(c, "cl_sat", 1), 0.2, "$t bubble")
            near(15.8, num(c, "cc_split", 1), 0.2, "$t split")
        }
        // No glide: the midpoint is the bubble temperature.
        val c = ck("split-ac-hp", mapOf("refrigerant" to "R-22"), mapOf("cl_psig" to 250.0))
        near(num(c, "cl_sat", 1)!!, num(c, "cl_sat_mid", 1), 0.05, "R-22")
        val ch = ck("chiller-water-cooled", mapOf("refrigerant" to "R-407C"), mapOf("chc_disch_psig" to 250.0))
        near(110.8, num(ch, "chc_sct", 1), 0.2, "chiller SCT")
    }

    /** M3: CO2 bands follow Testo's O2 bands for the fuel set; fuel blank is info; LP no longer flagged high. */
    @Test fun co2FollowsO2AndFuel() {
        for (t in gasTemplates) {
            fun sev(v: Double, fuel: String?) = ck(t, mapOfNotNull(indoor(t, "heat_type") to "condensing", fuel?.let { indoor(t, "fuel") to it }),
                mapOf("cb_co2" to v)).evaluate("cb_co2").severity
            assertEquals(Severity.OK, sev(8.6, "ng"), "$t NG 8.6 (O2 about 5.5)")
            assertEquals(Severity.WATCH, sev(9.4, "ng"), "$t NG 9.4")
            assertEquals(Severity.OK, sev(10.0, "lp"), "$t LP 10.0")
            assertEquals(Severity.WATCH, sev(8.6, "lp"), "$t LP 8.6 is lean")
            assertNull(sev(8.6, null), "$t fuel blank")
        }
    }

    private fun <K, V> mapOfNotNull(vararg p: Pair<K, V>?): Map<K, V> = p.filterNotNull().toMap()

    /** M3: the Lochinvar Knight 81-286 spec applies when the model is entered, by fuel. */
    @Test fun lochinvarKnightCombustionSpec() {
        val t = TestData.template("boiler-hot-water")
        val m = Overlays.merge(t, listOf(TestData.overlay("boiler-hot-water--lochinvar")))
        fun sev(fid: String, v: Double, model: String?, fuel: String) =
            ck(m.template, mapOfNotNull("make" to "Lochinvar", model?.let { "model" to it }, "fuel" to fuel, "heat_type" to "condensing"),
                mapOf(fid to v), overlays = m.applied).evaluate(fid).severity
        assertEquals(Severity.OK, sev("cb_o2", 3.5, "KBN151", "ng"))
        assertEquals(Severity.WATCH, sev("cb_o2", 3.5, null, "ng"), "no model: Testo 5-7%")
        assertEquals(Severity.OK, sev("cb_co2", 9.5, "KBN151", "ng"))
        assertEquals(Severity.OK, sev("cb_co2", 10.5, "KBN151", "lp"))
        assertEquals(Severity.WATCH, sev("cb_o2", 7.2, "KBN151", "lp"))
    }

    /** M3: a condensing boiler's flue temperature is not held to the 90+ furnace's 125 F. */
    @Test fun boilerCondensingStackIsInfo() {
        for (t in listOf("boiler-hot-water", "boiler-steam-low-pressure"))
            assertNull(ck(t, mapOf("heat_type" to "condensing"), mapOf("cb_stack" to 150.0)).evaluate("cb_stack").severity, t)
        assertEquals(Severity.WATCH, ck("furnace-gas", mapOf("heat_type" to "condensing"), mapOf("cb_stack" to 150.0)).evaluate("cb_stack").severity)
    }

    /** M5: the evaporator approach uses the panel's saturated temperature when entered. */
    @Test fun chillerApproachPrefersPanelSaturation() {
        for (t in listOf("chiller-water-cooled", "chiller-air-cooled")) {
            val gauge = ck(t, mapOf("refrigerant" to "R-134a"), mapOf("chw_lwt" to 44.0, "chc_suct_psig" to 33.0))
            val sst = num(gauge, "chc_sst", 1)!!
            near(44.0 - sst, num(gauge, "chc_evap_approach", 1), 0.01, "$t gauge")
            val panel = ck(t, mapOf("refrigerant" to "R-134a"), mapOf("chw_lwt" to 44.0, "chc_suct_psig" to 33.0, "chc_sst_panel" to 41.0))
            near(3.0, num(panel, "chc_evap_approach", 1), 0.01, "$t panel")
        }
    }

    /** M24: clocked input = 3,600 x cu ft x heating value / s; % of the rating plate. */
    @Test fun gasMeterClocking() {
        near(85000.0, TestData.computer.call("gas_input_clocked", listOf(1.0, 36.0, 850.0)), 0.01)
        assertNull(TestData.computer.call("gas_input_clocked", listOf(1.0, 0.0, 850.0)))
        for (t in gasTemplates) {
            val c = ck(t, mapOf(indoor(t, "input_btuh") to 100000.0), mapOf("gh_meter_cf" to 2.0, "gh_meter_s" to 84.7, "gh_heat_value" to 830.0))
            near(70554.9, num(c, "gh_input_clocked"), 0.1, t)
            near(70.55, num(c, "gh_input_pct"), 0.01, t)
        }
    }

    /** M29: the water-cooled chiller has a machinery room section; everything still validates. */
    @Test fun machineryRoomSection() {
        val t = TestData.template("chiller-water-cooled")
        val s = t.sections.first { it.id == "machinery_room" }
        assertTrue("troubleshooting" in s.modes)
        for (id in listOf("mr_detector_ok", "mr_ppm", "mr_alarm_ppm", "mr_alarm_test_ok", "mr_vent_ok", "mr_cal_date"))
            assertTrue(id in s.fields && t.fieldById.containsKey(id), id)
        for (f in TestData.allTemplateFiles())
            assertTrue(Validator.template(f.readText(), TestData.refIds).isSuccess, f.name)
    }

    /** M36: TESP is outlet minus inlet; normal signs give the same as adding, both positive subtracts, swapped is flagged. */
    @Test fun tespIsSigned() {
        for (t in tespTemplates) {
            near(0.94, num(ck(t, values = mapOf("sp_unit_out" to 0.46, "sp_unit_in" to -0.48)), "sp_tesp"), 1e-9, "$t normal")
            near(1.10, num(ck(t, values = mapOf("sp_unit_out" to 1.20, "sp_unit_in" to 0.10)), "sp_tesp"), 1e-9, "$t both +")
            val swapped = ck(t, values = mapOf("sp_unit_out" to -0.48, "sp_unit_in" to 0.46))
            assertTrue(swapped.suspects().any { it.fieldId == "sp_tesp" && it.key.startsWith("neg_tesp") }, "$t swapped flagged: ${swapped.suspects().map { it.key }}")
        }
    }
}
