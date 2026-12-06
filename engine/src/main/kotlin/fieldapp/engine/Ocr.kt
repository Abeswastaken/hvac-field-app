package fieldapp.engine

/** One proposed asset value read from a data-tag photo. Nothing is written until the tech accepts it. */
data class OcrProposal(val key: String, val label: String, val value: String, val line: String, val alternatives: List<String> = emptyList())

/**
 * Matches OCR text lines against each asset field's `ocr_keys` (APP-SPEC §10): the number that follows the label
 * on the same line, else on the next line. Text keys (model, serial) take the token after the label.
 */
object OcrMatcher {
    private val NUM = Regex("""-?\d+(?:[.,]\d+)?""")
    val CORE = listOf(
        AssetField("model", "Model", "text", ocrKeys = listOf("MODEL NO", "MODEL NUMBER", "MODEL", "M/N", "MOD")),
        AssetField("serial", "Serial", "text", ocrKeys = listOf("SERIAL NO", "SERIAL NUMBER", "SERIAL", "S/N", "SER")),
        AssetField("refrigerant", "Refrigerant", "refrigerant", ocrKeys = listOf("REFRIGERANT", "REFRIG")),
    )

    private fun norm(s: String) = s.uppercase().replace(Regex("""\s+"""), " ").trim()

    fun match(text: String, fields: List<AssetField>, refrigerantIds: Collection<String> = emptyList()): List<OcrProposal> {
        val lines = text.lines().map { it.trim() }.filter { it.isNotEmpty() }
        val out = mutableListOf<OcrProposal>()
        val all = CORE + fields.filter { f -> CORE.none { it.key == f.key } }
        for (f in all) {
            if (f.ocrKeys.isEmpty()) continue
            val keys = f.ocrKeys.map(::norm).sortedByDescending { it.length }
            val hits = mutableListOf<Pair<String, String>>()
            for ((i, raw) in lines.withIndex()) {
                val l = norm(raw)
                // A slash is not a boundary: "MIN/MAX VOLTS" must not read as "MAX VOLTS" (review WF5).
                val k = keys.firstOrNull { key -> Regex("""(^|[^A-Z/])${Regex.escape(key)}([^A-Z/]|$)""").containsMatchIn(l) } ?: continue
                val after = l.substring(l.indexOf(k) + k.length).trimStart(' ', '.', ':', '#', '-', '=')
                val v = valueFor(f, after) ?: lines.getOrNull(i + 1)?.let { valueFor(f, norm(it)) }
                if (v != null) hits += v to raw
            }
            if (f.type == "refrigerant") {
                val r = refrigerantIds.firstOrNull { id -> lines.any { norm(it).replace(" ", "").contains(id.uppercase().replace(" ", "")) } }
                if (r != null && hits.none { it.first == r }) hits.add(0, r to "(found on tag)")
            }
            val distinct = hits.map { it.first }.distinct()
            if (distinct.isNotEmpty()) out += OcrProposal(f.key, f.label, distinct.first(), hits.first().second, distinct.drop(1))
        }
        out += pairedMinMax(lines, all, out.map { it.key }.toSet())
        return out
    }

    /**
     * "MIN/MAX VOLTS 187/253": a min key "MIN <x>" and a max key "MAX <x>" printed together give the first number to
     * the min field and the second to the max field (review WF5).
     */
    private fun pairedMinMax(lines: List<String>, fields: List<AssetField>, taken: Set<String>): List<OcrProposal> {
        val out = mutableListOf<OcrProposal>()
        for (fMin in fields) {
            val minKey = fMin.ocrKeys.map(::norm).firstOrNull { it.startsWith("MIN ") } ?: continue
            val rest = minKey.removePrefix("MIN ")
            val fMax = fields.firstOrNull { g -> g !== fMin && g.ocrKeys.map(::norm).any { it == "MAX $rest" } } ?: continue
            if (fMin.key in taken || fMax.key in taken) continue
            val rx = Regex("""MIN\s*[/\-]\s*MAX\.?\s*${Regex.escape(rest)}""")
            for (raw in lines) {
                val l = norm(raw)
                val m = rx.find(l) ?: continue
                val nums = NUM.findAll(l.substring(m.range.last + 1)).map { it.value.replace(',', '.') }.take(2).toList()
                if (nums.size == 2) {
                    out += OcrProposal(fMin.key, fMin.label, nums[0], raw)
                    out += OcrProposal(fMax.key, fMax.label, nums[1], raw)
                    break
                }
            }
        }
        return out
    }

    private fun valueFor(f: AssetField, after: String): String? {
        if (after.isBlank()) return null
        return when (f.type) {
            "number", "integer" -> NUM.find(after)?.value?.replace(',', '.')
            "refrigerant" -> Regex("""R-?\s?\d{2,4}[A-Z]?(\([A-Z]\))?""").find(after)?.value?.replace(" ", "")?.let { if (it.startsWith("R-")) it else "R-" + it.removePrefix("R") }
            "choice" -> f.choices.firstOrNull { c -> after.startsWith(c.value.uppercase()) || after.startsWith(c.label.uppercase()) }?.value
            else -> after.split(' ').firstOrNull { it.length >= 2 }?.trim(',', ';')
        }
    }
}
