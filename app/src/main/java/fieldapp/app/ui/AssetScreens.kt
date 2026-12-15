package fieldapp.app.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.heightIn
import androidx.compose.material.icons.filled.DocumentScanner
import androidx.compose.material3.AssistChip
import androidx.compose.runtime.saveable.Saver
import androidx.compose.runtime.saveable.mapSaver
import androidx.compose.runtime.saveable.rememberSaveable
import fieldapp.engine.Components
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
import fieldapp.engine.Nameplate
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

private val AssetSaver: Saver<AssetEntity?, Any> = mapSaver<AssetEntity?>(
    save = { a: AssetEntity? -> if (a == null) emptyMap() else mapOf("id" to a.id, "siteId" to a.siteId, "tag" to a.tag, "templateId" to a.templateId,
        "equipmentType" to a.equipmentType, "make" to a.make, "model" to a.model, "serial" to a.serial, "refrigerant" to a.refrigerant,
        "location" to a.location, "notes" to a.notes, "attrsJson" to a.attrsJson, "rev" to a.currentRevision, "createdAt" to a.createdAt,
        "tv" to a.templateVersion) },
    restore = { m -> if (m.isEmpty()) null else AssetEntity(id = m["id"] as String, siteId = m["siteId"] as String, tag = m["tag"] as String,
        templateId = m["templateId"] as String, equipmentType = m["equipmentType"] as String, make = m["make"] as String, model = m["model"] as String,
        serial = m["serial"] as String, refrigerant = m["refrigerant"] as String, location = m["location"] as String, notes = m["notes"] as String,
        attrsJson = m["attrsJson"] as String, currentRevision = m["rev"] as Int, createdAt = m["createdAt"] as Long, updatedAt = now(),
        templateVersion = m["tv"] as String) },
)

/** Create or edit an asset. For a new asset the first step is choosing its sheet (document). Form state survives rotation (review H3). */
@Composable
fun AssetEditScreen(siteId: String, assetId: String?, onBack: () -> Unit, onSaved: (assetId: String, checkId: String?) -> Unit) {
    val r = repo()
    val scope = rememberCoroutineScope()
    val ctx = LocalContext.current
    val templates = remember { r.library.baseTemplates() }
    val tempOwner = rememberSaveable { assetId ?: newId() }
    var asset by rememberSaveable<AssetEntity?>(stateSaver = AssetSaver) { mutableStateOf(null) }
    val attrs = rememberSaveable(saver = mapSaver(save = { it.toMap() }, restore = { m -> mutableStateMapOf<String, String>().apply { m.forEach { (k, v) -> put(k, v as String) } } })) {
        mutableStateMapOf<String, String>()
    }
    var templateId by rememberSaveable { mutableStateOf<String?>(null) }
    val template = templateId?.let { id -> remember(id) { r.library.template(id) } }
    var askMode by remember { mutableStateOf(false) }
    var ocrProposals by remember { mutableStateOf<List<OcrProposal>>(emptyList()) }
    var ocrRole by remember { mutableStateOf<String?>(null) }
    var ocrBusy by remember { mutableStateOf(false) }
    var pickFor by remember { mutableStateOf<Pair<String, String?>?>(null) } // asset key, unit role
    var dirty by rememberSaveable { mutableStateOf(false) }
    var confirmLeave by remember { mutableStateOf(false) }
    val collapsed = rememberCollapsed("asset_$tempOwner")
    val photos by r.dao.photos(tempOwner).collectAsState(initial = emptyList())

    LaunchedEffect(assetId) {
        if (asset != null) return@LaunchedEffect   // restored after rotation
        val a0 = assetId?.let { r.dao.assetNow(it) }
        if (a0 != null) {
            val a = r.migrateIfNeeded(a0)
            asset = a
            Values.decode(a.attrsJson).forEach { (k, v) -> if (v != null) attrs[k] = ReportValue.plain(v) }
            templateId = a.templateId
        } else {
            asset = AssetEntity(id = tempOwner, siteId = siteId, templateId = "", createdAt = now(), updatedAt = now())
        }
    }
    val a = asset ?: return
    fun setA(n: AssetEntity) { asset = n; dirty = true }
    fun setAttr(k: String, v: String) { attrs[k] = v; dirty = true }

    fun buildEntity(): AssetEntity {
        val t = template!!
        val m = mutableMapOf<String, Any?>()
        val defs = (t.assetFields + EXTRA_ASSET_FIELDS).associateBy { it.key }
        for ((k, s) in attrs) {
            if (s.isBlank() || k in CORE_ASSET_KEYS || k == "_inferred") continue
            val d = defs[k]
            m[k] = when {
                d?.perInstanceOf != null && s.contains(',') -> s.split(',').map { x -> x.trim().let { y -> if (d.type == "number" || d.type == "integer") y.toDoubleOrNull() ?: y else y } }
                d?.type == "number" || d?.type == "integer" -> s.trim().toDoubleOrNull() ?: s.trim()
                else -> s.trim()
            }
        }
        Values.decode(a.attrsJson)["_inferred"]?.let { if (attrs.containsKey("_inferred")) m["_inferred"] = it }
        var n = a.copy(templateId = t.id, equipmentType = a.equipmentType.ifBlank { t.equipmentTypes.first() }, attrsJson = Values.encode(m))
        if (t.components.isNotEmpty()) {
            // Core make / model / serial mirror the primary unit (phase 3 C2), so lists and search keep working.
            val mm = Components.mirrorPrimary(t, (m + mapOf("make" to n.make, "model" to n.model, "serial" to n.serial)).toMutableMap())
            n = n.copy(make = mm["make"]?.toString() ?: "", model = mm["model"]?.toString() ?: "", serial = mm["serial"]?.toString() ?: "")
        }
        return n
    }

    fun save(start: Boolean, mode: String? = null) = scope.launch {
        val saved = r.saveAsset(buildEntity(), "edited on asset screen")
        dirty = false
        val checkId = if (start && mode != null) r.createCheck(saved, mode) else null
        onSaved(saved.id, checkId)
    }
    BackHandler(enabled = dirty) { confirmLeave = true }

    /** OCR a unit's tag photo and propose values for that unit's keys. */
    fun ocrPhoto(t: Template, role: String?, p: PhotoEntity, f: java.io.File) {
        ocrBusy = true
        scope.launch {
            val text = PhotoFiles.ocr(ctx, f)
            r.dao.upsertPhoto(p.copy(ocrText = text))
            val unitFields = if (role == null) t.assetFields.filter { it.component == null } + EXTRA_ASSET_FIELDS
                else t.assetFields.filter { it.component == role }.map { it.copy(key = it.key.removePrefix("$role.")) }
            val props = OcrMatcher.match(text, unitFields, r.library.refrigerantIds())
            ocrRole = role
            ocrProposals = if (role == null) props else props.map { pr -> if (pr.key == "refrigerant") pr else pr.copy(key = "$role.${pr.key}") }
            ocrBusy = false
            if (text.isBlank()) android.widget.Toast.makeText(ctx, "No text found on the photo. Try closer, square on, without glare.", android.widget.Toast.LENGTH_LONG).show()
        }
    }

    Scaffold(topBar = { BackBar(if (assetId == null) "New asset" else "Edit asset", { if (dirty) confirmLeave = true else onBack() }, subtitle = template?.title) }) { pad ->
        Column(Modifier.padding(pad).padding(horizontal = 12.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Dropdown("Sheet / equipment type", templates, template, { it.title }, { t ->
                templateId = t.id
                setA(a.copy(templateId = t.id, equipmentType = t.equipmentTypes.first(), templateVersion = t.version))
            })
            val t = template
            if (t == null) {
                Text("Choose the sheet first. It decides which nameplate fields and checks this asset has.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                return@Column
            }
            if (t.equipmentTypes.size > 1) Dropdown("Type", t.equipmentTypes, a.equipmentType.ifBlank { t.equipmentTypes.first() }, ::equipmentLabel, { setA(a.copy(equipmentType = it)) })

            attrs["_inferred"]?.takeIf { it.isNotBlank() }?.let { inf ->
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(10.dp)) {
                        Text("Check these against the tags", fontWeight = FontWeight.Bold)
                        Text("This asset was moved to the per-unit layout. These values were assigned to a unit by inference: " +
                            inf.split(',').joinToString { k -> t.assetFieldByKey[k.trim()]?.label ?: k.trim() }, fontSize = 13.sp)
                        TextButton(onClick = { attrs.remove("_inferred"); dirty = true }) { Text("They're right") }
                    }
                }
            }

            fun picker(key: String, role: String?): (() -> Unit)? {
                val lines = photos.filter { p -> if (role == null) p.fieldId == null || p.fieldId == "tag" else p.fieldId == "unit:$role" }.flatMap { it.ocrText.lines() }.map { it.trim() }.filter { it.isNotEmpty() }
                return if (lines.isEmpty()) null else ({ pickFor = key to role })
            }

            val open = "identity" !in collapsed
            CollapsibleHeader("Identity", open, { if (open) collapsed.add("identity") else collapsed.remove("identity") })
            if (open) {
                OutlinedTextField(a.tag, { setA(a.copy(tag = it)) }, label = { Text("Customer tag (e.g. RTU-1, AC-2)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
                if (t.components.isEmpty()) {
                    Text("Photograph the data tag. Tap the tag icon next to a field to fill it from a line of the tag, or review all values read.", fontSize = 13.sp)
                    PhotoStrip("asset", tempOwner, fieldId = null, caption = "Data tag") { p, f -> ocrPhoto(t, null, p, f) }
                    TagField("Make", a.make, picker("make", null)) { setA(a.copy(make = it)) }
                    TagField("Model", a.model, picker("model", null)) { setA(a.copy(model = it)) }
                    TagField("Serial", a.serial, picker("serial", null)) { setA(a.copy(serial = it)) }
                }
                if (t.assetFields.any { it.key == "refrigerant" }) {
                    Dropdown("Refrigerant", listOf("") + r.library.refrigerantIds(), a.refrigerant, { it.ifBlank { "(none)" } }, { setA(a.copy(refrigerant = it)) })
                }
                OutlinedTextField(a.location, { setA(a.copy(location = it)) }, label = { Text("Location (roof, mech room...)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            }
            if (ocrBusy) Text("Reading tag...")

            // One card per unit, each with its own data tag (phase 3 C2, Jake's two data tags).
            for (c in t.components) {
                val key = "unit_${c.role}"
                val uo = key !in collapsed
                CollapsibleHeader(c.label + if (c.repeat != null) " (one value per unit, comma separated)" else "", uo, { if (uo) collapsed.add(key) else collapsed.remove(key) })
                if (!uo) continue
                c.description?.let { Text(it, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                PhotoStrip("asset", tempOwner, fieldId = "unit:${c.role}", caption = "${c.label} data tag") { p, f -> ocrPhoto(t, c.role, p, f) }
                val volts = t.assetFields.any { it.key == "${c.role}.nameplate_volts_min" }
                if (volts && c.repeat == null) VoltsPrefill { lo, hi, _ -> setAttr("${c.role}.nameplate_volts_min", fmtNum(lo)); setAttr("${c.role}.nameplate_volts_max", fmtNum(hi)) }
                for (f in t.assetFields.filter { it.component == c.role }) AssetFieldInput(f, attrs[f.key] ?: "", picker(f.key, c.role)) { setAttr(f.key, it) }
            }

            val sys = t.assetFields.filter { it.key !in CORE_ASSET_KEYS && it.component == null }
            val so = "system" !in collapsed
            CollapsibleHeader(if (t.components.isEmpty()) "Nameplate and setup" else "System (both units)", so, { if (so) collapsed.add("system") else collapsed.remove("system") })
            if (so) {
                val volts = t.assetFields.any { it.key == "nameplate_volts_min" }
                if (volts) VoltsPrefill { lo, hi, note -> setAttr("nameplate_volts_min", fmtNum(lo)); setAttr("nameplate_volts_max", fmtNum(hi)); setAttr("volts_range_prefilled", note) }
                for (f in sys) AssetFieldInput(f, attrs[f.key] ?: "", picker(f.key, null)) { setAttr(f.key, it) }
                attrs["volts_range_prefilled"]?.let { Text("Est. voltage range: $it", fontSize = 12.sp, color = MaterialTheme.colorScheme.secondary) }
            }

            val dO = "drive" !in collapsed
            CollapsibleHeader("Drive and controls", dO, { if (dO) collapsed.add("drive") else collapsed.remove("drive") })
            if (dO) {
                for (f in EXTRA_ASSET_FIELDS) AssetFieldInput(f, attrs[f.key] ?: "", picker(f.key, null)) { setAttr(f.key, it) }
                OutlinedTextField(a.notes, { setA(a.copy(notes = it)) }, label = { Text("Asset notes") }, modifier = Modifier.fillMaxWidth())
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.padding(vertical = 12.dp)) {
                OutlinedButton(onClick = { save(false) }, modifier = Modifier.weight(1f)) { Text("Save asset") }
                Button(onClick = { askMode = true }, modifier = Modifier.weight(1f)) { Text("Save and start check") }
            }
            Spacer(Modifier.height(40.dp))
        }
    }
    if (askMode) ModePicker({ m -> askMode = false; save(true, m) }, { askMode = false })
    if (confirmLeave) AlertDialog(onDismissRequest = { confirmLeave = false }, title = { Text("Leave without saving?") },
        text = { Text("Changes to this asset are not saved yet.") },
        confirmButton = { TextButton(onClick = { confirmLeave = false; save(false) }) { Text("Save") } },
        dismissButton = {
            Row {
                TextButton(onClick = { confirmLeave = false; dirty = false; onBack() }) { Text("Discard") }
                TextButton(onClick = { confirmLeave = false }) { Text("Keep editing") }
            }
        })
    pickFor?.let { (key, role) ->
        val lines = photos.filter { p -> if (role == null) p.fieldId == null || p.fieldId == "tag" else p.fieldId == "unit:$role" }
            .flatMap { it.ocrText.lines() }.map { it.trim() }.filter { it.isNotEmpty() }.distinct()
        val f = template?.assetFieldByKey?.get(key)
        TagTextPicker(f?.label ?: key.replaceFirstChar { it.uppercase() }, lines, numeric = f?.type == "number" || f?.type == "integer", onPick = { v ->
            when (key) { "make" -> setA(a.copy(make = v)); "model" -> setA(a.copy(model = v)); "serial" -> setA(a.copy(serial = v)); else -> setAttr(key, v) }
            pickFor = null
        }, onDismiss = { pickFor = null })
    }
    if (ocrProposals.isNotEmpty()) OcrReview(ocrProposals, currentOf = { k ->
        when (k) { "model" -> a.model; "serial" -> a.serial; "refrigerant" -> a.refrigerant; "make" -> a.make; else -> attrs[k] ?: "" }
    }, onApply = { picked ->
        var n = a
        picked.forEach { (k, v) ->
            when (k) { "model" -> n = n.copy(model = v); "serial" -> n = n.copy(serial = v); "refrigerant" -> n = n.copy(refrigerant = v); "make" -> n = n.copy(make = v); else -> attrs[k] = v }
        }
        setA(n)
        ocrProposals = emptyList()
    }, onDismiss = { ocrProposals = emptyList() })
}

/** Text field with a tag icon that fills it from a line of the data tag (Jake's R3). */
@Composable
fun TagField(label: String, value: String, onFromTag: (() -> Unit)?, onChange: (String) -> Unit) {
    OutlinedTextField(value, onChange, label = { Text(label) }, modifier = Modifier.fillMaxWidth(), singleLine = true,
        trailingIcon = onFromTag?.let { fn -> { IconButton(onClick = fn) { Icon(Icons.Default.DocumentScanner, "Fill from data tag") } } })
}

/**
 * The lines read from the data tag photos. Tap a word to fill the field with it, or the line to take the whole line.
 * For number fields the first number of what was tapped is used.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun TagTextPicker(label: String, lines: List<String>, numeric: Boolean, onPick: (String) -> Unit, onDismiss: () -> Unit) {
    var picked by remember { mutableStateOf("") }
    fun clean(s: String): String = if (numeric) Regex("""-?\d+(?:[.,]\d+)?""").find(s)?.value?.replace(",", ".") ?: s else s.trim(' ', ':', ',', ';', '#')
    AlertDialog(onDismissRequest = onDismiss, title = { Text("Fill \"$label\" from the tag") },
        text = {
            Column {
                OutlinedTextField(picked, { picked = it }, label = { Text("Value") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                Text("Tap a word to use it, tap the line text to use the whole line. Check it against the photo.", fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                LazyColumn(Modifier.heightIn(max = 380.dp)) {
                    items(lines) { line ->
                        Column(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                            Text(line, fontSize = 13.sp, fontWeight = FontWeight.Medium, modifier = Modifier.clickable { picked = clean(line) })
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                                line.split(Regex("""\s+""")).filter { it.isNotBlank() }.forEach { w ->
                                    AssistChip(onClick = { picked = if (picked.isNotBlank() && !numeric && picked != clean(w)) picked + " " + clean(w) else clean(w) }, label = { Text(w, fontSize = 12.sp) })
                                }
                            }
                        }
                    }
                }
            }
        },
        confirmButton = { TextButton(enabled = picked.isNotBlank(), onClick = { onPick(picked.trim()) }) { Text("Fill") } },
        dismissButton = { Row { TextButton(onClick = { picked = "" }) { Text("Clear") }; TextButton(onClick = onDismiss) { Text("Cancel") } } })
}

/** Fills nameplate min/max from the rated volts on the tag (engine Nameplate.voltRange; audit M2: phase and Hz digits ignored). */
@Composable
private fun VoltsPrefill(onFill: (Double, Double, String) -> Unit) {
    var rated by remember { mutableStateOf("") }
    var msg by remember { mutableStateOf<Pair<String, Boolean>?>(null) }
    Row(verticalAlignment = Alignment.CenterVertically) {
        OutlinedTextField(rated, { rated = it; msg = null }, label = { Text("Rated volts on tag (e.g. 208-230 or 460)") }, singleLine = true, modifier = Modifier.weight(1f))
        Spacer(Modifier.width(6.dp))
        TextButton(onClick = {
            val r = Nameplate.voltRange(rated)
            r.range?.let { onFill(it.min, it.max, it.note); msg = "Filled ${fmtNum(it.min)}-${fmtNum(it.max)} V: ${it.note}" to false }
            r.problem?.let { msg = it to true }
        }) { Text("Fill min/max") }
    }
    msg?.let { (m, bad) -> Text(m, fontSize = 12.sp, color = if (bad) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.secondary) }
    Text("Use only if the tag prints no min/max operating voltage.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

@Composable
fun AssetFieldInput(f: AssetField, value: String, onFromTag: (() -> Unit)? = null, onChange: (String) -> Unit) {
    val label = f.label + (f.unit?.let { " ($it)" } ?: "") + (f.perInstanceOf?.let { " — one per $it, comma separated" } ?: "")
    when {
        f.choices.isNotEmpty() -> Dropdown(label, listOf("") + f.choices.map { it.value }, value, { v -> f.choices.firstOrNull { it.value == v }?.label ?: "(not set)" }, onChange)
        else -> OutlinedTextField(value, onChange, label = { Text(label) }, singleLine = true, modifier = Modifier.fillMaxWidth(),
            trailingIcon = onFromTag?.let { fn -> { IconButton(onClick = fn) { Icon(Icons.Default.DocumentScanner, "Fill from data tag") } } },
            keyboardOptions = KeyboardOptions(keyboardType = if ((f.type == "number" || f.type == "integer") && f.perInstanceOf == null) KeyboardType.Decimal else KeyboardType.Text))
    }
}

@Composable
fun OcrReview(proposals: List<OcrProposal>, currentOf: (String) -> String, onApply: (Map<String, String>) -> Unit, onDismiss: () -> Unit) {
    val accept = remember { mutableStateMapOf<String, Boolean>().apply { proposals.forEach { put(it.key, false) } } }
    val vals = remember { mutableStateMapOf<String, String>().apply { proposals.forEach { put(it.key, it.value) } } }
    AlertDialog(onDismissRequest = onDismiss, title = { Text("Read from data tag") },
        text = {
            LazyColumn {
                item { Text("Tick each value only after checking it against the tag. Nothing is filled until you do.", fontSize = 13.sp) }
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
                            val unit = d.component?.let { c -> t?.componentByRole?.get(c)?.label?.substringBefore(" unit")?.plus(" ") } ?: ""
                            LabelValue((unit + d.label.substringBefore(" (")).take(32), shown?.let { it + (d.unit?.let { u -> " $u" } ?: "") })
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
