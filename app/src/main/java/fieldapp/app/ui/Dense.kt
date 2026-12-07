package fieldapp.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowDropDown
import androidx.compose.material.icons.filled.Link
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusDirection
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.engine.CheckEngine
import fieldapp.engine.Field
import fieldapp.engine.Severity
import kotlinx.serialization.json.JsonPrimitive

/** Sizes from docs/handoff-04/APP-DENSITY-SPEC.md (Duet handoff 04), section 9. */
object D {
    val pad = 12.dp
    val rowMin = 48.dp
    val input = 40.dp
    val computedBox = 32.dp
    val header = 48.dp
    val label = 14.sp
    val labelLine = 18.sp
    val value = 16.sp
    val suffix = 12.sp
    val divider = Color(0xFFE4E2E6)
    val computedFill = Color(0xFFEEF0F5)
    val safetyText = Color(0xFFB3261E)
    val safetyFill = Color(0xFFFDECEA)
    val safetyBar = Color(0xFFC62828)
    val linkDiffers = Color(0xFFB8860B)
    val outline = Color(0xFF79747E)
}

/** Severity colour for text on white (spec 9): the fill colours are too faint as 12 sp text. */
fun severityTextColor(s: Severity?): Color = when (s) {
    Severity.CRITICAL -> Color(0xFFC62828)
    Severity.ALERT -> Color(0xFFB05300)
    Severity.WATCH -> Color(0xFF8A6D00)
    else -> Color.Unspecified
}

/** Number box width by unit length (spec 3.2). */
fun numberWidth(unit: String?): Dp = when ((unit ?: "").length) { in 0..3 -> 104.dp; in 4..5 -> 120.dp; else -> 144.dp }

// ------------------------------------------------------------------ keyboard bar (spec 3.13)
/** The focused number box registers its sign toggle here, so the bar's ± acts on it. */
class KeyBarState {
    var focused by mutableStateOf(false)
    var negativeOk by mutableStateOf(false)
    var toggleSign: (() -> Unit)? = null
    var owner: Any? = null
}

val LocalKeyBar = compositionLocalOf { KeyBarState() }

@Composable
fun KeyboardBar(state: KeyBarState) {
    if (!state.focused) return
    val fm = LocalFocusManager.current
    Surface(tonalElevation = 3.dp) {
        Column {
            HorizontalDivider()
            Row(Modifier.fillMaxWidth().height(48.dp), verticalAlignment = Alignment.CenterVertically) {
                TextButton(onClick = { state.toggleSign?.invoke() }, enabled = state.negativeOk, modifier = Modifier.width(56.dp)) { Text("±", fontSize = 20.sp) }
                TextButton(onClick = { fm.moveFocus(FocusDirection.Previous) }, modifier = Modifier.width(56.dp)) { Text("‹", fontSize = 22.sp) }
                TextButton(onClick = { fm.moveFocus(FocusDirection.Next) }, modifier = Modifier.width(56.dp)) { Text("›", fontSize = 22.sp) }
                Spacer(Modifier.weight(1f))
                TextButton(onClick = { fm.clearFocus() }) { Text("Done") }
            }
        }
    }
}

// ------------------------------------------------------------------ inputs
@Composable
private fun OutlineBox(width: Dp?, border: Color, borderWidth: Dp, fill: Color = Color.Transparent, content: @Composable () -> Unit) {
    val m = (if (width != null) Modifier.width(width) else Modifier.fillMaxWidth())
    Box(m.height(D.input).background(fill, RoundedCornerShape(4.dp)).border(borderWidth, border, RoundedCornerShape(4.dp)).padding(horizontal = 8.dp),
        contentAlignment = Alignment.CenterEnd) { content() }
}

/** 40 dp number box, value right-aligned, unit as suffix (spec 3.2). Keeps what was typed, reports a Double or null. */
@Composable
fun DenseNumber(value: Double?, unit: String?, negativeOk: Boolean, onValue: (Double?) -> Unit, width: Dp? = numberWidth(unit),
                severity: Severity? = null, linked: Boolean = false, differs: Boolean = false, description: String = "") {
    var text by remember { mutableStateOf(value?.let { fmtNum(it) } ?: "") }
    val parsed = text.toDoubleOrNull()
    if (value != parsed && !(value == null && (text == "-" || text == "." || text == "-." || text.isEmpty()))) text = value?.let { fmtNum(it) } ?: ""
    val src = remember { MutableInteractionSource() }
    val focused by src.collectIsFocusedAsState()
    val bar = LocalKeyBar.current
    fun toggle() {
        val v = text.toDoubleOrNull()
        text = if (text.startsWith("-")) text.removePrefix("-") else "-$text"
        onValue(v?.let { -it } ?: text.toDoubleOrNull())
    }
    val token = remember { Any() }
    LaunchedEffect(focused, negativeOk) {
        if (focused) { bar.owner = token; bar.focused = true; bar.negativeOk = negativeOk; bar.toggleSign = { toggle() } }
        else if (bar.owner === token) { bar.owner = null; bar.focused = false; bar.toggleSign = null }
    }
    val border = when {
        focused -> MaterialTheme.colorScheme.primary
        severity != null && severity != Severity.OK -> severityColor(severity)
        differs -> D.linkDiffers
        else -> D.outline
    }
    val bw = if (focused || (severity != null && severity != Severity.OK) || differs) 2.dp else 1.dp
    val fm = LocalFocusManager.current
    BasicTextField(
        value = text,
        onValueChange = { s -> val clean = s.filter { it.isDigit() || it == '.' || it == '-' }; text = clean; onValue(clean.toDoubleOrNull()) },
        singleLine = true,
        interactionSource = src,
        textStyle = TextStyle(fontSize = D.value, textAlign = TextAlign.End, color = MaterialTheme.colorScheme.onSurface),
        cursorBrush = SolidColor(MaterialTheme.colorScheme.primary),
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number, imeAction = ImeAction.Next),
        keyboardActions = KeyboardActions(onNext = { fm.moveFocus(FocusDirection.Next) }),
        modifier = Modifier.semantics { if (description.isNotEmpty()) contentDescription = description },
        decorationBox = { inner ->
            OutlineBox(width, border, bw) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    if (linked) Icon(Icons.Default.Link, "From the asset", Modifier.size(14.dp), tint = MaterialTheme.colorScheme.onSurfaceVariant)
                    Box(Modifier.weight(1f), contentAlignment = Alignment.CenterEnd) { inner() }
                    if (!unit.isNullOrBlank()) Text(" $unit", fontSize = D.suffix, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1)
                }
            }
        },
    )
}

/** Filled read-only box for computed values (spec 3.3). */
@Composable
fun ComputedBox(text: String, unit: String?, width: Dp, severity: Severity?) {
    Box(Modifier.width(width).height(D.computedBox).background(D.computedFill, RoundedCornerShape(4.dp))
        .then(if (severity != null && severity != Severity.OK) Modifier.border(2.dp, severityColor(severity), RoundedCornerShape(4.dp)) else Modifier)
        .padding(horizontal = 8.dp), contentAlignment = Alignment.CenterEnd) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(text, fontSize = D.value, fontWeight = FontWeight.Medium, maxLines = 1)
            if (!unit.isNullOrBlank() && text != "—") Text(" $unit", fontSize = D.suffix, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1)
        }
    }
}

/** Segmented control: tap the selected segment again to clear (spec 3.4, 3.5). */
@Composable
fun Segmented(options: List<Pair<String, String>>, selected: String?, segWidth: Dp?, onSelect: (String?) -> Unit,
              selectedFill: (String) -> Color = { Color(0xFFD3E3FD) }, selectedText: (String) -> Color = { Color.Unspecified }) {
    val shape = RoundedCornerShape(20.dp)
    Row((if (segWidth == null) Modifier.fillMaxWidth() else Modifier).height(48.dp), verticalAlignment = Alignment.CenterVertically) {
        Row(Modifier.then(if (segWidth == null) Modifier.fillMaxWidth() else Modifier).height(D.input).border(1.dp, D.outline, shape)
            .background(Color.Transparent, shape)) {
            options.forEachIndexed { i, (v, label) ->
                val on = selected == v
                val segShape = when (i) { 0 -> RoundedCornerShape(topStart = 20.dp, bottomStart = 20.dp); options.lastIndex -> RoundedCornerShape(topEnd = 20.dp, bottomEnd = 20.dp); else -> RoundedCornerShape(0.dp) }
                Box(Modifier.then(if (segWidth == null) Modifier.weight(1f) else Modifier.width(segWidth)).height(D.input)
                    .background(if (on) selectedFill(v) else Color.Transparent, segShape)
                    .clickable { onSelect(if (on) null else v) }, contentAlignment = Alignment.Center) {
                    Text(label, fontSize = 13.sp, fontWeight = FontWeight.Medium, color = if (on) selectedText(v) else Color.Unspecified, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
                if (i < options.lastIndex) Box(Modifier.width(1.dp).height(D.input).background(D.outline))
            }
        }
    }
}

@Composable
fun PassFail(selected: String?, onSelect: (String?) -> Unit) =
    Segmented(listOf("pass" to "Pass", "fail" to "Fail", "na" to "N/A"), selected, 52.dp, onSelect,
        selectedFill = { when (it) { "pass" -> Color(0xFF2E7D32); "fail" -> Color(0xFFC62828); else -> Color(0xFFD3E3FD) } },
        selectedText = { if (it == "na") Color.Unspecified else Color.White })

/** Dropdown for choices that don't fit as segments (spec 3.5 rule 3). First item "Clear" when set. */
@Composable
fun DropdownChoice(options: List<Pair<String, String>>, selected: String?, width: Dp, onSelect: (String?) -> Unit) {
    var open by remember { mutableStateOf(false) }
    Box {
        Box(Modifier.width(width).heightIn(min = 48.dp).clickable { open = true }, contentAlignment = Alignment.Center) {
            OutlineBox(width, D.outline, 1.dp) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(options.firstOrNull { it.first == selected }?.second ?: "Select", fontSize = 14.sp, maxLines = 1, overflow = TextOverflow.Ellipsis,
                        color = if (selected == null) MaterialTheme.colorScheme.onSurfaceVariant else Color.Unspecified, modifier = Modifier.weight(1f))
                    Icon(Icons.Default.ArrowDropDown, null)
                }
            }
        }
        DropdownMenu(open, { open = false }) {
            if (selected != null) DropdownMenuItem(text = { Text("Clear", fontSize = 14.sp) }, onClick = { open = false; onSelect(null) })
            options.forEach { (v, l) -> DropdownMenuItem(text = { Text(l, fontSize = 14.sp) }, onClick = { open = false; onSelect(v) }) }
        }
    }
}

// ------------------------------------------------------------------ row frame
/**
 * Label left, input right; stacks when the label needs more than 3 lines beside the slot (spec 3.1).
 * Tapping the label opens the info sheet. [trailing] sits right after the label (pills, ⚠).
 */
@Composable
fun DenseRow(label: String, slot: Dp?, onLabel: () -> Unit, forceStack: Boolean = false,
             trailing: @Composable () -> Unit = {}, trailingWidth: Dp = 0.dp, input: @Composable () -> Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth().padding(horizontal = D.pad)) {
        val measurer = rememberTextMeasurer()
        val density = LocalDensity.current
        val style = TextStyle(fontSize = D.label, lineHeight = D.labelLine)
        val labelWidth = if (slot == null) 0.dp else maxWidth - slot - 8.dp - trailingWidth - 16.dp
        val stacked = forceStack || slot == null || labelWidth < 60.dp || run {
            val px = with(density) { labelWidth.roundToPx() }
            measurer.measure(label, style, constraints = androidx.compose.ui.unit.Constraints(maxWidth = px)).lineCount > 3
        }
        val labelView: @Composable (Modifier) -> Unit = { m ->
            Row(m.clickable(onClickLabel = "Details", onClick = onLabel), verticalAlignment = Alignment.CenterVertically) {
                Text(label, style = style, modifier = Modifier.weight(1f, fill = false))
                Text(" ⓘ", fontSize = 11.sp, color = MaterialTheme.colorScheme.primary)
                trailing()
            }
        }
        if (!stacked) {
            Row(Modifier.fillMaxWidth().heightIn(min = D.rowMin).padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                labelView(Modifier.weight(1f))
                Spacer(Modifier.width(8.dp))
                input()
            }
        } else {
            Column(Modifier.fillMaxWidth().padding(top = 6.dp, bottom = 4.dp)) {
                labelView(Modifier.fillMaxWidth())
                Spacer(Modifier.height(4.dp))
                Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterEnd) { input() }
            }
        }
    }
}

@Composable
fun SafetyStrip(text: String) {
    Row(Modifier.fillMaxWidth().background(D.safetyFill)) {
        Box(Modifier.width(3.dp).heightIn(min = 20.dp).background(D.safetyBar))
        Text("⚠ $text", fontSize = 12.sp, lineHeight = 16.sp, fontWeight = FontWeight.SemiBold, color = D.safetyText,
            modifier = Modifier.padding(start = 9.dp, end = 12.dp, top = 4.dp, bottom = 4.dp))
    }
}

@Composable
fun BandLine(text: String, s: Severity?) {
    Text(text, fontSize = 12.sp, lineHeight = 16.sp, color = severityTextColor(s), maxLines = 2, overflow = TextOverflow.Ellipsis,
        modifier = Modifier.fillMaxWidth().padding(start = D.pad, end = D.pad, bottom = 6.dp))
}

@Composable
fun Pill(text: String) {
    Box(Modifier.padding(start = 6.dp).border(1.dp, D.outline, RoundedCornerShape(8.dp)).padding(horizontal = 5.dp)) {
        Text(text, fontSize = 10.sp, lineHeight = 14.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
fun SevPill(s: Severity, capped: Boolean) {
    Box(Modifier.padding(start = 6.dp).height(20.dp).background(severityColor(s), RoundedCornerShape(10.dp)).padding(horizontal = 6.dp),
        contentAlignment = Alignment.Center) {
        Text((if (capped) "⚠ " else "") + s.word, color = if (s == Severity.WATCH) Color(0xFF1B1B1F) else Color.White, fontSize = 11.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable
fun RowDivider() = HorizontalDivider(color = D.divider)

// ------------------------------------------------------------------ number groups (spec 4)
sealed class RowItem {
    data class Single(val f: Field) : RowItem()
    data class Group(val caption: String, val members: List<Field>, val tails: List<String>, val readout: Field?) : RowItem()
}

private fun balanced(s: String): Boolean = s.count { it == '(' } == s.count { it == ')' } && s.indexOf(')').let { c -> c < 0 || s.indexOf('(') in 0 until c }

private val PHASE = Regex("[A-Z][0-9]")

/** Group 2-4 consecutive number fields that share their label start and unit (spec 4.2). Display only. */
fun groupRows(fields: List<Field>): List<RowItem> {
    val out = mutableListOf<RowItem>()
    var i = 0
    fun isNum(f: Field) = f.type == "number" || f.type == "integer"
    while (i < fields.size) {
        var done = false
        for (n in 4 downTo 2) {
            if (i + n > fields.size) continue
            val run = fields.subList(i, i + n)
            if (!run.all(::isNum) || run.map { it.unit }.distinct().size != 1) continue
            val words = run.map { it.label.split(' ').filter { w -> w.isNotEmpty() } }
            var p = 0
            while (words.all { it.size > p } && words.all { it[p] == words[0][p] }) p++
            if (p < 1) continue
            var caption: String? = null
            var tails: List<String>? = null
            val rest = words.map { it.drop(p) }
            val t1 = rest.map { it.joinToString(" ") }
            if (t1.all { it.length in 1..14 } && t1.distinct().size == n) { caption = words[0].take(p).joinToString(" "); tails = t1 }
            else {
                var s = 0
                while (rest.all { it.size > s + 1 } && rest.all { it[it.size - 1 - s] == rest[0][rest[0].size - 1 - s] }) s++
                if (s >= 1) {
                    val mids = rest.map { it.dropLast(s) }
                    if (mids.all { it.size in 1..2 && it.joinToString(" ").length in 1..14 } && mids.map { it.joinToString(" ") }.distinct().size == n) {
                        caption = (words[0].take(p) + rest[0].takeLast(s)).joinToString(" "); tails = mids.map { it.joinToString(" ") }
                    }
                }
            }
            if (caption == null || tails == null) continue
            if (!balanced(caption) || !tails.all(::balanced)) continue
            if (tails.all { PHASE.matches(it) }) {
                val nb = listOfNotNull(fields.getOrNull(i - 1), fields.getOrNull(i + n))
                if (nb.any { isNum(it) && it.unit == run[0].unit && it.label.startsWith("$caption ") && it.label.removePrefix("$caption ").take(2).let { t -> PHASE.matches(t) } }) continue
            }
            val ids = run.map { it.id }.toSet()
            val next = fields.getOrNull(i + n)
            val readout = next?.takeIf { it.type == "computed" }?.let { c ->
                val args = c.compute?.args?.mapNotNull { (it as? JsonPrimitive)?.takeIf { p -> p.isString }?.content }
                    ?.filterNot { it.startsWith("asset:") || it.startsWith("setting:") || it.startsWith("table:") }
                    ?.flatMap { it.split('+', '-', '*', '/', ' ', '|') }?.filter { it.isNotBlank() } ?: emptyList()
                c.takeIf { args.size >= 2 && args.all { it in ids } }
            }
            out += RowItem.Group(caption, run, tails, readout)
            i += n + (if (readout != null) 1 else 0)
            done = true
            break
        }
        if (!done) { out += RowItem.Single(fields[i]); i++ }
    }
    return out
}

/** The number-group row (spec 4.3): caption, then one cell per member; optional read-out on the caption line. */
@Composable
fun NumberGroupRow(g: RowItem.Group, eng: CheckEngine, inst: Int?, tick: Int, onInfo: (Field) -> Unit, onSet: (Field, Double?) -> Unit,
                   held: (Field) -> Boolean) {
    val evals = g.members.map { m -> remember(tick, m.id, inst) { eng.evaluate(m.id, inst) } }
    g.members.forEach { m -> m.safety?.let { SafetyStrip(it) } }
    Column(Modifier.fillMaxWidth().padding(start = D.pad, end = D.pad, top = 2.dp, bottom = 4.dp)) {
        Row(Modifier.heightIn(min = 24.dp).fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Row(Modifier.weight(1f).clickable(onClickLabel = "Details") { onInfo(g.members.first()) }, verticalAlignment = Alignment.CenterVertically) {
                Text(g.caption, fontSize = D.label, lineHeight = D.labelLine)
                Text(" ⓘ", fontSize = 11.sp, color = MaterialTheme.colorScheme.primary)
                val worst = g.members.indices.filter { !held(g.members[it]) }.mapNotNull { evals[it].severity }.filter { it != Severity.OK }.maxByOrNull { it.ordinal }
                worst?.let { SevPill(it, false) }
            }
            g.readout?.let { ro ->
                val v = eng.get(ro.id, inst)
                val ev = remember(tick, ro.id, inst) { eng.evaluate(ro.id, inst) }
                val sev = ev.severity?.takeIf { it != Severity.OK && !held(ro) }
                Row(Modifier.clickable { onInfo(ro) }, verticalAlignment = Alignment.CenterVertically) {
                    Text((ro.shortLabel ?: ro.label) + " ", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.weight(1f, fill = false))
                    Text(if (CheckEngine.isEmptyValue(v)) "—" else displayValue(ro, v) + (ro.unit?.let { " $it" } ?: ""), fontSize = 14.sp, fontWeight = FontWeight.Medium,
                        color = if (sev != null) severityTextColor(sev) else Color.Unspecified)
                    sev?.let { SevPill(it, ev.capped) }
                }
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            g.members.forEachIndexed { k, m ->
                Column(Modifier.weight(1f)) {
                    Text(g.tails[k], fontSize = 11.sp, lineHeight = 14.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.padding(start = 2.dp))
                    DenseNumber(CheckEngine.numberOf(eng.get(m.id, inst)), m.unit, m.negativeOk(), { onSet(m, it) }, width = null,
                        severity = evals[k].severity?.takeIf { !held(m) }, linked = eng.isFromAsset(m.id, inst), description = "${m.label}, ${m.unit ?: ""}")
                }
            }
        }
    }
    g.members.forEachIndexed { k, m ->
        val ev = evals[k]
        if (!held(m) && ev.severity != null && ev.severity != Severity.OK) BandLine("${g.tails[k]}: ${ev.bandText ?: ev.target?.text ?: ""}", ev.severity)
    }
    RowDivider()
}
