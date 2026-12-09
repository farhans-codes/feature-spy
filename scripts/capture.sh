#!/usr/bin/env bash
# Usage: capture.sh <out_dir> <name>
# Saves <out_dir>/<name>.png (screenshot) and <out_dir>/<name>.xml (UI hierarchy).
set -euo pipefail
out="${1:?out dir required}"; name="${2:?name required}"
mkdir -p "$out"
export ANDROID_SERIAL="${ANDROID_SERIAL:-$(adb devices | awk 'NR>1 && $2=="device" && $1 ~ /^emulator-/ {print $1; exit}')}"
[[ -n "$ANDROID_SERIAL" ]] || { echo "no emulator" >&2; exit 1; }

adb exec-out screencap -p > "$out/$name.png"

if adb shell uiautomator dump /sdcard/__ui.xml >/dev/null 2>&1; then
  adb exec-out cat /sdcard/__ui.xml > "$out/$name.xml"
  adb shell rm -f /sdcard/__ui.xml
else
  echo "warn: UI dump failed (animation/secure screen) — use screenshot only" >&2
fi
echo "$out/$name.png"
