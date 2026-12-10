package com.example.offgridrig.data

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/**
 * The catalogue as tools/build_app_data.py exports it to assets/catalogue.json (schema 1).
 * Only the parts the current screens use are mapped; budgets, packing and maintenance stay
 * as raw JSON until the Budgets and Lists screens need them (build steps 3 and 4).
 */
data class Catalogue(
    val built: String,
    val tiers: List<String>,
    val sections: List<Section>,
    val items: List<Item>,
    val drawings: Map<String, Drawing>,
    val zones: List<Zone>,
    val keyFigures: List<KeyFigure>,
    val raw: JSONObject,
) {
    val itemById: Map<String, Item> = items.associateBy { it.id }
    val sectionById: Map<String, Section> = sections.associateBy { it.id }
    val zoneById: Map<String, Zone> = zones.associateBy { it.id }

    /** Items of one section in code order, for previous / next on the item page. */
    fun sectionItems(sectionId: String): List<Item> = items.filter { it.section == sectionId }
}

data class Section(
    val id: String,
    val number: String,
    val title: String,
    val shortTitle: String,
    val intro: String,
    val points: List<String>,
    val image: String?,
    val itemCount: Int,
    val weightKg: Double,
    val priceEur: Double,
    val codes: String,
)

data class Spec(val label: String, val value: String, val note: String)

data class Price(
    val unitEur: Double?,
    val lineEur: Double?,
    val display: String,
    val qtySuffix: String,
    val basis: String,
    val month: String?,
    val source: String,
)

data class Weight(val unitKg: Double?, val lineKg: Double?, val caption: String)

data class RunnerUpPick(val make: String?, val model: String?, val priceEur: Double?, val weightKg: Double?)

data class Item(
    val id: String,
    val code: String,
    val section: String,
    val subcategory: String,
    val name: String,
    val shortName: String,
    val quantity: Int,
    val tier: String,
    val make: String,
    val model: String,
    val modelFull: String,
    val subtitle: String,
    val purpose: String,
    val whyThisOne: String,
    val install: String,
    val runnerUp: String,
    val runnerUpPick: RunnerUpPick,
    val dataNote: String,
    val specs: List<Spec>,
    val price: Price,
    val weight: Weight,
    val zone: String,
    val zoneLabel: String,
    val zoneNumber: Int?,
    val locationNote: String,
    val partNumber: String,
    val confidence: String,
    val image: String?,
    val notPictured: String?,
    val pdfPage: Int?,
)

data class Drawing(val file: String, val viewBox: List<Double>, val aspect: Double)

/** A zone's place on one drawing: marker point and highlight rect, as fractions of the viewBox. */
data class ZonePlace(val marker: List<Double>?, val rect: List<Double>?, val fill: Boolean)

data class Zone(
    val id: String,
    val number: Int,
    val label: String,
    val page: String,
    val farSide: Boolean,
    val on: Map<String, ZonePlace>,
    val items: List<String>,
)

data class KeyFigure(val key: String, val label: String, val value: String, val unit: String, val note: String, val accent: Boolean)

// ---- parsing ----------------------------------------------------------------------------------

private fun JSONObject.str(key: String): String = if (isNull(key)) "" else optString(key, "")
private fun JSONObject.strOrNull(key: String): String? = if (!has(key) || isNull(key)) null else optString(key).ifEmpty { null }
private fun JSONObject.dbl(key: String): Double? = if (!has(key) || isNull(key)) null else optDouble(key).takeIf { !it.isNaN() }
private fun JSONObject.int(key: String): Int? = if (!has(key) || isNull(key)) null else optInt(key)
private fun JSONArray?.objects(): List<JSONObject> = if (this == null) emptyList() else List(length()) { getJSONObject(it) }
private fun JSONArray?.strings(): List<String> = if (this == null) emptyList() else List(length()) { getString(it) }
private fun JSONArray?.doubles(): List<Double> = if (this == null) emptyList() else List(length()) { getDouble(it) }

object CatalogueLoader {
    fun load(context: Context): Catalogue {
        val text = context.assets.open("catalogue.json").bufferedReader(Charsets.UTF_8).use { it.readText() }
        return parse(JSONObject(text))
    }

    fun parse(o: JSONObject): Catalogue {
        val sections = o.optJSONArray("sections").objects().map { s ->
            Section(
                id = s.str("id"), number = s.str("number"), title = s.str("title"),
                shortTitle = s.str("short_title").ifEmpty { s.str("title") },
                intro = s.str("intro"), points = s.optJSONArray("points").strings(),
                image = s.strOrNull("image"), itemCount = s.optInt("item_count"),
                weightKg = s.dbl("weight_kg") ?: 0.0, priceEur = s.dbl("price_eur") ?: 0.0, codes = s.str("codes"),
            )
        }
        val items = o.optJSONArray("items").objects().map { i ->
            val p = i.optJSONObject("price") ?: JSONObject()
            val w = i.optJSONObject("weight") ?: JSONObject()
            val ru = i.optJSONObject("runner_up_pick") ?: JSONObject()
            Item(
                id = i.str("id"), code = i.str("code"), section = i.str("section"), subcategory = i.str("subcategory"),
                name = i.str("name"), shortName = i.str("short_name"), quantity = i.optInt("quantity", 1),
                tier = i.str("tier"), make = i.str("make"), model = i.str("model"), modelFull = i.str("model_full"),
                subtitle = i.str("subtitle"), purpose = i.str("purpose"), whyThisOne = i.str("why_this_one"),
                install = i.str("install"), runnerUp = i.str("runner_up"),
                runnerUpPick = RunnerUpPick(ru.strOrNull("make"), ru.strOrNull("model"), ru.dbl("price_eur"), ru.dbl("weight_kg")),
                dataNote = i.str("data_note"),
                specs = i.optJSONArray("specs").objects().map { Spec(it.str("label"), it.str("value"), it.str("note")) },
                price = Price(
                    p.dbl("unit_eur"), p.dbl("line_eur"), p.str("display"), p.str("qty_suffix"),
                    p.str("basis"), p.strOrNull("month"), p.str("source"),
                ),
                weight = Weight(w.dbl("unit_kg"), w.dbl("line_kg"), w.str("caption")),
                zone = i.str("zone"), zoneLabel = i.str("zone_label"), zoneNumber = i.int("zone_number"),
                locationNote = i.str("location_note"), partNumber = i.str("part_number"),
                confidence = i.str("confidence"), image = i.strOrNull("image"), notPictured = i.strOrNull("not_pictured"),
                pdfPage = i.int("pdf_page"),
            )
        }
        val drawingsObj = o.optJSONObject("drawings") ?: JSONObject()
        val drawings = drawingsObj.keys().asSequence().associateWith { k ->
            val d = drawingsObj.getJSONObject(k)
            Drawing(d.str("file"), d.optJSONArray("viewBox").doubles(), d.dbl("aspect") ?: 1.0)
        }
        val zones = o.optJSONArray("zones").objects().map { z ->
            val on = z.optJSONObject("on") ?: JSONObject()
            Zone(
                id = z.str("id"), number = z.optInt("number"), label = z.str("label"), page = z.str("page"),
                farSide = z.optBoolean("far_side"),
                on = on.keys().asSequence().associateWith { k ->
                    val pl = on.getJSONObject(k)
                    ZonePlace(
                        pl.optJSONArray("marker")?.doubles(), pl.optJSONArray("rect")?.doubles(),
                        pl.optBoolean("fill"),
                    )
                },
                items = z.optJSONArray("items").strings(),
            )
        }
        val kf = o.optJSONObject("key_figures") ?: JSONObject()
        val keyFigures = kf.keys().asSequence().map { k ->
            val f = kf.getJSONObject(k)
            KeyFigure(k, f.str("label"), f.str("value"), f.str("unit"), f.str("note"), f.optBoolean("accent"))
        }.toList()
        return Catalogue(
            built = o.str("built"), tiers = o.optJSONArray("tiers").strings(),
            sections = sections, items = items, drawings = drawings, zones = zones,
            keyFigures = keyFigures, raw = o,
        )
    }
}
