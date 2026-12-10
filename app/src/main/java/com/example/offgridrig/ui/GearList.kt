package com.example.offgridrig.ui

import androidx.compose.foundation.ExperimentalFoundationApi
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
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.example.offgridrig.data.AssetImages
import com.example.offgridrig.data.Catalogue
import com.example.offgridrig.data.Item

private sealed interface Row_ {
    data class Header(val key: String, val sectionLine: String, val subcategory: String) : Row_
    data class Entry(val item: Item) : Row_
}

fun matches(item: Item, catalogue: Catalogue, query: String): Boolean {
    val q = query.trim().lowercase()
    if (q.isEmpty()) return true
    val hay = listOf(
        item.code, item.make, item.model, item.modelFull, item.name, item.subcategory, item.tier,
        catalogue.sectionById[item.section]?.title ?: "", item.zoneLabel, item.partNumber,
    ).joinToString(" ").lowercase()
    return q.split(Regex("\\s+")).all { it in hay }
}

fun filteredItems(state: AppState): List<Item> = state.catalogue.items.filter { i ->
    (state.section == null || i.section == state.section) &&
        (state.tiers.isEmpty() || i.tier in state.tiers) &&
        matches(i, state.catalogue, state.query)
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
        GearListPane(state, tablet = true, selectedId = selected?.id, modifier = Modifier.width(440.dp).fillMaxHeight())
        Box(Modifier.width(1.dp).fillMaxHeight().background(c.rule))
        Box(Modifier.weight(1f).fillMaxHeight()) {
            if (selected != null) ItemPage(state, selected, tablet = true, onClose = null)
            else Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text("No item matches the filters.", style = RigType.body, color = c.mute)
            }
        }
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun GearListPane(state: AppState, tablet: Boolean, selectedId: String?, modifier: Modifier) {
    val c = LocalRigColors.current
    val cat = state.catalogue
    val margin = if (tablet) 32.dp else 16.dp
    var searchFocused by remember { mutableStateOf(false) }
    val visible = filteredItems(state)
    val rows = remember(visible) {
        val out = ArrayList<Row_>()
        var lastKey = ""
        for (i in visible) {
            val key = i.section + "|" + i.subcategory
            if (key != lastKey) {
                val s = cat.sectionById[i.section]
                out += Row_.Header(key + "|" + out.size, "${s?.number ?: ""} ${s?.shortTitle ?: i.section}", i.subcategory)
                lastKey = key
            }
            out += Row_.Entry(i)
        }
        out
    }
    val listState = rememberLazyListState()
    LaunchedEffect(state.section, state.tiers, state.query) { listState.scrollToItem(0) }

    Column(modifier) {
        Column(Modifier.padding(horizontal = margin)) {
            ScreenHeader("Gear", state, tablet, sub = "${visible.size} of ${cat.items.size} items")
            SearchField(state, onFocus = { searchFocused = it })
        }
        if (searchFocused && state.query.isBlank()) {
            SearchSuggestions(state, Modifier.padding(horizontal = margin))
            return@Column
        }
        Spacer(Modifier.height(12.dp))
        Row(
            Modifier.horizontalScroll(rememberScrollState()).padding(horizontal = margin),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            Chip("All", state.section == null) { state.section = null }
            for (s in cat.sections) Chip("${s.number} ${s.shortTitle}", state.section == s.id) {
                state.section = if (state.section == s.id) null else s.id
            }
        }
        Spacer(Modifier.height(8.dp))
        Row(
            Modifier.horizontalScroll(rememberScrollState()).padding(horizontal = margin),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            for (t in cat.tiers) Chip(tierLabel(t), t in state.tiers, tier = t) {
                state.tiers = if (t in state.tiers) state.tiers - t else state.tiers + t
            }
        }
        Spacer(Modifier.height(8.dp))
        if (visible.isEmpty()) {
            Column(Modifier.padding(margin)) {
                Text("No items match.", style = RigType.body, color = c.ink2)
                Spacer(Modifier.height(8.dp))
                Chip("Clear filters", false) { state.query = ""; state.section = null; state.tiers = emptySet() }
            }
            return@Column
        }
        LazyColumn(state = listState, contentPadding = PaddingValues(bottom = 24.dp), modifier = Modifier.fillMaxSize()) {
            items(rows, key = { r -> if (r is Row_.Header) r.key else (r as Row_.Entry).item.id }) { r ->
                when (r) {
                    is Row_.Header -> GroupHeader(r, margin)
                    is Row_.Entry -> GearRow(
                        r.item, selected = r.item.id == selectedId, margin = margin,
                        starred = r.item.id in state.loadOut,
                    ) { state.openItem = r.item.id }
                }
            }
        }
    }
}

@Composable
private fun GroupHeader(h: Row_.Header, margin: Dp) {
    val c = LocalRigColors.current
    Column(Modifier.fillMaxWidth().background(c.bg).padding(start = margin, end = margin, top = 20.dp, bottom = 8.dp)) {
        Text(h.sectionLine.uppercase(), style = RigType.labelBold, color = c.mute)
        Text(h.subcategory.uppercase(), style = RigType.title, color = c.ink)
    }
}

@Composable
private fun GearRow(item: Item, selected: Boolean, margin: Dp, starred: Boolean, onClick: () -> Unit) {
    val c = LocalRigColors.current
    Column(
        Modifier.fillMaxWidth()
            .background(if (selected) c.acc.copy(alpha = 0.10f) else Color.Transparent)
            .clickable(onClick = onClick),
    ) {
        Row(
            Modifier.fillMaxWidth().heightIn(min = 72.dp).padding(horizontal = margin, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            val thumbMod = Modifier.size(width = 80.dp, height = 48.dp).clip(RoundedCornerShape(8.dp))
            if (item.image != null) AssetImage(AssetImages.thumb(item.image), thumbMod)
            else NotPicturedPanel(item.notPictured, thumbMod, compact = true)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    TierMark(item.tier)
                    Spacer(Modifier.width(6.dp))
                    Text(item.code, style = RigType.monoBold, color = c.acct)
                    Spacer(Modifier.width(8.dp))
                    Text(
                        item.make.uppercase(), style = RigType.label, color = c.mute,
                        maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(1f, fill = false),
                    )
                    if (starred) {
                        Spacer(Modifier.width(6.dp))
                        LineIcon(Glyph.StarFilled, c.acc, size = 14.dp)
                    }
                }
                Text(
                    item.model.ifBlank { item.shortName }, style = RigType.bodyBold, color = c.ink,
                    maxLines = 2, overflow = TextOverflow.Ellipsis,
                )
                if (item.image == null && item.notPictured != null) {
                    Text("Not pictured · ${item.notPictured}", style = RigType.label, color = c.mute, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
            }
            Spacer(Modifier.width(12.dp))
            Column(horizontalAlignment = Alignment.End) {
                Text(item.price.display + item.price.qtySuffix, style = RigType.monoBold, color = c.acct)
                Text(kg(item.weight.lineKg), style = RigType.mono, color = c.ink2)
            }
        }
        Hairline(Modifier.padding(start = margin + 92.dp))
    }
}

@Composable
fun Chip(text: String, active: Boolean, tier: String? = null, onClick: () -> Unit) {
    val c = LocalRigColors.current
    val shape = RoundedCornerShape(24.dp)
    Row(
        Modifier.height(40.dp).clip(shape)
            .then(if (active) Modifier.background(c.ink, shape) else Modifier.border(1.dp, c.rule, shape))
            .clickable(role = Role.Checkbox, onClick = onClick)
            .padding(horizontal = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (tier != null) {
            if (active) Box(Modifier.size(10.dp).background(c.bg)) { } else TierMark(tier)
            Spacer(Modifier.width(8.dp))
        }
        Text(text, style = RigType.labelBold, color = if (active) c.bg else c.ink)
    }
}

@Composable
private fun SearchField(state: AppState, onFocus: (Boolean) -> Unit) {
    val c = LocalRigColors.current
    val focus = LocalFocusManager.current
    val requester = remember { FocusRequester() }
    val shape = RoundedCornerShape(24.dp)
    Row(
        Modifier.fillMaxWidth().height(48.dp).clip(shape).background(c.tint, shape).padding(start = 14.dp, end = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        LineIcon(Glyph.Search, c.mute, size = 20.dp)
        Spacer(Modifier.width(10.dp))
        Box(Modifier.weight(1f), contentAlignment = Alignment.CenterStart) {
            if (state.query.isEmpty()) Text("Search make, model, code…", style = RigType.body, color = c.mute)
            BasicTextField(
                value = state.query, onValueChange = { state.query = it },
                singleLine = true, textStyle = RigType.body.copy(color = c.ink),
                cursorBrush = SolidColor(c.acc),
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                keyboardActions = KeyboardActions(onSearch = {
                    val q = state.query.trim()
                    if (q.isNotEmpty()) {
                        state.recentSearches.remove(q); state.recentSearches.add(0, q)
                        while (state.recentSearches.size > 6) state.recentSearches.removeAt(state.recentSearches.lastIndex)
                    }
                    focus.clearFocus()
                }),
                modifier = Modifier.fillMaxWidth().focusRequester(requester).onFocusChanged { onFocus(it.isFocused) },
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
            Spacer(Modifier.height(8.dp))
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                for (r in state.recentSearches) Chip(r, false) { state.query = r }
            }
            Spacer(Modifier.height(20.dp))
        }
        SectionHeading("Quick filters")
        Spacer(Modifier.height(8.dp))
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Chip("Essential only", false, tier = "essential") { state.tiers = setOf("essential"); focus.clearFocus() }
            for (m in makes) Chip(m, false) { state.query = m }
        }
        Spacer(Modifier.height(20.dp))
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
