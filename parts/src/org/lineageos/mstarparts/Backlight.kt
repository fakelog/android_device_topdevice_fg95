package org.lineageos.mstarparts

import android.content.Context
import java.io.File
import java.util.concurrent.Executors

internal object Backlight {
    val worker = Executors.newSingleThreadExecutor()
    private val panel = File("/sys/devices/backlight/panel_brightness")
    private const val PERCENT = "percent"

    private fun preferences(context: Context) = context.createDeviceProtectedStorageContext()
        .getSharedPreferences("backlight", Context.MODE_PRIVATE)

    fun read(): Int? = runCatching {
        panel.bufferedReader().use { it.readLine()?.toIntOrNull() }
    }.getOrNull()?.takeIf { it in 0..100 }

    fun write(value: Int): Boolean = value in 0..100 && runCatching {
        panel.writeText(value.toString(), Charsets.US_ASCII)
    }.isSuccess

    fun save(context: Context, value: Int): Boolean = runCatching {
        preferences(context).edit().putInt(PERCENT, value).commit()
    }.getOrDefault(false)

    fun restore(context: Context) {
        val value = runCatching { preferences(context).getInt(PERCENT, -1) }.getOrNull()
        if (value != null) write(value)
    }
}
