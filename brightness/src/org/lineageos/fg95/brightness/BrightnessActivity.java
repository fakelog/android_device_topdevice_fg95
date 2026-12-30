package org.lineageos.fg95.brightness;

import android.app.Activity;
import android.os.Bundle;
import android.os.UserHandle;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.SeekBar;
import android.widget.TextView;

public final class BrightnessActivity extends Activity implements SeekBar.OnSeekBarChangeListener {
    private SeekBar slider;
    private TextView percentage;
    private TextView message;
    private int latestRequest;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (UserHandle.myUserId() != UserHandle.USER_SYSTEM) {
            finish();
            return;
        }
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND);
        setContentView(R.layout.brightness);
        slider = findViewById(R.id.slider);
        percentage = findViewById(R.id.percentage);
        message = findViewById(R.id.message);
        slider.setKeyProgressIncrement(1);
        slider.setOnSeekBarChangeListener(this);
    }

    @Override
    protected void onResume() {
        super.onResume();
        int request = ++latestRequest;
        slider.setVisibility(View.INVISIBLE);
        percentage.setVisibility(View.INVISIBLE);
        Backlight.WORKER.execute(() -> {
            int value = Backlight.read();
            runOnUiThread(() -> {
                if (request != latestRequest) return;
                if (value < 0) {
                    showUnavailable();
                    return;
                }
                slider.setProgress(value);
                slider.setVisibility(View.VISIBLE);
                slider.requestFocus();
                percentage.setText(getString(R.string.percentage, value));
                percentage.setVisibility(View.VISIBLE);
                message.setText(R.string.controls);
            });
        });
    }

    private void showUnavailable() {
        slider.setVisibility(View.GONE);
        percentage.setVisibility(View.GONE);
        message.setText(R.string.unavailable);
    }

    @Override
    public void onProgressChanged(SeekBar bar, int value, boolean fromUser) {
        if (!fromUser || !bar.isShown()) {
            return;
        }
        int request = ++latestRequest;
        Backlight.WORKER.execute(() -> {
            boolean applied = Backlight.write(value);
            boolean saved = applied && Backlight.save(getApplicationContext(), value);
            runOnUiThread(() -> {
                if (request != latestRequest) return;
                if (!applied) {
                    showUnavailable();
                    return;
                }
                percentage.setText(getString(R.string.percentage, value));
                message.setText(saved ? R.string.controls : R.string.not_saved);
            });
        });
    }

    @Override
    public void onStartTrackingTouch(SeekBar bar) {}

    @Override
    public void onStopTrackingTouch(SeekBar bar) {}

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        switch (keyCode) {
            case KeyEvent.KEYCODE_DPAD_CENTER:
            case KeyEvent.KEYCODE_ENTER:
            case KeyEvent.KEYCODE_NUMPAD_ENTER:
                finish();
                return true;
            default:
                return super.onKeyDown(keyCode, event);
        }
    }
}
