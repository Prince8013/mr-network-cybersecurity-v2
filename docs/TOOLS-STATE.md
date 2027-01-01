# حالة أدوات المهندس — لقطة حالة

آخر تحديث: 2027-01-01 · الملف ده مرجع لأي وكيل يكمّل الشغل، عشان ما يعيدش اللي خلص.

## الأرقام

| البند | العدد | مصدر الرقم |
| --- | --- | --- |
| أدوات المهندس في `tools/ahmed/` | **80** | عدّ صفحات `tools/ahmed/*.html` (بدون `index.html`) |
| كود Mr Network على الموقع (39 في المعمل + 80 هنا) | **119** | `scripts/build-counts.py` |
| أدوات الدليل الشامل | **1674** | `directory.html` |
| أدوات مجانية بالكامل | **1447** | `scripts/build-counts.py` |
| إجمالي الأدوات في صفحة البحث | **1754** | `scripts/build-search.py` |
| دروس المسار التعليمي | **18** (تغطي 80 أداة) | `scripts/build-training.py` |

كل الأرقام اللي بتظهر على الصفحات بتتحسب وقت البناء من البيانات، مش مكتوبة بإيد.
شغّل `python3 scripts/build-counts.py` و`python3 scripts/build-search.py` و`python3 scripts/build-training.py`
قبل أي نشر.

## الأقسام

| القسم | العدد |
| --- | --- |
| تحليل | 23 |
| أدوات يومية | 23 |
| شبكات | 10 |
| تشفير وترميز | 8 |
| استخبارات مفتوحة | 6 |
| مولّدات | 6 |
| نصوص ومستندات | 4 |

## حالة التجريب

كل أداة ليها اختبار في `scripts/harness/specs.json` بيتنفّذ في Chrome حقيقي على مدخلات فعلية
(ملفات PDF وPNG وZIP وpcap حقيقية)، مش مجرد فتح الصفحة.

- **78 من 80** عدّوا في آخر جولة تجريب كاملة.
- الاتنين اللي ما عدّوش في الجولة دي (والاتنين عدّوا في جولة زمن حقيقي قبل كده، والكود ما اتغيرش):
  1. **`dkim-key-generator`** — بيولّد مفتاح RSA 2048 بـWebCrypto، وده استهلاك CPU حقيقي. الهارنس
     بيشغّل Chrome بـ`--virtual-time-budget` (وقت افتراضي بيتقدّم بسرعة) فبيقطع الأداة وهي لسه
     بتولّد. التشغيل الواقعي بينجح. للتأكد: `sh scripts/harness/run.sh dkim-key-generator` على جهاز عادي.
  2. **`ip-info`** — بيسأل `https://ipwho.is/` وده API خارجي. فشل في الجولة اللي كان النت فيها مقفول.
     أي أداة بتنده خدمة خارجية بتبيّن رسالة «مش متاح» صريحة بدل ما تعرض داتا وهمية.
- **مفيش أداة اتنشرت نص-شغالة، ومفيش أداة اتشالت.**

### أدوات محتاجة خدمة خارجية (الباقي كله بيشتغل أوفلاين جوه المتصفح)

| الأداة | الخدمة |
| --- | --- |
| `ip-info` | ipwho.is |
| `cve-lookup` | NVD REST API (حد 5 طلبات/30 ثانية — الأداة بتقول كده لو تجاوزت) |
| `osv-package` | api.osv.dev |
| `domain-availability` | rdap.org |
| `npm-check` | registry.npmjs.org |
| `github-osint` | api.github.com |

مفيش أي أداة بتطلب API key ولا حساب ولا دفع. مفيش أي أداة بترفع بيانات المستخدم لأي سيرفر —
المعالجة كلها في المتصفح، وده مكتوب في سياسة الخصوصية وفي كل صفحة أداة.

## المكتبات المضمّنة

| المكتبة | مكانها | الترخيص | مين بيستخدمها |
| --- | --- | --- | --- |
| pdf-lib 1.17.1 | `assets/vendor/pdf-lib.min.js` | MIT | `pdf-info`, `pdf-merge`, `pdf-split` |
| qrcode-generator | `assets/vendor/qrcode.js` | MIT | `qr-generator` |
| TweetNaCl (nacl-fast) | `assets/vendor/nacl-fast.min.js` | Public domain | صفحة `tools/wireguard-config.html` (من المعمل، مش من الـ80) |

النصوص الكاملة للتراخيص في `THIRD-PARTY-NOTICES.md`.

## من وين الصفحات بتتولّد

صفحات `tools/ahmed/` مش مكتوبة بإيد — بتتولّد من تعريفات بايثون في `toolsrc/`:

```
python3 toolsrc/build.py          # يبني 80 صفحة أداة + tools/ahmed/index.html + scripts/harness/specs.json
```

- `toolsrc/build.py` — القوالب (الهيدر، الـnav، الفوتر) وقايمة الأقسام.
- `toolsrc/tools_a.py` … `tools_h.py` — تعريف كل أداة: الاسم، الوصف العربي، الشرح، الحدود،
  جسم الصفحة، الجافاسكربت، واختبار الهارنس.
- بعد أي تعديل على أداة: `python3 toolsrc/build.py` ثم `sh scripts/harness/run.sh <slug>`.

## النشر

- GitHub Pages: https://prince8013.github.io/mr-network-cybersecurity-v2/
- Surge: https://mr-network-lab.surge.sh/

**لازم النسختين يتطابقوا.** بعد كل دفعة: commit → push → `sh scripts/deploy-surge.sh` (محتاج
`SURGE_LOGIN` و`SURGE_TOKEN` في البيئة) → اتأكد من الصفحات على الدومينين.

## اللي جاي (لو فيه دفعة تالتة)

مفيش حاجة ناقصة في الـ80. أي أداة جديدة لازم: تعريف في `toolsrc/tools_*.py` + اختبار هارنس
+ درس في `scripts/build-training.py` (السكربت بيرفض البناء لو أداة مش مغطاة) + إعادة تشغيل
سكربتات الأرقام + نشر على النسختين.
