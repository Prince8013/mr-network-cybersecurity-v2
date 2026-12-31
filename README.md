<div align="center">

# Mr Network Cybersecurity

**معمل أدوات أمن سيبراني و OSINT بواجهة عربية: 58 أداة كلها بتشتغل جوه المتصفح، ودليل عربي شامل بـ1674 أداة — من غير سيرفر ومن غير تسجيل.**

## ▶ اللينك الشغال: [mr-network-lab.surge.sh](https://mr-network-lab.surge.sh/)

`58 أداة في المعمل` · `1674 أداة في الدليل` · `39 أداة Mr Network` · `بدون سيرفر` · `بدون تسجيل` · `بدون مفتاح API`

</div>


---

## الدليل العربي الشامل — 1674 أداة ([directory.html](directory.html))

صفحة واحدة فيها كل أدوات الأمن وOSINT اللي المشروع بيشتغل بيها، مقسّمة **38 قسمًا**:

- **وصف عربي مكتوب للمشروع** لكل أداة: بتعمل إيه فعلاً، ولمين تنفع — مش ترجمة لوصف المصدر.
- **حالة كل أداة:** مجاني / مجاني جزئيًا / مدفوع، وبدون حساب / بحساب.
- **بحث فوري** بالاسم أو الكلمة أو القسم، وفلترة: مجاني، مدفوع، بدون حساب، أدوات المهندس.
- **39 أداة من ابتكار المهندس أحمد حمدي** مدمجة في أقسامها الصح (DNS، الدومينات، الشهادات، البريد، الويب، بيانات الدخول، سطح الهجوم، استخبارات التهديدات، الصور، متنوعة) وكل واحدة بتفتح الأداة الشغالة نفسها على الموقع.
- **الأقسام الحساسة** (الأشخاص، أرقام التليفونات، بيانات الدخول، التسريبات، كاميرات المراقبة) موجودة كاملة، وفوقها تحذير: الاستخدام على أصولك أو أصول عميل طلب منك الفحص كتابةً فقط.

الأرقام على الصفحة محسوبة من البيانات نفسها، وهي تصنيفات متقاطعة مش مجموع: 1674 أداة · 39 من ابتكار المهندس · 441 مجانية بالكامل · 40 مدفوعة · 245 محتاجة حساب (نفس الأداة ممكن تكون مجانية ومحتاجة حساب).

المصدر الأصلي لقائمة الأدوات (قائمة مجمّعة برخصة MIT) مذكور في [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) جوه الريبو، ومش ظاهر على الصفحة.

---

## لقطات من الموقع

كل الصور دي مأخوذة من الموقع اللايف نفسه على [mr-network-lab.surge.sh](https://mr-network-lab.surge.sh/)، مش من نسخة محلية.

| الصفحة الرئيسية | معمل الأدوات (58 أداة) |
|---|---|
| ![الصفحة الرئيسية](docs/screenshots/01-home-v2.jpg) | ![معمل الأدوات](docs/screenshots/02-tools.jpg) |
| الدخول للموقع: الأدوات والمعمل وقسم أنظمة التشغيل | شبكة خفيفة: اسم الأداة وسطر واحد، وزرار «التفاصيل» بيفتح الشرح في مكانه، والبحث بيغطي الاسم والوصف والشرح |
| **صفحة تصنيف (الويب)** | **المعمل المباشر (لينكس في المتصفح)** |
| ![صفحة تصنيف](docs/screenshots/03-category-web.jpg) | ![المعمل المباشر](docs/screenshots/10-lab.jpg) |
| كل تصنيف ليه صفحته، بنفس الشبكة والبحث | Alpine Linux شغال جوه المتصفح، والصفحة بتعرض زمن الإقلاع الفعلي |

### من الأدوات الجديدة

| فاحص عنوان .onion | فحص عمر وثقة النطاق |
|---|---|
| ![فاحص عنوان onion](docs/screenshots/04-tool-onion.jpg) | ![عمر وثقة النطاق](docs/screenshots/05-tool-domain-age.jpg) |
| عنوان DuckDuckGo الحقيقي: سليم ١٠٠ وchecksum مطابق | anthropic.com: عمره ٢٥ سنة، مسجّل MarkMonitor، حكم «مطمئن ٩٢» |

| النطاقات الفرعية من الشهادات | أرشيف الصفحة |
|---|---|
| ![النطاقات الفرعية من الشهادات](docs/screenshots/06-tool-crt-subdomains.jpg) | ![أرشيف الصفحة](docs/screenshots/07-tool-wayback.jpg) |
| example.com: ٧ أسماء من ٨٥ سجل شهادة و٢٠ جهة إصدار | example.com: أول نسخة 2002، آخر نسخة 2026، تغطية ٩ من ٩ سنين |

| منظّف بيانات الصور | فاحص كلمة مرور مسربة |
|---|---|
| ![منظّف بيانات الصور](docs/screenshots/08-tool-exif.jpg) | ![فاحص كلمة مرور مسربة](docs/screenshots/09-tool-leaked-password.jpg) |
| صورة حقيقية: NIKON COOLPIX P6000 وإحداثيات GPS، ونسخة نضيفة اتشال منها ١٤.٩ ك.ب | k-anonymity: ٥ حروف بس بتطلع، والباقي بيتقارن في المتصفح |

### على الموبايل

| معمل الأدوات على 390×844 |
|---|
| ![معمل الأدوات على الموبايل](docs/screenshots/11-mobile-tools.jpg) |
| نفس الشبكة والبحث والشرح، من غير تمرير أفقي |

---

## إيه المشروع

موقع واحد بيجمع شغل أمن سيبراني حقيقي، وكل حاجة فيه بتتنفّذ في المتصفح:

- **معمل أدوات فيه 58 أداة** مقسّمة على ٦ تصنيفات، منها **39 أداة مكتوبة من الصفر** بكود المشروع نفسه وترخيصه واسم صاحبه عليها.
- **معمل تدريب مباشر** فيه لينكس حقيقي بيقلع جوه المتصفح، بمسارين: الفريق الأحمر والفريق الأزرق، و١٢ درس عملي.
- **قسم أنظمة التشغيل**: ٦٧ أداة مفتوحة المصدر موزّعة على ٨ أنظمة (ويندوز، لينكس، ماك، أندرويد، iOS، راوترات، أنظمة مدمجة، سيرفرات).
- **أدوات حوكمة**: مولّد سياسة أمن معلومات، تقييم جاهزية بـ٢٠ سؤال، فحص جاهزية ISO 27001، حاسبة مصفوفة مخاطر، مولّد سياسة خصوصية.

مفيش سيرفر خلف الموقع، ومفيش قاعدة بيانات، ومفيش تسجيل دخول، ومفيش أي تتبّع. اللي بيدخل الموقع بيشتغل على جهازه.

---

## الأدوات — 58 أداة في ٦ تصنيفات

### DNS والنطاقات (8 أداة)

فحص السجلات، DNSSEC، الانتشار، عمر النطاق، والنطاقات الفرعية من الشهادات.

| الأداة | بتعمل إيه | الشارة |
|---|---|---|
| [مستعرض سجلات DNS](https://mr-network-lab.surge.sh/tools/mr-network/dns-browser.html) | كل أنواع السجلات (A/AAAA/MX/TXT/NS/CAA/SOA) باستعلام مباشر عبر DNS-over-HTTPS. | **Mr&nbsp;Network** |
| [فحص DNSSEC](https://mr-network-lab.surge.sh/tools/mr-network/dnssec-audit.html) | هل النطاق موقّع فعلًا؟ DS وDNSKEY وAD flag من المُحلِّل. | **Mr&nbsp;Network** |
| [فحص انتشار DNS](https://mr-network-lab.surge.sh/tools/mr-network/dns-propagation.html) | نفس السجل من Cloudflare وGoogle مع مقارنة القيم والـ TTL. | **Mr&nbsp;Network** |
| [صائد النطاقات المشابهة](https://mr-network-lab.surge.sh/tools/mr-network/typosquat-hunter.html) | يولّد بدائل نطاقك ويفحصها ليكشف المسجّل منها. | **Mr&nbsp;Network** |
| [كشف الاستيلاء على النطاقات الفرعية](https://mr-network-lab.surge.sh/tools/mr-network/subdomain-takeover.html) | أسماء فرعية شائعة وCNAME على خدمات استضافة قابلة للاستيلاء. | **Mr&nbsp;Network** |
| [افحص دومينك دلوقتي](https://mr-network-lab.surge.sh/domain-check.html) | فحص شامل لـ A وMX وSPF وDMARC وDKIM وCAA بدرجة من 100. | مفتوح |
| [فحص عمر وثقة النطاق](https://mr-network-lab.surge.sh/tools/mr-network/domain-age.html) | تاريخ التسجيل والانتهاء والمسجّل من RDAP مع حكم: خطر عالي ولا حذر ولا مطمئن. | **Mr&nbsp;Network** |
| [كاشف النطاقات الفرعية من الشهادات](https://mr-network-lab.surge.sh/tools/mr-network/crt-subdomains.html) | كل اسم ظهر في شهادات TLS لنطاقك عبر crt.sh — بحد أقصى ٢٠٠ اسم. | **Mr&nbsp;Network** |

### البريد الإلكتروني (9 أداة)

SPF وDMARC وDKIM وتحليل الرسائل وجاهزية بريد نطاقك.

| الأداة | بتعمل إيه | الشارة |
|---|---|---|
| [فحص SPF](https://mr-network-lab.surge.sh/tools/mr-network/spf-audit.html) | يفك السجل ويتبع include ويعدّ الاستعلامات مقابل حد الـ10. | **Mr&nbsp;Network** |
| [فحص DMARC](https://mr-network-lab.surge.sh/tools/mr-network/dmarc-audit.html) | كل وسوم السياسة مع درجة وحرف وتفسير كل ملاحظة. | **Mr&nbsp;Network** |
| [فحص مفتاح DKIM](https://mr-network-lab.surge.sh/tools/mr-network/dkim-audit.html) | يقرا المفتاح ويحسب حجمه الحقيقي ويكشف المفتاح الملغي. | **Mr&nbsp;Network** |
| [تحليل إيميل مشبوه](https://mr-network-lab.surge.sh/tools/mr-network/email-auth.html) | SPF وDKIM وDMARC ومقارنة From وReturn-Path وReply-To. | **Mr&nbsp;Network** |
| [محلل مسار الإيميل](https://mr-network-lab.surge.sh/tools/mr-network/email-headers-deep.html) | قفزات التسليم بالوقت وتأخير كل قفزة وزمن العبور الكلي. | **Mr&nbsp;Network** |
| [تسطيح سجل SPF](https://mr-network-lab.surge.sh/tools/mr-network/spf-flattener.html) | يجمع الـ include في سجل واحد مسطّح بدل مشكلة «too many lookups». | **Mr&nbsp;Network** |
| [لوحة جاهزية البريد](https://mr-network-lab.surge.sh/tools/mr-network/mail-posture.html) | درجة من 100 لـ MX وSPF وDMARC وDKIM مع أولويات الإصلاح. | **Mr&nbsp;Network** |
| [محلّل هيدرز الإيميل](https://mr-network-lab.surge.sh/tools/email-headers.html) | تحليل هيدرات الرسالة ورحلة التسليم بالعربي. | مفتوح |
| [مولّد سجلات SPF وDMARC وDKIM](https://mr-network-lab.surge.sh/tools/email-dns-records.html) | سجلات جاهزة للنسخ من إعدادات بسيطة. | مفتوح |

### الويب (11 أداة)

هيدرات وسياسات وكوكيز وتحويلات وكشف تقنيات وأرشيف، على أي موقع.

| الأداة | بتعمل إيه | الشارة |
|---|---|---|
| [تدقيق هيدرات الأمان](https://mr-network-lab.surge.sh/tools/mr-network/headers-audit.html) | 9 هيدرات أمان بدرجة من 100 وسبب كل واحد. | **Mr&nbsp;Network** |
| [تحليل سياسة CSP](https://mr-network-lab.surge.sh/tools/mr-network/csp-audit.html) | يفك التوجيهات ويقيّم unsafe-inline والناقص بالخطورة. | **Mr&nbsp;Network** |
| [مولّد سياسة CSP](https://mr-network-lab.surge.sh/tools/mr-network/csp-builder.html) | سياسة جاهزة بالشكل الصح مع تقييم فوري وتحذيرات. | **Mr&nbsp;Network** |
| [تدقيق الكوكيز](https://mr-network-lab.surge.sh/tools/mr-network/cookie-audit.html) | Secure وHttpOnly وSameSite وقواعد __Host- لكل كوكي. | **Mr&nbsp;Network** |
| [تدقيق CORS](https://mr-network-lab.surge.sh/tools/mr-network/cors-audit.html) | اختبار مباشر من المتصفح + تحليل هيدرات الوصول. | **Mr&nbsp;Network** |
| [تحليل سلسلة التحويل](https://mr-network-lab.surge.sh/tools/mr-network/redirect-chain.html) | الخطوات بأكوادها ويكشف الهبوط لـ HTTP والحلقات. | **Mr&nbsp;Network** |
| [كشف التقنيات](https://mr-network-lab.surge.sh/tools/mr-network/tech-detect.html) | السيرفر وCMS والأطر من الهيدرات وكود الصفحة. | **Mr&nbsp;Network** |
| [كاشف الروابط المشبوهة](https://mr-network-lab.surge.sh/tools/link-checker.html) | علامات التصيّد: punycode وhomoglyph وخدع النطاق. | مفتوح |
| [كاشف أسرار مسربة](https://mr-network-lab.surge.sh/tools/secrets-scanner.html) | مفاتيح وتوكنات وأرقام بطاقات مخبّاة في نص. | مفتوح |
| [فاحص عنوان .onion](https://mr-network-lab.surge.sh/tools/mr-network/onion-checker.html) | يتحقق من الطول والحروف وبايت النسخة وchecksum بـSHA3-256 — أوفلاين بالكامل. | **Mr&nbsp;Network** |
| [أرشيف الصفحة](https://mr-network-lab.surge.sh/tools/mr-network/wayback-archive.html) | أول وآخر نسخة من أرشيف الإنترنت وسنين التغطية — والنتيجة جوه الصفحة. | **Mr&nbsp;Network** |

### التشفير والهوية (16 أداة)

شهادات، JWT، هاشات، كلمات مرور مسربة، ومصادقة ثنائية.

| الأداة | بتعمل إيه | الشارة |
|---|---|---|
| [فاحص شهادة TLS](https://mr-network-lab.surge.sh/tools/mr-network/cert-inspector.html) | فك X.509 كامل: الأسماء والصلاحية والمفتاح والبصمات. | **Mr&nbsp;Network** |
| [مقارنة شهادتين](https://mr-network-lab.surge.sh/tools/mr-network/cert-compare.html) | نفس الشهادة؟ تجديد؟ وأي اسم اتشال أو اتضاف. | **Mr&nbsp;Network** |
| [فاحص وموثّق JWT](https://mr-network-lab.surge.sh/tools/mr-network/jwt-verify.html) | شرح الادعاءات وفحص الصلاحية وتحقق HMAC فعلي. | **Mr&nbsp;Network** |
| [حاسبة ومُعرّف الهاشات](https://mr-network-lab.surge.sh/tools/mr-network/hash-toolkit.html) | MD5 وSHA-1/256/384/512 وHMAC وتعرّف نوع أي بصمة. | **Mr&nbsp;Network** |
| [مقارن بصمات الملفات](https://mr-network-lab.surge.sh/tools/mr-network/sha-compare.html) | تحقق من ملف أو نص مقابل بصمة منشورة بأي خوارزمية. | **Mr&nbsp;Network** |
| [تحليل قوة كلمة المرور](https://mr-network-lab.surge.sh/tools/mr-network/password-analyzer.html) | إنتروبيا حقيقية وكشف أنماط وزمن كسر على 5 سرعات. | **Mr&nbsp;Network** |
| [مولّد عبارات المرور](https://mr-network-lab.surge.sh/tools/mr-network/passphrase-generator.html) | عبارة من كلمات بعشوائية تشفيرية مع إنتروبيا محسوبة. | **Mr&nbsp;Network** |
| [مولّد أكواد TOTP](https://mr-network-lab.surge.sh/tools/mr-network/totp-tool.html) | كود المصادقة الثنائية من مواصفة RFC 6238. | **Mr&nbsp;Network** |
| [مولّد كلمات مرور](https://mr-network-lab.surge.sh/tools/password-generator.html) | كلمة عشوائية مع قياس القوة وزمن الكسر. | مفتوح |
| [تشفير نص AES-256-GCM](https://mr-network-lab.surge.sh/tools/aes-encrypt.html) | تشفير وفك تشفير بكلمة سر عبر WebCrypto. | مفتوح |
| [فك JWT وفحص الانتهاء](https://mr-network-lab.surge.sh/tools/jwt-inspector.html) | فك التوكن وفحص تاريخ الانتهاء والصلاحيات. | مفتوح |
| [هاش SHA-256 / SHA-512](https://mr-network-lab.surge.sh/tools/hashing.html) | حساب ومقارنة بصمات SHA-256 وSHA-512. | مفتوح |
| [Base64 وURL وHex](https://mr-network-lab.surge.sh/tools/encoding.html) | تحويل سريع بين الترميزات الشائعة. | مفتوح |
| [فك الترميزات المتسلسل](https://mr-network-lab.surge.sh/tools/mr-network/encoding-lab.html) | يكتشف الترميز ويفك طبقة ورا طبقة لحد النص المقروء. | **Mr&nbsp;Network** |
| [مولّد إعداد WireGuard](https://mr-network-lab.surge.sh/tools/wireguard-config.html) | مفاتيح حقيقية وإعداد كامل وكود QR محلي. | مفتوح |
| [فاحص كلمة مرور مسربة](https://mr-network-lab.surge.sh/tools/mr-network/leaked-password.html) | هل الكلمة ظهرت في تسريبات؟ ٥ حروف من SHA-1 بس بتطلع والباقي يتقارن محليًا. | **Mr&nbsp;Network** |

### الشبكات (5 أداة)

تقسيم العناوين IPv4 وIPv6 وقواعد الجدار الناري.

| الأداة | بتعمل إيه | الشارة |
|---|---|---|
| [حاسبة IPv6](https://mr-network-lab.surge.sh/tools/mr-network/ipv6-toolkit.html) | الصيغة الكاملة والنوع والشبكة وDNS العكسي. | **Mr&nbsp;Network** |
| [مخطّط الشبكات الفرعية VLSM](https://mr-network-lab.surge.sh/tools/mr-network/vlsm-planner.html) | تقسيم صحيح للشبكة حسب احتياجاتك بالضبط. | **Mr&nbsp;Network** |
| [فاحص حدود المعدل](https://mr-network-lab.surge.sh/tools/mr-network/ratelimit-inspector.html) | RateLimit-* وRetry-After ونسبة استهلاك الحصة. | **Mr&nbsp;Network** |
| [حاسبة الشبكات الفرعية CIDR](https://mr-network-lab.surge.sh/tools/cidr-calculator.html) | نطاق IPv4 والبث والقناع وعدد الهوستات. | مفتوح |
| [مولّد قواعد جدار الحماية](https://mr-network-lab.surge.sh/tools/firewall-rules.html) | قواعد ufw وiptables حسب الخدمات المفتوحة. | مفتوح |

### الحوكمة والتحقيقات (9 أداة)

مخاطر وسياسات وجاهزية معايير ومؤشرات اختراق وتمويه وميتاداتا.

| الأداة | بتعمل إيه | الشارة |
|---|---|---|
| [مستخرج مؤشرات الاختراق](https://mr-network-lab.surge.sh/tools/mr-network/ioc-extractor.html) | IP وURL وهاش وCVE من أي لوج مع تصدير CSV. | **Mr&nbsp;Network** |
| [حاسبة مصفوفة المخاطر 5×5](https://mr-network-lab.surge.sh/tools/risk-matrix.html) | تقييم مخاطر مع تقرير قابل للتنزيل. | مفتوح |
| [حاسبة CVSS 3.1](https://mr-network-lab.surge.sh/tools/cvss-calculator.html) | درجة الخطورة بالمعادلة الرسمية. | مفتوح |
| [مولّد سياسة خصوصية GDPR](https://mr-network-lab.surge.sh/tools/privacy-policy.html) | سياسة خصوصية عربية قابلة للتعديل. | مفتوح |
| [فحص جاهزية ISO 27001](https://mr-network-lab.surge.sh/tools/iso27001-readiness.html) | استبيان جاهزية مع نسبة وتقرير PDF. | مفتوح |
| [مولّد سياسة أمن المعلومات](https://mr-network-lab.surge.sh/policy.html) | سياسة عربية كاملة قابلة للتعديل وPDF. | مفتوح |
| [تقييم جاهزية شركتك](https://mr-network-lab.surge.sh/self-assessment.html) | 20 سؤال في 5 محاور مع درجة وتوصيات. | مفتوح |
| [أداة تمويه المؤشرات](https://mr-network-lab.surge.sh/tools/mr-network/indicator-defang.html) | تحويل اللينكات والآيبيات لـhxxp و[.] و[:] وترجيعها — أوفلاين وبنسخ بزرار. | **Mr&nbsp;Network** |
| [منظّف بيانات الصور](https://mr-network-lab.surge.sh/tools/mr-network/exif-cleaner.html) | يقرا الـEXIF: مكان GPS والموبايل والتاريخ واسم المستخدم — وينزّل نسخة نضيفة. | **Mr&nbsp;Network** |

---

## المعمل المباشر — تدريب أحمر وأزرق

![المعمل المباشر](docs/screenshots/10-lab.jpg)

نظام لينكس حقيقي بيقلع جوه المتصفح بـ[v86](https://github.com/copy/v86) مفتوح المصدر (رخصة BSD-2)، من غير سيرفر ومن غير حساب:

- **البيئة**: Alpine Linux 6.6 (i686) + busybox + curl 8.21، صورة بحجم ~١٦ ميجا بتتحمّل عند الضغط على «ابدأ» بس.
- **الإقلاع**: بياخد من ١١ لـ٢٠ ثانية حسب سرعة النت، والصفحة بتحسب وبتعرض زمن الإقلاع الفعلي بعد كل تشغيل (آخر قياس: ١١.٧ ثانية).
- **١٢ درس** (٦ للفريق الأحمر و٦ للفريق الأزرق) على أهداف محلية ضعيفة عمدًا على `127.0.0.1`: بوابة قديمة على 8080 فيها تسريب `.env` وصفحة إدارة مفتوحة، وخدمة إدارية على 9001.
- **كل درس** فيه الأداة وحدودها القانونية، التثبيت، الأمر بالحرف مع شرح كل جزء، قراءة الناتج، التمرين، والمخرج المتوقع، وأخطاء شائعة.
- **تتبّع تقدم محلي** في المتصفح (localStorage): الدروس المكتملة، نسبة كل مسار، و«كمّل من حيث وقفت».
- الجهاز اللي جوه المتصفح مالهاش كارت شبكة موصول بالإنترنت: كل التمارين على الأهداف المحلية جوه الجهاز نفسه، ومفيش أي حاجة بتتوجه لموقع حقيقي.

---

## إزاي بيشتغل من غير سيرفر

كل أداة بتشتغل في المتصفح. الحساب، والتحليل، وتوليد المخرجات، والملفات اللي بتتنزّل، كلها على جهاز الزائر. مفيش أي بيانات بتتخزن عندنا، ومفيش كوكيز تحليل، ومفيش تتبّع.

فيه أدوات بتستخدم خدمات عامة مجانية عشان تجيب بيانات مش موجودة في المتصفح. دي كلها قراءة فقط، بدون مفتاح، وبيتبعت لها اللي إنت كتبته بنفسك بس:

| الخدمة | بتستخدمها إيه | الحدود الحقيقية |
|---|---|---|
| DNS-over-HTTPS (Cloudflare ثم Google) | كل أدوات DNS وSPF وDMARC وDKIM والانتشار | استعلامات عامة بس؛ النتيجة زي أي مُحلِّل تاني، وممكن تختلف عن مُحلِّل المُستقبِل |
| RDAP (rdap.org) | عمر النطاق والمسجّل وتاريخ الانتهاء | **النطاقات المصرية (.eg و.com.eg) مش مدعومة** — السجل المصري مابيوفّرش خدمة RDAP، والأداة بتقول ده صريح مش رسالة خطأ. وبعض الامتدادات مالهاش سجل RDAP أصلًا |
| Pwned Passwords (Have I Been Pwned) | فحص كلمة المرور في التسريبات | بيتبعت **٥ حروف بس** من SHA-1 والباقي بيتقارن محليًا؛ الخدمة مجانية وبتحدّ الطلبات، فالأداة بتسمح بطلب واحد كل دقيقة |
| crt.sh | النطاقات الفرعية من سجلات الشهادات | مجانية ومش مضمونة تحت الضغط: بترجع أحيانًا 502 أو صفحة خطأ من غير هيدرز CORS. الأداة بتعيد المحاولة ٣ مرات، وبتوقف عند ٣٠ ثانية للمحاولة، وبتعرض ٢٠٠ اسم كحد أقصى مع إمكانية تحميل الكل |
| Wayback (archive.org) | أرشيف الصفحة: أول وآخر نسخة وسنين التغطية | أرشيف الإنترنت مش بيسمح للصفحات تقرا نسخه أو فهرسه (CORS)، فمقارنة المحتوى نص-بنص مش ممكنة من المتصفح. الأداة بتعرض التواريخ والتغطية بدقة وبتقول الحد ده صريح |

كل أداة فيها سطر «حدودها» بيشرح بالعربي إيه اللي هي مش بتعمله، عشان مفيش زرار وهمي ولا نتيجة متظاهرة.

---

## التشغيل محليًا

الموقع ملفات ستاتيك، مفيش build ومفيش dependencies:

```bash
git clone https://github.com/Prince8013/mr-network-cybersecurity-v2.git
cd mr-network-cybersecurity-v2
python3 -m http.server 8080
# افتح http://localhost:8080/
```

استخدم سيرفر محلي مش `file://`، لأن بعض الأدوات (كلمة المرور المسربة، عناوين onion) بتحتاج سياق آمن عشان Web Crypto يشتغل. `localhost` بيتعامل كسياق آمن.

---

## هيكل المجلدات

```
.
├── index.html               الصفحة الرئيسية
├── tools/
│   ├── index.html           معمل الأدوات (كل الـ٥٨ أداة + البحث)
│   ├── cat-dns.html         صفحات التصنيفات الستة
│   ├── cat-mail.html
│   ├── cat-web.html
│   ├── cat-crypto.html
│   ├── cat-network.html
│   ├── cat-governance.html
│   └── mr-network/          أدوات Mr Network: صفحة + سكربت لكل أداة
│       ├── mn.js            نواة الأدوات (عرض، DNS-over-HTTPS، تنزيل، نسخ)
│       ├── mn-lib.js        منطق SPF وDMARC وDKIM والهيدرات وCSP وCORS والكوكيز
│       ├── mn-lib2.js       منطق الشهادات وJWT والهاشات وTOTP وIPv6 وكلمات المرور والمؤشرات
│       ├── mn-sha3.js       SHA3-256 مكتوب من الصفر (Keccak-f[1600])
│       └── js/              سكربت كل أداة على حدة
├── lab.html                 المعمل المباشر (v86 + Alpine)
├── os.html                  أدوات أنظمة التشغيل (٦٧ أداة × ٨ أنظمة)
├── domain-check.html        فحص شامل لنطاق بدرجة من ١٠٠
├── policy.html              مولّد سياسة أمن معلومات
├── self-assessment.html     تقييم جاهزية أمنية
├── tools.html               دليل الأدوات والتشغيل
├── assets/                  CSS والخطوط والأيقونات
├── docs/screenshots/        صور هذا الملف
├── LICENSE / LICENSE-AR.md  Mr Network License 1.0 (عربي وإنجليزي)
└── THIRD-PARTY-NOTICES.md   تراخيص أي عمل خارجي مستخدم
```

---

## الترخيص

كود المشروع تحت **Mr Network License 1.0** — النص الكامل في [LICENSE](LICENSE) والنسخة العربية في [LICENSE-AR.md](LICENSE-AR.md). الأدوات المفتوحة المستخدمة أو المذكورة موثّقة في [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

---

<div align="center">

**ابتكار وتنفيذ المهندس أحمد حمدي** · [Ahmed8013](https://github.com/Prince8013)

**الموقع:** [mr-network-lab.surge.sh](https://mr-network-lab.surge.sh/)

</div>
