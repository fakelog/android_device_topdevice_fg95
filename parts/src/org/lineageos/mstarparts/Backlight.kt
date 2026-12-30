package org.lineageos.mstarparts

import android.content.Context
import android.os.PowerManager
import android.provider.Settings
import java.util.concurrent.Executors
import kotlin.math.roundToInt

internal object Backlight {
    val worker = Executors.newSingleThreadExecutor()
    private const val LEGACY_PREFS = "backlight"
    private const val PERCENT = "percent"

    fun read(context: Context): Int? = runCatching {
        val value = Settings.System.getString(context.contentResolver,
            Settings.System.SCREEN_BRIGHTNESS_FLOAT)?.toFloat()
            ?: context.getSystemService(PowerManager::class.java)
                ?.getBrightnessConstraint(PowerManager.BRIGHTNESS_CONSTRAINT_TYPE_DEFAULT)
            ?: return null
        if (value !in 0f..1f) return null
        (value * 100).roundToInt()
    }.getOrNull()

    private fun applyBrightness(context: Context, value: Int): Boolean {
        val target = value / 100f
        val resolver = context.contentResolver
        return Settings.System.putFloat(resolver, Settings.System.SCREEN_BRIGHTNESS_FLOAT, target) &&
            Settings.System.getFloat(resolver, Settings.System.SCREEN_BRIGHTNESS_FLOAT) == target
    }

    fun migrate(context: Context): Boolean = runCatching {
        val storage = context.createDeviceProtectedStorageContext()
        val preferences = storage.getSharedPreferences(LEGACY_PREFS, Context.MODE_PRIVATE)
        if (!preferences.contains(PERCENT)) return true
        val legacy = preferences.all[PERCENT] as? Int
        if (legacy != null && legacy in 0..100 && !applyBrightness(context, legacy)) return false
        storage.deleteSharedPreferences(LEGACY_PREFS)
    }.getOrDefault(false)

    fun write(context: Context, value: Int): Boolean = value in 0..100 && runCatching {
        // A slider change can precede BOOT_COMPLETED or follow a failed migration.
        val storage = context.createDeviceProtectedStorageContext()
        val preferences = storage.getSharedPreferences(LEGACY_PREFS, Context.MODE_PRIVATE)
        applyBrightness(context, value) &&
            (!preferences.contains(PERCENT) || storage.deleteSharedPreferences(LEGACY_PREFS))
    }.getOrDefault(false)
}
