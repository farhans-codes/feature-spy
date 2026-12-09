# Report template (write in Bangla)

```markdown
# <আমাদের অ্যাপ> বনাম <কম্পিটিটর> — ফিচার বিশ্লেষণ
তারিখ: YYYY-MM-DD · কম্পিটিটর ভার্সন: x.y.z (package: ...) · আমাদের repo: <branch>@<short sha>

## সারসংক্ষেপ
- নতুন ফিচার: N টি · ইমপ্রুভমেন্ট: M টি · অনিশ্চিত: K টি
- সবচেয়ে গুরুত্বপূর্ণ ৩টি: ১) ... ২) ... ৩) ...

## নতুন ফিচার
### ১. <ফিচারের নাম> — Impact: High · Effort: M
- **কম্পিটিটরে কীভাবে কাজ করে:** ...
- **আমাদের অ্যাপে:** নেই (খুঁজেছি: `lib/presentation/...`, arb key "..." — পাওয়া যায়নি)
- **নিলে লাভ:** ...
- **প্রমাণ:** screens/05_word_by_word.png

## বিদ্যমান ফিচারের ইমপ্রুভমেন্ট
### ১. <ফিচারের নাম> — Impact: Med · Effort: S
- **কম্পিটিটরে কীভাবে কাজ করে:** ...
- **আমাদের অ্যাপে এখন যা আছে:** ... (`lib/.../file.dart:42`)
- **কী উন্নত করা যায় ও লাভ:** ...
- **প্রমাণ:** screens/...

## অনিশ্চিত / যাচাই করা যায়নি
- <ফিচার> — কারণ: paywall / login দরকার / কোডে নিশ্চিত হওয়া যায়নি / আমাদের অ্যাপ চালিয়ে দেখা দরকার

## পরিশিষ্ট: একই রকম আছে (বাদ দেওয়া হয়েছে)
- <ফিচার>, <ফিচার>, ...
```

Notion tag mapping: NEW → `New Feature`; IMPROVEMENT → `Feature Update` (more capability) or `UI Update` (same capability, better UI/flow).

Impact = user value × how often used. Effort = rough guess from our codebase structure (S < 2 days, M ≈ a week, L > a week); say it's an estimate.
