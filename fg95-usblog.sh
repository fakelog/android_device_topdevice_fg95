#!/system/bin/sh

if [ "$1" = hwc-access ]; then
    {
        id
        ls -ln /proc/cmdline
        awk '{
            for (i = 1; i <= NF; i++) {
                if ($i ~ /^cusdata_dataIndex_path=/) {
                    print "dataIndex parameter at byte", index($0, $i)
                    found = 1
                }
            }
            if (!found) print "dataIndex parameter absent"
        }' /proc/cmdline
        for file in /vendor/cusdata/config/dataIndex/dataIndex_1.ini \
            /vendor/cusdata/bsp/board/EL.MT9602-FG95/model/Customer_1.ini \
            /vendor/cusdata/bsp/common/panel/UD_VB1_8LANE_CSOT_URSA.ini; do
            if true < "$file"; then
                echo "$file open(readonly)=ok"
            else
                echo "$file open(readonly)=failed"
            fi
        done
        for name in MBOOT MPOOL; do
            node=/dev/block/platform/mstar_mci.0/by-name/$name
            ls -lnL "$node"
            if true < "$node"; then
                echo "$name open(readonly)=ok"
            else
                echo "$name open(readonly)=failed"
            fi
        done
    } > /dev/fg95-hwc/access 2>&1
    exit $?
fi

usb=/dev/fg95-usb
opts=nodev,nosuid,noexec,noatime

snapshot() {
    {
        cat /proc/uptime
        uname -r
        getenforce
        for prop in sys.boot_completed apexd.status init.svc.ueventd init.svc.logd \
            init.svc.midaemon init.svc.wait_for_keymaster init.svc.surfaceflinger \
            init.svc.vendor.hwcomposer-2-3 init.svc.zygote init.svc.adbd sys.usb.state; do
            echo "$prop=$(getprop "$prop")"
        done
        cat /dev/fg95-hwc/access
        ls -ld /dev/fusion0 /mnt/vendor/tmp/*_end
        awk '$2 ~ /^\/(system|vendor|data|cache|mnt\/vendor\/[^ ]+)$/' /proc/mounts
    } > "$out/state-$1.txt" 2>&1 || failed=1
    dmesg > "$out/kernel-$1.txt" 2>"$out/kernel-$1.err" || failed=1
    timeout 10 logcat -d -b main,system,crash,events -v threadtime -t 2000 \
        > "$out/android-$1.txt" 2>"$out/android-$1.err" || failed=1
    for kind in state kernel android; do
        [ -s "$out/$kind-$1.txt" ] || failed=1
    done
    sync || failed=1
}

start_trace() {
    # Stage in tmpfs so vold can take over the drive after the boot snapshots.
    trace=$(mktemp -d /dev/fg95-trace.XXXXXXXX) || return 1
    trap 'rm -f "$trace"/events.txt "$trace"/events.txt.1 "$trace"/events.txt.2 "$trace"/events.txt.3 "$trace"/logcat.err; rmdir "$trace"' EXIT
    timeout 600 logcat -b main,system,events,crash -v threadtime -T 1 \
        -f "$trace/events.txt" -r 1024 -n 3 -s \
        wm_set_resumed_activity wm_on_resume_called wm_activity_launch_time \
        am_proc_died am_anr am_crash PowerHAL \
        android.hardware.lights-service.mstar LightsService:E \
        > /dev/null 2>"$trace/logcat.err" &
    logger=$!
}

capture() {
    folder="FG95-$(cat /proc/sys/kernel/random/boot_id)"
    out="$usb/$folder"
    mkdir "$out" || return 1
    start_trace
    failed=0
    snapshot early
    sleep 15
    snapshot middle
    sleep 45
    snapshot late
    [ "$failed" = 0 ] || return 1
    echo 'Snapshots written' > "$out/DONE.TXT" || return 1
    sync
}

export_trace() {
    [ -d "$1/$folder" ] && [ -f "$1/FG95.LOG" ] && [ ! -s "$1/FG95.LOG" ] || return 1
    cp "$trace"/events.txt* "$trace/logcat.err" "$1/$folder/" || return 1
    dmesg | awk '/panel_brightness: PWM0/' > "$1/$folder/pwm.txt" || return 1
    echo 'Trace written' > "$1/$folder/TRACE.TXT" || return 1
    sync
}

# USB host modules load asynchronously in post-fs, before vold can mount media.
seconds=0
role=/sys/devices/Mstar-otg/software_id
while [ "$seconds" -lt 120 ]; do
    if [ -e "$role" ] && [ "$(cat "$role")" = 1 ]; then
        echo 0 > "$role"
    fi
    for dev in /dev/block/sd[a-z]1 /dev/block/sd[a-z]; do
        [ -b "$dev" ] || continue
        case "$(readlink -f "/sys/class/block/${dev##*/}")" in
            */usb[0-9]*/*) ;;
            *) continue ;;
        esac
        mount -t vfat -o "ro,$opts" "$dev" "$usb" || continue
        if [ -f "$usb/FG95.LOG" ] && [ ! -s "$usb/FG95.LOG" ]; then
            mount -t vfat -o "remount,rw,$opts" "$dev" "$usb" && capture
            result=$?
            umount "$usb" || exit 1
            [ -n "$logger" ] || exit 1
            wait "$logger"
            [ "$?" = 124 ] || exit 1
            [ -s "$trace/events.txt" ] || [ -s "$trace/events.txt.1" ] || exit 1
            device_id=$(cat "/sys/class/block/${dev##*/}/dev") || exit 1
            volume=$(awk -v dev="$device_id" '$3 == dev && $5 ~ /^\/mnt\/media_rw\// {print $5; exit}' /proc/self/mountinfo)
            [ -n "$volume" ] && export_trace "$volume" || exit 1
            exit "$result"
        fi
        umount "$usb" || exit 1
    done
    sleep 1
    seconds=$((seconds + 1))
done
