package com.example.offgridrig.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.ColorMatrix
import androidx.compose.ui.text.ExperimentalTextApi
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontVariation
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import com.example.offgridrig.R

/** The "Technical datasheet" tokens from app/DESIGN.md: Day, and Night (astro, red on black). */
@Immutable
data class RigColors(
    val night: Boolean,
    val bg: Color,
    val ink: Color,
    val ink2: Color,
    val mute: Color,
    val rule: Color,
    val tint: Color,
    val acc: Color,
    val acct: Color,
    val onAcct: Color,
    val chartGrey: Color,
    val tierLight: Color,
)

val DayColors = RigColors(
    night = false,
    bg = Color(0xFFFFFFFF), ink = Color(0xFF16181A), ink2 = Color(0xFF26292C), mute = Color(0xFF5D6166),
    rule = Color(0xFFC9CCD0), tint = Color(0xFFF1F2F3), acc = Color(0xFFE8590C), acct = Color(0xFFB4470B),
    onAcct = Color(0xFFFFFFFF), chartGrey = Color(0xFF8A8F95), tierLight = Color(0xFFF3A77D),
)

val NightColors = RigColors(
    night = true,
    bg = Color(0xFF000000), ink = Color(0xFFFF4A3D), ink2 = Color(0xFFE8392E), mute = Color(0xFFC2342A),
    rule = Color(0xFF3D0F0C), tint = Color(0xFF170605), acc = Color(0xFFFF4A3D), acct = Color(0xFFFF4A3D),
    onAcct = Color(0xFF000000), chartGrey = Color(0xFF7A1E17), tierLight = Color(0xFFA3271E),
)

val LocalRigColors = staticCompositionLocalOf { DayColors }

/** Night mode for renders: grey, then tinted red and dimmed (no other hue survives at the telescope). */
val NightImageFilter: ColorFilter = ColorFilter.colorMatrix(
    ColorMatrix(
        floatArrayOf(
            // like the mockup's grayscale + sepia + hue-rotate + brightness(0.55): a light studio grey
            // (about 217) comes out near #6e1712, dim enough beside the red-on-black text
            0.2126f * 0.50f, 0.7152f * 0.50f, 0.0722f * 0.50f, 0f, 0f,
            0.2126f * 0.10f, 0.7152f * 0.10f, 0.0722f * 0.10f, 0f, 0f,
            0.2126f * 0.08f, 0.7152f * 0.08f, 0.0722f * 0.08f, 0f, 0f,
            0f, 0f, 0f, 1f, 0f,
        ),
    ),
)

// ---- fonts (bundled, OFL) ---------------------------------------------------------------------
val BarlowCondensed = FontFamily(Font(R.font.barlow_condensed_bold, FontWeight.Bold))
val Barlow = FontFamily(
    Font(R.font.barlow_regular, FontWeight.Normal),
    Font(R.font.barlow_bold, FontWeight.Bold),
)

@OptIn(ExperimentalTextApi::class)
val JetBrainsMono = FontFamily(
    Font(R.font.jetbrains_mono, FontWeight.Normal, variationSettings = FontVariation.Settings(FontVariation.weight(400))),
    Font(R.font.jetbrains_mono, FontWeight.Bold, variationSettings = FontVariation.Settings(FontVariation.weight(700))),
)

/** Type scale: 32 / 20 / 16 / 12 only, weights 400 and 700 only. */
object RigType {
    val display = TextStyle(fontFamily = BarlowCondensed, fontWeight = FontWeight.Bold, fontSize = 32.sp, lineHeight = 36.sp)
    val title = TextStyle(fontFamily = BarlowCondensed, fontWeight = FontWeight.Bold, fontSize = 20.sp, lineHeight = 24.sp)
    val body = TextStyle(fontFamily = Barlow, fontWeight = FontWeight.Normal, fontSize = 16.sp, lineHeight = 24.sp)
    val bodyBold = body.copy(fontWeight = FontWeight.Bold)
    val label = TextStyle(fontFamily = Barlow, fontWeight = FontWeight.Normal, fontSize = 12.sp, lineHeight = 16.sp)
    val labelBold = label.copy(fontWeight = FontWeight.Bold, letterSpacing = 0.6.sp)
    val mono = TextStyle(fontFamily = JetBrainsMono, fontWeight = FontWeight.Normal, fontSize = 12.sp, lineHeight = 16.sp)
    val monoBold = mono.copy(fontWeight = FontWeight.Bold)
    val monoLarge = TextStyle(fontFamily = JetBrainsMono, fontWeight = FontWeight.Bold, fontSize = 20.sp, lineHeight = 24.sp)
    val figure = TextStyle(fontFamily = BarlowCondensed, fontWeight = FontWeight.Bold, fontSize = 32.sp, lineHeight = 32.sp)
}

@Composable
fun RigTheme(night: Boolean, content: @Composable () -> Unit) {
    val c = if (night) NightColors else DayColors
    // Material components still read a colour scheme; dynamic colour stays off.
    val scheme = if (night) darkColorScheme(
        primary = c.acc, onPrimary = c.onAcct, background = c.bg, onBackground = c.ink,
        surface = c.bg, onSurface = c.ink, surfaceVariant = c.tint, onSurfaceVariant = c.mute,
        outline = c.rule, secondaryContainer = c.tint, inverseSurface = c.ink, inverseOnSurface = c.bg,
    ) else lightColorScheme(
        primary = c.acct, onPrimary = c.onAcct, background = c.bg, onBackground = c.ink,
        surface = c.bg, onSurface = c.ink, surfaceVariant = c.tint, onSurfaceVariant = c.mute,
        outline = c.rule, secondaryContainer = c.tint, inverseSurface = c.ink, inverseOnSurface = c.bg,
    )
    CompositionLocalProvider(LocalRigColors provides c) {
        MaterialTheme(colorScheme = scheme, content = content)
    }
}
