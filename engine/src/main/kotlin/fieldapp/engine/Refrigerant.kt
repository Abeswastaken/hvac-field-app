package fieldapp.engine

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.booleanOrNull
import kotlinx.serialization.json.doubleOrNull
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlin.math.exp
import kotlin.math.ln
import kotlin.math.pow

/** Barometric pressure, ASHRAE standard atmosphere (refrigerants/altitude.json). */
object Altitude {
    const val SEA_LEVEL_PSIA = 14.696
    fun pAtmPsia(elevationFt: Double): Double = SEA_LEVEL_PSIA * (1.0 - 6.8754e-6 * elevationFt).pow(5.2559)
}

enum class Side { DEW, BUBBLE }

/**
 * One refrigerant file (format fieldapp.refrigerant). All pressures in the file are absolute (psia).
 * Lookups take absolute pressure; use [Altitude] to convert gauge readings.
 */
class Refrigerant(val json: JsonObject) {
    val id: String = json.str("id")!!
    val name: String = json.str("name") ?: id
    val type: String = json.str("type") ?: ""
    val hasGlide: Boolean = json["has_glide"]?.jsonPrimitive?.booleanOrNull ?: false
    val safetyClass: String? = (json["safety_class"] as? JsonObject)?.str("value") ?: json.str("safety_class")
    val safetyStatus: String? = (json["safety_class"] as? JsonObject)?.str("status")
    val accuracyNote: String? = json.str("accuracy_note")
    val criticalTempF: Double? = (json["critical_point"] as? JsonObject)?.num("T_F")
    val criticalPsia: Double? = (json["critical_point"] as? JsonObject)?.num("P_psia")

    val temps: DoubleArray
    val pBubble: DoubleArray
    val pDew: DoubleArray
    val hLiquid: DoubleArray
    val hVapor: DoubleArray
    val sLiquid: DoubleArray
    val sVapor: DoubleArray

    // Superheated grid: rows by saturation pressure, columns by temperature.
    val shPressures: DoubleArray
    val shTemps: DoubleArray
    val shH: Array<DoubleArray>   // NaN = inside dome / not superheated
    val shS: Array<DoubleArray>

    init {
        val sat = json["saturation"]!!.jsonObject
        val cols = sat["columns"]!!.jsonArray.map { it.jsonPrimitive.content }
        val rows = sat["rows"]!!.jsonArray.map { r -> r.jsonArray.map { (it as? JsonPrimitive)?.doubleOrNull ?: Double.NaN } }
        fun col(name: String): DoubleArray {
            val i = cols.indexOf(name)
            return if (i < 0) DoubleArray(rows.size) { Double.NaN } else DoubleArray(rows.size) { rows[it][i] }
        }
        temps = col("T_F"); pBubble = col("P_bubble_psia"); pDew = col("P_dew_psia")
        hLiquid = col("h_liquid_btu_lb"); hVapor = col("h_vapor_btu_lb")
        sLiquid = col("s_liquid_btu_lbR"); sVapor = col("s_vapor_btu_lbR")

        val sh = json["superheated_vapor"] as? JsonObject
        if (sh != null) {
            shPressures = sh["pressures_psia"]!!.jsonArray.map { it.jsonPrimitive.doubleOrNull ?: Double.NaN }.toDoubleArray()
            shTemps = sh["temps_F"]!!.jsonArray.map { it.jsonPrimitive.doubleOrNull ?: Double.NaN }.toDoubleArray()
            fun grid(k: String) = (sh[k] as? JsonArray)?.map { row ->
                row.jsonArray.map { if (it is JsonNull) Double.NaN else it.jsonPrimitive.doubleOrNull ?: Double.NaN }.toDoubleArray()
            }?.toTypedArray() ?: emptyArray()
            shH = grid("h_btu_lb"); shS = grid("s_btu_lbR")
        } else {
            shPressures = DoubleArray(0); shTemps = DoubleArray(0); shH = emptyArray(); shS = emptyArray()
        }
    }

    val minTempF: Double get() = temps.first()
    val maxTempF: Double get() = temps.last()

    private fun pCol(side: Side) = if (side == Side.DEW) pDew else pBubble

    /** Saturation temperature (F) at an absolute pressure; T linear in ln(P). Null outside the table. */
    fun satTempF(pAbsPsia: Double, side: Side): Double? {
        if (pAbsPsia <= 0 || pAbsPsia.isNaN()) return null
        val p = pCol(side)
        val lp = ln(pAbsPsia)
        for (i in 0 until p.size - 1) {
            val p1 = p[i]; val p2 = p[i + 1]
            if (p1 <= pAbsPsia && pAbsPsia <= p2) {
                val l1 = ln(p1); val l2 = ln(p2)
                return if (l2 == l1) temps[i] else temps[i] + (temps[i + 1] - temps[i]) * (lp - l1) / (l2 - l1)
            }
        }
        return null
    }

    /** Saturation pressure (psia) at a temperature; ln(P) linear in T. Null outside the table. */
    fun satPressurePsia(tF: Double, side: Side): Double? {
        val p = pCol(side)
        for (i in 0 until temps.size - 1) {
            if (temps[i] <= tF && tF <= temps[i + 1]) {
                val f = (tF - temps[i]) / (temps[i + 1] - temps[i])
                return exp(ln(p[i]) + (ln(p[i + 1]) - ln(p[i])) * f)
            }
        }
        return null
    }

    private fun interpByT(arr: DoubleArray, tF: Double): Double? {
        for (i in 0 until temps.size - 1) {
            if (temps[i] <= tF && tF <= temps[i + 1]) {
                val f = (tF - temps[i]) / (temps[i + 1] - temps[i])
                return arr[i] + (arr[i + 1] - arr[i]) * f
            }
        }
        return null
    }

    /** Saturated liquid enthalpy at a temperature (bubble point). Used as subcooled-liquid approximation. */
    fun hLiquidAt(tF: Double): Double? = interpByT(hLiquid, tF)
    fun hVaporSatAt(tF: Double): Double? = interpByT(hVapor, tF)
    fun sVaporSatAt(tF: Double): Double? = interpByT(sVapor, tF)

    /**
     * Superheated vapor enthalpy at (P abs, T): bilinear in (ln P, T) on the grid.
     * Falls back to saturated vapor if T is at/below dew temperature. Null outside the grid.
     */
    fun hVaporAt(pAbsPsia: Double, tF: Double): Double? = gridLookup(shH, pAbsPsia, tF, hVapor)
    fun sVaporAt(pAbsPsia: Double, tF: Double): Double? = gridLookup(shS, pAbsPsia, tF, sVapor)

    private fun gridLookup(g: Array<DoubleArray>, pAbs: Double, tF: Double, satArr: DoubleArray): Double? {
        if (g.isEmpty() || shPressures.isEmpty()) return null
        val tSat = satTempF(pAbs, Side.DEW) ?: return null
        if (tF <= tSat + 1e-9) return interpByT(satArr, tSat)
        val lp = ln(pAbs)
        var i = -1
        for (k in 0 until shPressures.size - 1) if (shPressures[k] <= pAbs && pAbs <= shPressures[k + 1]) { i = k; break }
        if (i < 0) return null
        var j = -1
        for (k in 0 until shTemps.size - 1) if (shTemps[k] <= tF && tF <= shTemps[k + 1]) { j = k; break }
        if (j < 0) return null
        val fp = (lp - ln(shPressures[i])) / (ln(shPressures[i + 1]) - ln(shPressures[i]))
        val ft = (tF - shTemps[j]) / (shTemps[j + 1] - shTemps[j])
        // Value on each pressure row at tF; if a corner is inside the dome, use that row's saturated vapor at its tsat.
        fun rowValue(r: Int): Double? {
            val a = g[r][j]; val b = g[r][j + 1]
            if (!a.isNaN() && !b.isNaN()) return a + (b - a) * ft
            val rowTsat = satTempF(shPressures[r], Side.DEW) ?: return null
            val satV = interpByT(satArr, rowTsat) ?: return null
            if (b.isNaN()) return null
            // a is inside the dome: interpolate between saturated vapor (at rowTsat) and b
            if (tF < rowTsat) return satV
            val span = shTemps[j + 1] - rowTsat
            return if (span <= 0) b else satV + (b - satV) * (tF - rowTsat) / span
        }
        val v1 = rowValue(i) ?: return null
        val v2 = rowValue(i + 1) ?: return null
        return v1 + (v2 - v1) * fp
    }

    companion object {
        fun parse(text: String) = Refrigerant(FieldAppJson.parseToJsonElement(text).jsonObject)
    }
}

internal fun JsonObject.str(k: String): String? = (this[k] as? JsonPrimitive)?.takeIf { it.isString }?.content
internal fun JsonObject.num(k: String): Double? = (this[k] as? JsonPrimitive)?.doubleOrNull

/** Source of refrigerant data (bundled + imported). */
fun interface RefrigerantProvider {
    fun get(id: String): Refrigerant?
}

/** Gauge helpers at an elevation. */
class GaugeConverter(val elevationFt: Double, val gaugeReadsLocal: Boolean = true) {
    val pAtm: Double = if (gaugeReadsLocal) Altitude.pAtmPsia(elevationFt) else Altitude.SEA_LEVEL_PSIA
    fun toAbs(psig: Double) = psig + pAtm
    fun toGauge(psia: Double) = psia - pAtm
}
