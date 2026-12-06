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
) {
    val repeatGroup: String? get() = repeat?.let { it.group ?: id }
}

@Serializable
data class ComputeSpec(val fn: String, val args: List<JsonElement>)

@Serializable
data class Band(val min: Double? = null, val max: Double? = null, val severity: String, val text: String)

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
data class AppliesTo(val make: String? = null, val models: List<String>? = null, val condition: JsonElement? = null)

@Serializable
data class KnownIssue(
    val id: String,
    val title: String,
    @SerialName("applies_to") val appliesTo: AppliesTo? = null,
    val text: String,
    val refs: List<String> = emptyList(),
    val status: String,
)

@Serializable
data class ManufacturerNote(
    val make: String,
    val models: List<String>? = null,
    val text: String,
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
)

@Serializable
data class ManufacturerMatch(val make: String? = null, val models: List<String>? = null)

@Serializable
data class Template(
    val format: String,
    @SerialName("schema_version") val schemaVersion: String,
    val id: String,
    val version: String,
    val title: String,
    val description: String? = null,
    @SerialName("equipment_types") val equipmentTypes: List<String>,
    val extends: String? = null,
    val manufacturer: ManufacturerMatch? = null,
    @SerialName("units_system") val unitsSystem: String? = null,
    @SerialName("asset_fields") val assetFields: List<AssetField> = emptyList(),
    val modes: List<Mode>,
    val sections: List<Section>,
    val fields: List<Field>,
    val rules: List<Rule> = emptyList(),
    @SerialName("pattern_tables") val patternTables: List<PatternTable> = emptyList(),
    @SerialName("known_issues") val knownIssues: List<KnownIssue> = emptyList(),
    @SerialName("manufacturer_notes") val manufacturerNotes: List<ManufacturerNote> = emptyList(),
    val references: List<String> = emptyList(),
    @SerialName("status_note") val statusNote: String? = null,
) {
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

/** Simple glob for model patterns such as `ZP*K5` (case-insensitive; * and ? only). */
fun globMatch(pattern: String, text: String): Boolean {
    val rx = buildString {
        append("^")
        pattern.forEach { c ->
            when (c) {
                '*' -> append(".*")
                '?' -> append(".")
                else -> append(Regex.escape(c.toString()))
            }
        }
        append("$")
    }
    return Regex(rx, RegexOption.IGNORE_CASE).matches(text.trim())
}
