package fieldapp.engine

import kotlin.math.abs
import kotlin.math.sqrt

/** Compute functions named in template.schema.json. Any missing input -> null (never zero). */
class Computer(private val refrigerants: RefrigerantProvider, private val gaugeReadsLocal: Boolean = true) {

    fun satTemp(psig: Double, side: Side, refId: String, elevFt: Double): Double? {
        val r = refrigerants.get(refId) ?: return null
        return r.satTempF(GaugeConverter(elevFt, gaugeReadsLocal).toAbs(psig), side)
    }

    fun satTempMid(psig: Double, refId: String, elevFt: Double): Double? {
        val dew = satTemp(psig, Side.DEW, refId, elevFt) ?: return null
        val bubble = satTemp(psig, Side.BUBBLE, refId, elevFt) ?: return null
        return (dew + bubble) / 2.0
    }

    fun hasRefrigerant(refId: String): Boolean = refrigerants.get(refId) != null

    /** Gauge reading at a perfect vacuum: minus the atmosphere the gauge is zeroed to (audit DX-2). */
    fun perfectVacuumPsig(elevFt: Double): Double = GaugeConverter(elevFt, gaugeReadsLocal).toGauge(0.0)

    fun satPressurePsig(tF: Double, side: Side, refId: String, elevFt: Double): Double? {
        val r = refrigerants.get(refId) ?: return null
        return r.satPressurePsia(tF, side)?.let { GaugeConverter(elevFt, gaugeReadsLocal).toGauge(it) }
    }

    fun call(fn: String, a: List<Any?>): Double? {
        if (a.any { it == null }) return null
        fun d(i: Int): Double = when (val v = a[i]) {
            is Number -> v.toDouble()
            is String -> v.toDoubleOrNull() ?: throw IllegalArgumentException("not a number: $v")
            else -> throw IllegalArgumentException("not a number: $v")
        }
        fun s(i: Int): String = a[i].toString()
        return try {
            val r: Double? = when (fn) {
                "difference" -> d(0) - d(1)
                "abs_difference" -> abs(d(0) - d(1))
                "sum" -> a.indices.sumOf { d(it) }
                "ratio_pct" -> if (d(1) == 0.0) null else 100.0 * abs(d(0)) / abs(d(1))
                // Highest leg vs the rating (audit ELEC-3); CheckEngine passes only the legs that have a value and are shown.
                "max_ratio_pct" -> if (a.size < 2 || d(a.size - 1) == 0.0) null
                    else 100.0 * (0 until a.size - 1).maxOf { abs(d(it)) } / abs(d(a.size - 1))
                // base - slope x (x - start) above start (audit M23, VFD-2: altitude derates).
                "linear_derate" -> d(0) - d(3) * maxOf(0.0, d(1) - d(2))
                "deviation_pct" -> if (d(1) == 0.0) null else 100.0 * (d(0) - d(1)) / d(1)
                "abs_deviation_pct" -> if (d(1) == 0.0) null else abs(100.0 * (d(0) - d(1)) / d(1))
                // "mid": average of dew and bubble, the reference condensing temperature for a glide blend (audit M1).
                "sat_temp" -> if (s(1).equals("mid", true)) satTempMid(d(0), s(2), d(3)) else satTemp(d(0), side(s(1)), s(2), d(3))
                "superheat" -> satTemp(d(0), Side.DEW, s(2), d(3))?.let { d(1) - it }
                "subcooling" -> satTemp(d(0), Side.BUBBLE, s(2), d(3))?.let { it - d(1) }
                "imbalance_pct" -> imbalancePct(a.indices.map { d(it) })
                // Outlet minus inlet, signed (audit M36). With the inlet negative, as normal, this equals adding the two
                // numbers and ignoring signs; it stays right when both read positive, and goes negative if hoses are swapped.
                "tesp" -> d(0) - d(1)
                "cfm_per_ton" -> if (d(1) == 0.0) null else d(0) / d(1)
                "expected_amps_resistive" -> expectedAmpsResistive(d(0), d(1), d(2), s(3), if (a.size > 4) d(4) else null)
                "heat_strip_cfm" -> heatStripCfm(d(0), d(1), d(2), d(3), d(4))
                "transformer_load_pct" -> if (d(2) == 0.0) null else 100.0 * d(0) * d(1) / d(2)
                "hydronic_fill_psig" -> d(0) / 2.31 + 4.0
                "max_operating_psig_for_relief" -> d(0) - maxOf(0.10 * d(0), 5.0)
                "dc_bus_expected" -> 1.414 * d(0)
                "bpi_min_draft_pa" -> bpiMinDraftPa(d(0))
                "psy_dewpoint" -> Psychro.dewPointF(d(0), d(1))
                "psy_rh_from_wb" -> Psychro.rhFromWb(d(0), d(1), d(2))
                "psy_enthalpy" -> Psychro.enthalpyBtuLb(d(0), d(1))
                "scale" -> d(0) * d(1)
                "abs_plus" -> abs(d(0)) + d(1)
                // Input by clocking the meter: 3,600 x cu ft per revolution x heating value / seconds (audit M24, Goodman GMS8).
                "gas_input_clocked" -> if (d(1) <= 0.0) null else 3600.0 * d(0) * d(2) / d(1)
                else -> null
            }
            r?.takeIf { it.isFinite() }
        } catch (e: IllegalArgumentException) {
            null
        } catch (e: IndexOutOfBoundsException) {
            null
        }
    }

    companion object {
        val KNOWN_FUNCTIONS = setOf(
            "difference", "abs_difference", "sum", "ratio_pct", "deviation_pct", "abs_deviation_pct", "sat_temp",
            "superheat", "subcooling", "imbalance_pct", "tesp", "cfm_per_ton", "expected_amps_resistive", "heat_strip_cfm",
            "transformer_load_pct", "hydronic_fill_psig", "max_operating_psig_for_relief", "dc_bus_expected",
            "bpi_min_draft_pa", "psy_dewpoint", "psy_rh_from_wb", "psy_enthalpy", "scale", "abs_plus", "table_lookup_2d",
            "max_ratio_pct", "linear_derate", "gas_input_clocked",
        )

        fun side(s: String) = if (s.equals("bubble", true)) Side.BUBBLE else Side.DEW

        fun imbalancePct(v: List<Double>): Double? {
            if (v.size < 2) return null
            val avg = v.average()
            if (avg == 0.0) return null
            return 100.0 * v.maxOf { abs(it - avg) } / avg
        }

        /**
         * Current of a resistive heater at [volts]. Rated power holds only at its rated voltage: a resistor's power
         * scales with V squared, so with [ratedVolts] the watts are rated x (V / V rated)^2 (audit M4: a 10 kW, 240 V
         * heater on 208 V draws about 36 A, not 48 A). Without it the heater is taken as rated at [volts].
         */
        fun expectedAmpsResistive(power: Double, volts: Double, phase: Double, unit: String, ratedVolts: Double? = null): Double? {
            if (volts <= 0.0) return null
            val ratedW = if (unit == "kW") power * 1000.0 else power
            val watts = if (ratedVolts != null && ratedVolts > 0.0) ratedW * (volts / ratedVolts) * (volts / ratedVolts) else ratedW
            return if (phase.toInt() == 3) watts / (sqrt(3.0) * volts) else watts / volts
        }

        /**
         * Airflow from a resistance-heat test: measured watts (V x A, x 1.732 for 3-phase) x 3.412 Btu/W
         * / (1.08 x density ratio x temperature rise). 1.08 = 60 min/h x 0.075 lb/ft3 x 0.24 Btu/lb-F at
         * sea level; density ratio = local barometric / sea-level pressure (same temperature).
         */
        fun heatStripCfm(volts: Double, amps: Double, phase: Double, riseF: Double, elevFt: Double): Double? {
            if (riseF <= 0.0 || volts <= 0.0 || amps <= 0.0) return null
            val watts = if (phase.toInt() == 3) sqrt(3.0) * volts * amps else volts * amps
            val ratio = Altitude.pAtmPsia(elevFt) / Altitude.SEA_LEVEL_PSIA
            return watts * 3.412 / (1.08 * ratio * riseF)
        }

        fun bpiMinDraftPa(tOutF: Double): Double = when {
            tOutF < 10 -> -2.5
            tOutF > 90 -> -0.5
            else -> tOutF / 40.0 - 2.75
        }
    }
}
