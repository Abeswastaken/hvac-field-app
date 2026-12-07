package fieldapp.engine

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

/** WF3: impossible readings get a soft warning and stay out of flags and rules until confirmed. */
class PlausibilityTest {
    private val asset = mapOf<String, Any?>("refrigerant" to "R-410A")
    private fun ck(values: Map<String, Any?>, id: String = "rtu-gas-electric") =
        CheckEngine(TestData.template(id), asset, mapOf("site_elevation_ft" to 5000.0), values, computer = TestData.computer)
    private fun rules(c: CheckEngine) = c.suspects().map { it.key.substringBefore(':') }.toSet()

    @Test fun normalReadingsPass() {
        val c = ck(mapOf("cs_psig" to 120.0, "cs_temp" to 50.0, "cl_psig" to 360.0, "cl_temp" to 95.0,
            "pw_v_l1_l2" to 208.0, "pw_v_l2_l3" to 210.0, "pw_v_l1_l3" to 207.0, "ra_db" to 75.0, "ra_wb" to 62.0))
        assertEquals(emptyList(), c.suspects())
    }

    @Test fun swappedGauges() {
        val c = ck(mapOf("cs_psig" to 380.0, "cs_temp" to 50.0, "cl_psig" to 120.0, "cl_temp" to 90.0))
        val r = rules(c)
        assertTrue("low_ge_high" in r, r.toString())
        assertTrue("neg_superheat" in r || "neg_subcooling" in r, r.toString())
        val held = c.unconfirmed().map { it.substringBefore("[") }.toSet()
        assertTrue("cs_sh" in held && "cl_sc" in held, held.toString())
        assertTrue(c.flags().none { it.fieldId in setOf("cs_sh", "cl_sc", "cs_psig", "cl_psig") })
        assertTrue(c.matchedRules().none { m -> m.rule.whenCond.toString().let { "\"cs_sh\"" in it || "\"cl_sc\"" in it } })
        // confirm every warning: the values count again
        c.suspects().forEach { Plausibility.acknowledge(c, it) }
        assertEquals(emptySet(), c.unconfirmed())
    }

    @Test fun missedDecimalOffTable() {
        val c = ck(mapOf("cl_psig" to 3180.0, "cl_temp" to 95.0))
        assertTrue("off_table" in rules(c), rules(c).toString())
    }

    @Test fun lineToGroundInLineToLine() {
        val c = ck(mapOf("pw_v_l1_l2" to 277.0, "pw_v_l2_l3" to 480.0, "pw_v_l1_l3" to 478.0))
        val s = c.suspects().single { it.key.startsWith("l_g_in_l_l") }
        assertEquals("pw_v_l1_l2", s.fieldId)
        assertTrue(c.flags().none { it.fieldId == "pw_v_imbalance" })
    }

    @Test fun wetBulbAboveDryBulb() {
        assertTrue("wb_gt_db" in rules(ck(mapOf("ra_db" to 75.0, "ra_wb" to 80.0))))
    }

    @Test fun negativeAmps() {
        val t = TestData.template("rtu-gas-electric")
        val f = t.fields.first { it.unit == "A" && it.type == "number" && t.repeatOf[it.id] == null && it.showIf == null && t.sectionOf[it.id]?.showIf == null }
        assertTrue("negative" in rules(ck(mapOf(f.id to -5.0))), f.id)
    }

    @Test fun dischargeSuperheatNotComparedToLiquid() {
        val c = ck(mapOf("cx_disch_psig" to 380.0, "cx_dlt" to 180.0, "cl_psig" to 360.0, "cl_temp" to 95.0, "cs_psig" to 120.0, "cs_temp" to 50.0))
        assertTrue("low_ge_high" !in rules(c), c.suspects().toString())
    }
}
