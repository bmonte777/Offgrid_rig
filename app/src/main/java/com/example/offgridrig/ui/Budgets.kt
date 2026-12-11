package com.example.offgridrig.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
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
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.RoundRect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.offgridrig.data.Budgets
import com.example.offgridrig.data.Catalogue
import java.util.Locale
import kotlin.math.ceil
import kotlin.math.ln
import kotlin.math.roundToInt

enum class BudgetTab(val label: String) { Weight("Weight"), Power("Power"), WaterFood("Water & food") }

// ---- number formats ------------------------------------------------------------------------------

private fun thousands(v: Double) = String.format(Locale.UK, "%,.0f", v)

/** 4.7, 14, 2.9: one decimal only when it says something. */
private fun short(v: Double): String =
    if (v == v.roundToInt().toDouble()) v.roundToInt().toString() else String.format(Locale.UK, "%.1f", v)

private fun kwh(v: Double) = String.format(Locale.UK, "%.2f", v)

private fun days(lo: Double, hi: Double) = if (lo == hi) "${short(lo)} days" else "${short(lo)}-${short(hi)} days"

// ---- screen --------------------------------------------------------------------------------------

@Composable
fun BudgetsScreen(state: AppState, tablet: Boolean) {
    if (tablet) TabletBudgets(state) else PhoneBudgets(state)
}

@Composable
private fun PhoneBudgets(state: AppState) {
    val b = state.catalogue.budgets
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState())) {
        Column(Modifier.padding(horizontal = 16.dp)) {
            ScreenHeader("Budgets", state, tablet = false)
            Spacer(Modifier.height(8.dp))
            BudgetTabs(state.budgetTab) { state.budgetTab = it }
        }
        Column(Modifier.padding(start = 16.dp, end = 16.dp, top = 24.dp, bottom = 24.dp)) {
            when (state.budgetTab) {
                BudgetTab.Weight -> WeightBudgetView(state, b, compact = false)
                BudgetTab.Power -> PowerBudgetView(state, b, compact = false)
                BudgetTab.WaterFood -> WaterFoodView(b, compact = false)
            }
        }
    }
}

@Composable
private fun TabletBudgets(state: AppState) {
    val c = LocalRigColors.current
    val b = state.catalogue.budgets
    Column(Modifier.fillMaxSize().padding(horizontal = 32.dp, vertical = 24.dp)) {
        Row(verticalAlignment = Alignment.Bottom) {
            Text("BUDGETS", style = RigType.display, color = c.ink, modifier = Modifier.weight(1f))
            Text("Computed from the item data · planning estimates where marked", style = RigType.label, color = c.mute)
        }
        Spacer(Modifier.height(24.dp))
        Row(Modifier.weight(1f).fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            val card = Modifier.weight(1f).fillMaxHeight()
            BudgetColumn("Weight and cost", card) { WeightBudgetView(state, b, compact = true) }
            BudgetColumn("Power", card) { PowerBudgetView(state, b, compact = true) }
            BudgetColumn("Water and food", card) { WaterFoodView(b, compact = true) }
        }
    }
}

@Composable
private fun BudgetColumn(title: String, modifier: Modifier, content: @Composable () -> Unit) {
    val c = LocalRigColors.current
    val shape = RoundedCornerShape(24.dp)
    Column(modifier.clip(shape).border(1.dp, c.rule, shape).verticalScroll(rememberScrollState()).padding(24.dp)) {
        Text(title.uppercase(), style = RigType.labelBold.copy(letterSpacing = 1.7.sp), color = c.ink)
        Spacer(Modifier.height(12.dp))
        content()
    }
}

@Composable
private fun BudgetTabs(active: BudgetTab, onPick: (BudgetTab) -> Unit) {
    val c = LocalRigColors.current
    val shape = RoundedCornerShape(24.dp)
    Row(Modifier.fillMaxWidth().clip(shape).border(1.dp, c.rule, shape)) {
        for (t in BudgetTab.entries) {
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

/** Two key figures: ruled tiles on phone, bare figures in a tablet column. */
@Composable
private fun FigurePair(a: Triple<String, String, Boolean>, b: Triple<String, String, Boolean>, compact: Boolean) {
    Row(
        Modifier.fillMaxWidth().height(IntrinsicSize.Min),
        horizontalArrangement = Arrangement.spacedBy(if (compact) 24.dp else 8.dp),
    ) {
        for (f in listOf(a, b)) KeyTile(f.first, f.second, f.third, Modifier.weight(1f).fillMaxHeight(), bordered = !compact)
    }
}

/** A chart block: a tinted panel on phone; inside the tablet column it needs no panel of its own. */
@Composable
private fun ChartBlock(title: String, compact: Boolean, panel: Boolean = true, content: @Composable () -> Unit) {
    val c = LocalRigColors.current
    val boxed = panel && !compact
    Column(
        Modifier.fillMaxWidth().padding(top = 24.dp)
            .then(if (boxed) Modifier.clip(RoundedCornerShape(16.dp)).background(c.tint).padding(16.dp) else Modifier),
    ) {
        Text(
            title.uppercase(), style = RigType.labelBold.copy(letterSpacing = 1.7.sp),
            color = if (compact) c.mute else c.ink,
        )
        Spacer(Modifier.height(if (compact) 12.dp else 16.dp))
        content()
    }
}

@Composable
private fun Swatch(color: Color, modifier: Modifier = Modifier, line: Boolean = false, dashed: Boolean = false) {
    Canvas(modifier.size(12.dp)) {
        when {
            dashed -> drawLine(
                color, Offset(0f, size.height / 2), Offset(size.width, size.height / 2), 2.dp.toPx(),
                pathEffect = PathEffect.dashPathEffect(floatArrayOf(3.dp.toPx(), 2.dp.toPx())),
            )
            line -> drawLine(color, Offset(0f, size.height / 2), Offset(size.width, size.height / 2), 2.dp.toPx())
            else -> drawRect(color)
        }
    }
}

@Composable
private fun LegendEntry(label: String, swatch: @Composable () -> Unit) {
    val c = LocalRigColors.current
    Row(verticalAlignment = Alignment.CenterVertically) {
        swatch()
        Spacer(Modifier.width(4.dp))
        Text(label, style = RigType.label, color = c.mute)
    }
}

// ---- weight --------------------------------------------------------------------------------------

/** Loaded-rig segment colours: truck, camper, gear, crew, water, petrol, food (Day / Night). */
private fun segmentColors(c: RigColors): List<Color> = if (c.night) listOf(
    Color(0xFFC2342A), Color(0xFF6E1712), Color(0xFFFF4A3D), Color(0xFF8F2A20), Color(0xFFA3241B), Color(0xFF3D0F0C), Color(0xFF5A1510),
) else listOf(
    c.ink, c.mute, c.acc, c.chartGrey, c.tierLight, c.rule, Color(0xFFF1C9B0),
)

@Composable
private fun WeightBudgetView(state: AppState, b: Budgets, compact: Boolean) {
    val c = LocalRigColors.current
    val w = b.weight
    FigurePair(
        Triple("${thousands(w.totalKg)} kg", "Loaded rig, ${w.foodDays}-day plan", true),
        Triple("${thousands(w.gvwrKg)} kg", "Stock GVWR, for ${w.gvwrLabel}", false),
        compact,
    )
    ChartBlock("The loaded rig", compact) {
        LoadedRigBar(w.totalKg, w.gvwrKg, w.gvwrLabel, w.segments.map { it.kg }, compact)
        Spacer(Modifier.height(12.dp))
        val colors = segmentColors(c)
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            w.segments.forEachIndexed { i, s ->
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Swatch(colors[i % colors.size])
                    Spacer(Modifier.width(8.dp))
                    Text(s.label, style = RigType.label, color = c.ink2, modifier = Modifier.weight(1f))
                    Text("${thousands(s.kg)} kg", style = RigType.mono, color = c.ink2)
                }
            }
        }
    }
    ChartBlock("Gear by section, all tiers", compact, panel = false) {
        val max = w.bySection.maxOfOrNull { it.totalKg }?.takeIf { it > 0 } ?: 1.0
        val tierColors = listOf(c.acc, c.tierLight, c.chartGrey)
        for (s in w.bySection) {
            val label = state.catalogue.sectionById[s.key]?.let { chipTitle(it) } ?: s.label.substringBefore(",")
            Row(
                Modifier.fillMaxWidth().heightIn(min = if (compact) 28.dp else 40.dp)
                    .semantics { contentDescription = "${s.label}: ${thousands(s.totalKg)} kg" },
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(label, style = RigType.label, color = c.ink2, modifier = Modifier.width(if (compact) 88.dp else 112.dp), maxLines = 1)
                Canvas(Modifier.weight(1f).height(if (compact) 8.dp else 12.dp)) {
                    drawRect(c.tint)
                    var x = 0f
                    listOf(s.essential, s.recommended, s.optional).forEachIndexed { i, kg ->
                        val ww = (kg / max).toFloat() * size.width
                        drawRect(tierColors[i], Offset(x, 0f), Size(ww, size.height))
                        x += ww
                    }
                }
                Text(
                    "${thousands(s.totalKg)} kg", style = RigType.mono, color = c.ink2,
                    modifier = Modifier.width(if (compact) 56.dp else 64.dp), textAlign = TextAlign.End,
                )
            }
        }
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            for ((i, t) in listOf("essential", "recommended", "optional").withIndex())
                LegendEntry(tierLabel(t)) { Swatch(tierColors[i]) }
        }
        Hairline(Modifier.padding(top = 12.dp))
        Row(Modifier.fillMaxWidth().padding(top = 8.dp)) {
            Text("Gear, all tiers", style = RigType.labelBold, color = c.ink, modifier = Modifier.weight(1f))
            Text("${thousands(w.bySection.sumOf { it.totalKg })} kg", style = RigType.monoBold, color = c.ink)
        }
    }
}

/**
 * The loaded rig as one stacked bar, with the stock GVWR as a dashed line labelled "reference".
 * Payload is not a limit here (BRIEF.md): the line is never drawn as an error.
 */
@Composable
private fun LoadedRigBar(total: Double, gvwr: Double, gvwrLabel: String, segments: List<Double>, compact: Boolean) {
    val c = LocalRigColors.current
    val measurer = rememberTextMeasurer()
    val colors = segmentColors(c)
    val label = "GVWR ${thousands(gvwr)} kg · $gvwrLabel"
    val barH = if (compact) 24.dp else 32.dp
    Canvas(
        Modifier.fillMaxWidth().height(barH + 24.dp)
            .semantics { contentDescription = "Loaded rig ${thousands(total)} kg; stock GVWR ${thousands(gvwr)} kg for reference" },
    ) {
        val top = 20.dp.toPx()
        val h = barH.toPx()
        val sum = segments.sum().takeIf { it > 0 } ?: 1.0
        val clip = Path().apply { addRoundRect(RoundRect(0f, top, size.width, top + h, CornerRadius(4.dp.toPx()))) }
        clipPath(clip) {
            var x = 0f
            segments.forEachIndexed { i, kg ->
                val ww = (kg / sum).toFloat() * size.width
                drawRect(colors[i % colors.size], Offset(x, top), Size(ww, h))
                x += ww
            }
        }
        if (gvwr > 0) {
            val gx = (gvwr / maxOf(total, sum)).toFloat().coerceIn(0f, 1f) * size.width
            val dash = PathEffect.dashPathEffect(floatArrayOf(4.dp.toPx(), 3.dp.toPx()))
            val sw = 2.dp.toPx()
            drawLine(c.ink, Offset(gx, top - 4.dp.toPx()), Offset(gx, top), sw)
            // over the bar the line takes the page colour, so it shows on every segment, Day and Night
            drawLine(c.bg, Offset(gx, top), Offset(gx, top + h), sw, pathEffect = dash)
            drawLine(c.ink, Offset(gx, top + h), Offset(gx, top + h + 4.dp.toPx()), sw)
            val layout = measurer.measure(label, RigType.mono.copy(color = c.mute))
            val tx = if (gx > size.width / 2) gx - layout.size.width - 4.dp.toPx() else gx + 4.dp.toPx()
            drawText(layout, topLeft = Offset(tx.coerceIn(0f, size.width - layout.size.width), 0f))
        }
    }
}

// ---- power ---------------------------------------------------------------------------------------

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun PowerBudgetView(state: AppState, b: Budgets, compact: Boolean) {
    val c = LocalRigColors.current
    val p = b.power
    val astro = p.noSun.firstOrNull { it.label.startsWith("Astro", ignoreCase = true) } ?: p.noSun.lastOrNull()
    FigurePair(
        Triple("${short(astro?.winter ?: 0.0)} days", "Astro days with no sun, winter", true),
        Triple("${kwh(p.usableKwh)} kWh", "Usable of ${kwh(p.nominalKwh)} kWh bank", false),
        compact,
    )
    ChartBlock("Solar against demand, kWh a day", compact) {
        SolarChart(state.catalogue, compact)
        Spacer(Modifier.height(12.dp))
        FlowRow(horizontalArrangement = Arrangement.spacedBy(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            LegendEntry("Solar, derated ${(p.derate * 100).roundToInt()} %") { Swatch(c.chartGrey) }
            LegendEntry("Base day") { Swatch(c.ink, line = true) }
            LegendEntry("Astro day") { Swatch(c.acc, dashed = true) }
        }
    }
    ChartBlock("Daily energy, biggest loads", compact, panel = false) {
        Row(Modifier.fillMaxWidth().padding(bottom = 8.dp)) {
            Text("Load", style = RigType.label, color = c.mute, modifier = Modifier.weight(1f))
            Text("Summer · Winter Wh", style = RigType.mono, color = c.mute)
        }
        Box(Modifier.fillMaxWidth().height(1.dp).background(c.ink))
        val top = p.loads.sortedByDescending { it.summerWh + it.winterWh }.take(6)
        for (l in top) {
            val item = l.item?.let { state.catalogue.itemById[it] }
            Row(
                Modifier.fillMaxWidth().heightIn(min = if (compact) 40.dp else 48.dp)
                    .then(if (item != null) Modifier.clickable { state.showItem(item.id, tablet = compact) } else Modifier)
                    .padding(vertical = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(l.consumer, style = if (compact) RigType.label else RigType.body, color = c.ink2, modifier = Modifier.weight(1f))
                Spacer(Modifier.width(12.dp))
                Text("${thousands(l.summerWh)} · ${thousands(l.winterWh)}", style = RigType.mono, color = c.ink2)
            }
            Hairline()
        }
        Box(Modifier.fillMaxWidth().height(1.dp).background(c.ink))
        Row(Modifier.fillMaxWidth().heightIn(min = 48.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("Base day, all rows", style = RigType.bodyBold, color = c.ink, modifier = Modifier.weight(1f))
            Text(
                "${thousands(p.baseDayWh["summer"] ?: 0.0)} · ${thousands(p.baseDayWh["winter"] ?: 0.0)}",
                style = RigType.monoBold, color = c.ink,
            )
        }
    }
}

/** Monthly derated solar as bars, with the base-day line (solid) and astro-day line (dashed) per month. */
@Composable
private fun SolarChart(cat: Catalogue, compact: Boolean) {
    val c = LocalRigColors.current
    val months = cat.budgets.power.months
    val measurer = rememberTextMeasurer()
    val peak = months.maxOfOrNull { maxOf(it.deratedKwh, it.baseDayKwh, it.astroDayKwh) } ?: 1.0
    val top = maxOf(1.0, ceil(peak))
    val gutter = 16.dp
    Canvas(
        Modifier.fillMaxWidth().height(if (compact) 144.dp else 160.dp)
            .semantics {
                contentDescription = months.joinToString("; ") {
                    "${it.month}: solar ${kwh(it.deratedKwh)}, base ${kwh(it.baseDayKwh)}, astro ${kwh(it.astroDayKwh)} kWh"
                }
            },
    ) {
        val left = gutter.toPx()
        val w = size.width - left
        val h = size.height
        fun y(v: Double) = h - (v / top).toFloat() * h
        // kWh grid with labels in the gutter
        var k = 1
        while (k <= top.toInt()) {
            val yy = y(k.toDouble())
            drawLine(c.rule, Offset(left, yy), Offset(size.width, yy), 1.dp.toPx())
            val t = measurer.measure(k.toString(), RigType.mono.copy(color = c.mute))
            drawText(t, topLeft = Offset(0f, (yy - t.size.height / 2f).coerceAtLeast(0f)))
            k++
        }
        val slot = w / months.size
        val gap = 2.dp.toPx()
        val radius = CornerRadius(4.dp.toPx())
        val dash = PathEffect.dashPathEffect(floatArrayOf(4.dp.toPx(), 3.dp.toPx()))
        months.forEachIndexed { i, m ->
            val x0 = left + i * slot
            val by = y(m.deratedKwh)
            val bar = Path().apply {
                addRoundRect(
                    // corners: top left, top right, bottom right, bottom left
                    RoundRect(x0 + gap, by, x0 + slot - gap, h, radius, radius, CornerRadius.Zero, CornerRadius.Zero),
                )
            }
            drawPath(bar, c.chartGrey)
            drawLine(c.ink, Offset(x0, y(m.baseDayKwh)), Offset(x0 + slot, y(m.baseDayKwh)), 2.dp.toPx())
            drawLine(c.acc, Offset(x0, y(m.astroDayKwh)), Offset(x0 + slot, y(m.astroDayKwh)), 2.dp.toPx(), pathEffect = dash)
        }
        drawLine(c.ink, Offset(left, h - 0.5.dp.toPx()), Offset(size.width, h - 0.5.dp.toPx()), 1.dp.toPx())
    }
    Row(Modifier.fillMaxWidth().padding(start = gutter, top = 4.dp)) {
        for (m in months) Text(
            m.month.take(1), style = RigType.mono, color = c.mute,
            modifier = Modifier.weight(1f), textAlign = TextAlign.Center,
        )
    }
}

// ---- water & food --------------------------------------------------------------------------------

@Composable
private fun WaterFoodView(b: Budgets, compact: Boolean) {
    val c = LocalRigColors.current
    val wf = b.waterFood
    val water = wf.autonomy.firstOrNull()
    val perDay = if (water != null && water.maxDays > 0) (wf.waterL / water.maxDays).roundToInt() else 0
    FigurePair(
        Triple("${short(water?.maxDays ?: 0.0)} days", "Water, ${short(wf.waterL)} L at $perDay L a day", true),
        Triple("${b.weight.foodDays} days", "Food packed, the plan", false),
        compact,
    )
    ChartBlock("Days of autonomy, careful to easy", compact, panel = false) {
        val lo = maxOf(wf.axisMin, 0.1)
        val hi = maxOf(wf.axisMax, lo * 2)
        fun frac(v: Double): Float = if (wf.logScale) {
            ((ln(v.coerceIn(lo, hi)) - ln(lo)) / (ln(hi) - ln(lo))).toFloat()
        } else ((v.coerceIn(0.0, hi)) / hi).toFloat()
        for (a in wf.autonomy) {
            Column(Modifier.fillMaxWidth().padding(vertical = if (compact) 8.dp else 12.dp)) {
                Row(Modifier.fillMaxWidth()) {
                    Text(a.label, style = if (compact) RigType.label else RigType.body, color = c.ink2, modifier = Modifier.weight(1f))
                    Spacer(Modifier.width(12.dp))
                    Text(days(a.minDays, a.maxDays), style = RigType.mono, color = c.ink2)
                }
                Spacer(Modifier.height(8.dp))
                Canvas(Modifier.fillMaxWidth().height(8.dp)) {
                    val r = CornerRadius(4.dp.toPx())
                    drawRoundRect(c.tint, cornerRadius = r)
                    // faint tick marks, so the log scale reads on every bar
                    for (t in wf.ticks) {
                        val x = frac(t) * size.width
                        drawLine(c.rule, Offset(x, 0f), Offset(x, size.height), 1.dp.toPx())
                    }
                    val x0 = frac(a.minDays) * size.width
                    val x1 = maxOf(frac(a.maxDays) * size.width, x0 + 8.dp.toPx())
                    val start = minOf(x0, size.width - 8.dp.toPx())
                    drawRoundRect(c.acc, Offset(start, 0f), Size(minOf(x1, size.width) - start, size.height), r)
                }
                if (!compact && a.note.isNotBlank()) {
                    Spacer(Modifier.height(4.dp))
                    Text(a.note, style = RigType.label, color = c.mute)
                }
            }
            Hairline()
        }
        // axis labels under the last bar
        val measurer = rememberTextMeasurer()
        Canvas(Modifier.fillMaxWidth().height(20.dp).padding(top = 4.dp)) {
            for (t in wf.ticks) {
                val x = frac(t) * size.width
                val layout = measurer.measure(short(t), RigType.mono.copy(color = c.mute))
                val tx = (x - layout.size.width / 2f).coerceIn(0f, size.width - layout.size.width)
                drawText(layout, topLeft = Offset(tx, 0f))
            }
        }
        Spacer(Modifier.height(8.dp))
        val scale = if (wf.logScale) "Log scale, ${short(lo)}-${short(hi)} days" else "Scale 0-${short(hi)} days"
        Text("$scale. The orange span runs from careful use to easy use.", style = RigType.label, color = c.mute)
    }
}
