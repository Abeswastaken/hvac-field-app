package fieldapp.app.ui

import android.content.Context
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AddAPhoto
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.FileProvider
import coil.compose.AsyncImage
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import fieldapp.app.data.PhotoEntity
import fieldapp.app.data.newId
import fieldapp.app.data.now
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import java.io.File
import kotlin.coroutines.resume

object PhotoFiles {
    fun newFile(ctx: Context): File = File(ctx.filesDir, "photos").apply { mkdirs() }.let { File(it, "${newId()}.jpg") }
    fun uriFor(ctx: Context, f: File): Uri = FileProvider.getUriForFile(ctx, ctx.packageName + ".files", f)

    /** On-device OCR (ML Kit, bundled model). Returns "" on failure. */
    suspend fun ocr(ctx: Context, f: File): String = suspendCancellableCoroutine { cont ->
        try {
            val img = InputImage.fromFilePath(ctx, Uri.fromFile(f))
            TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS).process(img)
                .addOnSuccessListener { cont.resume(it.text) }
                .addOnFailureListener { cont.resume("") }
        } catch (e: Exception) {
            cont.resume("")
        }
    }
}

/** Remembers a camera launcher that saves into app storage and hands back the file. */
@Composable
fun rememberCamera(onPhoto: (File) -> Unit): () -> Unit {
    val ctx = LocalContext.current
    var pending by remember { mutableStateOf<File?>(null) }
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { ok ->
        val f = pending
        if (ok && f != null && f.exists() && f.length() > 0) onPhoto(f) else f?.delete()
        pending = null
    }
    return {
        val f = PhotoFiles.newFile(ctx)
        pending = f
        launcher.launch(PhotoFiles.uriFor(ctx, f))
    }
}

@Composable
fun PhotoStrip(ownerType: String, ownerId: String, fieldId: String? = null, caption: String = "", onTaken: ((PhotoEntity, File) -> Unit)? = null) {
    val r = repo()
    val scope = rememberCoroutineScope()
    val photos by r.dao.photos(ownerId).collectAsState(initial = emptyList())
    val shown = photos.filter { fieldId == null || it.fieldId == fieldId }
    var big by remember { mutableStateOf<PhotoEntity?>(null) }
    val camera = rememberCamera { f ->
        scope.launch {
            val p = PhotoEntity(newId(), ownerType, ownerId, fieldId, f.absolutePath, now(), caption)
            r.dao.upsertPhoto(p)
            onTaken?.invoke(p, f)
        }
    }
    LazyRow(horizontalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
        item {
            Box(Modifier.size(84.dp).clickable { camera() }) {
                Icon(Icons.Default.AddAPhoto, "Take photo", Modifier.size(40.dp).padding(4.dp))
            }
        }
        items(shown, key = { it.id }) { p ->
            AsyncImage(model = File(p.path), contentDescription = p.caption, contentScale = ContentScale.Crop,
                modifier = Modifier.size(84.dp).clickable { big = p })
        }
    }
    big?.let { p ->
        AlertDialog(onDismissRequest = { big = null }, confirmButton = { TextButton(onClick = { big = null }) { Text("Close") } },
            dismissButton = {
                IconButton(onClick = { scope.launch { r.dao.deletePhoto(p); big = null } }) { Icon(Icons.Default.Delete, "Delete photo") }
            },
            text = {
                Column {
                    AsyncImage(model = File(p.path), contentDescription = null, modifier = Modifier.fillMaxWidth())
                    Row { Text(listOf(p.caption, fmtDate(p.takenAt)).filter { it.isNotBlank() }.joinToString(" · ")) }
                    if (p.ocrText.isNotBlank()) Text("OCR: " + p.ocrText.take(400))
                }
            })
    }
}
