# Exploring a competitor app with adb

## Basic controls
- Always `export ANDROID_SERIAL=<emulator-id>` first — a phone may also be connected.
- Launch (monkey sometimes leaves Play Store in front, so use the resolved activity):
  `adb shell am start -n $(adb shell cmd package resolve-activity --brief -c android.intent.category.LAUNCHER <pkg> | tail -1 | tr -d '\r')`
  Confirm with `adb shell dumpsys activity activities | grep -m1 topResumedActivity`.
- Tap: `adb shell input tap X Y` (centre of the element's `bounds="[x1,y1][x2,y2]"` in the UI XML)
- Long-press: `adb shell input swipe X Y X Y 800`
- Scroll down: `adb shell input swipe 540 1600 540 600 300`
- Back: `adb shell input keyevent KEYCODE_BACK`
- Type: `adb shell input text "word"` (spaces as `%s`)
- Screen size: `adb shell wm size`

Flutter/Compose apps sometimes give empty UI XML — then pick coordinates from the screenshot (scale = device px / image px).

After every action wait ~1s, then capture. Name captures by order and place: `01_home`, `02_surah_list`, `03_ayah_longpress`...

## Coverage checklist (mark each visited or "not present")
- [ ] Onboarding / first-run setup (language, script, translation choice)
- [ ] Home / dashboard and every bottom tab
- [ ] Drawer / side menu / "more" page
- [ ] Main content reader (for Quran: surah, juz, page/mushaf view)
- [ ] Long-press / item actions menu (copy, share, bookmark, note, tafsir, word-by-word)
- [ ] Search (types: text, translation, root word, voice)
- [ ] Audio: reciter choice, repeat/loop ranges, speed, background play, download
- [ ] Bookmarks, notes, highlights, collections, history / last read
- [ ] Learning tools: memorization, word-by-word, grammar, quizzes
- [ ] Settings: fonts, sizes, themes, translations, tafsir sources, sync/backup
- [ ] Downloads / offline management
- [ ] Notifications, widgets, daily content, streaks/goals
- [ ] Sharing (as image/text), deep links
- [ ] Premium / paywall — note what is locked, don't buy

## Pitfalls seen in the pilot
- First-run coach marks ("Got it", "Next") and system "Viewing full screen" popups block taps — clear them first; note them as a finding (in-context tips).
- Engagement sheets appear by themselves (e.g. a streak sheet after 1 min of reading). Capture them: they are features.
- Too many BACK presses drop you to home; after a failed tap, re-capture with `-none` before acting again.
- Search: typing + Enter may only show a suggestion row; tap the "Search for …" row, and capture the results screen before pressing back.
- Number captures in order (`NN_name`) so the report's screenshot list reads as the flow. `visit.sh` taps on the most recently written XML.

## Depth rule
For each feature note the concrete behaviour (options, steps, defaults), not just the name — the report must say *how* it works.
Stop exploring a branch after ~3 levels deep or when screens repeat.
If a popup/ad appears, close it and note it (ads frequency can itself be a finding).
