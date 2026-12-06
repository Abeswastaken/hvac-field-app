package fieldapp.engine

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject

data class MigrationResult(val asset: Map<String, Any?>, val inferred: List<String>)

/**
 * Phase 3 (APP-SPEC-phase3 C2-C9): system assets made of units. Port of handoff phase 3 tools/component_impl.py
 * for the parts that work on the asset alone: migration, primary-unit mirroring, value lookup over list keys,
 * conditions over asset keys and the per-unit report header.
 */
object Components {
    fun filled(v: Any?): Boolean = when (v) {
        null -> false
        is String -> v.isNotBlank()
        is List<*> -> v.any { filled(it) }
        else -> true
    }

    /** First filled key -> its non-empty values (a scalar gives one value). Empty when none is filled. */
    fun valuesOf(asset: Map<String, Any?>, keys: List<String>): List<Any> {
        for (k in keys) {
            val v = asset[k]
            if (filled(v)) return if (v is List<*>) v.filter { filled(it) }.map { it!! } else listOf(v!!)
        }
        return emptyList()
    }

    /** Asset saved under an older major version -> this version's keys, plus the keys set by inference (C3). */
    fun migrate(t: Template, asset: Map<String, Any?>, fromMajor: Int = 1): MigrationResult {
        val out = LinkedHashMap(asset)
        val inferred = mutableListOf<String>()
        for (m in t.assetKeyMigrations) {
            if (m.fromMajor != fromMajor) continue
            for (e in m.map) {
                if (!out.containsKey(e.from)) continue
                var v = out.remove(e.from)
                if (!filled(v)) continue
                val vals = e.values.orEmpty()
                v = if (v is List<*>) v.map { x -> vals[x?.toString()] ?: x } else vals[v.toString()] ?: v
                if (t.assetFieldByKey[e.to]?.perInstanceOf != null && v !is List<*>) v = listOf(v)
                out[e.to] = v
                if (e.inferred) inferred += e.to
            }
        }
        return MigrationResult(mirrorPrimary(t, out), inferred)
    }

    /** Core make / model / serial follow the primary unit's identity keys. */
    fun mirrorPrimary(t: Template, asset: MutableMap<String, Any?>): MutableMap<String, Any?> {
        val r = t.components.firstOrNull { it.primary }?.role ?: return asset
        for (k in listOf("make", "model", "serial")) {
            val v = asset["$r.$k"]
            if (filled(v)) asset[k] = v
        }
        return asset
    }

    /** True when an asset saved under [savedMajor] needs [migrate] to open with [t]. */
    fun needsMigration(t: Template, savedMajor: Int): Boolean =
        savedMajor < t.majorVersion && t.assetKeyMigrations.any { it.fromMajor == savedMajor }

    private val NEGATIVE_OPS = setOf("ne", "not_in", "not_glob")

    /**
     * A condition over asset keys only (overlay applies_when, known-issue conditions outside a check).
     * A list key is true when any filled instance makes it true; negative operators need every instance (C5).
     * Field references that are not `asset:` resolve to empty.
     */
    fun assetCond(c: JsonElement?, asset: Map<String, Any?>): Boolean {
        if (c == null || c is JsonNull) return true
        val o = c as? JsonObject ?: return false
        (o["all"] as? JsonArray)?.let { a -> return a.all { assetCond(it, asset) } }
        (o["any"] as? JsonArray)?.let { a -> return a.any { assetCond(it, asset) } }
        o["not"]?.let { return !assetCond(it, asset) }
        val op = o.str("op") ?: return false
        val ref = o.str("field") ?: return false
        val value = o["value"]?.let { CheckEngine.jsonToAny(it) }
        val raw = if (ref.startsWith("asset:")) {
            ref.substring(6).split('|').map { asset[it] }.firstOrNull { filled(it) }
        } else null
        val vals: List<Any?> = if (raw is List<*>) raw.filter { filled(it) } else listOf(raw)
        if (op == "empty") return vals.none { filled(it) }
        if (op == "not_empty") return vals.any { filled(it) }
        val entered = vals.filter { filled(it) }
        if (entered.isEmpty()) return false
        val hits = entered.map { valueTest(op, it, value) }
        return if (op in NEGATIVE_OPS) hits.all { it } else hits.any { it }
    }

    /** One value against one operator (same semantics as [CheckEngine.cond]). */
    fun valueTest(op: String, v: Any?, value: Any?): Boolean {
        if (op == "glob" || op == "not_glob") {
            val pats = when (value) { is List<*> -> value.map { it.toString() }; null -> emptyList(); else -> listOf(value.toString()) }
            val txt = if (CheckEngine.isEmptyValue(v)) null else v.toString()
            val hit = globMatchAny(pats, txt)
            return if (op == "glob") hit else (txt != null && !hit)
        }
        if (CheckEngine.isEmptyValue(v)) return false
        return when (op) {
            "eq" -> CheckEngine.looseEq(v, value)
            "ne" -> !CheckEngine.looseEq(v, value)
            "in" -> (value as? List<*>)?.any { CheckEngine.looseEq(v, it) } ?: false
            "not_in" -> (value as? List<*>)?.none { CheckEngine.looseEq(v, it) } ?: true
            "gt", "gte", "lt", "lte" -> {
                val a = CheckEngine.numberOf(v) ?: return false
                val b = CheckEngine.numberOf(value) ?: return false
                when (op) { "gt" -> a > b; "gte" -> a >= b; "lt" -> a < b; else -> a <= b }
            }
            else -> false
        }
    }

    /** Choice label without its bracketed tail ("Air handler", "Gas furnace"). */
    fun typeLabel(t: Template, role: String, v: Any?): String {
        val s = v?.toString() ?: return ""
        val ch = t.assetFieldByKey["$role.type"]?.choices?.firstOrNull { it.value == s } ?: return s
        return ch.label.replace(Regex("""\s*\(.*\)$"""), "").ifBlank { s }
    }

    /** One identity line per unit that has a tag, make, model or serial (C9); repeating units per instance. */
    fun unitLines(t: Template, asset: Map<String, Any?>): List<String> {
        val lines = mutableListOf<String>()
        for (c in t.components) {
            val r = c.role
            val keys = listOf("tag", "type", "make", "model", "serial")
            val vals = keys.associateWith { asset["$r.$it"] }
            val n = vals.values.filterIsInstance<List<*>>().maxOfOrNull { it.size } ?: 1
            for (i in 0 until n) {
                val pick = vals.mapValues { (_, v) -> if (v is List<*>) v.getOrNull(i) else v }
                if (listOf("tag", "make", "model", "serial").none { filled(pick[it]) }) continue
                val label = c.label + if (c.repeat != null) " ${i + 1}" else ""
                val mm = listOf("make", "model").mapNotNull { k -> pick[k]?.takeIf { filled(it) }?.toString() }.joinToString(" ")
                val parts = listOfNotNull(
                    pick["tag"]?.takeIf { filled(it) }?.toString(),
                    pick["type"]?.takeIf { filled(it) }?.let { typeLabel(t, r, it) },
                    mm.ifBlank { null },
                    pick["serial"]?.takeIf { filled(it) }?.let { "s/n $it" },
                )
                lines += "$label: " + parts.joinToString(" · ")
            }
        }
        return lines
    }

    /** First line tag · equipment type · refrigerant, then [unitLines] (golden hdr cases). */
    fun reportHeader(t: Template, asset: Map<String, Any?>): List<String> {
        val head = listOf("tag", "equipment_type", "refrigerant").mapNotNull { asset[it]?.takeIf { v -> filled(v) }?.toString() }
        return listOf(head.joinToString(" · ")) + unitLines(t, asset)
    }

    /** Key the fail note of a pass/fail item is stored under (C8). */
    fun noteKey(t: Template, fid: String, inst: Int?): String =
        if (fid in t.repeatOf) "$fid[${inst ?: 1}]__note" else "${fid}__note"
}
