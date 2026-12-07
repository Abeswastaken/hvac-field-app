package fieldapp.app.ui

import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Paint
import android.graphics.Typeface
import android.graphics.pdf.PdfDocument
import android.graphics.pdf.PdfRenderer
import android.os.Bundle
import android.os.CancellationSignal
import android.os.ParcelFileDescriptor
import android.print.PageRange
import android.print.PrintAttributes
import android.print.PrintDocumentAdapter
import android.print.PrintDocumentInfo
import android.print.PrintManager
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.FileProvider
import fieldapp.app.data.OpenCheck
import fieldapp.engine.CheckEngine
import fieldapp.engine.Field
import fieldapp.engine.Severity
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.doubleOrNull
import kotlinx.serialization.json.intOrNull
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import java.io.File
import java.io.FileOutputStream

/**
 * Sheet view: the printable troubleshooting sheet with a live box over every writing space.
 * Both views read and write the same check values, so nothing needs syncing.
 * Layout comes from data/sheets/<template>.layout.json, written by tools/printable (PDF points, origin bottom-left).
 */
data class SheetBox(val id: String, val inst: Int?, val page: Int, val kind: String, val x: Float, val y: Float, val w: Float, val h: Float) {
    val isField get() = id.startsWith("field:")
    val key get() = id.substringAfter(':')
}

data class SheetLayout(val template: String, val templateVersion: String, val pageW: Float, val pageH: Float, val pages: Int, val boxes: List<SheetBox>)

object Sheets {
    fun layout(ctx: Context, templateId: String): SheetLayout? = runCatching {
        val o = Json.parseToJsonElement(ctx.assets.open("sheets/$templateId.layout.json").bufferedReader().readText()).jsonObject
        fun JsonObject.f(k: String) = this[k]!!.jsonPrimitive.doubleOrNull!!.toFloat()
        SheetLayout(o["template"]!!.jsonPrimitive.content, o["template_version"]?.jsonPrimitive?.contentOrNull ?: "", o.f("page_w"), o.f("page_h"),
            o["pages"]!!.jsonPrimitive.intOrNull!!,
            o["boxes"]!!.jsonArray.map { e -> val b = e.jsonObject
                SheetBox(b["id"]!!.jsonPrimitive.content, b["inst"]?.jsonPrimitive?.intOrNull, b["page"]!!.jsonPrimitive.intOrNull!!, b["kind"]!!.jsonPrimitive.content,
                    b.f("x"), b.f("y"), b.f("w"), b.f("h")) })
    }.getOrNull()

    /** The bundled PDF copied to cache (PdfRenderer needs a seekable file). */
    fun pdfFile(ctx: Context, templateId: String): File? = runCatching {
        val f = File(ctx.cacheDir, "sheets/$templateId.pdf").apply { parentFile?.mkdirs() }
        ctx.assets.open("sheets/$templateId.pdf").use { i -> FileOutputStream(f).use { i.copyTo(it) } }
        f
    }.getOrNull()

    fun renderPages(f: File, pxPerPt: Float): List<Bitmap> {
        val out = mutableListOf<Bitmap>()
        ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY).use { fd ->
            PdfRenderer(fd).use { r ->
                for (i in 0 until r.pageCount) r.openPage(i).use { p ->
                    val bm = Bitmap.createBitmap((p.width * pxPerPt).toInt(), (p.height * pxPerPt).toInt(), Bitmap.Config.ARGB_8888)
                    bm.eraseColor(android.graphics.Color.WHITE)
                    p.render(bm, null, null, PdfRenderer.Page.RENDER_MODE_FOR_PRINT)
                    out += bm
                }
            }
        }
        return out
    }
}

/** What a box shows: the value as text (short), and the field behind it. */
private fun boxText(b: SheetBox, eng: CheckEngine): String {
    val t = eng.template
    if (b.isField) {
        val f = t.fieldById[b.key] ?: return ""
        val v = eng.get(f.id, b.inst)
        if (CheckEngine.isEmptyValue(v)) return ""
        return when (f.type) {
            "passfail" -> when (v.toString()) { "pass" -> "PASS"; "fail" -> "FAIL"; "na" -> "N/A"; else -> v.toString() }
            "boolean" -> if (v == true) "Yes" else ""
            "photo" -> ""
            else -> displayValue(f, v)
        }
    }
    val v = eng.assetValue(b.key, b.inst) ?: return ""
    return fieldapp.app.data.ReportValue.plain(v).let { s -> t.assetFieldByKey[b.key]?.choices?.firstOrNull { it.value == s }?.label ?: s }
}

/** Boxes that open an editor, in sheet order (page, then reading order), for ‹ › navigation. */
fun editableOrder(layout: SheetLayout, eng: CheckEngine): List<SheetBox> =
    layout.boxes.filter { b -> !b.isField || eng.template.fieldById[b.key]?.type != "computed" }

@Composable
fun SheetView(oc: OpenCheck, mode: String, tick: Int, onSet: (fid: String, inst: Int?, v: Any?) -> Unit, onSetAsset: (key: String, v: Any?) -> Unit,
              onInfo: (Field, Int?) -> Unit, onEditAsset: () -> Unit, suspects: List<fieldapp.engine.Suspect>, held: Set<String>) {
    val ctx = LocalContext.current
    val eng = oc.engine
    val t = eng.template
    val layout = remember(t.id) { Sheets.layout(ctx, t.id) }
    if (layout == null) {
        Text("No printable sheet is bundled for this equipment type.", Modifier.padding(16.dp)); return
    }
    var pages by remember(t.id) { mutableStateOf<List<Bitmap>?>(null) }
    LaunchedEffect(t.id) {
        pages = withContext(Dispatchers.IO) { Sheets.pdfFile(ctx, t.id)?.let { Sheets.renderPages(it, 2.5f) } }
    }
    var editing by remember { mutableStateOf<SheetBox?>(null) }
    val order = remember(t.id, tick) { editableOrder(layout, eng) }

    Column(Modifier.fillMaxSize()) {
        if (layout.templateVersion.isNotEmpty() && layout.templateVersion != t.version)
            Banner("This sheet was drawn for v${layout.templateVersion}; this check uses v${t.version}. Boxes for changed lines may be missing: use the list view for them.")
        SheetNotOnPaper(layout, eng, mode)
        val bms = pages
        if (bms == null) { Text("Loading sheet…", Modifier.padding(16.dp)); return@Column }
        val density = LocalDensity.current
        val gapPx = with(density) { 8.dp.toPx() }
        var widthPx by remember { mutableFloatStateOf(1f) }
        ZoomPan(Modifier.weight(1f), onTapContent = { c ->
            val pageHpx = widthPx * layout.pageH / layout.pageW
            val page = (c.y / (pageHpx + gapPx)).toInt()
            val ly = c.y - page * (pageHpx + gapPx)
            if (page in 0 until layout.pages && ly in 0f..pageHpx) {
                val k = layout.pageW / widthPx
                val px = c.x * k; val py = layout.pageH - ly * k
                // smallest box containing the point (a little slop: writing spaces are thin lines)
                layout.boxes.filter { b -> b.page == page + 1 && px >= b.x - 2 && px <= b.x + b.w + 2 && py >= b.y - 3 && py <= b.y + b.h + 3 }
                    .minByOrNull { it.w * it.h }?.let { editing = it }
            }
        }) { w ->
            widthPx = w.toFloat()
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                bms.forEachIndexed { i, bm -> SheetPage(i + 1, bm, layout, eng, mode, tick, suspects, held, w) }
            }
        }
    }
    editing?.let { b ->
        BoxEditor(b, eng, oc, order, onSet, onSetAsset, onInfo, onEditAsset, onMove = { editing = it }) { editing = null }
    }
}

@Composable
private fun Banner(text: String) {
    Text(text, fontSize = 12.sp, lineHeight = 16.sp, modifier = Modifier.fillMaxWidth().background(Color(0x33FFB300)).padding(horizontal = 12.dp, vertical = 6.dp))
}

/** Lines shown in this check that have no box on paper (manufacturer add-ons, a 3rd circuit...). */
@Composable
private fun SheetNotOnPaper(layout: SheetLayout, eng: CheckEngine, mode: String) {
    val t = eng.template
    val onPaper = remember(layout) { layout.boxes.filter { it.isField }.groupBy { it.key }.mapValues { (_, v) -> v.mapNotNull { it.inst }.maxOrNull() ?: 0 } }
    var missing = 0
    for (s in t.sections) {
        val insts: List<Int?> = s.repeatGroup?.let { eng.instances(it) } ?: listOf(null)
        for (inst in insts) for (fid in s.fields) {
            val f = t.fieldById[fid] ?: continue
            if (!eng.fieldVisible(f, s, mode, inst)) continue
            val max = onPaper[fid]
            if (max == null || (inst != null && max in 1 until inst)) missing++
        }
    }
    if (missing > 0) Banner("$missing line${if (missing == 1) "" else "s"} in this check ${if (missing == 1) "is" else "are"} not on the paper sheet (manufacturer add-ons or extra units). Use the list view for ${if (missing == 1) "it" else "them"}.")
}

/** Pinch to zoom, drag to pan, double-tap to zoom in/out; single taps are reported in content pixels. */
@Composable
private fun ZoomPan(modifier: Modifier, onTapContent: (Offset) -> Unit, content: @Composable (widthPx: Int) -> Unit) {
    var scale by remember { mutableFloatStateOf(1f) }
    var off by remember { mutableStateOf(Offset.Zero) }
    var view by remember { mutableStateOf(Size.Zero) }
    var contentH by remember { mutableFloatStateOf(0f) }
    fun clamp(o: Offset, s: Float): Offset {
        val maxX = (view.width * s - view.width).coerceAtLeast(0f)
        val maxY = (contentH * s - view.height).coerceAtLeast(0f)
        return Offset(o.x.coerceIn(-maxX, 0f), o.y.coerceIn(-maxY, 0f))
    }
    BoxWithConstraints(modifier.fillMaxWidth().onSizeChanged { view = Size(it.width.toFloat(), it.height.toFloat()) }
        .pointerInput(Unit) {
            detectTransformGestures { centroid, pan, zoom, _ ->
                val ns = (scale * zoom).coerceIn(1f, 5f)
                // keep the point under the fingers still while zooming
                val o = (off - centroid) * (ns / scale) + centroid + pan
                scale = ns; off = clamp(o, ns)
            }
        }
        .pointerInput(Unit) {
            detectTapGestures(
                onDoubleTap = { p ->
                    val ns = if (scale < 1.8f) 2.5f else 1f
                    off = clamp((off - p) * (ns / scale) + p, ns); scale = ns
                },
                onTap = { p -> onTapContent((p - off) / scale) })
        }) {
        val wpx = constraints.maxWidth
        Box(Modifier.graphicsLayer { transformOrigin = TransformOrigin(0f, 0f); scaleX = scale; scaleY = scale; translationX = off.x; translationY = off.y }
            .onSizeChanged { contentH = it.height.toFloat() }) {
            content(wpx)
        }
    }
}

@Composable
private fun SheetPage(page: Int, bm: Bitmap, layout: SheetLayout, eng: CheckEngine, mode: String, tick: Int,
                      suspects: List<fieldapp.engine.Suspect>, held: Set<String>, widthPx: Int) {
    val density = LocalDensity.current
    val wDp = with(density) { widthPx.toDp() }
    val hDp = wDp * (layout.pageH / layout.pageW)
    val boxes = remember(layout, page) { layout.boxes.filter { it.page == page } }
    val t = eng.template
    // per-box state computed once per change
    data class Shown(val b: SheetBox, val text: String, val sev: Severity?, val hidden: Boolean, val suspect: Boolean)
    val shown = remember(tick, page, mode) {
        boxes.map { b ->
            if (!b.isField) Shown(b, boxText(b, eng), null, false, false)
            else {
                val f = t.fieldById[b.key]
                val s = t.sectionOf[b.key]
                val hidden = f == null || s == null || !eng.fieldVisible(f, s, mode, b.inst) || (b.inst != null && s.repeatGroup != null && b.inst > eng.instanceCount(s.repeatGroup!!))
                val k = eng.key(b.key, b.inst)
                val sev = if (f != null && !hidden && k !in held && (f.isNumeric)) eng.evaluate(b.key, b.inst).severity?.takeIf { it != Severity.OK } else null
                val sus = suspects.any { it.fieldId == b.key && it.instance == b.inst } && k in held
                Shown(b, if (f == null) "" else boxText(b, eng), sev, hidden, sus)
            }
        }
    }
    Box(Modifier.width(wDp).height(hDp)) {
        Image(bm.asImageBitmap(), contentDescription = "Sheet page $page", modifier = Modifier.fillMaxSize())
        Canvas(Modifier.fillMaxSize()) {
            val k = size.width / layout.pageW
            val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = android.graphics.Color.rgb(13, 71, 161); typeface = Typeface.DEFAULT_BOLD }
            for (s in shown) {
                val b = s.b
                val l = b.x * k; val top = (layout.pageH - b.y - b.h) * k
                val w = b.w * k; val h = b.h * k
                if (s.hidden) drawRect(Color(0x55BDBDBD), Offset(l, top), Size(w, h))
                s.sev?.let { drawRect(severityColor(it), Offset(l, top), Size(w, h), style = Stroke(width = 2.5f)) }
                if (s.suspect) drawRect(Color(0xFFFFB300), Offset(l, top), Size(w, h), style = Stroke(width = 2.5f))
                if (s.text.isNotEmpty()) {
                    val textSize = (minOf(h, 11f * k) * 0.78f).coerceAtLeast(6f)
                    paint.textSize = textSize
                    var txt = s.text
                    while (txt.length > 1 && paint.measureText(txt) > w - 4) txt = txt.dropLast(2) + "…"
                    val tx = if (b.kind == "num" || b.kind == "date") l + w - 2 - paint.measureText(txt) else l + 2
                    drawContext.canvas.nativeCanvas.drawText(txt, tx, top + h - h * 0.22f, paint)
                }
            }
        }
    }
}

/** Popup editor for one box, with ‹ › to move through the sheet's boxes. */
@Composable
private fun BoxEditor(b: SheetBox, eng: CheckEngine, oc: OpenCheck, order: List<SheetBox>, onSet: (String, Int?, Any?) -> Unit,
                      onSetAsset: (String, Any?) -> Unit, onInfo: (Field, Int?) -> Unit, onEditAsset: () -> Unit,
                      onMove: (SheetBox) -> Unit, onDismiss: () -> Unit) {
    val t = eng.template
    val idx = order.indexOf(b)
    var draft by remember(b) { mutableStateOf<Any?>(null) }
    var changed by remember(b) { mutableStateOf(false) }
    // nameplate edits are written once, when leaving the box, so typing doesn't make a revision per keystroke
    fun commit() { if (!b.isField && changed) { onSetAsset(b.key, draft); changed = false } }
    val close = { commit(); onDismiss() }
    val move = { nb: SheetBox -> commit(); onMove(nb) }
    AlertDialog(onDismissRequest = close,
        title = {
            val label = if (b.isField) t.fieldById[b.key]?.label ?: b.key else t.assetFieldByKey[b.key]?.label ?: b.key
            val inst = b.inst?.let { i -> if (b.isField) t.sectionOf[b.key]?.repeat?.label?.let { "$it $i" } ?: "#$i" else "unit $i" }
            Text(listOfNotNull(label, inst).joinToString(" · "), fontSize = 16.sp)
        },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                if (b.isField) {
                    val f = t.fieldById[b.key]
                    if (f == null) Text("This line isn't in this check's version of the sheet.")
                    else FieldEditor(f, b.inst, eng, oc.entity.id, onSet)
                } else {
                    val a = t.assetFieldByKey[b.key]
                    if (a == null || b.inst != null) {
                        Text("Per-unit nameplate values are edited in the asset screen.", fontSize = 13.sp)
                        TextButton(onClick = { close(); onEditAsset() }) { Text("Edit asset") }
                    } else {
                        Text("Nameplate value: changing it updates the asset (a new revision), as in the asset screen.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        val cur = eng.assetValue(a.key, null)
                        when {
                            a.choices.isNotEmpty() -> DropdownChoice(a.choices.map { it.value to it.label }, (if (changed) draft else cur)?.toString(), 240.dp) { draft = it; changed = true }
                            a.type == "number" || a.type == "integer" -> DenseNumber(CheckEngine.numberOf(if (changed) draft else cur), a.unit, true, { draft = it; changed = true }, width = 200.dp)
                            else -> SheetText(cur?.toString() ?: "", false) { draft = it.ifBlank { null }; changed = true }
                        }
                    }
                }
            }
        },
        confirmButton = {
            Row(verticalAlignment = Alignment.CenterVertically) {
                TextButton(onClick = { order.getOrNull(idx - 1)?.let(move) }, enabled = idx > 0) { Text("‹ Prev", fontSize = 15.sp) }
                TextButton(onClick = { order.getOrNull(idx + 1)?.let(move) }, enabled = idx in 0 until order.lastIndex) { Text("Next ›", fontSize = 15.sp) }
                Spacer(Modifier.width(8.dp))
                TextButton(onClick = close) { Text("Done") }
            }
        },
        dismissButton = {
            if (b.isField) t.fieldById[b.key]?.let { f -> TextButton(onClick = { onInfo(f, b.inst) }) { Text("ⓘ") } }
        })
}

@Composable
private fun FieldEditor(f: Field, inst: Int?, eng: CheckEngine, checkId: String, onSet: (String, Int?, Any?) -> Unit) {
    var v by remember(f.id, inst) { mutableStateOf(eng.get(f.id, inst)) }
    fun set(x: Any?) { v = x; onSet(f.id, inst, x) }
    f.safety?.let { SafetyStrip(it); Spacer(Modifier.height(6.dp)) }
    when (f.type) {
        "computed" -> {
            Text(if (CheckEngine.isEmptyValue(v)) "—" else displayValue(f, v) + (f.unit?.let { " $it" } ?: ""), fontSize = 20.sp, fontWeight = FontWeight.Bold)
            Text("Calculated from other readings.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        "number", "integer" -> {
            val focus = remember { androidx.compose.ui.focus.FocusRequester() }
            Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterEnd) {
                Box(Modifier.focusRequester(focus)) { DenseNumber(CheckEngine.numberOf(v), f.unit, f.negativeOk(), { set(it) }, width = 200.dp) }
            }
            if (f.negativeOk()) TextButton(onClick = { CheckEngine.numberOf(v)?.let { set(-it) } }) { Text("± change sign") }
            LaunchedEffect(f.id, inst) { runCatching { focus.requestFocus() } }
        }
        "choice" -> Column { f.choices.forEach { c ->
            Row(Modifier.fillMaxWidth().clickable { set(if (v?.toString() == c.value) null else c.value) }.padding(vertical = 10.dp), verticalAlignment = Alignment.CenterVertically) {
                Text(if (v?.toString() == c.value) "◉ " else "○ ", fontSize = 16.sp); Text(c.label, fontSize = 15.sp)
            }
        } }
        "multichoice" -> {
            @Suppress("UNCHECKED_CAST") val sel = (v as? List<*>)?.map { it.toString() } ?: emptyList()
            MultiChoice(f.choices.map { it.value to it.label }, sel) { set(it.ifEmpty { null }) }
        }
        "passfail" -> {
            PassFail(v?.toString()) { set(it) }
            if (v?.toString() == "fail" && f.failNote) {
                val k = eng.noteKey(f.id, inst)
                var note by remember(k) { mutableStateOf(eng.entered[k]?.toString() ?: "") }
                SheetText(note, false, f.failNoteHint ?: "What failed? (optional)") { note = it; if (it.isBlank()) eng.entered.remove(k) else eng.entered[k] = it; onSet(f.id, inst, v) }
            }
        }
        "boolean" -> Row(verticalAlignment = Alignment.CenterVertically) { Switch(v == true, { set(if (it) true else null) }); Text(if (v == true) "  Yes" else "  No") }
        "photo" -> PhotoStrip("check", checkId, fieldId = f.id, caption = f.label)
        "longtext" -> SheetText(v?.toString() ?: "", true) { set(it.ifBlank { null }) }
        else -> SheetText(v?.toString() ?: "", false) { set(it.ifBlank { null }) }
    }
}

@Composable
private fun SheetText(value: String, multi: Boolean, hint: String = "", onChange: (String) -> Unit) {
    var text by remember { mutableStateOf(value) }
    androidx.compose.material3.OutlinedTextField(text, { text = it; onChange(it) }, singleLine = !multi, minLines = if (multi) 3 else 1,
        placeholder = { if (hint.isNotEmpty()) Text(hint) }, modifier = Modifier.fillMaxWidth(),
        keyboardOptions = androidx.compose.foundation.text.KeyboardOptions(keyboardType = KeyboardType.Text))
}

// ------------------------------------------------------------------ export (phase 4)
object SheetExport {
    /** The sheet with this check's values written in, as a PDF in cache/exports. Background pages are rendered at 200 dpi. */
    fun filledPdf(ctx: Context, oc: OpenCheck, mode: String): File? {
        val eng = oc.engine
        val layout = Sheets.layout(ctx, eng.template.id) ?: return null
        val src = Sheets.pdfFile(ctx, eng.template.id) ?: return null
        val scale = 200f / 72f
        val bms = Sheets.renderPages(src, scale)
        val doc = PdfDocument()
        val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = android.graphics.Color.rgb(13, 71, 161); typeface = Typeface.DEFAULT_BOLD }
        try {
            bms.forEachIndexed { i, bm ->
                val info = PdfDocument.PageInfo.Builder(layout.pageW.toInt(), layout.pageH.toInt(), i + 1).create()
                val page = doc.startPage(info)
                val c = page.canvas
                c.drawBitmap(bm, null, android.graphics.RectF(0f, 0f, layout.pageW, layout.pageH), null)
                for (b in layout.boxes.filter { it.page == i + 1 }) {
                    if (b.isField) {
                        val f = eng.template.fieldById[b.key] ?: continue
                        val s = eng.template.sectionOf[b.key] ?: continue
                        if (!eng.fieldVisible(f, s, mode, b.inst)) continue
                    }
                    var txt = boxText(b, eng)
                    if (b.isField) eng.template.fieldById[b.key]?.let { f -> if (f.type == "passfail" && eng.get(f.id, b.inst)?.toString() == "fail") eng.failNote(f.id, b.inst)?.let { txt = "FAIL: $it" } }
                    if (txt.isEmpty()) continue
                    paint.textSize = (minOf(b.h, 11f) * 0.78f).coerceAtLeast(5f)
                    while (txt.length > 1 && paint.measureText(txt) > b.w - 2) txt = txt.dropLast(2) + "…"
                    val top = layout.pageH - b.y - b.h
                    val tx = if (b.kind == "num" || b.kind == "date") b.x + b.w - 1 - paint.measureText(txt) else b.x + 1
                    c.drawText(txt, tx, top + b.h - b.h * 0.22f, paint)
                }
                doc.finishPage(page)
                bm.recycle()
            }
            val dir = File(ctx.cacheDir, "exports").apply { mkdirs() }
            val tag = (oc.assetMap["tag"]?.toString()?.takeIf { it.isNotBlank() } ?: "check").replace(Regex("[^A-Za-z0-9._-]"), "_")
            val out = File(dir, "$tag-${fmtDay(oc.entity.startedAt)}-sheet.pdf")
            FileOutputStream(out).use { doc.writeTo(it) }
            return out
        } finally { doc.close() }
    }

    fun share(ctx: Context, f: File) {
        val uri = FileProvider.getUriForFile(ctx, ctx.packageName + ".files", f)
        val i = Intent(Intent.ACTION_SEND).apply { type = "application/pdf"; putExtra(Intent.EXTRA_STREAM, uri); addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION) }
        ctx.startActivity(Intent.createChooser(i, "Share filled sheet"))
    }

    fun print(ctx: Context, f: File) {
        val pm = ctx.getSystemService(Context.PRINT_SERVICE) as PrintManager
        pm.print(f.nameWithoutExtension, object : PrintDocumentAdapter() {
            override fun onLayout(old: PrintAttributes?, new: PrintAttributes?, cancel: CancellationSignal?, cb: LayoutResultCallback, extras: Bundle?) {
                if (cancel?.isCanceled == true) { cb.onLayoutCancelled(); return }
                cb.onLayoutFinished(PrintDocumentInfo.Builder(f.name).setContentType(PrintDocumentInfo.CONTENT_TYPE_DOCUMENT).build(), true)
            }
            override fun onWrite(pages: Array<out PageRange>?, dest: ParcelFileDescriptor, cancel: CancellationSignal?, cb: WriteResultCallback) {
                try {
                    f.inputStream().use { i -> FileOutputStream(dest.fileDescriptor).use { i.copyTo(it) } }
                    cb.onWriteFinished(arrayOf(PageRange.ALL_PAGES))
                } catch (e: Exception) { cb.onWriteFailed(e.message) }
            }
        }, PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.NA_LETTER.asLandscape()).build())
    }
}
