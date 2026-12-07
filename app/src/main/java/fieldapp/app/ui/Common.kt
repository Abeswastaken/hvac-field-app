package fieldapp.app.ui

import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.material.icons.filled.ExpandMore

import androidx.compose.material.icons.filled.ExpandLess

import androidx.compose.foundation.clickable

import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fieldapp.engine.Severity
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private val Navy = Color(0xFF1F4E79)

@Composable
fun FieldTheme(content: @Composable () -> Unit) {
    val dark = isSystemInDarkTheme()
    MaterialTheme(
        colorScheme = if (dark) darkColorScheme(primary = Color(0xFF9CC3E6), secondary = Color(0xFFFFC107))
        else lightColorScheme(primary = Navy, secondary = Color(0xFFB8860B)),
        content = content,
    )
}

fun severityColor(s: Severity?): Color = when (s) {
    Severity.OK -> Color(0xFF2E7D32)
    Severity.WATCH -> Color(0xFFF9A825)
    Severity.ALERT -> Color(0xFFEF6C00)
    Severity.CRITICAL -> Color(0xFFC62828)
    null -> Color.Gray
}

@Composable
fun SeverityChip(s: Severity?, capped: Boolean = false) {
    if (s == null) return
    Box(
        Modifier.background(severityColor(s), RoundedCornerShape(10.dp)).padding(horizontal = 8.dp, vertical = 2.dp)
    ) {
        Text((if (capped) "⚠ " else "") + s.word, color = Color.White, fontSize = 12.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable
fun StatusWord(status: String?) {
    if (status == null) return
    val warn = status == "unverified" || status == "conflicting"
    Text(
        (if (warn) "⚠ " else "") + status.replace('_', ' '),
        fontSize = 12.sp,
        color = if (warn) Color(0xFFEF6C00) else MaterialTheme.colorScheme.onSurfaceVariant,
        fontWeight = if (warn) FontWeight.Bold else FontWeight.Normal,
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun BackBar(title: String, onBack: (() -> Unit)?, subtitle: String? = null, actions: @Composable () -> Unit = {}) {
    TopAppBar(
        title = {
            Column {
                Text(title, maxLines = 1, overflow = TextOverflow.Ellipsis)
                if (subtitle != null) Text(subtitle, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        },
        navigationIcon = { if (onBack != null) IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Back") } },
        actions = { actions() },
    )
}

@Composable
fun SectionHeader(text: String, modifier: Modifier = Modifier, trailing: @Composable () -> Unit = {}) {
    Row(
        modifier.fillMaxWidth().background(MaterialTheme.colorScheme.primary.copy(alpha = 0.12f)).padding(horizontal = 12.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Text(text, fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary, modifier = Modifier.weight(1f))
        trailing()
    }
}

/** Header that folds its content away (Jake's R2). 48 dp, title one line, optional progress bar (density spec 8.1, 8.3). */
@Composable
fun CollapsibleHeader(text: String, expanded: Boolean, onToggle: () -> Unit, modifier: Modifier = Modifier, progress: Float? = null,
                      unit: Boolean = false, trailing: @Composable () -> Unit = {}) {
    Column(modifier.fillMaxWidth().background(if (unit) Color(0xFFE1E2E8) else MaterialTheme.colorScheme.primary.copy(alpha = 0.12f)).clickable(onClick = onToggle)) {
        Row(Modifier.fillMaxWidth().heightIn(min = 48.dp).padding(end = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.width(40.dp), contentAlignment = Alignment.Center) {
                Icon(if (expanded) Icons.Default.ExpandMore else Icons.AutoMirrored.Filled.KeyboardArrowRight, if (expanded) "Collapse" else "Expand",
                    tint = if (unit) MaterialTheme.colorScheme.onSurfaceVariant else MaterialTheme.colorScheme.primary)
            }
            if (unit) Text(text.uppercase(), fontSize = 13.sp, fontWeight = FontWeight.Medium, letterSpacing = 0.5.sp, color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            else Text(text, fontSize = 15.sp, lineHeight = 20.sp, fontWeight = FontWeight.SemiBold, color = MaterialTheme.colorScheme.primary,
                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f))
            trailing()
        }
        if (progress != null) Row(Modifier.fillMaxWidth().height(2.dp)) {
            val pr = progress.coerceIn(0f, 1f)
            if (pr > 0f) Box(Modifier.weight(pr).fillMaxHeight().background(MaterialTheme.colorScheme.primary))
            if (pr < 1f) Box(Modifier.weight(1f - pr).fillMaxHeight().background(Color(0xFFC4C6D0)))
        }
    }
}

/** Collapsed header ids, kept across rotation. */
@Composable
fun rememberCollapsed(key: String = ""): androidx.compose.runtime.snapshots.SnapshotStateList<String> =
    androidx.compose.runtime.saveable.rememberSaveable(key, saver = androidx.compose.runtime.saveable.listSaver(
        save = { it.toList() }, restore = { androidx.compose.runtime.mutableStateListOf<String>().apply { addAll(it) } })) {
        androidx.compose.runtime.mutableStateListOf()
    }

@Composable
fun LabelValue(label: String, value: String?) {
    if (value.isNullOrBlank()) return
    Row(Modifier.padding(vertical = 2.dp)) {
        Text(label, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.width(110.dp), fontSize = 14.sp)
        Spacer(Modifier.width(8.dp))
        Text(value, fontSize = 14.sp)
    }
}

fun fmtDate(ms: Long): String = SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.US).format(Date(ms))
fun fmtDay(ms: Long): String = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date(ms))

fun modeTitle(mode: String) = when (mode) {
    "troubleshooting" -> "Troubleshooting"; "comprehensive" -> "Comprehensive"; "operational" -> "Operational"
    else -> mode.replaceFirstChar { it.uppercase() }
}

val MODE_ORDER = listOf("troubleshooting", "comprehensive", "operational")

fun equipmentLabel(type: String): String = type.split('_').joinToString(" ") { w ->
    when (w) { "rtu" -> "RTU"; "ac" -> "AC"; "crac" -> "CRAC"; "crah" -> "CRAH"; "ahu" -> "AHU"; "vfd" -> "VFD"; else -> w.replaceFirstChar { it.uppercase() } }
}
