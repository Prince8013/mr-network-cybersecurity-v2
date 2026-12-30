# Mr Network Cybersecurity

**الموقع: https://prince8013.github.io/mr-network-cybersecurity/**

أدوات أمن سيبراني و OSINT مفتوحة المصدر بواجهة عربية، مع معمل أدوات تفاعلي (19 أداة) بيعمل بالكامل في المتصفح — من غير سيرفر، ومن غير حساب، ومن غير أي API key. وفيه قسم لأنظمة التشغيل بيوزّع 67 أداة مفتوحة المصدر على 8 أنظمة.

![الصفحة الرئيسية](docs/assets/readme-hero.png)
*الصفحة الرئيسية — ثيم أسود وسماوي، خط Cairo وOrbitron، وأدوات مقسّمة على ثلاث فئات.*

## الأدوات التفاعلية (تعمل في المتصفح مباشرة)

| الأداة | بتعمل إيه | الرابط |
|---|---|---|
| تقييم جاهزية شركتك | 20 سؤال في 5 محاور ← درجة من 100 + أهم 3 نقاط ضعف + توصيات + تقرير PDF | [self-assessment.html](https://prince8013.github.io/mr-network-cybersecurity/self-assessment.html) |
| افحص دومينك دلوقتي | A وMX وSPF وDMARC وDKIM وCAA وNS عبر DNS-over-HTTPS، بدرجة من 100 وشرح عربي | [domain-check.html](https://prince8013.github.io/mr-network-cybersecurity/domain-check.html) |
| مولّد سياسة أمن المعلومات | سياسة عربية كاملة (10 أقسام) حسب حجم الشركة والقطاع والصرامة، قابلة للتعديل وPDF | [policy.html](https://prince8013.github.io/mr-network-cybersecurity/policy.html) |

### تقييم الجاهزية
![تقييم الجاهزية](docs/assets/tool-assessment.png)
*20 سؤال في 5 محاور، درجة من 100 وتوصيات ملموسة، وتقرير PDF بهوية Mr Network.*

### فحص الدومين
![فحص الدومين](docs/assets/tool-domain.png)
*فحص حقيقي على example.com عبر Cloudflare DoH: A وNS وSPF وDMARC وDKIM وCAA، مع شرح لكل نتيجة.*

### مولّد السياسة
![مولّد السياسة](docs/assets/tool-policy.png)
*نص سياسة عربي كامل قابل للتعديل، مع تنزيل PDF أو نص.*

## معمل الأدوات — 19 أداة في المتصفح

![معمل الأدوات](docs/assets/shot-tools-index.png)
*صفحة المعمل: بحث فوري، 4 فئات، و19 أداة. كل أداة بتحسب نتيجتها جوه المتصفح، ومفيش أي بيانات بتتبعت لأي سيرفر.*

| الأداة | بتعمل إيه | الرابط |
|---|---|---|
| مولّد كلمات المرور | كلمة عشوائية بـ crypto.getRandomValues + حساب وقت الكسر فعليًا | [password-generator](https://prince8013.github.io/mr-network-cybersecurity/tools/password-generator.html) |
| تشفير AES-256-GCM | تشفير وفك تشفير بكلمة سر (PBKDF2 250 ألف دورة) عبر Web Crypto | [aes-encrypt](https://prince8013.github.io/mr-network-cybersecurity/tools/aes-encrypt.html) |
| فاحص JWT | فك الهيدر والحمولة، فحص التوقيع HS256، وحساب الانتهاء | [jwt-inspector](https://prince8013.github.io/mr-network-cybersecurity/tools/jwt-inspector.html) |
| Base64 / URL / Hex | تحويل في الاتجاهين مع كشف الترميز تلقائيًا | [encoding](https://prince8013.github.io/mr-network-cybersecurity/tools/encoding.html) |
| هاش SHA-256/512 | حساب الهاش محليًا ومقارنته بقيمة معروفة | [hashing](https://prince8013.github.io/mr-network-cybersecurity/tools/hashing.html) |
| كاشف الأسرار | أنماط AWS/GitHub/Stripe ومفاتيح خاصة وبطاقات وأرقام قومية | [secrets-scanner](https://prince8013.github.io/mr-network-cybersecurity/tools/secrets-scanner.html) |
| محلّل هيدرز الإيميل | SPF وDKIM وDMARC وReceived وFrom وReply-To مع تحذيرات | [email-headers](https://prince8013.github.io/mr-network-cybersecurity/tools/email-headers.html) |
| كاشف الروابط المشبوهة | نطاق فرعي مشابه، IDN، IP في الرابط، وكلمات استدراج، بدرجة خطر | [link-checker](https://prince8013.github.io/mr-network-cybersecurity/tools/link-checker.html) |
| حاسبة CIDR | الشبكة والبث والقناع وعدد الأجهزة وتقسيم الشبكات | [cidr-calculator](https://prince8013.github.io/mr-network-cybersecurity/tools/cidr-calculator.html) |
| مولّد SPF/DMARC/DKIM | سجلات DNS جاهزة حسب مزوّد البريد وسياسة DMARC | [email-dns-records](https://prince8013.github.io/mr-network-cybersecurity/tools/email-dns-records.html) |
| مولّد جدار حماية | قواعد ufw وiptables من نفس المنافذ والسماح/المنع | [firewall-rules](https://prince8013.github.io/mr-network-cybersecurity/tools/firewall-rules.html) |
| مولّد WireGuard + QR | مفاتيح X25519 حقيقية (tweetnacl) وإعداد كامل وكود QR | [wireguard-config](https://prince8013.github.io/mr-network-cybersecurity/tools/wireguard-config.html) |
| مصفوفة المخاطر 5×5 | احتمال × أثر ← درجة ومستوى وخطة معالجة، وتصدير CSV | [risk-matrix](https://prince8013.github.io/mr-network-cybersecurity/tools/risk-matrix.html) |
| حاسبة CVSS 3.1 | الدرجة الأساسية والأثر وقابلية الاستغلال والمتجه بالمعادلات الرسمية | [cvss-calculator](https://prince8013.github.io/mr-network-cybersecurity/tools/cvss-calculator.html) |
| مولّد سياسة خصوصية GDPR | سياسة عربية كاملة حسب النشاط والبيانات، قابلة للتعديل وPDF | [privacy-policy](https://prince8013.github.io/mr-network-cybersecurity/tools/privacy-policy.html) |
| فحص جاهزية ISO 27001 | 30 سؤال في 10 ضوابط من Annex A ← نسبة جاهزية وخطة إغلاق الفجوات | [iso27001-readiness](https://prince8013.github.io/mr-network-cybersecurity/tools/iso27001-readiness.html) |

![مولّد كلمات المرور](docs/assets/tool-password.png)
*مولّد كلمات المرور: كلمة عشوائية حقيقية + وقت الكسر محسوب من عدد الاحتمالات وسرعة التخمين.*

![حاسبة CVSS](docs/assets/tool-cvss.png)
*CVSS 3.1: الدرجة الأساسية 9.8 لـ AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H — نفس معادلات FIRST.*

![فحص ISO 27001](docs/assets/tool-iso.png)
*فحص الجاهزية: 30 سؤال في 10 ضوابط، النتيجة نسبة مئوية وخطة إغلاق فجوات قابلة للتنزيل.*

## الأدوات على أنظمة التشغيل — 67 أداة

![قسم أنظمة التشغيل](docs/assets/shot-os.png)
*قسم أنظمة التشغيل: Windows وLinux وmacOS وAndroid وiOS والراوترات والأنظمة المدمجة والسيرفرات، وكل أداة بلينك مستودعها الرسمي وترخيصها.*

![جدول المقارنة](docs/assets/shot-os-table.png)
*جدول المقارنة: الأداة في صف والنظام في عمود، والفلتر يعرض أدوات نظامك بس — اللقطة بعد اختيار Linux.*

[الصفحة الكاملة](https://prince8013.github.io/mr-network-cybersecurity/os.html)

## المعمل المباشر — تدريب Red Team و Blue Team

[lab.html](https://prince8013.github.io/mr-network-cybersecurity/lab.html) — نظام لينكس حقيقي بيقلع جوه المتصفح (v86 مفتوح المصدر، رخصة BSD-2)، بدون سيرفر وبدون أي حساب:

- البيئة: Alpine Linux (kernel 6.6 i686) + busybox + curl 8.21، بحجم ~16 ميجا بتتحمّل عند الضغط على «ابدأ» فقط، والإقلاع بياخد 15-20 ثانية.
- أهداف محلية ضعيفة عمدًا على `127.0.0.1`: بوابة قديمة على 8080 (فيها تسريب `.env` وصفحة إدارة مفتوحة) وخدمة إدارية على 9001.
- مسارين: Red Team (استطلاع، تسريب بيانات، تحكم وصول مكسور) وBlue Team (تحليل ملفات، سلامة بيانات، مراقبة منافذ).
- كل درس فيه: الأداة وحدودها القانونية، التثبيت، الأمر بالحرف مع شرح كل جزء، قراءة الناتج، التمرين والمخرج المتوقع، وأخطاء شائعة.
- تتبّع تقدم محلي في المتصفح (localStorage): الدروس المكتملة، نسبة كل مسار، و«كمّل من حيث وقفت».
- البيئة مالهاش كارت شبكة موصول بالإنترنت؛ كل التمارين على الأهداف المحلية جوه الجهاز نفسه.

### باكجات معمل بديلة (اختيارية، للتشغيل على جهازك)

مجلد `labs/` فيه باكجات Docker معزولة لمن يريد نفس التمارين على جهازه: `labs/web-target` و`labs/net-range` و`labs/soc-logs`. كل باكج فيه `docker-compose.yml` و`up.sh` وREADME عربي. (ملفات الـcompose لم تُنفَّذ في بيئة التطوير لعدم توفر Docker، لكن الخدمات نفسها اشتغلت وتُجرّبت مباشرة.)

## دليل الأدوات والواجهة المحلية

![دليل الأدوات](docs/assets/readme-tools.png)
*صفحة الأدوات — دليل التثبيت والتشغيل وحدود كل أداة.*

![الواجهة المحلية](docs/assets/shot-home.png)
*الواجهة المحلية (تعمل على جهازك): اختيار الأداة، إدخال القيمة، نتائج لايف، تصدير JSON/CSV.*

## الفئات التلاتة

**١) أدوات Mr Network (مكتوبة بكود المشروع، 5 أدوات):**

| الأداة | نتيجة الاختبار الحقيقي |
|---|---|
| فحص DNS | example.com: A 172.66.147.243 / 104.20.23.154، AAAA 2606:4700:10::ac42:93f3، NS hera/elliott.ns.cloudflare.com |
| شهادة TLS | example.com: TLSv1.3، TLS_AES_256_GCM_SHA384، المُصدر Cloudflare TLS Issuing ECC CA 3، باقي 54 يوم |
| هيدرات الأمان | github.com: 5 هيدرات موجودة والناقص permissions-policy؛ example.com: الستة ناقصين |
| Whois | example.com: مسجّل 1995-08-14، ينتهي 2027-08-13، السيرفر whois.verisign-grs.com |
| RDAP | example.com: clientTransferProhibited، السيرفرات ELLIOTT وHERA على Cloudflare |

**٢) أدوات بترخيصها (7 أدوات، خارجية — كودها مش في المستودع):**

| الأداة | الرخصة | نتيجة الاختبار |
|---|---|---|
| Sherlock | MIT | 4 نتائج لـ johndoe: GitHub، Reddit، Pinterest، Telegram |
| Maigret | MIT | 73 نتيجة لـ johndoe، منها إنستجرام |
| Holehe | GPL-3.0 | 6 مواقع من 121 لـ johndoe@example.com |
| user-scanner | MIT | 465 نتيجة (محتاجة مراجعة — فيها إيجابيات كاذبة) |
| WhatsMyName | CC BY-SA 4.0 | 3 نتائج من 6 مواقع (الفحص كود المشروع، والبيانات ملف لوحده) |
| PhoneInfoga | GPL-3.0 | 45 رابط + تحليل رقم لـ +12025550123 |
| OTInstaller | Apache-2.0 | `ot list` عرض 66 أداة، `ot doctor` شغال |

**٣) الفحص الهجومي المرخّص (بإذن كتابي فقط، الاختبار على سيرفر محلي 127.0.0.1:9099):**

| الأداة | الرخصة | الحالة | نتيجة الاختبار |
|---|---|---|---|
| Nmap | GPL-2.0 | متحقَّق | `nmap -sT -p 9099 -Pn 127.0.0.1` ← Host is up، 9099/tcp open |
| Nikto | GPL-2.0 | متحقَّق | Nikto 2.6.1: 8137 طلب، 8 ملاحظات في 5 ثواني |
| sqlmap | GPL-2.0 | متاحة كأداة خارجية · مش متجربة هنا | أرشيفها ما استخرجش صح في بيئة الاختبار وthirdparty.six مش بيتحمّل |
| Hydra | AGPL-3.0 | متاحة كأداة خارجية · مش متجربة هنا | الباينري محتاج مكتبة libsybdb.so.5 مش متاحة في بيئة الاختبار |

**Blackbird مستبعد**: رخصته CC BY-NC-SA 4.0 (غير تجاري)، فمفيش أي كود أو بيانات منه هنا.
أدوات إغراق الخدمة (DDoS) وإغراق الرسائل والمكالمات وتوليد البرمجيات الضارة مستبعدة من المشروع بالكامل.

## التشغيل المحلي (وحدة الأدوات)

```
cd tools/mrnetwork-osint
pip install sherlock-project maigret holehe user-scanner
python3 run.py
```

الواجهة تفتح على `http://127.0.0.1:8765`. التفاصيل الكاملة في
[صفحة الدليل](https://prince8013.github.io/mr-network-cybersecurity/tools.html) و`tools/mrnetwork-osint/INSTALL.md`.

## التراخيص

- كود المشروع وأدوات Mr Network: **Mr Network License 1.0** — كل الحقوق محفوظة، استخدام شخصي، وممنوع النشر أو إعادة التوزيع من غير إذن كتابي. انظر `LICENSE` (إنجليزي) و`LICENSE-AR.md` (عربي).
- الأدوات الخارجية: كل أداة برخصتها — `THIRD-PARTY-NOTICES.md` و`LICENSES/`.
- الخطوط (Cairo وOrbitron): SIL OFL 1.1، مضمّنة محليًا في `docs/assets/fonts/`.

## تحذير Holehe

Holehe بيتحقق من التسجيل في بعض المواقع عن طريق صفحة «نسيت كلمة السر»، فممكن يوصّل رسالة
إعادة تعيين لصاحب الإيميل. كلمة السر مش بتتغير. الواجهة بتطلب تأكيد صريح قبل تشغيله،
والـ CLI محتاج `--accept-risk`.

## الاستخدام المسؤول

الأدوات دي passive: بتقرأ صفحات عامة بس. استخدمها على بياناتك أو بموافقة صريحة.
الفحص الكثيف على مواقع مش بتاعتك ممكن يخالف شروط استخدامها. وأدوات الفحص الهجومي
لازم تكون بإذن كتابي من صاحب الهدف.

## هيكل المستودع

```
mr-network-cybersecurity/
├── docs/                          جذر GitHub Pages
│   ├── index.html                 الصفحة الرئيسية
│   ├── tools.html                 دليل الأدوات والتشغيل
│   ├── self-assessment.html       تقييم الجاهزية (20 سؤال + PDF)
│   ├── domain-check.html          فحص الدومين (DNS-over-HTTPS)
│   ├── policy.html                مولّد سياسة أمن المعلومات
│   ├── os.html                    الأدوات على أنظمة التشغيل + جدول المقارنة
│   ├── tools/                     معمل الأدوات (19 صفحة + صفحة الفهرس)
│   └── assets/                    التصميم، الخطوط، اللقطات، ومكتبات محلية (qrcode, tweetnacl)
├── tools/mrnetwork-osint/         وحدة الأدوات المحلية
├── LICENSES/                      نصوص رخص الأطراف الثالثة
├── LICENSE / LICENSE-AR.md        Mr Network License 1.0
├── THIRD-PARTY-NOTICES.md
└── README.md
```

## الإشراف والتطوير

المهندس أحمد حمدي — Ahmed8013 — Mr Network
واتساب: 01008013940 · 01274011228 · البريد: Ahmed.Hamdi01008013@gmail.com
GitHub: [github.com/Prince8013](https://github.com/Prince8013)
