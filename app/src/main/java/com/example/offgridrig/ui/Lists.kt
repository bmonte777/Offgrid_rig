package com.example.offgridrig.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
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
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.offgridrig.data.AssetImages
import com.example.offgridrig.data.Item
import java.util.Locale
import kotlin.math.ceil

enum class ListTab(val label: String) { LoadOut("Load-out"), Packing("Packing"), Service("Service") }

private fun thousands(v: Double) = String.format(Locale.UK, "%,.0f", v)
private fun oneDecimal(v: Double) = String.format(Locale.UK, "%.1f", v).removeSuffix(".0")

/** Colours of the dark load-out card (the mockup's "hero"): ink on Day, deep red on Night. */
private class HeroColors(val bg: Color, val ink: Color, val mute: Color, val fig: Color, val truck: Color, val track: Color)

private fun heroColors(c: RigColors) = if (c.night) HeroColors(
    bg = Color(0xFF170605), ink = Color(0xFFFF4A3D), mute = Color(0xFFC2342A), fig = Color(0xFFFF4A3D),
    truck = Color(0xFF6E1712), track = Color(0xFF2A0907),
) else HeroColors(
    bg = Color(0xFF16181A), ink = Color.White, mute = Color(0xFFC9CCD0), fig = Color(0xFFFF8A4C),
    truck = Color(0xFF8A8F95), track = Color(0xFF3A3D40),
)

@Composable
fun ListsScreen(state: AppState, tablet: Boolean) {
    // Un-starred rows stay (dimmed, star empty) until the screen is left, so a mistaken tap is one tap to undo.
    val shown = remember { mutableStateListOf<String>().apply { addAll(state.loadOut) } }
    for (id in state.loadOut) if (id !in shown) shown.add(id)
    var confirmClear by remember { mutableStateOf(false) }
    var hidePacked by remember { mutableStateOf(false) }
    val lists = ListsContent(state, tablet, shown, hidePacked, { hidePacked = !hidePacked }, { confirmClear = true })
    if (tablet) TabletLists(state, lists) else PhoneLists(state, lists)
    if (confirmClear) {
        val c = LocalRigColors.current
        AlertDialog(
            onDismissRequest = { confirmClear = false },
            containerColor = c.bg,
            title = { Text("Clear all ticks?", style = RigType.title, color = c.ink) },
            text = { Text("Every packing tick goes, ready for the next trip. Your load-out stays.", style = RigType.body, color = c.ink2) },
            confirmButton = {
                TextButton(onClick = { state.ticks = emptySet(); confirmClear = false }) {
                    Text("Clear ticks", style = RigType.bodyBold, color = c.acct)
                }
            },
            dismissButton = {
                TextButton(onClick = { confirmClear = false }) { Text("Keep", style = RigType.bodyBold, color = c.ink) }
            },
        )
    }
}

/** The three lists as LazyColumn content, shared by the phone tabs and the tablet columns. */
private class ListsContent(
    val state: AppState,
    val tablet: Boolean,
    val shown: List<String>,
    val hidePacked: Boolean,
    val onHidePacked: () -> Unit,
    val onClear: () -> Unit,
)

@Composable
private fun PhoneLists(state: AppState, lists: ListsContent) {
    Column(Modifier.fillMaxSize()) {
        Column(Modifier.padding(horizontal = 16.dp)) {
            ScreenHeader("Lists", state, tablet = false)
            Spacer(Modifier.height(8.dp))
            ListTabs(state.listsTab) { state.listsTab = it }
        }
        // one list state per tab, so each keeps its own scroll position
        val tab = state.listsTab
        LazyColumn(Modifier.weight(1f).fillMaxWidth(), contentPadding = PaddingValues(bottom = 24.dp)) {
            when (tab) {
                ListTab.LoadOut -> loadOutList(lists, 16.dp)
                ListTab.Packing -> packingList(lists, 16.dp)
                ListTab.Service -> serviceList(lists, 16.dp)
            }
        }
    }
}

@Composable
private fun TabletLists(state: AppState, lists: ListsContent) {
    val c = LocalRigColors.current
    Column(Modifier.fillMaxSize()) {
        ScreenHeader("Lists", state, tablet = true, modifier = Modifier.padding(horizontal = 32.dp))
        Row(Modifier.weight(1f).fillMaxWidth().padding(start = 16.dp, end = 16.dp)) {
            val columns: List<Pair<String, LazyListScope.() -> Unit>> = listOf(
                "Load-out" to { loadOutList(lists, 16.dp) },
                "Packing checklist" to { packingList(lists, 16.dp) },
                "Service schedule" to { serviceList(lists, 16.dp) },
            )
            columns.forEachIndexed { i, (title, content) ->
                if (i > 0) Box(Modifier.width(1.dp).fillMaxHeight().background(c.rule))
                Column(Modifier.weight(1f).fillMaxHeight()) {
                    Text(
                        title.uppercase(), style = RigType.title.copy(letterSpacing = 0.8.sp), color = c.ink,
                        modifier = Modifier.padding(start = 16.dp, end = 16.dp, top = 8.dp, bottom = 8.dp),
                    )
                    LazyColumn(Modifier.weight(1f).fillMaxWidth(), contentPadding = PaddingValues(bottom = 32.dp)) { content() }
                }
            }
        }
    }
}

@Composable
private fun ListTabs(active: ListTab, onPick: (ListTab) -> Unit) {
    val c = LocalRigColors.current
    val shape = RoundedCornerShape(24.dp)
    Row(Modifier.fillMaxWidth().clip(shape).border(1.dp, c.rule, shape)) {
        for (t in ListTab.entries) {
            val on = t == active
            Box(
                Modifier.weight(1f).height(48.dp).background(if (on) c.ink else c.bg)
                    .clickable(role = Role.Tab) { onPick(t) },
                contentAlignment = Alignment.Center,
            ) {
                Text(t.label.uppercase(), style = RigType.labelBold.copy(letterSpacing = 1.sp), color = if (on) c.bg else c.ink)
            }
        }
    }
}

@Composable
private fun CapsHeading(text: String, modifier: Modifier = Modifier, trailing: String? = null, color: Color? = null) {
    val c = LocalRigColors.current
    Row(modifier.fillMaxWidth(), verticalAlignment = Alignment.Bottom) {
        Text(
            text.uppercase(), style = RigType.labelBold.copy(letterSpacing = 1.7.sp), color = color ?: c.ink,
            modifier = Modifier.weight(1f),
        )
        if (trailing != null) Text(trailing, style = RigType.mono, color = c.mute)
    }
}

// ---- load-out --------------------------------------------------------------------------------

private fun LazyListScope.loadOutList(lists: ListsContent, margin: Dp) {
    val state = lists.state
    val cat = state.catalogue
    val rows = lists.shown.mapNotNull { cat.itemById[it] }.sortedByDescending { it.weight.lineKg ?: 0.0 }
    item(key = "loadout-card") {
        LoadOutCard(state, Modifier.padding(start = margin, end = margin, top = if (lists.tablet) 8.dp else 24.dp))
    }
    item(key = "loadout-head") {
        Row(
            Modifier.fillMaxWidth().padding(start = margin, end = margin, top = 24.dp, bottom = 8.dp),
            verticalAlignment = Alignment.Bottom,
        ) {
            val c = LocalRigColors.current
            CapsHeading("Starred gear", Modifier.weight(1f))
            if (rows.isNotEmpty()) Text("Tap the star to remove", style = RigType.label, color = c.mute)
        }
    }
    if (rows.isEmpty()) {
        item(key = "loadout-empty") {
            val c = LocalRigColors.current
            Column(Modifier.padding(horizontal = margin)) {
                Text(
                    "Nothing starred yet. Open any item and tap Add to load-out: the card above adds up its weight and cost.",
                    style = RigType.body, color = c.ink2,
                )
                Spacer(Modifier.height(16.dp))
                SectionChip(null, "Browse the gear", false) { state.openGear() }
            }
        }
        return
    }
    items(rows, key = { "lo-" + it.id }) { item ->
        StarredRow(
            item, starred = item.id in state.loadOut, compact = lists.tablet, margin = margin,
            onToggle = { state.toggleLoadOut(item.id) },
            onOpen = { state.showItem(item.id, lists.tablet) },
        )
    }
}

@Composable
private fun LoadOutCard(state: AppState, modifier: Modifier = Modifier) {
    val c = LocalRigColors.current
    val h = heroColors(c)
    val w = state.catalogue.budgets.weight
    val n = state.loadOut.size
    val loadKg = state.loadOutWeightKg()
    val truckKg = w.segments.firstOrNull()?.kg ?: 0.0
    val shape = RoundedCornerShape(24.dp)
    Column(
        modifier.fillMaxWidth()
            .then(if (c.night) Modifier.border(1.dp, c.rule, shape) else Modifier.shadow(8.dp, shape))
            .clip(shape).background(h.bg).padding(24.dp),
    ) {
        Text(
            "My load-out · $n ${if (n == 1) "item" else "items"}".uppercase(),
            style = RigType.labelBold.copy(letterSpacing = 1.7.sp), color = h.mute,
        )
        Row(Modifier.padding(top = 8.dp), horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            Column {
                Text(if (loadKg < 100) "${oneDecimal(loadKg)} kg" else "${thousands(loadKg)} kg", style = RigType.figure, color = h.fig)
                Text("Weight", style = RigType.label, color = h.mute)
            }
            Column {
                Text("€" + thousands(state.loadOutCostEur()), style = RigType.figure, color = h.ink)
                Text("Cost, incl. VAT where known", style = RigType.label, color = h.mute)
            }
        }
        Text(
            "Truck plus this load-out: ${thousands(truckKg + loadKg)} kg", style = RigType.label, color = h.mute,
            modifier = Modifier.padding(top = 16.dp),
        )
        TruckLoadBar(truckKg, loadKg, w.gvwrKg, h, Modifier.padding(top = 8.dp))
        Text(
            "GVWR ${thousands(w.gvwrKg)} kg, ${w.gvwrLabel}", style = RigType.label, color = h.mute,
            modifier = Modifier.fillMaxWidth().padding(top = 4.dp), textAlign = TextAlign.End,
        )
    }
}

/**
 * The truck (full tank) plus the load-out as one bar, with the stock GVWR as a dashed line for
 * reference. Payload is not a limit here (BRIEF.md): passing the line is never shown as an error.
 */
@Composable
private fun TruckLoadBar(truckKg: Double, loadKg: Double, gvwrKg: Double, h: HeroColors, modifier: Modifier = Modifier) {
    val c = LocalRigColors.current
    // scale to the nearest 500 kg above the larger of rig and GVWR, with some air (truck alone: 4,000 kg)
    val scale = ceil(maxOf(truckKg + loadKg, gvwrKg) * 1.15 / 500.0) * 500.0
    Canvas(
        modifier.fillMaxWidth().height(20.dp).semantics {
            contentDescription = "Truck ${thousands(truckKg)} kg plus load-out ${thousands(loadKg)} kg; " +
                "stock GVWR ${thousands(gvwrKg)} kg for reference"
        },
    ) {
        val barTop = 4.dp.toPx()
        val barH = 12.dp.toPx()
        val r = CornerRadius(barH / 2)
        drawRoundRect(h.track, Offset(0f, barTop), Size(size.width, barH), r)
        val tx = (truckKg / scale).toFloat() * size.width
        val lx = ((truckKg + loadKg) / scale).toFloat().coerceAtMost(1f) * size.width
        // truck and load-out drawn as one rounded bar, then the truck part over it
        if (lx > 0f) drawRoundRect(c.acc, Offset(0f, barTop), Size(lx, barH), r)
        drawRoundRect(h.truck, Offset(0f, barTop), Size(tx, barH), r)
        if (gvwrKg > 0) {
            val gx = (gvwrKg / scale).toFloat() * size.width
            drawLine(
                h.ink, Offset(gx, 0f), Offset(gx, size.height), 2.dp.toPx(),
                pathEffect = PathEffect.dashPathEffect(floatArrayOf(4.dp.toPx(), 3.dp.toPx())),
            )
        }
    }
}

@Composable
private fun StarredRow(item: Item, starred: Boolean, compact: Boolean, margin: Dp, onToggle: () -> Unit, onOpen: () -> Unit) {
    val c = LocalRigColors.current
    Row(
        Modifier.fillMaxWidth().padding(start = margin, end = margin - 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        val alpha = if (starred) 1f else 0.45f
        Row(
            Modifier.weight(1f).clip(RoundedCornerShape(8.dp)).clickable(onClick = onOpen).padding(vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            val thumb = Modifier.size(width = 56.dp, height = 44.dp).clip(RoundedCornerShape(8.dp))
            Box {
                if (item.image != null) AssetImage(AssetImages.thumb(item.image), thumb, contentScale = ContentScale.Crop)
                else NotPicturedPanel(item.notPictured, thumb, compact = true)
                if (!starred) Box(thumb.background(c.bg.copy(alpha = 0.55f)))
            }
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(
                    "${item.code} · ${kg(item.weight.lineKg)}", style = RigType.mono,
                    color = c.mute.copy(alpha = alpha), maxLines = 1,
                )
                Text(
                    listOf(item.make, item.model.ifBlank { item.shortName }).filter { it.isNotBlank() }.joinToString(" "),
                    style = RigType.bodyBold, color = c.ink.copy(alpha = alpha), maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
            }
            Spacer(Modifier.width(8.dp))
            Text(euro(item.price.lineEur), style = if (compact) RigType.mono else RigType.monoBold, color = c.acct.copy(alpha = alpha))
        }
        Box(
            Modifier.size(48.dp).clip(RoundedCornerShape(24.dp))
                .clickable(role = Role.Checkbox, onClickLabel = if (starred) "Remove from load-out" else "Add back to load-out", onClick = onToggle)
                .semantics { stateDescription = if (starred) "In load-out" else "Not in load-out" },
            contentAlignment = Alignment.Center,
        ) { LineIcon(if (starred) Glyph.StarFilled else Glyph.Star, if (starred) c.acc else c.mute) }
    }
}

// ---- packing -----------------------------------------------------------------------------------

private fun LazyListScope.packingList(lists: ListsContent, margin: Dp) {
    val state = lists.state
    val cat = state.catalogue
    val p = cat.packing
    val total = p.itemIds.size
    val packed = p.itemIds.count { it in state.ticks }
    item(key = "pack-progress") {
        PackProgress(packed, total, lists.hidePacked, lists.onHidePacked, Modifier.padding(start = margin, end = margin, top = if (lists.tablet) 8.dp else 24.dp))
    }
    if (total > 0 && packed == total) {
        item(key = "pack-done") { RigPackedCard(state, total, lists.onClear, Modifier.padding(start = margin, end = margin, top = 24.dp)) }
    }
    for (g in p.groups) {
        // with "Hide packed" on, a group or zone that is fully packed folds away
        if (lists.hidePacked && g.blocks.all { b -> b.items.all { it in state.ticks || it !in cat.itemById } }) continue
        item(key = "pg-" + g.title) {
            val c = LocalRigColors.current
            Text(
                g.title.uppercase(), style = RigType.title.copy(letterSpacing = 0.8.sp), color = c.ink,
                modifier = Modifier.padding(start = margin, end = margin, top = 32.dp, bottom = 0.dp),
            )
        }
        for (b in g.blocks) {
            val ids = b.items.filter { it in cat.itemById }
            val done = ids.count { it in state.ticks }
            val visible = if (lists.hidePacked) ids.filter { it !in state.ticks } else ids
            if (lists.hidePacked && visible.isEmpty()) continue
            val key = "pb-${b.zone}-${b.label}"
            item(key = key) {
                val c = LocalRigColors.current
                Row(
                    Modifier.fillMaxWidth().padding(start = margin, end = margin, top = 20.dp, bottom = 4.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    if (b.number != null) {
                        Box(
                            Modifier.size(24.dp).clip(RoundedCornerShape(12.dp))
                                .background(if (done == ids.size) c.acc else c.ink),
                            contentAlignment = Alignment.Center,
                        ) { Text(b.number.toString(), style = RigType.monoBold.copy(fontSize = 11.sp), color = c.bg) }
                        Spacer(Modifier.width(8.dp))
                    }
                    CapsHeading(
                        b.label, Modifier.weight(1f),
                        trailing = if (done == ids.size) "all packed" else "$done / ${ids.size}",
                        color = if (done == ids.size) c.mute else c.ink,
                    )
                }
            }
            items(visible, key = { "pi-$key-$it" }) { id ->
                val item = cat.itemById.getValue(id)
                CheckRow(
                    checked = id in state.ticks, margin = margin,
                    code = item.code, tier = item.tier,
                    text = item.name.ifBlank { item.shortName },
                    onToggle = { state.toggleTick(id) },
                    onLongClick = { state.showItem(id, lists.tablet) },
                )
            }
        }
    }
    val extra = listOf(
        Triple("fill", "Fill and charge", p.fillAndCharge),
        Triple("walk", "Walk round before you drive off", p.walkRound),
    )
    for ((prefix, title, lines) in extra) {
        if (lines.isEmpty() || (lists.hidePacked && lines.indices.all { "$prefix:$it" in state.ticks })) continue
        item(key = "px-$prefix") {
            val c = LocalRigColors.current
            val done = lines.indices.count { "$prefix:$it" in state.ticks }
            Column(Modifier.padding(start = margin, end = margin, top = 32.dp, bottom = 4.dp)) {
                Row(verticalAlignment = Alignment.Bottom) {
                    Text(title.uppercase(), style = RigType.title.copy(letterSpacing = 0.8.sp), color = c.ink, modifier = Modifier.weight(1f))
                    Text("$done / ${lines.size}", style = RigType.mono, color = c.mute)
                }
            }
        }
        items(lines.indices.toList(), key = { "pxl-$prefix-$it" }) { i ->
            val k = "$prefix:$i"
            if (!(lists.hidePacked && k in state.ticks)) {
                CheckRow(checked = k in state.ticks, margin = margin, code = null, tier = null, text = lines[i], onToggle = { state.toggleTick(k) })
            }
        }
    }
    item(key = "pack-foot") {
        val c = LocalRigColors.current
        Column(Modifier.padding(start = margin, end = margin, top = 24.dp)) {
            Text(
                listOf(
                    "The checklist is grouped by where each item rides, like the catalogue's packing page.",
                    p.optionalNote, "Long-press an item to open its page. Ticks stay on this device.",
                ).filter { it.isNotBlank() }.joinToString(" "),
                style = RigType.label, color = c.mute,
            )
            if (state.ticks.isNotEmpty()) {
                Spacer(Modifier.height(16.dp))
                SectionChip(null, "Clear all ticks", false, lists.onClear)
            }
        }
    }
}

@Composable
private fun PackProgress(packed: Int, total: Int, hidePacked: Boolean, onHidePacked: () -> Unit, modifier: Modifier) {
    val c = LocalRigColors.current
    Column(modifier.fillMaxWidth()) {
        Row(verticalAlignment = Alignment.Bottom) {
            CapsHeading("Packed", Modifier.weight(1f))
            Text("$packed of $total", style = RigType.mono, color = c.ink)
        }
        val frac = if (total == 0) 0f else packed.toFloat() / total
        Canvas(
            Modifier.fillMaxWidth().padding(top = 8.dp).height(8.dp)
                .semantics { contentDescription = "$packed of $total items packed" },
        ) {
            val r = CornerRadius(4.dp.toPx())
            drawRoundRect(c.tint, size = size, cornerRadius = r)
            if (frac > 0f) drawRoundRect(c.acc, size = Size(size.width * frac, size.height), cornerRadius = r)
        }
        Row(Modifier.padding(top = 8.dp)) {
            SectionChip(null, if (hidePacked) "Show packed  ×" else "Hide packed", hidePacked, onHidePacked)
        }
    }
}

/** The ending moment: every item ticked. Figures come from the weight, power and water budgets. */
@Composable
private fun RigPackedCard(state: AppState, total: Int, onClear: () -> Unit, modifier: Modifier) {
    val c = LocalRigColors.current
    val b = state.catalogue.budgets
    val waterDays = state.catalogue.keyFigures.firstOrNull { it.key == "water_days" }?.value
    val noSun = b.power.noSun.flatMap { listOf(it.summer, it.winter) }
    val power = if (noSun.isEmpty()) null else {
        val lo = noSun.min(); val hi = noSun.max()
        if (lo == hi) oneDecimal(lo) else "${oneDecimal(lo)}-${oneDecimal(hi)}"
    }
    val text = buildString {
        append("$total items on board, ${thousands(b.weight.totalKg)} kg on the road.")
        val parts = listOfNotNull(
            waterDays?.let { "water for $it days" },
            power?.let { "power for $it days without sun" },
            b.weight.foodDays.takeIf { it > 0 }?.let { "food for $it" },
        )
        if (parts.isNotEmpty()) append(" " + parts.joinToString(", ").replaceFirstChar { it.uppercase() } + ".")
        append(" Good trip.")
    }
    val shape = RoundedCornerShape(24.dp)
    Column(
        modifier.fillMaxWidth().clip(shape)
            .background(c.acc.copy(alpha = if (c.night) 0.12f else 0.08f))
            .border(1.dp, c.acc.copy(alpha = if (c.night) 0.35f else 0.3f), shape)
            .padding(24.dp)
            .semantics(mergeDescendants = true) {},
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Canvas(Modifier.size(48.dp)) {
            val sw = 3.dp.toPx()
            drawCircle(c.acc, radius = size.minDimension / 2 - sw / 2, style = Stroke(sw))
            val path = Path().apply {
                moveTo(size.width * 0.3f, size.height * 0.52f)
                lineTo(size.width * 0.44f, size.height * 0.66f)
                lineTo(size.width * 0.71f, size.height * 0.37f)
            }
            drawPath(path, c.acc, style = Stroke(sw, cap = StrokeCap.Round, join = StrokeJoin.Round))
        }
        Text("RIG PACKED", style = RigType.display, color = c.ink, modifier = Modifier.padding(top = 8.dp))
        Text(text, style = RigType.body, color = c.ink2, textAlign = TextAlign.Center, modifier = Modifier.padding(top = 8.dp))
        Spacer(Modifier.height(16.dp))
        SectionChip(null, "Clear ticks for the next trip", false, onClear)
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun CheckRow(
    checked: Boolean, margin: Dp, code: String?, tier: String?, text: String,
    onToggle: () -> Unit, onLongClick: (() -> Unit)? = null,
) {
    val c = LocalRigColors.current
    Column {
        Row(
            Modifier.fillMaxWidth().heightIn(min = 56.dp)
                .combinedClickable(role = Role.Checkbox, onClick = onToggle, onLongClick = onLongClick, onLongClickLabel = onLongClick?.let { "Open item" })
                .semantics { stateDescription = if (checked) "Packed" else "Not packed" }
                .padding(horizontal = margin, vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            CheckBoxMark(checked)
            Spacer(Modifier.width(12.dp))
            if (code != null) {
                if (tier != null) {
                    TierMark(tier, size = 10.dp)
                    Spacer(Modifier.width(6.dp))
                }
                Text(code, style = RigType.mono, color = c.mute)
                Spacer(Modifier.width(12.dp))
            }
            Text(
                text, style = RigType.body.copy(textDecoration = if (checked) TextDecoration.LineThrough else null),
                color = if (checked) c.mute else c.ink, modifier = Modifier.weight(1f),
            )
        }
        Hairline(Modifier.padding(horizontal = margin))
    }
}

@Composable
private fun CheckBoxMark(checked: Boolean) {
    val c = LocalRigColors.current
    Canvas(Modifier.size(24.dp)) {
        val r = CornerRadius(4.dp.toPx())
        if (checked) {
            drawRoundRect(c.acc, cornerRadius = r)
            val path = Path().apply {
                moveTo(size.width * 0.24f, size.height * 0.52f)
                lineTo(size.width * 0.42f, size.height * 0.70f)
                lineTo(size.width * 0.77f, size.height * 0.32f)
            }
            drawPath(path, c.bg, style = Stroke(2.5.dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
        } else {
            val sw = 2.dp.toPx()
            drawRoundRect(
                c.mute, topLeft = Offset(sw / 2, sw / 2), size = Size(size.width - sw, size.height - sw),
                cornerRadius = r, style = Stroke(sw),
            )
        }
    }
}

// ---- service -----------------------------------------------------------------------------------

private fun LazyListScope.serviceList(lists: ListsContent, margin: Dp) {
    val m = lists.state.catalogue.maintenance
    m.groups.forEachIndexed { gi, g ->
        item(key = "sg-" + g.id) {
            CapsHeading(
                g.title, Modifier.padding(start = margin, end = margin, top = if (gi == 0) (if (lists.tablet) 8.dp else 24.dp) else 32.dp, bottom = 8.dp),
                trailing = "${g.tasks.size} ${if (g.tasks.size == 1) "task" else "tasks"}",
            )
        }
        items(g.tasks.indices.toList(), key = { "st-${g.id}-$it" }) { i ->
            val t = g.tasks[i]
            val c = LocalRigColors.current
            Column {
                Column(Modifier.fillMaxWidth().padding(horizontal = margin, vertical = 12.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        if (t.codes.isNotEmpty()) Text(t.codes.joinToString(" · "), style = RigType.mono, color = c.acct)
                        if (t.basis == "toyota") {
                            if (t.codes.isNotEmpty()) Spacer(Modifier.width(8.dp))
                            Text("TOYOTA SCHEDULE", style = RigType.labelBold.copy(letterSpacing = 1.sp), color = c.mute)
                        }
                    }
                    Text(t.task, style = RigType.body, color = c.ink2, modifier = Modifier.padding(top = 4.dp))
                }
                Hairline(Modifier.padding(horizontal = margin))
            }
        }
    }
    if (m.note.isNotBlank()) {
        item(key = "service-note") {
            val c = LocalRigColors.current
            Text(m.note, style = RigType.label, color = c.mute, modifier = Modifier.padding(start = margin, end = margin, top = 24.dp))
        }
    }
}
