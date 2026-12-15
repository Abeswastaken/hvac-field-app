package fieldapp.engine

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

/** Fixes from the 2026-12-15 accuracy audit (docs/DATA-CHANGES.md): one test per finding. */
class AuditFixesTest {
    private val circuitTemplates = listOf("crac-crah", "refrigeration-walkin-reachin", "rtu-gas-electric", "rtu-heat-pump", "split-ac-hp", "wall-mount-ac")
    private val txvRows = setOf("TXV bulb loose", "TXV bulb lost charge", "Poorly insulated TXV bulb")

    private fun ck(id: String, asset: Map<String, Any?>, values: Map<String, Any?>) =
        CheckEngine(TestData.template(id), asset, mapOf("site_elevation_ft" to 5000.0), values, computer = TestData.computer)

    private fun allHigh() = listOf("pt_disch", "pt_suct", "pt_sh", "pt_sc", "pt_amps").associateWith { "high" }

    /** ELEC-1: Copeland AE4-1294 R1 - below 0.5 Mohm condemn line, 0.5-20 clean the system, 20+ OK. */
    @Test fun compressorMeggerBands() {
        for (t in circuitTemplates) {
            fun sev(v: Double) = ck(t, emptyMap(), mapOf("cp_megger" to v)).evaluate("cp_megger").severity
            assertEquals(Severity.ALERT, sev(0.4), t)
            assertEquals(Severity.WATCH, sev(0.5), t)
            assertEquals(Severity.WATCH, sev(19.9), t)
            assertEquals(Severity.OK, sev(20.0), t)
            assertEquals(Severity.OK, sev(500.0), t)
        }
    }

    /** DX-1: a row matching every scored cell ranks above a row that contradicts one, whatever the raw hit count. */
    @Test fun patternRankingPutsContradictionsLast() {
        for (t in circuitTemplates) {
            val c = ck(t, mapOf("metering_device" to "txv"), allHigh())
            val top = c.patternScores(c.template.patternTables.first { it.id == "emerson_2018ect3" }, 1).take(3)
                .map { Triple(it.row.label, it.hits, it.compared) }
            assertEquals(listOf(Triple("Dirty condenser", 3, 3), Triple("Overcharged", 4, 5), Triple("Inefficient compressor", 3, 5)), top, t)
        }
    }

    /** DX-1: rows with nothing observed sink below rows with evidence. */
    @Test fun patternRowsWithNoEvidenceLast() {
        val c = ck("split-ac-hp", emptyMap(), mapOf("pt_sh" to "high", "pt_sc" to "low"))
        val scores = c.patternScores(c.template.patternTables.first(), 1)
        assertEquals("Undercharged", scores.first().row.label)
        val firstEmpty = scores.indexOfFirst { it.compared == 0 }
        assertTrue(firstEmpty < 0 || scores.drop(firstEmpty).all { it.compared == 0 })
    }

    /** DX-2: TXV-bulb rows are scored only for a TXV, or when the metering device is not entered. */
    @Test fun txvBulbRowsNeedATxv() {
        for (t in circuitTemplates) {
            fun labels(asset: Map<String, Any?>): Set<String> {
                val c = ck(t, asset, allHigh())
                return c.patternScores(c.template.patternTables.first { it.id == "emerson_2018ect3" }, 1).map { it.row.label }.toSet()
            }
            for (m in listOf("fixed", "captube", "eev", "axv")) assertTrue(labels(mapOf("metering_device" to m)).intersect(txvRows).isEmpty(), "$t $m")
            assertTrue(labels(mapOf("metering_device" to "txv")).containsAll(txvRows), "$t txv")
            assertTrue(labels(emptyMap()).containsAll(txvRows), "$t not entered")
        }
    }

    /** DX-2: the bundled templates still validate with the new row condition. */
    @Test fun templatesValidate() {
        for (t in circuitTemplates) assertEquals(emptyList(), Validator.integrity(TestData.template(t), TestData.refIds), t)
    }
}
