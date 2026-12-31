package com.android.tv.profile

import android.app.Service
import android.content.Intent
import android.os.Bundle
import android.os.IBinder
import android.os.Process
import android.os.UserHandle

class TvProfileService : Service() {
    private val owner = Process.myUserHandle()

    private val manager = object : ITvProfileManager.Stub() {
        override fun getProfiles() = listOf(owner)
        override fun getCurrentProfile() = owner
        override fun isManagedProfile(user: UserHandle?) = false
        override fun getProfilePackages(user: UserHandle?) = emptyList<String>()
        override fun getProfileName(user: UserHandle?): String? = null

        override fun switchProfile(user: UserHandle?, callback: ITvProfileCallback?): Boolean {
            if (user != owner && user != UserHandle.CURRENT) return false
            callback?.onComplete(Bundle.EMPTY)
            return true
        }

        override fun switchAccount(
            user: UserHandle?, account: String?, flag: Boolean, callback: ITvProfileCallback?
        ) = false
    }

    override fun onBind(intent: Intent): IBinder? =
        if (intent.action == ITvProfileManager::class.java.name) manager else null
}
