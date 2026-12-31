package org.lineageos.mstarparts

import android.app.Activity
import android.os.Bundle
import android.os.UserHandle
import android.view.KeyEvent
import android.view.View
import android.view.WindowManager
import android.widget.Button
import android.widget.SeekBar
import android.widget.TextView

class BrightnessActivity : Activity(), SeekBar.OnSeekBarChangeListener {
    private lateinit var slider: SeekBar
    private lateinit var step: Button
    private lateinit var percentage: TextView
    private lateinit var message: TextView
    private var latestRequest = 0

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        if (UserHandle.myUserId() != UserHandle.USER_SYSTEM) {
            finish()
            return
        }
        window.clearFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND)
        setContentView(R.layout.brightness)
        slider = findViewById(R.id.slider)
        step = findViewById(R.id.step)
        percentage = findViewById(R.id.percentage)
        message = findViewById(R.id.message)
        val preferences = getPreferences(MODE_PRIVATE)
        setStep(preferences.getInt("remote_step", 1))
        step.setOnClickListener {
            val next = when (slider.keyProgressIncrement) {
                1 -> 5
                5 -> 10
                else -> 1
            }
            setStep(next)
            preferences.edit().putInt("remote_step", next).apply()
        }
        step.setOnFocusChangeListener { _, focused ->
            message.setText(if (focused) R.string.step_controls else R.string.controls)
        }
        slider.setOnSeekBarChangeListener(this)
    }

    private fun setStep(value: Int) {
        slider.keyProgressIncrement = value
        step.text = getString(R.string.remote_step, value)
    }

    override fun onResume() {
        super.onResume()
        val request = ++latestRequest
        slider.visibility = View.INVISIBLE
        step.visibility = View.INVISIBLE
        percentage.visibility = View.INVISIBLE
        Backlight.worker.execute {
            val value = Backlight.read(applicationContext)
            runOnUiThread {
                if (request != latestRequest) return@runOnUiThread
                if (value == null) return@runOnUiThread showUnavailable()
                slider.progress = value
                slider.visibility = View.VISIBLE
                step.visibility = View.VISIBLE
                slider.requestFocus()
                percentage.text = getString(R.string.percentage, value)
                percentage.visibility = View.VISIBLE
                message.setText(R.string.controls)
            }
        }
    }

    private fun showUnavailable() {
        slider.visibility = View.GONE
        step.visibility = View.GONE
        percentage.visibility = View.GONE
        message.setText(R.string.unavailable)
    }

    override fun onProgressChanged(bar: SeekBar, value: Int, fromUser: Boolean) {
        if (!fromUser || !bar.isShown) return
        val request = ++latestRequest
        Backlight.worker.execute {
            val applied = Backlight.write(applicationContext, value)
            runOnUiThread {
                if (request != latestRequest) return@runOnUiThread
                if (!applied) return@runOnUiThread showUnavailable()
                percentage.text = getString(R.string.percentage, value)
            }
        }
    }

    override fun onStartTrackingTouch(bar: SeekBar) = Unit
    override fun onStopTrackingTouch(bar: SeekBar) = Unit

    override fun onKeyDown(keyCode: Int, event: KeyEvent): Boolean = when (keyCode) {
        KeyEvent.KEYCODE_DPAD_CENTER, KeyEvent.KEYCODE_ENTER, KeyEvent.KEYCODE_NUMPAD_ENTER -> {
            finish()
            true
        }
        else -> super.onKeyDown(keyCode, event)
    }
}
