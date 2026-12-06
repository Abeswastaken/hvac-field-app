package fieldapp.engine

import java.io.File
import kotlin.math.abs
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.fail
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

/** Runs every case in tests/golden-cases-phase3.json (handoff phase 3, tools/component_impl.py). */
class Phase3GoldenTest {
    private val cases = FieldAppJson.parseToJsonElement(
        javaClass.getResource("/golden-cases-phase3.json")!!.readText()
    ).jsonObject["cases"]!!.jsonArray.map { it.jsonObject }

    private fun JsonObject.s(k: String) = (this[k] as? JsonPrimitive)?.takeIf { it !is JsonNull }?.content
    private fun JsonObject.list(k: String) = (this[k] as? JsonArray)?.map { it.jsonPrimitive.content } ?: emptyList()
    private fun JsonObject.map(k: String): Map<String, Any?> =
        (this[k] as? JsonObject)?.mapValues { CheckEngine.jsonToAny(it.value) } ?: emptyMap()
    private fun JsonObject.int(k: String) = s(k)?.toDouble()?.toInt()

    /** "p2:<id>" is a phase 2 overlay kept in docs/handoff-phase2/superseded-overlays. */
    private fun overlay(id: String): Template =
        if (id.startsWith("p2:")) Template.parse(File(TestData.dir.parentFile, "docs/handoff-phase2/superseded-overlays/${id.substring(3)}.json").readText())
        else TestData.overlay(id)

    private fun engineFor(c: JsonObject, values: Map<String, Any?> = c.map("values")): CheckEngine {
        val m = Overlays.merge(TestData.template(c.s("base")!!), c.list("overlays").map { overlay(it) })
        return CheckEngine(m.template, c.map("asset"), mapOf("site_elevation_ft" to 5000.0), values,
            computer = TestData.computer, overlays = m.applied)
    }

    /** Numbers compared as doubles (to 3 decimals, as the reference rounds), everything else as text. */
    private fun norm(v: Any?): Any? = when (v) {
        is JsonElement -> norm(CheckEngine.jsonToAny(v))
        is Number -> Math.round(v.toDouble() * 1000) / 1000.0
        is Map<*, *> -> v.entries.associate { it.key.toString() to norm(it.value) }.toSortedMap()
        is List<*> -> v.map { norm(it) }
        else -> v
    }

    @Test fun allCases() {
        val failures = mutableListOf<String>()
        var ran = 0
        for (c in cases) {
            val id = c.s("id")!!
            val exp = norm(c["expected"])
            try {
                val got: Any? = when (c.s("kind")) {
                    "migrate" -> {
                        val r = Components.migrate(TestData.template(c.s("base")!!), c.map("asset"), c.int("from_major") ?: 1)
                        mapOf("asset" to r.asset, "inferred" to r.inferred)
                    }
                    "overlay_status" -> Overlays.status(overlay(c.s("overlay")!!), TestData.template(c.s("base")!!), c.map("asset"))?.name?.lowercase()
                    "item_scope" -> {
                        val ov = overlay(c.s("overlay")!!)
                        val e = c.s("entry")!!
                        val (models, keys) = ov.faultCodes.firstOrNull { it.id == e }?.let { it.models to it.scopeKeys }
                            ?: ov.dataTables.firstOrNull { it.id == e }?.let { it.models to it.scopeKeys }
                            ?: ov.manufacturerNotes.firstOrNull { it.id == e }?.let { it.models to it.scopeKeys }
                            ?: ov.knownIssues.first { it.id == e }.let { it.appliesTo?.models to it.scopeKeys }
                        Overlays.itemScope(models, ov, c.map("asset"), keys).word
                    }
                    "known_issue" -> {
                        val ck = engineFor(c, emptyMap())
                        ck.knownIssueStatus(ck.template.knownIssues.first { it.id == c.s("issue") })
                    }
                    "evaluate" -> {
                        val ck = engineFor(c)
                        val inst = c.int("inst")
                        val e = ck.evaluate(c.s("field")!!, inst)
                        buildMap {
                            put("severity", e.severity?.word); put("position", e.position?.name?.lowercase())
                            put("target_kind", e.target?.kind); put("target_status", e.target?.status)
                            c.s("report_value")?.let { put("value", ck.get(it, inst)) }
                        }
                    }
                    "computed" -> {
                        val ck = engineFor(c)
                        c.list("keys").associateWith { k ->
                            val b = k.indexOf('[')
                            if (b > 0) ck.computed[k] else ck.get(k)
                        }
                    }
                    "visible" -> {
                        val ck = engineFor(c)
                        val mode = c.s("mode")!!
                        val watch = c.list("watch")
                        ck.template.sections.filter { ck.sectionVisible(it, mode) }.map { it.id }.filter { watch.isEmpty() || it in watch }
                    }
                    "fields_visible" -> {
                        val ck = engineFor(c)
                        val inst = c.int("inst")
                        c.list("watch").filter { ck.cond(ck.template.fieldById[it]!!.showIf, inst) }
                    }
                    "rules" -> {
                        val ck = engineFor(c)
                        val only = c.list("only")
                        ck.matchedRules().filter { only.isEmpty() || it.rule.id in only }
                            .map { it.rule.id + (it.instance?.let { i -> "[$i]" } ?: "") }.sorted()
                    }
                    "report_line" -> engineFor(c).reportLine(c.s("field")!!, c.int("inst"))
                    "report_header" -> Components.reportHeader(TestData.template(c.s("base")!!), c.map("asset"))
                    "merge_log" -> Overlays.merge(TestData.template(c.s("base")!!), c.list("overlays").map { overlay(it) }).log
                    "fault_lookup" -> {
                        val ck = engineFor(c)
                        ck.faultLookup(c.s("query")!!).take(c.int("top") ?: 5).map { listOf(it.kind, it.id, it.code, it.scope.word) }
                    }
                    else -> "unknown kind ${c.s("kind")}"
                }
                ran++
                if (norm(got) != exp) failures += "$id: expected $exp got ${norm(got)}"
            } catch (e: Exception) {
                failures += "$id: ${e::class.simpleName} ${e.message}"
            }
        }
        if (failures.isNotEmpty()) fail("${failures.size} of ${cases.size} phase 3 cases failed:\n" + failures.joinToString("\n"))
        assertEquals(65, ran)
    }
}
