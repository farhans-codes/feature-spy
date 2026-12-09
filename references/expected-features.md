# Expected-features list (written BEFORE opening the app)

Purpose: a checklist of what the competitor *claims* to have, so the run can prove it saw each one
or say why not. Write it to `<work_dir>/expected.md`. The pilot missed ~10 features the team had
found by hand; almost all of them were advertised somewhere.

## Sources, in this order
1. **Play Store listing** (web fetch `https://play.google.com/store/apps/details?id=<pkg>&hl=en`):
   the full description, "What's new", and the screenshot captions. Every bullet / sentence that
   names a capability becomes one line.
2. **The app's own pages**: official website, help/FAQ, tutorial playlist titles (YouTube channel
   linked from the app or listing). Skip if not found in 2 tries.
3. **`app_manifest.sh` output** (`<work_dir>/manifest.md`): activities, deep links, widgets,
   notification channels, shortcuts, permissions. Names like `PlannerDetailActivity`,
   channel "Streak Alerts", permission `RECORD_AUDIO` (voice search) each hint a feature.
4. **Earlier human-written row** for the same competitor in Notion's "Other app Idea" table, if one
   exists — read it only **after** exploration (step "Final cross-check" in SKILL.md), so it measures
   the run instead of steering it.

## Format
```
| # | Expected feature | Source | Seen? (screen / why not) |
|---|------------------|--------|---------------------------|
| 1 | Create your own reading plan | Play desc | |
| 2 | Streak alerts notification | channel "Streak Alerts" | |
```
- One line per capability, in the competitor's words (short).
- Fill "Seen?" during exploration with the capture name (`57_planner_create`) or a reason:
  `login`, `paywall`, `not found in UI after <where you looked>`, `needs time/date`.
- An empty "Seen?" at the end is a failed run: go back to the emulator for it.

## Generic must-check items (add to every list)
These are where the pilot lost features. Add each as its own line even if the listing doesn't
mention it:
- every drawer / "More" item opened, including the ones at the bottom (tutorials, help, other apps)
- every bottom tab's top-right / overflow (`⋮`) menu
- "Create / Add / New" buttons on any list screen (e.g. custom planner, new collection)
- the first item of every list opened (a plan, a topic, a badge, a collection)
- locked / disabled items tapped once (badge unlock rules, premium hints)
- search: results page, filters, number-like query (`2:255`), voice entry
- keyboard / input accessories (filter bar above keyboard)
- notification centre / inbox and "mark all as read"
- items that leave the app (another app, Play Store, YouTube): note the target, don't follow further
- sort / reorder / drag & drop in lists that hold user data (needs seeded data)
- quick links / shortcuts on home, and whether they are editable
