package org.lineageos.mstarparts

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.UserHandle
import android.util.Log

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_BOOT_COMPLETED ||
            UserHandle.myUserId() != UserHandle.USER_SYSTEM) return

        val pending = goAsync()
        Backlight.worker.execute {
            try {
                if (!Backlight.migrate(context)) {
                    Log.w("MStarParts", "Could not migrate legacy brightness")
                }
            } finally {
                pending.finish()
            }
        }
    }
}
