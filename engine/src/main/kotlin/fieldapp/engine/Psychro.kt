package fieldapp.engine

import kotlin.math.exp
import kotlin.math.ln
import kotlin.math.pow

/**
 * Psychrometrics per ASHRAE Fundamentals (handoff reference B13), SI inside, I-P outside.
 * Valid over liquid water only (0-200 C); below 32 F returns null ("out of range").
 */
object Psychro {
    fun f2c(f: Double) = (f - 32.0) / 1.8
    fun c2f(c: Double) = c * 1.8 + 32.0
    fun psiaToKpa(p: Double) = p * 6.894757

    fun pwsKpa(tC: Double): Double? {
        if (tC < 0 || tC > 200) return null
        val t = tC + 273.15
        val c8 = -5.8002206e3; val c9 = 1.3914993; val c10 = -4.8640239e-2
        val c11 = 4.1764768e-5; val c12 = -1.4452093e-8; val c13 = 6.5459673
        val l = c8 / t + c9 + c10 * t + c11 * t * t + c12 * t * t * t + c13 * ln(t)
        return exp(l) / 1000.0
    }

    fun pKpa(elevationFt: Double) = psiaToKpa(Altitude.pAtmPsia(elevationFt))

    /** Humidity ratio (lb/lb) from DB/WB (F) at elevation. */
    fun wFromWb(dbF: Double, wbF: Double, elevationFt: Double): Double? {
        if (wbF > dbF) return null
        val p = pKpa(elevationFt)
        val db = f2c(dbF); val wb = f2c(wbF)
        val pwsStar = pwsKpa(wb) ?: return null
        val wsStar = 0.62198 * pwsStar / (p - pwsStar)
        return ((2501 - 2.381 * wb) * wsStar - 1.006 * (db - wb)) / (2501 + 1.805 * db - 4.186 * wb)
    }

    fun wFromRh(dbF: Double, rhPct: Double, elevationFt: Double): Double? {
        val p = pKpa(elevationFt)
        val pw = rhPct / 100.0 * (pwsKpa(f2c(dbF)) ?: return null)
        return 0.62198 * pw / (p - pw)
    }

    fun rhFromW(dbF: Double, w: Double, elevationFt: Double): Double? {
        val p = pKpa(elevationFt)
        val pw = w * p / (0.62198 + w)
        return 100.0 * pw / (pwsKpa(f2c(dbF)) ?: return null)
    }

    fun rhFromWb(dbF: Double, wbF: Double, elevationFt: Double): Double? =
        wFromWb(dbF, wbF, elevationFt)?.let { rhFromW(dbF, it, elevationFt) }

    /** Dew point from DB and RH; pressure independent. */
    fun dewPointF(dbF: Double, rhPct: Double): Double? {
        if (rhPct <= 0) return null
        val pw = rhPct / 100.0 * (pwsKpa(f2c(dbF)) ?: return null)
        return dewPointFromPw(pw)
    }

    fun dewPointFromW(w: Double, elevationFt: Double): Double? {
        val p = pKpa(elevationFt)
        val pw = w * p / (0.62198 + w)
        if (pw <= 0) return null
        return dewPointFromPw(pw)
    }

    private fun dewPointFromPw(pw: Double): Double {
        val a = ln(pw)
        var td = 6.54 + 14.526 * a + 0.7389 * a * a + 0.09486 * a * a * a + 0.4569 * pw.pow(0.1984)
        if (td < 0) td = 6.09 + 12.608 * a + 0.4959 * a * a
        return c2f(td)
    }

    /** Enthalpy, Btu/lb dry air (I-P conversion of B13). */
    fun enthalpyBtuLb(dbF: Double, w: Double) = 0.240 * dbF + w * (1061.0 + 0.444 * dbF)

    /** Wet bulb (F) from DB and W at elevation, by bisection on [wFromWb]. */
    fun wetBulbF(dbF: Double, w: Double, elevationFt: Double): Double? {
        var lo = 32.0; var hi = dbF
        if (hi < lo) return null
        val wLo = wFromWb(dbF, lo, elevationFt) ?: return null
        if (w < wLo) return null
        repeat(60) {
            val mid = (lo + hi) / 2
            val wm = wFromWb(dbF, mid, elevationFt) ?: return null
            if (wm > w) hi = mid else lo = mid
        }
        return (lo + hi) / 2
    }

    /** Specific volume ft3/lb dry air. */
    fun specificVolumeFt3Lb(dbF: Double, w: Double, elevationFt: Double): Double {
        val pPsia = Altitude.pAtmPsia(elevationFt)
        return 0.370486 * (dbF + 459.67) * (1 + 1.607858 * w) / pPsia
    }

    data class State(val db: Double, val w: Double, val rh: Double?, val wb: Double?, val dp: Double?, val h: Double, val grains: Double)

    fun state(dbF: Double, w: Double, elevationFt: Double) = State(
        db = dbF, w = w, rh = rhFromW(dbF, w, elevationFt), wb = wetBulbF(dbF, w, elevationFt),
        dp = dewPointFromW(w, elevationFt), h = enthalpyBtuLb(dbF, w), grains = w * 7000.0,
    )
}
