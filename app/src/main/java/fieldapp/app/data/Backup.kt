package fieldapp.app.data

import android.content.Context
import android.content.Intent
import android.database.sqlite.SQLiteDatabase
import android.net.Uri
import java.io.File
import java.io.InputStream
import java.io.OutputStream
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import fieldapp.app.ui.PhotoFiles
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

/**
 * Whole-app backup (review H1): one .zip with the database file, every photo and the settings.
 *
 *   manifest.json   {"format":"fieldapp.backup","version":1,"dbVersion":N,"createdAt":ms,"photos":n}
 *   field.db        the Room database after a full WAL checkpoint
 *   settings.xml    the settings SharedPreferences file
 *   photos/<name>   photo files (stored by name; PhotoFiles.file() resolves them)
 *
 * Restore replaces the database and settings and adds the photos. It first writes the current data to
 * filesDir/backups/pre-restore-<time>.zip, so a restore can itself be undone. A backup from a newer
 * database version than this app knows is refused (Room cannot migrate down); an older one is migrated
 * by Room on the next start.
 */
object Backup {
    const val FORMAT = "fieldapp.backup"
    private const val DB_NAME = "field.db"
    private const val PREFS_NAME = "settings"

    class BackupError(msg: String) : Exception(msg)

    data class Summary(val dbVersion: Int, val createdAt: Long, val photos: Int)

    private fun dbFile(ctx: Context) = ctx.getDatabasePath(DB_NAME)
    private fun prefsFile(ctx: Context) = File(File(ctx.applicationInfo.dataDir, "shared_prefs"), "$PREFS_NAME.xml")

    fun suggestedName(): String = "fieldapp-backup-" + java.text.SimpleDateFormat("yyyy-MM-dd-HHmm", java.util.Locale.US).format(java.util.Date()) + ".zip"

    /** Write a backup to [out]. Returns the number of photos written. */
    fun export(ctx: Context, db: FieldDb, out: OutputStream): Int {
        db.openHelper.writableDatabase.query("PRAGMA wal_checkpoint(FULL)").use { it.moveToFirst() }
        val version = db.openHelper.readableDatabase.version
        val photos = PhotoFiles.dir(ctx).listFiles()?.filter { it.isFile } ?: emptyList()
        ZipOutputStream(out.buffered()).use { z ->
            val manifest = JsonObject(mapOf(
                "format" to JsonPrimitive(FORMAT), "version" to JsonPrimitive(1), "dbVersion" to JsonPrimitive(version),
                "createdAt" to JsonPrimitive(System.currentTimeMillis()), "photos" to JsonPrimitive(photos.size),
            ))
            z.putNextEntry(ZipEntry("manifest.json")); z.write(manifest.toString().toByteArray()); z.closeEntry()
            z.putNextEntry(ZipEntry(DB_NAME)); dbFile(ctx).inputStream().use { it.copyTo(z) }; z.closeEntry()
            prefsFile(ctx).takeIf { it.exists() }?.let { f -> z.putNextEntry(ZipEntry("settings.xml")); f.inputStream().use { it.copyTo(z) }; z.closeEntry() }
            for (p in photos) { z.putNextEntry(ZipEntry("photos/" + p.name)); p.inputStream().use { it.copyTo(z) }; z.closeEntry() }
        }
        return photos.size
    }

    fun exportTo(ctx: Context, db: FieldDb, uri: Uri): Int =
        (ctx.contentResolver.openOutputStream(uri, "wt") ?: throw BackupError("Could not open the file to write.")).use { export(ctx, db, it) }

    /** Unpack and check a backup into a fresh staging folder. Only the known entry names are accepted. */
    private fun stage(ctx: Context, input: InputStream): Pair<File, Summary> {
        val dir = File(ctx.cacheDir, "restore-staging").apply { deleteRecursively(); mkdirs() }
        val photosDir = File(dir, "photos").apply { mkdirs() }
        val safeName = Regex("[A-Za-z0-9._-]+")
        ZipInputStream(input.buffered()).use { z ->
            while (true) {
                val e = z.nextEntry ?: break
                if (e.isDirectory) continue
                val target = when {
                    e.name == "manifest.json" || e.name == DB_NAME || e.name == "settings.xml" -> File(dir, e.name)
                    e.name.startsWith("photos/") && safeName.matches(e.name.removePrefix("photos/")) -> File(photosDir, e.name.removePrefix("photos/"))
                    else -> null // unknown or unsafe entry name: skipped
                }
                target?.outputStream()?.use { z.copyTo(it) }
            }
        }
        val mf = File(dir, "manifest.json")
        if (!mf.exists() || !File(dir, DB_NAME).exists()) throw BackupError("This is not a field app backup (no manifest or database).")
        val m = try { Json.parseToJsonElement(mf.readText()).jsonObject } catch (e: Exception) { throw BackupError("The backup manifest is damaged.") }
        if (m["format"]?.jsonPrimitive?.content != FORMAT) throw BackupError("This is not a field app backup.")
        val fileVersion = SQLiteDatabase.openDatabase(File(dir, DB_NAME).path, null, SQLiteDatabase.OPEN_READONLY).use { it.version }
        val s = Summary(fileVersion, m["createdAt"]?.jsonPrimitive?.content?.toLongOrNull() ?: 0L, photosDir.listFiles()?.size ?: 0)
        return dir to s
    }

    /**
     * Restore from [uri]: checks it, saves the current data to filesDir/backups, swaps in the backup and
     * restarts the app. Throws [BackupError] (nothing changed) if the file is not usable.
     */
    fun restoreFrom(ctx: Context, db: FieldDb, uri: Uri) {
        val (dir, s) = (ctx.contentResolver.openInputStream(uri) ?: throw BackupError("Could not open the file.")).use { stage(ctx, it) }
        val current = db.openHelper.readableDatabase.version
        if (s.dbVersion > current) throw BackupError("This backup is from a newer app version (database v${s.dbVersion}, this app v$current). Update the app first.")
        // keep the current data, so the restore can be undone
        val keep = File(ctx.filesDir, "backups").apply { mkdirs() }
        File(keep, "pre-restore-" + System.currentTimeMillis() + ".zip").outputStream().use { export(ctx, db, it) }
        db.close()
        val target = dbFile(ctx)
        File(dir, DB_NAME).copyTo(target, overwrite = true)
        // the old WAL/SHM belong to the replaced database; left in place SQLite would replay them onto the backup
        File(target.path + "-wal").delete(); File(target.path + "-shm").delete()
        File(dir, "settings.xml").takeIf { it.exists() }?.copyTo(prefsFile(ctx), overwrite = true)
        val photos = PhotoFiles.dir(ctx)
        File(dir, "photos").listFiles()?.forEach { f -> val t = File(photos, f.name); if (!t.exists()) f.copyTo(t) }
        dir.deleteRecursively()
        restart(ctx)
    }

    /** Previous-state backups written before each restore. */
    fun preRestoreFiles(ctx: Context): List<File> =
        File(ctx.filesDir, "backups").listFiles()?.filter { it.name.endsWith(".zip") }?.sortedByDescending { it.lastModified() } ?: emptyList()

    fun restoreFromFile(ctx: Context, db: FieldDb, f: File) = restoreFrom(ctx, db, Uri.fromFile(f))

    private fun restart(ctx: Context) {
        val i = ctx.packageManager.getLaunchIntentForPackage(ctx.packageName)!!.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
        ctx.startActivity(i)
        Runtime.getRuntime().exit(0)
    }
}
