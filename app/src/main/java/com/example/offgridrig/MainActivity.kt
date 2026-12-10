package com.example.offgridrig

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Text
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.core.view.WindowCompat
import com.example.offgridrig.data.Catalogue
import com.example.offgridrig.data.CatalogueLoader
import com.example.offgridrig.ui.AppState
import com.example.offgridrig.ui.LocalRigColors
import com.example.offgridrig.ui.OffgridApp
import com.example.offgridrig.ui.RigTheme
import com.example.offgridrig.ui.RigType
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            val context = LocalContext.current
            val catalogue by produceState<Catalogue?>(null) {
                value = withContext(Dispatchers.IO) { CatalogueLoader.load(context) }
            }
            val cat = catalogue
            if (cat == null) {
                RigTheme(night = false) { Loading() }
            } else {
                val state = remember(cat) { AppState(cat) }
                RigTheme(night = state.night) {
                    SideEffect {
                        val ctl = WindowCompat.getInsetsController(window, window.decorView)
                        ctl.isAppearanceLightStatusBars = !state.night
                        ctl.isAppearanceLightNavigationBars = !state.night
                        window.decorView.setBackgroundColor(if (state.night) 0xFF000000.toInt() else 0xFFFFFFFF.toInt())
                    }
                    OffgridApp(state)
                }
            }
        }
    }
}

@androidx.compose.runtime.Composable
private fun Loading() {
    val c = LocalRigColors.current
    Box(Modifier.fillMaxSize().background(c.bg), contentAlignment = Alignment.Center) {
        Text("OFFGRID RIG", style = RigType.display, color = c.acc)
    }
}
