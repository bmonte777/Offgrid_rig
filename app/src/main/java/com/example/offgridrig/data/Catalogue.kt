package com.example.offgridrig.data

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/**
 * The catalogue as tools/build_app_data.py exports it to assets/catalogue.json (schema 1).
 * Only the parts the screens use are mapped; the rest stays in [Catalogue.raw].
 */
data class Catalogue(
    val built: String,
    val tiers: List<String>,
    val sections: List<Section>,
    val items: List<Item>,
    val drawings: Map<String, Drawing>,
    val zones: List<Zone>,
    val keyFigures: List<KeyFigure>,
    val budgets: Budgets,
    val packing: Packing,
    val maintenance: Maintenance,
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

// ---- budgets (catalogue.json "budgets": weight, power, water & food) -------------------------

data class Budgets(val weight: WeightBudget, val power: PowerBudget, val waterFood: WaterFoodBudget)

data class WeightSegment(val label: String, val kg: Double)

data class SectionWeight(
    val key: String, val label: String,
    val essential: Double, val recommended: Double, val optional: Double, val totalKg: Double, val priceEur: Double,
)

data class WeightBudget(
    val kpis: List<KeyFigure>,
    val foodDays: Int,
    val totalKg: Double,
    val gvwrKg: Double,
    val gvwrLabel: String,
    val segments: List<WeightSegment>,
    val bySection: List<SectionWeight>,
)

data class SolarMonth(
    val month: String, val season: String,
    val totalKwh: Double, val deratedKwh: Double, val baseDayKwh: Double, val astroDayKwh: Double,
)

data class DailyLoad(val consumer: String, val item: String?, val tier: String, val summerWh: Double, val winterWh: Double, val basis: String)

/** Days the usable battery lasts with no sun, for one kind of day. */
data class NoSunDays(val label: String, val summer: Double, val winter: Double)

data class PowerBudget(
    val kpis: List<KeyFigure>,
    val derate: Double,
    val months: List<SolarMonth>,
    val baseDayWh: Map<String, Double>,
    val astroDayWh: Map<String, Double>,
    val loads: List<DailyLoad>,
    val optionalLoads: List<DailyLoad>,
    val nominalKwh: Double,
    val usableKwh: Double,
    val noSun: List<NoSunDays>,
)

/** Days of autonomy from careful use (max) to easy use (min). */
data class AutonomySpan(val label: String, val minDays: Double, val maxDays: Double, val note: String)

data class WaterFoodBudget(
    val kpis: List<KeyFigure>,
    val autonomy: List<AutonomySpan>,
    val logScale: Boolean,
    val axisMin: Double,
    val axisMax: Double,
    val ticks: List<Double>,
    val waterL: Double,
    val dryLegL: Double,
)

// ---- lists (catalogue.json "packing" and "maintenance") -------------------------------------

/** One block of the packing checklist: a rig zone (numbered) or a section of the loose kit (no number). */
data class PackBlock(val zone: String, val number: Int?, val label: String, val items: List<String>)

data class PackGroup(val title: String, val blocks: List<PackBlock>)

data class Packing(
    val groups: List<PackGroup>,
    val fillAndCharge: List<String>,
    val walkRound: List<String>,
    val optionalNote: String,
) {
    /** Every item on the checklist, once each, in checklist order. */
    val itemIds: List<String> = groups.flatMap { g -> g.blocks.flatMap { it.items } }.distinct()
}

data class ServiceTask(val task: String, val basis: String, val items: List<String>, val codes: List<String>)

data class ServiceGroup(val id: String, val title: String, val tasks: List<ServiceTask>)

data class Maintenance(val groups: List<ServiceGroup>, val note: String)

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
            keyFigures = keyFigures, budgets = parseBudgets(o.optJSONObject("budgets") ?: JSONObject()),
            packing = parsePacking(o.optJSONObject("packing") ?: JSONObject()),
            maintenance = parseMaintenance(o.optJSONObject("maintenance") ?: JSONObject()),
            raw = o,
        )
    }

    /** Groups hold rig zones ("zones") or, for the loose kit, one zone split by section ("sections"). */
    fun parsePacking(p: JSONObject): Packing = Packing(
        groups = p.optJSONArray("groups").objects().map { g ->
            val blocks = if (g.has("zones")) g.optJSONArray("zones").objects().map {
                PackBlock(it.str("zone"), it.int("number"), it.str("label"), it.optJSONArray("items").strings())
            } else g.optJSONArray("sections").objects().map {
                PackBlock(g.str("zone"), null, it.str("label"), it.optJSONArray("items").strings())
            }
            PackGroup(g.str("title"), blocks)
        },
        fillAndCharge = p.optJSONArray("fill_and_charge").strings(),
        walkRound = p.optJSONArray("walk_round").strings(),
        optionalNote = p.str("optional_note"),
    )

    fun parseMaintenance(m: JSONObject): Maintenance = Maintenance(
        groups = m.optJSONArray("groups").objects().map { g ->
            ServiceGroup(
                g.str("id"), g.str("title"),
                g.optJSONArray("tasks").objects().map {
                    ServiceTask(it.str("task"), it.str("basis"), it.optJSONArray("items").strings(), it.optJSONArray("codes").strings())
                },
            )
        },
        note = m.str("toyota_note"),
    )

    private fun kpis(a: JSONArray?): List<KeyFigure> = a.objects().mapIndexed { i, f ->
        KeyFigure(i.toString(), f.str("label"), f.str("value"), f.str("unit"), f.str("note"), f.optBoolean("accent"))
    }

    private fun numMap(o: JSONObject?): Map<String, Double> =
        if (o == null) emptyMap() else o.keys().asSequence().associateWith { o.optDouble(it, 0.0) }

    private fun loads(a: JSONArray?): List<DailyLoad> = a.objects().map {
        DailyLoad(it.str("consumer"), it.strOrNull("item"), it.str("tier"), it.dbl("summer_wh") ?: 0.0, it.dbl("winter_wh") ?: 0.0, it.str("basis"))
    }

    fun parseBudgets(b: JSONObject): Budgets {
        val w = b.optJSONObject("weight") ?: JSONObject()
        val lr = w.optJSONObject("loaded_rig") ?: JSONObject()
        val weight = WeightBudget(
            kpis = kpis(w.optJSONArray("kpis")),
            foodDays = lr.optInt("food_days"),
            totalKg = lr.dbl("total_kg") ?: 0.0,
            gvwrKg = lr.dbl("gvwr_kg") ?: 0.0,
            gvwrLabel = lr.str("gvwr_label").ifEmpty { "reference" },
            segments = lr.optJSONArray("segments").objects().map { WeightSegment(it.str("label"), it.dbl("kg") ?: 0.0) },
            bySection = w.optJSONArray("by_section").objects().map {
                SectionWeight(
                    it.str("key"), it.str("label"), it.dbl("essential") ?: 0.0, it.dbl("recommended") ?: 0.0,
                    it.dbl("optional") ?: 0.0, it.dbl("total_kg") ?: 0.0, it.dbl("price_eur") ?: 0.0,
                )
            },
        )
        val p = b.optJSONObject("power") ?: JSONObject()
        val bat = p.optJSONObject("battery") ?: JSONObject()
        val power = PowerBudget(
            kpis = kpis(p.optJSONArray("kpis")),
            derate = p.dbl("derate") ?: 0.0,
            months = p.optJSONArray("months").objects().map {
                SolarMonth(
                    it.str("month"), it.str("season"), it.dbl("total_kwh") ?: 0.0, it.dbl("derated_kwh") ?: 0.0,
                    it.dbl("base_day_kwh") ?: 0.0, it.dbl("astro_day_kwh") ?: 0.0,
                )
            },
            baseDayWh = numMap(p.optJSONObject("base_day_wh")),
            astroDayWh = numMap(p.optJSONObject("astro_day_wh")),
            loads = loads(p.optJSONArray("loads")),
            optionalLoads = loads(p.optJSONArray("optional_loads")),
            nominalKwh = bat.dbl("nominal_kwh") ?: 0.0,
            usableKwh = bat.dbl("usable_kwh") ?: 0.0,
            noSun = bat.optJSONArray("autonomy_days_no_sun").objects().map {
                NoSunDays(it.str("label"), it.dbl("summer") ?: 0.0, it.dbl("winter") ?: 0.0)
            },
        )
        val wf = b.optJSONObject("water_food") ?: JSONObject()
        val ax = wf.optJSONObject("autonomy_axis") ?: JSONObject()
        val waterFood = WaterFoodBudget(
            kpis = kpis(wf.optJSONArray("kpis")),
            autonomy = wf.optJSONArray("autonomy").objects().map {
                AutonomySpan(it.str("label"), it.dbl("min_days") ?: 0.0, it.dbl("max_days") ?: 0.0, it.str("note"))
            },
            logScale = ax.str("scale") == "log",
            axisMin = ax.dbl("min_days") ?: 1.0,
            axisMax = ax.dbl("max_days") ?: 120.0,
            ticks = ax.optJSONArray("ticks").doubles(),
            waterL = wf.dbl("water_l") ?: 0.0,
            dryLegL = wf.dbl("water_dry_leg_l") ?: 0.0,
        )
        return Budgets(weight, power, waterFood)
    }
}
