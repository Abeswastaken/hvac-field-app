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
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.ExtendedFloatingActionButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.app.FieldApp
import fieldapp.app.data.AssetEntity
import fieldapp.app.data.Repo
import fieldapp.app.data.SiteEntity
import fieldapp.app.data.newId
import fieldapp.app.data.now
import kotlinx.coroutines.launch

@Composable
fun repo(): Repo = (LocalContext.current.applicationContext as FieldApp).repo

@Composable
fun SitesScreen(onOpen: (String) -> Unit, onNew: () -> Unit, onSettings: () -> Unit) {
    val r = repo()
    val sites by r.dao.sites().collectAsState(initial = emptyList())
    var q by remember { mutableStateOf("") }
    Scaffold(
        topBar = { BackBar("Sites", null) { IconButton(onClick = onSettings) { Icon(Icons.Default.Settings, "Settings") } } },
        floatingActionButton = { ExtendedFloatingActionButton(onClick = onNew, icon = { Icon(Icons.Default.Add, null) }, text = { Text("Site") }) },
    ) { pad ->
        Column(Modifier.padding(pad).fillMaxSize()) {
            OutlinedTextField(q, { q = it }, label = { Text("Search name or address") }, singleLine = true,
                modifier = Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp))
            val shown = sites.filter { q.isBlank() || it.name.contains(q, true) || it.address.contains(q, true) }
            if (shown.isEmpty()) Text(if (sites.isEmpty()) "No sites yet. Tap + Site; only the name is required." else "No match.",
                Modifier.padding(16.dp), color = MaterialTheme.colorScheme.onSurfaceVariant)
            LazyColumn {
                items(shown, key = { it.id }) { s ->
                    Column(Modifier.fillMaxWidth().clickable { onOpen(s.id) }.padding(horizontal = 16.dp, vertical = 10.dp)) {
                        Text(s.name, fontWeight = FontWeight.SemiBold, fontSize = 17.sp)
                        if (s.address.isNotBlank()) Text(s.address, fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    HorizontalDivider()
                }
            }
        }
    }
}

@Composable
fun SiteEditScreen(siteId: String?, onDone: (String) -> Unit, onBack: () -> Unit) {
    val r = repo()
    val scope = rememberCoroutineScope()
    var loaded by remember { mutableStateOf(siteId == null) }
    var site by remember { mutableStateOf(SiteEntity(newId(), "", createdAt = now(), updatedAt = now())) }
    var elev by remember { mutableStateOf("") }
    LaunchedEffect(siteId) {
        if (siteId != null) r.dao.siteNow(siteId)?.let { site = it; elev = it.elevationFt?.let { e -> fmtNum(e) } ?: "" }
        loaded = true
    }
    Scaffold(topBar = { BackBar(if (siteId == null) "New site" else "Edit site", onBack) }) { pad ->
        if (!loaded) return@Scaffold
        Column(Modifier.padding(pad).padding(12.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            OutlinedTextField(site.name, { site = site.copy(name = it) }, label = { Text("Site name (required)") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            OutlinedTextField(site.address, { site = site.copy(address = it) }, label = { Text("Address") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(site.contactName, { site = site.copy(contactName = it) }, label = { Text("Site contact") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            OutlinedTextField(site.contactPhone, { site = site.copy(contactPhone = it) }, label = { Text("Contact phone") }, modifier = Modifier.fillMaxWidth(), singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Phone))
            OutlinedTextField(site.contactEmail, { site = site.copy(contactEmail = it) }, label = { Text("Contact email") }, modifier = Modifier.fillMaxWidth(), singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email))
            OutlinedTextField(elev, { elev = it }, label = { Text("Elevation (ft)") }, modifier = Modifier.fillMaxWidth(), singleLine = true,
                supportingText = { Text("Empty uses the default (${fmtNum(r.settings.defaultElevationFt)} ft). Used for saturation and psychrometrics.") },
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number))
            OutlinedTextField(site.accessNotes, { site = site.copy(accessNotes = it) }, label = { Text("Access / roof / keys / hours") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(site.notes, { site = site.copy(notes = it) }, label = { Text("Notes") }, modifier = Modifier.fillMaxWidth())
            Button(enabled = site.name.isNotBlank(), onClick = {
                scope.launch {
                    val s = site.copy(name = site.name.trim(), elevationFt = elev.trim().toDoubleOrNull())
                    r.saveSite(s); onDone(s.id)
                }
            }, modifier = Modifier.fillMaxWidth()) { Text("Save site") }
        }
    }
}

@Composable
fun SiteScreen(siteId: String, onBack: () -> Unit, onEdit: () -> Unit, onAsset: (String) -> Unit, onAddAsset: () -> Unit) {
    val r = repo()
    val scope = rememberCoroutineScope()
    val site by r.dao.site(siteId).collectAsState(initial = null)
    val assets by r.dao.assets(siteId).collectAsState(initial = emptyList())
    var confirmDelete by remember { mutableStateOf(false) }
    val s = site
    Scaffold(
        topBar = {
            BackBar(s?.name ?: "", onBack) {
                IconButton(onClick = onEdit) { Icon(Icons.Default.Edit, "Edit site") }
                IconButton(onClick = { confirmDelete = true }) { Icon(Icons.Default.Delete, "Delete site") }
            }
        },
        floatingActionButton = { ExtendedFloatingActionButton(onClick = onAddAsset, icon = { Icon(Icons.Default.Add, null) }, text = { Text("Asset / sheet") }) },
    ) { pad ->
        LazyColumn(Modifier.padding(pad).fillMaxSize()) {
            item {
                if (s != null) Card(Modifier.fillMaxWidth().padding(12.dp)) {
                    Column(Modifier.padding(12.dp)) {
                        LabelValue("Address", s.address)
                        LabelValue("Contact", listOf(s.contactName, s.contactPhone, s.contactEmail).filter { it.isNotBlank() }.joinToString(" · "))
                        LabelValue("Elevation", s.elevationFt?.let { "${fmtNum(it)} ft" } ?: "${fmtNum(r.settings.defaultElevationFt)} ft (default)")
                        LabelValue("Access", s.accessNotes)
                        LabelValue("Notes", s.notes)
                    }
                }
            }
            item { SectionHeader("Assets (${assets.size})") }
            if (assets.isEmpty()) item {
                Text("No assets yet. Tap + to open a sheet (the asset is created when you save it) or add the unit's nameplate only.",
                    Modifier.padding(16.dp), color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            items(assets, key = { it.id }) { a -> AssetRow(a, r) { onAsset(a.id) } }
            item { Spacer(Modifier.height(90.dp)) }
        }
    }
    if (confirmDelete && s != null) {
        AlertDialog(onDismissRequest = { confirmDelete = false }, title = { Text("Delete ${s.name}?") },
            text = { Text("Only empty sites can be deleted. Move or delete its assets first.") },
            confirmButton = {
                TextButton(onClick = {
                    scope.launch {
                        if (r.dao.assetCount(s.id) == 0) { r.dao.deleteSite(s); onBack() }
                        confirmDelete = false
                    }
                }) { Text("Delete if empty") }
            },
            dismissButton = { TextButton(onClick = { confirmDelete = false }) { Text("Cancel") } })
    }
}

@Composable
private fun AssetRow(a: AssetEntity, r: Repo, onClick: () -> Unit) {
    var last by remember(a.id) { mutableStateOf<Long?>(null) }
    LaunchedEffect(a.id) { last = r.dao.lastCheckAt(a.id) }
    val title = r.library.template(a.templateId)?.title ?: a.templateId
    Column(Modifier.fillMaxWidth().clickable(onClick = onClick).padding(horizontal = 16.dp, vertical = 10.dp)) {
        Row { Text(a.tag.ifBlank { "(no tag)" }, fontWeight = FontWeight.SemiBold, fontSize = 17.sp) }
        val mm = listOf(a.make, a.model).filter { it.isNotBlank() }.joinToString(" ")
        if (mm.isNotBlank() || a.serial.isNotBlank()) Text(listOf(mm, a.serial.takeIf { it.isNotBlank() }?.let { "s/n $it" }).filterNotNull().filter { it.isNotBlank() }.joinToString(" · "), fontSize = 14.sp)
        Text(title + (last?.let { " · last check ${fmtDay(it)}" } ?: " · no checks"), fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
    HorizontalDivider()
}

fun fmtNum(v: Double): String = if (v == Math.floor(v) && kotlin.math.abs(v) < 1e12) v.toLong().toString() else "%.2f".format(v).trimEnd('0').trimEnd('.')
