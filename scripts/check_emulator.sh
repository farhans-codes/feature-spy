#!/usr/bin/env bash
# Usage: check_emulator.sh <package_id>
# Prints one of: NO_DEVICE | NOT_INSTALLED | INSTALLED <versionName>
set -euo pipefail
pkg="${1:?package id required}"

# Prefer $ANDROID_SERIAL, then an emulator, never silently pick a phone.
device="${ANDROID_SERIAL:-$(adb devices | awk 'NR>1 && $2=="device" && $1 ~ /^emulator-/ {print $1; exit}')}"
if [[ -z "${device}" ]]; then
  echo "NO_DEVICE"
  exit 0
fi

if adb -s "$device" shell pm list packages "$pkg" | tr -d '\r' | grep -qx "package:$pkg"; then
  ver=$(adb -s "$device" shell dumpsys package "$pkg" | tr -d '\r' | awk -F= '/versionName=/{print $2; exit}')
  echo "INSTALLED ${ver:-unknown} (device: $device)"
else
  echo "NOT_INSTALLED (device: $device)"
fi
