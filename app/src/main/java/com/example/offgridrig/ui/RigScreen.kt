package com.example.offgridrig.ui

import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.offgridrig.data.AssetImages
import com.example.offgridrig.data.Catalogue
import com.example.offgridrig.data.Item
import com.example.offgridrig.data.KeyFigure
import com.example.offgridrig.data.Section
import com.example.offgridrig.data.Zone

private val TIER_ORDER = listOf("essential", "recommended", "optional")

/** A zone's items, essential first, then by code. */
private fun zoneItems(cat: Catalogue, zone: Zone): List<Item> =
    cat.items.filter { it.zone == zone.id }
        .sortedWith(compareBy<Item>({ TIER_ORDER.indexOf(it.tier).let { i -> if (i < 0) 9 else i } }, { it.code }))

private fun rigIntro(cat: Catalogue, tablet: Boolean): String {
    val camper = cat.itemById["popup-flatbed-camper"]?.let { "${it.make} ${it.model}".trim() } ?: "pop-up camper"
    return if (tablet) "Tundra TRD Pro on a flatbed tray with the $camper pop-up camper. Tap a zone."
    else "Tundra TRD Pro on a flatbed tray, carrying the $camper pop-up camper. Tap a zone to see what rides there."
}

private fun budgetTabFor(key: String) = when (key) {
    "battery" -> BudgetTab.Power
    "water_days" -> BudgetTab.WaterFood
    else -> BudgetTab.Weight
}

@Composable
fun RigScreen(state: AppState, tablet: Boolean) {
    if (tablet) TabletRig(state) else PhoneRig(state)
}

// ---- phone -------------------------------------------------------------------------------------

@Composable
private fun PhoneRig(state: AppState) {
    val c = LocalRigColors.current
    val cat = state.catalogue
    val selected = state.rigZone?.let { cat.zoneById[it] }
    BackHandler(enabled = selected != null) { state.rigZone = null }
    Box(Modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
            Row(
                Modifier.fillMaxWidth().height(56.dp).padding(start = 16.dp, end = 4.dp, top = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text("CAT-01", style = RigType.monoBold, color = c.acct)
                Text("  ·  OFFGRID RIG", style = RigType.labelBold.copy(letterSpacing = 1.6.sp), color = c.mute, modifier = Modifier.weight(1f))
                Box(
                    Modifier.size(48.dp).clip(CircleShape).clickable(onClickLabel = "Search gear") { state.openGear() },
                    contentAlignment = Alignment.Center,
                ) { LineIcon(Glyph.Search, c.ink) }
                DayNightPill(state.night, { state.night = !state.night })
            }
            Column(Modifier.padding(start = 16.dp, end = 16.dp, top = 8.dp, bottom = 16.dp)) {
                Text("THE RIG", style = RigType.display, color = c.ink)
                Spacer(Modifier.height(8.dp))
                Text(rigIntro(cat, tablet = false), style = RigType.body, color = c.mute)
            }
            Column(Modifier.fillMaxWidth().background(c.tint).padding(top = 8.dp, bottom = 8.dp)) {
                ViewToggle(state, Modifier.padding(horizontal = 16.dp))
                ZoneDrawing(state, markerRadius = 12.dp, Modifier.padding(vertical = 8.dp))
                Legend(state, tablet = false, Modifier.padding(horizontal = 16.dp))
            }
            KeyTiles(state, columns = 2, Modifier.padding(start = 16.dp, end = 16.dp, top = 24.dp))
            Row(
                Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 32.dp, bottom = 16.dp),
                verticalAlignment = Alignment.Bottom,
            ) {
                Text("GEAR SECTIONS", style = RigType.title.copy(letterSpacing = 0.8.sp), color = c.ink, modifier = Modifier.weight(1f))
                Text("${cat.sections.size} sections · ${cat.items.size} items", style = RigType.label, color = c.mute)
            }
            SectionCards(state, columns = 2, Modifier.padding(horizontal = 16.dp))
            // room to scroll the last cards above an open zone sheet
            Spacer(Modifier.height(if (selected != null) 320.dp else 24.dp))
        }
        // keep the last zone while the sheet slides away
        var shown by remember { mutableStateOf(selected) }
        if (selected != null) shown = selected
        AnimatedVisibility(
            visible = selected != null,
            modifier = Modifier.align(Alignment.BottomCenter),
            enter = slideInVertically { it } + fadeIn(),
            exit = slideOutVertically { it } + fadeOut(),
        ) {
            shown?.let { ZoneSheet(state, it) }
        }
    }
}

@Composable
private fun ZoneSheet(state: AppState, zone: Zone) {
    val c = LocalRigColors.current
    val items = zoneItems(state.catalogue, zone)
    val shape = RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp)
    Column(
        Modifier.fillMaxWidth()
            .then(if (c.night) Modifier else Modifier.shadow(16.dp, shape))
            .clip(shape).background(c.bg)
            .then(if (c.night) Modifier.border(1.dp, c.rule, shape) else Modifier)
            // the sheet is the hit target: taps on its blank parts do not reach the drawing below
            .pointerInput(Unit) { awaitPointerEventScope { while (true) awaitPointerEvent() } }
            .padding(start = 16.dp, end = 16.dp, top = 8.dp, bottom = 16.dp),
    ) {
        Box(Modifier.align(Alignment.CenterHorizontally).size(32.dp, 4.dp).clip(RoundedCornerShape(2.dp)).background(c.rule))
        Spacer(Modifier.height(8.dp))
        Row(verticalAlignment = Alignment.CenterVertically) {
            ZoneBadge(zone, 32.dp, c.acc, c.onAcct)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(zone.label.uppercase(), style = RigType.title, color = c.ink, maxLines = 2, overflow = TextOverflow.Ellipsis)
                Text(itemsInZone(items.size), style = RigType.label, color = c.mute)
            }
            Box(
                Modifier.size(48.dp).clip(CircleShape).clickable(onClickLabel = "Close zone") { state.rigZone = null },
                contentAlignment = Alignment.Center,
            ) { LineIcon(Glyph.Close, c.ink) }
        }
        Spacer(Modifier.height(8.dp))
        for (item in items.take(4)) ZoneItemRow(item, rowHeight = 48.dp, wrap = false) { state.showItem(item.id, tablet = false) }
        SeeAllButton(items.size, Modifier.padding(top = 8.dp)) {
            // close the sheet, so Rig opens clean when the user comes back
            state.rigZone = null
            state.openGear(zone = zone.id)
        }
    }
}

private fun itemsInZone(n: Int) = if (n == 1) "1 item in this zone" else "$n items in this zone"

@Composable
private fun ZoneBadge(zone: Zone, size: Dp, bg: Color, fg: Color) {
    Box(Modifier.size(size).clip(CircleShape).background(bg), contentAlignment = Alignment.Center) {
        Text(
            if (zone.number > 0) zone.number.toString() else "·",
            style = (if (size > 36.dp) RigType.title else RigType.body).copy(fontFamily = BarlowCondensed, fontWeight = androidx.compose.ui.text.font.FontWeight.Bold),
            color = fg,
        )
    }
}

@Composable
private fun ZoneItemRow(item: Item, rowHeight: Dp, wrap: Boolean, onClick: () -> Unit) {
    val c = LocalRigColors.current
    Column(Modifier.fillMaxWidth().clickable(onClick = onClick)) {
        Hairline()
        Row(Modifier.fillMaxWidth().heightIn(min = rowHeight).padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            TierMark(item.tier, size = 12.dp)
            Spacer(Modifier.width(12.dp))
            Text(item.code, style = RigType.mono, color = c.mute)
            Spacer(Modifier.width(12.dp))
            Text(
                item.shortName.ifEmpty { item.name }, style = RigType.body, color = c.ink, modifier = Modifier.weight(1f),
                maxLines = if (wrap) 2 else 1, overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

@Composable
private fun SeeAllButton(count: Int, modifier: Modifier = Modifier, onClick: () -> Unit) {
    val c = LocalRigColors.current
    Box(
        modifier.fillMaxWidth().height(48.dp).clip(RoundedCornerShape(24.dp))
            .background(c.acc.copy(alpha = if (c.night) 0.12f else 0.08f))
            .clickable(role = Role.Button, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Text(if (count == 1) "Show it in Gear" else "See all $count items", style = RigType.bodyBold, color = c.acct)
    }
}

// ---- tablet ------------------------------------------------------------------------------------

@Composable
private fun TabletRig(state: AppState) {
    val c = LocalRigColors.current
    val cat = state.catalogue
    Row(Modifier.fillMaxSize()) {
        Column(
            Modifier.weight(1f).fillMaxHeight().verticalScroll(rememberScrollState()).padding(horizontal = 32.dp, vertical = 24.dp),
            verticalArrangement = Arrangement.spacedBy(24.dp),
        ) {
            Row(verticalAlignment = Alignment.Bottom) {
                Column(Modifier.weight(1f)) {
                    Text("THE RIG", style = RigType.display, color = c.ink)
                    Spacer(Modifier.height(4.dp))
                    Text(rigIntro(cat, tablet = true), style = RigType.body, color = c.mute)
                }
                Spacer(Modifier.width(24.dp))
                Row(
                    Modifier.width(280.dp).height(48.dp).clip(RoundedCornerShape(24.dp)).background(c.tint)
                        .clickable(role = Role.Button) { state.openGear() }.padding(horizontal = 16.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    LineIcon(Glyph.Search, c.mute)
                    Spacer(Modifier.width(12.dp))
                    Text("Search ${cat.items.size} items", style = RigType.body, color = c.mute)
                }
            }
            Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(24.dp)).background(c.tint).padding(24.dp)) {
                // the view switch sits in the drawing's empty top-right corner, so the page fits the screen
                Box(Modifier.fillMaxWidth()) {
                    ZoneDrawing(state, markerRadius = 16.dp, Modifier.padding(horizontal = 24.dp, vertical = 8.dp), default = defaultZone(state))
                    ViewToggle(state, Modifier.align(Alignment.TopEnd))
                }
                Spacer(Modifier.height(8.dp))
                Legend(state, tablet = true)
            }
            KeyTiles(state, columns = 4)
            SectionCards(state, columns = 8)
        }
        Box(Modifier.width(1.dp).fillMaxHeight().background(c.rule))
        ZonePanel(state, Modifier.width(340.dp).fillMaxHeight())
    }
}

/** On tablet the panel always shows a zone: the one picked, else the fullest zone on the drawing. */
private fun defaultZone(state: AppState): Zone? {
    val cat = state.catalogue
    return cat.zones.filter { it.on[state.rigView]?.marker != null }.maxByOrNull { it.items.size }
}

@Composable
private fun ZonePanel(state: AppState, modifier: Modifier) {
    val c = LocalRigColors.current
    val zone = state.rigZone?.let { state.catalogue.zoneById[it] } ?: defaultZone(state)
    Box(modifier.background(c.bg).padding(24.dp)) {
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(bottom = 40.dp)) {
            SectionHeading("Selected zone")
            if (zone != null) {
                val items = zoneItems(state.catalogue, zone)
                Spacer(Modifier.height(16.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    ZoneBadge(zone, 40.dp, c.ink, c.bg)
                    Spacer(Modifier.width(12.dp))
                    Column {
                        Text(zone.label.uppercase(), style = RigType.title, color = c.ink)
                        Text(itemsInZone(items.size), style = RigType.label, color = c.mute)
                    }
                }
                Spacer(Modifier.height(16.dp))
                for (item in items.take(8)) ZoneItemRow(item, rowHeight = 56.dp, wrap = true) {
                    state.showItem(item.id, tablet = true, zone = zone.id)
                }
                SeeAllButton(items.size, Modifier.padding(top = 16.dp)) { state.openGear(zone = zone.id) }
            }
        }
        Row(
            Modifier.align(Alignment.BottomStart).background(c.bg).padding(top = 8.dp),
            horizontalArrangement = Arrangement.spacedBy(16.dp), verticalAlignment = Alignment.CenterVertically,
        ) {
            for (t in TIER_ORDER) Row(verticalAlignment = Alignment.CenterVertically) {
                TierMark(t, size = 12.dp)
                Spacer(Modifier.width(8.dp))
                Text(tierLabel(t), style = RigType.label, color = c.mute)
            }
        }
    }
}

// ---- shared parts ------------------------------------------------------------------------------

@Composable
private fun ViewToggle(state: AppState, modifier: Modifier = Modifier) {
    val pick: (String) -> Unit = { view ->
        state.rigView = view
        // a picked zone with no marker on the new view would leave a sheet with nothing lit behind it
        val z = state.rigZone?.let { state.catalogue.zoneById[it] }
        if (z != null && z.on.isNotEmpty() && z.on[view]?.marker == null) state.rigZone = null
    }
    Row(modifier, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        SectionChip("1-14", "Outside", state.rigView == "outside") { pick("outside") }
        SectionChip("15-18", "Camper", state.rigView == "camper") { pick("camper") }
    }
}

@Composable
private fun ZoneDrawing(state: AppState, markerRadius: Dp, modifier: Modifier = Modifier, default: Zone? = null) {
    val cat = state.catalogue
    val markers = remember(state.rigView) { cat.zones.filter { it.on[state.rigView]?.marker != null } }
    val text = RigType.title.copy(fontSize = if (markerRadius >= 16.dp) 16.sp else 12.sp, lineHeight = if (markerRadius >= 16.dp) 16.sp else 12.sp)
    RigDrawing(
        cat, state.rigView, modifier,
        zoneId = state.rigZone ?: default?.id,
        markers = markers, markerRadius = markerRadius, markerText = text,
        onZoneTap = { state.rigZone = it },
    )
}

@Composable
private fun Legend(state: AppState, tablet: Boolean, modifier: Modifier = Modifier) {
    val c = LocalRigColors.current
    val loose = state.catalogue.zones.filter { it.on.isEmpty() && it.items.isNotEmpty() }
    val dot: @Composable (Boolean, String) -> Unit = { hollow, label ->
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(
                Modifier.size(12.dp).clip(CircleShape)
                    .then(if (hollow) Modifier.border(2.dp, c.acc, CircleShape) else Modifier.background(c.acc)),
            )
            Spacer(Modifier.width(if (tablet) 8.dp else 4.dp))
            Text(label, style = RigType.label, color = c.mute)
        }
    }
    val links: @Composable () -> Unit = {
        for (z in loose) Text(
            "${z.label}: ${z.items.size} items",
            style = RigType.labelBold, color = c.acct,
            modifier = Modifier.clip(RoundedCornerShape(8.dp)).clickable { state.rigZone = z.id }.padding(vertical = 8.dp),
        )
    }
    if (tablet) Row(modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(24.dp), verticalAlignment = Alignment.CenterVertically) {
        dot(false, "Near (left) side")
        dot(true, "Far (right) side: entry door and awning")
        Spacer(Modifier.weight(1f))
        links()
    } else Column(modifier) {
        Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            dot(false, "Near side")
            dot(true, "Far side: door, awning")
        }
        links()
    }
}

@Composable
private fun KeyTiles(state: AppState, columns: Int, modifier: Modifier = Modifier) {
    val figures = state.catalogue.keyFigures
    Column(modifier, verticalArrangement = Arrangement.spacedBy(if (columns > 2) 16.dp else 8.dp)) {
        for (row in figures.chunked(columns)) Row(
            Modifier.fillMaxWidth().height(IntrinsicSize.Min),
            horizontalArrangement = Arrangement.spacedBy(if (columns > 2) 16.dp else 8.dp),
        ) {
            for (f in row) KeyTile(
                figureText(f), figureCaption(f), f.accent, Modifier.weight(1f).fillMaxHeight(),
            ) { state.budgetTab = budgetTabFor(f.key); state.tab = Tab.Budgets }
            repeat(columns - row.size) { Spacer(Modifier.weight(1f)) }
        }
    }
}

fun figureText(f: KeyFigure) = if (f.unit.isBlank()) f.value else "${f.value} ${f.unit}"
private fun figureCaption(f: KeyFigure) = if (f.note.isBlank()) f.label else "${f.label} · ${f.note}"

/** A key figure: large value (orange when it is the accent) and a small caption, in a ruled tile. */
@Composable
fun KeyTile(value: String, caption: String, accent: Boolean, modifier: Modifier = Modifier, bordered: Boolean = true, onClick: (() -> Unit)? = null) {
    val c = LocalRigColors.current
    val shape = RoundedCornerShape(16.dp)
    Column(
        modifier
            .then(if (bordered) Modifier.clip(shape).border(1.dp, c.rule, shape) else Modifier)
            .then(if (onClick != null) Modifier.clickable(role = Role.Button, onClick = onClick) else Modifier)
            .padding(if (bordered) 16.dp else 0.dp),
    ) {
        Text(value, style = RigType.figure, color = if (accent) c.acc else c.ink, maxLines = 1)
        Spacer(Modifier.height(8.dp))
        Text(caption, style = RigType.label, color = c.mute)
    }
}

@Composable
private fun SectionCards(state: AppState, columns: Int, modifier: Modifier = Modifier) {
    val cat = state.catalogue
    Column(modifier, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        for (row in cat.sections.chunked(columns)) Row(
            Modifier.fillMaxWidth().height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            for (s in row) SectionCard(state, s, compact = columns > 2, Modifier.weight(1f).fillMaxHeight())
            repeat(columns - row.size) { Spacer(Modifier.weight(1f)) }
        }
    }
}

@Composable
private fun SectionCard(state: AppState, s: Section, compact: Boolean, modifier: Modifier) {
    val c = LocalRigColors.current
    val essential = remember(s.id) { state.catalogue.items.count { it.section == s.id && it.tier == "essential" } }
    Column(
        modifier.clip(RoundedCornerShape(16.dp)).background(c.tint)
            .clickable(role = Role.Button) { state.openGear(section = s.id) },
    ) {
        val imgMod = Modifier.fillMaxWidth().height(if (compact) 56.dp else 88.dp)
        if (s.image != null) AssetImage(AssetImages.thumb(s.image), imgMod, contentScale = ContentScale.Crop)
        else Box(imgMod)
        CardText(s, essential, compact)
    }
}

@Composable
private fun ColumnScope.CardText(s: Section, essential: Int, compact: Boolean) {
    val c = LocalRigColors.current
    Column(Modifier.padding(start = if (compact) 8.dp else 12.dp, end = if (compact) 8.dp else 12.dp, top = if (compact) 8.dp else 12.dp, bottom = if (compact) 12.dp else 16.dp)) {
        Text(s.number, style = RigType.monoBold, color = c.acct)
        Spacer(Modifier.height(4.dp))
        if (compact) {
            Text(chipTitle(s), style = RigType.labelBold, color = c.ink, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text("${s.itemCount} items", style = RigType.label, color = c.mute)
        } else {
            Text(s.shortTitle, style = RigType.bodyBold, color = c.ink, maxLines = 2, overflow = TextOverflow.Ellipsis)
            Spacer(Modifier.height(4.dp))
            Text("${s.itemCount} items · $essential essential", style = RigType.label, color = c.mute)
        }
    }
}
