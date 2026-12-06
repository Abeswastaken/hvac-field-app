package fieldapp.engine

import kotlin.math.abs
import kotlin.math.floor

enum class OverlayStatus { APPLY, OFFER }
enum class ItemScope(val word: String) { IN("in"), MODEL_NOT_ENTERED("model_not_entered"), OUT("out") }

data class FaultHit(val kind: String, val id: String, val code: String, val scope: ItemScope, val fault: FaultCode?, val table: DataTable?)

data class MergeResult(val template: Template, val log: List<String>, val applied: List<Template>)

/** Manufacturer overlays (APP-SPEC-phase2 A2-A9), port of handoff phase 2 tools/overlay_impl.py. */
object Overlays {
    fun parseVer(v: String): List<Int> = v.split('.').map { it.toIntOrNull() ?: 0 }

    fun versionCompatible(extends: String?, baseId: String, baseVersion: String): Boolean {
        if (extends == null || '@' !in extends) return false
        val (eid, ever) = extends.split('@', limit = 2)
        if (eid != baseId) return false
        val a = parseVer(ever); val b = parseVer(baseVersion)
        if (a.isEmpty() || b.isEmpty() || a[0] != b[0]) return false
        for (i in 0 until maxOf(a.size, b.size)) {
            val x = a.getOrElse(i) { 0 }; val y = b.getOrElse(i) { 0 }
            if (y != x) return y > x
        }
        return true
    }

    /**
     * Asset keys an overlay reads for [which] (make | model | controller): match_asset first, else the overlay's
     * component keys (`<role>.<which>`), else the plain key (phase 3 C6).
     */
    fun matchKeys(overlay: Template?, which: String): List<String> {
        val m = overlay?.manufacturer
        val ma = m?.matchAsset
        val l = when (which) { "make" -> ma?.make; "model" -> ma?.model; else -> ma?.controller }
        if (!l.isNullOrEmpty()) return l
        if (m?.component != null) return listOf("${m.component}.$which")
        return listOf(which)
    }

    /** apply | offer | null (A3 plus phase 3 C6: component keys, list keys match on any instance, applies_when). */
    fun status(overlay: Template, base: Template, asset: Map<String, Any?>): OverlayStatus? {
        if (!versionCompatible(overlay.extends, base.id, base.version)) return null
        val m = overlay.manufacturer ?: return null
        if (m.appliesWhen != null && !Components.assetCond(m.appliesWhen, asset)) return null
        val names = (listOfNotNull(m.make) + m.aliases).map(::normMake).toSet()
        val makes = Components.valuesOf(asset, matchKeys(overlay, "make"))
        if (makes.any { normMake(it.toString()) in names }) {
            val models = Components.valuesOf(asset, matchKeys(overlay, "model"))
            val list = m.models?.takeIf { it.isNotEmpty() } ?: listOf("*")
            return if (models.isEmpty() || models.any { modelListMatch(list, it.toString()) }) OverlayStatus.APPLY else null
        }
        val ctls = Components.valuesOf(asset, matchKeys(overlay, "controller"))
        if (m.controllers.any { c -> ctls.any { ctlMatch(c, it.toString()) } }) return OverlayStatus.OFFER
        return null
    }

    private fun ctlMatch(a0: String, b0: String): Boolean {
        val a = normMake(a0); val b = normMake(b0)
        if (a.length < 3 || b.length < 3) return a == b
        return a == b || a in b || b in a
    }

    /** Item scope (A6 / phase 3 C7): models compared with [scopeKeys], else the overlay's model keys; any instance in. */
    fun itemScope(models: List<String>?, overlay: Template?, asset: Map<String, Any?>, scopeKeys: List<String>? = null): ItemScope {
        if (models.isNullOrEmpty()) return ItemScope.IN
        val vals = Components.valuesOf(asset, scopeKeys?.takeIf { it.isNotEmpty() } ?: matchKeys(overlay, "model"))
        if (vals.isEmpty()) return ItemScope.MODEL_NOT_ENTERED
        return if (vals.any { modelListMatch(models, it.toString()) }) ItemScope.IN else ItemScope.OUT
    }

    /** Apply overlays in order onto a copy of the base (A5). */
    fun merge(base: Template, overlays: List<Template>): MergeResult {
        var sections = base.sections.toMutableList()
        val fields = base.fields.toMutableList()
        val assetFields = base.assetFields.toMutableList()
        val faults = base.faultCodes.toMutableList()
        val tables = base.dataTables.toMutableList()
        val known = base.knownIssues.toMutableList()
        val notes = base.manufacturerNotes.toMutableList()
        val rules = base.rules.toMutableList()
        val refs = base.references.toMutableList()
        val log = mutableListOf<String>()
        val applied = mutableListOf<Template>()
        val baseLast = base.sections.lastOrNull()?.id

        fun <T> put(list: MutableList<T>, e: T, id: (T) -> String?) {
            val k = id(e)
            val i = if (k == null) -1 else list.indexOfFirst { id(it) == k }
            if (i >= 0) list[i] = e else list += e
        }

        for (ov in overlays) {
            if (!versionCompatible(ov.extends, base.id, base.version)) {
                log += "${ov.id}: not compatible with ${base.id}@${base.version}, skipped"; continue
            }
            val akeys = assetFields.map { it.key }.toSet()
            ov.assetFields.filter { it.key !in akeys }.forEach { assetFields += it }
            ov.fields.forEach { put(fields, it) { f -> f.id } }
            for (s0 in ov.sections) {
                val s = s0.copy(after = null)
                val ids = sections.map { it.id }
                val existing = ids.indexOf(s.id)
                if (existing >= 0) { sections[existing] = s; continue }
                val pos = if (s0.after != null && s0.after in ids) ids.indexOf(s0.after) + 1
                    else if (baseLast != null && baseLast in ids) ids.indexOf(baseLast) else ids.size
                sections.add(pos, s)
            }
            ov.faultCodes.forEach { put(faults, it) { f -> f.id } }
            ov.dataTables.forEach { put(tables, it) { d -> d.id } }
            ov.knownIssues.forEach { put(known, it) { k -> k.id } }
            ov.manufacturerNotes.forEach { put(notes, it) { n -> n.id } }
            ov.rules.forEach { put(rules, it) { r -> r.id } }
            for (o in ov.targetOverrides) {
                val i = fields.indexOfFirst { it.id == o.field }
                if (i < 0) { log += "${ov.id}: override for missing field ${o.field} skipped"; continue }
                val f = fields[i]
                val old: List<kotlinx.serialization.json.JsonElement> = when (val t = f.target) {
                    null -> emptyList()
                    is kotlinx.serialization.json.JsonArray -> t.toList()
                    else -> listOf(t)
                }
                fields[i] = f.copy(target = kotlinx.serialization.json.JsonArray(o.targets + old))
            }
            ov.references.forEach { if (it !in refs) refs += it }
            applied += ov
            log += "${ov.id}: applied"
        }
        val merged = base.copy(
            sections = sections, fields = fields, assetFields = assetFields, faultCodes = faults, dataTables = tables,
            knownIssues = known, manufacturerNotes = notes, rules = rules, references = refs, targetOverrides = emptyList(),
        )
        return MergeResult(merged, log, applied)
    }

    /** Nearest grid point, halves up; outside the grid or a blank cell -> null (A9). */
    fun tableLookup2d(g: Grid, rowV: Double?, colV: Double?): Double? {
        val i = gridIndex(g.rowValues, rowV) ?: return null
        val j = gridIndex(g.colValues, colV) ?: return null
        return g.cells.getOrNull(i)?.getOrNull(j)
    }

    private fun gridIndex(values: List<Double>, v: Double?): Int? {
        if (v == null || values.isEmpty()) return null
        if (values.size == 1) return if (v == values[0]) 0 else null
        val steps = (0 until values.size - 1).map { Math.round((values[it + 1] - values[it]) * 1e9) / 1e9 }.toSet()
        if (steps.size == 1) {
            val st = steps.first()
            val i = floor((v - values[0]) / st + 0.5).toInt()
            return if (i in values.indices) i else null
        }
        var bestD = Double.MAX_VALUE; var bi = 0
        values.forEachIndexed { i, x ->
            val d = abs(v - x)
            if (d < bestD || (d == bestD && x > values[bi])) { bestD = d; bi = i }
        }
        val loGap = if (bi > 0) values[bi] - values[bi - 1] else values[1] - values[0]
        val hiGap = if (bi < values.size - 1) values[bi + 1] - values[bi] else values.last() - values[values.size - 2]
        if (v < values[bi] - loGap / 2 || v >= values[bi] + hiGap / 2) return null
        return bi
    }

    fun faultLookup(t: Template, query: String, scope: (List<String>?, String, List<String>?) -> ItemScope): List<FaultHit> {
        val q = normCode(query)
        if (q.isEmpty()) return emptyList()
        val out = mutableListOf<FaultHit>()
        for (e in t.faultCodes) {
            val keys = setOf(normCode(e.code)) + e.match.map(::normCode)
            if (q in keys) out += FaultHit("code", e.id, e.code, scope(e.models, e.id, e.scopeKeys), e, null)
        }
        if (out.isNotEmpty()) return out
        for (d in t.dataTables) {
            if (d.kind != "fault_list") continue
            for (row in d.rows) {
                val first = row.firstOrNull()?.let { CheckEngine.jsonToAny(it) }?.toString() ?: continue
                if (normCode(first) == q) out += FaultHit("table_row", d.id, first, scope(d.models, d.id, d.scopeKeys), null, d)
            }
        }
        if (out.isNotEmpty() || q.length < 2) return out
        for (e in t.faultCodes) {
            if (q in normCode(e.code) || q in normCode(e.title)) out += FaultHit("text", e.id, e.code, scope(e.models, e.id, e.scopeKeys), e, null)
        }
        return out
    }
}
