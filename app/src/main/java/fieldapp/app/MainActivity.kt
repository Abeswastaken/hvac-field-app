package fieldapp.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Air
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.LibraryBooks
import androidx.compose.material.icons.filled.ShowChart
import androidx.compose.material.icons.filled.Thermostat
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import fieldapp.app.ui.AssetEditScreen
import fieldapp.app.ui.AssetScreen
import fieldapp.app.ui.CheckScreen
import fieldapp.app.ui.FieldTheme
import fieldapp.app.ui.LibraryScreen
import fieldapp.app.ui.PhScreen
import fieldapp.app.ui.PsychScreen
import fieldapp.app.ui.PtScreen
import fieldapp.app.ui.ReportScreen
import fieldapp.app.ui.SettingsScreen
import fieldapp.app.ui.SiteEditScreen
import fieldapp.app.ui.SiteScreen
import fieldapp.app.ui.SitesScreen

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val repo = (application as FieldApp).repo
        setContent {
            FieldTheme {
                var ready by remember { mutableStateOf(false) }
                LaunchedEffect(Unit) { repo.reloadLibrary(); ready = true }
                if (!ready) Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
                else AppNav()
            }
        }
    }
}

private data class Tab(val route: String, val label: String, val icon: androidx.compose.ui.graphics.vector.ImageVector)

@Composable
private fun AppNav() {
    val nav = rememberNavController()
    val tabs = listOf(
        Tab("sites", "Sites", Icons.Default.Home), Tab("pt", "P-T", Icons.Default.Thermostat), Tab("ph", "P-H", Icons.Default.ShowChart),
        Tab("psych", "Psych", Icons.Default.Air), Tab("library", "Library", Icons.Default.LibraryBooks),
    )
    val entry by nav.currentBackStackEntryAsState()
    val route = entry?.destination?.route
    Scaffold(bottomBar = {
        if (route in tabs.map { it.route }) NavigationBar {
            tabs.forEach { t ->
                NavigationBarItem(selected = route == t.route, onClick = {
                    nav.navigate(t.route) { popUpTo("sites") { saveState = true }; launchSingleTop = true; restoreState = true }
                }, icon = { Icon(t.icon, t.label) }, label = { Text(t.label) })
            }
        }
    }) { pad ->
        NavHost(nav, startDestination = "sites", modifier = Modifier.padding(bottom = pad.calculateBottomPadding())) {
            composable("sites") { SitesScreen(onOpen = { nav.navigate("site/$it") }, onNew = { nav.navigate("siteEdit/new") }, onSettings = { nav.navigate("settings") }) }
            composable("siteEdit/{id}") { b ->
                val id = b.arguments?.getString("id")?.takeIf { it != "new" }
                SiteEditScreen(id, onDone = { sid -> nav.popBackStack(); if (id == null) nav.navigate("site/$sid") }, onBack = { nav.popBackStack() })
            }
            composable("site/{id}") { b ->
                val id = b.arguments!!.getString("id")!!
                SiteScreen(id, onBack = { nav.popBackStack() }, onEdit = { nav.navigate("siteEdit/$id") }, onAsset = { nav.navigate("asset/$it") }, onAddAsset = { nav.navigate("assetEdit/$id/new") })
            }
            composable("assetEdit/{siteId}/{assetId}") { b ->
                val siteId = b.arguments!!.getString("siteId")!!
                val assetId = b.arguments?.getString("assetId")?.takeIf { it != "new" }
                AssetEditScreen(siteId, assetId, onBack = { nav.popBackStack() }, onSaved = { aid, cid ->
                    nav.popBackStack()
                    if (assetId == null) nav.navigate("asset/$aid")
                    if (cid != null) nav.navigate("check/$cid")
                })
            }
            composable("asset/{id}") { b ->
                val id = b.arguments!!.getString("id")!!
                var siteId by remember { mutableStateOf<String?>(null) }
                val r = (nav.context.applicationContext as FieldApp).repo
                LaunchedEffect(id) { siteId = r.dao.assetNow(id)?.siteId }
                AssetScreen(id, onBack = { nav.popBackStack() }, onEdit = { siteId?.let { nav.navigate("assetEdit/$it/$id") } }, onCheck = { nav.navigate("check/$it") })
            }
            composable("check/{id}") { b ->
                val id = b.arguments!!.getString("id")!!
                CheckScreen(id, onBack = { nav.popBackStack() }, onReport = { nav.navigate("report/$id") }, onPh = { nav.navigate("phCheck/$id") }, onPsych = { nav.navigate("psychCheck/$id") },
                    onEditAsset = { siteId, assetId -> nav.navigate("assetEdit/$siteId/$assetId") })
            }
            composable("report/{id}") { b -> ReportScreen(b.arguments!!.getString("id")!!, onBack = { nav.popBackStack() }) }
            composable("pt") { PtScreen() }
            composable("ph") { PhScreen(null, null) }
            composable("phCheck/{id}") { b -> PhScreen(b.arguments!!.getString("id"), onBack = { nav.popBackStack() }) }
            composable("psych") { PsychScreen(null, null) }
            composable("psychCheck/{id}") { b -> PsychScreen(b.arguments!!.getString("id"), onBack = { nav.popBackStack() }) }
            composable("library") { LibraryScreen() }
            composable("settings") { SettingsScreen(onBack = { nav.popBackStack() }) }
        }
    }
}
