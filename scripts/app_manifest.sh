#!/usr/bin/env bash
# app_manifest.sh <pkg> [out_file]
# What the installed app itself declares: activities, deep links, widgets, notification channels, shortcuts.
# Each entry is a hint of a feature/screen; the run must visit it or explain why not.
set -uo pipefail
pkg="${1:?package required}"; out="${2:-/dev/stdout}"
export ANDROID_SERIAL="${ANDROID_SERIAL:-$(adb devices | awk 'NR>1 && $2=="device" && $1 ~ /^emulator-/ {print $1; exit}')}"
dump=$(adb shell dumpsys package "$pkg" | tr -d '\r')
{
echo "# Manifest of $pkg ($(grep -m1 versionName <<<"$dump" | sed 's/.*=//'))"
echo; echo "## Activities"
grep -oE "$pkg/[A-Za-z0-9_.\$]+" <<<"$dump" | sed "s|$pkg/||" | sort -u | sed 's/^/- [ ] /'
echo; echo "## Deep links (scheme://host/path)"
awk '/Scheme: "/{gsub(/"/,"",$2); s=$2} /Authority: "/{gsub(/"/,"",$2); print "- [ ] " s "://" $2}' <<<"$dump" | grep -vE '^- \[ \] (http|https)://$' | sort -u
echo; echo "## Notification channels"
adb shell dumpsys notification --noredact 2>/dev/null | tr -d '\r' | awk -v p="$pkg" '
  /AppSettings:/ {inpkg = index($0, p) > 0}
  inpkg && /NotificationChannel\{/ {n=$0; sub(/.*mName=/,"",n); sub(/, mDescription.*/,"",n); print "- [ ] " n}' | sort -u
echo; echo "## Home-screen widgets"
adb shell dumpsys appwidget 2>/dev/null | tr -d '\r' | grep -oE "provider=ComponentInfo\{$pkg/[^}]+" | sed "s|.*$pkg/|- [ ] |" | sort -u
echo; echo "## Launcher shortcuts"
adb shell dumpsys shortcut 2>/dev/null | tr -d '\r' | awk -v p="$pkg" '/Package: /{inp = index($0, p) > 0} inp && /shortLabel=/{l=$0; sub(/.*shortLabel=/,"",l); sub(/,.*/,"",l); print "- [ ] " l}' | sort -u
echo; echo "## Permissions requested (feature hints)"
grep -oE 'android.permission.(RECORD_AUDIO|ACCESS_FINE_LOCATION|ACCESS_COARSE_LOCATION|POST_NOTIFICATIONS|SCHEDULE_EXACT_ALARM|CAMERA|READ_CALENDAR|ACTIVITY_RECOGNITION|FOREGROUND_SERVICE_MEDIA_PLAYBACK)' <<<"$dump" | sort -u | sed 's/^/- /'
} > "$out"
