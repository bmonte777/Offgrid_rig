package com.example.offgridrig.data

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.LruCache
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.vector.PathParser
import org.xmlpull.v1.XmlPullParser
import android.util.Xml

/** Decoded renders and thumbnails from assets/, cached by path (sized in bytes, about 48 MB). */
object AssetImages {
    private val cache = object : LruCache<String, Bitmap>(48 * 1024 * 1024) {
        override fun sizeOf(key: String, value: Bitmap) = value.byteCount
    }

    fun cached(path: String): Bitmap? = cache.get(path)

    /** Blocking: call off the main thread. Returns null if the file is missing. */
    fun load(context: Context, path: String): Bitmap? {
        cache.get(path)?.let { return it }
        val bmp = runCatching {
            context.assets.open(path).use { BitmapFactory.decodeStream(it) }
        }.getOrNull() ?: return null
        cache.put(path, bmp)
        return bmp
    }

    fun thumb(image: String) = "thumbs/$image.webp"
    fun render(image: String) = "renders/$image.webp"
}

/**
 * The rig drawings use only path, rect, polygon and circle inside one <g> with stroke and fill
 * attributes (tools/build_app_data.py strips text, styles and markers), so a small parser is enough
 * and keeps the app free of an SVG library. Colours are mapped at draw time: the dark stroke becomes
 * the theme's ink, white fills become the theme's background (red-on-black at night).
 */
class SvgDrawing(val viewBox: FloatArray, val shapes: List<SvgShape>) {
    val width get() = viewBox[2]
    val height get() = viewBox[3]
}

class SvgShape(val path: Path, val stroke: Boolean, val fillWhite: Boolean, val strokeWidth: Float)

object SvgLoader {
    private val cache = HashMap<String, SvgDrawing>()

    fun load(context: Context, file: String): SvgDrawing = synchronized(cache) {
        cache.getOrPut(file) { context.assets.open(file).use { parse(it.reader().readText()) } }
    }

    fun parse(text: String): SvgDrawing {
        val parser = Xml.newPullParser()
        parser.setInput(text.reader())
        var viewBox = floatArrayOf(0f, 0f, 100f, 100f)
        val shapes = ArrayList<SvgShape>()
        // inherited presentation attributes, one frame per open element
        val stack = ArrayDeque<Map<String, String>>()
        stack.addLast(mapOf("fill" to "#000000", "stroke" to "none", "stroke-width" to "1"))
        while (parser.next() != XmlPullParser.END_DOCUMENT) {
            when (parser.eventType) {
                XmlPullParser.START_TAG -> {
                    val attrs = HashMap(stack.last())
                    for (i in 0 until parser.attributeCount) attrs[parser.getAttributeName(i)] = parser.getAttributeValue(i)
                    stack.addLast(attrs)
                    when (parser.name) {
                        "svg" -> attrs["viewBox"]?.let { vb ->
                            val n = vb.trim().split(Regex("[\\s,]+")).mapNotNull { it.toFloatOrNull() }
                            if (n.size == 4) viewBox = n.toFloatArray()
                        }
                        "path" -> attrs["d"]?.let { shapes += shape(PathParser().parsePathString(it).toPath(), attrs) }
                        "rect" -> {
                            val x = attrs.f("x"); val y = attrs.f("y"); val w = attrs.f("width"); val h = attrs.f("height")
                            val rx = attrs["rx"]?.toFloatOrNull() ?: 0f
                            val p = Path()
                            if (rx > 0f) p.addRoundRect(androidx.compose.ui.geometry.RoundRect(x, y, x + w, y + h, rx, rx))
                            else p.addRect(androidx.compose.ui.geometry.Rect(x, y, x + w, y + h))
                            shapes += shape(p, attrs)
                        }
                        "circle" -> {
                            val cx = attrs.f("cx"); val cy = attrs.f("cy"); val r = attrs.f("r")
                            val p = Path(); p.addOval(androidx.compose.ui.geometry.Rect(cx - r, cy - r, cx + r, cy + r))
                            shapes += shape(p, attrs)
                        }
                        "polygon", "polyline" -> {
                            val n = (attrs["points"] ?: "").trim().split(Regex("[\\s,]+")).mapNotNull { it.toFloatOrNull() }
                            if (n.size >= 4) {
                                val p = Path(); p.moveTo(n[0], n[1])
                                var i = 2
                                while (i + 1 < n.size) { p.lineTo(n[i], n[i + 1]); i += 2 }
                                if (parser.name == "polygon") p.close()
                                shapes += shape(p, attrs)
                            }
                        }
                    }
                }
                XmlPullParser.END_TAG -> if (stack.size > 1) stack.removeLast()
            }
        }
        return SvgDrawing(viewBox, shapes)
    }

    private fun Map<String, String>.f(k: String) = this[k]?.toFloatOrNull() ?: 0f

    private fun shape(p: Path, a: Map<String, String>): SvgShape {
        val fill = (a["fill"] ?: "none").lowercase()
        val stroke = (a["stroke"] ?: "none").lowercase()
        return SvgShape(
            path = p,
            stroke = stroke != "none",
            fillWhite = fill == "#ffffff" || fill == "#fff" || fill == "white",
            strokeWidth = a["stroke-width"]?.toFloatOrNull() ?: 1f,
        )
    }
}
