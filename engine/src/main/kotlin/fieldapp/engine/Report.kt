package fieldapp.engine

import kotlin.math.abs
import kotlin.math.roundToLong

data class ReportToggles(
    val nameDate: Boolean = true,
    val site: Boolean = true,
    val asset: Boolean = true,
    val readings: Boolean = true,
    val steps: Boolean = true,
    val fault: Boolean = true,
    val causes: Boolean = false,
    val flags: Boolean = true,
)

data class ReportHeader(
    val techName: String?,
    val dateTime: String,
    val modeTitle: String,
    val siteName: String?,
    val siteAddress: String?,
    val assetTag: String?,
    val equipmentTitle: String?,
    val make: String?,
    val model: String?,
    val serial: String?,
    val refrigerant: String?,
    val elevationFt: Double?,
)

/** Short bullet report (APP-SPEC §11). Plain text for copy; the print view renders the same lines. */
object ReportBuilder {
    private val STEP_FIELDS = setOf("st_action", "st_result")
    private const val FINDINGS = "findings"
    private const val STEPS = "steps"

    fun formatNumber(v: Double, decimals: Int?): String {
        val d = decimals ?: if (abs(v - v.roundToLong()) < 1e-9) 0 else 2
        val s = "%.${d}f".format(v)
        return if (s.startsWith("-") && s.trim('-', '0', '.').isEmpty()) s.substring(1) else s
    }

    fun displayValue(f: Field, v: Any?): String? {
        if (CheckEngine.isEmptyValue(v)) return null
        return when (f.type) {
            "number", "integer", "computed" -> CheckEngine.numberOf(v)?.let { formatNumber(it, if (f.type == "integer") 0 else f.decimals) } ?: v.toString()
            "choice" -> f.choiceLabel(v.toString())
            "multichoice" -> (v as? List<*>)?.joinToString(" / ") { f.choiceLabel(it.toString()) } ?: f.choiceLabel(v.toString())
            "boolean" -> if (v == true || v.toString() == "true") "yes" else "no"
            "passfail" -> when (v.toString()) { "pass" -> "pass"; "fail" -> "FAIL"; "na" -> "n/a"; else -> v.toString() }
            "photo" -> null
            else -> v.toString().trim()
        }
    }

    private fun item(f: Field, v: Any?, eval: Evaluation?): String? {
        val dv = displayValue(f, v) ?: return null
        val label = f.shortLabel ?: f.label
        val unit = if (f.isNumeric && !f.unit.isNullOrBlank()) (if (f.unit == "%") "%" else " ${f.unit}") else ""
        val flag = eval?.severity?.takeIf { it != Severity.OK }?.let { " (${it.word})" } ?: ""
        return if (f.type == "passfail" || f.type == "boolean") "$label: $dv$flag" else "$label $dv$unit$flag"
    }

    fun build(engine: CheckEngine, h: ReportHeader, tg: ReportToggles): String {
        val t = engine.template
        val out = StringBuilder()
        fun line(s: String) { out.append(s).append('\n') }

        if (tg.nameDate) line(listOfNotNull(h.techName?.takeIf { it.isNotBlank() }, h.dateTime, h.modeTitle).joinToString(" · "))
        if (tg.site && !h.siteName.isNullOrBlank()) line(listOfNotNull(h.siteName, h.siteAddress?.takeIf { it.isNotBlank() }).joinToString(", "))
        if (tg.asset) {
            val mm = listOfNotNull(h.make, h.model).filter { it.isNotBlank() }.joinToString(" ") +
                (h.serial?.takeIf { it.isNotBlank() }?.let { " s/n $it" } ?: "")
            line(listOfNotNull(h.assetTag?.takeIf { it.isNotBlank() }, h.equipmentTitle, mm.trim().takeIf { it.isNotBlank() },
                h.refrigerant?.takeIf { it.isNotBlank() }).joinToString(" · "))
        }

        if (tg.readings) {
            val lines = mutableListOf<String>()
            for (s in t.sections) {
                if (s.id == FINDINGS || s.id == STEPS) continue
                val insts: List<Int?> = s.repeatGroup?.let { engine.instances(it) } ?: listOf(null)
                for (inst in insts) {
                    val items = s.fields.mapNotNull { fid ->
                        val f = t.fieldById[fid] ?: return@mapNotNull null
                        if (!f.report || fid in STEP_FIELDS) return@mapNotNull null
                        val v = engine.get(fid, inst)
                        item(f, v, if (f.isNumeric) engine.evaluate(fid, inst) else null)
                    }
                    if (items.isEmpty()) continue
                    val title = if (inst != null && insts.size > 1) "${s.repeat?.label ?: "Unit"} $inst ${s.title.replaceFirstChar { it.lowercase() }}" else s.title
                    lines += "- $title: ${items.joinToString(", ")}"
                }
            }
            if (lines.isNotEmpty()) {
                line("")
                line("Readings" + (h.elevationFt?.let { " (saturation at ${formatNumber(it, 0).let(::thousands)} ft)" } ?: ""))
                lines.forEach(::line)
            }
        }

        if (tg.steps && t.sectionById.containsKey(STEPS)) {
            val s = t.sectionById[STEPS]!!
            val steps = engine.instances(s.repeatGroup!!).mapNotNull { i ->
                val a = engine.get("st_action", i)?.toString()?.trim().orEmpty()
                val r = engine.get("st_result", i)?.toString()?.trim().orEmpty()
                when {
                    a.isEmpty() && r.isEmpty() -> null
                    r.isEmpty() -> a
                    a.isEmpty() -> r
                    else -> "$a: $r"
                }
            }
            if (steps.isNotEmpty()) {
                line(""); line("Steps")
                steps.forEachIndexed { i, s2 -> line("${i + 1}. $s2") }
            }
        }

        if (tg.flags) {
            val fl = engine.flags()
            if (fl.isNotEmpty()) {
                line(""); line("Flags")
                for (f in fl) {
                    val fd = t.fieldById[f.fieldId]!!
                    val inst = f.instance?.let { i -> t.sectionOf[f.fieldId]?.repeat?.label?.let { "$it $i " } } ?: ""
                    val v = displayValue(fd, f.value)
                    val unit = fd.unit?.let { if (it == "%") "%" else " $it" } ?: ""
                    val st = f.eval.target?.status?.takeIf { it != "verified" }?.let { ", $it" } ?: ""
                    line("- $inst${fd.shortLabel ?: fd.label} $v$unit: ${f.eval.severity!!.word}${f.eval.bandText?.let { " ($it)" } ?: ""}$st")
                }
            }
        }

        if (tg.causes) {
            val c = engine.rankedCauses()
            if (c.isNotEmpty()) {
                line(""); line("Possible causes from readings (not a diagnosis)")
                c.take(6).forEach { line("- ${it.first}") }
            }
        }

        if (tg.fault && t.sectionById.containsKey(FINDINGS)) {
            val pairs = listOf("fd_most_likely" to "Most likely fault", "fd_repairs" to "Repairs", "fd_parts" to "Parts",
                "fd_recommend" to "Recommendations", "fd_left_status" to "Unit left", "fd_followup" to "Follow-up needed")
            val ls = pairs.mapNotNull { (fid, label) ->
                val f = t.fieldById[fid] ?: return@mapNotNull null
                val v = displayValue(f, engine.get(fid)) ?: return@mapNotNull null
                if (fid == "fd_followup" && v != "yes") null else "$label: $v"
            }
            if (ls.isNotEmpty()) { line(""); ls.forEach(::line) }
        }
        return out.toString().trimEnd() + "\n"
    }

    private fun thousands(s: String): String = s.toLongOrNull()?.let { "%,d".format(it) } ?: s
}
