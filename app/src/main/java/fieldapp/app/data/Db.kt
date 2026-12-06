package fieldapp.app.data

import android.content.Context
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Delete
import androidx.room.Entity
import androidx.room.Index
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.Update
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "site")
data class SiteEntity(
    @PrimaryKey val id: String,
    val name: String,
    val address: String = "",
    val contactName: String = "",
    val contactPhone: String = "",
    val contactEmail: String = "",
    val accessNotes: String = "",
    val notes: String = "",
    val elevationFt: Double? = null,
    val createdAt: Long,
    val updatedAt: Long,
)

/** Current state of a unit. `attrsJson` holds every template asset key not stored in a column. */
@Entity(tableName = "asset", indices = [Index("siteId")])
data class AssetEntity(
    @PrimaryKey val id: String,
    val siteId: String,
    val tag: String = "",
    val templateId: String,
    val equipmentType: String = "",
    val make: String = "",
    val model: String = "",
    val serial: String = "",
    val refrigerant: String = "",
    val location: String = "",
    val attrsJson: String = "{}",
    val notes: String = "",
    val currentRevision: Int = 1,
    val createdAt: Long,
    val updatedAt: Long,
    /** Template version the attrs were saved under ("" = before v2 of the database: treat as major 1). */
    val templateVersion: String = "",
)

@Entity(tableName = "asset_revision", indices = [Index("assetId")])
data class AssetRevisionEntity(
    @PrimaryKey(autoGenerate = true) val rowId: Long = 0,
    val assetId: String,
    val revision: Int,
    val snapshotJson: String,
    val changedKeys: String,
    val changedAt: Long,
    val reason: String,
)

@Entity(tableName = "check_record", indices = [Index("assetId")])
data class CheckEntity(
    @PrimaryKey val id: String,
    val assetId: String,
    val assetRevision: Int,
    val templateId: String,
    val templateVersion: String,
    /** The base and overlay JSON the check was started with, so later imports never change it. */
    val templateJson: String,
    val overlaysJson: String = "[]",
    val mergeLog: String = "",
    val mode: String,
    val startedAt: Long,
    val completedAt: Long? = null,
    val elevationFt: Double,
    val valuesJson: String = "{}",
    val overridesJson: String = "[]",
    val repeatCountsJson: String = "{}",
    val reportSnapshot: String = "",
    val summary: String = "",
    val topFlags: String = "",
    /** Gauge setting when the check was started (review C2); null = older check, use the current setting. */
    val gaugeReadsLocal: Boolean? = null,
    /** Refrigerant file used when the check was started (review C2); "" = older check, use the library. */
    val refrigerantJson: String = "",
)

@Entity(tableName = "photo", indices = [Index("ownerId")])
data class PhotoEntity(
    @PrimaryKey val id: String,
    val ownerType: String, // site | asset | check
    val ownerId: String,
    val fieldId: String? = null,
    val path: String,
    val takenAt: Long,
    val caption: String = "",
    val ocrText: String = "",
)

/** Imported templates, overlays and refrigerants (bundled files live in assets). */
@Entity(tableName = "library_item")
data class LibraryItemEntity(
    @PrimaryKey val key: String, // kind:id@version
    val kind: String, // template | overlay | refrigerant | references
    val itemId: String,
    val version: String,
    val json: String,
    val importedAt: Long,
    val source: String,
)

@Dao
interface FieldDao {
    @Query("SELECT * FROM site ORDER BY name COLLATE NOCASE") fun sites(): Flow<List<SiteEntity>>
    @Query("SELECT * FROM site WHERE id = :id") fun site(id: String): Flow<SiteEntity?>
    @Query("SELECT * FROM site WHERE id = :id") suspend fun siteNow(id: String): SiteEntity?
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun upsertSite(s: SiteEntity)
    @Delete suspend fun deleteSite(s: SiteEntity)

    @Query("SELECT * FROM asset WHERE siteId = :siteId ORDER BY tag COLLATE NOCASE") fun assets(siteId: String): Flow<List<AssetEntity>>
    @Query("SELECT * FROM asset WHERE id = :id") fun asset(id: String): Flow<AssetEntity?>
    @Query("SELECT * FROM asset WHERE id = :id") suspend fun assetNow(id: String): AssetEntity?
    @Query("SELECT COUNT(*) FROM asset WHERE siteId = :siteId") suspend fun assetCount(siteId: String): Int
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun upsertAsset(a: AssetEntity)
    @Delete suspend fun deleteAsset(a: AssetEntity)

    @Query("SELECT * FROM asset_revision WHERE assetId = :assetId ORDER BY revision DESC") fun revisions(assetId: String): Flow<List<AssetRevisionEntity>>
    @Insert suspend fun insertRevision(r: AssetRevisionEntity)
    @Query("SELECT * FROM asset_revision WHERE assetId = :assetId AND revision = :rev LIMIT 1") suspend fun revision(assetId: String, rev: Int): AssetRevisionEntity?

    @Query("SELECT * FROM check_record WHERE assetId = :assetId ORDER BY startedAt DESC") fun checks(assetId: String): Flow<List<CheckEntity>>
    @Query("SELECT * FROM check_record WHERE id = :id") suspend fun checkNow(id: String): CheckEntity?
    @Query("SELECT MAX(startedAt) FROM check_record WHERE assetId = :assetId") suspend fun lastCheckAt(assetId: String): Long?
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun upsertCheck(c: CheckEntity)
    @Delete suspend fun deleteCheck(c: CheckEntity)
    // Targeted updates, so a late autosave can never roll back the mode, overlays or revision (review H4).
    @Query("UPDATE check_record SET valuesJson = :values, overridesJson = :overrides, repeatCountsJson = :counts, summary = :summary, topFlags = :flags WHERE id = :id")
    suspend fun updateCheckValues(id: String, values: String, overrides: String, counts: String, summary: String, flags: String)
    @Query("UPDATE check_record SET mode = :mode WHERE id = :id") suspend fun updateCheckMode(id: String, mode: String)
    @Query("UPDATE check_record SET overlaysJson = :overlays, mergeLog = :log WHERE id = :id") suspend fun updateCheckOverlays(id: String, overlays: String, log: String)
    @Query("UPDATE check_record SET assetRevision = :rev WHERE id = :id") suspend fun updateCheckRevision(id: String, rev: Int)
    @Query("UPDATE check_record SET completedAt = :at, reportSnapshot = :report WHERE id = :id") suspend fun updateCheckCompleted(id: String, at: Long?, report: String)
    @Query("UPDATE check_record SET assetId = :assetId WHERE id = :id") suspend fun moveCheck(id: String, assetId: String)

    @Query("SELECT * FROM photo WHERE ownerId = :ownerId ORDER BY takenAt DESC") fun photos(ownerId: String): Flow<List<PhotoEntity>>
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun upsertPhoto(p: PhotoEntity)
    @Delete suspend fun deletePhoto(p: PhotoEntity)

    @Query("SELECT * FROM library_item ORDER BY kind, itemId") fun library(): Flow<List<LibraryItemEntity>>
    @Query("SELECT * FROM library_item") suspend fun libraryNow(): List<LibraryItemEntity>
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun upsertLibrary(i: LibraryItemEntity)
    @Delete suspend fun deleteLibrary(i: LibraryItemEntity)
}

@Database(
    entities = [SiteEntity::class, AssetEntity::class, AssetRevisionEntity::class, CheckEntity::class, PhotoEntity::class, LibraryItemEntity::class],
    version = 2,
    exportSchema = true,
)
abstract class FieldDb : RoomDatabase() {
    abstract fun dao(): FieldDao

    companion object {
        /** Never destructive: every version step has a migration (review H2). */
        val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE asset ADD COLUMN templateVersion TEXT NOT NULL DEFAULT ''")
                db.execSQL("ALTER TABLE check_record ADD COLUMN gaugeReadsLocal INTEGER")
                db.execSQL("ALTER TABLE check_record ADD COLUMN refrigerantJson TEXT NOT NULL DEFAULT ''")
            }
        }

        fun create(ctx: Context): FieldDb = Room.databaseBuilder(ctx, FieldDb::class.java, "field.db")
            .addMigrations(MIGRATION_1_2)
            .build()
    }
}
