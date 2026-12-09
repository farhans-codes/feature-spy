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
- Through `visit.sh` use `-tap X,Y` / `-long X,Y` instead of raw `input tap`, so the step lands in `actions.log` and counts in the coverage map.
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

## Coverage map (run after every ~15 captures, and before Phase 3)
`python3 scripts/crawl_map.py <screens_dir>` lists, per distinct screen, every tappable item never opened.
- Open each listed item, or excuse it in `<screens_dir>/skip.txt` (`<label regex><TAB><reason>`): reasons are `purchase`, `login`, `external link`, `same as <item>`, `destructive` (delete/reset).
- Done = the map says "N of N opened or excused".
- Items the XML can't see (custom-drawn drawers, Flutter canvases) are not in the map: list them by reading the PNG and tap them with `-tap X,Y`.

## Interaction checklist (on every main screen)
- tap, long-press on a list item / ayah / word, swipe left & right on rows and pages, pinch on reader
- overflow `⋮`, top-right icons, FAB
- empty state AND state with data (see "Seed data")
- first open AND reopen: `adb shell am force-stop <pkg>` then launch again — resume sheets, "continue reading", streak popups appear only then
- rotate once on the reader (`adb shell settings put system user_rotation 1`, back to 0) if a landscape layout is suspected

## Seed data (do this once, after the first pass over the empty app)
Many features only show with user data. Inside the app only (no account, no purchase):
- bookmark / pin / add a note to 3–4 items; create 2 collections/folders; then look for sort, reorder (drag), export, share
- start one plan / course and mark a day complete; open its detail page
- run 5–10 searches (text, number `2:255`, other script), play audio 2–3 times
- read ~2 minutes in the reader (streak / goal sheets trigger on time)
Then re-run the coverage map: new items appear on screens you already "finished".

## Time & events
- Grant notification permission once (say so in the report) to see notification settings and channels.
- Optional, last: move the clock a day (`adb shell su 0 date ...` only works on non-Play images; else Settings → System → Date & time, automatic off). Note any day-based UI (streak, daily ayah). Restore automatic time after.
- What still can't be seen goes to অনিশ্চিত with the reason (`needs next day`, `needs push`).

## Login & premium
- If the user signs in on the emulator themselves (test account), re-run the coverage map for login-only screens. Never type credentials.
- Paywall: list what is marked locked/Pro and its price text; never tap buy/subscribe/trial.

## Pitfalls seen in the pilot
- First-run coach marks ("Got it", "Next") and system "Viewing full screen" popups block taps — clear them first; note them as a finding (in-context tips).
- Engagement sheets appear by themselves (e.g. a streak sheet after 1 min of reading). Capture them: they are features.
- Too many BACK presses drop you to home; after a failed tap, re-capture with `-none` before acting again.
- Search: typing + Enter may only show a suggestion row; tap the "Search for …" row, and capture the results screen before pressing back.
- The pilot stopped at list screens (planner list, badge grid, drawer) and missed what was inside them. A list is not covered until its first item and its Create/Add button were opened.
- Number captures in order (`NN_name`) so the report's screenshot list reads as the flow. `visit.sh` taps on the most recently written XML.

## Depth rule
For each feature note the concrete behaviour (options, steps, defaults), not just the name — the report must say *how* it works.
Go 3 levels deep by default; always go further through Create / Add / New / Start / detail pages. Stop a branch when screens repeat (same signature in the coverage map).
If a popup/ad appears, close it and note it (ads frequency can itself be a finding).
