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
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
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
                MaterialTheme(
                    colorScheme = lightColorScheme(
                        primary = Color(0xFF0D7377),
                        secondary = Color(0xFF149B9B),
                        background = Color(0xFFF4F7F8),
                        surface = Color.White
                    )
                ) {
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
    var selectedDay by remember { mutableIntStateOf(5) }
    var selectedTab by remember { mutableIntStateOf(0) } // 0: اليومي، 1: الشهري، 2: الطاقم

    val yearMonthKey = String.format("%04d-%02d", currentYear, currentMonth)
    val staffList by dao.getAllStaff().collectAsState(initial = emptyList())
    val monthShifts by dao.getShiftsForMonth(yearMonthKey).collectAsState(initial = emptyList())
    val shiftsMap = remember(monthShifts) { monthShifts.associate { Pair(it.staffId, it.dayOfMonth) to it.shiftCode } }

    var searchQuery by remember { mutableStateOf("") }
    var cellWidthDp by remember { mutableIntStateOf(46) }
    var showAddStaffDialog by remember { mutableStateOf(false) }
    var editingStaff by remember { mutableStateOf<StaffEntity?>(null) }
    var editingCell by remember { mutableStateOf<Pair<StaffEntity, Int>?>(null) }

    val exportBackupLauncher = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { uri ->
        uri?.let {
            scope.launch {
                val json = ExportUtils.createBackupJson(dao)
                context.contentResolver.openOutputStream(it)?.use { out -> out.write(json.toByteArray()) }
                Toast.makeText(context, "تم حفظ النسخة الاحتياطية", Toast.LENGTH_SHORT).show()
            }
        }
    }
    val importBackupLauncher = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        uri?.let {
            scope.launch {
                val json = context.contentResolver.openInputStream(it)?.bufferedReader()?.use { r -> r.readText() } ?: ""
                if (json.isNotEmpty()) {
                    ExportUtils.restoreBackupJson(dao, json)
                    Toast.makeText(context, "تمت الاستعادة بنجاح", Toast.LENGTH_SHORT).show()
                }
            }
        }
    }

    val arabicMonths = listOf("", "كانون الثاني", "شباط", "آذار", "نيسان", "أيار", "حزيران", "تموز", "آب", "أيلول", "تشرين الأول", "تشرين الثاني", "كانون الأول")
    val arabicDaysOfWeek = listOf("", "الأحد", "الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت")
    val daysInMonth = remember(currentYear, currentMonth) {
        Calendar.getInstance().apply { set(currentYear, currentMonth - 1, 1) }.getActualMaximum(Calendar.DAY_OF_MONTH)
    }
    if (selectedDay > daysInMonth) selectedDay = daysInMonth

    fun getDayName(day: Int): String {
        val cal = Calendar.getInstance().apply { set(currentYear, currentMonth - 1, day) }
        return arabicDaysOfWeek[cal.get(Calendar.DAY_OF_WEEK)]
    }

    val filteredStaff = remember(staffList, searchQuery) {
        if (searchQuery.isBlank()) staffList
        else staffList.filter { it.name.contains(searchQuery, ignoreCase = true) || it.fixedDayNote.contains(searchQuery) }
    }

    Scaffold(
        topBar = {
            Column(modifier = Modifier.background(Color(0xFF0D7377)).padding(horizontal = 12.dp, vertical = 10.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
                    Box(modifier = Modifier.size(38.dp).clip(CircleShape).background(Color.White), contentAlignment = Alignment.Center) {
                        Icon(Icons.Default.LocalHospital, contentDescription = null, tint = Color(0xFF0D7377), modifier = Modifier.size(24.dp))
                    }
                    Spacer(Modifier.width(10.dp))
                    Column(modifier = Modifier.weight(1f)) {
                        Text("STAG", color = Color.White, fontWeight = FontWeight.ExtraBold, fontSize = 20.sp)
                        Text("قسم الإسعاف – مشفى تلكلخ الوطني", color = Color(0xFFE0F2F1), fontSize = 11.sp)
                    }
                    IconButton(onClick = { showAddStaffDialog = true }) { Icon(Icons.Default.PersonAdd, contentDescription = "إضافة", tint = Color.White) }
                    IconButton(onClick = { ExportUtils.shareImageToWhatsApp(context, ExportUtils.generateScheduleBitmap("${arabicMonths[currentMonth]} $currentYear", daysInMonth, staffList, shiftsMap)) }) { Icon(Icons.Default.Share, contentDescription = "واتساب", tint = Color.White) }
                    IconButton(onClick = { ExportUtils.exportAndSharePdf(context, ExportUtils.generateScheduleBitmap("${arabicMonths[currentMonth]} $currentYear", daysInMonth, staffList, shiftsMap), "${arabicMonths[currentMonth]}_$currentYear") }) { Icon(Icons.Default.PictureAsPdf, contentDescription = "PDF", tint = Color.White) }
                    IconButton(onClick = { ExportUtils.printSchedule(context, ExportUtils.generateScheduleBitmap("${arabicMonths[currentMonth]} $currentYear", daysInMonth, staffList, shiftsMap)) }) { Icon(Icons.Default.Print, contentDescription = "طباعة", tint = Color.White) }
                }
                Spacer(Modifier.height(6.dp))
                Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
                    IconButton(onClick = { if (currentMonth == 1) { currentMonth = 12; currentYear-- } else currentMonth-- }, modifier = Modifier.size(32.dp)) {
                        Icon(Icons.Default.ChevronRight, contentDescription = null, tint = Color.White)
                    }
                    Text("${arabicMonths[currentMonth]} $currentYear", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 15.sp, modifier = Modifier.padding(horizontal = 4.dp))
                    IconButton(onClick = { if (currentMonth == 12) { currentMonth = 1; currentYear++ } else currentMonth++ }, modifier = Modifier.size(32.dp)) {
                        Icon(Icons.Default.ChevronLeft, contentDescription = null, tint = Color.White)
                    }
                    Spacer(Modifier.weight(1f))
                    IconButton(onClick = { exportBackupLauncher.launch("STAG_Backup_$yearMonthKey.json") }, modifier = Modifier.size(32.dp)) {
                        Icon(Icons.Default.Save, contentDescription = "حفظ", tint = Color(0xFFFFD54F))
                    }
                    IconButton(onClick = { importBackupLauncher.launch(arrayOf("application/json")) }, modifier = Modifier.size(32.dp)) {
                        Icon(Icons.Default.Restore, contentDescription = "استعادة", tint = Color(0xFFFFD54F))
                    }
                }
            }
        },
        bottomBar = {
            NavigationBar(containerColor = Color.White, tonalElevation = 8.dp) {
                NavigationBarItem(
                    selected = selectedTab == 0,
                    onClick = { selectedTab = 0 },
                    icon = { Icon(Icons.Default.Today, contentDescription = null) },
                    label = { Text("مناوبو اليوم", fontWeight = FontWeight.Bold) },
                    colors = NavigationBarItemDefaults.colors(selectedIconColor = Color(0xFF0D7377), selectedTextColor = Color(0xFF0D7377))
                )
                NavigationBarItem(
                    selected = selectedTab == 1,
                    onClick = { selectedTab = 1 },
                    icon = { Icon(Icons.Default.CalendarMonth, contentDescription = null) },
                    label = { Text("الجدول الشهري", fontWeight = FontWeight.Bold) },
