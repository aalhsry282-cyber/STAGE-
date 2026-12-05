import os

def w_txt(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(c.strip() + "\n")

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
                if (code == "24" || code == "ص") total24++
                val cellRight = startX - nameColW - countColW - ((d - 1) * dayColW)
                canvas.drawRect(cellRight - dayColW, top, cellRight, bottom, borderPaint)
                if (code.isNotEmpty()) {
                    paint.color = when (code) { "24" -> Color.parseColor("#0D7377"); "ص" -> Color.parseColor("#1565C0"); "إجازة" -> Color.parseColor("#C62828"); else -> Color.parseColor("#EF6C00") }
                    paint.textAlign = Paint.Align.CENTER
                    canvas.drawText(code, cellRight - (dayColW / 2f), top + 30f, paint)
                }
            }
            canvas.drawRect(startX - nameColW - countColW, top, startX - nameColW, bottom, borderPaint)
            paint.color = if (total24 == 7) Color.parseColor("#2E7D32") else Color.parseColor("#D84315")
            paint.textAlign = Paint.Align.CENTER
            canvas.drawText(total24.toString(), startX - nameColW - (countColW / 2f), top + 30f, paint)
        }
        return bitmap
    }

    fun shareImageToWhatsApp(context: Context, bitmap: Bitmap) {
        val file = File(context.cacheDir, "STAGE_Schedule.png")
        FileOutputStream(file).use { bitmap.compress(Bitmap.CompressFormat.PNG, 100, it) }
        val uri = FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", file)
        val intent = Intent(Intent.ACTION_SEND).apply { type = "image/png"; putExtra(Intent.EXTRA_STREAM, uri); addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION); setPackage("com.whatsapp") }
        try { context.startActivity(intent) } catch (e: Exception) { intent.setPackage(null); context.startActivity(Intent.createChooser(intent, "مشاركة صورة الجدول")) }
    }

    fun exportAndSharePdf(context: Context, bitmap: Bitmap, monthTitle: String) {
        val pdfDoc = PdfDocument()
        val page = pdfDoc.startPage(PdfDocument.PageInfo.Builder(bitmap.width, bitmap.height, 1).create())
        page.canvas.drawBitmap(bitmap, 0f, 0f, null)
        pdfDoc.finishPage(page)
        val file = File(context.cacheDir, "STAGE_$monthTitle.pdf")
        FileOutputStream(file).use { pdfDoc.writeTo(it) }
        pdfDoc.close()
        val uri = FileProvider.getUriForFile(context, "${context.packageName}.fileprovider", file)
        val intent = Intent(Intent.ACTION_SEND).apply { type = "application/pdf"; putExtra(Intent.EXTRA_STREAM, uri); addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION) }
        context.startActivity(Intent.createChooser(intent, "تصدير ملف PDF"))
    }

    fun printSchedule(context: Context, bitmap: Bitmap) {
        val printManager = context.getSystemService(Context.PRINT_SERVICE) as PrintManager
        printManager.print("STAGE_Print", object : PrintDocumentAdapter() {
            override fun onLayout(o: PrintAttributes?, n: PrintAttributes, c: CancellationSignal?, cb: LayoutResultCallback, e: android.os.Bundle?) {
                cb.onLayoutFinished(PrintDocumentInfo.Builder("STAGE.pdf").setContentType(PrintDocumentInfo.CONTENT_TYPE_DOCUMENT).build(), true)
            }
            override fun onWrite(p: Array<out PageRange>?, dest: ParcelFileDescriptor, c: CancellationSignal?, cb: WriteResultCallback) {
                val pdf = PdfDocument(); val page = pdf.startPage(PdfDocument.PageInfo.Builder(bitmap.width, bitmap.height, 1).create())
                page.canvas.drawBitmap(bitmap, 0f, 0f, null); pdf.finishPage(page)
                FileOutputStream(dest.fileDescriptor).use { pdf.writeTo(it) }; pdf.close(); cb.onWriteFinished(arrayOf(PageRange.ALL_PAGES))
            }
        }, null)
    }

    suspend fun createBackupJson(dao: StageDao): String {
        val root = JSONObject(); val staffArr = JSONArray(); val shiftArr = JSONArray()
        dao.getAllStaffSync().forEach { s -> staffArr.put(JSONObject().apply { put("id", s.id); put("name", s.name); put("category", s.category); put("fixedDayNote", s.fixedDayNote); put("sortOrder", s.sortOrder) }) }
        dao.getAllShiftsSync().forEach { sh -> shiftArr.put(JSONObject().apply { put("staffId", sh.staffId); put("yearMonth", sh.yearMonth); put("dayOfMonth", sh.dayOfMonth); put("shiftCode", sh.shiftCode) }) }
        return root.put("staff", staffArr).put("shifts", shiftArr).toString(2)
    }

    suspend fun restoreBackupJson(dao: StageDao, jsonStr: String) {
        val root = JSONObject(jsonStr); val staffArr = root.getJSONArray("staff"); val shiftArr = root.getJSONArray("shifts")
        dao.clearStaff(); dao.clearShifts()
        for (i in 0 until staffArr.length()) { val o = staffArr.getJSONObject(i); dao.insertStaff(StaffEntity(o.getInt("id"), o.getString("name"), o.getString("category"), o.optString("fixedDayNote"), o.getInt("sortOrder"))) }
        for (i in 0 until shiftArr.length()) { val o = shiftArr.getJSONObject(i); dao.upsertShift(ShiftEntity(o.getInt("staffId"), o.getString("yearMonth"), o.getInt("dayOfMonth"), o.getString("shiftCode"))) }
    }
}
""")

import part4_code
