# Notion output: "Other app Idea" table

Target: the inline table on **Other app Idea** (IRD DEV DOCS / ONE UMMAH / RND)
- page: https://app.notion.com/p/3a94e2b18826805b9bccde45108c6fdb
- data source: `collection://3a94e2b1-8826-8002-b5dc-000bf3250aad` (one property: `Name`, title)

The page itself only holds the table; **each competitor is one row**, and the analysis lives inside the row page. Read 1–2 existing rows first (e.g. "Quran Majeed - Green tech", "Muslim Pro") and match their style.

Writing to Notion publishes to the team: ask once at the start of the run ("Notion-এর Other app Idea টেবিলে তুলব?"). That yes covers this run only. If the user gives another table/page link, use that instead.

## 1. Row
- Before creating, query the table for a row with the same competitor (title contains the app name). If found, ask: add to it, or make a new row. Never duplicate silently, never overwrite.
- New row: `Name` = `<Competitor app> - <Publisher>` (e.g. `Al Quran - Greentech Apps`). Old rows link the Name to a Drive video; we have no video, so plain text (or a link the user gives).
- Under the title, first line: `তুলনা: <our app> (<branch>@<sha>) · কম্পিটিটর ভার্সন <x.y.z> · <YYYY-MM-DD> · feature-spy`

## 2. Body (Notion-flavored markdown, Bangla text, English feature names in brackets)

Optional at top, like the Quran Majeed row: an h1 toggle `CLEAN-FORMAT` with the same features in simple emoji bullets for non-developers.

Then the detailed list — **only NEW and IMPROVEMENT items** (SAME items never go to Notion; UNCERTAIN only if the user wants them, under a final `- [ ] **অনিশ্চিত (যাচাই বাকি)**` group):

```
- [ ] **<বাংলা নাম> (<English name>)** 🏷️ \[New Feature\] 📱 (Source: <Competitor>) 📸 <n>
  - [ ] **<sub-feature>** 🏷️ \[UI Update\]
    - [ ] <one concrete behaviour: what the user sees/does, exact labels in quotes, numbers>
```
- Tags exactly as the team uses them: `\[New Feature\]` (we don't have it), `\[Feature Update\]` (we have it, theirs does more), `\[UI Update\]` (same capability, better UI/flow). Escape the brackets.
- `⏱️ [mm:ss]` from the video-based rows is replaced by `📸 <n>` = number of screenshots attached in the comment on that line (omit if none).
- Unchecked `- [ ]` always — the team ticks what they adopt.
- Behaviour lines describe the competitor; our codebase status/evidence does NOT go in the body (it goes in the comment, below).

## 3. Screenshots (no video → screenshots as comments, same method as the bug-hunter skill)

Per top-level feature (and per sub-feature when it has its own screen), **one comment** on that to-do line:

```
📸 <what to look at in the picture, Bangla, 1 line>
<image source="file-upload://..." />
<image source="file-upload://..." />
🔍 আমাদের অ্যাপে: নেই — খুঁজেছি `streak`, `readingGoal` (lib/)   |   or: আছে আংশিক — `lib/.../file.dart:42`
```

Steps:
1. Pick 1–3 screenshots that show the feature best (max 3 per comment). **Mark every one with a red box** around the feature (same rule as the bug-hunter skill):
   - Take bounds from the UI XML captured with that PNG (same pixels): `python3 scripts/mark_screenshot.py NN.png marked/NN.png --box "[x1,y1][x2,y2]"` (repeat `--box` for several spots). If the XML lacks the element (drawer, custom list), measure pixels on the screenshot.
   - **Open the marked image and look at it** (Read the PNG): the box sits on the feature and doesn't hide it. Wrong place → fix and redo; if unsure, send it without a box. A wrong box is worse than none.
   - No box when the whole screen IS the feature (a full list page) — say so in the caption instead.
   - Make it light: `sips -Z 1280 -s format jpeg marked/NN.png --out marked/NN.jpg`; upload the JPG. Never mark or overwrite the original.
   - No pictures of system dialogs, share sheets, file pickers, or anything personal (notifications from other apps).
   - Caption says where to look: "লাল বাক্সে Streak Alerts"।
   - **Flows a still can't show** (drag & drop, a multi-step plan, an animation): record ≤15 s with `adb shell screenrecord --time-limit 15 /sdcard/f.mp4` while doing it, pull it, and convert to a GIF (`ffmpeg -i f.mp4 -vf "fps=8,scale=360:-1" f.gif`; without ffmpeg, use 2–3 marked stills in order: before → tap → after). Upload the GIF like an image, as one of the max-3 attachments.
2. **Upload all images first:** for each, `notion-create-file-upload` (`filename` = `<competitor-slug>-<NN_name>.png`) → `scripts/upload_notion.sh <upload_url> "<authorization header value>" <file> <filename>` → it prints the `<image …/>` markdown. The URL expires in minutes: upload right before commenting.
3. Then `notion-create-comment` with `page_id` = the row, `selection_with_ellipsis` = ~10 chars from the start…end of that line's bold title (if "multiple occurrences", use a unique part of its behaviour line; don't end the snippet on `\]`).
4. Comments can't be edited: check caption, images and 🔍 line belong to the same feature before sending. If an upload fails, keep the comment back and retry; if it still fails, comment text-only and say so in chat.
5. Fast path (tested 2026-12-09, 15 images / 9 comments): call `notion-create-file-upload` for all images in one parallel batch, then upload them in one bash loop with `upload_notion.sh`, then send all comments in one parallel batch. Verify with `notion-get-comments` (`image-attached-count` per discussion).
6. Many features → hand the comment work to one subagent (it only comments; the main agent writes the page body).

## 4. Finish
- Fetch the row with `include_discussions: true`: every feature line that has screenshots has exactly one comment.
- Tell the user in one line: row link, number of features, number of screenshots uploaded. Screens not uploaded stay in the local `screens/` folder.
