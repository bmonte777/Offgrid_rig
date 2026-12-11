package com.example.offgridrig.ui

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.foundation.Image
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
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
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
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChanged
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.offgridrig.data.AssetImages
import com.example.offgridrig.data.Item
import kotlinx.coroutines.delay

private data class Toast(val id: Int, val added: Boolean, val count: Int, val kg: String, val eur: String)

private const val RENDER_ASPECT = 1600f / 963f

/**
 * One gear item, as on its catalogue page (app/DESIGN.md, mockup Item / TabletGear).
 * Phone: a full screen over the tabs, hero at the top with back and Day/Night floating on it,
 * and its own bottom action bar. Tablet: the detail pane beside the list.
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

    Box(Modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize()) {
            key(item.id) {
                val scroll = rememberScrollState()
                Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(scroll)) {
                    if (tablet) TabletBody(state, item) else PhoneBody(state, item, onClose)
                }
            }
            Hairline()
            val section = cat.sectionById[item.section]
            ActionBar(
                state, item, prev, next,
                position = if (tablet && section != null) "${idx + 1} of ${siblings.size} in ${chipTitle(section)}" else null,
                onToggle = {
                    val added = state.toggleLoadOut(item.id)
                    toastSeq += 1
                    toast = Toast(toastSeq, added, state.loadOut.size, kg(state.loadOutWeightKg()), euro(state.loadOutCostEur()))
                },
            )
        }
        val t = toast
        LaunchedEffect(t?.id) { if (t != null) { delay(3000); if (toast?.id == t.id) toast = null } }
        AnimatedVisibility(
            visible = t != null, enter = fadeIn() + slideInVertically { it / 2 }, exit = fadeOut() + slideOutVertically { it / 2 },
            modifier = Modifier.align(Alignment.BottomCenter).padding(bottom = 96.dp, start = 16.dp, end = 16.dp),
        ) {
            if (t != null) LoadOutToast(t, tablet) { toast = null; state.openItem = null; state.tab = Tab.Lists }
        }
    }
}

@Composable
private fun PhoneBody(state: AppState, item: Item, onClose: (() -> Unit)?) {
    val c = LocalRigColors.current
    Box(Modifier.fillMaxWidth()) {
        Hero(item, Modifier.fillMaxWidth())
        Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
            if (onClose != null) FloatingBack(onClose)
            Spacer(Modifier.weight(1f))
            DayNightPill(state.night, { state.night = !state.night }, floating = true)
        }
        Caption(item, Modifier.align(Alignment.BottomStart).padding(start = 16.dp, bottom = 8.dp))
    }
    Column(Modifier.padding(horizontal = 16.dp)) {
        Spacer(Modifier.height(16.dp))
        CodeRow(state, item)
        Spacer(Modifier.height(16.dp))
        TitleBlock(item)
        Spacer(Modifier.height(16.dp))
        PriceRow(item)
    }
    Spacer(Modifier.height(24.dp))
    Hairline()
    Column(Modifier.padding(horizontal = 16.dp)) {
        Spacer(Modifier.height(24.dp))
        SpecTiles(item, columns = 2)
        Spacer(Modifier.height(16.dp))
        TextBlocks(item)
        Locator(state, item, link = "Open on the rig")
        Spacer(Modifier.height(24.dp))
        RunnerUp(item)
        DataNotes(item)
        Spacer(Modifier.height(24.dp))
    }
}

@Composable
private fun TabletBody(state: AppState, item: Item) {
    Column(Modifier.padding(horizontal = 32.dp, vertical = 24.dp)) {
        Row(Modifier.height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            Box(Modifier.width(380.dp).clip(RoundedCornerShape(16.dp))) {
                Hero(item, Modifier.fillMaxWidth())
                Caption(item, Modifier.align(Alignment.BottomStart).padding(start = 12.dp, bottom = 8.dp))
            }
            Column(Modifier.weight(1f).fillMaxHeight()) {
                CodeRow(state, item)
                Spacer(Modifier.height(16.dp))
                TitleBlock(item)
                Spacer(Modifier.weight(1f).heightIn(min = 16.dp))
                PriceRow(item, stacked = true)
            }
        }
        Spacer(Modifier.height(24.dp))
        SpecTiles(item, columns = 4)
        Spacer(Modifier.height(32.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(32.dp)) {
            Column(Modifier.weight(1f)) { TextBlocks(item) }
            Column(Modifier.width(280.dp)) {
                Locator(state, item, link = "On the rig")
                Spacer(Modifier.height(16.dp))
                RunnerUp(item)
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
        NotPicturedPanel(item.notPictured, modifier.aspectRatio(RENDER_ASPECT))
        return
    }
    val bmp = rememberAssetBitmap(AssetImages.render(item.image))
    var scale by remember(item.id) { mutableFloatStateOf(1f) }
    var offset by remember(item.id) { mutableStateOf(Offset.Zero) }
    var box by remember { mutableStateOf(IntSize.Zero) }
    fun clamp(o: Offset, s: Float): Offset {
        val mx = box.width * (s - 1f) / 2f
        val my = box.height * (s - 1f) / 2f
        return Offset(o.x.coerceIn(-mx, mx), o.y.coerceIn(-my, my))
    }
    Box(
        modifier.aspectRatio(RENDER_ASPECT).background(c.tint).clipToBounds()
            .onSizeChanged { box = it }
            // One finger scrolls the page; two fingers zoom. Once zoomed, one finger pans the render.
            .pointerInput(item.id) {
                awaitEachGesture {
                    awaitFirstDown(requireUnconsumed = false)
                    do {
                        val event = awaitPointerEvent()
                        val fingers = event.changes.count { it.pressed }
                        if (fingers >= 2 || scale > 1.01f) {
                            val s = (scale * event.calculateZoom()).coerceIn(1f, 4f)
                            scale = s
                            offset = if (s <= 1.01f) Offset.Zero else clamp(offset + event.calculatePan(), s)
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
            Image(
                img, contentDescription = "${item.make} ${item.model}, studio render", contentScale = ContentScale.Crop,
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
    val text = item.weight.caption.ifBlank { kg(item.weight.unitKg) } + if (item.quantity > 1) " each" else ""
    Text(text, style = RigType.mono, color = c.mute, modifier = modifier)
}

@Composable
private fun FloatingBack(onClick: () -> Unit) {
    val c = LocalRigColors.current
    Box(
        Modifier.size(48.dp).clip(CircleShape).clickable(role = Role.Button, onClickLabel = "Back to gear list", onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Box(
            Modifier.size(40.dp).then(if (c.night) Modifier else Modifier.shadow(4.dp, CircleShape))
                .clip(CircleShape).background(if (c.night) c.tint else c.bg),
            contentAlignment = Alignment.Center,
        ) { LineIcon(Glyph.Back, c.ink) }
    }
}

// ---- title, price, specs ---------------------------------------------------------------------

@Composable
private fun CodeRow(state: AppState, item: Item) {
    val c = LocalRigColors.current
    val section = state.catalogue.sectionById[item.section]
    Row(verticalAlignment = Alignment.CenterVertically) {
        Text(item.code, style = RigType.monoBold, color = c.acct)
        Spacer(Modifier.width(8.dp))
        Text(
            "${section?.let { chipTitle(it) } ?: ""} · ${item.subcategory}".uppercase(),
            style = RigType.label.copy(letterSpacing = 1.4.sp), color = c.mute,
            modifier = Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis,
        )
        Spacer(Modifier.width(8.dp))
        TierTag(item.tier)
    }
}

@Composable
private fun TitleBlock(item: Item) {
    val c = LocalRigColors.current
    if (item.make.isNotBlank()) Text(item.make.uppercase(), style = RigType.label.copy(letterSpacing = 1.9.sp), color = c.mute)
    Text(
        item.model.ifBlank { item.shortName }.uppercase(), style = RigType.display.copy(lineHeight = 34.sp), color = c.ink,
        modifier = Modifier.padding(top = 4.dp),
    )
    if (item.subtitle.isNotBlank()) Text(item.subtitle, style = RigType.body, color = c.mute, modifier = Modifier.padding(top = 4.dp))
}

private fun priceNote(item: Item): String {
    val p = item.price
    val basis = buildString {
        append(p.basis)
        val m = p.month
        if (m != null && !p.basis.contains(m)) append(if (isEmpty()) m else ", $m")
    }
    return listOfNotNull(
        if (item.quantity > 1) "each · ${item.quantity} needed, ${euro(p.lineEur)}" else null,
        basis.ifBlank { null },
    ).joinToString(" · ")
}

@Composable
private fun PriceRow(item: Item, stacked: Boolean = false) {
    val c = LocalRigColors.current
    if (stacked) {
        Text(item.price.display, style = RigType.figure, color = c.acct)
        Text(priceNote(item), style = RigType.label, color = c.mute, modifier = Modifier.padding(top = 4.dp))
    } else {
        Row(verticalAlignment = Alignment.Bottom) {
            Text(item.price.display, style = RigType.figure, color = c.acct)
            Spacer(Modifier.width(12.dp))
            Text(priceNote(item), style = RigType.label, color = c.mute, modifier = Modifier.padding(bottom = 3.dp))
        }
    }
}

@Composable
private fun SpecTiles(item: Item, columns: Int) {
    val c = LocalRigColors.current
    var all by remember(item.id) { mutableStateOf(false) }
    val first = item.specs.take(4)
    if (first.isEmpty()) return
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        for (rowSpecs in first.chunked(columns)) {
            Row(Modifier.height(IntrinsicSize.Min), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                for (s in rowSpecs) {
                    Column(Modifier.weight(1f).fillMaxHeight().clip(RoundedCornerShape(16.dp)).background(c.tint).padding(16.dp)) {
                        // Long values (sizes) step down to 16 so they are never cut.
                        val style = if (s.value.length > 11) RigType.monoLarge.copy(fontSize = 16.sp, lineHeight = 20.sp) else RigType.monoLarge
                        Text(s.value, style = style, color = c.ink)
                        Spacer(Modifier.height(8.dp))
                        Text(
                            buildAnnotatedString {
                                withStyle(SpanStyle(fontWeight = FontWeight.Bold, letterSpacing = 1.sp)) { append(s.label.uppercase()) }
                                if (s.note.isNotBlank()) append(" · ${s.note}")
                            },
                            style = RigType.label, color = c.mute,
                        )
                    }
                }
                repeat(columns - rowSpecs.size) { Spacer(Modifier.weight(1f)) }
            }
        }
    }
    if (item.specs.size > 4) {
        Text(
            if (all) "Hide specs" else "See all ${item.specs.size} specs",
            style = RigType.bodyBold, color = c.acct,
            modifier = Modifier.padding(top = 8.dp).clip(RoundedCornerShape(8.dp)).clickable(role = Role.Button) { all = !all }
                .heightIn(min = 48.dp).padding(vertical = 12.dp),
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
private fun BlockHeading(title: String, modifier: Modifier = Modifier, trailing: (@Composable () -> Unit)? = null) {
    val c = LocalRigColors.current
    Row(modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.size(8.dp).background(c.acc))
        Spacer(Modifier.width(8.dp))
        Text(title.uppercase(), style = RigType.labelBold.copy(letterSpacing = 1.7.sp), color = c.ink, modifier = Modifier.weight(1f))
        trailing?.invoke()
    }
}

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
    BlockHeading(title)
    Spacer(Modifier.height(8.dp))
    Text(text, style = RigType.body, color = c.ink2)
    Spacer(Modifier.height(24.dp))
}

@Composable
private fun Locator(state: AppState, item: Item, link: String) {
    val c = LocalRigColors.current
    val zone = state.catalogue.zoneById[item.zone]
    val onDrawing = zone?.on?.get("outside")?.rect != null
    Column(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(c.tint)
            .clickable(role = Role.Button, onClickLabel = "Open the Rig") { state.openRig(item.zone) }
            .padding(16.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("WHERE IT GOES", style = RigType.labelBold.copy(letterSpacing = 1.7.sp), color = c.ink, modifier = Modifier.weight(1f))
            Text(link, style = RigType.labelBold, color = c.acct)
        }
        if (onDrawing) {
            Spacer(Modifier.height(12.dp))
            RigDrawing(state.catalogue, "outside", zoneId = item.zone)
        }
        Spacer(Modifier.height(12.dp))
        Text(
            buildAnnotatedString {
                withStyle(SpanStyle(fontWeight = FontWeight.Bold, color = c.ink)) {
                    append(item.zoneLabel.ifBlank { zone?.label ?: item.zone }.trimEnd('.') + ".")
                }
                if (item.locationNote.isNotBlank()) append(" " + item.locationNote)
            },
            style = RigType.label, color = c.mute,
        )
    }
}

@Composable
private fun RunnerUp(item: Item) {
    val c = LocalRigColors.current
    if (item.runnerUp.isBlank()) return
    val pick = item.runnerUpPick
    // The text reads "Name: why"; the card shows "Name. Why" with the name in bold.
    val colon = item.runnerUp.indexOf(": ")
    val name = if (colon in 1..120) item.runnerUp.substring(0, colon) else ""
    val rest = if (name.isNotEmpty()) item.runnerUp.substring(colon + 2) else item.runnerUp
    Column(Modifier.fillMaxWidth().border(1.dp, c.rule, RoundedCornerShape(16.dp)).padding(16.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("RUNNER-UP", style = RigType.labelBold.copy(letterSpacing = 1.7.sp), color = c.ink, modifier = Modifier.weight(1f))
            val fig = listOfNotNull(pick.priceEur?.let { euro(it) }, pick.weightKg?.let { kg(it) }).joinToString(" · ")
            if (fig.isNotBlank()) Text(fig, style = RigType.monoBold, color = c.ink)
        }
        Spacer(Modifier.height(8.dp))
        Text(
            buildAnnotatedString {
                if (name.isNotEmpty()) {
                    withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(name.trimEnd('.') + ". ") }
                }
                append(rest)
            },
            style = RigType.body, color = c.ink2,
        )
    }
    Spacer(Modifier.height(24.dp))
}

@Composable
private fun DataNotes(item: Item) {
    val c = LocalRigColors.current
    val note = item.dataNote.trim().let { n ->
        if (n.length > 1 && n[0].isUpperCase() && n[1].isLowerCase()) n.replaceFirstChar { it.lowercase() } else n
    }
    val parts = listOfNotNull(
        note.ifBlank { null }?.let { if (it.endsWith(".")) it else "$it." },
        listOf(item.price.source, item.confidence).filter { it.isNotBlank() }.joinToString(" · ").ifBlank { null }?.let { "$it." },
        item.partNumber.ifBlank { null }?.let { "Part no. $it." },
        item.pdfPage?.let { "Catalogue page $it." },
    )
    Text("Data notes: " + parts.joinToString(" "), style = RigType.label, color = c.mute)
}

// ---- bottom action bar and toast -------------------------------------------------------------

@Composable
private fun ActionBar(state: AppState, item: Item, prev: Item?, next: Item?, position: String?, onToggle: () -> Unit) {
    val c = LocalRigColors.current
    val starred = item.id in state.loadOut
    Row(
        Modifier.fillMaxWidth().height(88.dp).background(c.bg).padding(horizontal = if (position != null) 32.dp else 16.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        StepButton(Glyph.Prev, prev?.let { "Previous item, ${it.code}" }) { prev?.let { state.openItem = it.id } }
        StepButton(Glyph.Next, next?.let { "Next item, ${it.code}" }) { next?.let { state.openItem = it.id } }
        if (position != null) {
            Text(position, style = RigType.label, color = c.mute, modifier = Modifier.weight(1f).padding(start = 8.dp))
        }
        val shape = RoundedCornerShape(28.dp)
        Row(
            Modifier.then(if (position != null) Modifier.width(280.dp) else Modifier.weight(1f)).height(56.dp)
                .then(if (!starred && !c.night) Modifier.shadow(6.dp, shape, ambientColor = c.acct, spotColor = c.acct) else Modifier)
                .clip(shape)
                .background(if (starred) Color.Transparent else c.acct, shape)
                .border(2.dp, c.acct, shape)
                .clickable(role = Role.Button, onClick = onToggle),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.Center,
        ) {
            val fg = if (starred) c.acct else c.onAcct
            LineIcon(if (starred) Glyph.StarFilled else Glyph.Star, fg)
            Spacer(Modifier.width(8.dp))
            Text(if (starred) "In your load-out" else "Add to load-out", style = RigType.bodyBold, color = fg)
        }
    }
}

@Composable
private fun StepButton(glyph: Glyph, label: String?, onClick: () -> Unit) {
    val c = LocalRigColors.current
    val enabled = label != null
    Box(
        Modifier.size(48.dp).clip(CircleShape).border(1.dp, c.rule, CircleShape)
            .clickable(enabled = enabled, role = Role.Button, onClickLabel = label, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) { LineIcon(glyph, if (enabled) c.ink else c.rule) }
}

@Composable
private fun LoadOutToast(t: Toast, tablet: Boolean, onView: () -> Unit) {
    val c = LocalRigColors.current
    // The peak moment: the load-out totals right after adding.
    val bg = if (c.night) Color(0xFF2A0907) else c.ink
    val fg = if (c.night) c.ink else Color.White
    Row(
        Modifier.then(if (tablet) Modifier.width(440.dp) else Modifier.fillMaxWidth())
            .then(if (c.night) Modifier else Modifier.shadow(12.dp, RoundedCornerShape(16.dp)))
            .clip(RoundedCornerShape(16.dp)).background(bg)
            .padding(start = 16.dp, end = 8.dp, top = 12.dp, bottom = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        LineIcon(if (t.added) Glyph.StarFilled else Glyph.Star, c.acc)
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f)) {
            Text(if (t.added) "Added to your load-out" else "Removed from your load-out", style = RigType.bodyBold, color = fg)
            Text("${t.count} ${if (t.count == 1) "item" else "items"} · ${t.kg} · ${t.eur}", style = RigType.label, color = fg)
        }
        Box(
            Modifier.heightIn(min = 48.dp).clip(RoundedCornerShape(24.dp)).clickable(role = Role.Button, onClick = onView)
                .padding(horizontal = 12.dp),
            contentAlignment = Alignment.Center,
        ) { Text("View", style = RigType.bodyBold, color = c.acc) }
    }
}
