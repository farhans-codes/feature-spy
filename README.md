# feature-spy

Claude Code skill: compares one of our IRD Flutter apps (Quran Majeed, Al Hadith, Dua, One Ummah) with a competitor app.
It runs the competitor on an Android emulator (Play Store), reads only our matching codebase, and reports **new features** and **improvements** in Bangla — locally (`report.md`, with code evidence) and in Notion's "Other app Idea" table, with red-box-marked screenshots as comments instead of video.

## Install
```bash
git clone <this repo> ~/.claude/skills/feature-spy
```
Needs: Android SDK (emulator + a Google Play system image), `adb`, Python 3 (+ `sips` on macOS), the Notion connector for team output.

## Use
Ask Claude: "Quran Majeed-এর সঙ্গে <competitor> তুলনা করো" (or `/feature-spy`).

## Layout
- `SKILL.md` — workflow and rules
- `references/` — app registry, exploration guide, report template, Notion format
- `scripts/` — emulator start/check, capture, tap/visit, screenshot marking, Notion upload
