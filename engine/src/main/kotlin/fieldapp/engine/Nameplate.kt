package fieldapp.engine

import kotlin.math.roundToLong

/**
 * Operating voltage range from the rated volts printed on a tag, for tags that print no min / max (audit M2, ELEC-2).
 *
 * Only numbers from 90 to 700 count as volts, so phase and hertz ("208/230-1-60", "460V 3PH 60HZ") are ignored.
 * - One rating (460): -10% / +10% (NEMA MG 1 motor tolerance; the range unit plates print, e.g. 414-506).
 * - A dual rating for one supply (208-230, 208/230, 200-240): low -10% to high +10%, the range unit plates print
 *   (187-253); AHRI 110 gives 187 V as the ANSI C84.1 Range A minimum utilization voltage for 208/230 V plates.
 * - Two connection voltages (230/460, 115/230, 208-230/460) are not one range: the tech types the one in use.
 * Ends round to whole volts, halves up, as plates print them (115 V: 104-127).
 */
object Nameplate {
    data class VoltRange(val min: Double, val max: Double, val note: String)
    data class VoltParse(val range: VoltRange?, val problem: String?)

    /** Highest / lowest rating that still reads as one supply (380-480 is 1.26; 230/460 is 2). */
    const val ONE_SUPPLY_RATIO = 1.3

    fun voltRange(text: String): VoltParse {
        val volts = Regex("""\d+(\.\d+)?""").findAll(text).map { it.value.toDouble() }
            .filter { it in 90.0..700.0 }.distinct().sorted().toList()
        if (volts.isEmpty()) return VoltParse(null, "No rated voltage found (looking for 90 to 700 V).")
        val lo = volts.first(); val hi = volts.last()
        if (hi / lo > ONE_SUPPLY_RATIO)
            return VoltParse(null, "The tag lists separate connection voltages (${volts.joinToString(" / ") { fmt(it) }} V). Type the one this unit is wired for.")
        val min = (lo * 0.9).roundToLong().toDouble()
        val max = (hi * 1.1).roundToLong().toDouble()
        val note = if (volts.size == 1)
            "rated ${fmt(lo)} V -10% / +10% (NEMA MG 1 motor tolerance; the range unit plates print). Edit if the tag says otherwise."
        else
            "${fmt(lo)}-${fmt(hi)} V: ${fmt(lo)} -10% to ${fmt(hi)} +10%, the range unit plates print. " +
                (if (lo in 200.0..208.0 && hi in 220.0..240.0) "AHRI 110: 187 V is the Range A minimum for 208/230 V plates. " +
                    "Some compressors need more: Copeland PFV and Tecumseh XD/XN 197 V minimum. " else "") +
                "Edit if the tag says otherwise."
        return VoltParse(VoltRange(min, max, note), null)
    }

    private fun fmt(x: Double): String = if (x == Math.floor(x)) x.toLong().toString() else x.toString()
}
