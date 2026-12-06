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
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.Checkbox
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExposedDropdownMenuBox
import androidx.compose.material3.ExposedDropdownMenuDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.MenuAnchorType
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.app.data.AssetEntity
import fieldapp.app.data.CORE_ASSET_KEYS
import fieldapp.app.data.PhotoEntity
import fieldapp.app.data.ReportValue
import fieldapp.app.data.Values
import fieldapp.app.data.newId
import fieldapp.app.data.now
import fieldapp.engine.AssetField
import fieldapp.engine.CheckEngine
import fieldapp.engine.OcrMatcher
import fieldapp.engine.OcrProposal
import fieldapp.engine.Template
import kotlinx.coroutines.launch

/** Extra asset keys every asset can carry (used by overlay matching and VFD-driven equipment). */
val EXTRA_ASSET_FIELDS = listOf(
    AssetField("controller", "Unit controller / board (e.g. iCOM, ReliaTel, Dixell XR06CX)", "text"),
    AssetField("drive_make", "Drive make (if VFD-driven)", "text", ocrKeys = listOf("ABB", "DANFOSS", "YASKAWA")),
    AssetField("drive_model", "Drive model / type code", "text", ocrKeys = listOf("TYPE", "TYPE CODE")),
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun <T> Dropdown(label: String, options: List<T>, selected: T?, text: (T) -> String, onSelect: (T) -> Unit, modifier: Modifier = Modifier) {
    var open by remember { mutableStateOf(false) }
    ExposedDropdownMenuBox(expanded = open, onExpandedChange = { open = it }, modifier = modifier) {
        OutlinedTextField(
            value = selected?.let(text) ?: "", onValueChange = {}, readOnly = true, label = { Text(label) },
            trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(open) },
            modifier = Modifier.menuAnchor(MenuAnchorType.PrimaryNotEditable).fillMaxWidth(),
        )
        ExposedDropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            options.forEach { o -> DropdownMenuItem(text = { Text(text(o)) }, onClick = { onSelect(o); open = false }) }
        }
    }
}

@Composable
fun ModePicker(onPick: (String) -> Unit, onDismiss: () -> Unit) {
    AlertDialog(onDismissRequest = onDismiss, title = { Text("New check") },
        text = {
            Column {
                Text("Pick the starting mode. You can switch at any time; readings carry over between modes.", fontSize = 14.sp)
                Spacer(Modifier.height(8.dp))
                MODE_ORDER.forEach { m ->
                    OutlinedButton(onClick = { onPick(m) }, modifier = Modifier.fillMaxWidth()) { Text(modeTitle(m)) }
                }
            }
        },
        confirmButton = {}, dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } })
}

/** Create or edit an asset. For a new asset the first step is choosing its sheet (document). */
@Composable
fun AssetEditScreen(siteId: String, assetId: String?, onBack: () -> Unit, onSaved: (assetId: String, checkId: String?) -> Unit) {
    val r = repo()
    val scope = rememberCoroutineScope()
    val ctx = LocalContext.current
    val templates = remember { r.library.baseTemplates() }
    var asset by remember { mutableStateOf<AssetEntity?>(null) }
    val attrs = remember { mutableStateMapOf<String, String>() }
    var template by remember { mutableStateOf<Template?>(null) }
    var askMode by remember { mutableStateOf(false) }
    var ocrProposals by remember { mutableStateOf<List<OcrProposal>>(emptyList()) }
    var ocrBusy by remember { mutableStateOf(false) }
    val tempOwner = remember { assetId ?: newId() }

    LaunchedEffect(assetId) {
        val a = assetId?.let { r.dao.assetNow(it) }
        if (a != null) {
            asset = a
            Values.decode(a.attrsJson).forEach { (k, v) -> if (v != null) attrs[k] = ReportValue.plain(v) }
            template = r.library.template(a.templateId)
        } else {
            asset = AssetEntity(id = tempOwner, siteId = siteId, templateId = "", createdAt = now(), updatedAt = now())
        }
    }
    val a = asset ?: return

    fun buildEntity(): AssetEntity {
        val t = template!!
        val m = mutableMapOf<String, Any?>()
        val defs = (t.assetFields + EXTRA_ASSET_FIELDS).associateBy { it.key }
        for ((k, s) in attrs) {
            if (s.isBlank() || k in CORE_ASSET_KEYS) continue
            val d = defs[k]
            m[k] = when {
                d?.perInstanceOf != null && s.contains(',') -> s.split(',').map { it.trim().toDoubleOrNull() ?: it.trim() }
                d?.type == "number" || d?.type == "integer" -> s.trim().toDoubleOrNull() ?: s.trim()
                else -> s.trim()
            }
        }
        return a.copy(templateId = t.id, equipmentType = a.equipmentType.ifBlank { t.equipmentTypes.first() }, attrsJson = Values.encode(m))
    }

    fun save(start: Boolean, mode: String? = null) = scope.launch {
        val saved = r.saveAsset(buildEntity(), "edited on asset screen")
        val checkId = if (start && mode != null) r.createCheck(saved, mode) else null
        onSaved(saved.id, checkId)
    }

    Scaffold(topBar = { BackBar(if (assetId == null) "New asset" else "Edit asset", onBack, subtitle = template?.title) }) { pad ->
        Column(Modifier.padding(pad).padding(horizontal = 12.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Dropdown("Sheet / equipment type", templates, template, { it.title }, { t ->
                template = t
                asset = a.copy(templateId = t.id, equipmentType = t.equipmentTypes.first())
            })
            val t = template
            if (t == null) {
                Text("Choose the sheet first. It decides which nameplate fields and checks this asset has.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                return@Column
            }
            if (t.equipmentTypes.size > 1) Dropdown("Type", t.equipmentTypes, a.equipmentType.ifBlank { t.equipmentTypes.first() }, ::equipmentLabel, { asset = a.copy(equipmentType = it) })

            SectionHeader("Data tag")
            Text("Photograph the data tag. The app reads it on the phone and asks before filling anything in.", fontSize = 13.sp)
            PhotoStrip("asset", tempOwner, caption = "Data tag") { p: PhotoEntity, f ->
                ocrBusy = true
                scope.launch {
                    val text = PhotoFiles.ocr(ctx, f)
                    r.dao.upsertPhoto(p.copy(ocrText = text))
                    ocrProposals = OcrMatcher.match(text, t.assetFields + EXTRA_ASSET_FIELDS, r.library.refrigerantIds())
                    ocrBusy = false
                }
            }
            if (ocrBusy) Text("Reading tag...")

            SectionHeader("Identity")
            OutlinedTextField(a.tag, { asset = a.copy(tag = it) }, label = { Text("Customer tag (e.g. RTU-1)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            OutlinedTextField(a.make, { asset = a.copy(make = it) }, label = { Text("Make") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            OutlinedTextField(a.model, { asset = a.copy(model = it) }, label = { Text("Model") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            OutlinedTextField(a.serial, { asset = a.copy(serial = it) }, label = { Text("Serial") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            if (t.assetFields.any { it.key == "refrigerant" }) {
                Dropdown("Refrigerant", listOf("") + r.library.refrigerantIds(), a.refrigerant, { it.ifBlank { "(none)" } }, { asset = a.copy(refrigerant = it) })
            }
            OutlinedTextField(a.location, { asset = a.copy(location = it) }, label = { Text("Location (roof, mech room...)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)

            SectionHeader("Nameplate and setup")
            val volts = t.assetFields.any { it.key == "nameplate_volts_min" }
            if (volts) VoltsPrefill { lo, hi -> attrs["nameplate_volts_min"] = fmtNum(lo); attrs["nameplate_volts_max"] = fmtNum(hi); attrs["volts_range_prefilled"] = "rated -10% / +10% (NEMA MG 1); edit if the tag says otherwise" }
            for (f in t.assetFields.filter { it.key !in CORE_ASSET_KEYS }) AssetFieldInput(f, attrs[f.key] ?: "") { attrs[f.key] = it }
            attrs["volts_range_prefilled"]?.let { Text("Voltage range pre-filled: $it", fontSize = 12.sp, color = MaterialTheme.colorScheme.secondary) }

            SectionHeader("Drive and controls")
            for (f in EXTRA_ASSET_FIELDS) AssetFieldInput(f, attrs[f.key] ?: "") { attrs[f.key] = it }
            OutlinedTextField(a.notes, { asset = a.copy(notes = it) }, label = { Text("Asset notes") }, modifier = Modifier.fillMaxWidth())

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(vertical = 12.dp)) {
                OutlinedButton(onClick = { save(false) }, modifier = Modifier.weight(1f)) { Text("Save asset") }
                Button(onClick = { askMode = true }, modifier = Modifier.weight(1f)) { Text("Save and start check") }
            }
            Spacer(Modifier.height(40.dp))
        }
    }
    if (askMode) ModePicker({ m -> askMode = false; save(true, m) }, { askMode = false })
    if (ocrProposals.isNotEmpty()) OcrReview(ocrProposals, currentOf = { k ->
        when (k) { "model" -> a.model; "serial" -> a.serial; "refrigerant" -> a.refrigerant; "make" -> a.make; else -> attrs[k] ?: "" }
    }, onApply = { picked ->
        var n = a
        picked.forEach { (k, v) ->
            when (k) { "model" -> n = n.copy(model = v); "serial" -> n = n.copy(serial = v); "refrigerant" -> n = n.copy(refrigerant = v); "make" -> n = n.copy(make = v); else -> attrs[k] = v }
        }
        asset = n
        ocrProposals = emptyList()
    }, onDismiss = { ocrProposals = emptyList() })
}

@Composable
private fun VoltsPrefill(onFill: (Double, Double) -> Unit) {
    var rated by remember { mutableStateOf("") }
    Row(verticalAlignment = Alignment.CenterVertically) {
        OutlinedTextField(rated, { rated = it }, label = { Text("Rated volts on tag (e.g. 208-230 or 460)") }, singleLine = true, modifier = Modifier.weight(1f))
        Spacer(Modifier.width(6.dp))
        TextButton(onClick = {
            val nums = Regex("""\d+(\.\d+)?""").findAll(rated).map { it.value.toDouble() }.toList()
            if (nums.isNotEmpty()) onFill(nums.min() * 0.9, nums.max() * 1.1)
        }) { Text("Fill min/max") }
    }
    Text("Use only if the tag prints no min/max operating voltage.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

@Composable
fun AssetFieldInput(f: AssetField, value: String, onChange: (String) -> Unit) {
    val label = f.label + (f.unit?.let { " ($it)" } ?: "") + (f.perInstanceOf?.let { " — one per $it, comma separated" } ?: "")
    when {
        f.choices.isNotEmpty() -> Dropdown(label, listOf("") + f.choices.map { it.value }, value, { v -> f.choices.firstOrNull { it.value == v }?.label ?: "(not set)" }, onChange)
        else -> OutlinedTextField(value, onChange, label = { Text(label) }, singleLine = true, modifier = Modifier.fillMaxWidth(),
            keyboardOptions = KeyboardOptions(keyboardType = if ((f.type == "number" || f.type == "integer") && f.perInstanceOf == null) KeyboardType.Decimal else KeyboardType.Text))
    }
}

@Composable
fun OcrReview(proposals: List<OcrProposal>, currentOf: (String) -> String, onApply: (Map<String, String>) -> Unit, onDismiss: () -> Unit) {
    val accept = remember { mutableStateMapOf<String, Boolean>().apply { proposals.forEach { put(it.key, currentOf(it.key).isBlank()) } } }
    val vals = remember { mutableStateMapOf<String, String>().apply { proposals.forEach { put(it.key, it.value) } } }
    AlertDialog(onDismissRequest = onDismiss, title = { Text("Read from data tag") },
        text = {
            LazyColumn {
                item { Text("Check each value against the tag before accepting. Nothing is saved until you do.", fontSize = 13.sp) }
                items(proposals, key = { it.key }) { p ->
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Checkbox(accept[p.key] == true, { accept[p.key] = it })
                        Column(Modifier.weight(1f)) {
                            Text(p.label, fontWeight = FontWeight.SemiBold, fontSize = 13.sp)
                            OutlinedTextField(vals[p.key] ?: "", { vals[p.key] = it }, singleLine = true, modifier = Modifier.fillMaxWidth())
                            val cur = currentOf(p.key)
                            Text("Line: ${p.line}" + (if (cur.isNotBlank()) " · now: $cur" else "") + (if (p.alternatives.isNotEmpty()) " · also: ${p.alternatives.joinToString()}" else ""),
                                fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = { onApply(proposals.filter { accept[it.key] == true }.associate { it.key to (vals[it.key] ?: it.value) }) }) { Text("Accept checked") } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Discard") } })
}

@Composable
fun AssetScreen(assetId: String, onBack: () -> Unit, onEdit: () -> Unit, onCheck: (String) -> Unit) {
    val r = repo()
    val scope = rememberCoroutineScope()
    val asset by r.dao.asset(assetId).collectAsState(initial = null)
    val checks by r.dao.checks(assetId).collectAsState(initial = emptyList())
    val revisions by r.dao.revisions(assetId).collectAsState(initial = emptyList())
    var askMode by remember { mutableStateOf(false) }
    var showRevs by remember { mutableStateOf(false) }
    val a = asset ?: return
    val t = remember(a.templateId) { r.library.template(a.templateId) }
    Scaffold(topBar = {
        BackBar(a.tag.ifBlank { "(no tag)" }, onBack, subtitle = t?.title) { IconButton(onClick = onEdit) { Icon(Icons.Default.Edit, "Edit asset") } }
    }) { pad ->
        LazyColumn(Modifier.padding(pad).fillMaxSize()) {
            item {
                Card(Modifier.fillMaxWidth().padding(12.dp)) {
                    Column(Modifier.padding(12.dp)) {
                        LabelValue("Make", a.make); LabelValue("Model", a.model); LabelValue("Serial", a.serial)
                        LabelValue("Refrigerant", a.refrigerant); LabelValue("Location", a.location)
                        val attrs = Values.decode(a.attrsJson)
                        val defs = (t?.assetFields.orEmpty() + EXTRA_ASSET_FIELDS).associateBy { it.key }
                        attrs.forEach { (k, v) ->
                            val d = defs[k] ?: return@forEach
                            val shown = d.choices.firstOrNull { it.value == v?.toString() }?.label ?: v?.let { ReportValue.plain(it) }
                            LabelValue(d.label.substringBefore(" (").take(28), shown?.let { it + (d.unit?.let { u -> " $u" } ?: "") })
                        }
                        LabelValue("Notes", a.notes)
                        Text("Revision ${a.currentRevision} · ${revisions.size} saved", fontSize = 12.sp, color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.clickable { showRevs = !showRevs }.padding(top = 6.dp))
                        if (showRevs) revisions.forEach { rv ->
                            Text("r${rv.revision} ${fmtDate(rv.changedAt)} · ${rv.reason}" + (if (rv.changedKeys.isNotBlank()) ": ${rv.changedKeys}" else ""), fontSize = 12.sp)
                        }
                    }
                }
            }
            item { SectionHeader("Photos"); PhotoStrip("asset", a.id, caption = "Asset") }
            item {
                SectionHeader("Checks (${checks.size})")
                Row(Modifier.fillMaxWidth().clickable { askMode = true }.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.Add, null); Spacer(Modifier.width(8.dp)); Text("New check", fontWeight = FontWeight.SemiBold)
                }
                HorizontalDivider()
            }
            items(checks, key = { it.id }) { c ->
                Column(Modifier.fillMaxWidth().clickable { onCheck(c.id) }.padding(horizontal = 16.dp, vertical = 10.dp)) {
                    Text("${fmtDate(c.startedAt)} · ${modeTitle(c.mode)}" + (if (c.completedAt != null) " · done" else ""), fontWeight = FontWeight.SemiBold)
                    if (c.summary.isNotBlank()) Text(c.summary, fontSize = 13.sp)
                    if (c.topFlags.isNotBlank()) Text(c.topFlags, fontSize = 12.sp, color = MaterialTheme.colorScheme.secondary)
                    Text("${c.templateId} v${c.templateVersion}" + (if (c.assetRevision != a.currentRevision) " · asset r${c.assetRevision}" else ""), fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                HorizontalDivider()
            }
            item { Spacer(Modifier.height(60.dp)) }
        }
    }
    if (askMode) ModePicker({ m -> askMode = false; scope.launch { onCheck(r.createCheck(a, m)) } }, { askMode = false })
}
