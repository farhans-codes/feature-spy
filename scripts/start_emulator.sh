#!/usr/bin/env bash
# Usage: start_emulator.sh [avd_name]
# Ensures a Play Store emulator is running and booted. Creates AVD "Scout_Pixel7_PlayStore"
# (4 GB RAM) if no Play Store AVD exists. Prints the serial (emulator-XXXX) on success.
set -euo pipefail
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Library/Android/sdk}}"
EMU="$SDK/emulator/emulator"
AVDM=$(ls "$SDK"/cmdline-tools/*/bin/avdmanager 2>/dev/null | head -1 || true)
AVD_DIR="$HOME/.android/avd"

running=$(adb devices | awk 'NR>1 && $2=="device" && $1 ~ /^emulator-/ {print $1; exit}')
if [[ -n "$running" ]]; then echo "$running"; exit 0; fi

avd="${1:-}"
if [[ -z "$avd" ]]; then
  for a in $("$EMU" -list-avds); do
    grep -q '^PlayStore.enabled=true' "$AVD_DIR/$a.avd/config.ini" 2>/dev/null && { avd="$a"; break; }
  done
fi
if [[ -z "$avd" ]]; then
  img=$(ls -d "$SDK"/system-images/*/google_apis_playstore/* 2>/dev/null | sort -V | tail -1)
  [[ -n "$img" && -n "$AVDM" ]] || { echo "ERROR: no Play Store system image or avdmanager in $SDK" >&2; exit 1; }
  pkg="system-images;$(echo "${img#$SDK/system-images/}" | tr '/' ';')"
  avd="Scout_Pixel7_PlayStore"
  echo no | "$AVDM" create avd -n "$avd" -k "$pkg" -d pixel_7 --force >/dev/null
fi

cfg="$AVD_DIR/$avd.avd/config.ini"
# Smooth enough for exploring: 4 GB RAM, 512M heap.
sed -i '' 's/^hw.ramSize=.*/hw.ramSize=4096/; s/^vm.heapSize=.*/vm.heapSize=512M/' "$cfg"
# Stale locks from a previous instance block a restart.
pgrep -f "avd $avd" >/dev/null || rm -f "$AVD_DIR/$avd.avd/"*.lock 2>/dev/null || true

nohup "$EMU" -avd "$avd" -gpu host >"${TMPDIR:-/tmp}/scout-emulator.log" 2>&1 &
for _ in $(seq 1 90); do
  s=$(adb devices | awk 'NR>1 && $2=="device" && $1 ~ /^emulator-/ {print $1; exit}')
  if [[ -n "$s" && "$(adb -s "$s" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" == 1 ]]; then
    echo "$s"; exit 0
  fi
  sleep 4
done
echo "ERROR: emulator did not boot; see ${TMPDIR:-/tmp}/scout-emulator.log" >&2; exit 1
