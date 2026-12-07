package fieldapp.app.ui

import kotlinx.coroutines.withContext
import kotlinx.coroutines.Dispatchers
import androidx.compose.material.icons.filled.Article
import androidx.compose.material.icons.filled.ViewList
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Tab
import androidx.compose.material3.ScrollableTabRow
import androidx.compose.foundation.layout.Box
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.SnackbarHost
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.background
import fieldapp.engine.Suspect
import fieldapp.engine.Plausibility
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.clickable
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Description
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Remove
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilterChip
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.app.data.CheckEntity
import fieldapp.app.data.OpenCheck
import fieldapp.app.data.now
import fieldapp.engine.CheckEngine
import fieldapp.engine.Field
import fieldapp.engine.ItemScope
import fieldapp.engine.Section
import fieldapp.engine.Severity
import fieldapp.engine.Template
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.serialization.json.JsonPrimitive

private val SAT_FNS = setOf("sat_temp", "superheat", "subcooling")
private fun t(eng: CheckEngine) = eng.template

/** "Indoor unit · Gas furnace · Carrier 59SC5A060 · s/n X" from the unit's keys. */
fun unitHeaderText(t: Template, role: String, asset: Map<String, Any?>): String {
    val c = t.componentByRole[role] ?: return role
    fun v(k: String) = asset["$role.$k"]?.let { if (it is List<*>) it.filterNotNull().joinToString(", ") else it.toString() }?.takeIf { it.isNotBlank() }
    return listOfNotNull(c.label, v("tag"), v("type")?.let { fieldapp.engine.Components.typeLabel(t, role, it) },
        listOfNotNull(v("make"), v("model")).joinToString(" ").ifBlank { null }, v("serial")?.let { "s/n $it" }).joinToString(" · ")
}

/** Asset summary at the top of a check, with Edit, and a note when the asset changed since the check was done (review C2, H9). */
@Composable
private fun AssetCard(oc: OpenCheck, collapsed: MutableList<String>, onEdit: () -> Unit, onUseCurrent: () -> Unit) {
    val m = oc.assetMap
    val t = oc.engine.template
    val open = "asset_card_open" in collapsed
    CollapsibleHeader("Asset", open, { if (open) collapsed.remove("asset_card_open") else collapsed.add("asset_card_open") }) {
        TextButton(onClick = onEdit) { Text("Edit asset", fontSize = 12.sp) }
    }
    if (!open) {
        Column(Modifier.fillMaxWidth().padding(start = 40.dp, end = 12.dp, bottom = 8.dp)) {
            val lines = if (t.components.isEmpty()) listOf(listOfNotNull(m["make"], m["model"]).joinToString(" ") + (m["serial"]?.let { " · s/n $it" } ?: ""))
                else t.components.map { unitHeaderText(t, it.role, m) }
            (lines + listOfNotNull(listOfNotNull(m["refrigerant"]?.toString(), oc.asset.location.takeIf { it.isNotBlank() }).joinToString(" · ").ifBlank { null }))
                .filter { it.isNotBlank() }.forEach { Text(it, fontSize = 13.sp, lineHeight = 20.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, color = MaterialTheme.colorScheme.onSurfaceVariant) }
            if (oc.entity.assetRevision != oc.asset.currentRevision) {
                Text("This check uses the asset as it was at revision ${oc.entity.assetRevision}; the asset is now revision ${oc.asset.currentRevision}.",
                    fontSize = 12.sp, color = MaterialTheme.colorScheme.secondary)
                TextButton(onClick = onUseCurrent) { Text("Use the current nameplate for this check", fontSize = 12.sp) }
            }
        }
        return
    }
    Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp)) {
        fun s(k: String) = m[k]?.let { fieldapp.app.data.ReportValue.plain(it) }
        LabelValue("Tag", s("tag"))
        if (t.components.isEmpty()) {
            LabelValue("Make / model", listOfNotNull(s("make"), s("model")).joinToString(" ").ifBlank { null })
            LabelValue("Serial", s("serial"))
        } else t.components.forEach { c -> Text(unitHeaderText(t, c.role, m), fontSize = 13.sp) }
        LabelValue("Refrigerant", s("refrigerant"))
        LabelValue("Location", oc.asset.location)
        if (oc.entity.assetRevision != oc.asset.currentRevision) {
            Text("This check uses the asset as it was at revision ${oc.entity.assetRevision}; the asset is now revision ${oc.asset.currentRevision}.",
                fontSize = 12.sp, color = MaterialTheme.colorScheme.secondary)
            TextButton(onClick = onUseCurrent) { Text("Use the current nameplate for this check", fontSize = 12.sp) }
        }
    }
}

@Composable
fun CheckScreen(checkId: String, onBack: () -> Unit, onReport: () -> Unit, onPh: () -> Unit, onPsych: () -> Unit,
                onEditAsset: (siteId: String, assetId: String) -> Unit) {
    val r = repo()
    val ctx = androidx.compose.ui.platform.LocalContext.current
    val scope = rememberCoroutineScope()
    var open by remember { mutableStateOf<OpenCheck?>(null) }
    var entity by remember { mutableStateOf<CheckEntity?>(null) }
    var tick by remember { mutableIntStateOf(0) }
    var overrides by remember { mutableStateOf(setOf<String>()) }
    var saveJob by remember { mutableStateOf<Job?>(null) }
    var menu by remember { mutableStateOf(false) }
    var info by remember { mutableStateOf<Pair<Field, Int?>?>(null) }
    var descShown by remember { mutableStateOf<Pair<String, String>?>(null) }
    var sheetView by remember { mutableStateOf(r.settings.sheetView) }
    var exporting by remember { mutableStateOf(false) }
    var showFaults by remember { mutableStateOf(false) }
    var showOverlays by remember { mutableStateOf(false) }
    var confirmComplete by remember { mutableStateOf(false) }
    var hiddenNote by rememberSaveable { mutableStateOf(true) }
    var reload by remember { mutableIntStateOf(0) }
    var editingAsset by rememberSaveable { mutableStateOf(false) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { if (editingAsset) { editingAsset = false; reload++ } }
    val collapsed = rememberCollapsed(checkId)
    val tabs = rememberCollapsed("tabs_$checkId")

    LaunchedEffect(checkId, reload) {
        val o = r.openCheck(checkId)
        open = o; entity = o?.entity
        overrides = o?.entity?.overridesJson?.let { fieldapp.app.data.Values.decodeList(it).toSet() } ?: emptySet()
        tick++
    }
    val oc = open ?: run { Scaffold(topBar = { BackBar("Loading...", onBack) }) { Text("", Modifier.padding(it)) }; return }
    val eng = oc.engine
    val t = eng.template
    val e = entity!!
    val mode = e.mode

    fun persist() {
        saveJob?.cancel()
        saveJob = scope.launch { delay(500); r.saveCheck(e, eng, overrides) }
    }
    /** Save now on a scope that outlives the screen (back gesture, app to background: review H4). */
    fun flush() { saveJob?.cancel(); val ov = overrides; r.appScope.launch { r.saveCheck(e, eng, ov) } }
    BackHandler { flush(); onBack() }
    LifecycleEventEffect(Lifecycle.Event.ON_STOP) { flush() }
    fun set(fid: String, inst: Int?, v: Any?) {
        eng.setEntered(fid, inst, v)
        if (t.fieldById[fid]?.autoFrom != null) {
            val k = eng.key(fid, inst)
            overrides = if (v == null) overrides - k else overrides + k
        }
        tick++; persist()
    }
    fun setMode(m: String) {
        val n = e.copy(mode = m); entity = n
        scope.launch { r.dao.updateCheckMode(n.id, m) }
    }

    @Suppress("UNUSED_VARIABLE") val recomposeOn = tick
    val flags = remember(tick) { eng.flags() }
    val suspects = remember(tick) { eng.suspects() }
    val held = remember(tick) { eng.unconfirmed() }
    val acked = remember(tick) { Plausibility.acknowledged(eng) }
    val counts = flags.groupingBy { it.eval.severity }.eachCount()

    val snack = remember { SnackbarHostState() }
    LaunchedEffect(checkId, hiddenNote) {
        if (hiddenNote) { snack.showSnackbar("Readings are shared across the three modes. Values hidden in this mode are kept and can still go in the report.", actionLabel = "OK"); hiddenNote = false }
    }
    val keyBar = remember { KeyBarState() }
    Scaffold(snackbarHost = { SnackbarHost(snack) }, bottomBar = { Box(Modifier.imePadding()) { KeyboardBar(keyBar) } }, topBar = {
        Column {
            // Title is the unit's tag, so RTU-2's readings don't go into RTU-3's check (review H9).
            BackBar((oc.assetMap["tag"]?.toString()?.takeIf { it.isNotBlank() } ?: "(no tag)"), { flush(); onBack() },
                subtitle = "${t.title.substringBefore(" (").substringBefore(",")} · ${fmtDay(e.startedAt)} · ${fmtNum(e.elevationFt)} ft" +
                    (if (oc.overlays.isNotEmpty()) " · " + oc.overlays.joinToString { it.manufacturer?.make ?: it.id } else "")) {
                // List / Sheet toggle: both show the same values (sheet view)
                IconButton(onClick = { flush(); sheetView = !sheetView; r.settings.sheetView = sheetView }) {
                    Icon(if (sheetView) Icons.Default.ViewList else Icons.Default.Article, if (sheetView) "List view" else "Sheet view")
                }
                IconButton(onClick = { scope.launch { r.saveCheck(e, eng, overrides); onReport() } }) { Icon(Icons.Default.Description, "Report") }
                IconButton(onClick = { menu = true }) { Icon(Icons.Default.MoreVert, "More") }
                DropdownMenu(menu, { menu = false }) {
                    DropdownMenuItem(text = { Text("Fault code lookup") }, onClick = { menu = false; showFaults = true })
                    DropdownMenuItem(text = { Text("Manufacturer add-ons") }, onClick = { menu = false; showOverlays = true })
                    DropdownMenuItem(text = { Text("Plot on P-H chart") }, onClick = { menu = false; scope.launch { r.saveCheck(e, eng, overrides); onPh() } })
                    DropdownMenuItem(text = { Text("Plot on psych chart") }, onClick = { menu = false; scope.launch { r.saveCheck(e, eng, overrides); onPsych() } })
                    DropdownMenuItem(text = { Text("Share filled sheet (PDF)") }, enabled = !exporting, onClick = { menu = false; exporting = true
                        scope.launch { flush(); val f = withContext(Dispatchers.Default) { runCatching { SheetExport.filledPdf(ctx, oc, mode) }.getOrNull() }
                            exporting = false; if (f != null) SheetExport.share(ctx, f) else snack.showSnackbar("No printable sheet for this equipment type.") } })
                    DropdownMenuItem(text = { Text("Print filled sheet") }, enabled = !exporting, onClick = { menu = false; exporting = true
                        scope.launch { flush(); val f = withContext(Dispatchers.Default) { runCatching { SheetExport.filledPdf(ctx, oc, mode) }.getOrNull() }
                            exporting = false; if (f != null) SheetExport.print(ctx, f) else snack.showSnackbar("No printable sheet for this equipment type.") } })
                    DropdownMenuItem(text = { Text("Edit asset") }, onClick = { menu = false; flush(); editingAsset = true; onEditAsset(oc.asset.siteId, oc.asset.id) })
                    DropdownMenuItem(text = { Text(if (e.completedAt == null) "Mark complete" else "Reopen") }, onClick = { menu = false; confirmComplete = true })
                }
            }
            Row(Modifier.fillMaxWidth().padding(horizontal = 8.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                MODE_ORDER.forEach { m -> FilterChip(selected = mode == m, onClick = { setMode(m) }, label = { Text(modeTitle(m), fontSize = 12.sp) }) }
                Spacer(Modifier.weight(1f))
                listOf(Severity.CRITICAL, Severity.ALERT, Severity.WATCH).forEach { s -> counts[s]?.let { n -> SeverityChip(s); Text("$n ", fontSize = 12.sp) } }
            }
        }
    }) { pad ->
        CompositionLocalProvider(LocalKeyBar provides keyBar) {
        if (sheetView) {
            Box(Modifier.padding(pad).fillMaxSize()) {
                SheetView(oc, mode, tick, onSet = { fid, inst, v -> set(fid, inst, v) },
                    onSetAsset = { key, v ->
                        scope.launch {
                            r.updateAssetKeys(e.assetId, mapOf(key to v), "changed on the sheet during check ${fmtDate(e.startedAt)}")?.let { a ->
                                eng.asset[key] = v
                                r.dao.updateCheckRevision(e.id, a.currentRevision); entity = e.copy(assetRevision = a.currentRevision)
                                eng.recompute(); tick++
                            }
                        }
                    },
                    onInfo = { f, i -> info = f to i },
                    onEditAsset = { flush(); editingAsset = true; onEditAsset(oc.asset.siteId, oc.asset.id) },
                    suspects = suspects, held = held)
            }
        } else
        LazyColumn(Modifier.padding(pad).fillMaxSize()) {
            item(key = "asset_card") { AssetCard(oc, collapsed, onEdit = { flush(); editingAsset = true; onEditAsset(oc.asset.siteId, oc.asset.id) },
                onUseCurrent = { scope.launch { flush(); r.useCurrentAsset(e); reload++ } }) }
            val visible = t.sections.filter { mode in it.modes }
            val shownGroups = mutableSetOf<String>()
            var lastUnit: String? = "\u0000"
            var prevGroup: String? = null
            for (s in visible) {
                // Unit header before the first section of each unit (phase 3 C4); collapsing it hides that unit's sections.
                if (t.components.isNotEmpty() && s.component != lastUnit && eng.sectionVisible(s, mode)) {
                    lastUnit = s.component
                    val unitKey = "unit_" + (s.component ?: "system")
                    val label = s.component?.let { role -> unitHeaderText(t, role, oc.assetMap) } ?: "System (both units)"
                    item(key = "u_${unitKey}_${s.id}") {
                        CollapsibleHeader(label, unitKey !in collapsed, { if (unitKey in collapsed) collapsed.remove(unitKey) else collapsed.add(unitKey) },
                            unit = true)
                    }
                }
                if (t.components.isNotEmpty() && ("unit_" + (s.component ?: "system")) in collapsed) { prevGroup = s.repeatGroup; continue }
                val g = s.repeatGroup
                val all: List<Int?> = g?.let { eng.instances(it) } ?: listOf(null)
                // Two or more instances: one tab row per run of the group's sections, showing the selected instance (density spec 6.1).
                val tabbed = g != null && all.size >= 2
                if (tabbed && g != prevGroup) {
                    val label = s.repeat?.label ?: "Unit"
                    item(key = "tabs_${g}_${s.id}") {
                        InstanceTabs(label, all.filterNotNull(), selectedInst(tabs, g!!, all.size), eng.groupRepeat(g!!), flags.filter { t.repeatOf[it.fieldId] == g },
                            onSelect = { n -> tabs.removeAll { it.startsWith("$g=") }; tabs.add("$g=$n") },
                            onAdd = { eng.repeatCounts[g] = all.size + 1; eng.recompute(); tick++; persist() },
                            onRemove = { eng.repeatCounts[g] = all.size - 1; tabs.removeAll { it.startsWith("$g=") }; eng.recompute(); tick++; persist() })
                    }
                }
                prevGroup = g
                val insts: List<Int?> = if (tabbed) listOf(selectedInst(tabs, g!!, all.size)) else all
                for (inst in insts) {
                    val showCtl = g != null && !tabbed && g !in shownGroups
                    if (g != null) shownGroups += g
                    if (!eng.sectionVisible(s, mode, inst)) continue
                    val fields = s.fields.mapNotNull { t.fieldById[it] }.filter { eng.fieldVisible(it, s, mode, inst) }
                    if (fields.isEmpty()) continue
                    val secKey = "s_${s.id}_$inst"
                    val isOpen = secKey !in collapsed
                    item(key = "h_${s.id}_$inst") {
                        val title = s.title
                        val filled = fields.count { !CheckEngine.isEmptyValue(eng.get(it.id, inst)) }
                        val worst = fields.filter { eng.isShown(it.id, inst) }.mapNotNull { eng.evaluate(it.id, inst).severity }.maxByOrNull { it.ordinal }
                        CollapsibleHeader(title, isOpen, { if (isOpen) collapsed.add(secKey) else collapsed.remove(secKey) }, progress = filled.toFloat() / fields.size) {
                            if (worst != null && worst != Severity.OK) SevPill(worst, false)
                            Text(" $filled/${fields.size}" + (if (filled == fields.size) " ✓" else ""), fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            if (showCtl && g != null) {
                                val rep = eng.groupRepeat(g)
                                if (all.size > (rep?.min ?: 1)) IconButton(onClick = { eng.repeatCounts[g] = all.size - 1; eng.recompute(); tick++; persist() }) { Icon(Icons.Default.Remove, "Remove ${s.repeat?.label}") }
                                if (all.size < (rep?.max ?: 8)) IconButton(onClick = { eng.repeatCounts[g] = all.size + 1; eng.recompute(); tick++; persist() }) { Icon(Icons.Default.Add, "Add ${s.repeat?.label}") }
                            }
                        }
                        if (isOpen) s.description?.let { Text(it, fontSize = 12.sp, lineHeight = 16.sp, maxLines = 1, overflow = TextOverflow.Ellipsis,
                            color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.fillMaxWidth().clickable { descShown = s.title to it }.padding(start = 44.dp, end = 12.dp, top = 2.dp, bottom = 2.dp)) }
                    }
                    if (!isOpen) continue
                    if (s.fields.containsAll(listOf("sp_unit_in", "sp_unit_out"))) item(key = "sp_${s.id}_$inst") { StaticPressureStrip(eng, inst, tick) }
                    for (row in groupRows(fields)) when (row) {
                        is RowItem.Group -> item(key = "g_${row.members.first().id}_$inst") {
                            NumberGroupRow(row, eng, inst, tick, onInfo = { info = it to inst }, onSet = { m, v -> set(m.id, inst, v) },
                                held = { m -> eng.key(m.id, inst) in held })
                            // plausibility lines for members and the read-out
                            (row.members + listOfNotNull(row.readout)).forEach { m ->
                                suspects.filter { it.fieldId == m.id && it.instance == inst && it.key !in acked }.forEach { su ->
                                    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 2.dp).background(Color(0x33FFB300), RoundedCornerShape(6.dp)).padding(start = 8.dp),
                                        verticalAlignment = Alignment.CenterVertically) {
                                        Text("Check ${m.shortLabel ?: m.label}? " + su.message, fontSize = 12.sp, lineHeight = 16.sp, modifier = Modifier.weight(1f))
                                        TextButton(onClick = { Plausibility.acknowledge(eng, su); tick++; persist() }) { Text("It's right") }
                                    }
                                }
                            }
                        }
                        is RowItem.Single -> { val f = row.f; item(key = "f_${f.id}_$inst") {
                        FieldRow(f, inst, eng, tick, oc, onSet = { v -> set(f.id, inst, v) }, onInfo = { info = f to inst },
                            suspects = suspects.filter { it.fieldId == f.id && it.instance == inst && it.key !in acked },
                            held = eng.key(f.id, inst) in held,
                            onAck = { su -> Plausibility.acknowledge(eng, su); tick++; persist() },
                            onNote = { txt ->
                                val k = eng.noteKey(f.id, inst)
                                if (txt.isBlank()) eng.entered.remove(k) else eng.entered[k] = txt
                                persist()
                            },
                            onUpdateAsset = { v ->
                                scope.launch {
                                    val key = f.assetLink!!.removePrefix("asset:")
                                    r.updateAssetKeys(e.assetId, mapOf(key to v), "changed during check ${fmtDate(e.startedAt)}")?.let { a ->
                                        eng.asset[key] = v
                                        r.dao.updateCheckRevision(e.id, a.currentRevision); entity = e.copy(assetRevision = a.currentRevision)
                                        eng.recompute(); tick++
                                    }
                                }
                            })
                        } }
                    }
                }
            }
            item(key = "hints") { HintsPanel(eng, tick, mode) }
            item { Spacer(Modifier.height(80.dp)) }
        }
        }
    }

    info?.let { (f, inst) ->
        FieldInfoDialog(f, eng.evaluate(f.id, inst), eng, inst, seaLevelText(f, inst, eng, r.computer()), extra = infoExtras(f, inst, eng, oc)) { info = null }
    }
    descShown?.let { (title, text) ->
        AlertDialog(onDismissRequest = { descShown = null }, title = { Text(title) }, text = { Text(text) },
            confirmButton = { TextButton(onClick = { descShown = null }) { Text("Close") } })
    }
    if (showFaults) FaultLookupDialog(eng) { showFaults = false }
    if (showOverlays) OverlayDialog(oc, onChange = { list ->
        scope.launch {
            r.saveCheck(e, eng, overrides)
            val n = r.setCheckOverlays(e, list); entity = n
            open = r.openCheck(n.id); tick++
        }
    }) { showOverlays = false }
    if (confirmComplete) {
        val missing = eng.missingRequired(mode)
        AlertDialog(onDismissRequest = { confirmComplete = false },
            title = { Text(if (e.completedAt == null) "Mark complete?" else "Reopen check?") },
            text = { Text(if (missing.isEmpty()) "All required fields for ${modeTitle(mode)} are filled." else "Still empty: " + missing.joinToString { (f, i) -> f.label + (i?.let { " ($it)" } ?: "") }) },
            confirmButton = { TextButton(onClick = {
                val done = e.completedAt == null
                val n = e.copy(completedAt = if (done) now() else null); entity = n
                scope.launch { r.saveCheck(n, eng, overrides); r.setCompleted(oc.copy(entity = n), done) }; confirmComplete = false
            }) { Text(if (e.completedAt == null) (if (missing.isEmpty()) "Complete" else "Complete anyway") else "Reopen") } },
            dismissButton = { TextButton(onClick = { confirmComplete = false }) { Text("Cancel") } })
    }
}

/** Sea-level saturation for comparison (sat_temp / superheat / subcooling fields). */
fun seaLevelText(f: Field, inst: Int?, eng: CheckEngine, computer: fieldapp.engine.Computer): String? {
    val c = f.compute ?: return null
    if (c.fn !in SAT_FNS) return null
    val elev = CheckEngine.numberOf(eng.settings["site_elevation_ft"]) ?: return null
    if (elev == 0.0) return null
    val args = c.args.map { a ->
        val s = (a as? JsonPrimitive)?.content
        if (s == "setting:site_elevation_ft") 0.0 else eng.get(a, inst)
    }
    if (args.any { CheckEngine.isEmptyValue(it) }) return null
    val v = computer.call(c.fn, args) ?: return null
    return "Sea-level chart: ${"%.1f".format(v)} ${f.unit ?: ""} (same gauge reading). Site ${fmtNum(elev)} ft is used for the value above."
}

@Composable
private fun FieldRow(f: Field, inst: Int?, eng: CheckEngine, tick: Int, oc: OpenCheck, onSet: (Any?) -> Unit, onInfo: () -> Unit,
                     suspects: List<Suspect>, held: Boolean, onAck: (Suspect) -> Unit,
                     onNote: (String) -> Unit, onUpdateAsset: (Any?) -> Unit) {
    val r = repo()
    val v = eng.get(f.id, inst)
    val ev = remember(tick, f.id, inst) { eng.evaluate(f.id, inst) }
    // A value held by a plausibility warning shows no severity until confirmed (WF3).
    val sev = ev.severity?.takeIf { it != Severity.OK && !held }
    val warn = ev.target?.status == "unverified" || ev.target?.status == "conflicting"
    val pill = when { f.autoFrom == null -> null; eng.isAuto(f.id, inst) -> "auto"; v != null -> "manual"; else -> null }
    val trailing: @Composable () -> Unit = {
        pill?.let { Pill(it) }
        sev?.let { SevPill(it, ev.capped) }
        if (warn) Text(" ⚠", fontSize = 12.sp, color = Color(0xFFEF6C00))
    }
    val trailingW = (if (pill != null) 52.dp else 0.dp) + (if (sev != null) 72.dp else 0.dp) + (if (warn) 16.dp else 0.dp)
    // linked field state (spec 3.12; review WF2)
    val link = f.assetLink?.removePrefix("asset:")
    val fromAsset = link != null && eng.isFromAsset(f.id, inst)
    val av = link?.let { eng.assetValue(it, inst) }
    val typed = eng.entered.containsKey(eng.key(f.id, inst))
    val differs = link != null && typed && when {
        av == null -> true
        CheckEngine.numberOf(av) != null && CheckEngine.numberOf(v) != null -> CheckEngine.numberOf(av) != CheckEngine.numberOf(v)
        else -> av.toString() != v.toString()
    }

    f.safety?.let { SafetyStrip(it) }
    when (f.type) {
        "computed" -> {
            val w = numberWidth(f.unit)
            DenseRow(f.label, w, onInfo, trailing = trailing, trailingWidth = trailingW) {
                Column(horizontalAlignment = Alignment.End) {
                    ComputedBox(if (CheckEngine.isEmptyValue(v)) "—" else displayValue(f, v), f.unit, w, sev)
                    if (f.compute?.fn in SAT_FNS && !CheckEngine.isEmptyValue(v)) {
                        val sl = remember(tick, f.id, inst) { seaLevelValue(f, inst, eng, r.computer()) }
                        if (sl != null) Text("sea level ${"%.1f".format(sl)}", fontSize = 11.sp, lineHeight = 14.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
        }
        "number", "integer" -> DenseRow(f.label, numberWidth(f.unit), onInfo, trailing = trailing, trailingWidth = trailingW) {
            DenseNumber(CheckEngine.numberOf(v), f.unit, f.negativeOk(), { onSet(it) }, severity = sev, linked = fromAsset, differs = differs,
                description = "${f.label}, ${f.unit ?: ""}")
        }
        "choice" -> ChoiceRow(f, v?.toString(), onInfo, trailing, trailingW) { onSet(it) }
        "multichoice" -> {
            @Suppress("UNCHECKED_CAST") val sel = (v as? List<*>)?.map { it.toString() } ?: emptyList()
            DenseRow(f.label, null, onInfo, forceStack = true, trailing = trailing, trailingWidth = trailingW) {
                MultiChoice(f.choices.map { it.value to it.label }, sel) { onSet(it.ifEmpty { null }) }
            }
        }
        "passfail" -> {
            DenseRow(f.label, 156.dp, onInfo, trailing = trailing, trailingWidth = trailingW) { PassFail(v?.toString()) { onSet(it) } }
            // Optional note when Fail is picked (Jake's R6); kept if the value changes back.
            if (v?.toString() == "fail" && f.failNote) {
                val k = eng.noteKey(f.id, inst)
                var note by remember(k) { mutableStateOf(eng.entered[k]?.toString() ?: "") }
                Box(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp)) {
                    androidx.compose.foundation.text.BasicTextField(note, { note = it; onNote(it) }, singleLine = true,
                        textStyle = androidx.compose.ui.text.TextStyle(fontSize = 14.sp, color = MaterialTheme.colorScheme.onSurface),
                        decorationBox = { inner ->
                            Box(Modifier.fillMaxWidth().height(40.dp).border(1.dp, Color(0xFFC62828), RoundedCornerShape(4.dp)).padding(horizontal = 8.dp),
                                contentAlignment = Alignment.CenterStart) {
                                if (note.isEmpty()) Text(f.failNoteHint ?: "What failed? (optional)", fontSize = 14.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                inner()
                            }
                        })
                }
            }
        }
        "boolean" -> DenseRow(f.label, 84.dp, onInfo, trailing = trailing, trailingWidth = trailingW) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(if (v == true) "Yes" else "No", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.width(24.dp))
                Spacer(Modifier.width(8.dp))
                Switch(checked = v == true, onCheckedChange = { onSet(if (it) true else null) })
            }
        }
        "photo" -> {
            DenseRow(f.label, null, onInfo, forceStack = true) { PhotoStrip("check", oc.entity.id, fieldId = f.id, caption = f.label) }
        }
        "longtext" -> DenseRow(f.label, null, onInfo, forceStack = true, trailing = trailing, trailingWidth = trailingW) { TextInput(v?.toString() ?: "", true, onSet, KeyboardType.Text) }
        else -> DenseRow(f.label, 200.dp, onInfo, trailing = trailing, trailingWidth = trailingW) {
            Box(Modifier.width(200.dp)) { TextInput(v?.toString() ?: "", false, onSet, KeyboardType.Text) }
        }
    }
    // Soft "check this value?" line: never blocks, never changes the value; "It's right" stores the confirmation (WF3).
    for (su in suspects) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 2.dp).background(Color(0x33FFB300), RoundedCornerShape(6.dp)).padding(start = 8.dp),
            verticalAlignment = Alignment.CenterVertically) {
            Text("Check this value? " + su.message, fontSize = 12.sp, lineHeight = 16.sp, modifier = Modifier.weight(1f))
            TextButton(onClick = { onAck(su) }) { Text("It's right") }
        }
    }
    if (held && suspects.isEmpty()) BandLine("Not flagged yet: a reading it is built on needs checking.", null)
    if (sev != null) BandLine(ev.bandText ?: ev.target?.text ?: "", sev)
    if (differs && t(eng).repeatOf[f.id] == null)
        TextButton(onClick = { onUpdateAsset(v) }, modifier = Modifier.padding(horizontal = 4.dp)) {
            Text("This check only · Also fix the asset (now ${av?.let { fieldapp.app.data.ReportValue.plain(it) } ?: "empty"})", fontSize = 13.sp, fontWeight = FontWeight.Medium)
        }
    RowDivider()
}

/** Choice per spec 3.5: segments beside the label, segments under it, or a dropdown. */
@Composable
private fun ChoiceRow(f: Field, sel: String?, onInfo: () -> Unit, trailing: @Composable () -> Unit, trailingW: androidx.compose.ui.unit.Dp, onSet: (String?) -> Unit) {
    val opts = f.choices.map { it.value to it.label }
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val content = maxWidth - 24.dp
        // option width estimate at 13 sp: about 7 dp per character (DejaVu-measured in the spec; Roboto is narrower)
        val seg = maxOf(48.dp, (opts.maxOfOrNull { it.second.length } ?: 0).let { (it * 7).dp } + 24.dp)
        when {
            opts.size <= 3 && seg * opts.size <= content - 140.dp ->
                DenseRow(f.label, seg * opts.size, onInfo, trailing = trailing, trailingWidth = trailingW) { Segmented(opts, sel, seg, onSet) }
            opts.size <= 3 && seg <= content / opts.size ->
                DenseRow(f.label, null, onInfo, forceStack = true, trailing = trailing, trailingWidth = trailingW) { Segmented(opts, sel, null, onSet) }
            else -> {
                val w = minOf(content * 0.6f, maxOf(160.dp, ((opts.maxOfOrNull { it.second.length } ?: 0) * 8).dp + 40.dp))
                DenseRow(f.label, w, onInfo, trailing = trailing, trailingWidth = trailingW) { DropdownChoice(opts, sel, w, onSet) }
            }
        }
    }
    if (f.autoFrom != null) Unit
}

private fun selectedInst(tabs: List<String>, g: String, n: Int): Int =
    (tabs.firstOrNull { it.startsWith("$g=") }?.substringAfter('=')?.toIntOrNull() ?: 1).coerceIn(1, n)

/** Tab row for a repeat group (density spec 6.1): one tab per instance with a severity dot, + and remove-last. */
@Composable
private fun InstanceTabs(label: String, insts: List<Int>, selected: Int, rep: fieldapp.engine.Repeat?, flags: List<fieldapp.engine.Flag>,
                         onSelect: (Int) -> Unit, onAdd: () -> Unit, onRemove: () -> Unit) {
    var menu by remember { mutableStateOf(false) }
    Row(Modifier.fillMaxWidth().height(48.dp), verticalAlignment = Alignment.CenterVertically) {
        ScrollableTabRow(selectedTabIndex = (selected - 1).coerceIn(0, insts.lastIndex), edgePadding = 16.dp, modifier = Modifier.weight(1f)) {
            insts.forEach { n ->
                Tab(selected = n == selected, onClick = { onSelect(n) }, text = {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("$label $n", fontSize = 14.sp, fontWeight = FontWeight.Medium, maxLines = 1)
                        flags.filter { it.instance == n }.maxByOrNull { it.eval.severity!!.ordinal }?.let { f ->
                            Box(Modifier.padding(start = 6.dp).size(8.dp).background(severityColor(f.eval.severity), androidx.compose.foundation.shape.CircleShape))
                        }
                    }
                })
            }
        }
        if (insts.size < (rep?.max ?: 8)) IconButton(onClick = onAdd) { Icon(Icons.Default.Add, "Add $label") }
        Box {
            IconButton(onClick = { menu = true }) { Icon(Icons.Default.MoreVert, "More") }
            DropdownMenu(menu, { menu = false }) {
                DropdownMenuItem(text = { Text("Remove $label ${insts.last()}") }, enabled = insts.size > (rep?.min ?: 1), onClick = { menu = false; onRemove() })
            }
        }
    }
}

/** Lines moved off the row into the info sheet (spec 3.3, 3.11, 3.12). */
private fun infoExtras(f: Field, inst: Int?, eng: CheckEngine, oc: OpenCheck): List<String> = buildList {
    val v = eng.get(f.id, inst)
    if (f.type == "computed" && CheckEngine.isEmptyValue(v)) add("Calculated when its inputs are filled.")
    if (f.autoFrom != null) add(if (eng.isAuto(f.id, inst)) "Filled from readings (tap to override)" else if (v != null) "Set by you (tap the selected option again to clear and go back to auto)" else "Fills from readings when they have a target")
    if (f.assetLink != null && eng.isFromAsset(f.id, inst)) add("From the asset nameplate (r${oc.entity.assetRevision}). Type a value to use a different one in this check.")
}

private fun seaLevelValue(f: Field, inst: Int?, eng: CheckEngine, computer: fieldapp.engine.Computer): Double? {
    val c = f.compute ?: return null
    val args = c.args.map { a -> if ((a as? JsonPrimitive)?.content == "setting:site_elevation_ft") 0.0 else eng.get(a, inst) }
    if (args.any { CheckEngine.isEmptyValue(it) }) return null
    return computer.call(c.fn, args)
}

@Composable
private fun TextInput(value: String, multi: Boolean, onSet: (Any?) -> Unit, kb: KeyboardType) {
    var text by remember(value.isEmpty()) { mutableStateOf(value) }
    // compact box (spec 3.8, 3.9): 40 dp single line, long text grows from 64 dp
    androidx.compose.foundation.text.BasicTextField(text, { text = it; onSet(it.ifBlank { null }) }, singleLine = !multi, minLines = if (multi) 2 else 1,
        textStyle = androidx.compose.ui.text.TextStyle(fontSize = 14.sp, lineHeight = 20.sp, color = MaterialTheme.colorScheme.onSurface),
        cursorBrush = androidx.compose.ui.graphics.SolidColor(MaterialTheme.colorScheme.primary),
        keyboardOptions = KeyboardOptions(keyboardType = kb), modifier = Modifier.fillMaxWidth(),
        decorationBox = { inner ->
            Box(Modifier.fillMaxWidth().heightIn(min = if (multi) 64.dp else 40.dp).border(1.dp, D.outline, RoundedCornerShape(4.dp)).padding(8.dp),
                contentAlignment = if (multi) Alignment.TopStart else Alignment.CenterStart) { inner() }
        })
}

@Composable
private fun HintsPanel(eng: CheckEngine, tick: Int, mode: String) {
    val rules = remember(tick) { eng.matchedRules() }
    val causes = remember(tick) { eng.rankedCauses(rules) }
    var refShown by remember { mutableStateOf<String?>(null) }
    val t = eng.template
    Column(Modifier.fillMaxWidth().padding(top = 12.dp)) {
        SectionHeader("What to check next")
        if (rules.isEmpty()) Text("No rule matched. Rules only cover out-of-range readings so far, not failed pass/fail items or the complaint: a clear panel is not an all-clear.",
            fontSize = 13.sp, modifier = Modifier.padding(12.dp), color = MaterialTheme.colorScheme.onSurfaceVariant)
        rules.forEach { m ->
            Card(Modifier.fillMaxWidth().padding(8.dp)) {
                Column(Modifier.padding(10.dp)) {
                    val instLabel = m.instance?.let { i ->
                        val g = t.sections.firstOrNull { s -> s.repeatGroup != null && m.rule.whenCond.toString().let { w -> s.fields.any { w.contains("\"$it\"") } } }
                        "${g?.repeat?.label ?: "Unit"} $i: "
                    } ?: ""
                    Row(verticalAlignment = Alignment.CenterVertically) { Text(instLabel + m.rule.title, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f)); StatusWord(m.rule.status) }
                    m.rule.suggestChecks.forEachIndexed { i, s -> Text("${i + 1}. $s", fontSize = 13.sp) }
                    m.rule.notes?.let { Text(it, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                    if (m.rule.refs.isNotEmpty()) Row { m.rule.refs.forEach { id -> Text(id + "  ", fontSize = 12.sp, color = MaterialTheme.colorScheme.primary, modifier = Modifier.clickable { refShown = id }) } }
                }
            }
        }
        if (causes.isNotEmpty()) {
            Text("Possible causes from readings (not a diagnosis; verify each)", fontWeight = FontWeight.Bold, modifier = Modifier.padding(start = 12.dp, top = 8.dp))
            causes.take(8).forEachIndexed { i, (c, _) -> Text("${i + 1}. $c", fontSize = 13.sp, modifier = Modifier.padding(start = 16.dp)) }
        }
        // Pattern tables (Emerson 2018ECT-3 style), per instance where the trend fields repeat.
        t.patternTables.forEach { pt ->
            val g = pt.columns.firstNotNullOfOrNull { t.repeatOf[it.field] }
            val insts: List<Int?> = g?.let { eng.instances(it) } ?: listOf(null)
            insts.forEach { inst ->
                if (!eng.patternApplies(pt, inst)) return@forEach
                val top = eng.patternScores(pt, inst ?: 1).filter { it.compared > 0 }.take(3)
                if (top.isEmpty()) return@forEach
                Card(Modifier.fillMaxWidth().padding(8.dp), colors = CardDefaults.cardColors()) {
                    Column(Modifier.padding(10.dp)) {
                        Text(pt.title + (inst?.let { " · ${t.sections.firstOrNull { s -> s.repeatGroup == g }?.repeat?.label ?: ""} $it" } ?: ""), fontWeight = FontWeight.Bold, fontSize = 14.sp)
                        top.forEach { ps ->
                            Row { Text("${ps.row.label}: ${ps.hits} of ${ps.compared} match", fontSize = 13.sp, modifier = Modifier.weight(1f)); StatusWord(ps.row.status) }
                            ps.row.notes?.let { Text(it, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                        }
                    }
                }
            }
        }
        val missing = remember(tick, mode) { eng.missingRequired(mode) }
        if (missing.isNotEmpty()) Text("Required for ${modeTitle(mode)}, still empty: " + missing.joinToString { it.first.label }, fontSize = 12.sp,
            color = MaterialTheme.colorScheme.secondary, modifier = Modifier.padding(12.dp))

        val issues = eng.applicableKnownIssues()
        val notes = eng.applicableManufacturerNotes()
        if (issues.isNotEmpty() || notes.isNotEmpty()) SectionHeader("Known issues and manufacturer notes")
        issues.forEach { k ->
            val sc = when (eng.knownIssueStatus(k)) { CheckEngine.SHOW -> ItemScope.IN; CheckEngine.NOT_ENTERED -> ItemScope.MODEL_NOT_ENTERED; else -> ItemScope.OUT }
            if (sc == ItemScope.OUT) return@forEach
            Column(Modifier.padding(horizontal = 12.dp, vertical = 6.dp)) {
                Row { Text(k.title, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f)); StatusWord(k.status) }
                Text(k.text, fontSize = 13.sp)
                k.checks.forEach { Text("• $it", fontSize = 12.sp) }
                if (sc == ItemScope.MODEL_NOT_ENTERED) Text("Make or model not entered: may not apply to this unit.", fontSize = 11.sp, color = MaterialTheme.colorScheme.secondary)
                if (k.refs.isNotEmpty()) Row { k.refs.forEach { id -> Text(id + "  ", fontSize = 12.sp, color = MaterialTheme.colorScheme.primary, modifier = Modifier.clickable { refShown = id }) } }
            }
        }
        notes.forEach { n ->
            val sc = when (eng.manufacturerNoteStatus(n)) { CheckEngine.SHOW -> ItemScope.IN; CheckEngine.NOT_ENTERED -> ItemScope.MODEL_NOT_ENTERED; else -> ItemScope.OUT }
            if (sc == ItemScope.OUT) return@forEach
            Column(Modifier.padding(horizontal = 12.dp, vertical = 6.dp)) {
                Row { Text(n.title ?: n.make, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f)); StatusWord(n.status) }
                n.value?.let { Text(it, fontSize = 13.sp, fontWeight = FontWeight.Medium) }
                Text(n.text, fontSize = 13.sp)
                n.checks.forEach { Text("• $it", fontSize = 12.sp) }
                n.appliesToText?.let { Text(it, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                if (sc == ItemScope.MODEL_NOT_ENTERED) Text("Make or model not entered: may not apply to this unit.", fontSize = 11.sp, color = MaterialTheme.colorScheme.secondary)
            }
        }
    }
    refShown?.let { ReferenceDialog(it) { refShown = null } }
}

@Composable
private fun FaultLookupDialog(eng: CheckEngine, onDismiss: () -> Unit) {
    var q by remember { mutableStateOf("") }
    val hits = remember(q) { eng.faultLookup(q) }
    AlertDialog(onDismissRequest = onDismiss, confirmButton = { TextButton(onClick = onDismiss) { Text("Close") } },
        title = { Text("Fault code lookup") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                OutlinedTextField(q, { q = it }, label = { Text("Code (e.g. E227, 2310, 3 flashes)") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                if (eng.template.faultCodes.isEmpty() && eng.template.dataTables.none { it.kind == "fault_list" })
                    Text("No fault codes for this sheet. Add the manufacturer add-on (menu), or use the manual.", fontSize = 13.sp)
                else if (q.isNotBlank() && hits.isEmpty()) Text("Not in the documents read; use the manual. The app never guesses a meaning.", fontSize = 13.sp)
                val (inScope, other) = hits.partition { it.scope != ItemScope.OUT }
                (inScope + other).forEach { h ->
                    HorizontalDivider(Modifier.padding(vertical = 4.dp))
                    val fc = h.fault
                    Row { Text(h.code, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f)); StatusWord(fc?.status ?: h.table?.status) }
                    if (h.scope == ItemScope.OUT) Text("Other models (not this unit's model)", fontSize = 11.sp, color = MaterialTheme.colorScheme.secondary)
                    if (h.scope == ItemScope.MODEL_NOT_ENTERED) Text("Model not entered: check it applies", fontSize = 11.sp, color = MaterialTheme.colorScheme.secondary)
                    if (fc != null) {
                        Text(fc.title, fontSize = 13.sp, fontWeight = FontWeight.Medium)
                        fc.meaning?.takeIf { it != fc.title }?.let { Text(it, fontSize = 13.sp) }
                        fc.checks.forEachIndexed { i, c -> Text("${i + 1}. $c", fontSize = 12.sp) }
                        fc.reset?.let { Text("Reset: $it", fontSize = 12.sp) }
                        Text(listOfNotNull(fc.controller, fc.page, fc.appliesToText).joinToString(" · "), fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    } else h.table?.let { d ->
                        Text(d.title, fontSize = 13.sp)
                        d.rows.firstOrNull { row -> row.firstOrNull()?.let { CheckEngine.jsonToAny(it) }?.toString() == h.code }?.let { row ->
                            row.forEachIndexed { i, c -> Text("${d.columns.getOrNull(i) ?: ""}: ${c?.let { CheckEngine.jsonToAny(it) } ?: ""}", fontSize = 12.sp) }
                        }
                    }
                }
            }
        })
}

@Composable
private fun OverlayDialog(oc: OpenCheck, onChange: (List<Template>) -> Unit, onDismiss: () -> Unit) {
    val r = repo()
    val all = remember { r.library.overlaysFor(oc.base) }
    var sel by remember { mutableStateOf(oc.overlays.map { it.id }.toSet()) }
    var detail by remember { mutableStateOf<Template?>(null) }
    AlertDialog(onDismissRequest = onDismiss,
        confirmButton = { TextButton(onClick = { onChange(all.filter { it.id in sel }); onDismiss() }) { Text("Apply") } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
        title = { Text("Manufacturer add-ons") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                Text("Applied automatically when the asset make matches. Add or remove any compatible one here. Tap a name for what it covers.", fontSize = 12.sp)
                all.forEach { o ->
                    val st = fieldapp.engine.Overlays.status(o, oc.base, oc.engine.asset)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        androidx.compose.material3.Checkbox(o.id in sel, { sel = if (it) sel + o.id else sel - o.id })
                        Column(Modifier.weight(1f).clickable { detail = o }) {
                            Text(o.manufacturer?.make ?: o.title, fontWeight = FontWeight.SemiBold)
                            Text(listOfNotNull(
                                when (st) { fieldapp.engine.OverlayStatus.APPLY -> "matches this asset"; fieldapp.engine.OverlayStatus.OFFER -> "controller matches"; null -> null },
                                if (o.fields.isEmpty() && o.faultCodes.isEmpty() && o.manufacturerNotes.isEmpty()) "no manufacturer data yet (placeholder)" else "${o.faultCodes.size} codes, ${o.fields.size} checks, ${o.manufacturerNotes.size} notes",
                            ).joinToString(" · "), fontSize = 11.sp)
                        }
                    }
                }
            }
        })
    detail?.let { o ->
        AlertDialog(onDismissRequest = { detail = null }, confirmButton = { TextButton(onClick = { detail = null }) { Text("Close") } },
            title = { Text(o.title) },
            text = {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    o.manufacturer?.scopeNote?.let { Text(it, fontSize = 12.sp) }
                    o.statusNote?.let { Text(it, fontSize = 12.sp) }
                    Text("Coverage:", fontWeight = FontWeight.Bold, fontSize = 13.sp)
                    Text(o.coverage?.let { c -> (c as? kotlinx.serialization.json.JsonObject)?.entries?.filter { it.key != "documents_read" }
                        ?.joinToString("\n\n") { (k, v) -> "$k: " + ((v as? JsonPrimitive)?.content ?: v.toString()) } } ?: "(none)", fontSize = 12.sp)
                }
            })
    }
}
