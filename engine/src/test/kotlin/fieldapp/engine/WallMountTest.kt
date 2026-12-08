package fieldapp.engine

import kotlin.math.abs
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNotNull
import kotlin.test.assertNull
import kotlin.test.assertTrue

/** Wall-mount packaged AC with optional electric heat (Bard / Marvair). */
class WallMountTest {
    private val t = TestData.template("wall-mount-ac")
    private fun ck(asset: Map<String, Any?>, values: Map<String, Any?>, elev: Double = 5000.0) =
        CheckEngine(t, mapOf("refrigerant" to "R-410A") + asset, mapOf("site_elevation_ft" to elev), values, computer = TestData.computer)

    @Test fun heatStripCfmSeaLevelAndAltitude() {
        // 10 kW at 240 V single phase: 41.67 A; 25 F rise -> 10000 x 3.412 / (1.08 x 25) = 1263.7 CFM at sea level
        val sea = TestData.computer.call("heat_strip_cfm", listOf(240.0, 10000.0 / 240.0, 1.0, 25.0, 0.0))!!
        assertTrue(abs(sea - 1263.7) < 0.5, "sea $sea")
        // Thinner air at 5,000 ft (ratio ~0.832): same rise means more CFM
        val alt = TestData.computer.call("heat_strip_cfm", listOf(240.0, 10000.0 / 240.0, 1.0, 25.0, 5000.0))!!
        assertTrue(abs(alt - sea / (Altitude.pAtmPsia(5000.0) / 14.696)) < 0.5 && alt > 1500, "alt $alt")
        // Three phase uses 1.732 x V x A
        val three = TestData.computer.call("heat_strip_cfm", listOf(208.0, 27.76, 3.0, 25.0, 0.0))!!
        assertTrue(abs(three - 1263.7) < 2.0, "3ph $three")
        assertNull(TestData.computer.call("heat_strip_cfm", listOf(240.0, 40.0, 1.0, 0.0, 0.0)))
    }

    @Test fun electricHeatSectionFollowsAssetKw() {
        val s = t.sections.first { it.id == "elec_heat" }
        assertTrue(ck(emptyMap(), emptyMap()).sectionVisible(s, "troubleshooting"), "blank kW shows heat")
        assertTrue(ck(mapOf("aux_heat_kw" to 8.0), emptyMap()).sectionVisible(s, "troubleshooting"))
        assertFalse(ck(mapOf("aux_heat_kw" to 0.0), emptyMap()).sectionVisible(s, "troubleshooting"), "0 kW hides heat")
    }

    @Test fun heatRiseAndAirflowComputed() {
        val c = ck(mapOf("aux_heat_kw" to 10.0, "phase" to "1"), mapOf("eh_v" to 240.0, "eh_a_total" to 41.67, "eh_ra" to 70.0, "eh_sa" to 95.0), elev = 0.0)
        assertEquals(25.0, (c.get("eh_rise") as Number).toDouble(), 0.01)
        assertEquals(1263.7, (c.get("eh_cfm") as Number).toDouble(), 1.0)
    }

    @Test fun noHeatPumpOrJadeSections() {
        val ids = t.sections.map { it.id }
        assertFalse("heat_pump" in ids || "economizer" in ids)
        assertTrue("wall_mount" in ids && "vent" in ids)
        assertTrue(t.fields.none { it.id.startsWith("hp_") || it.id.startsWith("ec_") })
    }

    @Test fun phaseMonitorRule() {
        val c = ck(mapOf("phase" to "3"), mapOf("wm_phase_mon" to "red"))
        assertTrue(c.matchedRules().any { it.rule.id == "wm_r_phase_fault" })
    }

    @Test fun bardOverlayScopedToWaSeries() {
        val m = Overlays.merge(t, listOf(TestData.overlay("wall-mount-ac--bard"), TestData.overlay("wall-mount-ac--marvair")))
        assertTrue(m.log.count { it.endsWith("applied") } == 2, m.log.toString())
        val f = m.template.fields.first { it.id == "bard_wm_001" }
        val inScope = CheckEngine(m.template, mapOf("model" to "W36AY-B"), emptyMap(), emptyMap(), computer = TestData.computer)
        val outScope = CheckEngine(m.template, mapOf("model" to "AVPA36ACA"), emptyMap(), emptyMap(), computer = TestData.computer)
        val s = m.template.sections.first { "bard_wm_001" in it.fields }
        assertTrue(inScope.fieldVisible(f, s, "troubleshooting"))
        assertFalse(outScope.fieldVisible(f, s, "troubleshooting"))
        assertNotNull(m.template.manufacturerNotes.firstOrNull { it.id == "marvair-wm-press" })
    }
}
