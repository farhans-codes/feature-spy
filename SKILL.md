---
name: feature-spy
description: Compares one IRD Flutter app (Quran Majeed, Al Hadith, Dua, One Ummah) against one or more competitor apps by running the competitor on an Android emulator and reading only the matching IRD codebase, then writes a Bangla report of NEW features and IMPROVEMENTS to existing features, each with how the competitor does it, what we have, the benefit, and evidence. Use when asked to analyze a competitor app, find features we are missing, compare our app with another app, or run a competitor/feature-gap analysis.
---

# Feature Spy

Goal: a precise list of what is worth taking from a competitor — skip anything we already do the same way.
All user-facing output (questions, progress lines, report) is in **Bangla**.

Scripts live in `scripts/` next to this file; call them by absolute path (`~/.claude/skills/feature-spy/scripts/...`).

## Inputs
1. **Our app** — one of the apps in `references/app-registry.md`.
2. **Competitor(s)** — a name or list. Process them one at a time; one report per competitor.

If either is missing or ambiguous, ask before doing anything.

## Hard rules
- Competitors come ONLY from the official Google Play Store on the emulator. Never download APKs from other sites.
- Google sign-in is the user's job (never type credentials). After the user is signed in and has asked you to install, you may tap **Install** for a **free** app. Never tap a price button, "Buy", or any in-app purchase.
- In the competitor app: no purchases, no account creation, no form submission. Decline non-essential consent popups. Grant runtime permissions (location, notifications) only if a feature can't be seen otherwise, and say so in the report.
- Always target the emulator (`ANDROID_SERIAL=emulator-XXXX`); a phone may also be connected. Never act on a physical device unless the user says so.
- Our codebase is **read-only**. Read only the repo of the selected app — not other IRD repos.
- Never present a guess as fact. Anything not directly seen (paywalled, login-gated, couldn't reach) or not confirmed in code goes to the "অনিশ্চিত" section.

## Workflow

### Phase 0 — Resolve inputs
- Look up our app's repo path in `references/app-registry.md`; confirm it exists; record `git rev-parse --abbrev-ref HEAD` and short SHA.
- Resolve the competitor's exact Play Store package id: look at the publisher's Play Store developer page (web fetch) and match the title AND publisher the user gave. If several candidates remain, ask.
- Work folder: `<cwd>/competitor-reports/<our-app>-vs-<competitor-slug>-<YYYY-MM-DD>/screens/`. If cwd is not a real project/doc folder, tell the user where it is.
- In the same first message, ask once whether the result should go to Notion's "Other app Idea" table (`references/notion-format.md`) or another link the user gives. Don't wait for the answer to start; just don't write to Notion until it's a yes.

### Phase 1 — Emulator & install
1. `SERIAL=$(scripts/start_emulator.sh)` — reuses a running emulator, else starts a Play Store AVD (creates `Scout_Pixel7_PlayStore` with 4 GB RAM if none exists), waits for boot. Then `export ANDROID_SERIAL=$SERIAL`.
2. `scripts/check_emulator.sh <pkg>`:
   - `INSTALLED <version>` → continue; record the version.
   - `NOT_INSTALLED` → `adb shell am start -a android.intent.action.VIEW -d "market://details?id=<pkg>"`, capture the screen:
     - "Sign in" visible → ask the user to sign in on the emulator, wait for their reply.
     - Install button visible and the app is free → tap it (`scripts/tap_text.sh <xml> '^Install$'`), poll `pm list packages <pkg>` until present.
   - Play Store stuck on a loading animation for >1 min usually means "not signed in" — say so.

### Phase 1.5 — What should be there (before tapping anything)
1. `scripts/app_manifest.sh <pkg> <work_dir>/manifest.md` — activities, deep links, notification channels, widgets, shortcuts, permissions.
2. Write `<work_dir>/expected.md` per `references/expected-features.md`: Play Store description + "What's new" + screenshot captions, the app's own help/tutorial titles, manifest hints, and the generic must-check items. Do **not** read an existing Notion row for this competitor yet.

### Phase 2 — Explore the competitor (+ our code in parallel)
- **At the same time**, launch an Explore subagent (background) on our repo with the area list from `references/exploration-guide.md` → "Coverage checklist". Ask for a table per area: feature | Y/Partial/N | details | file:line, plus the grep terms that found nothing.
- Launch the competitor via its resolved activity (see exploration guide), clear onboarding/coach marks.
- Main loop: `scripts/visit.sh <screens_dir> <NN_name> <regex|-back|-scroll|-none|-tap X,Y|-long X,Y>` — taps by visible text, captures PNG + XML, prints the screen's texts in one line, and logs the step to `actions.log`. When the XML misses items (drawers, custom lists), Read the PNG and use `-tap X,Y` (never raw `input tap`, so the coverage map sees it).
- Work through every item of the coverage checklist **and** `expected.md`; for each feature note concrete behaviour, not just its name. Follow the interaction checklist, depth rule, seed-data and time/event steps in the exploration guide.
- **Coverage map:** every ~15 captures run `python3 scripts/crawl_map.py <screens_dir>`; open what it lists or excuse it in `skip.txt` with a reason. A list screen is not covered until its first item and its Create/Add button were opened.
- Keep `<work_dir>/inventory.md`: `| # | Feature | Where (tap path) | How it behaves | Screens | Seen fully? |`
- Screenshots replace the video the team used to record: for every feature, make sure at least one capture clearly shows it (the moment it appears: the sheet, the setting, the result). List the best 1–3 per feature in the `Screens` column; these are what get uploaded to Notion.
- **Second pass:** before Phase 3, retry once every item still "not seen fully" (search results, advanced settings, deep menus) and every empty "Seen?" in `expected.md`. Only what still fails goes to অনিশ্চিত, with its reason.
- **Gate:** don't start Phase 3 until the coverage map says "N of N opened or excused" and every `expected.md` line has a capture or a reason.

### Phase 3 — Compare with our codebase
Use the subagent's inventory, then personally re-grep every claim you will put in the report as NEW or IMPROVEMENT. Before writing "we don't have it":
- at least 3 synonyms (e.g. streak / consecutive / daily goal), case-insensitive, in `lib/`;
- every `lib/l10n/app_*.arb` (English **and** Bangla strings — a Bangla label can hide an English-named feature);
- routes / navigation table, drawer and settings item lists, feature folders, models;
- record the exact terms searched next to the claim.
Also compare features both apps have: "we have it" ≠ "same". Placement (where it lives), number of steps, options and defaults are improvements too (e.g. Quick Links on home vs. hidden in a menu).
- Optional, when the user agrees: install **our** app from the Play Store on the same emulator and capture the matching screen, so UI/flow claims are seen, not guessed.
Classify:
- **SAME** — equivalent behaviour → appendix only (names).
- **IMPROVEMENT** — we have it, but weaker / fewer options / worse flow.
- **NEW** — we don't have it.
- **UNCERTAIN** — couldn't confirm either side.

Evidence for every claim: our side `path/file.dart:line` (or "searched: X, Y — not found"); their side a screenshot file. UX judgments about our app need our app running; from code alone mark them UNCERTAIN or say "needs side-by-side check".

### Phase 3.5 — Final cross-check (independent eyes)
Launch one subagent (not anchored on your conclusions) with: `expected.md`, `manifest.md`, `coverage.json`, `inventory.md`, the draft NEW/IMPROVEMENT list, and our repo path. Ask it to:
1. list every expected / manifest item with no matching inventory line;
2. for each NEW claim, search our repo again with its own terms and report any that actually exist;
3. if an earlier human-written Notion row exists for this competitor, list every feature in it that the inventory lacks (this is the recall check — read it only now).
Go back to the emulator for each gap it finds. What still can't be seen goes to অনিশ্চিত. Record the recall numbers (found by us / in the human row) for `learning/misses.md`.

### Phase 4 — Report & hand-off
- Write `<work_dir>/report.md` exactly per `references/report-template.md` (local, for developers: includes our-code evidence). Rank by Impact then Effort. Short items.
- **Notion (team output)** — follow `references/notion-format.md`: one row per competitor in the "Other app Idea" table, nested to-do lines with 🏷️ `New Feature` / `Feature Update` / `UI Update` tags, and **screenshots instead of video** — uploaded and attached as one comment per feature line, with a 🔍 line saying what our app has. Ask for the go-ahead once at the start of the run (Phase 0), not per feature. Never write SAME items; never edit or delete other rows.
- Tell the user: report path, Notion row link, counts (new / improvement / uncertain, screenshots uploaded), coverage ("N of M items opened, K expected features seen"), the top 3, and what stayed uncertain.
- **Learn:** append to `learning/misses.md` (in this skill folder) what the cross-check found missing and why, and turn any new cause into a rule in the exploration guide.

## Multiple competitors
Repeat Phases 1–4 per competitor (the code inventory from Phase 2 can be reused). With 2+ competitors also write `summary.md`: features found in several competitors first (stronger signal).

## Done when
- report.md exists with every NEW/IMPROVEMENT item carrying both evidences,
- the coverage checklist is fully marked (visited / not present / uncertain),
- `crawl_map.py` reports every item opened or excused, and every `expected.md` line has a capture or a reason,
- the Phase 3.5 cross-check ran and its gaps were revisited,
- if Notion was approved: the row exists in the team's format and every feature line with screenshots has its one comment,
- the user got the summary in Bangla.
