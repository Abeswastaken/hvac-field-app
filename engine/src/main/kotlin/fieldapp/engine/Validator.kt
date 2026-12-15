package fieldapp.engine

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.jsonObject

/**
 * Import checks for templates and refrigerants (APP-SPEC §12): structural parse, then the integrity checks
 * that handoff tools/tpl_lib.py runs. Any error rejects the import.
 */
object Validator {
    val FIELD_TYPES = setOf("number", "integer", "text", "longtext", "choice", "multichoice", "boolean", "passfail", "date", "photo", "computed")
    val TARGET_KINDS = setOf("range", "max", "min", "relative", "manufacturer", "info")
    val STATUSES = setOf("verified", "secondary", "training_sheet", "practice", "unverified", "conflicting")
    val OPS = setOf("eq", "ne", "gt", "gte", "lt", "lte", "in", "not_in", "empty", "not_empty", "out_of_target", "above_target", "below_target", "in_target", "glob", "not_glob")
    val SEVERITIES = setOf("ok", "watch", "alert", "critical")
    /** Columns every asset has (Asset table), so templates may read them without declaring them. */
    val IMPLICIT_ASSET_KEYS = setOf("tag", "make", "model", "serial", "refrigerant", "controller",
        "drive_make", "drive_model", "compressor_make", "compressor_model", "equipment_type")

    /** Parse + check. Returns the template or the list of errors (by path). */
    fun template(text: String, knownRefIds: Set<String>? = null, requireComplete: Boolean = true): Result<Template> {
        val tree = try { FieldAppJson.parseToJsonElement(text) } catch (e: Exception) {
            return Result.failure(ImportException(listOf("not valid JSON: ${e.message}")))
        }
        val obj = tree as? JsonObject ?: return Result.failure(ImportException(listOf("top level is not an object")))
        val fmt = (obj["format"] as? JsonPrimitive)?.content
        if (fmt != "fieldapp.template") return Result.failure(ImportException(listOf("format: expected fieldapp.template, got $fmt")))
        val t = try { FieldAppJson.decodeFromJsonElement(Template.serializer(), obj) } catch (e: Exception) {
            return Result.failure(ImportException(listOf("structure: ${e.message?.lineSequence()?.firstOrNull()}")))
        }
        if (t.isOverlay) {
            val oe = mutableListOf<String>()
            if (t.extends == null || '@' !in t.extends) oe += "extends: an overlay needs extends '<base>@<x.y.z>'"
            if (t.manufacturer?.make.isNullOrBlank()) oe += "manufacturer.make: required on an overlay"
            // Full integrity runs on the merged template (overlay + its base) at import time.
            return if (oe.isEmpty()) Result.success(t) else Result.failure(ImportException(oe))
        }
        if (t.targetOverrides.isNotEmpty()) return Result.failure(ImportException(listOf("target_overrides: only overlays may have them")))
        val errs = integrity(t, knownRefIds, requireComplete)
        return if (errs.isEmpty()) Result.success(t) else Result.failure(ImportException(errs))
    }

    fun integrity(t: Template, knownRefIds: Set<String>? = null, requireComplete: Boolean = true): List<String> {
        val e = mutableListOf<String>()
        if (!Regex("""^\d+\.\d+\.\d+$""").matches(t.version)) e += "version: '${t.version}' is not semver x.y.z"
        val modeIds = t.modes.map { it.id }.toSet()
        val fids = t.fields.map { it.id }
        fids.groupBy { it }.filter { it.value.size > 1 }.keys.forEach { e += "fields: duplicate id $it" }
        t.sections.map { it.id }.groupBy { it }.filter { it.value.size > 1 }.keys.forEach { e += "sections: duplicate id $it" }
        t.rules.map { it.id }.groupBy { it }.filter { it.value.size > 1 }.keys.forEach { e += "rules: duplicate id $it" }
        val used = t.sections.flatMap { it.fields }
        used.groupBy { it }.filter { it.value.size > 1 }.keys.forEach { e += "sections: field $it in more than one section" }
        (used.toSet() - fids.toSet()).forEach { e += "sections: unknown field $it" }
        if (requireComplete) (fids.toSet() - used.toSet()).forEach { e += "fields.$it: not in any section" }
        val fidSet = fids.toSet()
        val assetKeys = t.assetFields.map { it.key }.toSet() + IMPLICIT_ASSET_KEYS

        fun checkRef(path: String, ref: String) {
            if (ref in CheckEngine.LITERALS) return
            if (ref.startsWith("table:")) { if (ref.substring(6) !in t.dataTableById) e += "$path: unknown data table ${ref.substring(6)}"; return }
            for (alt in ref.split('|')) for (part in alt.split('+')) {
                when {
                    part.startsWith("asset:") -> if (part.substring(6) !in assetKeys) e += "$path: asset key ${part.substring(6)} not in asset_fields"
                    part.startsWith("setting:") -> if (part.substring(8) !in setOf("site_elevation_ft")) e += "$path: unknown setting $part"
                    part.toDoubleOrNull() != null -> {}
                    part !in fidSet -> e += "$path: unknown field $part"
                }
            }
        }
        fun checkCond(path: String, c: JsonElement?) {
            val o = c as? JsonObject ?: return
            (o["all"] as? JsonArray)?.forEachIndexed { i, x -> checkCond("$path.all[$i]", x) }
            (o["any"] as? JsonArray)?.forEachIndexed { i, x -> checkCond("$path.any[$i]", x) }
            o["not"]?.let { checkCond("$path.not", it) }
            val op = o.str("op")
            if (op != null) {
                if (op !in OPS) e += "$path: unknown op $op"
                o.str("field")?.let { checkRef(path, it) } ?: run { e += "$path: missing field" }
            } else if (o["all"] == null && o["any"] == null && o["not"] == null) e += "$path: empty condition"
        }
        fun checkRefs(path: String, refs: List<String>) {
            if (knownRefIds == null) return
            refs.filter { it !in knownRefIds }.forEach { e += "$path: reference id $it not in library" }
        }

        t.sections.forEach { s ->
            val p = "sections.${s.id}"
            s.modes.filter { it !in modeIds }.forEach { e += "$p: unknown mode $it" }
            checkCond("$p.show_if", s.showIf)
            s.repeat?.countFromAsset?.let { if (it !in assetKeys) e += "$p.repeat: asset key $it not in asset_fields" }
            s.repeat?.let { if (it.min > it.max) e += "$p.repeat: min > max" }
        }
        t.fields.forEach { f ->
            val p = "fields.${f.id}"
            if (f.type !in FIELD_TYPES) e += "$p: unknown type ${f.type}"
            if ((f.type == "choice" || f.type == "multichoice") && f.choices.isEmpty()) e += "$p: choice field without choices"
            f.modes?.filter { it !in modeIds }?.forEach { e += "$p: unknown mode $it" }
            f.requiredIn.filter { it !in modeIds }.forEach { e += "$p.required_in: unknown mode $it" }
            checkCond("$p.show_if", f.showIf)
            f.compute?.let { c ->
                if (c.fn !in Computer.KNOWN_FUNCTIONS) e += "$p.compute: unknown fn ${c.fn}"
                c.args.forEach { a -> (a as? JsonPrimitive)?.takeIf { it.isString }?.content?.let { checkRef("$p.compute", it) } }
            }
            if (f.type == "computed" && f.compute == null) e += "$p: computed field without compute"
            f.autoFrom?.let { checkRef("$p.auto_from", it) }
            f.assetLink?.let { if (it.removePrefix("asset:") !in assetKeys) e += "$p.asset_link: asset key $it not in asset_fields" }
            val targets = try { f.targets } catch (x: Exception) { e += "$p.target: ${x.message?.lineSequence()?.firstOrNull()}"; emptyList() }
            targets.forEachIndexed { i, tg ->
                val tp = "$p.target[$i]"
                if (tg.kind !in TARGET_KINDS) e += "$tp: unknown kind ${tg.kind}"
                if (tg.status !in STATUSES) e += "$tp: unknown status ${tg.status}"
                if (tg.severityWhenOut !in SEVERITIES) e += "$tp: unknown severity ${tg.severityWhenOut}"
                tg.bands.forEach { b ->
                    if (b.severity !in SEVERITIES) e += "$tp.bands: unknown severity ${b.severity}"
                    b.minFrom?.let { checkRef("$tp.bands.min_from", it) }
                    b.maxFrom?.let { checkRef("$tp.bands.max_from", it) }
                }
                checkCond("$tp.when", tg.whenCond)
                tg.relativeTo?.let { checkRef("$tp.relative_to", it) }
                tg.minFrom?.let { checkRef("$tp.min_from", it) }
                tg.maxFrom?.let { checkRef("$tp.max_from", it) }
                checkRefs("$tp.refs", tg.refs + tg.examples.mapNotNull { it.ref })
            }
            checkRefs("$p.source_refs", f.sourceRefs)
        }
        t.rules.forEach { r ->
            val p = "rules.${r.id}"
            if (r.status !in STATUSES) e += "$p: unknown status ${r.status}"
            checkCond("$p.when", r.whenCond); checkRefs("$p.refs", r.refs)
        }
        t.patternTables.forEach { pt ->
            val p = "pattern_tables.${pt.id}"
            pt.columns.forEach { if (it.field !in fidSet) e += "$p: unknown column field ${it.field}" }
            checkCond("$p.applies_when", pt.appliesWhen); checkRefs("$p.refs", pt.refs)
            pt.rows.forEach { r -> checkCond("$p.rows[${r.label}].when", r.whenCond) }
        }
        t.knownIssues.forEach { k ->
            if (k.status !in STATUSES) e += "known_issues.${k.id}: unknown status ${k.status}"
            checkCond("known_issues.${k.id}.applies_to.condition", k.appliesTo?.condition); checkRefs("known_issues.${k.id}.refs", k.refs)
        }
        t.manufacturerNotes.forEachIndexed { i, m -> checkRefs("manufacturer_notes[$i].refs", m.refs) }
        return e
    }

    fun refrigerant(text: String): Result<Refrigerant> {
        val errs = mutableListOf<String>()
        val r = try {
            val o = FieldAppJson.parseToJsonElement(text).jsonObject
            if (o.str("format") != "fieldapp.refrigerant") return Result.failure(ImportException(listOf("format: expected fieldapp.refrigerant")))
            Refrigerant(o)
        } catch (e: Exception) {
            return Result.failure(ImportException(listOf("structure: ${e.message?.lineSequence()?.firstOrNull()}")))
        }
        if (r.temps.size < 10) errs += "saturation: fewer than 10 rows"
        for (i in 1 until r.temps.size) {
            if (r.temps[i] <= r.temps[i - 1]) errs += "saturation.rows[$i]: temperature not increasing"
            if (r.pBubble[i] <= r.pBubble[i - 1]) errs += "saturation.rows[$i]: bubble pressure not increasing"
            if (r.pDew[i] <= r.pDew[i - 1]) errs += "saturation.rows[$i]: dew pressure not increasing"
        }
        if (r.pBubble.any { it.isNaN() || it <= 0 } || r.pDew.any { it.isNaN() || it <= 0 }) errs += "saturation: missing or non-positive pressure"
        // Superheated grid shape (review H14): one row per pressure, one cell per temperature, pressures increasing.
        if (r.shH.isNotEmpty()) {
            if (r.shH.size != r.shPressures.size) errs += "superheated_vapor: ${r.shH.size} h rows for ${r.shPressures.size} pressures"
            r.shH.forEachIndexed { i, row -> if (row.size != r.shTemps.size) errs += "superheated_vapor.h_btu_lb[$i]: ${row.size} cells for ${r.shTemps.size} temperatures" }
            for (i in 1 until r.shPressures.size) if (!(r.shPressures[i] > r.shPressures[i - 1])) errs += "superheated_vapor.pressures_psia[$i]: not increasing"
        }
        return if (errs.isEmpty()) Result.success(r) else Result.failure(ImportException(errs.take(50)))
    }
}

class ImportException(val errors: List<String>) : Exception(errors.joinToString("\n"))

/**
 * `extends`: a manufacturer template names `base-id@version` and adds or replaces fields, sections, rules,
 * pattern tables and known issues by id (child wins). Asset fields merge by key, references union.
 */
object TemplateMerge {
    fun baseRef(t: Template): Pair<String, String?>? = t.extends?.let {
        val parts = it.split('@'); parts[0] to parts.getOrNull(1)
    }

    fun merge(base: Template, child: Template): Template {
        fun <T> byId(b: List<T>, c: List<T>, id: (T) -> String): List<T> {
            val cm = c.associateBy(id)
            val out = b.map { cm[id(it)] ?: it }.toMutableList()
            val bIds = b.map(id).toSet()
            out += c.filter { id(it) !in bIds }
            return out
        }
        return base.copy(
            id = child.id,
            version = child.version,
            title = child.title,
            description = child.description ?: base.description,
            equipmentTypes = child.equipmentTypes.ifEmpty { base.equipmentTypes },
            extends = child.extends,
            manufacturer = child.manufacturer ?: base.manufacturer,
            assetFields = byId(base.assetFields, child.assetFields) { it.key },
            modes = byId(base.modes, child.modes) { it.id },
            sections = byId(base.sections, child.sections) { it.id },
            fields = byId(base.fields, child.fields) { it.id },
            rules = byId(base.rules, child.rules) { it.id },
            patternTables = byId(base.patternTables, child.patternTables) { it.id },
            knownIssues = byId(base.knownIssues, child.knownIssues) { it.id },
            manufacturerNotes = base.manufacturerNotes + child.manufacturerNotes,
            references = (base.references + child.references).distinct(),
            statusNote = child.statusNote ?: base.statusNote,
        )
    }
}
