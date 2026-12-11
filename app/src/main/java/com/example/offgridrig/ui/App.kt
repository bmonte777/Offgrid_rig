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
import com.example.offgridrig.data.Saved

enum class Tab(val label: String, val glyph: Glyph) {
    Rig("Rig", Glyph.Rig), Gear("Gear", Glyph.Gear), Budgets("Budgets", Glyph.Budgets), Lists("Lists", Glyph.Lists)
}

/**
 * App-wide UI state. Day/Night, the load-out, the packing ticks and the recent searches start from
 * what is saved on the device ([Saved]); MainActivity writes them back whenever they change.
 * Everything else lives in memory.
 */
@Stable
class AppState(val catalogue: Catalogue, saved: Saved = Saved()) {
    var night by mutableStateOf(saved.night)
    var tab by mutableStateOf(Tab.Rig)
    /** The item page that is open (phone) or selected in the detail pane (tablet). */
    var openItem by mutableStateOf<String?>(null)
    /** The zone selected on the Rig screen; set by an item's locator to preselect it. */
    var rigZone by mutableStateOf<String?>(null)
    /** Which drawing the Rig screen shows: "outside" (zones 1-14) or "camper" (15-18). */
    var rigView by mutableStateOf("outside")
    var budgetTab by mutableStateOf(BudgetTab.Weight)
    var listsTab by mutableStateOf(ListTab.LoadOut)
    val loadOut = mutableStateListOf<String>().apply { addAll(saved.loadOut.filter { it in catalogue.itemById }) }
    /** Packing ticks: item ids, plus "fill:N" / "walk:N" for the fill-and-charge and walk-round lines. */
    var ticks by mutableStateOf(saved.ticks)

    // Gear list filters
    var query by mutableStateOf("")
    var section by mutableStateOf<String?>(null)
    var tiers by mutableStateOf(setOf<String>())
    /** Gear filtered to one rig zone ("See all N items" on the Rig screen). */
    var zone by mutableStateOf<String?>(null)
    val recentSearches = mutableStateListOf<String>().apply { addAll(saved.recentSearches) }

    /** What MainActivity stores on the device. */
    fun saved() = Saved(night, loadOut.toList(), ticks, recentSearches.toList())

    fun toggleTick(key: String) {
        ticks = if (key in ticks) ticks - key else ticks + key
    }

    /** Keeps the current search among the recent ones (newest first, six at most). */
    fun rememberSearch() {
        val q = query.trim()
        if (q.isEmpty()) return
        recentSearches.remove(q); recentSearches.add(0, q)
        while (recentSearches.size > 6) recentSearches.removeAt(recentSearches.lastIndex)
    }

    fun openLists(tab: ListTab) {
        listsTab = tab
        openItem = null
        this.tab = Tab.Lists
    }

    fun toggleLoadOut(id: String): Boolean {
        val added = id !in loadOut
        if (added) loadOut.add(id) else loadOut.remove(id)
        return added
    }

    fun loadOutWeightKg() = loadOut.sumOf { catalogue.itemById[it]?.weight?.lineKg ?: 0.0 }
    fun loadOutCostEur() = loadOut.sumOf { catalogue.itemById[it]?.price?.lineEur ?: 0.0 }

    fun openRig(zone: String?) {
        rigZone = zone
        val z = zone?.let { catalogue.zoneById[it] }
        if (z != null) rigView = if (z.on["outside"]?.marker == null && z.on["camper"] != null) "camper" else "outside"
        openItem = null
        tab = Tab.Rig
    }

    /** Gear with only this filter set: one zone or one section (null clears it). */
    fun openGear(zone: String? = null, section: String? = null) {
        query = ""; tiers = emptySet()
        this.zone = zone; this.section = section
        openItem = null
        tab = Tab.Gear
    }

    /** An item page: over the tabs on phone; on tablet in Gear's detail pane, the list showing its zone. */
    fun showItem(id: String, tablet: Boolean, zone: String? = null) {
        if (tablet) {
            openGear(zone = zone)
        }
        openItem = id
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
    BackHandler(enabled = state.openItem == null && state.tab != Tab.Rig) { state.tab = Tab.Rig }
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
        Tab.Rig -> RigScreen(state, tablet)
        Tab.Budgets -> BudgetsScreen(state, tablet)
        Tab.Lists -> ListsScreen(state, tablet)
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
