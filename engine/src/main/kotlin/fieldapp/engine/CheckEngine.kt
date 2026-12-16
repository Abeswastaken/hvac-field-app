package fieldapp.engine

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.booleanOrNull
import kotlinx.serialization.json.doubleOrNull
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonPrimitive
import kotlin.math.abs

enum class Severity(val word: String) { OK("ok"), WATCH("watch"), ALERT("alert"), CRITICAL("critical");
    companion object { fun of(s: String?) = entries.firstOrNull { it.word == s } }
}

enum class Position { BELOW, IN, ABOVE }

data class Evaluation(
    val severity: Severity?,
    val position: Position?,
    val bandText: String?,
    val target: Target?,
    val lo: Double?,
    val hi: Double?,
    /** True when severity was lowered because the target is unverified/conflicting. */
    val capped: Boolean = false,
)

data class MatchedRule(val rule: Rule, val instance: Int?)

data class PatternScore(val row: PatternRow, val hits: Int, val compared: Int)

data class Flag(val fieldId: String, val instance: Int?, val value: Double, val eval: Evaluation)

/**
 * The template engine (APP-SPEC §5), a port of handoff tools/reference_impl.py `Check`.
 *
 * Values are keyed `field_id` or `field_id[n]` (n from 1) for fields in repeat sections.
 * [entered] holds what the tech typed; computed and auto-filled trend values are derived on every [recompute]
 * and never overwrite entered values. A trend field that the tech set by hand is in [entered] (and in overrides).
 */
class CheckEngine(
    val template: Template,
    asset: Map<String, Any?>,
    settings: Map<String, Any?>,
    entered: Map<String, Any?>,
    repeatCounts: Map<String, Int> = emptyMap(),
    private val computer: Computer,
    /** Overlays merged into [template]; used for item scope (their match_asset keys). */
    val overlays: List<Template> = emptyList(),
) {
    val asset: MutableMap<String, Any?> = asset.toMutableMap()
    val settings: MutableMap<String, Any?> = settings.toMutableMap()
    val entered: MutableMap<String, Any?> = entered.filterValues { !isEmptyValue(it) }.toMutableMap()
    val repeatCounts: MutableMap<String, Int> = repeatCounts.toMutableMap()
    val computed = mutableMapOf<String, Double>()
    val auto = mutableMapOf<String, String>()

    private val t = template
    private val repeatOf = t.repeatOf
    /** asset key -> repeat group its list elements belong to (asset_field.per_instance_of). */
    private val akeyGroup: Map<String, String> = t.assetFields.mapNotNull { a -> a.perInstanceOf?.let { a.key to it } }.toMap()
    /** asset key -> check field linked to it (asset_link): an entered value there wins over the asset (review WF1). */
    private val linkedField: Map<String, String> =
        t.fields.filter { it.assetLink != null }.associate { it.assetLink!!.removePrefix("asset:") to it.id }
    /** Repeat group of the field / rule being worked on: inside it a per-instance asset list resolves per instance (C5). */
    private var ctxGroup: String? = null

    private inline fun <T> inGroup(g: String?, block: () -> T): T {
        val prev = ctxGroup; ctxGroup = g
        try { return block() } finally { ctxGroup = prev }
    }

    private fun inContext(key: String, inst: Int?) = inst != null && ctxGroup != null && akeyGroup[key] == ctxGroup

    init {
        // A plain key for a repeat field means instance 1.
        this.entered.keys.filter { !it.contains("[") && it in repeatOf }.toList().forEach { k -> this.entered.remove(k)?.let { v -> this.entered.putIfAbsent("$k[1]", v) } }
        recompute()
    }

    // ------------------------------------------------------------------ instances
    fun groupRepeat(group: String): Repeat? = t.sections.firstOrNull { it.repeatGroup == group }?.repeat

    fun instanceCount(group: String): Int {
        val rep = groupRepeat(group)
        val fromValues = entered.keys.mapNotNull { k ->
            val b = k.indexOf('[')
            if (b > 0 && repeatOf[k.substring(0, b)] == group) k.substring(b + 1, k.length - 1).toIntOrNull() else null
        }.maxOrNull() ?: 0
        val fromAsset = rep?.countFromAsset?.let { numberOf(asset[it])?.toInt() } ?: 0
        val default = repeatCounts[group] ?: rep?.min ?: 1
        // A repeat counted from the asset shows at least that many instances (phase 3 C5).
        return maxOf(default, fromAsset, fromValues, 1).coerceAtMost(maxOf(rep?.max ?: 8, fromValues))
    }

    fun instances(group: String): List<Int> = (1..instanceCount(group)).toList()

    fun hasRefrigerant(id: String): Boolean = computer.hasRefrigerant(id)

    /** Plausibility warnings (WF3) and the value keys they hold out of flags and rules until confirmed. */
    fun suspects(): List<Suspect> = Plausibility.check(this)
    fun unconfirmed(): Set<String> = Plausibility.unconfirmedKeys(this)

    fun key(fid: String, inst: Int?): String = if (fid in repeatOf) "$fid[${inst ?: 1}]" else fid

    // ------------------------------------------------------------------ value resolution
    /** Resolve an argument / reference (field id, asset:, setting:, a|b, a+b, literal). */
    fun get(ref: Any?, inst: Int? = null): Any? {
        when (ref) {
            null -> return null
            is Number, is Boolean -> return ref
            is JsonElement -> return get(jsonToAny(ref), inst)
        }
        val r = ref.toString()
        if (r in LITERALS || r.startsWith("table:")) return r
        if ('|' in r) {
            for (part in r.split('|')) {
                val v = get(part, inst)
                if (!isEmptyValue(v)) return v
            }
            return null
        }
        if ('+' in r && !r.startsWith("asset:") && !r.startsWith("setting:")) {
            val parts = r.split('+').map { numberOf(get(it, inst)) }
            return if (parts.any { it == null }) null else parts.sumOf { it!! }
        }
        if (r.startsWith("asset:")) {
            val k = r.substring(6)
            linkedField[k]?.let { lf -> entered[key(lf, inst)]?.let { return it } }
            return assetValue(k, inst)
        }
        if (r.startsWith("setting:")) return settings[r.substring(8)]
        return fieldValue(r, inst)
    }

    /** Value of a field; non-repeat fields resolve to their single value from any instance. */
    fun fieldValue(fid: String, inst: Int?): Any? {
        val k = if (fid in repeatOf) "$fid[${inst ?: 1}]" else fid
        if (fid in repeatOf && inst == null) {
            // A repeat field read outside any instance: only meaningful with one instance.
            val g = repeatOf[fid]!!
            if (instanceCount(g) > 1) return null
        }
        return entered[k] ?: computed[k] ?: auto[k] ?: t.fieldById[fid]?.assetLink?.let { inGroup(repeatOf[fid]) { assetValue(it.removePrefix("asset:"), inst) } }
    }

    /** An asset key; a list resolves to the instance's element inside its own repeat group, else only when it has one element. */
    fun assetValue(k: String, inst: Int?): Any? {
        val v = asset[k]
        if (v is List<*>) {
            if (inContext(k, inst)) return v.getOrNull(inst!! - 1)
            return if (v.size == 1) v[0] else null
        }
        return v
    }

    /** True when the field's linked asset value is shown because nothing was entered in the check. */
    fun isFromAsset(fid: String, inst: Int?): Boolean {
        val k = key(fid, inst)
        return t.fieldById[fid]?.assetLink != null && k !in entered && k !in computed && k !in auto && !isEmptyValue(get(fid, inst))
    }

    fun setEntered(fid: String, inst: Int?, value: Any?) {
        val k = key(fid, inst)
        if (isEmptyValue(value)) entered.remove(k) else entered[k] = value
        recompute()
    }

    // ------------------------------------------------------------------ computes
    fun recompute() {
        computed.clear(); auto.clear()
        for (pass in 0 until 12) {
            var changed = false
            for (f in t.fields) {
                val c = f.compute ?: continue
                for (inst in instancesFor(f.id)) {
                    val args = inGroup(repeatOf[f.id]) { c.args.map { get(it, inst) } }
                    val v = if (c.fn == "max_ratio_pct") maxRatioArgs(f, c, args, inst)?.let { computer.call(c.fn, it) }
                        else if (args.any { isEmptyValue(it) }) null
                        else if (c.fn == "table_lookup_2d") tableLookup(args)
                        else computer.call(c.fn, args)
                    val k = key(f.id, inst)
                    if (v == null) {
                        if (computed.remove(k) != null) changed = true
                    } else if (computed[k] != v) {
                        computed[k] = v; changed = true
                    }
                }
            }
            changed = runAutoFrom() || changed
            if (!changed) return
        }
    }

    /**
     * max_ratio_pct(L1, L2, ..., rating) (audit ELEC-3): the highest leg against the rating. L1 and the rating are
     * required; other legs count only when they have a value and are shown (L2 / L3 are hidden on single phase).
     */
    private fun maxRatioArgs(f: Field, c: ComputeSpec, args: List<Any?>, inst: Int?): List<Any?>? {
        if (args.size < 2 || isEmptyValue(args.first()) || isEmptyValue(args.last())) return null
        val legs = args.dropLast(1).filterIndexed { i, v ->
            if (i == 0) return@filterIndexed true
            if (isEmptyValue(v)) return@filterIndexed false
            val ref = (c.args[i] as? JsonPrimitive)?.takeIf { it.isString }?.content
            ref == null || ref !in t.fieldById || inGroup(repeatOf[f.id]) { isShown(ref, inst) }
        }
        return legs + args.last()
    }

    /** Gauge reading at a perfect vacuum at this site (minus the atmosphere the gauge is zeroed to; audit DX-2). */
    fun perfectVacuumPsig(): Double = computer.perfectVacuumPsig(numberOf(settings["site_elevation_ft"]) ?: 0.0)

    private fun tableLookup(args: List<Any?>): Double? {
        val id = args.getOrNull(0)?.toString()?.removePrefix("table:") ?: return null
        val grid = t.dataTableById[id]?.grid ?: return null
        return Overlays.tableLookup2d(grid, numberOf(args.getOrNull(1)), numberOf(args.getOrNull(2)))
    }

    private fun instancesFor(fid: String): List<Int?> = repeatOf[fid]?.let { instances(it) } ?: listOf(null)

    private fun runAutoFrom(): Boolean {
        var changed = false
        for (f in t.fields) {
            val src = f.autoFrom ?: continue
            for (inst in instancesFor(f.id)) {
                val k = key(f.id, inst)
                if (k in entered) continue  // tech's own choice wins
                var newV: String? = null
                for (a in src.split('|')) {
                    val pos = evaluate(a, inst).position
                    if (pos != null) {
                        newV = when (pos) { Position.BELOW -> "low"; Position.IN -> "normal"; Position.ABOVE -> "high" }
                        break
                    }
                }
                if (newV == null) {
                    if (auto.remove(k) != null) changed = true
                } else if (auto[k] != newV) {
                    auto[k] = newV; changed = true
                }
            }
        }
        return changed
    }

    fun isAuto(fid: String, inst: Int?) = key(fid, inst) in auto && key(fid, inst) !in entered

    // ------------------------------------------------------------------ targets
    fun pickTarget(f: Field, inst: Int?): Target? =
        f.targets.firstOrNull { it.whenCond == null || cond(it.whenCond, inst) }

    fun bounds(tg: Target, inst: Int?): Pair<Double?, Double?> {
        var lo = tg.min; var hi = tg.max
        if (tg.kind == "relative" && tg.relativeTo != null) {
            numberOf(get(tg.relativeTo, inst))?.let { r ->
                tg.minPct?.let { lo = r * (1 + it / 100.0) }
                tg.maxPct?.let { hi = r * (1 + it / 100.0) }
                tg.minOffset?.let { lo = r + it }
                tg.maxOffset?.let { hi = r + it }
            }
        }
        tg.minFrom?.let { numberOf(get(it, inst))?.let { v -> lo = v } }
        tg.maxFrom?.let { numberOf(get(it, inst))?.let { v -> hi = v } }
        return lo to hi
    }

    fun evaluate(fid: String, inst: Int? = null): Evaluation = inGroup(repeatOf[fid]) { evaluateIn(fid, inst) }

    private fun evaluateIn(fid: String, inst: Int?): Evaluation {
        val f = t.fieldById[fid] ?: return Evaluation(null, null, null, null, null, null)
        val raw = get(fid, inst)
        val tg = pickTarget(f, inst)
        val v = if (raw is Boolean) null else numberOf(raw)
        if (v == null || tg == null || tg.kind == "info") return Evaluation(null, null, null, tg, null, null)
        val x = if (tg.abs) abs(v) else v
        var (lo, hi) = bounds(tg, inst)
        if (tg.kind == "relative" && tg.relativeTo != null && numberOf(get(tg.relativeTo, inst)) == null &&
            tg.minFrom == null && tg.maxFrom == null
        ) { lo = tg.min; hi = tg.max }
        if (lo == null && hi == null && tg.bands.isEmpty()) return Evaluation(null, null, null, tg, null, null)
        val pos = when {
            lo == null && hi == null -> null
            lo != null && x < lo -> Position.BELOW
            hi != null && x > hi -> Position.ABOVE
            else -> Position.IN
        }
        var sev: Severity? = null; var text: String? = null
        for (b in tg.bands) {
            val bLo = b.minFrom?.let { numberOf(get(it, inst)) } ?: b.min
            val bHi = b.maxFrom?.let { numberOf(get(it, inst)) } ?: b.max
            if (b.contains(x, bLo, bHi)) {
                sev = Severity.of(b.severity); text = b.text; break
            }
        }
        if (sev == null && pos != null) {
            sev = if (pos == Position.IN) Severity.OK else Severity.of(tg.severityWhenOut) ?: Severity.ALERT
        }
        var capped = false
        if (sev != null && tg.status in CAPPED_STATUS && sev.ordinal > Severity.WATCH.ordinal) {
            sev = Severity.WATCH; capped = true
        }
        return Evaluation(sev, pos, text, tg, lo, hi, capped)
    }

    /**
     * Section and field show_if hold for this value (mode not considered). A reading hidden by a choice is kept
     * but leaves flags, rules' report and the report (review WF4).
     */
    fun isShown(fid: String, inst: Int?): Boolean {
        val s = t.sectionOf[fid] ?: return true
        val f = t.fieldById[fid] ?: return true
        return cond(s.showIf, inst) && cond(f.showIf, inst)
    }

    /** Every evaluated value with a non-ok severity, in template order; readings hidden by a choice are left out. */
    fun flags(): List<Flag> {
        val out = mutableListOf<Flag>()
        val held = unconfirmed()
        for (s in t.sections) for (fid in s.fields) {
            val f = t.fieldById[fid] ?: continue
            val insts: List<Int?> = s.repeatGroup?.let { instances(it) } ?: listOf(null)
            for (inst in insts) {
                if (!isShown(fid, inst)) continue
                if (key(fid, inst) in held) continue
                if (out.any { it.fieldId == fid && it.instance == inst }) continue
                val e = evaluate(fid, inst)
                val v = numberOf(get(fid, inst)) ?: continue
                if (e.severity != null && e.severity != Severity.OK) out += Flag(f.id, inst, v, e)
            }
        }
        return out
    }

    // ------------------------------------------------------------------ conditions
    fun cond(c: JsonElement?, inst: Int? = null): Boolean {
        if (c == null || c is JsonNull) return true
        val o = c as? JsonObject ?: return false
        o["all"]?.let { a -> return a.jsonArray.all { cond(it, inst) } }
        o["any"]?.let { a -> return a.jsonArray.any { cond(it, inst) } }
        o["not"]?.let { return !cond(it, inst) }
        val op = o.str("op") ?: return false
        val ref = o.str("field") ?: return false
        val value = o["value"]?.let { jsonToAny(it) }
        when (op) {
            "out_of_target", "above_target", "below_target", "in_target" -> {
                val pos = evaluate(ref, inst).position
                return when (op) {
                    "out_of_target" -> pos == Position.BELOW || pos == Position.ABOVE
                    "above_target" -> pos == Position.ABOVE
                    "below_target" -> pos == Position.BELOW
                    else -> pos == Position.IN
                }
            }
        }
        if (ref.startsWith("asset:") && '|' !in ref) {
            val k = ref.substring(6)
            val lv = asset[k]
            if (lv is List<*> && !inContext(k, inst) && !(linkedField[k]?.let { entered.containsKey(key(it, inst)) } ?: false)) {
                val vals = lv.filter { !isEmptyValue(it) }
                if (op == "empty") return vals.isEmpty()
                if (op == "not_empty") return vals.isNotEmpty()
                if (vals.isEmpty()) return false
                val hits = vals.map { Components.valueTest(op, it, value) }
                return if (op in NEGATIVE_OPS) hits.all { it } else hits.any { it }
            }
        }
        val v = get(ref, inst)
        if (op == "glob" || op == "not_glob") {
            val pats = when (value) { is List<*> -> value.map { it.toString() }; null -> emptyList(); else -> listOf(value.toString()) }
            val txt = if (isEmptyValue(v)) null else v.toString()
            val hit = globMatchAny(pats, txt)
            return if (op == "glob") hit else (txt != null && !hit)
        }
        if (op == "empty") return isEmptyValue(v)
        if (op == "not_empty") return !isEmptyValue(v)
        if (isEmptyValue(v)) return false
        return when (op) {
            "eq" -> looseEq(v, value)
            "ne" -> !looseEq(v, value)
            "in" -> (value as? List<*>)?.any { looseEq(v, it) } ?: false
            "not_in" -> (value as? List<*>)?.none { looseEq(v, it) } ?: true
            "gt", "gte", "lt", "lte" -> {
                val a = numberOf(v) ?: return false
                val b = numberOf(value) ?: return false
                when (op) { "gt" -> a > b; "gte" -> a >= b; "lt" -> a < b; else -> a <= b }
            }
            else -> false
        }
    }

    private fun fieldsIn(c: JsonElement?, acc: MutableSet<String>): Set<String> {
        val o = c as? JsonObject ?: return acc
        o.str("field")?.let { f -> if (f in t.fieldById) acc += f }
        (o["all"] as? JsonArray)?.forEach { fieldsIn(it, acc) }
        (o["any"] as? JsonArray)?.forEach { fieldsIn(it, acc) }
        o["not"]?.let { fieldsIn(it, acc) }
        return acc
    }

    private fun groupsIn(c: JsonElement?, acc: MutableSet<String>): Set<String> {
        val o = c as? JsonObject ?: return acc
        o.str("field")?.let { f -> repeatOf[f]?.let { acc += it } }
        (o["all"] as? JsonArray)?.forEach { groupsIn(it, acc) }
        (o["any"] as? JsonArray)?.forEach { groupsIn(it, acc) }
        o["not"]?.let { groupsIn(it, acc) }
        return acc
    }

    // ------------------------------------------------------------------ visibility / completion
    fun sectionVisible(s: Section, mode: String, inst: Int? = null): Boolean =
        mode in s.modes && cond(s.showIf, inst)

    fun fieldVisible(f: Field, s: Section, mode: String, inst: Int? = null): Boolean =
        sectionVisible(s, mode, inst) && (f.modes == null || mode in f.modes) && cond(f.showIf, inst)

    /** Visible required fields still empty in this mode (soft warning). */
    fun missingRequired(mode: String): List<Pair<Field, Int?>> {
        val out = mutableListOf<Pair<Field, Int?>>()
        for (s in t.sections) for (fid in s.fields) {
            val f = t.fieldById[fid] ?: continue
            if (mode !in f.requiredIn) continue
            val insts: List<Int?> = s.repeatGroup?.let { instances(it) } ?: listOf(null)
            for (inst in insts) if (fieldVisible(f, s, mode, inst) && isEmptyValue(get(fid, inst))) out += f to inst
        }
        return out.distinctBy { it.first.id to it.second }
    }

    // ------------------------------------------------------------------ rules, causes, patterns
    fun matchedRules(): List<MatchedRule> {
        val out = mutableListOf<MatchedRule>()
        val held = unconfirmed()
        for (r in t.rules) {
            val groups = groupsIn(r.whenCond, mutableSetOf())
            val g = if (groups.size == 1) groups.first() else null
            val insts: List<Int?> = if (g != null) instances(g) else listOf(null)
            val refs = fieldsIn(r.whenCond, mutableSetOf())
            for (inst in insts) {
                // a rule that reads an unconfirmed suspect value doesn't fire (WF3)
                if (held.isNotEmpty() && refs.any { f -> if (f in repeatOf && inst == null) instances(repeatOf[f]!!).any { key(f, it) in held } else key(f, inst) in held }) continue
                if (inGroup(g) { cond(r.whenCond, inst) }) out += MatchedRule(r, if (g != null) inst else null)
            }
        }
        return out
    }

    /** Score = sum over matched rules of 1/position; ties keep first-seen order. */
    fun rankedCauses(rules: List<MatchedRule> = matchedRules()): List<Pair<String, Double>> {
        val score = LinkedHashMap<String, Double>()
        for (m in rules) m.rule.possibleCauses.forEachIndexed { i, c -> score[c] = (score[c] ?: 0.0) + 1.0 / (i + 1) }
        return score.entries.mapIndexed { i, e -> Triple(e.key, e.value, i) }
            .sortedWith(compareBy({ -it.second }, { it.third })).map { it.first to it.second }
    }

    /**
     * Rows ranked by evidence: rows with no observed cell last, then fewest contradicting cells, then most matching
     * cells, then table order (audit DX-1: a row that matches every scored cell is never placed below a row that
     * contradicts one). Rows whose `when` fails (e.g. TXV-bulb rows on a piston system, audit DX-2) are left out.
     */
    fun patternScores(table: PatternTable, inst: Int? = 1): List<PatternScore> {
        val group = table.columns.firstNotNullOfOrNull { repeatOf[it.field] }
        return table.rows.filter { row -> row.whenCond == null || inGroup(group) { cond(row.whenCond, inst) } }.map { row ->
            var hits = 0; var n = 0
            for (col in table.columns) {
                val cell = row.cells[col.field] ?: "any"
                val obs = get(col.field, inst)
                if (cell == "any" || isEmptyValue(obs)) continue
                n++
                val o = obs.toString()
                val hit = when (cell) {
                    "normal_or_high" -> o == "normal" || o == "high"
                    "normal_or_low" -> o == "normal" || o == "low"
                    else -> o == cell
                }
                if (hit) hits++
            }
            PatternScore(row, hits, n)
        }.sortedWith(compareBy({ if (it.compared == 0) 1 else 0 }, { it.compared - it.hits }, { -it.hits }))
    }

    fun patternApplies(table: PatternTable, inst: Int?): Boolean = cond(table.appliesWhen, inst)

    // ------------------------------------------------------------------ known issues / manufacturer notes
    /** Scope of an overlay item with a model list (A6, phase 3 C7). */
    fun itemScope(models: List<String>?, entryId: String? = null, scopeKeys: List<String>? = null): ItemScope =
        Overlays.itemScope(models, overlayFor(entryId), asset, scopeKeys)

    /** The applied overlay an entry came from, or null for a base entry. */
    fun overlayFor(entryId: String?): Template? {
        if (entryId == null) return null
        return overlays.lastOrNull { o ->
            o.faultCodes.any { it.id == entryId } || o.dataTables.any { it.id == entryId } ||
                o.fields.any { it.id == entryId } || o.knownIssues.any { it.id == entryId } ||
                o.manufacturerNotes.any { it.id == entryId }
        }
    }

    /** Fault-code search across the merged template (A8). */
    fun faultLookup(query: String): List<FaultHit> = Overlays.faultLookup(t, query) { models, id, keys -> itemScope(models, id, keys) }

    private fun scopeWord(s: ItemScope) = when (s) { ItemScope.IN -> SHOW; ItemScope.MODEL_NOT_ENTERED -> NOT_ENTERED; ItemScope.OUT -> HIDE }

    /**
     * show | not_entered | hide for a base item naming a make (phase 3 C7, review H5).
     * With a component: that unit's make and model. Without: every make key of the asset (make, `<role>.make`,
     * `<x>_make`), each with its paired model key, so a Copeland compressor or an ABB drive on another make's unit
     * still matches. Aliases come from applied overlays of the same make.
     */
    private fun baseItemStatus(make: String?, models: List<String>?, component: String?, scopeKeys: List<String>?): String {
        if (!scopeKeys.isNullOrEmpty()) {
            if (models.isNullOrEmpty()) return SHOW
            val vals = Components.valuesOf(asset, scopeKeys)
            if (vals.isEmpty()) return NOT_ENTERED
            return if (vals.any { modelListMatch(models, it.toString()) }) SHOW else HIDE
        }
        val pairs: List<Pair<String, String>> = if (component != null) listOf("$component.make" to "$component.model")
            else buildList {
                add("make" to "model")
                asset.keys.filter { it.endsWith(".make") }.forEach { add(it to it.removeSuffix(".make") + ".model") }
                asset.keys.filter { it.endsWith("_make") }.forEach { add(it to it.removeSuffix("_make") + "_model") }
            }
        var pending = false
        var modelKeys = pairs.map { it.second }
        if (make != null) {
            val names = (listOf(make) + overlays.filter { o -> o.manufacturer?.make?.let { normMake(it) == normMake(make) } == true }
                .flatMap { it.manufacturer!!.aliases } +
                (t.manufacturer?.takeIf { m -> m.make?.let { normMake(it) == normMake(make) } == true }?.aliases ?: emptyList()))
                .map(::normMake).toSet()
            val filledPairs = pairs.filter { Components.filled(asset[it.first]) }
            if (filledPairs.isEmpty()) pending = true
            else {
                val hit = filledPairs.filter { p -> Components.valuesOf(asset, listOf(p.first)).any { normMake(it.toString()) in names } }
                if (hit.isEmpty()) return HIDE
                modelKeys = hit.map { it.second }
            }
        }
        if (!models.isNullOrEmpty()) {
            val vals = modelKeys.flatMap { Components.valuesOf(asset, listOf(it)) }
            if (vals.isEmpty()) return NOT_ENTERED
            if (vals.none { modelListMatch(models, it.toString()) }) return HIDE
        }
        return if (pending) NOT_ENTERED else SHOW
    }

    /** show | not_entered | hide (phase 3 C7). In an overlay the overlay match settled the make: only item scope. */
    fun knownIssueStatus(ki: KnownIssue): String {
        val at = ki.appliesTo
        if (at?.condition != null && !cond(at.condition)) return HIDE
        overlayFor(ki.id)?.let { ov -> return scopeWord(Overlays.itemScope(ki.appliesTo?.models, ov, asset, ki.scopeKeys)) }
        return baseItemStatus(at?.make, at?.models, at?.component, ki.scopeKeys)
    }

    fun manufacturerNoteStatus(n: ManufacturerNote): String {
        overlayFor(n.id)?.let { ov -> return scopeWord(Overlays.itemScope(n.models, ov, asset, n.scopeKeys)) }
        return baseItemStatus(n.make, n.models, n.component, n.scopeKeys)
    }

    fun applicableKnownIssues(): List<KnownIssue> = t.knownIssues.filter { knownIssueStatus(it) != HIDE }

    fun applicableManufacturerNotes(): List<ManufacturerNote> = t.manufacturerNotes.filter { manufacturerNoteStatus(it) != HIDE }

    // ------------------------------------------------------------------ fail notes
    fun noteKey(fid: String, inst: Int?): String = Components.noteKey(t, fid, inst)

    /** The fail note of a pass/fail item, only while the value is Fail (C8). */
    fun failNote(fid: String, inst: Int?): String? {
        val f = t.fieldById[fid] ?: return null
        if (f.type != "passfail" || !f.failNote || get(fid, inst)?.toString() != "fail") return null
        return entered[noteKey(fid, inst)]?.toString()?.trim()?.takeIf { it.isNotEmpty() }
    }

    /** "label: value" as the golden report_line cases give it (C8). */
    fun reportLine(fid: String, inst: Int?): String {
        val f = t.fieldById[fid] ?: return fid
        val v = get(fid, inst)
        if (f.type == "passfail") {
            if (isEmptyValue(v)) return "${f.label}: not checked"
            val word = when (v.toString()) { "pass" -> "PASS"; "fail" -> "FAIL"; "na" -> "N/A"; else -> v.toString() }
            return failNote(fid, inst)?.let { "${f.label}: FAIL ($it)" } ?: "${f.label}: $word"
        }
        return "${f.label}: ${v ?: ""}${if (f.unit != null && v != null) " ${f.unit}" else ""}"
    }

    companion object {
        val LITERALS = setOf("dew", "bubble", "mid", "W", "kW")
        val CAPPED_STATUS = setOf("unverified", "conflicting")
        val NEGATIVE_OPS = setOf("ne", "not_in", "not_glob")
        const val SHOW = "show"
        const val NOT_ENTERED = "not_entered"
        const val HIDE = "hide"

        fun isEmptyValue(v: Any?): Boolean = v == null || (v is String && v.isBlank()) || (v is Collection<*> && v.isEmpty())

        fun numberOf(v: Any?): Double? = when (v) {
            null -> null
            is Boolean -> null
            is Number -> v.toDouble().takeIf { it.isFinite() }
            is String -> v.trim().toDoubleOrNull()
            else -> null
        }

        fun looseEq(a: Any?, b: Any?): Boolean {
            if (a == null || b == null) return a == b
            val na = numberOf(a); val nb = numberOf(b)
            if (na != null && nb != null) return na == nb
            return a.toString().equals(b.toString(), ignoreCase = false)
        }

        fun jsonToAny(e: JsonElement): Any? = when (e) {
            is JsonNull -> null
            is JsonPrimitive -> if (e.isString) e.content else e.booleanOrNull ?: e.doubleOrNull ?: e.content
            is JsonArray -> e.map { jsonToAny(it) }
            is JsonObject -> e.mapValues { jsonToAny(it.value) }
        }
    }
}
