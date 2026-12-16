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
import androidx.compose.material.icons.filled.PhotoLibrary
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
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import coil.request.ImageRequest
import coil.size.Size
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
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlinx.coroutines.suspendCancellableCoroutine
import java.io.File
import kotlin.coroutines.resume

object PhotoFiles {
    fun dir(ctx: Context): File = File(ctx.filesDir, "photos").apply { mkdirs() }
    fun newFile(ctx: Context): File = File(dir(ctx), "${newId()}.jpg")
    /** Photos are stored by file name (relative), so a backup restores on another phone; older rows hold absolute paths. */
    fun file(ctx: Context, path: String): File = if (path.startsWith("/")) File(path).let { if (it.exists()) it else File(dir(ctx), it.name) } else File(dir(ctx), path)
    /**
     * Copies a picked gallery image into app storage, so it survives the original being deleted and goes into backups.
     * JPEGs are copied byte for byte (EXIF orientation and date kept). Other formats (HEIC, PNG, WebP) are decoded
     * upright and saved as JPEG, long side capped at 4096 px. Returns null if the image can't be read.
     */
    suspend fun importFromGallery(ctx: Context, src: Uri): File? = withContext(Dispatchers.IO) {
        val f = newFile(ctx)
        try {
            val mime = ctx.contentResolver.getType(src) ?: ""
            if (mime == "image/jpeg" || mime == "image/jpg") {
                ctx.contentResolver.openInputStream(src)?.use { inp -> f.outputStream().use { inp.copyTo(it) } } ?: return@withContext null
            } else {
                val bmp = decodeUpright(ctx, src, 4096) ?: return@withContext null
                f.outputStream().use { bmp.compress(android.graphics.Bitmap.CompressFormat.JPEG, 92, it) }
                bmp.recycle()
            }
            if (f.length() > 0) f else { f.delete(); null }
        } catch (e: Exception) {
            f.delete(); null
        }
    }

    private fun decodeUpright(ctx: Context, src: Uri, maxSide: Int): android.graphics.Bitmap? =
        if (android.os.Build.VERSION.SDK_INT >= 28) {
            // ImageDecoder applies EXIF rotation and reads HEIF.
            android.graphics.ImageDecoder.decodeBitmap(android.graphics.ImageDecoder.createSource(ctx.contentResolver, src)) { dec, info, _ ->
                val w = info.size.width; val h = info.size.height
                val long = maxOf(w, h)
                if (long > maxSide) dec.setTargetSize(w * maxSide / long, h * maxSide / long)
                dec.allocator = android.graphics.ImageDecoder.ALLOCATOR_SOFTWARE
            }
        } else {
            val bounds = android.graphics.BitmapFactory.Options().apply { inJustDecodeBounds = true }
            ctx.contentResolver.openInputStream(src)?.use { android.graphics.BitmapFactory.decodeStream(it, null, bounds) }
            var sample = 1
            while (maxOf(bounds.outWidth, bounds.outHeight) / sample > maxSide) sample *= 2
            ctx.contentResolver.openInputStream(src)?.use {
                android.graphics.BitmapFactory.decodeStream(it, null, android.graphics.BitmapFactory.Options().apply { inSampleSize = sample })
            }
        }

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
    // Saved across rotation and process death while the camera app is open (review H3).
    var pending by rememberSaveable { mutableStateOf<String?>(null) }
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { ok ->
        val f = pending?.let { File(it) }
        if (ok && f != null && f.exists() && f.length() > 0) onPhoto(f) else f?.delete()
        pending = null
    }
    return {
        val f = PhotoFiles.newFile(ctx)
        pending = f.absolutePath
        launcher.launch(PhotoFiles.uriFor(ctx, f))
    }
}

/**
 * Remembers a gallery launcher (system photo picker; no storage permission needed). Each picked image is copied into
 * app storage and handed back. [multiple] = false for data-tag strips, where each photo is OCR'd into the form.
 */
@Composable
fun rememberGallery(multiple: Boolean, onPhoto: suspend (File) -> Unit): () -> Unit {
    val ctx = LocalContext.current
    val scope = rememberCoroutineScope()
    fun handle(uris: List<Uri>) = scope.launch {
        var failed = 0
        for (u in uris) { val f = PhotoFiles.importFromGallery(ctx, u); if (f != null) onPhoto(f) else failed++ }
        if (failed > 0) android.widget.Toast.makeText(ctx, "Couldn't read $failed of ${uris.size} picked image(s).", android.widget.Toast.LENGTH_LONG).show()
    }
    val many = rememberLauncherForActivityResult(ActivityResultContracts.PickMultipleVisualMedia(20)) { handle(it) }
    val one = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { u -> if (u != null) handle(listOf(u)) }
    val req = androidx.activity.result.PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)
    return { if (multiple) many.launch(req) else one.launch(req) }
}

@Composable
fun PhotoStrip(ownerType: String, ownerId: String, fieldId: String? = null, caption: String = "", onTaken: ((PhotoEntity, File) -> Unit)? = null) {
    val r = repo()
    val ctx = LocalContext.current
    val scope = rememberCoroutineScope()
    val photos by r.dao.photos(ownerId).collectAsState(initial = emptyList())
    val shown = photos.filter { fieldId == null || it.fieldId == fieldId }
    var big by remember { mutableStateOf<PhotoEntity?>(null) }
    suspend fun add(f: File) {
        val p = PhotoEntity(newId(), ownerType, ownerId, fieldId, f.name, now(), caption)
        r.dao.upsertPhoto(p)
        onTaken?.invoke(p, f)
    }
    val camera = rememberCamera { f -> scope.launch { add(f) } }
    val gallery = rememberGallery(multiple = onTaken == null) { f -> add(f) }
    LazyRow(horizontalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
        item {
            Box(Modifier.size(84.dp).clickable { camera() }) {
                Icon(Icons.Default.AddAPhoto, "Take photo", Modifier.size(40.dp).padding(4.dp))
            }
        }
        item {
            Box(Modifier.size(84.dp).clickable { gallery() }) {
                Icon(Icons.Default.PhotoLibrary, "Add from gallery", Modifier.size(40.dp).padding(4.dp))
            }
        }
        items(shown, key = { it.id }) { p ->
            AsyncImage(model = PhotoFiles.file(ctx, p.path), contentDescription = p.caption, contentScale = ContentScale.Crop,
                modifier = Modifier.size(84.dp).clickable { big = p })
        }
    }
    big?.let { p -> PhotoViewer(p, onClose = { big = null }, onDelete = { scope.launch { r.dao.deletePhoto(p); PhotoFiles.file(ctx, p.path).delete(); big = null } }) }
}

/** Full-screen photo with pinch-zoom, pan and double-tap zoom (Jake's R5), OCR text below, delete behind a confirm. */
@Composable
fun PhotoViewer(p: PhotoEntity, onClose: () -> Unit, onDelete: () -> Unit) {
    val ctx = LocalContext.current
    var scale by remember { mutableStateOf(1f) }
    var offset by remember { mutableStateOf(Offset.Zero) }
    var confirm by remember { mutableStateOf(false) }
    var showText by remember { mutableStateOf(false) }
    Dialog(onDismissRequest = onClose, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(Modifier.fillMaxSize(), color = Color.Black) {
            Column(Modifier.fillMaxSize()) {
                Box(Modifier.weight(1f).fillMaxWidth().clipToBounds()
                    .pointerInput(p.id) {
                        detectTapGestures(onDoubleTap = { if (scale > 1.5f) { scale = 1f; offset = Offset.Zero } else scale = 3f })
                    }
                    .pointerInput(p.id) {
                        detectTransformGestures { _, pan, zoom, _ ->
                            scale = (scale * zoom).coerceIn(1f, 8f)
                            offset = if (scale == 1f) Offset.Zero else offset + pan
                        }
                    }) {
                    AsyncImage(
                        model = ImageRequest.Builder(ctx).data(PhotoFiles.file(ctx, p.path)).size(Size.ORIGINAL).build(),
                        contentDescription = p.caption, contentScale = ContentScale.Fit,
                        modifier = Modifier.fillMaxSize().graphicsLayer(scaleX = scale, scaleY = scale, translationX = offset.x, translationY = offset.y),
                    )
                }
                Surface(color = MaterialTheme.colorScheme.surface) {
                    Column(Modifier.fillMaxWidth().padding(8.dp)) {
                        Text(listOf(p.caption, fmtDate(p.takenAt)).filter { it.isNotBlank() }.joinToString(" · "), fontSize = 13.sp)
                        if (showText && p.ocrText.isNotBlank()) Text(p.ocrText, fontSize = 12.sp, modifier = Modifier.heightIn(max = 200.dp).verticalScroll(rememberScrollState()))
                        Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                            if (p.ocrText.isNotBlank()) TextButton(onClick = { showText = !showText }) { Text(if (showText) "Hide text" else "Text read") }
                            TextButton(onClick = { confirm = true }) { Text("Delete") }
                            Spacer(Modifier.weight(1f))
                            TextButton(onClick = onClose) { Text("Close") }
                        }
                    }
                }
            }
        }
    }
    if (confirm) AlertDialog(onDismissRequest = { confirm = false }, title = { Text("Delete this photo?") },
        text = { Text("The photo file is removed from the phone.") },
        confirmButton = { TextButton(onClick = { confirm = false; onDelete() }) { Text("Delete") } },
        dismissButton = { TextButton(onClick = { confirm = false }) { Text("Keep") } })
}
