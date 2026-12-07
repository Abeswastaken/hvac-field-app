package fieldapp.app.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.Info
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.engine.CheckEngine
import fieldapp.engine.Evaluation
import fieldapp.engine.Field
import fieldapp.engine.ReportBuilder
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive

/** Number entry that keeps what was typed (including "-" and "-.") and reports a Double or null. */
@Composable
fun NumberInput(value: Double?, unit: String?, negativeOk: Boolean, onValue: (Double?) -> Unit, modifier: Modifier = Modifier) {
    var text by remember { mutableStateOf(value?.let { fmtNum(it) } ?: "") }
    // Resync if the stored value changed from elsewhere (mode switch, undo).
    val parsed = text.toDoubleOrNull()
    if (value != parsed && !(value == null && (text == "-" || text == "." || text == "-." || text.isEmpty()))) {
        text = value?.let { fmtNum(it) } ?: ""
    }
    Row(verticalAlignment = Alignment.CenterVertically, modifier = modifier) {
        OutlinedTextField(
            value = text,
            onValueChange = { s ->
                val clean = s.filter { it.isDigit() || it == '.' || it == '-' }
                text = clean
                onValue(clean.toDoubleOrNull())
            },
            singleLine = true,
            suffix = { if (!unit.isNullOrBlank()) Text(unit, fontSize = 12.sp) },
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
            modifier = Modifier.widthIn(min = 120.dp, max = 190.dp),
        )
        if (negativeOk) TextButton(onClick = {
            val v = text.toDoubleOrNull()
            text = when {
                text.startsWith("-") -> text.removePrefix("-")
                else -> "-$text"
            }
            onValue(v?.let { -it } ?: text.toDoubleOrNull())
        }) { Text("±", fontSize = 18.sp) }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun ChipChoice(options: List<Pair<String, String>>, selected: String?, onSelect: (String?) -> Unit) {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        options.forEach { (v, label) ->
            FilterChip(selected = selected == v, onClick = { onSelect(if (selected == v) null else v) }, label = { Text(label, fontSize = 13.sp) })
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun MultiChoice(options: List<Pair<String, String>>, selected: List<String>, onChange: (List<String>) -> Unit) {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        options.forEach { (v, label) ->
            val on = v in selected
            FilterChip(selected = on, onClick = { onChange(if (on) selected - v else selected + v) }, label = { Text(label, fontSize = 13.sp) })
        }
    }
}

/** Target, status, sources, examples and formula for one field. */
@Composable
fun FieldInfoDialog(f: Field, e: Evaluation?, engine: CheckEngine, inst: Int?, seaLevel: String?, extra: List<String> = emptyList(), onDismiss: () -> Unit) {
    val r = repo()
    var refShown by remember { mutableStateOf<String?>(null) }
    AlertDialog(onDismissRequest = onDismiss, confirmButton = { TextButton(onClick = onDismiss) { Text("Close") } },
        title = { Text(f.label, fontSize = 18.sp) },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                f.safety?.let { Text("Safety: $it", color = Color(0xFFC62828), fontWeight = FontWeight.Bold, fontSize = 13.sp) }
                extra.forEach { Text(it, fontSize = 13.sp, color = MaterialTheme.colorScheme.secondary) }
                f.compute?.let { c ->
                    Text("Calculated: ${c.fn}(${c.args.joinToString(", ") { (it as? JsonPrimitive)?.content ?: it.toString() }})", fontSize = 12.sp)
                    val missing = c.args.mapNotNull { (it as? JsonPrimitive)?.takeIf { p -> p.isString }?.content }
                        .filter { a -> a !in CheckEngine.LITERALS && !a.startsWith("table:") && CheckEngine.isEmptyValue(engine.get(a, inst)) }
                    if (missing.isNotEmpty()) Text("Needs: " + missing.joinToString { m -> m.removePrefix("asset:").let { k -> engine.template.fieldById[k]?.label ?: "asset $k" } },
                        fontSize = 12.sp, color = MaterialTheme.colorScheme.secondary)
                }
                seaLevel?.let { Text(it, fontSize = 12.sp) }
                f.help?.let { Text(it, fontSize = 13.sp, modifier = Modifier.padding(top = 4.dp)) }
                val t = e?.target ?: engine.pickTarget(f, inst)
                if (t != null) {
                    HorizontalDivider(Modifier.padding(vertical = 6.dp))
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Normal value ", fontWeight = FontWeight.Bold, fontSize = 13.sp); StatusWord(t.status)
                    }
                    r.library.statusMeaning(t.status)?.let { Text(it, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                    Text(t.text, fontSize = 13.sp)
                    if (e?.lo != null || e?.hi != null) Text("Limits used: ${e.lo?.let { fmtNum(it) } ?: "-"} to ${e.hi?.let { fmtNum(it) } ?: "-"} ${t.unit ?: f.unit ?: ""}", fontSize = 12.sp)
                    e?.bandText?.let { Text("Band: $it", fontSize = 12.sp) }
                    if (e?.capped == true) Text("Capped at watch because the source is ${t.status}.", fontSize = 12.sp, color = Color(0xFFEF6C00))
                    t.examples.forEach { ex -> Text("Example: ${ex.text}" + (ex.ref?.let { " [$it]" } ?: ""), fontSize = 12.sp) }
                    if (t.refs.isNotEmpty()) {
                        Text("Sources (tap):", fontSize = 12.sp, modifier = Modifier.padding(top = 4.dp))
                        t.refs.forEach { id -> Text(id, color = MaterialTheme.colorScheme.primary, fontSize = 13.sp, modifier = Modifier.clickable { refShown = id }.padding(vertical = 2.dp)) }
                    }
                }
                if (f.sourceRefs.isNotEmpty()) f.sourceRefs.forEach { id -> Text(id, color = MaterialTheme.colorScheme.primary, fontSize = 13.sp, modifier = Modifier.clickable { refShown = id }.padding(vertical = 2.dp)) }
            }
        })
    refShown?.let { ReferenceDialog(it) { refShown = null } }
}

@Composable
fun ReferenceDialog(id: String, onDismiss: () -> Unit) {
    val r = repo()
    val ref = r.library.reference(id)
    val uri = LocalUriHandler.current
    AlertDialog(onDismissRequest = onDismiss, confirmButton = { TextButton(onClick = onDismiss) { Text("Close") } },
        title = { Text(id) },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                if (ref == null) { Text("Not in the reference library."); return@Column }
                fun s(k: String) = (ref[k] as? JsonPrimitive)?.content
                s("topic")?.let { Text(it, fontWeight = FontWeight.Bold) }
                s("status")?.let { StatusWord(it) }
                s("value")?.let { Text(it, fontSize = 13.sp) }
                s("conditions")?.let { Text("Conditions: $it", fontSize = 12.sp) }
                s("notes")?.let { Text("Notes: $it", fontSize = 12.sp) }
                (ref["sources"] as? JsonArray)?.forEach { src ->
                    val o = src as? JsonObject ?: return@forEach
                    fun so(k: String) = (o[k] as? JsonPrimitive)?.content
                    HorizontalDivider(Modifier.padding(vertical = 4.dp))
                    Text(listOfNotNull(so("publisher"), so("title")).joinToString(": "), fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                    listOfNotNull(so("doc_number"), so("revision"), so("page"), so("hosted_by")?.let { "hosted by $it" }).takeIf { it.isNotEmpty() }?.let { Text(it.joinToString(" · "), fontSize = 11.sp) }
                    so("quote")?.let { Text("“$it”", fontSize = 12.sp) }
                    so("url")?.let { u -> Text(u, fontSize = 11.sp, color = MaterialTheme.colorScheme.primary, modifier = Modifier.clickable { runCatching { uri.openUri(u) } }) }
                }
            }
        })
}

fun Field.negativeOk(): Boolean = unit in setOf("in. w.c.", "Pa", "F", "psig", "%") || id.startsWith("sp_") || id.contains("draft")

fun displayValue(f: Field, v: Any?): String = ReportBuilder.displayValue(f, v) ?: ""

@Composable
fun SmallInfoButton(onClick: () -> Unit) {
    IconButton(onClick = onClick, modifier = Modifier.width(36.dp)) { Icon(Icons.Outlined.Info, "Details", tint = MaterialTheme.colorScheme.primary) }
}

@Composable
fun Hint(text: String) { Text(text, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 2) }

@Composable
fun Gap() { Spacer(Modifier.width(6.dp)) }

@Composable
fun FullWidthText(text: String, color: Color = Color.Unspecified, bold: Boolean = false) {
    Text(text, color = color, fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal, fontSize = 13.sp, modifier = Modifier.fillMaxWidth())
}
