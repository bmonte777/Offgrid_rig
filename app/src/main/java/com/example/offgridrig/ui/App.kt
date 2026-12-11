package com.example.offgridrig.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBars
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import com.example.offgridrig.data.Catalogue

enum class Tab(val label: String, val glyph: Glyph) {
    Rig("Rig", Glyph.Rig), Gear("Gear", Glyph.Gear), Budgets("Budgets", Glyph.Budgets), Lists("Lists", Glyph.Lists)
}

/**
 * App-wide UI state. Day/Night and the load-out live in memory for now; build step 4 stores them
 * on the device (DataStore) together with the packing ticks.
 */
@Stable
class AppState(val catalogue: Catalogue) {
    var night by mutableStateOf(false)
    // Gear opens first until the Rig home screen exists (build step 3), then Rig becomes the start tab.
    var tab by mutableStateOf(Tab.Gear)
    /** The item page that is open (phone) or selected in the detail pane (tablet). */
    var openItem by mutableStateOf<String?>(null)
    /** The zone to show on the Rig screen when it is opened from an item's locator. */
    var rigZone by mutableStateOf<String?>(null)
    val loadOut = mutableStateListOf<String>()

    // Gear list filters
    var query by mutableStateOf("")
    var section by mutableStateOf<String?>(null)
    var tiers by mutableStateOf(setOf<String>())
    val recentSearches = mutableStateListOf<String>()

    fun toggleLoadOut(id: String): Boolean {
        val added = id !in loadOut
        if (added) loadOut.add(id) else loadOut.remove(id)
        return added
    }

    fun loadOutWeightKg() = loadOut.sumOf { catalogue.itemById[it]?.weight?.lineKg ?: 0.0 }
    fun loadOutCostEur() = loadOut.sumOf { catalogue.itemById[it]?.price?.lineEur ?: 0.0 }

    fun openRig(zone: String?) {
        rigZone = zone
        openItem = null
        tab = Tab.Rig
    }
}

const val TABLET_MIN_WIDTH_DP = 840

@Composable
fun OffgridApp(state: AppState) {
    val c = LocalRigColors.current
    BoxWithConstraints(Modifier.fillMaxSize().background(c.bg)) {
        val tablet = maxWidth >= TABLET_MIN_WIDTH_DP.dp
        if (tablet) TabletShell(state) else PhoneShell(state)
    }
}

@Composable
private fun PhoneShell(state: AppState) {
    val c = LocalRigColors.current
    BackHandler(enabled = state.openItem != null) { state.openItem = null }
    BackHandler(enabled = state.openItem == null && state.tab != Tab.Gear) { state.tab = Tab.Gear }
    Box(Modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize()) {
            Box(
                Modifier.weight(1f).fillMaxWidth()
                    .windowInsetsPadding(WindowInsets.safeDrawing.only(WindowInsetsSides.Top + WindowInsetsSides.Horizontal)),
            ) { TabContent(state, tablet = false) }
            Hairline()
            Row(
                Modifier.fillMaxWidth().background(c.bg)
                    .windowInsetsPadding(WindowInsets.navigationBars)
                    .height(80.dp).padding(horizontal = 8.dp),
                horizontalArrangement = Arrangement.SpaceEvenly, verticalAlignment = Alignment.CenterVertically,
            ) {
                for (t in Tab.entries) NavItem(t, state.tab == t, Modifier.weight(1f)) { state.tab = t }
            }
        }
        val open = state.openItem?.let { state.catalogue.itemById[it] }
        if (open != null) {
            Box(
                Modifier.fillMaxSize().background(c.bg)
                    // Any pointer input makes the item screen the hit target, so taps on its blank
                    // parts no longer fall through to the Gear list drawn underneath.
                    .pointerInput(Unit) { awaitPointerEventScope { while (true) awaitPointerEvent() } }
                    .windowInsetsPadding(WindowInsets.safeDrawing),
            ) {
                ItemPage(state, open, tablet = false, onClose = { state.openItem = null })
            }
        }
    }
}

@Composable
private fun TabletShell(state: AppState) {
    val c = LocalRigColors.current
    Row(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing)) {
        Column(
            Modifier.width(88.dp).fillMaxHeight().padding(vertical = 24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Text("CAT-01", style = RigType.monoBold, color = c.acct)
            Spacer(Modifier.height(12.dp))
            for (t in Tab.entries) NavItem(t, state.tab == t, Modifier.width(80.dp), pill = 56.dp) { state.tab = t }
            Spacer(Modifier.weight(1f))
            DayNightPill(state.night, { state.night = !state.night }, vertical = true)
        }
        Box(Modifier.width(1.dp).fillMaxHeight().background(c.rule))
        Box(Modifier.weight(1f).fillMaxHeight()) { TabContent(state, tablet = true) }
    }
}

@Composable
private fun NavItem(tab: Tab, active: Boolean, modifier: Modifier = Modifier, pill: androidx.compose.ui.unit.Dp = 64.dp, onClick: () -> Unit) {
    val c = LocalRigColors.current
    Column(
        modifier.clip(RoundedCornerShape(16.dp)).clickable(role = Role.Tab, onClick = onClick).padding(vertical = 6.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        Box(
            Modifier.size(width = pill, height = 32.dp).clip(RoundedCornerShape(16.dp))
                .background(if (active) c.acc.copy(alpha = 0.12f) else Color.Transparent),
            contentAlignment = Alignment.Center,
        ) { LineIcon(tab.glyph, if (active) c.ink else c.mute) }
        Text(
            tab.label, style = if (active) RigType.labelBold else RigType.label,
            color = if (active) c.ink else c.mute,
        )
    }
}

@Composable
private fun TabContent(state: AppState, tablet: Boolean) {
    when (state.tab) {
        Tab.Gear -> GearScreen(state, tablet)
        Tab.Rig -> PlaceholderScreen(
            state, tablet, "Rig",
            "The traced rig with its numbered zones, key figures and section cards arrive in build step 3." +
                (state.rigZone?.let { z -> "\n\nOpened from an item: zone " + (state.catalogue.zoneById[z]?.let { "${it.number} ${it.label}" } ?: z) + "." } ?: ""),
            drawingZone = state.rigZone,
        )
        Tab.Budgets -> PlaceholderScreen(state, tablet, "Budgets", "Weight, power and water & food charts arrive in build step 3.")
        Tab.Lists -> PlaceholderScreen(state, tablet, "Lists", "Load-out, packing and service lists arrive in build step 4.\n\nLoad-out so far: ${state.loadOut.size} items · ${kg(state.loadOutWeightKg())} · ${euro(state.loadOutCostEur())}.")
    }
}

@Composable
fun ScreenHeader(title: String, state: AppState, tablet: Boolean, modifier: Modifier = Modifier, sub: String? = null) {
    val c = LocalRigColors.current
    Row(modifier.fillMaxWidth().padding(top = 16.dp, bottom = 8.dp), verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title.uppercase(), style = RigType.display, color = c.ink)
            if (sub != null) Text(sub, style = RigType.label, color = c.mute)
        }
        if (!tablet) DayNightPill(state.night, { state.night = !state.night })
    }
}

@Composable
private fun PlaceholderScreen(state: AppState, tablet: Boolean, title: String, text: String, drawingZone: String? = null) {
    val c = LocalRigColors.current
    val margin = if (tablet) 32.dp else 16.dp
    Column(Modifier.fillMaxSize().padding(horizontal = margin)) {
        ScreenHeader(title, state, tablet)
        Spacer(Modifier.height(16.dp))
        if (title == "Rig") {
            RigDrawing(state.catalogue, "outside", Modifier.padding(vertical = 8.dp), zoneId = drawingZone)
            Spacer(Modifier.height(16.dp))
        }
        Text(text, style = RigType.body, color = c.ink2)
    }
}
