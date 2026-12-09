# IRD app registry

| App | Repo path | Package id | Structure |
|---|---|---|---|
| Quran Majeed | ~/Documents/GitHub/Quran-Majeed | com.ihadis.quran | `lib/presentation/<feature>/`, `lib/domain`, `lib/data` |
| Al Hadith | ~/Documents/GitHub/al-hadith-flutter | com.ihadis.ihadis | `lib/presentation/<feature>/`, `lib/domain`, `lib/data` |
| Dua | ~/Documents/GitHub/dua-flutter-v4 | com.ihadis.dua | `lib/features/<feature>/` |
| One Ummah | ~/Documents/GitHub/one_ummah | com.ihadis.one_ummah | `lib/features/<feature>/`, `lib/shared` |

Paths can differ per machine: if a path is missing, ask the user for the repo location.

## Where to look (all apps)
1. Feature list: `ls lib/presentation` or `ls lib/features`.
2. User-visible strings: `lib/l10n/app_en.arb` — grep keywords (e.g. "tafsir", "word", "repeat", "bookmark").
3. Routes / navigation: grep `GoRoute|routes|Navigator.push` under `lib/`.
4. Settings options: grep `settings` folder and the settings screen widgets.
5. Dependencies hinting at capabilities: `pubspec.yaml` (audio, download, share, widgets, notifications).

Grep for several synonyms before declaring something "not found", and list what you searched.
