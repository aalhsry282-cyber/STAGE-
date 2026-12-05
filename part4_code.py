import os
def w_txt(p, c):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(c.strip() + "\n")

c1 = '''package com.talkalakh.stage
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.*
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.*
import androidx.compose.foundation.shape.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.*
import androidx.compose.ui.unit.*
import kotlinx.coroutines.launch
import java.util.Calendar

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val db = StageDatabase.getDatabase(this)
        setContent {
            CompositionLocalProvider(LocalLayoutDirection provides LayoutDirection.Rtl) {
                MaterialTheme(colorScheme = lightColorScheme(primary = Color(0xFF0F766E), background = Color(0xFFF8FAFC), surface = Color.White)) { StageMainScreen(db.dao()) }
            }
        }
    }
}
'''
c2 = '''
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StageMainScreen(dao: StageDao) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
        LaunchedEffect(Unit) {
        if (dao.getAllStaffSync().isEmpty()) { InitialDataSeeder.seedIfEmpty(dao) }
        val currentStaff = dao.getAllStaffSync()
        if (dao.getAllShiftsSync().isEmpty() && currentStaff.size >= InitialDataSeeder.initialList.size) {
            currentStaff.forEachIndexed { idx, staff ->
                InitialDataSeeder.initialList[idx].decDays.forEach { day ->
                    dao.upsertShift(ShiftEntity(staff.id, "2026-12", day, InitialDataSeeder.initialList[idx].code))
                }
            }
        }
    }

        var currentYear by remember { mutableIntStateOf(2026) }
    var currentMonth by remember { mutableIntStateOf(12) }

            
            
        
    
    
    
    var selectedDay by remember { mutableIntStateOf(5) }
    var selectedTab by remember { mutableIntStateOf(0) }
    val yearMonthKey = String.format("%04d-%02d", currentYear, currentMonth)
    val staffList by dao.getAllStaff().collectAsState(initial = emptyList())
    val monthShifts by dao.getShiftsForMonth(yearMonthKey).collectAsState(initial = emptyList())
    val shiftsMap = remember(monthShifts) { monthShifts.associate { Pair(it.staffId, it.dayOfMonth) to it.shiftCode } }
    var searchQuery by remember { mutableStateOf("") }
    var editingStaff by remember { mutableStateOf<StaffEntity?>(null) }
    var showAddStaffDialog by remember { mutableStateOf(false) }
    var editingCell by remember { mutableStateOf<Pair<StaffEntity, Int>?>(null) }
    val exportBackupLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri -> uri?.let { scope.launch { val json = ExportUtils.createBackupJson(dao); context.contentResolver.openOutputStream(it)?.use { out -> out.write(json.toByteArray()) }; Toast.makeText(context, "تم التصدير", Toast.LENGTH_SHORT).show() } } }
    val importBackupLauncher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> uri?.let { scope.launch { val json = context.contentResolver.openInputStream(it)?.bufferedReader()?.use { r -> r.readText() } ?: ""; if (json.isNotEmpty()) { ExportUtils.restoreBackupJson(dao, json); Toast.makeText(context, "تم الاستيراد", Toast.LENGTH_SHORT).show() } } } }
    val arabicMonths = listOf("", "كانون الثاني", "شباط", "آذار", "نيسان", "أيار", "حزيران", "تموز", "آب", "أيلول", "تشرين الأول", "تشرين الثاني", "كانون الأول")
    val arabicDays = listOf("", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت")
    val daysInMonth = remember(currentYear, currentMonth) { Calendar.getInstance().apply { set(currentYear, currentMonth - 1, 1) }.getActualMaximum(Calendar.DAY_OF_MONTH) }
    if (selectedDay > daysInMonth) selectedDay = daysInMonth
    fun getDayName(d: Int) = arabicDays[Calendar.getInstance().apply { set(currentYear, currentMonth - 1, d) }.get(Calendar.DAY_OF_WEEK)]
    val filteredStaff = remember(staffList, searchQuery) { if (searchQuery.isBlank()) staffList else staffList.filter { it.name.contains(searchQuery, true) || it.fixedDayNote.contains(searchQuery) } }
'''
c3 = '''
    Column(modifier = Modifier.fillMaxSize().background(Color(0xFFF8FAFC))) {
        Surface(color = Color.White, shadowElevation = 2.dp) {
            Column(modifier = Modifier.padding(12.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(modifier = Modifier.size(38.dp).clip(RoundedCornerShape(8.dp)).background(Color(0xFF0F766E)), contentAlignment = Alignment.Center) { Text("STAG", color = Color.White, fontWeight = FontWeight.ExtraBold, fontSize = 11.sp) }
                    Spacer(Modifier.width(8.dp))
                    Column(modifier = Modifier.weight(1f)) { Text("STAG Osama", fontWeight = FontWeight.Bold, fontSize = 16.sp, color = Color(0xFF0F172A)); Text("قسم الإسعاف • مشفى تلكلخ الوطني", fontSize = 11.sp, color = Color(0xFF64748B)) }
                    
                    IconButton(onClick = { showAddStaffDialog = true }) { Icon(Icons.Default.PersonAdd, null, tint = Color(0xFF0F766E)) }
                    IconButton(onClick = { ExportUtils.shareImageToWhatsApp(context, ExportUtils.generateScheduleBitmap("${arabicMonths[currentMonth]} $currentYear", daysInMonth, staffList, shiftsMap)) }) { Icon(Icons.Default.Share, null, tint = Color(0xFF0F766E)) }
                    IconButton(onClick = { ExportUtils.exportAndSharePdf(context, ExportUtils.generateScheduleBitmap("${arabicMonths[currentMonth]} $currentYear", daysInMonth, staffList, shiftsMap), "${arabicMonths[currentMonth]}_$currentYear") }) { Icon(Icons.Default.PictureAsPdf, null, tint = Color(0xFF0F766E)) }
                    IconButton(onClick = { exportBackupLauncher.launch("STAG_Osama_$yearMonthKey.json") }) { Icon(Icons.Default.Upload, null, tint = Color(0xFF0284C7)) }
                    IconButton(onClick = { importBackupLauncher.launch(arrayOf("application/json")) }) { Icon(Icons.Default.Download, null, tint = Color(0xFF0284C7)) }
                }
                Spacer(Modifier.height(8.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp), modifier = Modifier.fillMaxWidth()) {
                    listOf("📋 مناوبو اليوم", "🗓 الجدول الشهري", "👥 العناصر (${staffList.size})").forEachIndexed { idx, title ->
                        val active = selectedTab == idx
                        Box(modifier = Modifier.weight(1f).clip(RoundedCornerShape(8.dp)).background(if (active) Color(0xFF0F766E) else Color(0xFFF1F5F9)).clickable { selectedTab = idx }.padding(vertical = 8.dp), contentAlignment = Alignment.Center) {
                            Text(title, color = if (active) Color.White else Color(0xFF334155), fontWeight = FontWeight.Bold, fontSize = 12.sp)
                        }
                    }
                }
            }
        }
        when (selectedTab) {
            0 -> {
                val morning = staffList.filter { shiftsMap[Pair(it.id, selectedDay)] == "ص" }
                val shift24 = staffList.filter { shiftsMap[Pair(it.id, selectedDay)] == "24" }
                val others = staffList.filter { val c = shiftsMap[Pair(it.id, selectedDay)]; c != null && c != "ص" && c != "24" }
                LazyColumn(modifier = Modifier.fillMaxSize().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    item {
                        Card(colors = CardDefaults.cardColors(containerColor = Color.White), border = BorderStroke(1.dp, Color(0xFFE2E8F0))) {
                            Column(modifier = Modifier.padding(10.dp)) {
                                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) {
                                    OutlinedButton(onClick = { if (selectedDay > 1) selectedDay-- }) { Text("◀ السابق", fontSize = 12.sp) }
                                    Column(horizontalAlignment = Alignment.CenterHorizontally) { Text("${getDayName(selectedDay)} $selectedDay ${arabicMonths[currentMonth]}", fontWeight = FontWeight.Bold, fontSize = 16.sp, color = Color(0xFF0F766E)); Text("المداومون: ${morning.size + shift24.size} ممرض", fontSize = 11.sp, color = Color.Gray) }
                                    OutlinedButton(onClick = { if (selectedDay < daysInMonth) selectedDay++ }) { Text("التالي ▶", fontSize = 12.sp) }
                                }
                                Spacer(Modifier.height(6.dp))
                                LazyRow(horizontalArrangement = Arrangement.spacedBy(4.dp)) { items(daysInMonth) { i -> val d = i + 1; Box(modifier = Modifier.clip(RoundedCornerShape(6.dp)).background(if (d == selectedDay) Color(0xFF0F766E) else Color(0xFFF1F5F9)).clickable { selectedDay = d }.padding(10.dp, 6.dp)) { Text("$d", fontWeight = FontWeight.Bold, fontSize = 12.sp, color = if (d == selectedDay) Color.White else Color(0xFF334155)) } } }
                            }
                        }
                    }
                    item { Text("☀️ الدوام الصباحي (${morning.size})", fontWeight = FontWeight.Bold, color = Color(0xFF0369A1), fontSize = 14.sp) }
                    items(morning) { s -> DayCard(s, "ص", Color(0xFF0369A1)) { editingCell = Pair(s, selectedDay) } }
                    item { Text("🌙 مناوبة 24 ساعة (${shift24.size})", fontWeight = FontWeight.Bold, color = Color(0xFF0F766E), fontSize = 14.sp) }
                    items(shift24) { s -> val isCare = s.name.contains("عناية"); DayCard(s, if (isCare) "24 عناية" else "24 ساعة", if (isCare) Color(0xFF7E22CE) else Color(0xFF0F766E)) { editingCell = Pair(s, selectedDay) } }
                    if (others.isNotEmpty()) { item { Text("⚠️ إجازات وتبديلات (${others.size})", fontWeight = FontWeight.Bold, color = Color(0xFFDC2626), fontSize = 14.sp) }; items(others) { s -> DayCard(s, shiftsMap[Pair(s.id, selectedDay)] ?: "", Color(0xFFDC2626)) { editingCell = Pair(s, selectedDay) } } }
                }
            }
            1 -> {
                val hScroll = rememberScrollState()
                Column(modifier = Modifier.fillMaxSize()) {
                    Row(modifier = Modifier.background(Color(0xFFE2E8F0)).padding(8.dp)) { Text("الاسم", modifier = Modifier.width(160.dp), fontWeight = FontWeight.Bold, fontSize = 12.sp); Text("العدد", modifier = Modifier.width(40.dp), fontWeight = FontWeight.Bold, textAlign = TextAlign.Center, fontSize = 12.sp); Row(modifier = Modifier.horizontalScroll(hScroll)) { for (d in 1..daysInMonth) Text("$d", modifier = Modifier.width(40.dp), textAlign = TextAlign.Center, fontWeight = FontWeight.Bold, fontSize = 12.sp) } }
                    LazyColumn { itemsIndexed(filteredStaff) { idx, s -> val cnt = (1..daysInMonth).count { d -> val c = shiftsMap[Pair(s.id, d)]; c == "24" || c == "ص" }; Row(modifier = Modifier.fillMaxWidth().background(Color.White).border(0.5.dp, Color(0xFFE2E8F0)), verticalAlignment = Alignment.CenterVertically) { Text("${idx + 1}. ${s.name}", modifier = Modifier.width(160.dp).padding(6.dp), maxLines = 1, overflow = TextOverflow.Ellipsis, fontSize = 12.sp); Text("$cnt", modifier = Modifier.width(40.dp), textAlign = TextAlign.Center, fontWeight = FontWeight.Bold, fontSize = 12.sp, color = if (cnt == 7) Color(0xFF16A34A) else Color(0xFFDC2626)); Row(modifier = Modifier.horizontalScroll(hScroll)) { for (d in 1..daysInMonth) { val code = shiftsMap[Pair(s.id, d)] ?: ""; Box(modifier = Modifier.width(40.dp).height(38.dp).border(0.5.dp, Color(0xFFF1F5F9)).clickable { editingCell = Pair(s, d) }, contentAlignment = Alignment.Center) { Text(code, fontSize = 11.sp, fontWeight = FontWeight.Bold, color = Color(0xFF0F766E)) } } } } } }
                }
            }
            2 -> {
                Column(modifier = Modifier.fillMaxSize().padding(12.dp)) {
                    OutlinedTextField(value = searchQuery, onValueChange = { searchQuery = it }, placeholder = { Text("🔍 ابحث بالاسم أو يوم الدوام...") }, modifier = Modifier.fillMaxWidth().padding(bottom = 8.dp), shape = RoundedCornerShape(10.dp))
                    LazyColumn(verticalArrangement = Arrangement.spacedBy(6.dp)) { itemsIndexed(filteredStaff) { idx, s -> val cnt = (1..daysInMonth).count { d -> val c = shiftsMap[Pair(s.id, d)]; c == "24" || c == "ص" }; Card(colors = CardDefaults.cardColors(containerColor = Color.White), border = BorderStroke(1.dp, Color(0xFFE2E8F0))) { Row(modifier = Modifier.fillMaxWidth().padding(10.dp), verticalAlignment = Alignment.CenterVertically) { Column(modifier = Modifier.weight(1f)) { Text("${idx + 1}. ${s.name}", fontWeight = FontWeight.Bold, fontSize = 14.sp); Text("${s.category} • ${s.fixedDayNote}", fontSize = 11.sp, color = Color(0xFF64748B)) }; Text("$cnt / 7", fontWeight = FontWeight.Bold, fontSize = 13.sp, color = if (cnt >= 7) Color(0xFF16A34A) else Color(0xFFEA580C)); IconButton(onClick = { editingStaff = s }) { Icon(Icons.Default.Edit, null, tint = Color(0xFF0F766E)) } } } } }
                }
            }
        }
 editingCell?.let { (staff, day) -> AlertDialog(onDismissRequest = { editingCell = null }, title = { Text("${staff.name} - يوم $day") }, text = { Column(verticalArrangement = Arrangement.spacedBy(6.dp)) { listOf("24" to "مناوبة 24 ساعة", "ص" to "دوام صباحي", "إجازة" to "إجازة / غياب", "بديل" to "تبديل مناوبة", "" to "حذف المناوبة").forEach { (c, lbl) -> Button(onClick = { scope.launch { if (c.isEmpty()) dao.deleteShift(staff.id, yearMonthKey, day) else dao.upsertShift(ShiftEntity(staff.id, yearMonthKey, day, c)); editingCell = null } }, modifier = Modifier.fillMaxWidth()) { Text(lbl) } } } }, confirmButton = { TextButton(onClick = { editingCell = null }) { Text("إغلاق") } }) }
     editingStaff?.let { staff -> var name by remember { mutableStateOf(staff.name) }; var note by remember { mutableStateOf(staff.fixedDayNote) }; AlertDialog(onDismissRequest = { editingStaff = null }, title = { Text("تعديل العنصر") }, text = { Column { OutlinedTextField(value = name, onValueChange = { name = it }, label = { Text("الاسم") }); OutlinedTextField(value = note, onValueChange = { note = it }, label = { Text("الدوام") }) } }, confirmButton = { Button(onClick = { scope.launch { dao.updateStaff(staff.copy(name = name, fixedDayNote = note)); editingStaff = null } }) { Text("حفظ") } }, dismissButton = { TextButton(onClick = { scope.launch { dao.deleteStaff(staff); editingStaff = null } }) { Text("حذف", color = Color.Red) } }) }
    if (showAddStaffDialog) { var name by remember { mutableStateOf("") }; var note by remember { mutableStateOf("") }; AlertDialog(onDismissRequest = { showAddStaffDialog = false }, title = { Text("إضافة ممرض") }, text = { Column { OutlinedTextField(value = name, onValueChange = { name = it }, label = { Text("الاسم") }); OutlinedTextField(value = note, onValueChange = { note = it }, label = { Text("الدوام") }) } }, confirmButton = { Button(onClick = { if (name.isNotBlank()) scope.launch { dao.insertStaff(StaffEntity(name = name, category = "فرق", fixedDayNote = note, sortOrder = staffList.size + 1)); showAddStaffDialog = false } }) { Text("إضافة") } }, dismissButton = { TextButton(onClick = { showAddStaffDialog = false }) { Text("إلغاء") } }) }
}
}
@Composable
fun DayCard(staff: StaffEntity, code: String, color: Color, onClick: () -> Unit) {
    Card(colors = CardDefaults.cardColors(containerColor = Color.White), border = BorderStroke(1.dp, Color(0xFFE2E8F0)), modifier = Modifier.fillMaxWidth().clickable { onClick() }) {
        Row(modifier = Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(modifier = Modifier.weight(1f)) { Text(staff.name, fontWeight = FontWeight.Bold, fontSize = 14.sp, color = Color(0xFF0F172A)); Text("${staff.category} • ${staff.fixedDayNote}", fontSize = 11.sp, color = Color(0xFF64748B)) }
            Box(modifier = Modifier.clip(RoundedCornerShape(6.dp)).background(color.copy(alpha = 0.12f)).padding(10.dp, 4.dp)) { Text(code, color = color, fontWeight = FontWeight.Bold, fontSize = 12.sp) }
        }
    }
}

'''
w_txt("app/src/main/java/com/talkalakh/stage/MainActivity.kt", c1 + c2 + c3)
