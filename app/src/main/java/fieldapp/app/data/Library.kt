package fieldapp.app.data

import android.content.Context
import fieldapp.engine.FieldAppJson
import fieldapp.engine.Overlays
import fieldapp.engine.Refrigerant
import fieldapp.engine.RefrigerantProvider
import fieldapp.engine.Template
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

/** A template, overlay or refrigerant available to the app, bundled or imported. */
data class LibEntry(val kind: String, val id: String, val version: String, val json: String, val source: String)

/**
 * Everything the engine reads: bundled files from assets (data/ in the repo) plus imports stored in Room.
 * The highest version of each id is the active one for new checks.
 */
class Library(private val ctx: Context) {
    @Volatile private var entries: List<LibEntry> = emptyList()
    private val tplCache = mutableMapOf<String, Template>()
    private val refCache = mutableMapOf<String, Refrigerant?>()
    @Volatile private var refs: Map<String, JsonObject>? = null
    @Volatile private var statusLegend: Map<String, String> = emptyMap()

    fun bundled(): List<LibEntry> {
        val out = mutableListOf<LibEntry>()
        val am = ctx.assets
        for (f in am.list("templates").orEmpty().filter { it.endsWith(".json") && it != "index.json" }) {
            val txt = am.open("templates/$f").bufferedReader().readText()
            val o = FieldAppJson.parseToJsonElement(txt).jsonObject
            out += LibEntry("template", o.s("id"), o.s("version"), txt, "bundled")
        }
        for (f in am.list("overlays").orEmpty().filter { it.endsWith(".json") && it != "index.json" }) {
            val txt = am.open("overlays/$f").bufferedReader().readText()
            val o = FieldAppJson.parseToJsonElement(txt).jsonObject
            out += LibEntry("overlay", o.s("id"), o.s("version"), txt, "bundled")
        }
        for (f in am.list("refrigerants").orEmpty().filter { it.startsWith("r-") && it.endsWith(".json") }) {
            val txt = am.open("refrigerants/$f").bufferedReader().readText()
            val o = FieldAppJson.parseToJsonElement(txt).jsonObject
            out += LibEntry("refrigerant", o.s("id"), "1.0.0", txt, "bundled")
        }
        return out
    }

    @Synchronized
    fun load(imported: List<LibraryItemEntity>) {
        entries = bundled() + imported.filter { it.kind != "references" }
            .map { LibEntry(it.kind, it.itemId, it.version, it.json, it.source) }
        tplCache.clear(); refCache.clear()
        val extraRefs = imported.filter { it.kind == "references" }
        loadReferences(extraRefs.map { it.json })
    }

    private fun loadReferences(extra: List<String>) {
        val txt = ctx.assets.open("references.json").bufferedReader().readText()
        val root = FieldAppJson.parseToJsonElement(txt).jsonObject
        val m = LinkedHashMap<String, JsonObject>()
        root["references"]!!.jsonArray.forEach { r -> m[r.jsonObject.s("id")] = r.jsonObject }
        (root["status_legend"] as? JsonObject)?.let { sl -> statusLegend = sl.mapValues { (it.value as JsonPrimitive).content } }
        for (e in extra) {
            runCatching {
                val arr = FieldAppJson.parseToJsonElement(e).let { (it as? JsonObject)?.get("references") ?: it } as JsonArray
                arr.forEach { r -> m.putIfAbsent(r.jsonObject.s("id"), r.jsonObject) }
            }
        }
        refs = m
    }

    fun reference(id: String): JsonObject? = refs?.get(id)
    fun referenceIds(): Set<String> = refs?.keys ?: emptySet()
    fun statusMeaning(status: String): String? = statusLegend[status]

    fun all(kind: String): List<LibEntry> = entries.filter { it.kind == kind }

    private fun newest(list: List<LibEntry>): List<LibEntry> = list.groupBy { it.id }.values.map { g ->
        g.maxWith(compareBy<LibEntry>({ Overlays.parseVer(it.version).getOrElse(0) { 0 } }, { Overlays.parseVer(it.version).getOrElse(1) { 0 } },
            { Overlays.parseVer(it.version).getOrElse(2) { 0 } }, { if (it.source == "bundled") 0 else 1 }))
    }

    /** Active base templates (newest version of each id), sorted by title. */
    fun baseTemplates(): List<Template> = newest(all("template")).map { parse(it) }.filter { !it.isOverlay }.sortedBy { it.title }

    fun template(id: String): Template? = newest(all("template").filter { it.id == id }).firstOrNull()?.let { parse(it) }

    fun overlaysFor(base: Template): List<Template> = newest(all("overlay")).map { parse(it) }
        .filter { Overlays.versionCompatible(it.extends, base.id, base.version) }.sortedBy { it.manufacturer?.make ?: it.title }

    fun overlay(id: String): Template? = newest(all("overlay").filter { it.id == id }).firstOrNull()?.let { parse(it) }

    fun jsonOf(t: Template): String = entries.first { it.id == t.id && it.version == t.version && it.kind == (if (t.isOverlay) "overlay" else "template") }.json

    fun parse(e: LibEntry): Template = synchronized(tplCache) {
        tplCache.getOrPut("${e.kind}:${e.id}@${e.version}:${e.source}") { Template.parse(e.json) }
    }

    fun refrigerantIds(): List<String> = all("refrigerant").map { it.id }.distinct().sortedWith(compareBy({ refSortKey(it) }, { it }))

    private fun refSortKey(id: String): Int = id.removePrefix("R-").takeWhile { it.isDigit() }.toIntOrNull() ?: 9999

    /** Raw JSON of the active refrigerant file for [id] (snapshotted into each check, review C2). */
    fun refrigerantJson(id: String): String? = all("refrigerant").filter { it.id.equals(id, true) }.lastOrNull()?.json

    val refrigerants = RefrigerantProvider { id ->
        synchronized(refCache) {
            refCache.getOrPut(id) {
                all("refrigerant").filter { it.id.equals(id, true) }.lastOrNull()?.let { runCatching { Refrigerant.parse(it.json) }.getOrNull() }
            }
        }
    }

    companion object {
        private fun JsonObject.s(k: String) = this[k]!!.jsonPrimitive.content
    }
}
