package fieldapp.app.ui

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.print.PrintAttributes
import android.print.PrintManager
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.FilterChip
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.app.data.OpenCheck
import fieldapp.engine.ReportBuilder
import fieldapp.engine.ReportHeader
import fieldapp.engine.ReportToggles

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun ReportScreen(checkId: String, onBack: () -> Unit) {
    val r = repo()
    val ctx = LocalContext.current
    var oc by remember { mutableStateOf<OpenCheck?>(null) }
    var header by remember { mutableStateOf<ReportHeader?>(null) }
    var tg by remember { mutableStateOf(r.settings.toggles) }
    LaunchedEffect(checkId) {
        val o = r.openCheck(checkId) ?: return@LaunchedEffect
        val a = r.dao.assetNow(o.entity.assetId)
        val s = a?.let { r.dao.siteNow(it.siteId) }
        header = ReportHeader(r.settings.techName, fmtDate(o.entity.startedAt), modeTitle(o.entity.mode), s?.name, s?.address,
            a?.tag, o.base.title, a?.make, a?.model, a?.serial, a?.refrigerant?.takeIf { o.engine.template.assetFields.any { f -> f.key == "refrigerant" } }, o.entity.elevationFt)
        oc = o
    }
    val o = oc; val h = header
    val text = if (o != null && h != null) ReportBuilder.build(o.engine, h, tg) else ""
    fun upd(n: ReportToggles) { tg = n; r.settings.toggles = n }
    Scaffold(topBar = { BackBar("Report", onBack) }) { pad ->
        Column(Modifier.padding(pad).padding(12.dp).fillMaxSize().verticalScroll(rememberScrollState())) {
            FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                FilterChip(tg.nameDate, { upd(tg.copy(nameDate = !tg.nameDate)) }, { Text("Name/date") })
                FilterChip(tg.site, { upd(tg.copy(site = !tg.site)) }, { Text("Site") })
                FilterChip(tg.asset, { upd(tg.copy(asset = !tg.asset)) }, { Text("Asset") })
                FilterChip(tg.readings, { upd(tg.copy(readings = !tg.readings)) }, { Text("Readings") })
                FilterChip(tg.steps, { upd(tg.copy(steps = !tg.steps)) }, { Text("Steps") })
                FilterChip(tg.flags, { upd(tg.copy(flags = !tg.flags)) }, { Text("Flags") })
                FilterChip(tg.fault, { upd(tg.copy(fault = !tg.fault)) }, { Text("Most likely fault") })
                FilterChip(tg.causes, { upd(tg.copy(causes = !tg.causes)) }, { Text("Possible causes") })
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(vertical = 8.dp)) {
                Button(onClick = { copy(ctx, text) }, modifier = Modifier.weight(1f)) { Text("Copy") }
                OutlinedButton(onClick = { share(ctx, text) }, modifier = Modifier.weight(1f)) { Text("Share") }
                OutlinedButton(onClick = { printReport(ctx, h?.assetTag ?: "report", text) }, modifier = Modifier.weight(1f)) { Text("Print / PDF") }
            }
            Card(Modifier.fillMaxWidth()) {
                SelectionContainer { Text(text, fontFamily = FontFamily.Monospace, fontSize = 13.sp, modifier = Modifier.padding(10.dp)) }
            }
        }
    }
}

fun copy(ctx: Context, text: String) {
    (ctx.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Report", text))
    Toast.makeText(ctx, "Report copied", Toast.LENGTH_SHORT).show()
}

fun share(ctx: Context, text: String) {
    val i = Intent(Intent.ACTION_SEND).apply { type = "text/plain"; putExtra(Intent.EXTRA_TEXT, text) }
    ctx.startActivity(Intent.createChooser(i, "Share report"))
}

private var printHolder: WebView? = null

private fun esc(s: String) = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

/** Renders the same report lines as a simple printable page; the system dialog offers "Save as PDF". */
fun printReport(ctx: Context, name: String, text: String) {
    val lines = text.lines()
    val body = StringBuilder()
    var inList = false
    for (l in lines) {
        when {
            l.startsWith("- ") -> { if (!inList) { body.append("<ul>"); inList = true }; body.append("<li>").append(esc(l.removePrefix("- "))).append("</li>") }
            else -> {
                if (inList) { body.append("</ul>"); inList = false }
                when {
                    l.isBlank() -> {}
                    l in setOf("Readings", "Steps", "Flags") || l.startsWith("Readings (") || l.startsWith("Possible causes") -> body.append("<h3>").append(esc(l)).append("</h3>")
                    else -> body.append("<p>").append(esc(l)).append("</p>")
                }
            }
        }
    }
    if (inList) body.append("</ul>")
    val html = """<html><head><meta charset="utf-8"><style>
        body{font-family:sans-serif;font-size:11pt;margin:24px;color:#111} h3{font-size:12pt;margin:14px 0 4px;border-bottom:1px solid #999}
        p{margin:2px 0} ul{margin:2px 0 2px 18px;padding:0} li{margin:1px 0}</style></head><body>$body</body></html>"""
    val wv = WebView(ctx)
    printHolder = wv // keep a reference until printing starts
    wv.webViewClient = object : WebViewClient() {
        override fun onPageFinished(view: WebView, url: String?) {
            val pm = ctx.getSystemService(Context.PRINT_SERVICE) as PrintManager
            pm.print("Report $name", view.createPrintDocumentAdapter("Report $name"), PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.NA_LETTER).build())
        }
    }
    wv.loadDataWithBaseURL(null, html, "text/html", "utf-8", null)
}
