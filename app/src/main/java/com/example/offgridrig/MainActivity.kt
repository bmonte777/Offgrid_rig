package com.example.offgridrig

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Text
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.snapshotFlow
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.core.view.WindowCompat
import com.example.offgridrig.data.Catalogue
import com.example.offgridrig.data.CatalogueLoader
import com.example.offgridrig.data.RigPrefs
import com.example.offgridrig.data.Saved
import com.example.offgridrig.ui.AppState
import com.example.offgridrig.ui.LocalRigColors
import com.example.offgridrig.ui.OffgridApp
import com.example.offgridrig.ui.RigTheme
import com.example.offgridrig.ui.RigType
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.withContext

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            val context = LocalContext.current
            // The saved settings first (small), so the loading screen is already red at night.
            val saved by produceState<Saved?>(null) { value = RigPrefs.load(context.applicationContext) }
            val catalogue by produceState<Catalogue?>(null) {
                value = withContext(Dispatchers.IO) { CatalogueLoader.load(context) }
            }
            val cat = catalogue
            val sv = saved
            val pair = if (cat != null && sv != null) cat to sv else null
            if (pair == null) {
                RigTheme(night = sv?.night ?: false) { Loading() }
            } else {
                val state = remember(pair) { AppState(pair.first, pair.second) }
                // Day/Night, load-out, ticks and recent searches go back to the device as they change.
                LaunchedEffect(state) {
                    snapshotFlow { state.saved() }.drop(1).collectLatest { RigPrefs.save(context.applicationContext, it) }
                }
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
