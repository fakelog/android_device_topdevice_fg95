package org.lineageos.fg95.brightness;

import android.content.Context;
import android.content.SharedPreferences;

import java.io.BufferedReader;
import java.io.FileOutputStream;
import java.io.FileReader;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.Executor;
import java.util.concurrent.Executors;

final class Backlight {
    static final Executor WORKER = Executors.newSingleThreadExecutor();
    private static final String PANEL = "/sys/devices/backlight/panel_brightness";
    private static final String PERCENT = "percent";

    static int read() {
        try (BufferedReader reader = new BufferedReader(new FileReader(PANEL))) {
            int value = Integer.parseInt(reader.readLine());
            return value >= 0 && value <= 100 ? value : -1;
        } catch (IOException | SecurityException | NumberFormatException e) {
            return -1;
        }
    }

    static boolean write(int value) {
        if (value < 0 || value > 100) return false;
        try (FileOutputStream output = new FileOutputStream(PANEL)) {
            output.write(Integer.toString(value).getBytes(StandardCharsets.US_ASCII));
            return true;
        } catch (IOException | SecurityException e) {
            return false;
        }
    }

    private static SharedPreferences preferences(Context context) {
        return context.createDeviceProtectedStorageContext()
                .getSharedPreferences("backlight", Context.MODE_PRIVATE);
    }

    static boolean save(Context context, int value) {
        try {
            return preferences(context).edit().putInt(PERCENT, value).commit();
        } catch (RuntimeException e) {
            return false;
        }
    }

    static void restore(Context context) {
        int value;
        try {
            value = preferences(context).getInt(PERCENT, -1);
        } catch (RuntimeException e) {
            return;
        }
        write(value);
    }
}
