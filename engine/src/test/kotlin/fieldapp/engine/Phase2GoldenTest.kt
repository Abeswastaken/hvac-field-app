package fieldapp.engine

import java.io.File
import kotlin.math.abs
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue
import kotlin.test.fail
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.booleanOrNull
import kotlinx.serialization.json.doubleOrNull
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

/** Runs every case in tests/golden-cases-phase2.json (handoff phase 2, tools/overlay_impl.py). */
class Phase2GoldenTest {
    private val cases = FieldAppJson.parseToJsonElement(
        javaClass.getResource("/golden-cases-phase2.json")!!.readText()
    ).jsonObject["cases"]!!.jsonArray.map { it.jsonObject }

    private fun JsonObject.s(k: String) = (this[k] as? JsonPrimitive)?.takeIf { it !is JsonNull }?.content
    private fun JsonObject.list(k: String) = (this[k] as? JsonArray)?.map { it.jsonPrimitive.content } ?: emptyList()
    private fun JsonObject.map(k: String): Map<String, Any?> =
        (this[k] as? JsonObject)?.mapValues { CheckEngine.jsonToAny(it.value) } ?: emptyMap()

    /** Phase 2 assets of a base re-built at 2.0.0 are migrated first (as handoff phase 3 component_impl.py does). */
    private fun assetFor(c: JsonObject): Map<String, Any?> {
        val a = c.map("asset")
        val id = c.s("base") ?: c.s("template") ?: return a
        val t = TestData.template(id)
        return if (Components.needsMigration(t, 1)) Components.migrate(t, a, 1).asset else a
    }

    private fun engineFor(c: JsonObject): CheckEngine {
        val base = TestData.template(c.s("base")!!)
        val ovs = c.list("overlays").map { TestData.overlay(it) } + listOfNotNull(c.s("overlay")?.let { TestData.overlay(it) })
        val m = Overlays.merge(base, ovs)
        return CheckEngine(m.template, assetFor(c), mapOf("site_elevation_ft" to 5000.0), c.map("values"),
            computer = TestData.computer, overlays = m.applied)
    }

    @Test fun allCases() {
        val failures = mutableListOf<String>()
        var ran = 0
        for (c in cases) {
            val id = c.s("id")!!
            val exp = c["expected"]
            try {
                val ok: Boolean = when (c.s("kind")) {
                    "glob" -> globMatchAny(c.list("patterns"), c.s("text")) == exp!!.jsonPrimitive.booleanOrNull
                    "model_list" -> modelListMatch(c.list("models"), c.s("text")) == exp!!.jsonPrimitive.booleanOrNull
                    "version" -> Overlays.versionCompatible(c.s("extends"), c.s("base_id")!!, c.s("base_version")!!) == exp!!.jsonPrimitive.booleanOrNull
                    "overlay_status" -> {
                        val st = Overlays.status(TestData.overlay(c.s("overlay")!!), TestData.template(c.s("base")!!), assetFor(c))
                        val want = (exp as? JsonPrimitive)?.takeIf { it !is JsonNull }?.content
                        st?.name?.lowercase() == want
                    }
                    "table_lookup" -> {
                        val t = TestData.template(c.s("template")!!)
                        val got = Overlays.tableLookup2d(t.dataTableById[c.s("table")!!]!!.grid!!,
                            c["row"]!!.jsonPrimitive.doubleOrNull, c["col"]!!.jsonPrimitive.doubleOrNull)
                        val want = (exp as? JsonPrimitive)?.doubleOrNull
                        if (want == null) got == null else got != null && abs(got - want) < 1e-9
                    }
                    "evaluate" -> {
                        val ck = engineFor(c)
                        val f = c.s("field")!!
                        val e = ck.evaluate(f)
                        val x = exp!!.jsonObject
                        val sevOk = e.severity?.word == x.s("severity")
                        val posOk = e.position?.name?.lowercase() == x.s("position")
                        val kindOk = e.target?.kind == x.s("target_kind")
                        val stOk = e.target?.status == x.s("target_status")
                        val vOk = x["value"]?.jsonPrimitive?.doubleOrNull?.let { w ->
                            val g = CheckEngine.numberOf(ck.get(f)); g != null && abs(g - w) < 0.051
                        } ?: true
                        if (!(sevOk && posOk && kindOk && stOk && vOk)) failures += "$id: got sev=${e.severity} pos=${e.position} kind=${e.target?.kind} status=${e.target?.status} value=${ck.get(f)}"
                        sevOk && posOk && kindOk && stOk && vOk
                    }
                    "pattern" -> {
                        val ck = engineFor(c)
                        val tb = ck.template.patternTables.first { it.id == c.s("table") }
                        val top = c["top"]!!.jsonPrimitive.content.toInt()
                        val got = ck.patternScores(tb, 1).take(top).map { listOf(it.row.label, it.hits.toString(), it.compared.toString()) }
                        val want = exp!!.jsonArray.map { r -> r.jsonArray.map { it.jsonPrimitive.content.removeSuffix(".0") } }
                        if (got != want) failures += "$id: got $got"
                        got == want
                    }
                    "fault_lookup" -> {
                        val ck = engineFor(c)
                        val got = ck.faultLookup(c.s("query")!!).map { listOf(it.kind, it.id, it.code, it.scope.word) }
                        val want = exp!!.jsonArray.map { r -> r.jsonArray.map { it.jsonPrimitive.content } }
                        if (got != want) failures += "$id: got $got"
                        got == want
                    }
                    "merge_log" -> {
                        val base = TestData.template(c.s("base")!!)
                        val got = Overlays.merge(base, c.list("overlays").map { TestData.overlay(it) }).log
                        got == exp!!.jsonArray.map { it.jsonPrimitive.content }
                    }
                    else -> { failures += "$id: unknown kind ${c.s("kind")}"; false }
                }
                ran++
                if (!ok && failures.none { it.startsWith("$id:") }) failures += "$id: expected $exp"
            } catch (e: Exception) {
                failures += "$id: ${e::class.simpleName} ${e.message}"
            }
        }
        if (failures.isNotEmpty()) fail("${failures.size} of ${cases.size} phase 2 cases failed:\n" + failures.joinToString("\n"))
        assertEquals(44, ran)
    }
}

/** Every bundled base and every overlay (merged onto its base) passes the import checks. */
class BundledDataTest {
    @Test fun basesValidate() {
        val errs = mutableListOf<String>()
        for (f in TestData.allTemplateFiles()) {
            Validator.template(f.readText(), TestData.refIds).onFailure { errs += "${f.name}: ${(it as ImportException).errors.take(5)}" }
        }
        assertTrue(errs.isEmpty(), errs.joinToString("\n"))
    }

    @Test fun overlaysMergeAndValidate() {
        val errs = mutableListOf<String>()
        val bases = TestData.allTemplateFiles().map { Template.parse(it.readText()) }.associateBy { it.id }
        var n = 0
        for (f in TestData.allOverlayFiles()) {
            val res = Validator.template(f.readText(), TestData.refIds)
            if (res.isFailure) { errs += "${f.name}: ${res.exceptionOrNull()}"; continue }
            val ov = res.getOrThrow()
            val baseId = ov.extends!!.substringBefore('@')
            val base = bases[baseId] ?: run { errs += "${f.name}: base $baseId missing"; null } ?: continue
            val m = Overlays.merge(base, listOf(ov))
            if (m.log.none { it.endsWith("applied") }) errs += "${f.name}: ${m.log}"
            val ie = Validator.integrity(m.template, TestData.refIds)
            if (ie.isNotEmpty()) errs += "${f.name} merged: ${ie.take(5)}"
            n++
        }
        assertTrue(errs.isEmpty(), errs.joinToString("\n"))
        assertTrue(n >= 60, "only $n overlays")
    }

    @Test fun refrigerantsValidate() {
        val errs = mutableListOf<String>()
        File(TestData.dir, "refrigerants").listFiles()!!.filter { it.name.startsWith("r-") }.forEach { f ->
            Validator.refrigerant(f.readText()).onFailure { errs += "${f.name}: ${(it as ImportException).errors.take(3)}" }
        }
        assertTrue(errs.isEmpty(), errs.joinToString("\n"))
    }

    @Test fun everyTemplateRunsWithEmptyAndSampleValues() {
        for (f in TestData.allTemplateFiles()) {
            val t = Template.parse(f.readText())
            val ck = CheckEngine(t, mapOf("refrigerant" to "R-410A", "phase" to "3"), mapOf("site_elevation_ft" to 5000.0), emptyMap(), computer = TestData.computer)
            ck.matchedRules(); ck.flags()
            val r = ReportBuilder.build(ck, ReportHeader("Jake", "2026-12-06 14:20", "Troubleshooting", "Site", null, "U1", t.title, null, null, null, "R-410A", 5000.0), ReportToggles(causes = true))
            assertTrue(r.isNotBlank())
        }
    }
}
