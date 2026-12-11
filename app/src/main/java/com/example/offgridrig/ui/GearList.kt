package com.example.offgridrig.ui

import androidx.activity.compose.BackHandler
import java.text.Normalizer
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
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
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.offgridrig.data.AssetImages
import com.example.offgridrig.data.Catalogue
import com.example.offgridrig.data.Item
import com.example.offgridrig.data.Section

private sealed interface ListRow {
    data class Header(val key: String, val subcategory: String) : ListRow
    data class Entry(val item: Item) : ListRow
}

/** Lower case without accents, so "dometic" finds "Dométic" and "ozark" finds "Özark". */
private fun fold(text: String): String =
    Normalizer.normalize(text.lowercase(), Normalizer.Form.NFD).replace(Regex("\\p{Mn}+"), "")

private val searchText = HashMap<String, String>()

/** Every word of the query must appear in the item's text (code, make, model, names, section, zone). */
fun matches(item: Item, catalogue: Catalogue, query: String): Boolean {
    val words = fold(query).trim().split(Regex("[\\s,;]+")).filter { it.isNotEmpty() }
    if (words.isEmpty()) return true
    val hay = searchText.getOrPut(item.id) {
        fold(
            listOf(
                item.code, item.code.replace(".", ""), item.code.trimStart('0'),
                item.make, item.model, item.modelFull, item.name, item.shortName, item.subtitle, item.subcategory, item.tier,
                catalogue.sectionById[item.section]?.title ?: "", item.zoneLabel, item.partNumber,
            ).joinToString(" "),
        )
    }
    return words.all { it in hay }
}

fun filteredItems(state: AppState): List<Item> = state.catalogue.items.filter { i ->
    (state.section == null || i.section == state.section) &&
        (state.zone == null || i.zone == state.zone) &&
        (state.tiers.isEmpty() || i.tier in state.tiers) &&
        matches(i, state.catalogue, state.query)
}

/** One-word chip title, as on the mockup: "Power", "Water", … "Astro" (the section id). */
fun chipTitle(s: Section): String = s.id.replaceFirstChar { it.uppercase() }

/** The first sentence of a section intro, for the heading under the chips. */
fun firstSentence(text: String): String {
    val i = text.indexOf(". ")
    return if (i in 1..220) text.substring(0, i + 1) else text
}

@Composable
fun GearScreen(state: AppState, tablet: Boolean) {
    val c = LocalRigColors.current
    if (!tablet) {
        GearListPane(state, tablet = false, selectedId = null, modifier = Modifier.fillMaxSize())
        return
    }
    val visible = filteredItems(state)
    val selected = state.openItem?.let { state.catalogue.itemById[it] } ?: visible.firstOrNull()
    Row(Modifier.fillMaxSize()) {
        GearListPane(state, tablet = true, selectedId = selected?.id, modifier = Modifier.width(380.dp).fillMaxHeight())
        Box(Modifier.width(1.dp).fillMaxHeight().background(c.rule))
        Box(Modifier.weight(1f).fillMaxHeight()) {
            if (selected != null) ItemPage(state, selected, tablet = true, onClose = null)
            else Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text("No item matches the filters.", style = RigType.body, color = c.mute)
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun GearListPane(state: AppState, tablet: Boolean, selectedId: String?, modifier: Modifier) {
    val c = LocalRigColors.current
    val cat = state.catalogue
    var searchFocused by remember { mutableStateOf(false) }
    // phone: back clears the search before it leaves Gear
    BackHandler(enabled = !tablet && state.openItem == null && state.query.isNotBlank()) { state.query = "" }
    val visible = filteredItems(state)
    val rows = remember(visible) {
        val out = ArrayList<ListRow>()
        var lastKey = ""
        for (i in visible) {
            val key = i.section + "|" + i.subcategory
            if (key != lastKey) {
                out += ListRow.Header(key + "|" + out.size, i.subcategory)
                lastKey = key
            }
            out += ListRow.Entry(i)
        }
        out
    }
    val listState = rememberLazyListState()
    LaunchedEffect(state.section, state.tiers, state.query, state.zone) { listState.scrollToItem(0) }
    val section = state.section?.let { cat.sectionById[it] }
    val zone = state.zone?.let { cat.zoneById[it] }
    val sectionTotal = when {
        zone != null -> cat.items.count { it.zone == zone.id && (section == null || it.section == section.id) }
        else -> section?.itemCount ?: cat.items.size
    }

    Column(modifier) {
        // fixed header: search (+ Day/Night on phone), section chips, tier chips
        Column(Modifier.padding(start = 16.dp, end = 16.dp, top = if (tablet) 24.dp else 16.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                SearchField(
                    state, if (tablet) "Search ${cat.items.size} items, makes, codes" else "Search ${cat.items.size} items",
                    Modifier.weight(1f), onFocus = { searchFocused = it },
                )
                if (!tablet) DayNightPill(state.night, { state.night = !state.night })
            }
        }
        if (searchFocused && state.query.isBlank()) {
            Hairline(Modifier.padding(top = 16.dp))
            SearchSuggestions(state, Modifier.padding(horizontal = 16.dp))
            return@Column
        }
        val sectionChips: @Composable () -> Unit = {
            SectionChip(null, "All", state.section == null) { state.section = null }
            for (s in cat.sections) SectionChip(s.number, chipTitle(s), state.section == s.id) {
                state.section = if (state.section == s.id) null else s.id
            }
        }
        if (tablet) {
            FlowRow(
                Modifier.padding(horizontal = 16.dp, vertical = 8.dp), horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalArrangement = Arrangement.spacedBy(0.dp),
            ) { sectionChips() }
        } else {
            Row(
                Modifier.horizontalScroll(rememberScrollState()).padding(start = 16.dp, end = 16.dp, top = 16.dp, bottom = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) { sectionChips() }
        }
        Row(
            Modifier.horizontalScroll(rememberScrollState()).padding(start = 16.dp, end = 16.dp, top = if (tablet) 0.dp else 4.dp, bottom = 16.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            if (zone != null) SectionChip(zone.number.toString(), zone.label + "  ×", true) { state.zone = null }
            for (t in cat.tiers) TierChip(t, t in state.tiers) {
                state.tiers = if (t in state.tiers) state.tiers - t else state.tiers + t
            }
        }
        Hairline()
        // section heading
        Column(Modifier.padding(start = 16.dp, end = 16.dp, top = 16.dp, bottom = 8.dp)) {
            Row(verticalAlignment = Alignment.Bottom) {
                Text(
                    (section?.title ?: zone?.label ?: if (state.query.isNotBlank()) "Results for “${state.query.trim()}”" else "All gear").uppercase(), style = RigType.title.copy(letterSpacing = 0.8.sp), color = c.ink,
                    modifier = Modifier.weight(1f), maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
                Text("${visible.size} of $sectionTotal", style = RigType.label, color = c.mute)
            }
            if (section != null && !tablet) {
                Spacer(Modifier.height(8.dp))
                Text(firstSentence(section.intro), style = RigType.label, color = c.mute)
            }
        }
        if (visible.isEmpty()) {
            Column(Modifier.padding(16.dp)) {
                Text("No items match.", style = RigType.body, color = c.ink2)
                Spacer(Modifier.height(8.dp))
                SectionChip(null, "Clear filters", false) { state.query = ""; state.section = null; state.tiers = emptySet(); state.zone = null }
            }
            return@Column
        }
        LazyColumn(state = listState, contentPadding = PaddingValues(bottom = 16.dp), modifier = Modifier.fillMaxSize()) {
            items(rows, key = { r -> if (r is ListRow.Header) r.key else (r as ListRow.Entry).item.id }) { r ->
                when (r) {
                    is ListRow.Header -> Text(
                        r.subcategory.uppercase(), style = RigType.labelBold.copy(letterSpacing = 1.4.sp), color = c.mute,
                        modifier = Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 16.dp, bottom = 8.dp),
                    )
                    is ListRow.Entry -> GearRow(
                        r.item, selected = r.item.id == selectedId, compact = tablet,
                        starred = r.item.id in state.loadOut,
                    ) { state.rememberSearch(); state.openItem = r.item.id }
                }
            }
        }
    }
}

@Composable
private fun GearRow(item: Item, selected: Boolean, compact: Boolean, starred: Boolean, onClick: () -> Unit) {
    val c = LocalRigColors.current
    Row(
        Modifier.fillMaxWidth()
            .background(if (selected) c.acc.copy(alpha = 0.12f) else Color.Transparent)
            .clickable(onClick = onClick)
            .heightIn(min = if (compact) 64.dp else 72.dp)
            .padding(horizontal = 16.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        val thumbMod = Modifier.size(width = if (compact) 64.dp else 72.dp, height = if (compact) 48.dp else 56.dp)
            .clip(RoundedCornerShape(8.dp))
        if (item.image != null) AssetImage(AssetImages.thumb(item.image), thumbMod, contentScale = ContentScale.Crop)
        else NotPicturedPanel(item.notPictured, thumbMod, compact = true)
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                TierMark(item.tier, size = 12.dp)
                Spacer(Modifier.width(8.dp))
                Text(item.code, style = RigType.mono, color = c.mute)
                Spacer(Modifier.width(8.dp))
                Text(
                    item.make.uppercase(), style = RigType.label.copy(letterSpacing = 1.sp), color = c.mute,
                    maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f, fill = false),
                )
                if (starred) {
                    Spacer(Modifier.width(6.dp))
                    LineIcon(Glyph.StarFilled, c.acc, size = 14.dp)
                }
            }
            Text(
                item.model.ifBlank { item.shortName }, style = RigType.bodyBold, color = c.ink,
                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(top = 4.dp),
            )
            if (!compact) {
                val sub = kg(item.weight.lineKg) + if (item.image == null) " · not pictured" else ""
                Text(sub, style = RigType.mono, color = c.mute, modifier = Modifier.padding(top = 4.dp))
            }
        }
        Spacer(Modifier.width(12.dp))
        Text(item.price.display + item.price.qtySuffix, style = RigType.title, color = c.acct)
    }
}

/** Section chip: 32 dp pill inside a 48 dp touch target; code in mono, title in caps. */
@Composable
fun SectionChip(code: String?, title: String, active: Boolean, onClick: () -> Unit) {
    val c = LocalRigColors.current
    val shape = RoundedCornerShape(16.dp)
    Box(
        Modifier.height(48.dp).clip(shape).clickable(role = Role.Checkbox, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Row(
            Modifier.height(32.dp).clip(shape)
                .background(if (active) c.ink else c.bg, shape).border(1.dp, if (active) c.ink else c.rule, shape)
                .padding(horizontal = 16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            val fg = if (active) c.bg else c.ink
            if (code != null) {
                Text(code, style = RigType.monoBold, color = fg)
                Spacer(Modifier.width(6.dp))
            }
            Text(title.uppercase(), style = RigType.labelBold.copy(letterSpacing = 0.7.sp), color = fg)
        }
    }
}

@Composable
private fun TierChip(tier: String, active: Boolean, onClick: () -> Unit) {
    val c = LocalRigColors.current
    val shape = RoundedCornerShape(8.dp)
    Box(
        Modifier.height(48.dp).clip(shape).clickable(role = Role.Checkbox, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Row(
            Modifier.height(32.dp).clip(shape)
                .background(if (active) c.acc.copy(alpha = 0.08f) else c.bg, shape)
                .border(1.dp, if (active) c.acc else c.rule, shape)
                .padding(horizontal = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            TierMark(tier, size = 12.dp)
            Spacer(Modifier.width(8.dp))
            Text(tierLabel(tier), style = RigType.label, color = c.ink)
        }
    }
}

@Composable
private fun SearchField(state: AppState, placeholder: String, modifier: Modifier, onFocus: (Boolean) -> Unit) {
    val c = LocalRigColors.current
    val focus = LocalFocusManager.current
    val shape = RoundedCornerShape(24.dp)
    Row(
        modifier.height(48.dp).clip(shape).background(c.tint, shape).padding(start = 16.dp, end = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        LineIcon(Glyph.Search, c.mute)
        Spacer(Modifier.width(12.dp))
        Box(Modifier.weight(1f), contentAlignment = Alignment.CenterStart) {
            if (state.query.isEmpty()) Text(placeholder, style = RigType.body, color = c.mute, maxLines = 1, overflow = TextOverflow.Ellipsis)
            BasicTextField(
                value = state.query, onValueChange = { state.query = it },
                singleLine = true, textStyle = RigType.body.copy(color = c.ink),
                cursorBrush = SolidColor(c.acc),
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                keyboardActions = KeyboardActions(onSearch = {
                    state.rememberSearch()
                    focus.clearFocus()
                }),
                modifier = Modifier.fillMaxWidth().onFocusChanged { onFocus(it.isFocused) },
            )
        }
        if (state.query.isNotEmpty()) {
            Box(
                Modifier.size(40.dp).clip(RoundedCornerShape(20.dp)).clickable { state.query = "" },
                contentAlignment = Alignment.Center,
            ) { LineIcon(Glyph.Close, c.mute, size = 18.dp) }
        }
    }
}

/** The search panel is never blank: recent searches, quick filters (most-picked makes) and sections. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun SearchSuggestions(state: AppState, modifier: Modifier) {
    val cat = state.catalogue
    val focus = LocalFocusManager.current
    val makes = remember(cat) {
        cat.items.map { it.make }.filter { it.isNotBlank() && it.length < 24 }
            .groupingBy { it }.eachCount().entries.sortedByDescending { it.value }.take(8).map { it.key }
    }
    Column(modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(top = 16.dp, bottom = 24.dp)) {
        if (state.recentSearches.isNotEmpty()) {
            SectionHeading("Recent")
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                for (r in state.recentSearches) SectionChip(null, r, false) { state.query = r }
            }
            Spacer(Modifier.height(16.dp))
        }
        SectionHeading("Quick filters")
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            TierChip("essential", false) { state.tiers = setOf("essential"); focus.clearFocus() }
            for (m in makes) SectionChip(null, m, false) { state.query = m }
        }
        Spacer(Modifier.height(16.dp))
        SectionHeading("Sections")
        Spacer(Modifier.height(8.dp))
        for (s in cat.sections) {
            SuggestionRow(s.number, s.title, "${s.itemCount} items · ${s.codes}") {
                state.section = s.id; focus.clearFocus()
            }
        }
    }
}

@Composable
private fun SuggestionRow(code: String, title: String, sub: String, onClick: () -> Unit) {
    val c = LocalRigColors.current
    Row(
        Modifier.fillMaxWidth().heightIn(min = 48.dp).clickable(onClick = onClick).padding(vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(code, style = RigType.monoBold, color = c.acct, modifier = Modifier.width(32.dp))
        Column(Modifier.weight(1f)) {
            Text(title, style = RigType.bodyBold, color = c.ink)
            Text(sub, style = RigType.label, color = c.mute)
        }
    }
}
