package fieldapp.app.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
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
import fieldapp.app.data.Backup
import fieldapp.app.data.Repo
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import androidx.compose.material3.OutlinedButton
import fieldapp.engine.Template
import kotlinx.coroutines.launch

@Composable
fun LibraryScreen() {
    val r = repo()
    val ctx = LocalContext.current
    val scope = rememberCoroutineScope()
    val imported by r.dao.library().collectAsState(initial = emptyList())
    var result by remember { mutableStateOf<Repo.ImportResult?>(null) }
    var refQuery by remember { mutableStateOf("") }
    var refShown by remember { mutableStateOf<String?>(null) }
    var detail by remember { mutableStateOf<Template?>(null) }
    var reload by remember { mutableIntStateOf(0) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri == null) return@rememberLauncherForActivityResult
        scope.launch {
            val name = uri.lastPathSegment ?: "import"
            val bytes = ctx.contentResolver.openInputStream(uri)?.use { it.readBytes() } ?: return@launch
            result = r.importBytes(name, bytes); reload++
        }
    }
    @Suppress("UNUSED_VARIABLE") val k = reload
    val bases = r.library.baseTemplates()
    Scaffold(topBar = { BackBar("Library", null) }) { pad ->
        LazyColumn(Modifier.padding(pad).fillMaxSize()) {
            item {
                Column(Modifier.padding(12.dp)) {
                    Text("Import a new sheet, manufacturer add-on, refrigerant or reference file (.json or .zip). Files are checked before anything is added; a newer version becomes the one used for new checks, and old checks keep their version.", fontSize = 13.sp)
                    Button(onClick = { picker.launch(arrayOf("application/json", "application/zip", "application/octet-stream", "*/*")) }, modifier = Modifier.padding(top = 6.dp)) { Text("Import file") }
                }
            }
            item { SectionHeader("Sheets (${bases.size})") }
            items(bases, key = { "t_" + it.id }) { t ->
                val ovs = r.library.overlaysFor(t)
                Column(Modifier.fillMaxWidth().clickable { detail = t }.padding(horizontal = 16.dp, vertical = 8.dp)) {
                    Text(t.title, fontWeight = FontWeight.SemiBold)
                    Text("v${t.version} · ${t.fields.size} fields · ${t.rules.size} rules · ${ovs.size} add-ons", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                HorizontalDivider()
            }
            item { SectionHeader("Refrigerants (${r.library.refrigerantIds().size})") }
            item {
                Text(r.library.refrigerantIds().joinToString(" · "), fontSize = 13.sp, modifier = Modifier.padding(12.dp))
                Text("Need another refrigerant or a sheet for a unit? Send the data tag to the project and import the file it produces here.", fontSize = 12.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.padding(horizontal = 12.dp))
            }
            if (imported.isNotEmpty()) {
                item { SectionHeader("Imported (${imported.size})") }
                items(imported, key = { it.key }) { i ->
                    Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text("${i.kind}: ${i.itemId} v${i.version}", fontSize = 14.sp)
                            Text("${i.source} · ${fmtDate(i.importedAt)}", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        TextButton(onClick = { scope.launch { r.dao.deleteLibrary(i); r.reloadLibrary(); reload++ } }) { Text("Remove") }
                    }
                }
            }
            item { SectionHeader("Reference lookup") }
            item {
                Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
                    OutlinedTextField(refQuery, { refQuery = it }, label = { Text("Source id (e.g. B5, A3)") }, singleLine = true, modifier = Modifier.weight(1f))
                    TextButton(onClick = { if (refQuery.isNotBlank()) refShown = refQuery.trim() }) { Text("Open") }
                }
            }
        }
    }
    result?.let { res ->
        AlertDialog(onDismissRequest = { result = null }, confirmButton = { TextButton(onClick = { result = null }) { Text("OK") } },
            title = { Text(if (res.errors.isEmpty()) "Imported" else "Import finished with problems") },
            text = {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    res.imported.forEach { Text("✓ $it", fontSize = 13.sp) }
                    res.errors.forEach { Text("✗ $it", fontSize = 12.sp, color = MaterialTheme.colorScheme.error) }
                    if (res.imported.isEmpty() && res.errors.isEmpty()) Text("Nothing to import in that file.")
                }
            })
    }
    refShown?.let { ReferenceDialog(it) { refShown = null } }
    detail?.let { t ->
        AlertDialog(onDismissRequest = { detail = null }, confirmButton = { TextButton(onClick = { detail = null }) { Text("Close") } },
            title = { Text(t.title) },
            text = {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    t.description?.let { Text(it, fontSize = 13.sp) }
                    t.statusNote?.let { Text(it, fontSize = 12.sp, modifier = Modifier.padding(top = 6.dp)) }
                    Text("Add-ons: " + r.library.overlaysFor(t).joinToString { it.manufacturer?.make ?: it.id }.ifBlank { "none" }, fontSize = 12.sp, modifier = Modifier.padding(top = 6.dp))
                }
            })
    }
}

@Composable
fun SettingsScreen(onBack: () -> Unit) {
    val r = repo()
    var name by remember { mutableStateOf(r.settings.techName) }
    var elev by remember { mutableStateOf(fmtNum(r.settings.defaultElevationFt)) }
    var local by remember { mutableStateOf(r.settings.gaugeReadsLocal) }
    Scaffold(topBar = { BackBar("Settings", onBack) }) { pad ->
        Column(Modifier.padding(pad).verticalScroll(rememberScrollState()).padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedTextField(name, { name = it; r.settings.techName = it }, label = { Text("Your name (report header)") }, singleLine = true, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(elev, { elev = it; it.toDoubleOrNull()?.let { v -> r.settings.defaultElevationFt = v } }, label = { Text("Default elevation, ft") },
                singleLine = true, modifier = Modifier.fillMaxWidth(), keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                supportingText = { Text("Used when a site has no elevation. Northern Colorado: 5,000.") })
            Row(verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("Gauges read relative to local air pressure")
                    Text("On for analog gauges and most digital manifolds. Turn off only if your manifold is set to read against sea-level pressure.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Switch(local, { local = it; r.settings.gaugeReadsLocal = it })
            }
            Text("Normal values come from the sheet's sources. Each shows its status: verified, secondary, training sheet, practice, unverified or conflicting. Unverified and conflicting items never flag above watch.",
                fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            HorizontalDivider()
            BackupSection(r)
        }
    }
}

/** Back up / restore everything (review H1). */
@Composable
private fun BackupSection(r: Repo) {
    val ctx = LocalContext.current
    val scope = rememberCoroutineScope()
    var status by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    var pendingRestore by remember { mutableStateOf<android.net.Uri?>(null) }
    var undoFile by remember { mutableStateOf<java.io.File?>(null) }
    val previous = remember { Backup.preRestoreFiles(ctx) }
    val save = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/zip")) { uri ->
        if (uri != null) { busy = true; scope.launch {
            status = try { val n = withContext(Dispatchers.IO) { Backup.exportTo(ctx, r.db, uri) }; "Backup saved ($n photos)." }
                     catch (e: Exception) { "Backup failed: ${e.message}" }
            busy = false } }
    }
    val open = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> if (uri != null) pendingRestore = uri }
    fun doRestore(block: () -> Unit) { busy = true; scope.launch {
        try { withContext(Dispatchers.IO) { block() } } catch (e: Exception) { status = "Restore failed, nothing changed: ${e.message}" }
        busy = false } }

    Text("Backup", fontWeight = FontWeight.Bold)
    Text("Saves every site, unit, check, photo, imported file and setting to one .zip. Save it to Drive or your PC; " +
        "a reinstall or a new signing key starts the app empty.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        Button(onClick = { save.launch(Backup.suggestedName()) }, enabled = !busy) { Text("Back up now") }
        OutlinedButton(onClick = { open.launch(arrayOf("application/zip", "application/octet-stream", "application/x-zip-compressed")) }, enabled = !busy) { Text("Restore…") }
    }
    if (previous.isNotEmpty()) TextButton(onClick = { undoFile = previous.first() }, enabled = !busy) { Text("Undo last restore") }
    if (status.isNotEmpty()) Text(status, fontSize = 13.sp)

    pendingRestore?.let { uri ->
        AlertDialog(onDismissRequest = { pendingRestore = null }, title = { Text("Restore this backup?") },
            text = { Text("Everything in the app now is replaced by the backup. Your current data is kept on the phone first, so \"Undo last restore\" can bring it back. The app restarts.") },
            confirmButton = { TextButton(onClick = { pendingRestore = null; doRestore { Backup.restoreFrom(ctx, r.db, uri) } }) { Text("Restore") } },
            dismissButton = { TextButton(onClick = { pendingRestore = null }) { Text("Cancel") } })
    }
    undoFile?.let { f ->
        AlertDialog(onDismissRequest = { undoFile = null }, title = { Text("Undo last restore?") },
            text = { Text("Puts back the data the app had before the last restore. The app restarts.") },
            confirmButton = { TextButton(onClick = { undoFile = null; doRestore { Backup.restoreFromFile(ctx, r.db, f) } }) { Text("Undo") } },
            dismissButton = { TextButton(onClick = { undoFile = null }) { Text("Cancel") } })
    }
}
