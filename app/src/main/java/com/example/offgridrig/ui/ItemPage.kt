package com.example.offgridrig.ui

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.calculatePan
import androidx.compose.foundation.gestures.calculateZoom
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChanged
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import com.example.offgridrig.data.AssetImages
import com.example.offgridrig.data.Item
import kotlinx.coroutines.delay

private data class Toast(val id: Int, val added: Boolean, val count: Int, val kg: String, val eur: String)

/**
 * One gear item, as on its catalogue page. Phone: a full screen over the tabs with its own bottom
 * action bar. Tablet: the detail pane beside the list, hero and title block in a row.
 */
@Composable
fun ItemPage(state: AppState, item: Item, tablet: Boolean, onClose: (() -> Unit)?) {
    val c = LocalRigColors.current
    val cat = state.catalogue
    val siblings = remember(item.section) { cat.sectionItems(item.section) }
    val idx = siblings.indexOfFirst { it.id == item.id }
    val prev = siblings.getOrNull(idx - 1)
    val next = siblings.getOrNull(idx + 1)
    var toast by remember { mutableStateOf<Toast?>(null) }
    var toastSeq by remember { mutableIntStateOf(0) }
    val margin = if (tablet) 32.dp else 16.dp

    Box(Modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize()) {
            // top bar
            Row(
                Modifier.fillMaxWidth().height(64.dp).padding(horizontal = if (tablet) 24.dp else 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                if (onClose != null) IconButton(Glyph.Back, "Back", onClose)
                Spacer(Modifier.width(if (onClose != null) 4.dp else 8.dp))
                val section = cat.sectionById[item.section]
                Column(Modifier.weight(1f)) {
                    Text(
                        "${section?.number ?: ""} ${section?.shortTitle ?: ""}".uppercase(), style = RigType.labelBold, color = c.mute,
                        maxLines = 1, overflow = TextOverflow.Ellipsis,
                    )
                    Text("${idx + 1} of ${siblings.size} in this section", style = RigType.label, color = c.mute)
                }
                if (!tablet) DayNightPill(state.night, { state.night = !state.night }, Modifier.padding(end = 8.dp))
            }
            Hairline()
            key(item.id) {
                val scroll = rememberScrollState()
                Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(scroll).padding(bottom = 32.dp)) {
                    if (tablet) TabletBody(state, item, margin) else PhoneBody(state, item, margin)
                }
            }
            Hairline()
            ActionBar(
                state, item, prev, next, margin,
                onToggle = {
                    val added = state.toggleLoadOut(item.id)
                    toastSeq += 1
                    toast = Toast(toastSeq, added, state.loadOut.size, kg(state.loadOutWeightKg()), euro(state.loadOutCostEur()))
                },
            )
        }
        val t = toast
        LaunchedEffect(t?.id) { if (t != null) { delay(2800); if (toast?.id == t.id) toast = null } }
        AnimatedVisibility(
            visible = t != null, enter = fadeIn() + slideInVertically { it / 2 }, exit = fadeOut() + slideOutVertically { it / 2 },
            modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 88.dp, start = margin, end = margin),
        ) {
            if (t != null) LoadOutToast(t, tablet)
        }
    }
}

@Composable
private fun PhoneBody(state: AppState, item: Item, margin: androidx.compose.ui.unit.Dp) {
    Hero(item, Modifier.fillMaxWidth())
    Caption(item, Modifier.padding(horizontal = margin, vertical = 8.dp))
    Column(Modifier.padding(horizontal = margin)) {
        Spacer(Modifier.height(8.dp))
        TitleBlock(state, item)
        Spacer(Modifier.height(16.dp))
        PriceBlock(item)
        Spacer(Modifier.height(24.dp))
        SpecTiles(item, columns = 2)
        Spacer(Modifier.height(24.dp))
        TextBlocks(item)
        Spacer(Modifier.height(24.dp))
        Locator(state, item)
        Spacer(Modifier.height(24.dp))
        RunnerUp(item)
        Spacer(Modifier.height(24.dp))
        DataNotes(item)
    }
}

@Composable
private fun TabletBody(state: AppState, item: Item, margin: androidx.compose.ui.unit.Dp) {
    Column(Modifier.padding(horizontal = margin)) {
        Spacer(Modifier.height(24.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            Column(Modifier.weight(1.15f)) {
                Hero(item, Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)))
                Caption(item, Modifier.padding(vertical = 8.dp))
            }
            Column(Modifier.weight(1f)) {
                TitleBlock(state, item)
                Spacer(Modifier.height(16.dp))
                PriceBlock(item)
            }
        }
        Spacer(Modifier.height(24.dp))
        SpecTiles(item, columns = 4)
        Spacer(Modifier.height(32.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(32.dp)) {
            Column(Modifier.weight(1.5f)) { TextBlocks(item) }
            Column(Modifier.weight(1f)) {
                Locator(state, item)
                Spacer(Modifier.height(24.dp))
                RunnerUp(item)
                Spacer(Modifier.height(24.dp))
                DataNotes(item)
            }
        }
    }
}

// ---- hero with pinch zoom ----------------------------------------------------------------------

@Composable
private fun Hero(item: Item, modifier: Modifier) {
    val c = LocalRigColors.current
    if (item.image == null) {
        NotPicturedPanel(item.notPictured, modifier.aspectRatio(1600f / 963f))
        return
    }
    val bmp = rememberAssetBitmap(AssetImages.render(item.image))
    val aspect = bmp?.let { it.width.toFloat() / it.height } ?: (1600f / 963f)
    var scale by remember(item.id) { mutableFloatStateOf(1f) }
    var offset by remember(item.id) { mutableStateOf(Offset.Zero) }
    var box by remember { mutableStateOf(IntSize.Zero) }
    fun clamp(o: Offset, s: Float): Offset {
        val mx = box.width * (s - 1f) / 2f
        val my = box.height * (s - 1f) / 2f
        return Offset(o.x.coerceIn(-mx, mx), o.y.coerceIn(-my, my))
    }
    Box(
        modifier.aspectRatio(aspect).background(c.tint).clipToBounds()
            .onSizeChanged { box = it }
            // One finger scrolls the page; two fingers zoom. Once zoomed, one finger pans the render.
            .pointerInput(item.id) {
                awaitEachGesture {
                    awaitFirstDown(requireUnconsumed = false)
                    do {
                        val event = awaitPointerEvent()
                        val fingers = event.changes.count { it.pressed }
                        if (fingers >= 2 || scale > 1.01f) {
                            val zoom = event.calculateZoom()
                            val pan = event.calculatePan()
                            val s = (scale * zoom).coerceIn(1f, 4f)
                            scale = s
                            offset = if (s <= 1.01f) Offset.Zero else clamp(offset + pan, s)
                            event.changes.forEach { if (it.positionChanged()) it.consume() }
                        }
                    } while (event.changes.any { it.pressed })
                }
            }
            .pointerInput(item.id) {
                detectTapGestures(onDoubleTap = {
                    if (scale > 1.01f) {
                        scale = 1f
                        offset = Offset.Zero
                    } else {
                        scale = 2.5f
                    }
                })
            },
    ) {
        if (bmp != null) {
            val img = remember(bmp) { bmp.asImageBitmap() }
            androidx.compose.foundation.Image(
                img, contentDescription = "${item.make} ${item.model}", contentScale = ContentScale.Fit,
                colorFilter = if (c.night) NightImageFilter else null,
                modifier = Modifier.fillMaxSize().graphicsLayer {
                    scaleX = scale; scaleY = scale; translationX = offset.x; translationY = offset.y
                },
            )
        }
    }
}

@Composable
private fun Caption(item: Item, modifier: Modifier) {
    val c = LocalRigColors.current
    val text = item.weight.caption.ifBlank { kg(item.weight.unitKg) }
    Text(text, style = RigType.mono, color = c.mute, modifier = modifier)
}

// ---- title, price, specs ---------------------------------------------------------------------

@Composable
private fun TitleBlock(state: AppState, item: Item) {
    val c = LocalRigColors.current
    val section = state.catalogue.sectionById[item.section]
    Row(verticalAlignment = Alignment.CenterVertically) {
        Text(item.code, style = RigType.monoBold, color = c.acct)
        Spacer(Modifier.width(8.dp))
        Text(
            "${section?.shortTitle ?: ""} · ${item.subcategory}", style = RigType.label, color = c.mute,
            modifier = Modifier.weight(1f, fill = false), maxLines = 1, overflow = TextOverflow.Ellipsis,
        )
        Spacer(Modifier.width(8.dp))
        TierTag(item.tier)
    }
    Spacer(Modifier.height(12.dp))
    if (item.make.isNotBlank()) Text(item.make.uppercase(), style = RigType.labelBold, color = c.mute)
    Text(item.modelFull.ifBlank { item.model.ifBlank { item.shortName } }, style = RigType.display, color = c.ink)
    if (item.subtitle.isNotBlank() && item.subtitle != item.modelFull) {
        Spacer(Modifier.height(4.dp))
        Text(item.subtitle, style = RigType.body, color = c.ink2)
    }
}

@Composable
private fun PriceBlock(item: Item) {
    val c = LocalRigColors.current
    val p = item.price
    Row(verticalAlignment = Alignment.Bottom) {
        Text(p.display, style = RigType.figure, color = c.acc)
        if (p.qtySuffix.isNotBlank()) Text(p.qtySuffix, style = RigType.title, color = c.mute, modifier = Modifier.padding(start = 4.dp, bottom = 2.dp))
    }
    Spacer(Modifier.height(4.dp))
    val perUnit = if (item.quantity > 1) "${euro(p.unitEur)} each × ${item.quantity} · line ${euro(p.lineEur)}" else "Line total ${euro(p.lineEur)}"
    Text(perUnit, style = RigType.mono, color = c.ink2)
    val basis = listOfNotNull(
        p.basis.ifBlank { null },
        p.month?.takeIf { m -> !p.basis.contains(m) },
    ).joinToString(" · ")
    if (basis.isNotBlank()) Text(basis, style = RigType.label, color = c.mute)
    val w = item.weight
    Spacer(Modifier.height(4.dp))
    Text(
        if (item.quantity > 1) "${kg(w.unitKg)} each · line ${kg(w.lineKg)}" else "Weight ${kg(w.lineKg)}",
        style = RigType.mono, color = c.ink2,
    )
}

@Composable
private fun SpecTiles(item: Item, columns: Int) {
    val c = LocalRigColors.current
    var all by remember(item.id) { mutableStateOf(false) }
    val first = item.specs.take(4)
    if (first.isEmpty()) return
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        for (rowSpecs in first.chunked(columns)) {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                for (s in rowSpecs) {
                    Column(
                        Modifier.weight(1f).heightIn(min = 88.dp).clip(RoundedCornerShape(16.dp)).background(c.tint).padding(16.dp),
                        verticalArrangement = Arrangement.SpaceBetween,
                    ) {
                        Text(
                            s.value + if (s.note.isNotBlank() && s.note.length <= 4) " ${s.note}" else "",
                            style = RigType.monoLarge, color = c.ink, maxLines = 2, overflow = TextOverflow.Ellipsis,
                        )
                        Spacer(Modifier.height(8.dp))
                        Text(s.label.uppercase(), style = RigType.labelBold, color = c.mute)
                    }
                }
                repeat(columns - rowSpecs.size) { Spacer(Modifier.weight(1f)) }
            }
        }
    }
    if (item.specs.size > 4 || item.specs.any { it.note.length > 4 }) {
        Spacer(Modifier.height(8.dp))
        Text(
            if (all) "Hide specs" else "See all specs (${item.specs.size})",
            style = RigType.bodyBold, color = c.acct,
            modifier = Modifier.clip(RoundedCornerShape(8.dp)).clickable(role = Role.Button) { all = !all }
                .heightIn(min = 48.dp).padding(vertical = 12.dp, horizontal = 4.dp),
        )
        if (all) {
            Column {
                for (s in item.specs) {
                    Row(Modifier.fillMaxWidth().padding(vertical = 8.dp)) {
                        Text(s.label, style = RigType.label, color = c.mute, modifier = Modifier.weight(0.4f))
                        Column(Modifier.weight(0.6f)) {
                            Text(s.value, style = RigType.mono, color = c.ink)
                            if (s.note.isNotBlank()) Text(s.note, style = RigType.label, color = c.mute)
                        }
                    }
                    Hairline()
                }
            }
        }
    }
}

// ---- text, locator, runner-up, notes ---------------------------------------------------------

@Composable
private fun TextBlocks(item: Item) {
    Paragraph("What it's for", item.purpose)
    Paragraph("Why this one", item.whyThisOne)
    Paragraph("Install & mounting", item.install)
}

@Composable
private fun Paragraph(title: String, text: String) {
    val c = LocalRigColors.current
    if (text.isBlank()) return
    SectionHeading(title)
    Spacer(Modifier.height(6.dp))
    Text(text, style = RigType.body, color = c.ink2)
    Spacer(Modifier.height(20.dp))
}

@Composable
private fun Locator(state: AppState, item: Item) {
    val c = LocalRigColors.current
    val zone = state.catalogue.zoneById[item.zone]
    val onDrawing = zone?.on?.get("outside")?.rect != null
    SectionHeading("Where it goes")
    Spacer(Modifier.height(8.dp))
    Column(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(c.tint)
            .clickable(role = Role.Button, onClickLabel = "Open the Rig") { state.openRig(item.zone) }
            .padding(16.dp),
    ) {
        if (onDrawing) RigDrawing(state.catalogue, "outside", zoneId = item.zone)
        Spacer(Modifier.height(12.dp))
        Row(verticalAlignment = Alignment.CenterVertically) {
            if (item.zoneNumber != null) {
                Box(Modifier.size(24.dp).clip(RoundedCornerShape(12.dp)).background(c.acc), contentAlignment = Alignment.Center) {
                    Text(item.zoneNumber.toString(), style = RigType.monoBold, color = c.onAcct)
                }
                Spacer(Modifier.width(8.dp))
            } else {
                LineIcon(Glyph.Pin, c.acc, size = 20.dp)
                Spacer(Modifier.width(8.dp))
            }
            Text(item.zoneLabel.ifBlank { zone?.label ?: item.zone }, style = RigType.bodyBold, color = c.ink, modifier = Modifier.weight(1f))
            LineIcon(Glyph.Next, c.mute, size = 20.dp)
        }
        if (item.locationNote.isNotBlank()) {
            Spacer(Modifier.height(6.dp))
            Text(item.locationNote, style = RigType.label, color = c.ink2)
        }
    }
}

@Composable
private fun RunnerUp(item: Item) {
    val c = LocalRigColors.current
    if (item.runnerUp.isBlank() && item.runnerUpPick.model == null) return
    val pick = item.runnerUpPick
    val name = listOfNotNull(pick.make, pick.model).joinToString(" ")
    // The text repeats the runner-up's name before a colon; the card shows the name as its title.
    val body = if (name.isNotBlank() && item.runnerUp.startsWith(name)) item.runnerUp.substringAfter(": ", item.runnerUp) else item.runnerUp
    SectionHeading("Runner-up")
    Spacer(Modifier.height(8.dp))
    Column(Modifier.fillMaxWidth().border(1.dp, c.rule, RoundedCornerShape(16.dp)).padding(16.dp)) {
        if (name.isNotBlank()) Text(name, style = RigType.title, color = c.ink)
        if (pick.priceEur != null || pick.weightKg != null) {
            Text(
                listOfNotNull(pick.priceEur?.let { euro(it) }, pick.weightKg?.let { kg(it) }).joinToString("  ·  "),
                style = RigType.mono, color = c.acct,
            )
        }
        if (body.isNotBlank()) {
            Spacer(Modifier.height(8.dp))
            Text(body, style = RigType.body, color = c.ink2)
        }
    }
}

@Composable
private fun DataNotes(item: Item) {
    val c = LocalRigColors.current
    SectionHeading("Data notes")
    Spacer(Modifier.height(8.dp))
    if (item.dataNote.isNotBlank()) {
        Text(item.dataNote, style = RigType.body, color = c.ink2)
        Spacer(Modifier.height(8.dp))
    }
    NoteLine("Confidence", item.confidence)
    NoteLine("Price source", item.price.source)
    NoteLine("Part number", item.partNumber)
    NoteLine("Catalogue page", item.pdfPage?.toString() ?: "")
}

@Composable
private fun NoteLine(label: String, value: String) {
    val c = LocalRigColors.current
    if (value.isBlank()) return
    Row(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
        Text(label, style = RigType.label, color = c.mute, modifier = Modifier.width(112.dp))
        Text(value, style = RigType.mono, color = c.ink2, modifier = Modifier.weight(1f))
    }
}

// ---- bottom action bar and toast -------------------------------------------------------------

@Composable
private fun ActionBar(state: AppState, item: Item, prev: Item?, next: Item?, margin: androidx.compose.ui.unit.Dp, onToggle: () -> Unit) {
    val c = LocalRigColors.current
    val starred = item.id in state.loadOut
    Row(
        Modifier.fillMaxWidth().height(72.dp).background(c.bg).padding(horizontal = margin - 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        StepButton(Glyph.Prev, prev?.code, "Previous item", enabled = prev != null) { prev?.let { state.openItem = it.id } }
        StepButton(Glyph.Next, next?.code, "Next item", enabled = next != null, trailing = true) { next?.let { state.openItem = it.id } }
        Spacer(Modifier.weight(1f))
        val shape = RoundedCornerShape(24.dp)
        Row(
            Modifier.height(48.dp).clip(shape)
                .then(if (starred) Modifier.border(1.5.dp, c.acct, shape) else Modifier.background(c.acct, shape))
                .clickable(role = Role.Button, onClick = onToggle).padding(horizontal = 20.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            LineIcon(if (starred) Glyph.StarFilled else Glyph.Star, if (starred) c.acct else c.onAcct, size = 20.dp)
            Spacer(Modifier.width(8.dp))
            Text(
                if (starred) "In load-out" else "Add to load-out",
                style = RigType.bodyBold, color = if (starred) c.acct else c.onAcct,
            )
        }
    }
}

@Composable
private fun StepButton(glyph: Glyph, code: String?, label: String, enabled: Boolean, trailing: Boolean = false, onClick: () -> Unit) {
    val c = LocalRigColors.current
    val color = if (enabled) c.ink else c.rule
    Row(
        Modifier.height(48.dp).clip(RoundedCornerShape(24.dp))
            .clickable(enabled = enabled, role = Role.Button, onClickLabel = label, onClick = onClick)
            .padding(horizontal = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (!trailing) LineIcon(glyph, color, size = 20.dp)
        Text(code ?: "—", style = RigType.mono, color = if (enabled) c.ink2 else c.rule, modifier = Modifier.padding(horizontal = 4.dp))
        if (trailing) LineIcon(glyph, color, size = 20.dp)
    }
}

@Composable
private fun LoadOutToast(t: Toast, tablet: Boolean) {
    val c = LocalRigColors.current
    // The peak moment: the load-out totals right after adding. Dark card by day, red outline at night.
    val bg = if (c.night) Color.Black else c.ink
    val fg = if (c.night) c.ink else Color.White
    Column(
        Modifier.then(if (tablet) Modifier.width(420.dp) else Modifier.fillMaxWidth())
            .clip(RoundedCornerShape(24.dp)).background(bg)
            .then(if (c.night) Modifier.border(1.dp, c.rule, RoundedCornerShape(24.dp)) else Modifier)
            .padding(horizontal = 20.dp, vertical = 16.dp),
    ) {
        Text(if (t.added) "ADDED TO LOAD-OUT" else "REMOVED FROM LOAD-OUT", style = RigType.labelBold, color = if (c.night) c.mute else c.tierLight)
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            ToastFigure(t.count.toString(), if (t.count == 1) "item" else "items", fg)
            ToastFigure(t.kg, "weight", fg)
            ToastFigure(t.eur, "cost", fg)
        }
    }
}

@Composable
private fun ToastFigure(value: String, label: String, fg: Color) {
    Column {
        Text(value, style = RigType.title, color = fg)
        Text(label, style = RigType.label, color = fg.copy(alpha = 0.7f))
    }
}

@Composable
private fun IconButton(glyph: Glyph, label: String, onClick: () -> Unit) {
    val c = LocalRigColors.current
    Box(
        Modifier.size(48.dp).clip(RoundedCornerShape(24.dp)).clickable(role = Role.Button, onClickLabel = label, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) { LineIcon(glyph, c.ink) }
}
