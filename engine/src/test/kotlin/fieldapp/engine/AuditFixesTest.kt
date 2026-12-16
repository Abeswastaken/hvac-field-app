package fieldapp.engine

import java.io.File
import kotlin.math.abs
import kotlin.math.ln
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertTrue
import kotlinx.serialization.json.double
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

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

    /** PROPS-1: every superheated-grid label is its row's dew temperature, in unbroken 5 F steps. */
    @Test fun refrigerantGridLabelsMatchPressures() {
        for (f in File(TestData.dir, "refrigerants").listFiles()!!.filter { it.name.startsWith("r-") }) {
            val o = FieldAppJson.parseToJsonElement(f.readText()).jsonObject
            val rows = o["saturation"]!!.jsonObject["rows"]!!.jsonArray.map { r -> r.jsonArray.map { it.jsonPrimitive.double } }
            val sv = o["superheated_vapor"]!!.jsonObject
            val labels = sv["tsat_F"]!!.jsonArray.map { it.jsonPrimitive.double }
            val ps = sv["pressures_psia"]!!.jsonArray.map { it.jsonPrimitive.double }
            assertEquals(ps.size, labels.size, f.name)
            for (i in 1 until labels.size) assertEquals(5.0, labels[i] - labels[i - 1], "${f.name} label step at $i")
            ps.forEachIndexed { i, p ->
                val k = (0 until rows.size - 1).firstOrNull { rows[it][2] <= p && p <= rows[it + 1][2] } ?: return@forEachIndexed
                val td = rows[k][0] + (rows[k + 1][0] - rows[k][0]) * (ln(p) - ln(rows[k][2])) / (ln(rows[k + 1][2]) - ln(rows[k][2]))
                assertTrue(abs(td - labels[i]) < 0.05, "${f.name} row $i: label ${labels[i]} F, dew at $p psia is $td F")
            }
        }
    }

    /** PROPS-1: the filled rows are used (R-410A 110 F and R-507A 135 F saturation, superheated). */
    @Test fun filledGridRowsUsed() {
        val r410 = assertNotNull(TestData.refrigerants.get("R-410A"))
        assertTrue(abs(r410.hVaporAt(380.072, 130.0)!! - 129.436) < 0.001)
        val r507 = assertNotNull(TestData.refrigerants.get("R-507A"))
        assertTrue(abs(r507.hVaporAt(402.168, 150.0)!! - 104.85) < 0.001)
    }
}
