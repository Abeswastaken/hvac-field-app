package fieldapp.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.engine.Altitude
import fieldapp.engine.Side

/** P-T chart: site elevation and sea level side by side (gauge pressures). */
@Composable
fun PtScreen() {
    val r = repo()
    var refId by remember { mutableStateOf(r.settings.ptRefrigerant) }
    var elevText by remember { mutableStateOf(fmtNum(r.settings.defaultElevationFt)) }
    var pText by remember { mutableStateOf("") }
    var tText by remember { mutableStateOf("") }
    val ref = r.library.refrigerants.get(refId)
    val elev = elevText.toDoubleOrNull() ?: 0.0
    val pAtm = if (r.settings.gaugeReadsLocal) Altitude.pAtmPsia(elev) else Altitude.SEA_LEVEL_PSIA
    val sl = Altitude.SEA_LEVEL_PSIA
    val listState = rememberLazyListState()
    LaunchedEffect(refId, tText) {
        val t = tText.toDoubleOrNull() ?: return@LaunchedEffect
        val i = ref?.temps?.indexOfFirst { it >= t } ?: -1
        if (i >= 0) listState.scrollToItem(maxOf(0, i - 3))
    }
    Scaffold(topBar = { BackBar("P-T chart", null, subtitle = ref?.let { "${it.name} · ${it.safetyClass ?: ""}" + (if (it.hasGlide) " · glide: dew for superheat, bubble for subcooling" else "") }) }) { pad ->
        Column(Modifier.padding(pad).padding(horizontal = 12.dp).fillMaxSize()) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Dropdown("Refrigerant", r.library.refrigerantIds(), refId, { it }, { refId = it; r.settings.ptRefrigerant = it }, Modifier.weight(1f))
                OutlinedTextField(elevText, { elevText = it }, label = { Text("Elevation ft") }, singleLine = true, modifier = Modifier.weight(0.6f),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
            }
            if (ref == null) { Text("Refrigerant not loaded."); return@Column }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedTextField(pText, { pText = it }, label = { Text("Gauge psig") }, singleLine = true, modifier = Modifier.weight(1f),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
                OutlinedTextField(tText, { tText = it }, label = { Text("Temp °F") }, singleLine = true, modifier = Modifier.weight(1f),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
            }
            Card(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
                Column(Modifier.padding(10.dp)) {
                    pText.toDoubleOrNull()?.let { p ->
                        fun t(side: Side, atm: Double) = ref.satTempF(p + atm, side)?.let { "%.1f °F".format(it) } ?: "out of chart"
                        Text("$p psig →", fontWeight = FontWeight.Bold)
                        if (ref.hasGlide) {
                            Text("@ ${fmtNum(elev)} ft:  dew ${t(Side.DEW, pAtm)} · bubble ${t(Side.BUBBLE, pAtm)}")
                            Text("@ sea level:  dew ${t(Side.DEW, sl)} · bubble ${t(Side.BUBBLE, sl)}")
                        } else {
                            Text("@ ${fmtNum(elev)} ft: ${t(Side.DEW, pAtm)}    @ sea level: ${t(Side.DEW, sl)}")
                        }
                    }
                    tText.toDoubleOrNull()?.let { tf ->
                        fun p(side: Side, atm: Double) = ref.satPressurePsia(tf, side)?.let { "%.1f psig".format(it - atm) } ?: "out of chart"
                        Text("$tf °F →", fontWeight = FontWeight.Bold)
                        if (ref.hasGlide) {
                            Text("@ ${fmtNum(elev)} ft:  bubble ${p(Side.BUBBLE, pAtm)} · dew ${p(Side.DEW, pAtm)}")
                            Text("@ sea level:  bubble ${p(Side.BUBBLE, sl)} · dew ${p(Side.DEW, sl)}")
                        } else Text("@ ${fmtNum(elev)} ft: ${p(Side.DEW, pAtm)}    @ sea level: ${p(Side.DEW, sl)}")
                    }
                    if (pText.isBlank() && tText.isBlank()) Text("Type a pressure or a temperature. Gauges read relative to local air pressure (${"%.2f".format(pAtm)} psia at ${fmtNum(elev)} ft).", fontSize = 12.sp)
                    ref.accuracyNote?.let { Text(it, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                    if (ref.safetyStatus == "unverified") Text("Safety class not re-checked in a primary source.", fontSize = 11.sp, color = MaterialTheme.colorScheme.secondary)
                }
            }
            val head = if (ref.hasGlide) "  °F   bub@${fmtNum(elev)}  dew@${fmtNum(elev)}  bub@SL  dew@SL" else "  °F   psig@${fmtNum(elev)} ft   psig@sea level"
            Text(head, fontFamily = FontFamily.Monospace, fontSize = 12.sp, fontWeight = FontWeight.Bold,
                modifier = Modifier.fillMaxWidth().background(MaterialTheme.colorScheme.primary.copy(alpha = 0.12f)).padding(4.dp))
            LazyColumn(state = listState) {
                items(ref.temps.indices.toList()) { i ->
                    val tf = ref.temps[i]
                    fun g(p: Double, atm: Double) = "%7.1f".format(p - atm)
                    val line = if (ref.hasGlide) "%5.0f  %s  %s  %s  %s".format(tf, g(ref.pBubble[i], pAtm), g(ref.pDew[i], pAtm), g(ref.pBubble[i], sl), g(ref.pDew[i], sl))
                    else "%5.0f     %s          %s".format(tf, g(ref.pDew[i], pAtm), g(ref.pDew[i], sl))
                    val hl = tText.toDoubleOrNull()?.let { kotlin.math.abs(it - tf) < 0.5 } == true
                    Text(line, fontFamily = FontFamily.Monospace, fontSize = 12.sp,
                        modifier = Modifier.fillMaxWidth().background(if (hl) MaterialTheme.colorScheme.secondary.copy(alpha = 0.25f) else androidx.compose.ui.graphics.Color.Transparent).padding(horizontal = 4.dp))
                }
            }
        }
    }
}
