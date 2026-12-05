import os

def w_txt(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(c.strip() + "\n")

w_txt("app/src/main/java/com/talkalakh/stage/MainActivity.kt", """
package com.talkalakh.stage

import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.launch
import java.util.Calendar

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val db = StageDatabase.getDatabase(this)
        setContent {
            CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl) {
                MaterialTheme(colorScheme = lightColorScheme(primary = Color(0xFF0D7377), background = Color(0xFFF4F7F8), surface = Color.White)) {
                    StageMainScreen(db.dao())
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StageMainScreen(dao: StageDao) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    LaunchedEffect(Unit) { InitialDataSeeder.seedIfEmpty(dao) }
    var currentYear by remember { mutableIntStateOf(2026) }
    var currentMonth by remember { mutableIntStateOf(12) }
    val yearMonthKey = String.format("%04d-%02d", currentYear, currentMonth)
    val staffList by dao.getAllStaff().collectAsState(initial = emptyList())
    val monthShifts by dao.getShiftsForMonth(yearMonthKey).collectAsState(initial = emptyList())
    val shiftsMap = remember(monthShifts) { monthShifts.associate { Pair(it.staffId, it.dayOfMonth) to it.shiftCode } }
    var searchQuery by remember { mutableStateOf("") }
    var cellWidthDp by remember { mutableIntStateOf(46) }
    var editingStaff by remember { mutableStateOf<StaffEntity?>(null) }
    var showAddStaffDialog by remember { mutableStateOf(false) }
    var editingCell by remember { mutableStateOf<Pair<StaffEntity, Int>?>(null) }

    val exportBackupLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        uri?.let { scope.launch { val json = ExportUtils.createBackupJson(dao); context.contentResolver.openOutputStream(it)?.use { out -> out.write(json.toByteArray()) }; Toast.makeText(context, "تم حفظ النسخة الاحتياطية", Toast.LENGTH_SHORT).show() } }
    }
    val importBackupLauncher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        uri?.let { scope.launch { val json = context.contentResolver.openInputStream(it)?.bufferedReader()?.use { r -> r.readText() } ?: ""; if (json.isNotEmpty()) { ExportUtils.restoreBackupJson(dao, json); Toast.makeText(context, "تمت الاستعادة بنجاح", Toast.LENGTH_SHORT).show() } } }
    }
    val arabicMonths = listOf("", "كانون الثاني", "شباط", "آذار", "نيسان", "أيار", "حزيران", "تموز", "آب", "أيلول", "تشرين الأول", "تشرين الثاني", "كانون الأول")
    val daysInMonth = remember(currentYear, currentMonth) { Calendar.getInstance().apply { set(currentYear, currentMonth - 1, 1) }.getActualMaximum(Calendar.DAY_OF_MONTH) }
    val filteredStaff = remember(staffList, searchQuery) { if (searchQuery.isBlank()) staffList else staffList.filter { it.name.contains(searchQuery, ignoreCase = true) || it.fixedDayNote.contains(searchQuery) } }
    val horizontalScrollState = rememberScrollState()

    Scaffold(
        topBar = {
            Column(modifier = Modifier.background(Color(0xFF0D7377)).padding(12.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
                    Box(modifier = Modifier.size(40.dp).clip(CircleShape).background(Color.White), contentAlignment = Alignment.Center) {
                        Icon(Icons.Default.LocalHospital, contentDescription = null, tint = Color(0xFF0D7377), modifier = Modifier.size(26.dp))
                    }
                    Spacer(Modifier.width(10.dp))
                    Column(modifier = Modifier.weight(1f)) {
                        Text("STAGE", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 20.sp)
                        Text("قسم الإسعاف – مشفى تلكلخ الوطني", color = Color(0xFFE0F2F1), fontSize = 12.sp)
                    }
                    IconButton(onClick = { showAddStaffDialog = true }) { Icon(Icons.Default.PersonAdd, contentDescription = null, tint = Color.White) }
                    IconButton(onClick = { ExportUtils.shareImageToWhatsApp(context, ExportUtils.generateScheduleBitmap("${arabicMonths[currentMonth]} $currentYear", daysInMonth, staffList, shiftsMap)) }) { Icon(Icons.Default.Share, contentDescription = null, tint = Color.White) }
                    IconButton(onClick = { ExportUtils.exportAndSharePdf(context, ExportUtils.generateScheduleBitmap("${arabicMonths[currentMonth]} $currentYear", daysInMonth, staffList, shiftsMap), "${arabicMonths[currentMonth]}_$currentYear") }) { Icon(Icons.Default.PictureAsPdf, contentDescription = null, tint = Color.White) }
                    IconButton(onClick = { ExportUtils.printSchedule(context, ExportUtils.generateScheduleBitmap("${arabicMonths[currentMonth]} $currentYear", daysInMonth, staffList, shiftsMap)) }) { Icon(Icons.Default.Print, contentDescription = null, tint = Color.White) }
                }
                Spacer(Modifier.height(8.dp))
                Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
                    IconButton(onClick = { if (currentMonth == 1) { currentMonth = 12; currentYear-- } else currentMonth-- }) { Icon(Icons.Default.ChevronRight, contentDescription = null, tint = Color.White) }
                    Text("${arabicMonths[currentMonth]} $currentYear", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 16.sp, modifier = Modifier.padding(horizontal = 6.dp))
                    IconButton(onClick = { if (currentMonth == 12) { currentMonth = 1; currentYear++ } else currentMonth++ }) { Icon(Icons.Default.ChevronLeft, contentDescription = null, tint = Color.White) }
                    Spacer(Modifier.weight(1f))
                    IconButton(onClick = { if (cellWidthDp > 36) cellWidthDp -= 6 }) { Icon(Icons.Default.ZoomOut, contentDescription = null, tint = Color.White) }
                    IconButton(onClick = { if (cellWidthDp < 75) cellWidthDp += 6 }) { Icon(Icons.Default.ZoomIn, contentDescription = null, tint = Color.White) }
                    IconButton(onClick = { exportBackupLauncher.launch("STAGE_Backup_$yearMonthKey.json") }) { Icon(Icons.Default.Save, contentDescription = null, tint = Color(0xFFFFD54F)) }
                    IconButton(onClick = { importBackupLauncher.launch(arrayOf("application/json")) }) { Icon(Icons.Default.Restore, contentDescription = null, tint = Color(0xFFFFD54F)) }
                }
                OutlinedTextField(
                    value = searchQuery, onValueChange = { searchQuery = it },
                    placeholder = { Text("ابحث عن اسم الممرض...", fontSize = 13.sp) },
                    leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                    trailingIcon = { if (searchQuery.isNotEmpty()) IconButton(onClick = { searchQuery = "" }) { Icon(Icons.Default.Close, contentDescription = null) } },
                    singleLine = true, colors = OutlinedTextFieldDefaults.colors(focusedContainerColor = Color.White, unfocusedContainerColor = Color.White),
                    shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth().height(50.dp)
                )
            }
        }
    ) { padding ->
        Column(modifier = Modifier.padding(padding).fillMaxSize()) {
            Row(modifier = Modifier.background(Color(0xFFE0F2F1)).border(0.5.dp, Color.LightGray)) {
                Box(modifier = Modifier.width(185.dp).height(52.dp).padding(horizontal = 6.dp), contentAlignment = Alignment.CenterStart) {
                    Text("الاسم والتصنيف", fontWeight = FontWeight.Bold, fontSize = 13.sp, color = Color(0xFF004D40))
                }
                Box(modifier = Modifier.width(42.dp).height(52.dp).border(0.5.dp, Color.LightGray), contentAlignment = Alignment.Center) {
                    Text("العدد", fontWeight = FontWeight.Bold, fontSize = 11.sp, color = Color(0xFF004D40))
                }
                Row(modifier = Modifier.horizontalScroll(horizontalScrollState)) {
                    val arabicDays = listOf("", "أحد", "اثنين", "ثلاثاء", "أربعاء", "خميس", "جمعة", "سبت")
                    for (day in 1..daysInMonth) {
                        val cal = Calendar.getInstance().apply { set(currentYear, currentMonth - 1, day) }
                        val dayName = arabicDays[cal.get(Calendar.DAY_OF_WEEK)]
                        val isWeekend = dayName == "جمعة" || dayName == "سبت"
                        Column(
                            modifier = Modifier.width(cellWidthDp.dp).height(52.dp).background(if (isWeekend) Color(0xFFB2DFDB) else Color.Transparent).border(0.5.dp, Color.LightGray),
                            horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center
                        ) {
                            Text(day.toString(), fontWeight = FontWeight.Bold, fontSize = 13.sp, color = Color(0xFF004D40))
                            Text(dayName, fontSize = 10.sp, color = Color.DarkGray)
                        }
                    }
                }
            }
            LazyColumn(modifier = Modifier.fillMaxSize()) {
                itemsIndexed(filteredStaff, key = { _, item -> item.id }) { index, staff ->
                    val totalShifts = (1..daysInMonth).count { d -> val c = shiftsMap[Pair(staff.id, d)]; c == "24" || c == "ص" }
                    val isFixed = staff.category == "ثابت"
                    val rowBg = if (isFixed) Color(0xFFE3F2FD) else if (index % 2 == 0) Color.White else Color(0xFFF9FBFB)
                    Row(modifier = Modifier.background(rowBg).border(0.5.dp, Color(0xFFE0E0E0)), verticalAlignment = Alignment.CenterVertically) {
                        Row(modifier = Modifier.width(185.dp).height(58.dp).padding(horizontal = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text("${index + 1}. ${staff.name}", fontWeight = FontWeight.SemiBold, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Surface(
                                        color = if (isFixed) Color(0xFF1565C0) else Color(0xFF00897B), shape = RoundedCornerShape(4.dp),
                                        modifier = Modifier.clickable { scope.launch { dao.updateStaff(staff.copy(category = if (isFixed) "فرق" else "ثابت")) } }
                                    ) { Text(staff.category, color = Color.White, fontSize = 9.sp, modifier = Modifier.padding(horizontal = 5.dp, vertical = 1.dp)) }
                                    if (staff.fixedDayNote.isNotEmpty()) { Spacer(Modifier.width(4.dp)); Text(staff.fixedDayNote, fontSize = 9.sp, color = Color.Gray, maxLines = 1, overflow = TextOverflow.Ellipsis) }
                                }
                            }
                            IconButton(onClick = { editingStaff = staff }, modifier = Modifier.size(28.dp)) { Icon(Icons.Default.Edit, contentDescription = null, tint = Color(0xFF0D7377), modifier = Modifier.size(16.dp)) }
                        }
                        Box(
                            modifier = Modifier.width(42.dp).height(58.dp).background(if (totalShifts == 7) Color(0xFFE8F5E9) else Color(0xFFFFF3E0)).border(0.5.dp, Color(0xFFE0E0E0)),
                            contentAlignment = Alignment.Center
                        ) { Text("$totalShifts", fontWeight = FontWeight.Bold, fontSize = 13.sp, color = if (totalShifts == 7) Color(0xFF2E7D32) else Color(0xFFE65100)) }
                        Row(modifier = Modifier.horizontalScroll(horizontalScrollState)) {
                            for (day in 1..daysInMonth) {
                                val code = shiftsMap[Pair(staff.id, day)] ?: ""
                                val cellColor = when (code) { "24" -> Color(0xFF0D7377); "ص" -> Color(0xFF1565C0); "استراحة" -> Color(0xFFFFB300); "إجازة" -> Color(0xFFE53935); "" -> Color.Transparent; else -> Color(0xFF5E35B1) }
                                Box(modifier = Modifier.width(cellWidthDp.dp).height(58.dp).border(0.5.dp, Color(0xFFE0E0E0)).clickable { editingCell = Pair(staff, day) }.padding(3.dp), contentAlignment = Alignment.Center) {
                                    if (code.isNotEmpty()) {
                                        Box(modifier = Modifier.fillMaxSize().clip(RoundedCornerShape(6.dp)).background(cellColor), contentAlignment = Alignment.Center) {
                                            Text(code, color = Color.White, fontWeight = FontWeight.Bold, fontSize = if (code.length > 3) 9.sp else 12.sp, textAlign = TextAlign.Center)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    editingCell?.let { (staff, day) ->
        var customCode by remember { mutableStateOf(shiftsMap[Pair(staff.id, day)] ?: "") }
        AlertDialog(
            onDismissRequest = { editingCell = null },
            title = { Text("${staff.name} - يوم $day $yearMonthKey", fontSize = 16.sp, fontWeight = FontWeight.Bold) },
            text = {
                Column {
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.fillMaxWidth()) {
                        listOf("24", "ص", "استراحة", "إجازة").forEach { preset ->
                            Button(onClick = { scope.launch { dao.upsertShift(ShiftEntity(staff.id, yearMonthKey, day, preset)) }; editingCell = null }, contentPadding = PaddingValues(horizontal = 8.dp), modifier = Modifier.weight(1f)) { Text(preset, fontSize = 11.sp) }
                        }
                    }
                    Spacer(Modifier.height(10.dp))
                    OutlinedTextField(value = customCode, onValueChange = { customCode = it }, label = { Text("رمز مخصص") }, singleLine = true, modifier = Modifier.fillMaxWidth())
                }
            },
            confirmButton = { Button(onClick = { scope.launch { if (customCode.isBlank()) dao.deleteShift(staff.id, yearMonthKey, day) else dao.upsertShift(ShiftEntity(staff.id, yearMonthKey, day, customCode.trim())) }; editingCell = null }) { Text("حفظ") } },
            dismissButton = { TextButton(onClick = { scope.launch { dao.deleteShift(staff.id, yearMonthKey, day) }; editingCell = null }) { Text("مسح", color = Color.Red) } }
        )
    }

    editingStaff?.let { staff ->
        var newName by remember { mutableStateOf(staff.name) }
        var newCat by remember { mutableStateOf(staff.category) }
        var newNote by remember { mutableStateOf(staff.fixedDayNote) }
        AlertDialog(
            onDismissRequest = { editingStaff = null },
            title = { Text("تعديل بيانات العنصر") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(value = newName, onValueChange = { newName = it }, label = { Text("الاسم الكامل") })
                    OutlinedTextField(value = newNote, onValueChange = { newNote = it }, label = { Text("ملاحظة الثابت والفرق") })
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        FilterChip(selected = newCat == "ثابت", onClick = { newCat = "ثابت" }, label = { Text("دوام ثابت") })
                        Spacer(Modifier.width(8.dp))
                        FilterChip(selected = newCat == "فرق", onClick = { newCat = "فرق" }, label = { Text("فرق") })
                    }
                }
            },
            confirmButton = { Button(onClick = { if (newName.isNotBlank()) scope.launch { dao.updateStaff(staff.copy(name = newName.trim(), category = newCat, fixedDayNote = newNote.trim())) }; editingStaff = null }) { Text("حفظ") } },
            dismissButton = { TextButton(onClick = { scope.launch { dao.deleteStaff(staff) }; editingStaff = null }) { Text("حذف", color = Color.Red) } }
        )
    }

    if (showAddStaffDialog) {
        var name by remember { mutableStateOf("") }
        var cat by remember { mutableStateOf("فرق") }
        var note by remember { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { showAddStaffDialog = false },
            title = { Text("إضافة عنصر جديد") },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(value = name, onValueChange = { name = it }, label = { Text("الاسم الكامل") })
                    OutlinedTextField(value = note, onValueChange = { note = it }, label = { Text("ملاحظة الأيام") })
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        FilterChip(selected = cat == "ثابت", onClick = { cat = "ثابت" }, label = { Text("دوام ثابت") })
                        Spacer(Modifier.width(8.dp))
                        FilterChip(selected = cat == "فرق", onClick = { cat = "فرق" }, label = { Text("فرق") })
                    }
                }
            },
            confirmButton = { Button(onClick = { if (name.isNotBlank()) scope.launch { dao.insertStaff(StaffEntity(name = name.trim(), category = cat, fixedDayNote = note.trim(), sortOrder = staffList.size + 1)) }; showAddStaffDialog = false }) { Text("إضافة") } },
            dismissButton = { TextButton(onClick = { showAddStaffDialog = false }) { Text("إلغاء") } }
        )
    }
}
""")
