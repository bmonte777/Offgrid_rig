package com.example.offgridrig.ui

import android.graphics.Bitmap
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Fill
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.example.offgridrig.data.AssetImages
import com.example.offgridrig.data.Catalogue
import com.example.offgridrig.data.SvgLoader
import com.example.offgridrig.data.Zone
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.TextStyle
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.util.Locale
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

// ---- formatting -------------------------------------------------------------------------------

fun euro(v: Double?): String = when {
    v == null -> "—"
    v >= 100 -> "€" + String.format(Locale.UK, "%,.0f", v)
    else -> "€" + String.format(Locale.UK, "%,.2f", v).removeSuffix(".00")
}

fun kg(v: Double?): String = when {
    v == null -> "—"
    v < 1 -> String.format(Locale.UK, "%.2f kg", v)
    v < 100 -> String.format(Locale.UK, "%.1f kg", v)
    else -> String.format(Locale.UK, "%,.0f kg", v)
}

fun tierLabel(tier: String) = tier.replaceFirstChar { it.uppercase() }

// ---- line icons (drawn, so they follow the theme ink and stay crisp at any size) ---------------

enum class Glyph { Rig, Gear, Budgets, Lists, Sun, Moon, Search, Close, Back, Prev, Next, Star, StarFilled, NotPictured, Pin }

@Composable
fun LineIcon(glyph: Glyph, color: Color, modifier: Modifier = Modifier, size: Dp = 24.dp) {
    Canvas(modifier.size(size)) { drawGlyph(glyph, color) }
}

private fun DrawScope.drawGlyph(g: Glyph, color: Color) {
    val u = size.minDimension / 24f
    val st = Stroke(width = 1.75f * u, cap = StrokeCap.Round, join = StrokeJoin.Round)
    fun p(vararg pts: Float, close: Boolean = false) = Path().apply {
        moveTo(pts[0] * u, pts[1] * u)
        var i = 2
        while (i + 1 < pts.size) { lineTo(pts[i] * u, pts[i + 1] * u); i += 2 }
        if (close) close()
    }
    when (g) {
        Glyph.Rig -> {
            drawPath(p(2f, 16f, 2f, 9f, 13f, 9f, 13f, 16f, close = true), color, style = st)
            drawPath(p(13f, 11f, 18f, 11f, 21f, 14f, 21f, 16f, 13f, 16f), color, style = st)
            drawCircle(color, 2f * u, Offset(6.5f * u, 17.5f * u), style = st)
            drawCircle(color, 2f * u, Offset(17f * u, 17.5f * u), style = st)
        }
        Glyph.Gear -> {
            for ((x, y) in listOf(3f to 3f, 13f to 3f, 3f to 13f, 13f to 13f))
                drawRoundRect(color, Offset(x * u, y * u), Size(8f * u, 8f * u), CornerRadius(1.5f * u), style = st)
        }
        Glyph.Budgets -> {
            drawPath(p(3f, 21f, 21f, 21f), color, style = st)
            drawRoundRect(color, Offset(5f * u, 12f * u), Size(3.5f * u, 9f * u), CornerRadius(0.5f * u), style = st)
            drawRoundRect(color, Offset(10.25f * u, 5f * u), Size(3.5f * u, 16f * u), CornerRadius(0.5f * u), style = st)
            drawRoundRect(color, Offset(15.5f * u, 9f * u), Size(3.5f * u, 12f * u), CornerRadius(0.5f * u), style = st)
        }
        Glyph.Lists -> {
            for (y in listOf(5f, 12f, 19f)) {
                drawPath(p(3f, y, 4.5f, y + 1.5f, 7f, y - 1.5f), color, style = st)
                drawPath(p(10f, y, 21f, y), color, style = st)
            }
        }
        Glyph.Sun -> {
            drawCircle(color, 4f * u, Offset(12f * u, 12f * u), style = st)
            for (k in 0 until 8) {
                val a = k * PI / 4
                drawLine(
                    color, Offset((12 + 7 * cos(a)).toFloat() * u, (12 + 7 * sin(a)).toFloat() * u),
                    Offset((12 + 9.5 * cos(a)).toFloat() * u, (12 + 9.5 * sin(a)).toFloat() * u), st.width, StrokeCap.Round,
                )
            }
        }
        Glyph.Moon -> {
            val path = Path().apply {
                moveTo(20f * u, 14.5f * u)
                cubicTo(18.5f * u, 19f * u, 13f * u, 21.5f * u, 8.5f * u, 19.5f * u)
                cubicTo(3.5f * u, 17f * u, 2.5f * u, 10f * u, 6f * u, 6f * u)
                cubicTo(7.5f * u, 4.3f * u, 9.5f * u, 3.4f * u, 11.5f * u, 3.3f * u)
                cubicTo(8.5f * u, 7f * u, 9.5f * u, 13f * u, 13.5f * u, 15f * u)
                cubicTo(15.6f * u, 16f * u, 18f * u, 15.8f * u, 20f * u, 14.5f * u)
                close()
            }
            drawPath(path, color, style = st)
        }
        Glyph.Search -> {
            drawCircle(color, 6.5f * u, Offset(10.5f * u, 10.5f * u), style = st)
            drawLine(color, Offset(15.5f * u, 15.5f * u), Offset(20.5f * u, 20.5f * u), st.width, StrokeCap.Round)
        }
        Glyph.Close -> {
            drawLine(color, Offset(6f * u, 6f * u), Offset(18f * u, 18f * u), st.width, StrokeCap.Round)
            drawLine(color, Offset(18f * u, 6f * u), Offset(6f * u, 18f * u), st.width, StrokeCap.Round)
        }
        Glyph.Back -> {
            drawPath(p(11f, 5f, 4f, 12f, 11f, 19f), color, style = st)
            drawLine(color, Offset(4.5f * u, 12f * u), Offset(20f * u, 12f * u), st.width, StrokeCap.Round)
        }
        Glyph.Prev -> drawPath(p(15f, 5f, 8f, 12f, 15f, 19f), color, style = st)
        Glyph.Next -> drawPath(p(9f, 5f, 16f, 12f, 9f, 19f), color, style = st)
        Glyph.Star, Glyph.StarFilled -> {
            val path = Path()
            for (k in 0 until 10) {
                val r = if (k % 2 == 0) 9.5f else 4.2f
                val a = -PI / 2 + k * PI / 5
                val x = (12 + r * cos(a)).toFloat() * u
                val y = (12.8 + r * sin(a)).toFloat() * u
                if (k == 0) path.moveTo(x, y) else path.lineTo(x, y)
            }
            path.close()
            if (g == Glyph.StarFilled) drawPath(path, color, style = Fill)
            drawPath(path, color, style = st)
        }
        Glyph.NotPictured -> {
            val dash = Stroke(width = st.width, cap = StrokeCap.Round, pathEffect = PathEffect.dashPathEffect(floatArrayOf(2.5f * u, 2.5f * u)))
            drawRoundRect(color, Offset(3f * u, 5f * u), Size(18f * u, 14f * u), CornerRadius(2f * u), style = dash)
            drawPath(p(6f, 16f, 10f, 11f, 13f, 14f, 15f, 12f, 18f, 16f), color, style = st)
            drawCircle(color, 1.4f * u, Offset(16f * u, 8.5f * u), style = st)
        }
        Glyph.Pin -> {
            val path = Path().apply {
                moveTo(12f * u, 21f * u)
                cubicTo(7f * u, 15f * u, 5f * u, 12f * u, 5f * u, 9.5f * u)
                cubicTo(5f * u, 5.5f * u, 8f * u, 3f * u, 12f * u, 3f * u)
                cubicTo(16f * u, 3f * u, 19f * u, 5.5f * u, 19f * u, 9.5f * u)
                cubicTo(19f * u, 12f * u, 17f * u, 15f * u, 12f * u, 21f * u)
                close()
            }
            drawPath(path, color, style = st)
            drawCircle(color, 2.5f * u, Offset(12f * u, 9.5f * u), style = st)
        }
    }
}

// ---- tier marks (as in the PDF: essential filled square, recommended orange outline, optional grey outline)

@Composable
fun TierMark(tier: String, modifier: Modifier = Modifier, size: Dp = 10.dp) {
    val c = LocalRigColors.current
    Canvas(modifier.size(size)) {
        val w = 1.5.dp.toPx()
        when (tier) {
            "essential" -> drawRect(c.acc)
            "recommended" -> drawRect(c.acc, topLeft = Offset(w / 2, w / 2), size = Size(this.size.width - w, this.size.height - w), style = Stroke(w))
            else -> drawRect(c.chartGrey, topLeft = Offset(w / 2, w / 2), size = Size(this.size.width - w, this.size.height - w), style = Stroke(w))
        }
    }
}

@Composable
fun TierTag(tier: String) {
    val c = LocalRigColors.current
    val shape = RoundedCornerShape(8.dp)
    val mod = when (tier) {
        "essential" -> Modifier.background(c.acct, shape)
        "recommended" -> Modifier.border(1.5.dp, c.acc, shape)
        else -> Modifier.border(1.5.dp, c.rule, shape)
    }
    val color = when (tier) {
        "essential" -> c.onAcct
        "recommended" -> c.acct
        else -> c.mute
    }
    Text(
        tierLabel(tier).uppercase(), style = RigType.labelBold, color = color,
        modifier = mod.padding(horizontal = 8.dp, vertical = 2.dp),
    )
}

// ---- Day / Night pill ------------------------------------------------------------------------

@Composable
fun DayNightPill(night: Boolean, onToggle: () -> Unit, modifier: Modifier = Modifier, vertical: Boolean = false, floating: Boolean = false) {
    val c = LocalRigColors.current
    // As on the mockup: a tinted pill with two 44 dp buttons; the active one is lifted onto the page colour.
    // Floating on a render (item hero) the pill itself takes the page colour and a shadow by day.
    val shape = RoundedCornerShape(24.dp)
    val container = if (floating && !c.night) c.bg else c.tint
    val activeBg = if (container == c.bg) c.tint else c.bg
    val segment: @Composable (Glyph, Boolean, String, () -> Unit) -> Unit = { g, active, label, select ->
        Box(
            Modifier.size(44.dp)
                .then(if (active && !c.night && !floating) Modifier.shadow(2.dp, CircleShape) else Modifier)
                .clip(CircleShape)
                .background(if (active) activeBg else Color.Transparent)
                .clickable(role = Role.RadioButton, onClickLabel = label) { if (!active) select() },
            contentAlignment = Alignment.Center,
        ) { LineIcon(g, if (active) c.ink else c.mute) }
    }
    val base = modifier
        .then(if (floating && !c.night) Modifier.shadow(4.dp, shape) else Modifier)
        .clip(shape).background(container).padding(2.dp)
    if (vertical) Column(base) {
        segment(Glyph.Sun, !night, "Day mode", onToggle); segment(Glyph.Moon, night, "Night mode", onToggle)
    }
    else Row(base) {
        segment(Glyph.Sun, !night, "Day mode", onToggle); segment(Glyph.Moon, night, "Night mode", onToggle)
    }
}

// ---- images ------------------------------------------------------------------------------------

@Composable
fun rememberAssetBitmap(path: String?): Bitmap? {
    val context = LocalContext.current
    val bmp by produceState(initialValue = path?.let { AssetImages.cached(it) }, path) {
        if (path != null && value == null) value = withContext(Dispatchers.IO) { AssetImages.load(context, path) }
    }
    return bmp
}

/** A render or thumbnail from assets, on the tint panel; red and dimmed at night. */
@Composable
fun AssetImage(path: String?, modifier: Modifier = Modifier, contentScale: ContentScale = ContentScale.Fit) {
    val c = LocalRigColors.current
    val bmp = rememberAssetBitmap(path)
    Box(modifier.background(c.tint)) {
        if (bmp != null) {
            val img = remember(bmp) { bmp.asImageBitmap() }
            Image(
                img, contentDescription = null, contentScale = contentScale,
                colorFilter = if (c.night) NightImageFilter else null,
                modifier = Modifier.fillMaxSize(),
            )
        }
    }
}

@Composable
fun NotPicturedPanel(reason: String?, modifier: Modifier = Modifier, compact: Boolean = false) {
    val c = LocalRigColors.current
    Column(
        modifier.background(c.tint).padding(if (compact) 4.dp else 16.dp),
        horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center,
    ) {
        LineIcon(Glyph.NotPictured, c.mute, size = if (compact) 20.dp else 40.dp)
        if (!compact) {
            Spacer(Modifier.height(8.dp))
            Text("NOT PICTURED", style = RigType.labelBold, color = c.mute)
            if (!reason.isNullOrBlank()) Text(reason, style = RigType.label, color = c.mute, textAlign = TextAlign.Center)
        }
    }
}

// ---- rig drawing with a zone highlight ---------------------------------------------------------

/**
 * One of the traced rig drawings (assets/drawings/rig_<key>.svg) with an optional zone: its rect
 * dashed in orange and its numbered marker (filled near side, hollow far side).
 * With [markers] every listed zone gets its marker (the selected [zoneId] in ink with a ring)
 * and [onZoneTap] reports the zone nearest a tap.
 */
@Composable
fun RigDrawing(
    catalogue: Catalogue,
    key: String,
    modifier: Modifier = Modifier,
    zoneId: String? = null,
    markers: List<Zone> = emptyList(),
    markerRadius: Dp = 11.dp,
    markerText: TextStyle = RigType.monoBold,
    onZoneTap: ((String) -> Unit)? = null,
) {
    val c = LocalRigColors.current
    val context = LocalContext.current
    val meta = catalogue.drawings[key] ?: return
    val svg = remember(meta.file) { SvgLoader.load(context, meta.file) }
    val zone = zoneId?.let { catalogue.zoneById[it] }
    val place = zone?.on?.get(key)
    val measurer = rememberTextMeasurer()
    val shown = if (markers.isEmpty()) listOfNotNull(zone) else markers
    val tap = if (onZoneTap == null || markers.isEmpty()) Modifier else Modifier.pointerInput(markers, key) {
        detectTapGestures { pos ->
            val reach = maxOf(24.dp.toPx(), markerRadius.toPx() + 12.dp.toPx())
            markers.mapNotNull { z ->
                val m = z.on[key]?.marker ?: return@mapNotNull null
                if (m.size != 2) return@mapNotNull null
                val d = (Offset(m[0].toFloat() * size.width, m[1].toFloat() * size.height) - pos).getDistance()
                if (d <= reach) z to d else null
            }.minByOrNull { it.second }?.let { onZoneTap(it.first.id) }
        }
    }
    // clipped: the camper drawing's viewBox crops a file that holds the whole truck
    Canvas(modifier.fillMaxWidth().aspectRatio(meta.aspect.toFloat()).clipToBounds().then(tap)) {
        val s = size.width / svg.width
        val minStroke = 1.dp.toPx() / s
        withTransform({
            translate(-svg.viewBox[0] * s, -svg.viewBox[1] * s)
            scale(s, s, pivot = Offset.Zero)
        }) {
            for (sh in svg.shapes) {
                if (sh.fillWhite) drawPath(sh.path, c.bg)
                if (sh.stroke) drawPath(
                    sh.path, c.ink,
                    style = Stroke(width = maxOf(sh.strokeWidth, minStroke), cap = StrokeCap.Round, join = StrokeJoin.Round),
                )
            }
        }
        val rect = place?.rect
        if (rect != null && rect.size == 4) {
            val tl = Offset(rect[0].toFloat() * size.width, rect[1].toFloat() * size.height)
            val sz = Size(rect[2].toFloat() * size.width, rect[3].toFloat() * size.height)
            val r = CornerRadius(4.dp.toPx())
            drawRoundRect(c.acc.copy(alpha = 0.12f), tl, sz, r)
            drawRoundRect(
                c.acc, tl, sz, r,
                style = Stroke(2.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(6.dp.toPx(), 4.dp.toPx()))),
            )
        }
        val rad = markerRadius.toPx()
        // the selected marker last, so it sits on top of any neighbour
        for (z in shown.sortedBy { if (it.id == zoneId) 1 else 0 }) {
            val m = z.on[key]?.marker ?: continue
            if (m.size != 2) continue
            val center = Offset(m[0].toFloat() * size.width, m[1].toFloat() * size.height)
            val selected = markers.isNotEmpty() && z.id == zoneId
            val fg: Color
            when {
                selected -> {
                    drawCircle(c.acc.copy(alpha = 0.3f), rad + 5.dp.toPx(), center)
                    drawCircle(c.ink, rad, center)
                    drawCircle(c.acc, rad - 1.dp.toPx(), center, style = Stroke(2.dp.toPx()))
                    fg = c.bg
                }
                z.farSide -> {
                    drawCircle(c.bg, rad, center)
                    drawCircle(c.acc, rad - 1.dp.toPx(), center, style = Stroke(2.dp.toPx()))
                    fg = c.acct
                }
                else -> {
                    drawCircle(c.acc, rad, center)
                    fg = c.onAcct
                }
            }
            val layout = measurer.measure(z.number.toString(), markerText.copy(color = fg))
            drawText(layout, topLeft = center - Offset(layout.size.width / 2f, layout.size.height / 2f))
        }
    }
}

@Composable
fun SectionHeading(text: String, modifier: Modifier = Modifier) {
    val c = LocalRigColors.current
    Text(text.uppercase(), style = RigType.labelBold, color = c.mute, modifier = modifier)
}

@Composable
fun Hairline(modifier: Modifier = Modifier) {
    val c = LocalRigColors.current
    Box(modifier.fillMaxWidth().height(1.dp).background(c.rule))
}

@Composable
fun VHairline(modifier: Modifier = Modifier) {
    val c = LocalRigColors.current
    Box(modifier.width(1.dp).fillMaxSize().background(c.rule))
}
