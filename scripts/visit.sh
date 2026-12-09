#!/usr/bin/env bash
# visit.sh <screens_dir> <name> <regex|-back|-scroll|-none|-tap X,Y|-long X,Y>
# Acts on the latest captured screen (tap node whose text/content-desc matches regex, or back/scroll),
# then captures <name> and prints its visible texts (D: = content-desc). Env: WAIT (s, default 3), N (max lines).
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; W="$1"; name="$2"; act="$3"
export ANDROID_SERIAL="${ANDROID_SERIAL:-$(adb devices | awk 'NR>1 && $2=="device" && $1 ~ /^emulator-/ {print $1; exit}')}"
prev=$(ls -t "$W"/*.xml 2>/dev/null | head -1)
case "$act" in
 -back) adb shell input keyevent KEYCODE_BACK;;
 -scroll) read -r w h < <(adb shell wm size | tr -d '\r' | awk -F'[ x]' '/Physical/{print $3, $4}')
         adb shell input swipe $((w/2)) $((h*4/5)) $((w/2)) $((h*3/10)) 400;;
 -none) ;;
 -tap) IFS=, read -r x y <<<"$4"; adb shell input tap "$x" "$y"; act="-tap $4";;
 -long) IFS=, read -r x y <<<"$4"; adb shell input swipe "$x" "$y" "$x" "$y" 800; act="-long $4";;
 *) r=$("$here/tap_text.sh" "$prev" "$act"); [[ $r == NOTFOUND* ]] && { echo "$r"; exit 1; };;
esac
sleep "${WAIT:-3}"; "$here/capture.sh" "$W" "$name" >/dev/null
# every step is logged so crawl_map.py can tell what was tapped on which screen
printf '%s\t%s\t%s\n' "$(basename "${prev:-START}" .xml)" "$act" "$name" >> "$W/actions.log"
echo "== $name"; grep -o '\(text\|content-desc\)="[^"]\+"' "$W/$name.xml" | sed 's/content-desc=/D:/;s/text=//' | awk '!s[$0]++' | head -"${N:-40}" | cut -c1-110 | tr '\n' '|'; echo
