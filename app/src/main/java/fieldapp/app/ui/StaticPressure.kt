package fieldapp.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.engine.CheckEngine

/**
 * Static pressure strip in airflow order (UA training diagram): components with the test-port reading between them,
 * then the derived drops and TESP. Entry happens in the fields below; this is the picture.
 */
@Composable
fun StaticPressureStrip(eng: CheckEngine, inst: Int?, @Suppress("UNUSED_PARAMETER") tick: Int) {
    val t = eng.template
    fun v(id: String): String? = if (t.fieldById.containsKey(id)) CheckEngine.numberOf(eng.get(id, inst))?.let { "%+.2f".format(it) } ?: "—" else null
    val furnaceLayout = t.fieldById.containsKey("sp_return_duct")
    val parts: List<Pair<String, String?>> = if (furnaceLayout) listOf(
        "Return duct" to null, "" to v("sp_return_duct"), "Filter" to null, "" to v("sp_after_filter"),
        "Blower" to null, "" to v("sp_unit_in")?.let { "in $it" }, "" to v("sp_unit_out")?.let { "out $it" }, "Coil" to null, "" to v("sp_after_coil"), "Supply" to null,
    ) else listOf(
        "Return" to null, "" to v("sp_unit_in")?.let { "in $it" }, "Filters · coil · fan" to null, "" to v("sp_unit_out")?.let { "out $it" }, "Supply" to null,
    )
    Column(Modifier.fillMaxWidth().padding(8.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            parts.forEach { (label, port) ->
                if (port != null) {
                    Box(Modifier.background(Color(0xFF1F4E79), RoundedCornerShape(6.dp)).padding(horizontal = 3.dp, vertical = 2.dp)) {
                        Text(port, color = Color.White, fontSize = 10.sp, fontWeight = FontWeight.Bold)
                    }
                } else if (label.isNotEmpty()) {
                    Box(Modifier.weight(1f).height(36.dp).border(1.dp, MaterialTheme.colorScheme.outline, RoundedCornerShape(4.dp)), contentAlignment = Alignment.Center) {
                        Text(label, fontSize = 10.sp, textAlign = TextAlign.Center, lineHeight = 11.sp)
                    }
                }
            }
        }
        val tesp = CheckEngine.numberOf(eng.get("sp_tesp", inst))
        val pct = CheckEngine.numberOf(eng.get("sp_tesp_pct", inst))
        val fd = CheckEngine.numberOf(eng.get("sp_filter_drop", inst))
        val cd = CheckEngine.numberOf(eng.get("sp_coil_drop", inst))
        val items = listOfNotNull(
            tesp?.let { "TESP %.2f in.".format(it) + (pct?.let { p -> " (%.0f%% of rated)".format(p) } ?: "") },
            fd?.let { "filter drop %.2f".format(it) }, cd?.let { "coil drop %.2f".format(it) },
        )
        Text(if (items.isEmpty()) "Enter the port readings below (supply side +, return side −). TESP = out − in: with in reading −, add the two and ignore signs; if both read +, subtract." else items.joinToString(" · "),
            fontSize = 12.sp, modifier = Modifier.padding(top = 4.dp))
        Text("Budget of rated TESP (NCI, matches the training sheet): filter 20%, coil 40%, supply 20%, return 20%.", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
