package fieldapp.app.ui

import androidx.compose.foundation.clickable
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

@Composable
fun CheckScreen(checkId: String, onBack: () -> Unit, onReport: () -> Unit, onPh: () -> Unit, onPsych: () -> Unit) {
    val r = repo()
    val scope = rememberCoroutineScope()
    var open by remember { mutableStateOf<OpenCheck?>(null) }
    var entity by remember { mutableStateOf<CheckEntity?>(null) }
    var tick by remember { mutableIntStateOf(0) }
    var overrides by remember { mutableStateOf(setOf<String>()) }
    var saveJob by remember { mutableStateOf<Job?>(null) }
    var menu by remember { mutableStateOf(false) }
    var info by remember { mutableStateOf<Pair<Field, Int?>?>(null) }
    var showFaults by remember { mutableStateOf(false) }
    var showOverlays by remember { mutableStateOf(false) }
    var confirmComplete by remember { mutableStateOf(false) }
    var hiddenNote by remember { mutableStateOf(true) }

    LaunchedEffect(checkId) {
        val o = r.openCheck(checkId)
        open = o; entity = o?.entity
        overrides = o?.entity?.overridesJson?.let { fieldapp.app.data.Values.decodeList(it).toSet() } ?: emptySet()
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
        scope.launch { r.dao.upsertCheck(n); r.saveCheck(n, eng, overrides) }
    }

    @Suppress("UNUSED_VARIABLE") val recomposeOn = tick
    val flags = remember(tick) { eng.flags() }
    val counts = flags.groupingBy { it.eval.severity }.eachCount()

    Scaffold(topBar = {
        Column {
            BackBar(t.title, { saveJob?.cancel(); scope.launch { r.saveCheck(e, eng, overrides); onBack() } },
                subtitle = "${fmtDate(e.startedAt)} · ${fmtNum(e.elevationFt)} ft" + (if (oc.overlays.isNotEmpty()) " · " + oc.overlays.joinToString { it.manufacturer?.make ?: it.id } else "")) {
                IconButton(onClick = { scope.launch { r.saveCheck(e, eng, overrides); onReport() } }) { Icon(Icons.Default.Description, "Report") }
                IconButton(onClick = { menu = true }) { Icon(Icons.Default.MoreVert, "More") }
                DropdownMenu(menu, { menu = false }) {
                    DropdownMenuItem(text = { Text("Fault code lookup") }, onClick = { menu = false; showFaults = true })
                    DropdownMenuItem(text = { Text("Manufacturer add-ons") }, onClick = { menu = false; showOverlays = true })
                    DropdownMenuItem(text = { Text("Plot on P-H chart") }, onClick = { menu = false; scope.launch { r.saveCheck(e, eng, overrides); onPh() } })
                    DropdownMenuItem(text = { Text("Plot on psych chart") }, onClick = { menu = false; scope.launch { r.saveCheck(e, eng, overrides); onPsych() } })
                    DropdownMenuItem(text = { Text(if (e.completedAt == null) "Mark complete" else "Reopen") }, onClick = { menu = false; confirmComplete = true })
                }
            }
            Row(Modifier.fillMaxWidth().padding(horizontal = 8.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                MODE_ORDER.forEach { m -> FilterChip(selected = mode == m, onClick = { setMode(m) }, label = { Text(modeTitle(m), fontSize = 12.sp) }) }
                Spacer(Modifier.weight(1f))
                listOf(Severity.CRITICAL, Severity.ALERT, Severity.WATCH).forEach { s -> counts[s]?.let { n -> SeverityChip(s); Text(" $n ", fontSize = 12.sp) } }
            }
        }
    }) { pad ->
        LazyColumn(Modifier.padding(pad).fillMaxSize()) {
            if (hiddenNote) item {
                Text("Readings are shared across the three modes. Values hidden in this mode are kept and can still go in the report.",
                    fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.fillMaxWidth().clickable { hiddenNote = false }.padding(8.dp))
            }
            val visible = t.sections.filter { mode in it.modes }
            val shownGroups = mutableSetOf<String>()
            for (s in visible) {
                val g = s.repeatGroup
                val insts: List<Int?> = g?.let { eng.instances(it) } ?: listOf(null)
                for (inst in insts) {
                    val showCtl = g != null && inst == insts.last() && g !in shownGroups
                    if (g != null && inst == insts.last()) shownGroups += g
                    if (!eng.sectionVisible(s, mode, inst)) continue
                    val fields = s.fields.mapNotNull { t.fieldById[it] }.filter { eng.fieldVisible(it, s, mode, inst) }
                    if (fields.isEmpty()) continue
                    item(key = "h_${s.id}_$inst") {
                        val title = if (inst != null) "${s.repeat?.label ?: "Unit"} $inst · ${s.title}" else s.title
                        SectionHeader(title) {
                            if (showCtl && g != null) {
                                val rep = eng.groupRepeat(g)
                                IconButton(onClick = { if (insts.size > (rep?.min ?: 1)) { eng.repeatCounts[g] = insts.size - 1; eng.recompute(); tick++; persist() } }) { Icon(Icons.Default.Remove, "Remove ${s.repeat?.label}") }
                                IconButton(onClick = { if (insts.size < (rep?.max ?: 8)) { eng.repeatCounts[g] = insts.size + 1; eng.recompute(); tick++; persist() } }) { Icon(Icons.Default.Add, "Add ${s.repeat?.label}") }
                            }
                        }
                        s.description?.let { Hint(it) }
                    }
                    if (s.fields.containsAll(listOf("sp_unit_in", "sp_unit_out"))) item(key = "sp_${s.id}_$inst") { StaticPressureStrip(eng, inst, tick) }
                    items(fields, key = { "f_${it.id}_$inst" }) { f ->
                        FieldRow(f, inst, eng, tick, oc, onSet = { v -> set(f.id, inst, v) }, onInfo = { info = f to inst }, onUpdateAsset = { v ->
                            scope.launch {
                                val key = f.assetLink!!.removePrefix("asset:")
                                r.updateAssetKeys(e.assetId, mapOf(key to v), "changed during check ${fmtDate(e.startedAt)}")?.let { a ->
                                    eng.asset[key] = v
                                    val n = e.copy(assetRevision = a.currentRevision); entity = n; r.dao.upsertCheck(n)
                                    eng.recompute(); tick++
                                }
                            }
                        })
                    }
                }
            }
            item(key = "hints") { HintsPanel(eng, tick, mode) }
            item { Spacer(Modifier.height(80.dp)) }
        }
    }

    info?.let { (f, inst) ->
        FieldInfoDialog(f, eng.evaluate(f.id, inst), eng, inst, seaLevelText(f, inst, eng, r.computer())) { info = null }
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
                val n = e.copy(completedAt = if (e.completedAt == null) now() else null); entity = n
                scope.launch { r.dao.upsertCheck(n); r.saveCheck(n, eng, overrides) }; confirmComplete = false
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
private fun FieldRow(f: Field, inst: Int?, eng: CheckEngine, tick: Int, oc: OpenCheck, onSet: (Any?) -> Unit, onInfo: () -> Unit, onUpdateAsset: (Any?) -> Unit) {
    val r = repo()
    val v = eng.get(f.id, inst)
    val ev = remember(tick, f.id, inst) { eng.evaluate(f.id, inst) }
    Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(f.label, fontSize = 15.sp, fontWeight = FontWeight.Medium, modifier = Modifier.weight(1f))
            SeverityChip(ev.severity?.takeIf { it != Severity.OK } ?: ev.severity, ev.capped)
            if (ev.target?.status == "unverified" || ev.target?.status == "conflicting") Text(" ⚠", color = Color(0xFFEF6C00))
            SmallInfoButton(onInfo)
        }
        f.safety?.let { Text(it, fontSize = 12.sp, color = Color(0xFFC62828), fontWeight = FontWeight.SemiBold) }
        when (f.type) {
            "computed" -> {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(if (CheckEngine.isEmptyValue(v)) "—" else displayValue(f, v) + (f.unit?.let { " $it" } ?: ""), fontSize = 18.sp, fontWeight = FontWeight.Bold)
                    if (f.compute?.fn in SAT_FNS && !CheckEngine.isEmptyValue(v)) {
                        val sl = remember(tick, f.id, inst) { seaLevelValue(f, inst, eng, r.computer()) }
                        if (sl != null) Text("   sea level ${"%.1f".format(sl)}", fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
                if (CheckEngine.isEmptyValue(v)) Hint("Calculated when its inputs are filled. Tap ⓘ for what it needs.")
            }
            "number", "integer" -> NumberInput(CheckEngine.numberOf(v), f.unit, f.negativeOk(), { onSet(it) })
            "choice" -> {
                val opts = f.choices.map { it.value to it.label }
                ChipChoice(opts, v?.toString()) { onSet(it) }
                if (f.autoFrom != null) Hint(if (eng.isAuto(f.id, inst)) "Filled from readings (tap to override)" else if (v != null) "Set by you (tap again to clear and go back to auto)" else "Fills from readings when they have a target")
            }
            "multichoice" -> {
                @Suppress("UNCHECKED_CAST") val sel = (v as? List<*>)?.map { it.toString() } ?: emptyList()
                MultiChoice(f.choices.map { it.value to it.label }, sel) { onSet(it.ifEmpty { null }) }
            }
            "passfail" -> ChipChoice(listOf("pass" to "Pass", "fail" to "Fail", "na" to "N/A"), v?.toString()) { onSet(it) }
            "boolean" -> Row(verticalAlignment = Alignment.CenterVertically) {
                Switch(checked = v == true, onCheckedChange = { onSet(if (it) true else null) }); Text(if (v == true) "  Yes" else "  No")
            }
            "photo" -> PhotoStrip("check", oc.entity.id, fieldId = f.id, caption = f.label)
            "date" -> TextInput(v?.toString() ?: "", false, onSet, KeyboardType.Text)
            "longtext" -> TextInput(v?.toString() ?: "", true, onSet, KeyboardType.Text)
            else -> TextInput(v?.toString() ?: "", false, onSet, KeyboardType.Text)
        }
        f.help?.let { Hint(it) }
        ev.target?.let { tg -> if (ev.severity != null && ev.severity != Severity.OK) Hint(ev.bandText ?: tg.text) }
        // Asset-linked field changed in the check: offer to update the asset (creates a revision).
        f.assetLink?.let { link ->
            val av = eng.asset[link.removePrefix("asset:")]
            val differs = when {
                CheckEngine.isEmptyValue(v) -> false
                av == null -> true
                CheckEngine.numberOf(av) != null && CheckEngine.numberOf(v) != null -> CheckEngine.numberOf(av) != CheckEngine.numberOf(v)
                else -> av.toString() != v.toString()
            }
            if (differs)
                TextButton(onClick = { onUpdateAsset(v) }) { Text("Update asset (now ${av?.let { fieldapp.app.data.ReportValue.plain(it) } ?: "empty"})", fontSize = 12.sp) }
        }
    }
    HorizontalDivider(Modifier.padding(horizontal = 12.dp))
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
    OutlinedTextField(text, { text = it; onSet(it.ifBlank { null }) }, singleLine = !multi, minLines = if (multi) 2 else 1,
        keyboardOptions = KeyboardOptions(keyboardType = kb), modifier = Modifier.fillMaxWidth())
}

@Composable
private fun HintsPanel(eng: CheckEngine, tick: Int, mode: String) {
    val rules = remember(tick) { eng.matchedRules() }
    val causes = remember(tick) { eng.rankedCauses(rules) }
    var refShown by remember { mutableStateOf<String?>(null) }
    val t = eng.template
    Column(Modifier.fillMaxWidth().padding(top = 12.dp)) {
        SectionHeader("What to check next")
        if (rules.isEmpty()) Text("No rule matched the readings so far. Rules fire as readings go out of their normal range.",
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
            val sc = eng.itemScope(k.appliesTo?.models, k.id)
            if (sc == ItemScope.OUT) return@forEach
            Column(Modifier.padding(horizontal = 12.dp, vertical = 6.dp)) {
                Row { Text(k.title, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f)); StatusWord(k.status) }
                Text(k.text, fontSize = 13.sp)
                k.checks.forEach { Text("• $it", fontSize = 12.sp) }
                if (sc == ItemScope.MODEL_NOT_ENTERED) Text("Model not entered: may not apply to this unit.", fontSize = 11.sp, color = MaterialTheme.colorScheme.secondary)
                if (k.refs.isNotEmpty()) Row { k.refs.forEach { id -> Text(id + "  ", fontSize = 12.sp, color = MaterialTheme.colorScheme.primary, modifier = Modifier.clickable { refShown = id }) } }
            }
        }
        notes.forEach { n ->
            val sc = eng.itemScope(n.models, n.id)
            if (sc == ItemScope.OUT) return@forEach
            Column(Modifier.padding(horizontal = 12.dp, vertical = 6.dp)) {
                Row { Text(n.title ?: n.make, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f)); StatusWord(n.status) }
                n.value?.let { Text(it, fontSize = 13.sp, fontWeight = FontWeight.Medium) }
                Text(n.text, fontSize = 13.sp)
                n.checks.forEach { Text("• $it", fontSize = 12.sp) }
                n.appliesToText?.let { Text(it, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                if (sc == ItemScope.MODEL_NOT_ENTERED) Text("Model not entered: may not apply to this unit.", fontSize = 11.sp, color = MaterialTheme.colorScheme.secondary)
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
