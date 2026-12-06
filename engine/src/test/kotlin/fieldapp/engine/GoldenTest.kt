package fieldapp.engine

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertTrue
import kotlin.math.abs

/** Golden cases from the handoff (tests/golden-cases.json, produced by tools/reference_impl.py). */
class GoldenTest {
    private val c = TestData.computer
    private val E = 5000.0

    private fun near(name: String, got: Double?, expect: Double, tol: Double) {
        assertNotNull(got, "$name: got null")
        assertTrue(abs(got - expect) <= tol + 1e-9, "$name: got $got expect $expect +/- $tol")
    }

    @Test fun altitude() {
        near("p_atm 5000", Altitude.pAtmPsia(E), 12.228, 0.002)
        near("p_atm 0", Altitude.pAtmPsia(0.0), 14.696, 0.001)
    }

    @Test fun saturation() {
        near("R-410A 118.8 psig SL", c.satTemp(118.8, Side.BUBBLE, "R-410A", 0.0), 40.0, 0.1)
        near("R-410A same psia at 5000", c.satTemp(118.8 + 14.696 - Altitude.pAtmPsia(E), Side.BUBBLE, "R-410A", E), 40.0, 0.1)
        near("R-410A 40F at 5000 psig", c.satPressurePsig(40.0, Side.BUBBLE, "R-410A", E), 121.27, 0.15)
        val glide = c.satTemp(120.0, Side.DEW, "R-454B", E)!! - c.satTemp(120.0, Side.BUBBLE, "R-454B", E)!!
        near("R-454B glide", glide, 1.6, 1.2)
        near("superheat def", c.call("superheat", listOf(110.0, 50.0, "R-410A", E)), 50 - c.satTemp(110.0, Side.DEW, "R-410A", E)!!, 0.01)
        // Independent published points (sea level psig at 40 F): R-22 68.5, R-134a 35.0 (common P-T charts)
        near("R-22 40F", c.satPressurePsig(40.0, Side.BUBBLE, "R-22", 0.0), 68.5, 0.3)
        near("R-134a 40F", c.satPressurePsig(40.0, Side.BUBBLE, "R-134a", 0.0), 35.0, 0.3)
    }

    @Test fun electricalAndMisc() {
        near("imbalance", Computer.imbalancePct(listOf(460.0, 467.0, 450.0)), 1.961, 0.001)
        near("tesp", c.call("tesp", listOf(0.48, -0.46)), 0.94, 1e-9)
        near("fill", c.call("hydronic_fill_psig", listOf(24.0)), 14.39, 0.01)
        near("relief", c.call("max_operating_psig_for_relief", listOf(30.0)), 25.0, 1e-9)
        near("dc bus", c.call("dc_bus_expected", listOf(460.0)), 650.4, 0.1)
        near("bpi 50", Computer.bpiMinDraftPa(50.0), -1.5, 1e-9)
        near("bpi 0", Computer.bpiMinDraftPa(0.0), -2.5, 1e-9)
        near("cc heater", Computer.expectedAmpsResistive(90.0, 240.0, 1.0, "W"), 0.375, 0.001)
        near("strip 1ph", Computer.expectedAmpsResistive(10.0, 240.0, 1.0, "kW"), 41.67, 0.01)
        near("heater 3ph", Computer.expectedAmpsResistive(15.0, 480.0, 3.0, "kW"), 18.04, 0.01)
        near("xfmr", c.call("transformer_load_pct", listOf(1.5, 26.0, 40.0)), 97.5, 0.05)
    }

    @Test fun psychrometrics() {
        near("dew point", Psychro.dewPointF(75.0, 50.0), 55.12, 0.3)
        near("RH 5000", Psychro.rhFromWb(75.0, 62.0, E), 50.8, 0.5)
        near("RH SL", Psychro.rhFromWb(75.0, 62.0, 0.0), 48.1, 0.5)
        // Wet bulb inverse round-trips
        val w = Psychro.wFromWb(75.0, 62.0, E)!!
        near("wb inverse", Psychro.wetBulbF(75.0, w, E), 62.0, 0.01)
    }

    @Test fun splitStaticPressureTemplateCase() {
        val t = TestData.template("split-ac-hp")
        // Phase 1 asset keys, migrated to the 2.0.0 split template's unit keys (phase 3 C3; same as phase 3 case ev-5).
        val ck = CheckEngine(
            t,
            Components.migrate(t, mapOf("refrigerant" to "R-410A", "phase" to "1", "nominal_tons" to 3.0, "system_type" to "ac",
                "nameplate_volts_min" to 197.0, "nameplate_volts_max" to 253.0)).asset,
            mapOf("site_elevation_ft" to 5000.0),
            mapOf("sp_rated" to 0.5, "sp_return_duct" to -0.07, "sp_after_filter" to -0.33, "sp_unit_in" to -0.46,
                "sp_unit_out" to 0.48, "sp_after_coil" to 0.37, "air_cfm" to 1050.0, "pw_v_l1_l2" to 231.0),
            computer = c,
        )
        val exp = mapOf("sp_tesp" to 0.94, "sp_filter_drop" to 0.26, "sp_coil_drop" to 0.11, "sp_tesp_pct" to 188.0,
            "sp_filter_pct" to 52.0, "sp_coil_pct" to 22.0, "sp_supply_pct" to 74.0, "sp_return_pct" to 14.0, "air_cfm_ton" to 350.0)
        exp.forEach { (k, v) -> near(k, CheckEngine.numberOf(ck.get(k)), v, 0.01) }
        assertEquals(Severity.WATCH, ck.evaluate("sp_tesp").severity)
        assertEquals(Severity.ALERT, ck.evaluate("sp_tesp_pct").severity)
        assertEquals(Severity.ALERT, ck.evaluate("sp_filter_pct").severity)
        assertEquals(Severity.OK, ck.evaluate("pw_v_l1_l2").severity)
        assertEquals(listOf("sp_r_high", "sp_r_supply", "sp_r_filter"), ck.matchedRules().map { it.rule.id })
    }

    @Test fun rtuTwoCircuitTemplateCase() {
        val t = TestData.template("rtu-gas-electric")
        val ck = CheckEngine(
            t,
            mapOf("refrigerant" to "R-410A", "phase" to "3", "metering_device" to "txv", "nominal_tons" to 10.0,
                "nameplate_volts_min" to 414.0, "nameplate_volts_max" to 506.0),
            mapOf("site_elevation_ft" to 5000.0),
            mapOf("outdoor_db" to 85.0, "pw_v_l1_l2" to 470.0, "pw_v_l2_l3" to 462.0, "pw_v_l1_l3" to 455.0,
                "cs_psig[1]" to 105.0, "cs_temp[1]" to 62.0, "ce_temp[1]" to 58.0, "cl_psig[1]" to 330.0, "cl_temp[1]" to 104.0, "cl_target_sc[1]" to 10.0,
                "cs_psig[2]" to 118.0, "cs_temp[2]" to 52.0, "ce_temp[2]" to 49.0, "cl_psig[2]" to 360.0, "cl_temp[2]" to 98.0, "cl_target_sc[2]" to 10.0),
            computer = c,
        )
        val exp = mapOf("ce_sh[1]" to 25.28, "ce_sh[2]" to 10.25, "cl_sat[1]" to 101.96, "cl_sat[2]" to 108.22,
            "cl_sc[1]" to -2.04, "cl_sc[2]" to 10.22, "cs_sat[1]" to 32.72, "cs_sat[2]" to 38.75, "cs_sh[1]" to 29.28,
            "cs_sh[2]" to 13.25, "pw_v_imbalance" to 1.66)
        exp.forEach { (k, v) ->
            val fid = k.substringBefore('['); val inst = k.substringAfter('[', "").trimEnd(']').toIntOrNull()
            near(k, CheckEngine.numberOf(ck.get(fid, inst)), v, 0.01)
        }
        assertEquals("low", ck.get("pt_sc", 1)); assertEquals("normal", ck.get("pt_sc", 2))
        assertEquals("high", ck.get("pt_sh", 1)); assertEquals("normal", ck.get("pt_sh", 2))
        assertEquals(listOf("dx_r_sh_hi_sc_lo[1]"), ck.matchedRules().map { it.rule.id + (it.instance?.let { i -> "[$i]" } ?: "") })
        // Phase 2 reworded the second cause (Goodman S-112: a drier restriction keeps condenser subcooling normal or high).
        val causes = ck.rankedCauses().map { it.first }
        assertEquals("Undercharge / leak", causes[0])
        assertTrue(causes[1].startsWith("Liquid line restriction (drier)"))
        assertEquals(2, causes.size)
        val top = ck.patternScores(t.patternTables[0], 1).take(3).map { Triple(it.row.label, it.hits, it.compared) }
        // Phase 2 table: liquid restriction subcooling is normal_or_high (Goodman S-112), so it no longer fully matches.
        assertEquals(listOf(Triple("Undercharged", 2, 2), Triple("Liquid restriction (drier)", 1, 2), Triple("Low outside ambient", 1, 2)), top)
    }

    @Test fun staleComputesClear() {
        val t = TestData.template("split-ac-hp")
        val ck = CheckEngine(t, mapOf("refrigerant" to "R-410A"), mapOf("site_elevation_ft" to 5000.0),
            mapOf("sp_unit_in" to -0.46, "sp_unit_out" to 0.48), computer = c)
        near("tesp", CheckEngine.numberOf(ck.get("sp_tesp")), 0.94, 1e-9)
        ck.setEntered("sp_unit_out", null, null)
        assertEquals(null, ck.get("sp_tesp"))
    }
}
