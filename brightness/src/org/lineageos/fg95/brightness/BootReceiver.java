package org.lineageos.fg95.brightness;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.os.UserHandle;

public final class BootReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context context, Intent intent) {
        if (!Intent.ACTION_BOOT_COMPLETED.equals(intent.getAction())
                || UserHandle.myUserId() != UserHandle.USER_SYSTEM) {
            return;
        }
        PendingResult pending = goAsync();
        Backlight.WORKER.execute(() -> {
            try {
                Backlight.restore(context);
            } finally {
                pending.finish();
            }
        });
    }
}
