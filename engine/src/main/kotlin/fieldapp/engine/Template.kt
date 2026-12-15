package fieldapp.engine

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.decodeFromJsonElement

/** Lenient JSON used for every bundled or imported data file. */
val FieldAppJson = Json {
    ignoreUnknownKeys = true
    isLenient = true
    explicitNulls = false
    encodeDefaults = false
}

@Serializable
data class Choice(val value: String, val label: String)

@Serializable
data class Mode(val id: String, val title: String, val description: String? = null)

@Serializable
data class Repeat(
    val label: String? = null,
    val group: String? = null,
    val min: Int = 1,
    val max: Int = 8,
    @SerialName("count_from_asset") val countFromAsset: String? = null,
)

@Serializable
data class Section(
    val id: String,
    val title: String,
    val description: String? = null,
    val group: String? = null,
    val modes: List<String>,
    val fields: List<String>,
    val repeat: Repeat? = null,
    @SerialName("show_if") val showIf: JsonElement? = null,
    val after: String? = null,
    /** Phase 3: the unit (component role) this section checks; null = whole system. */
    val component: String? = null,
) {
    val repeatGroup: String? get() = repeat?.let { it.group ?: id }
}

@Serializable
data class ComputeSpec(val fn: String, val args: List<JsonElement>)

@Serializable
data class Band(
    val min: Double? = null,
    val max: Double? = null,
    val severity: String,
    val text: String,
    /** Edge belongs to the next band (review C3): x > min instead of x >= min. */
    @SerialName("min_exclusive") val minExclusive: Boolean = false,
    /** Edge belongs to the next band (review C3): x < max instead of x <= max. */
    @SerialName("max_exclusive") val maxExclusive: Boolean = false,
    /** Edge taken from a field / asset / setting value when it has one, else [min] (audit M23: altitude-derated limits). */
    @SerialName("min_from") val minFrom: String? = null,
    /** Edge taken from a field / asset / setting value when it has one, else [max]. */
    @SerialName("max_from") val maxFrom: String? = null,
) {
    fun contains(x: Double, lo: Double? = min, hi: Double? = max): Boolean =
        (lo == null || (if (minExclusive) x > lo else x >= lo)) && (hi == null || (if (maxExclusive) x < hi else x <= hi))
}

@Serializable
data class Example(val text: String, val min: Double? = null, val max: Double? = null, val ref: String? = null)

@Serializable
data class Target(
    @SerialName("when") val whenCond: JsonElement? = null,
    val kind: String,
    val min: Double? = null,
    val max: Double? = null,
    @SerialName("relative_to") val relativeTo: String? = null,
    @SerialName("min_pct") val minPct: Double? = null,
    @SerialName("max_pct") val maxPct: Double? = null,
    @SerialName("min_offset") val minOffset: Double? = null,
    @SerialName("max_offset") val maxOffset: Double? = null,
    val abs: Boolean = false,
    val unit: String? = null,
    val bands: List<Band> = emptyList(),
    @SerialName("severity_when_out") val severityWhenOut: String = "alert",
    val text: String,
    val examples: List<Example> = emptyList(),
    val refs: List<String> = emptyList(),
    val status: String,
    @SerialName("min_from") val minFrom: String? = null,
    @SerialName("max_from") val maxFrom: String? = null,
)

@Serializable
data class Field(
    val id: String,
    val label: String,
    @SerialName("short_label") val shortLabel: String? = null,
    val type: String,
    val unit: String? = null,
    val decimals: Int? = null,
    val choices: List<Choice> = emptyList(),
    val modes: List<String>? = null,
    @SerialName("required_in") val requiredIn: List<String> = emptyList(),
    @SerialName("show_if") val showIf: JsonElement? = null,
    val compute: ComputeSpec? = null,
    @SerialName("auto_from") val autoFrom: String? = null,
    @SerialName("asset_link") val assetLink: String? = null,
    val target: JsonElement? = null,
    val help: String? = null,
    val safety: String? = null,
    @SerialName("source_refs") val sourceRefs: List<String> = emptyList(),
    val tags: List<String> = emptyList(),
    val report: Boolean = true,
    /** Pass/fail fields: show a note box when Fail is picked (phase 3 C8, Jake's R6). */
    @SerialName("fail_note") val failNote: Boolean = true,
    @SerialName("fail_note_hint") val failNoteHint: String? = null,
) {
    /** `target` may be one object or a list; first matching entry applies. */
    val targets: List<Target> by lazy {
        when (val t = target) {
            null -> emptyList()
            is JsonArray -> t.map { FieldAppJson.decodeFromJsonElement<Target>(it) }
            is JsonObject -> listOf(FieldAppJson.decodeFromJsonElement<Target>(t))
            else -> emptyList()
        }
    }
    val isNumeric: Boolean get() = type == "number" || type == "integer" || type == "computed"
    fun choiceLabel(v: String): String = choices.firstOrNull { it.value == v }?.label ?: v
}

@Serializable
data class Rule(
    val id: String,
    val title: String,
    @SerialName("when") val whenCond: JsonElement,
    @SerialName("suggest_checks") val suggestChecks: List<String> = emptyList(),
    @SerialName("possible_causes") val possibleCauses: List<String> = emptyList(),
    val refs: List<String> = emptyList(),
    val status: String,
    val notes: String? = null,
)

@Serializable
data class PatternColumn(val field: String, val label: String)

@Serializable
data class PatternRow(
    val label: String,
    val cells: Map<String, String>,
    val status: String? = null,
    val notes: String? = null,
    /** Row is scored only when this holds (audit DX-2: TXV-bulb rows need a TXV). */
    @SerialName("when") val whenCond: JsonElement? = null,
)

@Serializable
data class PatternTable(
    val id: String,
    val title: String,
    @SerialName("applies_when") val appliesWhen: JsonElement? = null,
    val columns: List<PatternColumn>,
    val rows: List<PatternRow>,
    val refs: List<String> = emptyList(),
    val status: String,
    val notes: String? = null,
)

@Serializable
data class AppliesTo(
    val make: String? = null,
    val models: List<String>? = null,
    val condition: JsonElement? = null,
    val component: String? = null,
)

@Serializable
data class FaultCode(
    val id: String,
    val code: String,
    val match: List<String> = emptyList(),
    val title: String,
    val meaning: String? = null,
    val checks: List<String> = emptyList(),
    val reset: String? = null,
    val controller: String? = null,
    val models: List<String> = emptyList(),
    @SerialName("applies_to_text") val appliesToText: String? = null,
    val page: String? = null,
    val table: JsonElement? = null,
    @SerialName("scope_keys") val scopeKeys: List<String>? = null,
    val refs: List<String> = emptyList(),
    val status: String,
    val notes: String? = null,
)

@Serializable
data class Grid(
    @SerialName("row_label") val rowLabel: String,
    @SerialName("row_unit") val rowUnit: String? = null,
    @SerialName("col_label") val colLabel: String,
    @SerialName("col_unit") val colUnit: String? = null,
    @SerialName("cell_unit") val cellUnit: String? = null,
    @SerialName("row_values") val rowValues: List<Double>,
    @SerialName("col_values") val colValues: List<Double>,
    val cells: List<List<Double?>>,
    @SerialName("blank_means") val blankMeans: String? = null,
)

@Serializable
data class DataTable(
    val id: String,
    val title: String,
    val kind: String,
    val controller: String? = null,
    val models: List<String> = emptyList(),
    @SerialName("applies_to_text") val appliesToText: String? = null,
    val columns: List<String> = emptyList(),
    val rows: List<List<JsonElement?>> = emptyList(),
    val grid: Grid? = null,
    @SerialName("scope_keys") val scopeKeys: List<String>? = null,
    val page: String? = null,
    val refs: List<String> = emptyList(),
    val status: String,
    val notes: String? = null,
)

@Serializable
data class TargetOverride(val field: String, val targets: List<JsonElement>)

@Serializable
data class KnownIssue(
    val id: String,
    val title: String,
    @SerialName("applies_to") val appliesTo: AppliesTo? = null,
    val text: String,
    @SerialName("scope_keys") val scopeKeys: List<String>? = null,
    val checks: List<String> = emptyList(),
    val page: String? = null,
    val refs: List<String> = emptyList(),
    val status: String,
)

@Serializable
data class ManufacturerNote(
    val id: String? = null,
    val make: String,
    val models: List<String>? = null,
    val title: String? = null,
    val kind: String? = null,
    val value: String? = null,
    val controller: String? = null,
    val checks: List<String> = emptyList(),
    @SerialName("applies_to_text") val appliesToText: String? = null,
    val page: String? = null,
    val text: String,
    @SerialName("scope_keys") val scopeKeys: List<String>? = null,
    val component: String? = null,
    val refs: List<String> = emptyList(),
    val status: String? = null,
)

@Serializable
data class AssetField(
    val key: String,
    val label: String,
    val type: String,
    val unit: String? = null,
    val choices: List<Choice> = emptyList(),
    @SerialName("per_instance_of") val perInstanceOf: String? = null,
    @SerialName("ocr_keys") val ocrKeys: List<String> = emptyList(),
    /** Phase 3: the unit whose card / data tag holds this key. */
    val component: String? = null,
    val help: String? = null,
)

@Serializable
data class MatchAsset(val make: List<String>? = null, val model: List<String>? = null, val controller: List<String>? = null)

@Serializable
data class ManufacturerMatch(
    val make: String? = null,
    val models: List<String>? = null,
    val aliases: List<String> = emptyList(),
    val controllers: List<String> = emptyList(),
    @SerialName("scope_note") val scopeNote: String? = null,
    @SerialName("match_asset") val matchAsset: MatchAsset? = null,
    /** Phase 3: the overlay reads this unit's make / model / controller keys. */
    val component: String? = null,
    /** Phase 3: condition over asset keys; false = neither applied nor offered. */
    @SerialName("applies_when") val appliesWhen: JsonElement? = null,
)

/** Phase 3 C2: one unit of a system asset. */
@Serializable
data class Component(
    val role: String,
    val label: String,
    val description: String? = null,
    val primary: Boolean = false,
    val optional: Boolean = false,
    val repeat: Repeat? = null,
)

@Serializable
data class KeyMigrationEntry(
    val from: String,
    val to: String,
    val values: Map<String, String>? = null,
    val inferred: Boolean = false,
)

@Serializable
data class KeyMigration(
    @SerialName("from_major") val fromMajor: Int,
    val note: String? = null,
    val map: List<KeyMigrationEntry> = emptyList(),
)

@Serializable
data class Template(
    val format: String,
    @SerialName("schema_version") val schemaVersion: String,
    @SerialName("template_kind") val templateKind: String = "base",
    val id: String,
    val version: String,
    val title: String,
    val description: String? = null,
    @SerialName("equipment_types") val equipmentTypes: List<String>,
    val extends: String? = null,
    val manufacturer: ManufacturerMatch? = null,
    @SerialName("units_system") val unitsSystem: String? = null,
    @SerialName("asset_fields") val assetFields: List<AssetField> = emptyList(),
    val components: List<Component> = emptyList(),
    @SerialName("asset_key_migrations") val assetKeyMigrations: List<KeyMigration> = emptyList(),
    val modes: List<Mode>,
    val sections: List<Section>,
    val fields: List<Field>,
    val rules: List<Rule> = emptyList(),
    @SerialName("pattern_tables") val patternTables: List<PatternTable> = emptyList(),
    @SerialName("known_issues") val knownIssues: List<KnownIssue> = emptyList(),
    @SerialName("manufacturer_notes") val manufacturerNotes: List<ManufacturerNote> = emptyList(),
    @SerialName("fault_codes") val faultCodes: List<FaultCode> = emptyList(),
    @SerialName("data_tables") val dataTables: List<DataTable> = emptyList(),
    @SerialName("target_overrides") val targetOverrides: List<TargetOverride> = emptyList(),
    val coverage: JsonElement? = null,
    val references: List<String> = emptyList(),
    @SerialName("status_note") val statusNote: String? = null,
) {
    val isOverlay: Boolean get() = templateKind == "overlay"
    val majorVersion: Int get() = version.substringBefore('.').toIntOrNull() ?: 0
    val assetFieldByKey: Map<String, AssetField> by lazy { assetFields.associateBy { it.key } }
    val componentByRole: Map<String, Component> by lazy { components.associateBy { it.role } }
    val dataTableById: Map<String, DataTable> by lazy { dataTables.associateBy { it.id } }
    val fieldById: Map<String, Field> by lazy { fields.associateBy { it.id } }
    val sectionById: Map<String, Section> by lazy { sections.associateBy { it.id } }
    /** field id -> repeat group of the section holding it. */
    val repeatOf: Map<String, String> by lazy {
        buildMap { sections.forEach { s -> s.repeatGroup?.let { g -> s.fields.forEach { put(it, g) } } } }
    }
    /** field id -> first section holding it. */
    val sectionOf: Map<String, Section> by lazy {
        buildMap { sections.forEach { s -> s.fields.forEach { if (!containsKey(it)) put(it, s) } } }
    }

    companion object {
        fun parse(text: String): Template = FieldAppJson.decodeFromString(serializer(), text)
    }
}

/** Glob text normalisation (APP-SPEC-phase2 A2): upper case; spaces, hyphens, slashes and dots removed. */
fun normGlobText(s: String): String = s.replace(Regex("""[\s\-/.]"""), "").uppercase()

/** Make / alias comparison: lower-case letters and digits only. */
fun normMake(s: String): String = s.lowercase().replace(Regex("[^a-z0-9]"), "")

/** Fault-code key: upper-case letters and digits only. */
fun normCode(s: String): String = s.uppercase().replace(Regex("[^A-Z0-9]"), "")

/** `*` any run, `?` one character, full match after normalisation. */
fun globMatch(pattern: String, text: String): Boolean {
    val rx = buildString {
        append("^")
        normGlobText(pattern).forEach { c ->
            when (c) {
                '*' -> append(".*")
                '?' -> append(".")
                else -> append(Regex.escape(c.toString()))
            }
        }
        append("$")
    }
    return Regex(rx).matches(normGlobText(text))
}

fun globMatchAny(patterns: List<String>, text: String?): Boolean =
    !text.isNullOrBlank() && patterns.any { globMatch(it, text) }

/** Model lists match as prefixes: implicit trailing `*`. */
fun modelListMatch(models: List<String>, text: String?): Boolean =
    globMatchAny(models.map { if (it.endsWith("*")) it else "$it*" }, text)
