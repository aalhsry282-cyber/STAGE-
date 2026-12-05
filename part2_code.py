import os

def w_txt(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(c.strip() + "\n")

STAFF_RAW = """
اسامة عبد العزيز الحصري|ثابت|صباحي جمعة-سبت|ص|1,2,3,6,7,8,9,10,13,14,15,16,17,20,21,22,23,24,27,28,29,30,31
إليال سائر العلي|ثابت|صباحي أحد-اثنين|ص|1,2,3,4,5,8,9,10,11,12,15,16,17,18,19,22,23,24,25,26,29,30,31
اية عقل حسن / عناية|فرق|الأحد + الأربعاء 9+16+23|24|6,13,20,27,9,16,23
اسيل زهير راشد|فرق|الأحد + الأربعاء 16+23+30|24|6,13,20,27,16,23,30
ميرا رامز سليم|فرق|الأحد + الأربعاء 16+23+30|24|6,13,20,27,16,23,30
يمامة محمود شريتح|فرق|الأحد + الجمعة 11+18+25|24|6,13,20,27,11,18,25
حسن سعيد راشد|فرق|الأحد + الأربعاء 16+23+30|24|6,13,20,27,16,23,30
احمد رامز سليم|فرق|الأحد + الأربعاء 16+23+30|24|6,13,20,27,16,23,30
محمد لامع صقر|فرق|الأحد + الأربعاء 16+23+30|24|6,13,20,27,16,23,30
مايا جوهر شحادة|فرق|الاثنين + السبت 12+19+26|24|7,14,21,28,12,19,26
يارا موسى بلال / عناية|فرق|الاثنين + الخميس 3+17+31|24|7,14,21,28,3,17,31
ريم موسى حسين|فرق|الاثنين + الخميس 3+17+31|24|7,14,21,28,3,17,31
مايا توفيق قبوي|فرق|الاثنين + الخميس 17+24+31|24|7,14,21,28,17,24,31
نغم رياض درويش|فرق|الاثنين + الخميس 3+17+31|24|7,14,21,28,3,17,31
محمد يوسف بدر|فرق|الاثنين + الجمعة 11+18+25|24|7,14,21,28,11,18,25
راغب جوزيف عبود|فرق|الاثنين + الخميس 3+10+17|24|7,14,21,28,3,10,17
احمد يوسف سالم|فرق|الاثنين + الخميس 10+17+24|24|7,14,21,28,10,17,24
مديحة صالح اليوسف / عناية|فرق|الثلاثاء + السبت 12+19+26|24|1,8,22,29,12,19,26
رهام محمود حنجور|فرق|الثلاثاء + الأحد 20+27|24|1,8,15,22,29,20,27
علا محمود عباس|فرق|الثلاثاء + الأحد 6+13|24|1,8,15,22,29,6,13
ديمة علي الزغبي|فرق|الثلاثاء + الأحد 20+27|24|1,8,15,22,29,20,27
بسام عبدو موسى|فرق|الثلاثاء + السبت 12+19|24|1,8,15,22,29,12,19
دانيال محمد يزبك|فرق|الثلاثاء + السبت 5+19|24|1,8,15,22,29,5,19
اياد احمد بدور|فرق|الثلاثاء + الجمعة 4+18|24|1,8,15,22,29,4,18
هبة محمد رابعة / عناية|فرق|الأربعاء + السبت 12+26|24|2,9,16,23,30,12,26
هاني احمد العلي|فرق|الأربعاء + الأحد 6+20|24|2,9,16,23,30,6,20
علي محمد خالوصي|فرق|الأربعاء + الأحد 13+27|24|2,9,16,23,30,13,27
زينب صدوح يوسف|فرق|الخميس + السبت 5+19|24|3,10,17,24,31,5,19
هنادي سليمان سليمان|فرق|الخميس + الاثنين 7+21|24|3,10,17,24,31,7,21
رغد خضر غانم / عناية|فرق|الخميس + الأحد 6+27|24|3,10,17,24,31,6,27
اسراء يوسف ماضي|فرق|الخميس + الاثنين 14+28|24|3,10,17,24,31,14,28
مرام احمد فرحة|فرق|الخميس + الاثنين 14+21|24|3,10,17,24,31,14,21
علي محمد المحمد|فرق|الخميس + الاثنين 7+21|24|3,10,17,24,31,7,21
احمد بهجت سليم|فرق|الخميس + الاثنين 14+28|24|3,10,17,24,31,14,28
ابراهيم محمد خضر|فرق|الخميس + الأحد 13+20+27|24|3,10,17,24,31,13,20,27
هبة الله اسماعيل شحادة / عناية|فرق|الجمعة + الاثنين 7+21+28|24|4,11,18,25,7,21,28
منى محمد عبدالله|فرق|الجمعة + الأربعاء 2+9+16|24|4,11,18,25,2,9,16
مايا طالب سلامة|فرق|الجمعة + الأربعاء 2+9+23|24|4,11,18,25,2,9,23
سها حسين صالح|فرق|الجمعة + الأربعاء 16+23+30|24|4,11,18,25,16,23,30
مرام مسلم السليم|فرق|الجمعة + الأربعاء 2+9+16|24|4,11,18,25,2,9,16
جعفر علي حبيب|فرق|الجمعة + الثلاثاء 1+15+22|24|4,11,18,25,1,15,22
يوسف عفيف زغور|فرق|الجمعة + الاثنين 14+21+28|24|4,11,18,25,14,21,28
علي احمد سليمان|فرق|الجمعة + الأربعاء 2+9+23|24|4,11,18,25,2,9,23
ندى عبد الكريم خليل / عناية|فرق|السبت + الخميس 3+17+24|24|5,12,19,26,3,17,24
لبنى احمد شحادة|فرق|السبت + الثلاثاء 1+15+22|24|5,12,19,26,1,15,22
وفاء غازي عباس|فرق|السبت + الثلاثاء 1+15+29|24|5,12,19,26,1,15,29
زينب محمد عباس|فرق|السبت + الثلاثاء 8+22+29|24|5,12,19,26,8,22,29
وسام سفير سليمان|فرق|السبت + الثلاثاء 1+15+29|24|5,12,19,26,1,15,29
وسام سمير السيد|فرق|السبت + الأربعاء 2+9+16|24|5,12,19,26,2,9,16
سليمان محمد درباس|فرق|السبت + الثلاثاء 8+22+29|24|5,12,19,26,8,22,29
"""

kotlin_entries = []
for line in STAFF_RAW.strip().splitlines():
    parts = line.split("|")
    if len(parts) == 5:
        n, cat, note, code, days = parts
        kotlin_entries.append(f'        SeedStaff("{n}", "{cat}", "{note}", listOf({days}), "{code}")')

seed_list_str = ",\n".join(kotlin_entries)

w_txt("app/src/main/java/com/talkalakh/stage/Database.kt", f"""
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

@Entity(tableName = "shifts", primaryKeys = ["staffId", "yearMonth", "dayOfMonth"])
data class ShiftEntity(
    val staffId: Int,
    val yearMonth: String,
    val dayOfMonth: Int,
    val shiftCode: String
)

@Dao
interface StageDao {{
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
}}

@Database(entities = [StaffEntity::class, ShiftEntity::class], version = 1, exportSchema = false)
abstract class StageDatabase : RoomDatabase() {{
    abstract fun dao(): StageDao
    companion object {{
        @Volatile private var INSTANCE: StageDatabase? = null
        fun getDatabase(context: Context): StageDatabase {{
            return INSTANCE ?: synchronized(this) {{
                val instance = Room.databaseBuilder(context.applicationContext, StageDatabase::class.java, "stage_emergency_permanent.db").build()
                INSTANCE = instance
                instance
            }}
        }}
    }}
}}

object InitialDataSeeder {{
    data class SeedStaff(val name: String, val cat: String, val note: String, val decDays: List<Int>, val code: String = "24")
    val initialList = listOf(
{seed_list_str}
    )
    suspend fun seedIfEmpty(dao: StageDao) {{
        if (dao.getAllStaffSync().isEmpty()) {{
            initialList.forEachIndexed {{ index, item ->
                val id = dao.insertStaff(StaffEntity(name = item.name, category = item.cat, fixedDayNote = item.note, sortOrder = index + 1)).toInt()
                item.decDays.forEach {{ day -> dao.upsertShift(ShiftEntity(id, "2026-12", day, item.code)) }}
            }}
        }}
    }}
}}
""")

w_txt("app/src/main/java/com/talkalakh/stage/ExportUtils.kt", """
package com.talkalakh.stage

import android.content.Context
import android.content.Intent
import android.graphics.*
import android.graphics.pdf.PdfDocument
import android.print.*
import android.os.CancellationSignal
import android.os.ParcelFileDescriptor
import androidx.core.content.FileProvider
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream

object ExportUtils {
    fun generateScheduleBitmap(monthTitle: String, daysInMonth: Int, staffList: List<StaffEntity>, shiftsMap: Map<Pair<Int, Int>, String>): Bitmap {
        val nameColW = 360; val countColW = 90; val dayColW = 55; val headerH = 90; val rowH = 48
        val width = nameColW + countColW + (daysInMonth * dayColW) + 40
        val height = headerH + (staffList.size * rowH) + 60
        val bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        canvas.drawColor(Color.WHITE)
        val paint = Paint(Paint.ANTI_ALIAS_FLAG)
        val borderPaint = Paint().apply { color = Color.parseColor("#B0BEC5"); style = Paint.Style.STROKE; strokeWidth = 2f }
        paint.color = Color.parseColor("#0D7377")
        canvas.drawRect(0f, 0f, width.toFloat(), 50f, paint)
        paint.color = Color.WHITE; paint.textSize = 24f; paint.textAlign = Paint.Align.CENTER
        canvas.drawText("STAGE | قسم الإسعاف - مشفى تلكلخ الوطني ($monthTitle)", width / 2f, 34f, paint)
        val startX = width - 20f
        paint.color = Color.parseColor("#E0F2F1")
        canvas.drawRect(20f, 50f, startX, headerH.toFloat(), paint)
        paint.color = Color.parseColor("#004D40"); paint.textSize = 18f; paint.textAlign = Paint.Align.RIGHT
        canvas.drawText("اسم العنصر والتصنيف", startX - 15f, 76f, paint)
        paint.textAlign = Paint.Align.CENTER
        canvas.drawText("العدد", startX - nameColW - (countColW / 2f), 76f, paint)
        for (d in 1..daysInMonth) {
            val cellRight = startX - nameColW - countColW - ((d - 1) * dayColW)
            canvas.drawRect(cellRight - dayColW, 50f, cellRight, headerH.toFloat(), borderPaint)
            canvas.drawText(d.toString(), cellRight - (dayColW / 2f), 76f, paint)
        }
        staffList.forEachIndexed { idx, staff ->
            val top = headerH + (idx * rowH).toFloat(); val bottom = top + rowH
            paint.color = if (staff.category == "ثابت") Color.parseColor("#E3F2FD") else if (idx % 2 == 0) Color.WHITE else Color.parseColor("#F5F7F8")
            canvas.drawRect(20f, top, startX, bottom, paint)
            canvas.drawRect(startX - nameColW, top, startX, bottom, borderPaint)
            paint.color = Color.BLACK; paint.textSize = 16f; paint.textAlign = Paint.Align.RIGHT
            canvas.drawText("${idx + 1}. ${staff.name} [${staff.category}]", startX - 10f, top + 30f, paint)
            var total24 = 0
            for (d in 1..daysInMonth) {
                val code = shiftsMap[Pair(staff.id, d)] ?: ""
