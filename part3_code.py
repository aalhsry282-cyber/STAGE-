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
