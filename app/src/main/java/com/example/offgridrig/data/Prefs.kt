package com.example.offgridrig.data

import android.content.Context
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.core.stringSetPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.first

private val Context.rigPrefs by preferencesDataStore(name = "rig")

/**
 * What the app keeps on the device between launches: Day/Night, the load-out (starred items, in
 * the order they were starred), the packing ticks and the recent searches. Nothing leaves the phone.
 */
data class Saved(
    val night: Boolean = false,
    val loadOut: List<String> = emptyList(),
    val ticks: Set<String> = emptySet(),
    val recentSearches: List<String> = emptyList(),
)

object RigPrefs {
    private val NIGHT = booleanPreferencesKey("night")
    private val LOAD_OUT = stringPreferencesKey("load_out")
    private val TICKS = stringSetPreferencesKey("packing_ticks")
    private val RECENT = stringPreferencesKey("recent_searches")

    // Lists are stored as one string, one entry a line, so their order survives (a string set has none).
    private fun lines(s: String?): List<String> = s?.split('\n')?.filter { it.isNotBlank() } ?: emptyList()

    suspend fun load(context: Context): Saved = try {
        val p = context.rigPrefs.data.first()
        Saved(
            night = p[NIGHT] ?: false,
            loadOut = lines(p[LOAD_OUT]),
            ticks = p[TICKS] ?: emptySet(),
            recentSearches = lines(p[RECENT]),
        )
    } catch (e: Exception) {
        Saved() // a damaged file must not stop the app from opening
    }

    suspend fun save(context: Context, s: Saved) {
        context.rigPrefs.edit { p ->
            p[NIGHT] = s.night
            p[LOAD_OUT] = s.loadOut.joinToString("\n")
            p[TICKS] = s.ticks
            p[RECENT] = s.recentSearches.joinToString("\n")
        }
    }
}
