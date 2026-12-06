package fieldapp.app.ui

import android.graphics.Paint
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Card
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.app.data.OpenCheck
import fieldapp.engine.Altitude
import fieldapp.engine.CheckEngine
import fieldapp.engine.Psychro
import fieldapp.engine.Refrigerant
import kotlin.math.ln

private fun DrawScope.label(text: String, x: Float, y: Float, color: Color, size: Float = 24f, alignRight: Boolean = false, bold: Boolean = false) {
    drawIntoCanvas { c ->
        val p = Paint().apply {
            // Sizes were written as raw pixels; scale to sp with an 11 sp floor so labels follow density and font scale (review H18).
            this.color = color.toArgb(); textSize = maxOf(11f, size / 2f) * density * fontScale; isAntiAlias = true
            textAlign = if (alignRight) Paint.Align.RIGHT else Paint.Align.LEFT
            isFakeBoldText = bold
        }
        c.nativeCanvas.drawText(text, x, y, p)
    }
}

// ------------------------------------------------------------------------------------------- P-H

data class CyclePoint(val name: String, val h: Double, val pAbs: Double)
/** [slots] holds points 1-4 in order, null where a reading is missing. */
data class Cycle(val slots: List<CyclePoint?>, val nre: Double?, val hoc: Double?, val notes: List<String>) {
    val points: List<CyclePoint> get() = slots.filterNotNull()
}

fun cycleFrom(eng: CheckEngine, inst: Int?, ref: Refrigerant, pAtm: Double): Cycle {
    // Field ids by role: packaged/split sheets, then chiller sheets (review H16).
    fun n(vararg ids: String) = ids.firstNotNullOfOrNull { CheckEngine.numberOf(eng.get(it, inst)) }
    val notes = mutableListOf<String>()
    val sp = n("cs_psig", "chc_suct_psig"); var st = n("cs_temp", "chc_suct_temp")
    val dpRaw = n("cx_disch_psig", "chc_disch_psig")
    val lpRaw = n("cl_psig")
    val dp = dpRaw ?: lpRaw; val dt = n("cx_dlt", "chc_disch_temp")
    val lp = lpRaw ?: dpRaw; val lt = n("cl_temp", "chc_liq_temp")
    if (st == null && sp != null && eng.template.fieldById.containsKey("chc_suct_psig")) {
        // Flooded evaporator: suction taken as saturated vapor (labelled as an assumption).
        st = ref.satTempF(sp + pAtm, fieldapp.engine.Side.DEW)?.let { it + 0.01 }
        if (st != null) notes += "Point 1 assumed saturated vapor at the suction pressure (no suction line temperature on this sheet)."
    }
    val h1 = if (sp != null && st != null) ref.hVaporAt(sp + pAtm, st) else null
    val h2 = if (dp != null && dt != null) ref.hVaporAt(dp + pAtm, dt) else null
    val h3 = lt?.let { ref.hLiquidAt(it) }
    // Fixed slots 1..4; the chart joins only neighbours that both exist, so a missing reading never draws a false line (review H15).
    val p1 = if (h1 != null) CyclePoint("1 suction", h1, sp!! + pAtm) else null.also { notes += "Point 1 needs suction pressure and suction line temperature." }
    val p2 = if (h2 != null) CyclePoint("2 discharge", h2, dp!! + pAtm) else null.also { notes += "Point 2 needs discharge pressure and discharge line temperature." }
    val p3 = if (h3 != null && lp != null) CyclePoint("3 liquid", h3, lp + pAtm) else null.also { notes += "Point 3 needs liquid line temperature and a pressure." }
    val p4 = if (h3 != null && sp != null) CyclePoint("4 evaporator in", h3, sp + pAtm) else null
    if (dpRaw == null && lpRaw != null) notes += "Discharge pressure not entered; liquid pressure used for point 2."
    if (lpRaw == null && dpRaw != null && p3 != null) notes += "Liquid pressure not entered; discharge pressure used for point 3."
    notes += "Liquid enthalpy uses saturated liquid at the liquid line temperature (standard approximation)."
    return Cycle(listOf(p1, p2, p3, p4), if (h1 != null && h3 != null) h1 - h3 else null, if (h1 != null && h2 != null) h2 - h1 else null, notes)
}

private fun cx(a: Double?, b: Double?) = a != null && b == null

@Composable
fun PhScreen(checkId: String?, onBack: (() -> Unit)?) {
    val r = repo()
    var oc by remember { mutableStateOf<OpenCheck?>(null) }
    var refId by remember { mutableStateOf(r.settings.ptRefrigerant) }
    var inst by remember { mutableStateOf(1) }
    LaunchedEffect(checkId) {
        if (checkId != null) r.openCheck(checkId)?.let { o -> oc = o; (o.engine.asset["refrigerant"] as? String)?.takeIf { it.isNotBlank() }?.let { refId = it } }
    }
    val ref = r.library.refrigerants.get(refId)
    val elev = oc?.entity?.elevationFt ?: r.settings.defaultElevationFt
    val pAtm = if (r.settings.gaugeReadsLocal) Altitude.pAtmPsia(elev) else Altitude.SEA_LEVEL_PSIA
    val eng = oc?.engine
    val group = eng?.template?.repeatOf?.get("cs_psig")
    val insts = group?.let { eng.instances(it) } ?: listOf(1)
    val cycle = if (eng != null && ref != null) runCatching { cycleFrom(eng, if (group != null) inst else null, ref, pAtm) }.getOrNull() else null
    val hasEnthalpy = ref != null && ref.hVapor.count { !it.isNaN() } >= 2 && ref.hLiquid.count { !it.isNaN() } >= 2
    Scaffold(topBar = { BackBar("P-H chart", onBack, subtitle = ref?.let { "${it.name} · enthalpy ASHRAE reference (h=0 sat. liquid −40 °F)" }) }) { pad ->
        Column(Modifier.padding(pad).padding(8.dp).fillMaxSize().verticalScroll(rememberScrollState())) {
            Dropdown("Refrigerant", r.library.refrigerantIds(), refId, { it }, { refId = it })
            if (insts.size > 1) Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) { insts.forEach { i -> FilterChip(inst == i, { inst = i }, { Text("Circuit $i") }) } }
            if (ref == null) { Text("Refrigerant not loaded."); return@Column }
            if (!hasEnthalpy) { Text("The P-H chart needs enthalpy columns for this refrigerant; this file has pressures only."); return@Column }
            PhCanvas(ref, cycle)
            if (cycle != null) Card(Modifier.fillMaxWidth().padding(top = 6.dp)) {
                Column(Modifier.padding(10.dp)) {
                    cycle.points.forEach { p -> Text("${p.name}: h ${"%.1f".format(p.h)} Btu/lb at ${"%.1f".format(p.pAbs - pAtm)} psig", fontSize = 13.sp) }
                    cycle.nre?.let { Text("Net refrigeration effect h1 − h4: ${"%.1f".format(it)} Btu/lb", fontWeight = FontWeight.Bold, color = Color(0xFF1565C0)) }
                    cycle.hoc?.let { Text("Heat of compression h2 − h1: ${"%.1f".format(it)} Btu/lb", fontWeight = FontWeight.Bold, color = Color(0xFFC62828)) }
                    if (cycle.nre != null && cycle.hoc != null && cycle.hoc > 0) Text("Ratio NRE / HOC: ${"%.2f".format(cycle.nre / cycle.hoc)} (based on line temperatures, not a measured COP)", fontSize = 12.sp)
                    cycle.notes.forEach { Text(it, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                }
            } else Text("Open from a check (menu → Plot on P-H chart) to plot the measured cycle.", fontSize = 12.sp)
        }
    }
}

@Composable
private fun PhCanvas(ref: Refrigerant, cycle: Cycle?) {
    val onSurf = MaterialTheme.colorScheme.onSurface
    val grid = MaterialTheme.colorScheme.outlineVariant
    Canvas(Modifier.fillMaxWidth().aspectRatio(0.9f).padding(top = 8.dp)) {
        val left = 70f; val bottom = size.height - 50f; val top = 20f; val right = size.width - 10f
        val pMin = maxOf(ref.pBubble.first(), 5.0); val pMax = (ref.criticalPsia ?: ref.pBubble.last()) * 1.05
        val hMin = (ref.hLiquid.filter { !it.isNaN() }.minOrNull() ?: 0.0) - 5
        val hMaxGrid = ref.shH.flatMap { row -> row.filter { !it.isNaN() }.toList() }.maxOrNull()
        val hvMax = ref.hVapor.filter { !it.isNaN() }.maxOrNull() ?: return@Canvas
        val hMax = minOf(hMaxGrid ?: (hvMax + 60), hvMax + 70)
        fun x(h: Double) = (left + (h - hMin) / (hMax - hMin) * (right - left)).toFloat()
        fun y(p: Double) = (bottom - (ln(p) - ln(pMin)) / (ln(pMax) - ln(pMin)) * (bottom - top)).toFloat()
        // Pressure grid (log)
        listOf(5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0, 2000.0).filter { it in pMin..pMax }.forEach { p ->
            drawLine(grid, Offset(left, y(p)), Offset(right, y(p)), 1f)
            label(fmtNum(p), left - 6, y(p) + 8, onSurf, 22f, alignRight = true)
        }
        var hTick = (Math.ceil(hMin / 20) * 20)
        while (hTick < hMax) { drawLine(grid, Offset(x(hTick), top), Offset(x(hTick), bottom), 1f); label(fmtNum(hTick), x(hTick) - 14, bottom + 26, onSurf, 22f); hTick += 20 }
        label("psia (log)", 4f, top + 4, onSurf, 22f)
        label("Enthalpy, Btu/lb", right - 190, bottom + 46, onSurf, 22f)
        // Dome
        val dome = Path()
        val liq = ref.temps.indices.filter { !ref.hLiquid[it].isNaN() }
        liq.forEachIndexed { k, i -> val px = x(ref.hLiquid[i]); val py = y(ref.pBubble[i]); if (k == 0) dome.moveTo(px, py) else dome.lineTo(px, py) }
        ref.temps.indices.reversed().filter { !ref.hVapor[it].isNaN() }.forEach { i -> dome.lineTo(x(ref.hVapor[i]), y(ref.pDew[i])) }
        drawPath(dome, onSurf, style = Stroke(3f))
        // Isotherms (superheated region), every 40 F
        ref.shTemps.forEachIndexed { j, tF ->
            if (tF.toInt() % 40 != 0) return@forEachIndexed
            val path = Path(); var started = false
            ref.shPressures.forEachIndexed { i, p ->
                val h = ref.shH.getOrNull(i)?.getOrNull(j) ?: Double.NaN
                if (!h.isNaN() && h <= hMax) { if (!started) { path.moveTo(x(h), y(p)); started = true } else path.lineTo(x(h), y(p)) }
            }
            if (started) drawPath(path, Color(0xFF9E9E9E), style = Stroke(1.5f))
            ref.shPressures.indices.firstOrNull { i -> !(ref.shH.getOrNull(i)?.getOrNull(j) ?: Double.NaN).isNaN() }?.let { i ->
                val h = ref.shH[i][j]; if (h <= hMax) label("${tF.toInt()}°", x(h) + 2, y(ref.shPressures[i]) - 4, Color(0xFF757575), 18f)
            }
        }
        // Cycle
        cycle?.takeIf { it.points.isNotEmpty() }?.let { cy ->
            val pts = cy.points
            for (i in 0 until 4) {
                val a = cy.slots[i]; val b = cy.slots[(i + 1) % 4]
                if (a != null && b != null) drawLine(Color(0xFFEF6C00), Offset(x(a.h), y(a.pAbs)), Offset(x(b.h), y(b.pAbs)), 4f)
            }
            pts.forEach { p -> drawCircle(Color(0xFFEF6C00), 8f, Offset(x(p.h), y(p.pAbs))); label(p.name.substringBefore(' '), x(p.h) + 8, y(p.pAbs) - 8, onSurf, 26f, bold = true) }
            // NRE and heat-of-compression bars under the dome
            val p4 = pts.firstOrNull { it.name.startsWith("4") }; val p1 = pts.firstOrNull { it.name.startsWith("1") }; val p2 = pts.firstOrNull { it.name.startsWith("2") }
            val by = bottom - 12f
            if (p4 != null && p1 != null) { drawLine(Color(0xFF1565C0), Offset(x(p4.h), by), Offset(x(p1.h), by), 10f); label("NRE", x(p4.h), by - 10, Color(0xFF1565C0), 22f, bold = true) }
            if (p1 != null && p2 != null) { drawLine(Color(0xFFC62828), Offset(x(p1.h), by), Offset(x(p2.h), by), 10f); label("HOC", x(p1.h) + 4, by - 10, Color(0xFFC62828), 22f, bold = true) }
        }
    }
}

// ------------------------------------------------------------------------------------------- Psych

data class PsyPoint(val name: String, val db: Double, val w: Double)

fun psyPointsFrom(eng: CheckEngine, elev: Double): List<PsyPoint> {
    val ids = eng.template.fields.map { it.id }.toSet()
    val out = mutableListOf<PsyPoint>()
    val names = mapOf("ra" to "Return", "sa" to "Supply", "ahu_ma" to "Mixed", "ahu_lc" to "Leaving coil", "ahu_sa" to "Supply", "ahu_ra" to "Return",
        "it_inlet" to "IT inlet", "crac_ra" to "Return", "crac_sa" to "Supply", "outdoor" to "Outdoor")
    for (id in ids.filter { it.endsWith("_db") }) {
        val pre = id.removeSuffix("_db")
        val db = CheckEngine.numberOf(eng.get(id)) ?: continue
        val wb = if ("${pre}_wb" in ids) CheckEngine.numberOf(eng.get("${pre}_wb")) else null
        val rh = if ("${pre}_rh" in ids) CheckEngine.numberOf(eng.get("${pre}_rh")) else null
        val w = when { wb != null -> Psychro.wFromWb(db, wb, elev); rh != null -> Psychro.wFromRh(db, rh, elev); else -> null } ?: continue
        out += PsyPoint(names[pre] ?: pre, db, w)
    }
    return out.sortedBy { listOf("Outdoor", "Return", "Mixed", "Leaving coil", "Supply", "IT inlet").indexOf(it.name).let { i -> if (i < 0) 99 else i } }
}

@Composable
fun PsychScreen(checkId: String?, onBack: (() -> Unit)?) {
    val r = repo()
    var oc by remember { mutableStateOf<OpenCheck?>(null) }
    var elevText by remember { mutableStateOf(fmtNum(r.settings.defaultElevationFt)) }
    val manual = remember { mutableStateListOf<PsyPoint>() }
    var db by remember { mutableStateOf("") }; var wb by remember { mutableStateOf("") }; var rh by remember { mutableStateOf("") }
    LaunchedEffect(checkId) { if (checkId != null) r.openCheck(checkId)?.let { oc = it; elevText = fmtNum(it.entity.elevationFt) } }
    val elev = elevText.toDoubleOrNull() ?: 0.0
    val pts = (oc?.let { psyPointsFrom(it.engine, elev) } ?: emptyList()) + manual
    Scaffold(topBar = { BackBar("Psychrometric chart", onBack, subtitle = "At ${fmtNum(elev)} ft (${"%.2f".format(Altitude.pAtmPsia(elev))} psia)") }) { pad ->
        Column(Modifier.padding(pad).padding(8.dp).fillMaxSize().verticalScroll(rememberScrollState())) {
            OutlinedTextField(elevText, { elevText = it }, label = { Text("Elevation ft") }, singleLine = true, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
            PsyCanvas(elev, pts)
            Card(Modifier.fillMaxWidth().padding(top = 6.dp)) {
                Column(Modifier.padding(10.dp)) {
                    pts.forEach { p ->
                        val s = Psychro.state(p.db, p.w, elev)
                        Text("${p.name}: ${"%.1f".format(p.db)} °F DB · WB ${s.wb?.let { "%.1f".format(it) } ?: "—"} · RH ${s.rh?.let { "%.0f%%".format(it) } ?: "—"} · DP ${s.dp?.let { "%.1f".format(it) } ?: "—"} · ${"%.1f".format(s.grains)} gr/lb · h ${"%.1f".format(s.h)} Btu/lb", fontSize = 12.sp)
                    }
                    val ret = pts.firstOrNull { it.name == "Return" }; val sup = pts.firstOrNull { it.name == "Supply" }
                    if (ret != null && sup != null) {
                        val dh = Psychro.enthalpyBtuLb(ret.db, ret.w) - Psychro.enthalpyBtuLb(sup.db, sup.w)
                        Text("Return → supply: Δh ${"%.1f".format(dh)} Btu/lb, moisture removed ${"%.1f".format((ret.w - sup.w) * 7000)} gr/lb", fontWeight = FontWeight.Bold, fontSize = 13.sp)
                    }
                    Text("Equations: ASHRAE Fundamentals (liquid water, 32 °F and up), at local barometric pressure.", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            Text("Add a point", fontWeight = FontWeight.Bold, modifier = Modifier.padding(top = 8.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                OutlinedTextField(db, { db = it }, label = { Text("DB °F") }, singleLine = true, modifier = Modifier.weight(1f), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
                OutlinedTextField(wb, { wb = it }, label = { Text("WB °F") }, singleLine = true, modifier = Modifier.weight(1f), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
                OutlinedTextField(rh, { rh = it }, label = { Text("or RH %") }, singleLine = true, modifier = Modifier.weight(1f), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
            }
            TextButton(onClick = {
                val d = db.toDoubleOrNull() ?: return@TextButton
                val w = wb.toDoubleOrNull()?.let { Psychro.wFromWb(d, it, elev) } ?: rh.toDoubleOrNull()?.let { Psychro.wFromRh(d, it, elev) }
                if (w != null) manual += PsyPoint("Point ${manual.size + 1}", d, w)
            }) { Text("Plot point") }
        }
    }
}

@Composable
private fun PsyCanvas(elev: Double, pts: List<PsyPoint>) {
    val onSurf = MaterialTheme.colorScheme.onSurface
    val grid = MaterialTheme.colorScheme.outlineVariant
    Canvas(Modifier.fillMaxWidth().aspectRatio(1.1f).padding(top = 8.dp)) {
        val left = 20f; val right = size.width - 70f; val top = 20f; val bottom = size.height - 50f
        val dbMin = 30.0; val dbMax = 110.0
        val wMax = (Psychro.wFromRh(95.0, 100.0, elev) ?: 0.04) * 7000.0
        val gMax = (Math.ceil(minOf(wMax, 280.0) / 20) * 20)
        fun x(db: Double) = (left + (db - dbMin) / (dbMax - dbMin) * (right - left)).toFloat()
        fun y(gr: Double) = (bottom - gr / gMax * (bottom - top)).toFloat()
        var g = 0.0
        while (g <= gMax) { drawLine(grid, Offset(left, y(g)), Offset(right, y(g)), 1f); label(fmtNum(g), right + 6, y(g) + 8, onSurf, 20f); g += 20 }
        var d = 30.0
        while (d <= 110.0) { drawLine(grid, Offset(x(d), top), Offset(x(d), bottom), 1f); label(fmtNum(d), x(d) - 12, bottom + 24, onSurf, 20f); d += 10 }
        label("Dry bulb °F", (left + right) / 2 - 50, bottom + 46, onSurf, 22f)
        label("gr/lb", right + 6, top - 2, onSurf, 20f)
        // RH curves
        for (rh in listOf(10, 20, 30, 40, 50, 60, 70, 80, 90, 100)) {
            val path = Path(); var started = false; var lastX = 0f; var lastY = 0f
            var t = 32.0 // liquid-water equations only
            while (t <= dbMax) {
                val gr = (Psychro.wFromRh(t, rh.toDouble(), elev) ?: break) * 7000
                if (gr > gMax) break
                if (!started) { path.moveTo(x(t), y(gr)); started = true } else path.lineTo(x(t), y(gr))
                lastX = x(t); lastY = y(gr); t += 1.0
            }
            if (started) { drawPath(path, if (rh == 100) onSurf else Color(0xFF90A4AE), style = Stroke(if (rh == 100) 3f else 1.5f)); label("$rh%", lastX - 30, lastY - 4, Color(0xFF607D8B), 18f) }
        }
        // Wet bulb lines every 10 F
        var wbT = 40.0
        while (wbT <= 85.0) {
            val path = Path(); var started = false
            var t = wbT
            while (t <= dbMax) {
                val gr = (Psychro.wFromWb(t, wbT, elev) ?: break) * 7000
                if (gr < 0) break
                if (gr <= gMax) { if (!started) { path.moveTo(x(t), y(gr)); started = true } else path.lineTo(x(t), y(gr)) }
                t += 2.0
            }
            if (started) drawPath(path, Color(0xFFB0BEC5), style = Stroke(1f))
            wbT += 10.0
        }
        // Points and process line
        val colors = listOf(Color(0xFF1565C0), Color(0xFFEF6C00), Color(0xFF2E7D32), Color(0xFF6A1B9A), Color(0xFFC62828), Color(0xFF00838F))
        val ret = pts.firstOrNull { it.name == "Return" }; val sup = pts.firstOrNull { it.name == "Supply" }
        if (ret != null && sup != null) drawLine(Color(0xFFEF6C00), Offset(x(ret.db), y(ret.w * 7000)), Offset(x(sup.db), y(sup.w * 7000)), 4f)
        pts.forEachIndexed { i, p ->
            val c = colors[i % colors.size]
            drawCircle(c, 9f, Offset(x(p.db), y(p.w * 7000)))
            label(p.name, x(p.db) + 10, y(p.w * 7000) - 10, c, 24f, bold = true)
        }
    }
}
