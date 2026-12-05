import os

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# 1. Gradle Root Files
write_file("settings.gradle", """
pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}
rootProject.name = "STAGE"
include ':app'
""")

write_file("build.gradle", """
plugins {
    id 'com.android.application' version '8.2.2' apply false
    id 'org.jetbrains.kotlin.android' version '1.9.22' apply false
    id 'com.google.devtools.ksp' version '1.9.22-1.0.17' apply false
}
""")

write_file("gradle.properties", """
org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
kotlin.code.style=official
""")

# 2. App Build Gradle
write_file("app/build.gradle", """
plugins {
    id 'com.android.application'
    id 'org.jetbrains.kotlin.android'
    id 'com.google.devtools.ksp'
}

android {
    namespace 'com.talkalakh.stage'
    compileSdk 34

    defaultConfig {
        applicationId "com.talkalakh.stage"
        minSdk 24
        targetSdk 34
        versionCode 1
        versionName "1.0"
    }

    buildTypes {
        release {
            minifyEnabled false
        }
    }
    compileOptions {
        sourceCompatibility JavaVersion.VERSION_17
        targetCompatibility JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = '17'
    }
    buildFeatures {
        compose true
    }
    composeOptions {
        kotlinCompilerExtensionVersion '1.5.8'
    }
}

dependencies {
    implementation 'androidx.core:core-ktx:1.12.0'
    implementation 'androidx.lifecycle:lifecycle-runtime-ktx:2.7.0'
    implementation 'androidx.activity:activity-compose:1.8.2'
    implementation platform('androidx.compose:compose-bom:2024.02.00')
    implementation 'androidx.compose.ui:ui'
    implementation 'androidx.compose.ui:ui-graphics'
    implementation 'androidx.compose.material3:material3'
    implementation 'androidx.compose.material:material-icons-extended'
    
    // Room SQLite Permanent Database
    def room_version = "2.6.1"
    implementation "androidx.room:room-runtime:$room_version"
    implementation "androidx.room:room-ktx:$room_version"
    ksp "androidx.room:room-compiler:$room_version"
}
""")

# 3. AndroidManifest.xml
write_file("app/src/main/AndroidManifest.xml", """
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://android.com">
    <application
        android:allowBackup="true"
        android:icon="@drawable/ic_stage_logo"
        android:label="STAGE"
        android:supportsRtl="true"
        android:theme="@android:style/Theme.Material.Light.NoActionBar">
        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <provider
            android:name="androidx.core.content.FileProvider"
            android:authorities="${applicationId}.fileprovider"
            android:exported="false"
            android:grantUriPermissions="true">
            <meta-data
                android:name="android.support.FILE_PROVIDER_PATHS"
                android:resource="@xml/file_paths" />
        </provider>
    </application>
</manifest>
""")

write_file("app/src/main/res/xml/file_paths.xml", """
<?xml version="1.0" encoding="utf-8"?>
<paths>
    <cache-path name="shared_files" path="." />
    <files-path name="backups" path="." />
</paths>
""")

write_file("app/src/main/res/drawable/ic_stage_logo.xml", """
<vector xmlns:android="http://android.com"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="#0D7377" android:pathData="M0,0h108v108h-108z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M48,28h12v52h-12z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M28,48h52v12h-52z"/>
    <path android:fillColor="#FF5252" android:pathData="M20,54 L36,54 L42,40 L50,68 L58,44 L64,54 L88,54" android:strokeWidth="3" android:strokeColor="#FFD54F"/>
</vector>
""")

# 4. Room Database Entities, DAO & Initial Data (All 50 Staff + Dec 2026 Schedule)
write_file("app/src/main/java/com/talkalakh/stage/Database.kt", """
package com.talkalakh.stage

import android.content.Context
import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "staff")
data class StaffEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val name: String,
    val category: String,
    val fixedDayNote: String = "",
    val sortOrder: Int
)

@Entity(
    tableName = "shifts",
    primaryKeys = ["staffId", "yearMonth", "dayOfMonth"]
)
data class ShiftEntity(
    val staffId: Int,
    val yearMonth: String,
    val dayOfMonth: Int,
    val shiftCode: String
)

@Dao
interface StageDao {
    @Query("SELECT * FROM staff ORDER BY sortOrder ASC")
    fun getAllStaff(): Flow<List<StaffEntity>>

    @Query("SELECT * FROM staff ORDER BY sortOrder ASC")
    suspend fun getAllStaffSync(): List<StaffEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertStaff(staff: StaffEntity): Long

    @Update
    suspend fun updateStaff(staff: StaffEntity)

    @Delete
    suspend fun deleteStaff(staff: StaffEntity)

    @Query("SELECT * FROM shifts WHERE yearMonth = :ym")
    fun getShiftsForMonth(ym: String): Flow<List<ShiftEntity>>

    @Query("SELECT * FROM shifts")
    suspend fun getAllShiftsSync(): List<ShiftEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun upsertShift(shift: ShiftEntity)

    @Query("DELETE FROM shifts WHERE staffId = :staffId AND yearMonth = :ym AND dayOfMonth = :day")
    suspend fun deleteShift(staffId: Int, ym: String, day: Int)

    @Query("DELETE FROM staff")
    suspend fun clearStaff()

    @Query("DELETE FROM shifts")
    suspend fun clearShifts()
}

@Database(entities = [StaffEntity::class, ShiftEntity::class], version = 1, exportSchema = false)
abstract class StageDatabase : RoomDatabase() {
    abstract fun dao(): StageDao

    companion object {
        @Volatile private var INSTANCE: StageDatabase? = null

        fun getDatabase(context: Context): StageDatabase {
            return INSTANCE ?: synchronized(this) {
                val instance = Room.databaseBuilder(
                    context.applicationContext,
                    StageDatabase::class.java,
                    "stage_emergency_permanent.db"
                ).build()
                INSTANCE = instance
                instance
            }
        }
    }
}

object InitialDataSeeder {
    data class SeedStaff(val name: String, val cat: String, val note: String, val decDays: List<Int>, val code: String = "24")

    val initialList = listOf(
        SeedStaff("اسامة عبد العزيز الحصري", "ثابت", "صباحي (عطلة جمعة/سبت)", listOf(1,2,3,6,7,8,9,10,13,14,15,16,17,20,21,22,23,24,27,28,29,30,31), "ص"),
        SeedStaff("إليال سائر العلي", "ثابت", "صباحي (عطلة أحد+اثنين)", listOf(1,2,3,4,5,8,9,10,11,12,15,16,17,18,19,22,23,24,25,26,29,30,31), "ص"),
        SeedStaff("اية عقل حسن / عناية", "فرق", "الأحد + الأربعاء 9+16+23", listOf(6,13,20,27, 9,16,23)),
        SeedStaff("اسيل زهير راشد", "فرق", "الأحد + الأربعاء 16+23+30", listOf(6,13,20,27, 16,23,30)),
        SeedStaff("ميرا رامز سليم", "فرق", "الأحد + الأربعاء 16+23+30", listOf(6,13,20,27, 16,23,30)),
        SeedStaff("يمامة محمود شريتح", "فرق", "الأحد + الجمعة 11+18+25", listOf(6,13,20,27, 11,18,25)),
        SeedStaff("حسن سعيد راشد", "فرق", "الأحد + الأربعاء 16+23+30", listOf(6,13,20,27, 16,23,30)),
        SeedStaff("احمد رامز سليم", "فرق", "الأحد + الأربعاء 16+23+30", listOf(6,13,20,27, 16,23,30)),
        SeedStaff("محمد لامع صقر", "فرق", "الأحد + الأربعاء 16+23+30", listOf(6,13,20,27, 16,23,30)),
        SeedStaff("مايا جوهر شحادة", "فرق", "الاثنين + السبت 12+19+26", listOf(7,14,21,28, 12,19,26)),
        SeedStaff("يارا موسى بلال / عناية", "فرق", "الاثنين + الخميس 3+17+31", listOf(7,14,21,28, 3,17,31)),
        SeedStaff("ريم موسى حسين", "فرق", "الاثنين + الخميس 3+17+31", listOf(7,14,21,28, 3,17,31)),
        SeedStaff("مايا توفيق قبوي", "فرق", "الاثنين + الخميس 17+24+31", listOf(7,14,21,28, 17,24,31)),
        SeedStaff("نغم رياض درويش", "فرق", "الاثنين + الخميس 3+17+31", listOf(7,14,21,28, 3,17,31)),
        SeedStaff("محمد يوسف بدر", "فرق", "الاثنين + الجمعة 11+18+25", listOf(7,14,21,28, 11,18,25)),
        SeedStaff("راغب جوزيف عبود", "فرق", "الاثنين + الخميس 3+10+17", listOf(7,14,21,28, 3,10,17)),
        SeedStaff("احمد يوسف سالم", "فرق", "الاثنين + الخميس 10+17+24", listOf(7,14,21,28, 10,17,24)),
        SeedStaff("مديحة صالح اليوسف / عناية", "فرق", "الثلاثاء 1+8+22+29 + السبت 12+19+26", listOf(1,8,22,29, 12,19,26)),
        SeedStaff("رهام محمود حنجور", "فرق", "الثلاثاء + الأحد 20+27", listOf(1,8,15,22,29, 20,27)),
        SeedStaff("علا محمود عباس", "فرق", "الثلاثاء + الأحد 6+13", listOf(1,8,15,22,29, 6,13)),
        SeedStaff("ديمة علي الزغبي", "فرق", "الثلاثاء + الأحد 20+27", listOf(1,8,15,22,29, 20,27)),
        SeedStaff("بسام عبدو موسى", "فرق", "الثلاثاء + السبت 12+19", listOf(1,8,15,22,29, 12,19)),
        SeedStaff("دانيال محمد يزبك", "فرق", "الثلاثاء + السبت 5+19", listOf(1,8,15,22,29, 5,19)),
        SeedStaff("اياد احمد بدور", "فرق", "الثلاثاء + الجمعة 4+18", listOf(1,8,15,22,29, 4,18)),
        SeedStaff("هبة محمد رابعة / عناية", "فرق", "الأربعاء + السبت 12+26", listOf(2,9,16,23,30, 12,26)),
