package fieldapp.engine

import fieldapp.engine.CheckEngine.Companion.isEmptyValue
import fieldapp.engine.CheckEngine.Companion.numberOf
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonPrimitive
import kotlin.math.abs
import kotlin.math.sqrt

/**
 * Soft "check this value?" warnings for readings that can't be right (workflow review WF3).
 *
 * A warning never blocks entry and never changes a value. Until the tech confirms it ("It's right"), the
 * suspect readings and every compute built on them are left out of the flags and the rule matches, so a
 * swapped pair can't produce a confident ALERT with a list of causes. Confirmations are stored in the check
 * values under [ACK_KEY] as a list of [Suspect.key]s.
 *
 * Only rules that follow from physics or from the definitions of the computes are here; they are found
 * from each template's compute functions, so no template data is needed:
 *  - superheat or subcooling below 0 (by more than [SH_SC_TOLERANCE_F], an allowance for gauge and probe
 *    tolerance chosen here, not taken from a source);
 *  - a pressure that is outside the refrigerant's saturation table;
 *  - a low-side (superheat) pressure at or above the high-side (subcooling) pressure of the same circuit;
 *  - a difference below 0 where every target band for it is at or above 0 (readings likely swapped);
 *  - a total external static below 0 (outlet reads lower than inlet: ports or hoses swapped);
 *  - wet bulb above dry bulb; RH outside 0-100 %;
 *  - one of three line-to-line voltages about 1/sqrt(3) of the others (a line-to-ground reading);
 *  - a negative entry for a quantity that can't be negative (amps, volts, uF, ohms, ...);
 *  - a gauge pressure below minus the site atmosphere (more than a perfect vacuum: -12.2 psig at 5,000 ft; audit DX-2).
 */
data class Suspect(
    /** Field the warning shows under. */
    val fieldId: String,
    val instance: Int?,
    val message: String,
    /** Stable id stored when the tech confirms the value. */
    val key: String,
    /** Fields (entered readings) the warning is about. */
    val inputs: List<String>,
)

object Plausibility {
    const val ACK_KEY = "__plausibility_ack"
    const val SH_SC_TOLERANCE_F = 3.0
    const val VACUUM_TOLERANCE_PSI = 0.3
    private val NON_NEGATIVE_UNITS = setOf("A", "V", "VAC", "VDC", "uF", "ohm", "Mohm", "ppm", "lb", "VA", "CFM", "CFM/ton",
        "gpm", "rpm", "Hz", "kW", "hp", "s", "min", "h", "uS/cm")
    private val SQRT3 = sqrt(3.0)

    fun acknowledged(e: CheckEngine): Set<String> = when (val v = e.entered[ACK_KEY]) {
        is List<*> -> v.mapNotNull { it?.toString() }.toSet()
        is String -> v.split(',').filter { it.isNotBlank() }.toSet()
        else -> emptySet()
    }

    fun acknowledge(e: CheckEngine, s: Suspect) {
        val now = acknowledged(e) + s.key
        e.entered[ACK_KEY] = now.sorted().joinToString(",")
    }

    /** Every warning that applies now, acknowledged or not, in template order. */
    fun check(e: CheckEngine): List<Suspect> {
        val t = e.template
        val out = mutableListOf<Suspect>()
        fun num(ref: Any?, inst: Int?) = numberOf(e.get(ref, inst))
        fun insts(fid: String): List<Int?> = t.repeatOf[fid]?.let { e.instances(it) } ?: listOf(null)
        fun fieldArgs(args: List<JsonElement>) = args.flatMap { a -> name(a)?.split('|') ?: emptyList() }.filter { it in t.fieldById }
        fun add(fid: String, inst: Int?, rule: String, msg: String, inputs: List<String>) {
            if (e.isShown(fid, inst)) out += Suspect(fid, inst, msg, "$rule:${e.key(fid, inst)}", inputs)
        }

        val highSide = t.fields.filter { it.compute?.fn == "subcooling" }
        val highPressureArgs = highSide.flatMap { (name(it.compute!!.args.getOrNull(0)) ?: "").split('|') }.toSet()

        for (f in t.fields) {
            val c = f.compute ?: continue
            val args = c.args
            for (inst in insts(f.id)) {
                val v = e.computed[e.key(f.id, inst)]
                when (c.fn) {
                    "superheat", "subcooling" -> {
                        val word = if (c.fn == "superheat") "Superheat" else "Subcooling"
                        if (v != null && v < -SH_SC_TOLERANCE_F)
                            add(f.id, inst, "neg_${c.fn}", "$word can't be below 0 °F. Check for swapped hoses or probes, the wrong port, or the wrong refrigerant.", fieldArgs(args.take(2)))
                        else if (v == null) outsideTable(e, f.id, inst, args, ::add)
                        // low side at or above the high side of the same circuit (skip discharge superheat)
                        if (c.fn == "superheat" && !isDischarge(t, f)) {
                            val pRef = pick(e, name(args.getOrNull(0)), inst)
                            if (pRef != null && pRef !in highPressureArgs) {
                                val ps = num(pRef, inst)
                                val group = t.repeatOf[pRef]
                                val cands = highSide.mapNotNull { h -> pick(e, name(h.compute!!.args.getOrNull(0)), inst) }
                                    .distinct().filter { t.repeatOf[it] == group }
                                val same = cands.filter { it.substringBefore('_') == pRef.substringBefore('_') }
                                val hRef = same.singleOrNull() ?: if (same.isEmpty()) cands.singleOrNull() else null
                                val ph = hRef?.let { num(it, inst) }
                                if (ps != null && ph != null && ps >= ph)
                                    add(pRef, inst, "low_ge_high", "Suction pressure is at or above the high-side pressure (${fmt(ph)} psig). Are the gauges swapped?", listOf(pRef, hRef))
                            }
                        }
                    }
                    "sat_temp" -> if (v == null) outsideTable(e, f.id, inst, args, ::add)
                    "difference" -> if (v != null && v < 0 && expectsNonNegative(e, f, inst))
                        add(f.id, inst, "neg_diff", "Below 0, but this difference is normally positive. Are the two readings swapped?", fieldArgs(args))
                    "tesp" -> if (v != null && v < 0)
                        add(f.id, inst, "neg_tesp", "Below 0: the outlet (supply side) should read higher than the inlet (return side). Are the ports or hoses swapped?", fieldArgs(args))
                    "psy_rh_from_wb" -> {
                        val db = num(args.getOrNull(0), inst); val wb = num(args.getOrNull(1), inst)
                        if (db != null && wb != null && wb > db + 0.5)
                            add(name(args[1]) ?: f.id, inst, "wb_gt_db", "Wet bulb can't be above dry bulb (${fmt(db)} °F).", fieldArgs(args.take(2)))
                    }
                    "psy_dewpoint" -> {
                        val rh = num(args.getOrNull(1), inst)
                        if (rh != null && (rh < 0 || rh > 100))
                            add(name(args[1]) ?: f.id, inst, "rh_range", "Relative humidity must be 0 to 100 %.", fieldArgs(args.drop(1).take(1)))
                    }
                    "imbalance_pct" -> {
                        val legs = args.map { name(it) }.map { it to num(it, inst) }
                        if (legs.size == 3 && legs.all { it.second != null && it.second!! > 0 }) {
                            val vals = legs.map { it.second!! }
                            val lo = legs.minBy { it.second!! }
                            val others = vals.filterIndexed { i, _ -> legs[i] !== lo }
                            val ratio = others.average() / lo.second!!
                            if (abs(ratio - SQRT3) / SQRT3 <= 0.05 && others.max() / others.min() < 1.05)
                                add(lo.first!!, inst, "l_g_in_l_l", "This leg reads about 1/√3 of the other two: is it a line-to-ground reading in a line-to-line field?", listOf(lo.first!!))
                        }
                    }
                }
            }
        }
        // A gauge zeroed at local air pressure reads no lower than minus the local atmosphere: -12.23 psig at
        // 5,000 ft, not -14.7 (audit DX-2). 0.3 psi allows for gauge error.
        val vacuum = e.perfectVacuumPsig()
        for (f in t.fields) {
            if (f.type != "number" && f.type != "integer") continue
            for (inst in insts(f.id)) {
                val v = numberOf(e.entered[e.key(f.id, inst)]) ?: continue
                if (f.unit in NON_NEGATIVE_UNITS && v < 0)
                    add(f.id, inst, "negative", "${f.unit} can't be negative here.", listOf(f.id))
                if (f.unit == "psig" && v < vacuum - VACUUM_TOLERANCE_PSI)
                    add(f.id, inst, "below_vacuum", "Below ${"%.1f".format(vacuum)} psig is more than a perfect vacuum at this site's elevation. Check the value.", listOf(f.id))
            }
        }
        return out.distinctBy { it.key }
    }

    private fun outsideTable(e: CheckEngine, fid: String, inst: Int?, args: List<JsonElement>, add: (String, Int?, String, String, List<String>) -> Unit) {
        val pRef = pick(e, name(args.getOrNull(0)), inst) ?: return
        val vals = args.map { e.get(it, inst) }
        if (vals.any { isEmptyValue(it) }) return
        val ref = vals.getOrNull(2)?.toString() ?: return
        if (!e.hasRefrigerant(ref)) return
        add(pRef, inst, "off_table", "${fmt(numberOf(vals[0]) ?: return)} psig is outside the $ref saturation table. Check the value (missed decimal?) and the refrigerant.", listOf(pRef))
    }

    /** True when every target band that applies has its lower edge at or above 0 (so below 0 is not a real reading). */
    private fun expectsNonNegative(e: CheckEngine, f: Field, inst: Int?): Boolean {
        val tg = e.pickTarget(f, inst) ?: return false
        if (tg.abs) return false
        val (lo, _) = e.bounds(tg, inst)
        return lo != null && lo >= 0
    }

    /** A field reference, or for `a|b` the first part that is a field with a value. */
    private fun pick(e: CheckEngine, ref: String?, inst: Int?): String? {
        ref ?: return null
        val parts = ref.split('|').filter { it in e.template.fieldById }
        return parts.firstOrNull { !isEmptyValue(e.get(it, inst)) } ?: parts.firstOrNull()
    }

    private fun isDischarge(t: Template, f: Field): Boolean {
        val p = name(f.compute?.args?.getOrNull(0))?.split('|')?.firstOrNull()
        return listOfNotNull(f.label, p?.let { t.fieldById[it]?.label }).any { it.contains("discharge", ignoreCase = true) }
    }

    private fun name(a: JsonElement?): String? = (a as? JsonPrimitive)?.takeIf { it.isString }?.content

    private fun fmt(x: Double): String = if (x == Math.floor(x)) x.toLong().toString() else "%.1f".format(x)

    /** Value keys (`fid` or `fid[n]`) of unconfirmed suspect readings, plus every computed value built on them. */
    fun unconfirmedKeys(e: CheckEngine, suspects: List<Suspect> = check(e)): Set<String> {
        val ack = acknowledged(e)
        val t = e.template
        val bad = mutableSetOf<String>()
        for (s in suspects) if (s.key !in ack) {
            for (i in s.inputs) bad += e.key(i, s.instance)
            bad += e.key(s.fieldId, s.instance)
        }
        if (bad.isEmpty()) return bad
        var grew = true
        while (grew) {
            grew = false
            for (f in t.fields) {
                val c = f.compute ?: continue
                for (inst in (t.repeatOf[f.id]?.let { e.instances(it) } ?: listOf(null))) {
                    val k = e.key(f.id, inst)
                    if (k in bad) continue
                    if (c.args.any { a -> name(a)?.takeIf { it in t.fieldById }?.let { e.key(it, inst) in bad } == true }) { bad += k; grew = true }
                }
            }
        }
        return bad
    }
}
