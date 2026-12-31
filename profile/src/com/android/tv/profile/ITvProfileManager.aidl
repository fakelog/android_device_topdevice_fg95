package com.android.tv.profile;

import android.os.UserHandle;
import com.android.tv.profile.ITvProfileCallback;

// LauncherX 1.0.858724980 uses fixed transaction IDs, offset by FIRST_CALL_TRANSACTION.
interface ITvProfileManager {
    List<UserHandle> getProfiles() = 2;
    boolean isManagedProfile(in UserHandle user) = 3;
    boolean switchProfile(in UserHandle user, ITvProfileCallback callback) = 4;
    UserHandle getCurrentProfile() = 5;
    boolean switchAccount(in UserHandle user, String account, boolean flag, ITvProfileCallback callback) = 8;
    List<String> getProfilePackages(in UserHandle user) = 9;
    String getProfileName(in UserHandle user) = 10;
}
