package fieldapp.app.data

import android.content.Context
import android.content.SharedPreferences
import fieldapp.engine.CheckEngine
import fieldapp.engine.Components
import fieldapp.engine.Refrigerant
import fieldapp.engine.RefrigerantProvider
import fieldapp.engine.ReportBuilder
import fieldapp.engine.ReportHeader
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.SupervisorJob
import fieldapp.engine.Computer
import fieldapp.engine.FieldAppJson
import fieldapp.engine.ImportException
import fieldapp.engine.Overlays
import fieldapp.engine.OverlayStatus
import fieldapp.engine.ReportToggles
import fieldapp.engine.Template
import fieldapp.engine.Validator
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import java.util.UUID
import java.util.zip.ZipInputStream

fun newId(): String = UUID.randomUUID().toString()
fun now(): Long = System.currentTimeMillis()

/** JSON <-> plain values (Double, String, Boolean, List<String>) for check values and asset attrs. */
object Values {
    fun decode(json: String): MutableMap<String, Any?> =
        runCatching { FieldAppJson.parseToJsonElement(json).jsonObject.mapValues { CheckEngine.jsonToAny(it.value) }.toMutableMap() }
            .getOrElse { mutableMapOf() }

    fun encode(m: Map<String, Any?>): String = JsonObject(m.filterValues { it != null }.mapValues { toJson(it.value) }).toString()

    fun toJson(v: Any?): JsonElement = when (v) {
        null -> JsonNull
        is Boolean -> JsonPrimitive(v)
        is Number -> JsonPrimitive(v.toDouble())
        is String -> JsonPrimitive(v)
        is List<*> -> JsonArray(v.map { toJson(it) })
        is Map<*, *> -> JsonObject(v.entries.associate { it.key.toString() to toJson(it.value) })
        else -> JsonPrimitive(v.toString())
    }

    fun decodeList(json: String): List<String> =
        runCatching { (FieldAppJson.parseToJsonElement(json) as JsonArray).map { it.jsonPrimitive.content } }.getOrElse { emptyList() }

    fun encodeList(l: Collection<String>): String = JsonArray(l.map { JsonPrimitive(it) }).toString()

    fun decodeCounts(json: String): MutableMap<String, Int> =
        decode(json).mapNotNull { (k, v) -> CheckEngine.numberOf(v)?.toInt()?.let { k to it } }.toMap().toMutableMap()
}

class Settings(ctx: Context) {
    private val p: SharedPreferences = ctx.getSharedPreferences("settings", Context.MODE_PRIVATE)
    var techName: String
        get() = p.getString("tech_name", "") ?: ""
        set(v) = p.edit().putString("tech_name", v).apply()
    var defaultElevationFt: Double
        get() = p.getFloat("default_elevation_ft", 5000f).toDouble()
        set(v) = p.edit().putFloat("default_elevation_ft", v.toFloat()).apply()
    /** true: gauges read relative to local air pressure (analog and most digital manifolds). */
    var gaugeReadsLocal: Boolean
        get() = p.getBoolean("gauge_reads_local", true)
        set(v) = p.edit().putBoolean("gauge_reads_local", v).apply()
    /** Check screen shows the printable sheet instead of the list (sheet view). */
    var sheetView: Boolean
        get() = p.getBoolean("sheet_view", false)
        set(v) = p.edit().putBoolean("sheet_view", v).apply()
    var ptRefrigerant: String
        get() = p.getString("pt_refrigerant", "R-410A") ?: "R-410A"
        set(v) = p.edit().putString("pt_refrigerant", v).apply()
    var toggles: ReportToggles
        get() = ReportToggles(
            nameDate = p.getBoolean("t_name", true), site = p.getBoolean("t_site", true), asset = p.getBoolean("t_asset", true),
            readings = p.getBoolean("t_read", true), steps = p.getBoolean("t_steps", true), fault = p.getBoolean("t_fault", true),
            causes = p.getBoolean("t_causes", false), flags = p.getBoolean("t_flags2", false),
            nameplate = p.getBoolean("t_nameplate", false), passed = p.getBoolean("t_passed", false),
        )
        set(t) = p.edit().putBoolean("t_name", t.nameDate).putBoolean("t_site", t.site).putBoolean("t_asset", t.asset)
            .putBoolean("t_read", t.readings).putBoolean("t_steps", t.steps).putBoolean("t_fault", t.fault)
            .putBoolean("t_causes", t.causes).putBoolean("t_flags2", t.flags).putBoolean("t_nameplate", t.nameplate)
            .putBoolean("t_passed", t.passed).apply()
}

/** Asset as the engine sees it: columns + attrs. */
fun AssetEntity.engineMap(): Map<String, Any?> {
    val m = Values.decode(attrsJson)
    m["tag"] = tag; m["make"] = make; m["model"] = model; m["serial"] = serial; m["refrigerant"] = refrigerant
    m["equipment_type"] = equipmentType
    return m.filterValues { !CheckEngine.isEmptyValue(it) }
}

val CORE_ASSET_KEYS = setOf("tag", "make", "model", "serial", "refrigerant", "equipment_type")

/** An open check. [assetMap] is the asset revision the check was done against (review C2); [asset] is the asset now. */
data class OpenCheck(
    val entity: CheckEntity,
    val engine: CheckEngine,
    val base: Template,
    val overlays: List<Template>,
    val asset: AssetEntity,
    val assetMap: Map<String, Any?>,
)

class Repo(private val ctx: Context, val db: FieldDb, val library: Library, val settings: Settings) {
    val dao = db.dao()
    /** Outlives screens, so a save started on back or on stop always finishes (review H4). */
    val appScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    suspend fun reloadLibrary() = withContext(Dispatchers.IO) { library.load(dao.libraryNow()) }

    fun computer() = Computer(library.refrigerants, settings.gaugeReadsLocal)

    // ---------------------------------------------------------------- sites
    suspend fun saveSite(s: SiteEntity) = dao.upsertSite(s.copy(updatedAt = now()))

    // ---------------------------------------------------------------- assets
    /** Save an asset; every change creates a revision so old checks keep the nameplate they were done against. */
    suspend fun saveAsset(new: AssetEntity, reason: String): AssetEntity = withContext(Dispatchers.IO) {
        val old = dao.assetNow(new.id)
        val oldMap = old?.engineMap() ?: emptyMap()
        val newMap = new.engineMap()
        val changed = (oldMap.keys + newMap.keys).filter { oldMap[it]?.toString() != newMap[it]?.toString() }
            .plus(if (old != null && old.notes != new.notes) listOf("notes") else emptyList())
            .plus(if (old != null && old.location != new.location) listOf("location") else emptyList())
        if (old != null && changed.isEmpty()) return@withContext old
        val rev = (old?.currentRevision ?: 0) + 1
        val tv = library.template(new.templateId)?.version ?: new.templateVersion
        val saved = new.copy(currentRevision = rev, updatedAt = now(), createdAt = old?.createdAt ?: now(), templateVersion = tv)
        dao.upsertAsset(saved)
        dao.insertRevision(AssetRevisionEntity(assetId = saved.id, revision = rev, snapshotJson = Values.encode(saved.engineMap() + mapOf("location" to saved.location, "notes" to saved.notes)),
            changedKeys = changed.joinToString(", "), changedAt = now(), reason = if (old == null) "created" else reason))
        saved
    }

    /** Set asset keys (columns or attrs) from a check or OCR, with a revision. */
    suspend fun updateAssetKeys(assetId: String, values: Map<String, Any?>, reason: String): AssetEntity? {
        val a = dao.assetNow(assetId) ?: return null
        val attrs = Values.decode(a.attrsJson)
        var n = a
        for ((k, v) in values) {
            val s = v?.let { ReportValue.plain(it) } ?: ""
            when (k) {
                "tag" -> n = n.copy(tag = s); "make" -> n = n.copy(make = s); "model" -> n = n.copy(model = s)
                "serial" -> n = n.copy(serial = s); "refrigerant" -> n = n.copy(refrigerant = s)
                else -> if (v == null) attrs.remove(k) else attrs[k] = v
            }
        }
        return saveAsset(n.copy(attrsJson = Values.encode(attrs)), reason)
    }

    /** Major version the asset's keys were saved under ("" = before database v2: 1). */
    fun savedMajor(a: AssetEntity): Int = a.templateVersion.substringBefore('.').toIntOrNull() ?: 1

    /**
     * An asset saved under an older major version of a template with units is mapped onto the new keys once,
     * as a new revision (phase 3 C3). Keys moved by inference are listed in `_inferred` for the tech to confirm.
     */
    suspend fun migrateIfNeeded(a: AssetEntity): AssetEntity = withContext(Dispatchers.IO) {
        val t = library.template(a.templateId) ?: return@withContext a
        if (!Components.needsMigration(t, savedMajor(a))) return@withContext a
        val m = Components.migrate(t, a.engineMap(), savedMajor(a))
        val attrs = m.asset.filterKeys { it !in CORE_ASSET_KEYS }.toMutableMap()
        if (m.inferred.isNotEmpty()) attrs["_inferred"] = m.inferred
        val n = a.copy(make = m.asset["make"]?.toString() ?: a.make, model = m.asset["model"]?.toString() ?: a.model,
            serial = m.asset["serial"]?.toString() ?: a.serial, attrsJson = Values.encode(attrs), templateVersion = t.version)
        saveAsset(n, "migrated to ${t.id} ${t.version}")
    }

    /** Asset map of a saved revision (without location / notes), or null if the revision row is missing. */
    suspend fun assetAtRevision(assetId: String, rev: Int): Map<String, Any?>? =
        dao.revision(assetId, rev)?.let { Values.decode(it.snapshotJson).apply { remove("location"); remove("notes") } }

    // ---------------------------------------------------------------- checks
    /** Overlays that apply automatically / are offered for an asset (APP-SPEC-phase2 A3). */
    fun overlayChoices(base: Template, asset: AssetEntity): Pair<List<Template>, List<Template>> {
        val all = library.overlaysFor(base)
        val m = asset.engineMap()
        val apply = all.filter { Overlays.status(it, base, m) == OverlayStatus.APPLY }
        val offer = all.filter { Overlays.status(it, base, m) == OverlayStatus.OFFER }
        return apply to offer
    }

    suspend fun createCheck(asset0: AssetEntity, mode: String): String = withContext(Dispatchers.IO) {
        val asset = migrateIfNeeded(asset0)
        val base = library.template(asset.templateId) ?: error("Template ${asset.templateId} not found")
        val (apply, _) = overlayChoices(base, asset)
        val site = dao.siteNow(asset.siteId)
        val elev = site?.elevationFt ?: settings.defaultElevationFt
        // Linked fields are not copied: they read the asset revision until the tech types a value (review WF2).
        val values = mutableMapOf<String, Any?>()
        val refJson = asset.refrigerant.takeIf { it.isNotBlank() }?.let { library.refrigerantJson(it) } ?: ""
        val c = CheckEntity(
            id = newId(), assetId = asset.id, assetRevision = asset.currentRevision, templateId = base.id, templateVersion = base.version,
            templateJson = library.jsonOf(base), overlaysJson = JsonArray(apply.map { FieldAppJson.parseToJsonElement(library.jsonOf(it)) }).toString(),
            mergeLog = Overlays.merge(base, apply).log.joinToString("\n"),
            mode = mode, startedAt = now(), elevationFt = elev, valuesJson = Values.encode(values),
            gaugeReadsLocal = settings.gaugeReadsLocal, refrigerantJson = refJson,
        )
        dao.upsertCheck(c)
        c.id
    }

    suspend fun openCheck(id: String): OpenCheck? = withContext(Dispatchers.IO) {
        val c = dao.checkNow(id) ?: return@withContext null
        val asset = dao.assetNow(c.assetId) ?: return@withContext null
        val base = Template.parse(c.templateJson)
        val ovs = runCatching { (FieldAppJson.parseToJsonElement(c.overlaysJson) as JsonArray).map { Template.parse(it.toString()) } }.getOrElse { emptyList() }
        val merged = Overlays.merge(base, ovs)
        // The nameplate, refrigerant table and gauge setting as they were when the check was done (review C2).
        val am = assetAtRevision(asset.id, c.assetRevision) ?: asset.engineMap()
        val snap = c.refrigerantJson.takeIf { it.isNotBlank() }?.let { j -> runCatching { Refrigerant.parse(j) }.getOrNull() }
        val provider = RefrigerantProvider { id -> if (snap != null && snap.id.equals(id, true)) snap else library.refrigerants.get(id) }
        val comp = Computer(provider, c.gaugeReadsLocal ?: settings.gaugeReadsLocal)
        val engine = CheckEngine(merged.template, am, mapOf("site_elevation_ft" to c.elevationFt),
            Values.decode(c.valuesJson), Values.decodeCounts(c.repeatCountsJson), comp, merged.applied)
        OpenCheck(c, engine, base, merged.applied, asset, am)
    }

    /** Point an old check at the asset as it is now (explicit action on the check screen). */
    suspend fun useCurrentAsset(c: CheckEntity) = withContext(Dispatchers.IO) {
        val a = dao.assetNow(c.assetId) ?: return@withContext
        dao.updateCheckRevision(c.id, a.currentRevision)
    }

    suspend fun setCheckOverlays(c: CheckEntity, overlays: List<Template>): CheckEntity {
        val base = Template.parse(c.templateJson)
        val n = c.copy(overlaysJson = JsonArray(overlays.map { FieldAppJson.parseToJsonElement(library.jsonOf(it)) }).toString(),
            mergeLog = Overlays.merge(base, overlays).log.joinToString("\n"))
        dao.updateCheckOverlays(n.id, n.overlaysJson, n.mergeLog); return n
    }

    /** Report header from the asset revision the check was done against. */
    suspend fun reportHeader(o: OpenCheck): ReportHeader = withContext(Dispatchers.IO) {
        val s = dao.siteNow(o.asset.siteId)
        val m = o.assetMap
        fun str(k: String) = m[k]?.let { ReportValue.plain(it) }
        ReportHeader(settings.techName, fieldappDate(o.entity.startedAt), modeWord(o.entity.mode), s?.name, s?.address,
            str("tag"), o.base.title, str("make"), str("model"), str("serial"),
            str("refrigerant")?.takeIf { o.engine.template.assetFields.any { f -> f.key == "refrigerant" } }, o.entity.elevationFt,
            Components.unitLines(o.engine.template, m))
    }

    suspend fun setCompleted(o: OpenCheck, done: Boolean) = withContext(Dispatchers.IO) {
        val text = if (done) ReportBuilder.build(o.engine, reportHeader(o), settings.toggles) else ""
        dao.updateCheckCompleted(o.entity.id, if (done) now() else null, text)
    }

    suspend fun saveCheck(c: CheckEntity, engine: CheckEngine, overrides: Set<String>) {
        val flags = engine.flags()
        val top = flags.sortedByDescending { it.eval.severity?.ordinal ?: 0 }.take(3).joinToString(", ") { f ->
            (engine.template.fieldById[f.fieldId]?.shortLabel ?: engine.template.fieldById[f.fieldId]?.label ?: f.fieldId) + " " + (f.eval.severity?.word ?: "")
        }
        val summary = engine.get("fd_most_likely")?.toString() ?: (engine.get("complaint")?.toString() ?: "")
        dao.updateCheckValues(c.id, Values.encode(engine.entered), Values.encodeList(overrides), Values.encode(engine.repeatCounts),
            summary.take(120), top)
    }

    // ---------------------------------------------------------------- import (APP-SPEC §12)
    data class ImportResult(val imported: List<String>, val errors: List<String>)

    suspend fun importBytes(name: String, bytes: ByteArray): ImportResult = withContext(Dispatchers.IO) {
        val files = mutableListOf<Pair<String, String>>()
        if (name.endsWith(".zip", true) || (bytes.size > 2 && bytes[0] == 'P'.code.toByte() && bytes[1] == 'K'.code.toByte())) {
            ZipInputStream(bytes.inputStream()).use { z ->
                var e = z.nextEntry
                while (e != null) {
                    if (!e.isDirectory && e.name.endsWith(".json", true) && !e.name.contains("..")) files += e.name to z.readBytes().decodeToString()
                    e = z.nextEntry
                }
            }
        } else files += name to bytes.decodeToString()
        val ok = mutableListOf<String>(); val errs = mutableListOf<String>()
        // References first so templates can cite them.
        val ordered = files.sortedBy { (_, t) -> if (t.contains("\"references\"") && !t.contains("fieldapp.template")) 0 else 1 }
        for ((fname, text) in ordered) {
            val fmt = runCatching { FieldAppJson.parseToJsonElement(text).jsonObject["format"]?.jsonPrimitive?.content }.getOrNull()
            when {
                fmt == "fieldapp.template" -> importTemplate(fname, text, ok, errs)
                fmt == "fieldapp.refrigerant" -> Validator.refrigerant(text).fold(
                    { r -> dao.upsertLibrary(LibraryItemEntity("refrigerant:${r.id}", "refrigerant", r.id, "1.0.0", text, now(), fname)); ok += "Refrigerant ${r.id}" },
                    { e -> errs += "$fname: " + ((e as? ImportException)?.errors?.joinToString("; ") ?: e.message) })
                fmt == null && runCatching { FieldAppJson.parseToJsonElement(text).jsonObject.containsKey("references") }.getOrDefault(false) -> {
                    dao.upsertLibrary(LibraryItemEntity("references:$fname", "references", fname, "1", text, now(), fname)); ok += "References from $fname"
                }
                fmt?.endsWith("index") == true || fmt == "fieldapp.overlay_index" || fmt == "fieldapp.template_index" || fmt == "fieldapp.refrigerant-index" -> {}
                else -> errs += "$fname: unknown format ${fmt ?: "(none)"}"
            }
            library.load(dao.libraryNow())
        }
        ImportResult(ok, errs)
    }

    private suspend fun importTemplate(fname: String, text: String, ok: MutableList<String>, errs: MutableList<String>) {
        val res = Validator.template(text, library.referenceIds().ifEmpty { null })
        val t = res.getOrElse { e -> errs += "$fname: " + ((e as? ImportException)?.errors?.take(20)?.joinToString("; ") ?: e.message); return }
        if (t.isOverlay) {
            val baseId = t.extends!!.substringBefore('@')
            val base = library.template(baseId)
            if (base == null) { errs += "$fname: base template $baseId is not in the library"; return }
            val m = Overlays.merge(base, listOf(t))
            if (m.applied.isEmpty()) { errs += "$fname: ${m.log.joinToString()}"; return }
            val ie = Validator.integrity(m.template, library.referenceIds().ifEmpty { null })
            if (ie.isNotEmpty()) { errs += "$fname (merged onto ${base.id}): " + ie.take(20).joinToString("; "); return }
            dao.upsertLibrary(LibraryItemEntity("overlay:${t.id}@${t.version}", "overlay", t.id, t.version, text, now(), fname))
            ok += "Overlay ${t.title} v${t.version}"
        } else {
            dao.upsertLibrary(LibraryItemEntity("template:${t.id}@${t.version}", "template", t.id, t.version, text, now(), fname))
            ok += "Sheet ${t.title} v${t.version}"
        }
    }
}

fun fieldappDate(ms: Long): String = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm", java.util.Locale.US).format(java.util.Date(ms))
fun modeWord(mode: String) = when (mode) {
    "troubleshooting" -> "Troubleshooting"; "comprehensive" -> "Comprehensive"; "operational" -> "Operational"
    else -> mode.replaceFirstChar { it.uppercase() }
}

object ReportValue {
    fun plain(v: Any): String = when (v) {
        is Double -> if (v == Math.floor(v) && !v.isInfinite()) v.toLong().toString() else v.toString()
        is List<*> -> v.joinToString(", ")
        else -> v.toString()
    }
}
