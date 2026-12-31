#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني قسم «مسار أدوات المهندس» جوه lab.html من البيانات:
- الدروس والأدوات المستخدمة في كل درس
- خريطة تغطية لكل أداة في tools/ahmed
- يتحقق إن كل أداة ظاهرة في درس واحد على الأقل
شغّله قبل النشر: python3 scripts/build-training.py
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def ar(n): return str(n).translate(AR)

def tool_title(slug):
    p = os.path.join(ROOT, 'tools', 'ahmed', slug + '.html')
    if not os.path.exists(p):
        raise SystemExit('أداة مش موجودة: ' + slug)
    h = open(p, encoding='utf-8').read()
    m = re.search(r'<h1>(.*?)</h1>', h, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else slug

def link(slug, label=None):
    return '<a href="tools/ahmed/%s.html">%s</a>' % (slug, label or tool_title(slug))

LESSONS = [
 dict(unit='استطلاع أولي', title='قيّم دومين وحساب قبل ما تتعامل معاهم',
      tools=['domain-availability', 'ip-info', 'github-osint', 'user-agent-parser'],
      about='قبل ما تشتري دومين، أو تدخل بياناتك في موقع، أو تشارك كود مع مطوّر، محتاج تعرف مين ورا الدومين والحساب. الدرس ده بيمشي على دومين وحساب حقيقيين خطوة بخطوة، وكله من المتصفح.',
      scenario='عميل بعتلك دومين جديد وحساب GitHub للمطوّر اللي هيشتغل معاك، وعايز تتأكد إنهم جديرين بالثقة قبل أي فلوس أو كود.',
      steps=[('افتح أداة {domain-availability} واكتب الدومين. شوف تاريخ التسجيل والانتهاء والمسجّل — دومين عمره شهر ومكتوب عليه «شركة كبيرة» علامة خطر.', ['domain-availability']),
             ('خُد عنوان IP للسيرفر من أي أداة DNS، وحطه في {ip-info}: البلد والـASN والمزوّد. لو الاستضافة في بلد مش متوقع والـASN بتاع داتا سنتر رخيصة، ده مؤشر مش حكم.', ['ip-info']),
             ('افتح {github-osint} بالاسم اللي بعتهولك: تاريخ إنشاء الحساب، عدد المستودعات، وآخر نشاط. حساب جديد فاضي ومفيهوش دفعات حديثة ما ينفعش تعتمد عليه.', ['github-osint']),
             ('لو وصلك لينك من صاحب الحساب، الصقه في {user-agent-parser} لو كان في لوج، أو في أداة تفكيك الروابط لو كان لينك مشبوه.', ['user-agent-parser'])],
      expect='آخر الدرس عندك صورة واضحة: عمر الدومين، مكان الاستضافة، وعمر حساب المطوّر ونشاطه — قبل أي التزام.',
      mistakes=['تحكم من شكل اللوجو أو التصميم — الاتنين بيتقلّدوا في ساعة.', 'تعتبر غياب بيانات RDAP دليل ملكية؛ الرد 404 معناه غالبًا متاح مش مملوك.']),
 dict(unit='بريد إلكتروني', title='جهّز بريدك: صلاحية العناوين وDKIM وsecurity.txt',
      tools=['email-validity', 'dkim-key-generator', 'securitytxt-generator'],
      about='قسم كبير من مشاكل البريد بتبدأ من عنوان غلط أو دومين مش موقّع. الدرس ده بيمشي على التلاتة: قبل ما تبعت، وقبل ما تستقبل بلاغات ثغرات.',
      scenario='شركة صغيرة عندها دومين جديد وعايزة تبعت حملة بريد وتستقبل بلاغات أمنية على قناة رسمية.',
      steps=[('افحص كل عنوان في قائمة الحملة بـ{email-validity}: الصيغة، وجود سجلات MX، وهل الدومين بريد مؤقت. امسح أي عنوان رجع بدرجة أقل من 90.', ['email-validity']),
             ('ولّد مفتاح DKIM بـ{dkim-key-generator} (2048 بت)، وانسخ سجل DNS للمفتاح العام على مُحدِّد زي mn2026، وخزّن المفتاح الخاص في مكان آمن.', ['dkim-key-generator']),
             ('جهّز ملف security.txt بـ{securitytxt-generator} وارفعه على /.well-known/security.txt عشان الباحث الأمني يلاقي قناتك بدل ما ينشر الثغرة.', ['securitytxt-generator'])],
      expect='عناوين نضيفة، دومين موقّع بـDKIM، ومسار رسمي لبلاغات الثغرات — التلاتة قبل أول رسالة تتبعت.',
      mistakes=['تحفظ مفتاح DKIM الخاص في الريبو العام.', 'تحط Expires في security.txt بعد سنة — الملف بيبقى غير صالح.']),
 dict(unit='حزم وثغرات', title='افحص حزمة قبل التثبيت وثغرة قبل الترقية',
      tools=['npm-check', 'osv-package', 'cve-lookup'],
      about='حزمة npm واحدة بتجيب معاها عشرات الاعتماديات. الدرس ده بيمشي على مسار كامل: من اسم الحزمة، لثغرات الإصدار، لحد تقييم ثغرة CVE بعينها.',
      scenario='مطوّر طلب منك تضيف مكتبة للمشروع، وقال «دي مشهورة ومش عليها كلام».',
      steps=[('افتح {npm-check} بالاسم: آخر نشر، عدد الإصدارات، الرخصة، وعدد الاعتماديات. حزمة آخر نشر فيها من سنتين أو اعتمادياتها 40 حاجة تستاهل وقفة.', ['npm-check']),
             ('خُد اسم الحزمة والإصدار وافحصهم في {osv-package}: هتلاقي الثغرات المعروفة والإصدار اللي بيصلّح كل واحدة.', ['osv-package']),
             ('لو ظهرت ثغرة برقم CVE، افتح {cve-lookup} على الرقم ده: الدرجة، وهل هي في كتالوج KEV للثغرات المستغلة فعليًا. اللي في KEV بياخد أولوية فورًا.', ['cve-lookup'])],
      expect='قرار مكتوب: تثبّت الإصدار الآمن، أو تستبدل الحزمة، أو ترفضها — مع سبب.',
      mistakes=['تثبت أحدث إصدار وتفترض إنه آمن؛ ممكن يكون فيه ثغرة مفتوحة لسه ما اتصلحتش.', 'تتجاهل اعتماديات الحزمة (transitive) لأنها مش بتظهر في package.json.']),
 dict(unit='تحليل ملفات', title='حلّل ملف مشبوه من غير ما تفتحه',
      tools=['file-type', 'file-entropy', 'zip-inspect', 'office-metadata', 'png-chunks'],
      about='ملف واحد ممكن يبان صورة ويطلع برنامج. الدرس ده بيمشي على خمس أدوات بتحلل الملف من بايتاته وبنيته، من غير تنفيذ.',
      scenario='وصلك مرفق «فاتورة.pdf» من مرسل مجهول، وعايز تعرف حقيقته قبل ما تفتحه.',
      steps=[('افتح {file-type} واختار الملف: النوع الحقيقي من التوقيع، والامتداد المكتوب، وهل في تعارض بينهم.', ['file-type']),
             ('لو النوع ZIP أو Office، افتح {zip-inspect} وشوف الملفات جواه: أي exe/dll أو ملفات تنفيذية جوه «فاتورة» = توقف فورًا.', ['zip-inspect']),
             ('لو الملف Office جديد، {office-metadata} هيوريك المؤلف وآخر معدّل والبرنامج — بيانات بتفضح ملفات مولّدة بسرعة أو معدّلة بعد الإنشاء.', ['office-metadata']),
             ('لو الملف صورة، {png-chunks} بيعرض أجزاء الصورة والنصوص المخزنة جواها، و{file-entropy} بيقيس العشوائية: ملف «صورة» إنتروبياه 8/8 غالبًا مشفّر أو مضغوط صناعيًا.', ['png-chunks', 'file-entropy'])],
      expect='حكم على الملف بأدلة: النوع الحقيقي، محتواه، وميتاداتاه — من غير تنفيذ ولا فتح.',
      mistakes=['تفتح الملف الأول وتدور بعدين.', 'تحكم من الامتداد وحده؛ الأداة الأولى بتثبت إن الامتداد بيكدب.']),
 dict(unit='صور', title='جهّز صورة للويب من غير ما تفقد جودتها',
      tools=['image-compress', 'image-convert', 'image-base64'],
      about='الصورة الكبيرة بتضرب سرعة الموقع، والشفافية بتكسر JPEG. الدرس ده بيمشي على الضغط والتحويل والدمج في CSS.',
      scenario='صفحة هبوط جديدة محتاجة صورة 4 ميجا تبقى أقل من 300 كيلو، وأيقونة صغيرة تتحط جوه CSS من غير ملف خارجي.',
      steps=[('افتح {image-compress} بالصورة الكبيرة: اختار JPEG بجودة 75 وحدد أقصى عرض 1600 بكسل، وشوف نسبة التوفير قبل التنزيل.', ['image-compress']),
             ('لو الصورة فيها شفافية وعايز تحولها JPEG، استخدم {image-convert} مع خلفية بيضاء، أو حوّلها WEBP لو المتصفحات المستهدفة بتدعمها.', ['image-convert']),
             ('للأيقونة الصغيرة: {image-base64} بيطلع Data URI جاهز للصق في CSS أو HTML من غير طلب شبكة إضافي.', ['image-base64'])],
      expect='صورة ويب خفيفة بخلفية صح، وأيقونة مدمجة في الكود — والموقع أسرع بلا فقدان وضوح.',
      mistakes=['ضغط كل الصور لنفس الجودة؛ الصور اللي فيها نص محتاجة جودة أعلى.', 'تحوّل صورة شفافة لـJPEG من غير خلفية فتطلع بخلفية سوداء.']),
 dict(unit='لوجات', title='اقرأ هجوم على سيرفرك من اللوج',
      tools=['log-analyzer', 'regex-tester', 'text-tools', 'timestamp-tool'],
      about='اللوج هو أول دليل في أي حادثة. الدرس ده بيحوّل سطور لوج مبعثرة لتقرير: مين هاجم، إمتى، وبإيه.',
      scenario='سيرفر SSH ويب بيسجّل محاولات دخول فاشلة كتير، والمدير عايز يعرف حجم الهجوم في 5 دقايق.',
      steps=[('افتح {log-analyzer} والصق لوج sshd: هتلاقي عدد المحاولات الفاشلة وأكتر العناوين وأكتر أسماء المستخدمين المستهدفة والدخول الناجح.', ['log-analyzer']),
             ('نضّف اللوج بـ{text-tools} (شيل التكرار والفراغات واستخرج العناوين) قبل ما تحطه في تقرير.', ['text-tools']),
             ('حوّل أي طابع زمني في اللوج لوقت مقروء بـ{timestamp-tool}، وقارنه بتوقيت القاهرة عشان تعرف الهجوم حصل في ساعات العمل ولا لأ.', ['timestamp-tool']),
             ('لو محتاج تصطاد نمط معيّن (مسار أو IP)، جرّبه في {regex-tester} الأول وشوف المطابقات قبل ما تحطه في قاعدة كشف.', ['regex-tester'])],
      expect='تقرير قصير: عدد المحاولات، أكتر 5 عناوين، الفترة الزمنية، وهل في دخول ناجح مشبوه.',
      mistakes=['تحسب كل سطر لوج محاولة فاشلة — في سطور إعلامية كتير.', 'تنسى فروق التوقيت بين السيرفر وجهازك.']),
 dict(unit='روابط ونصوص مخفية', title='فكّك رابط ونص مشبوه قبل ما تدوس',
      tools=['url-parser', 'unicode-inspector', 'base32-base58', 'classical-ciphers'],
      about='الرابط المشبوه بيستخدم تفاصيل صغيرة: مستخدم قبل الـ@، هوست punycode، أو حروف مخفية جوه النص. الدرس ده بيفكّهم واحد واحد.',
      scenario='وصلت رسالة فيها لينك وملف نصي فيه كلام شكله عادي بس مش مقروء.',
      steps=[('الصق اللينك في {url-parser}: البروتوكول والهوست والمنفذ وكل باراميتر مفكوك، مع تنبيهات على المستخدم داخل الرابط وpunycode.', ['url-parser']),
             ('افحص نص الرسالة في {unicode-inspector}: حروف صفرية العرض أو تحكم اتجاه ممكن تخفي كلام أو تقلب ترتيبه.', ['unicode-inspector']),
             ('لو النص فيه كود مش مفهوم، جرّب {base32-base58} (Base32/Base58 وفك \\u و\\x وHTML entities).', ['base32-base58']),
             ('في تحديات CTF أو ألغاز، {classical-ciphers} بيكسر إزاحات قيصر الـ25 ويجرب Vigenère وAtbash ومورس.', ['classical-ciphers'])],
      expect='قرار: الرابط آمن ولا لأ، والنص المقروء اللي كان متخفي ورا الترميز.',
      mistakes=['تفتح اللينك الأول وتفكر بعدين.', 'تنسى إن التحويلات ممكن تكون طبقات: Base64 جوه URL encoding.']),
 dict(unit='شبكات', title='جهّز شبكة مكتب كاملة على الورق قبل التنفيذ',
      tools=['dhcp-calculator', 'cidr-overlap', 'nmap-generator', 'port-reference', 'mac-oui', 'http-status', 'cron-explainer'],
      about='تجهيز شبكة صح بيوفر ساعات دعم. الدرس ده بيمشي على التخطيط: العنوان والنطاق والاستثناءات وأوامر الفحص والمراجعة.',
      scenario='مكتب جديد على 192.168.10.0/24 فيه راوتر وأجهزة ثابتة وسيرفر، ومحتاج خطة DHCP وقواعد فحص.',
      steps=[('افتح {dhcp-calculator} على الشبكة: نطاق التوزيع بعد الاستثناءات + إعداد dhcpd.conf جاهز.', ['dhcp-calculator']),
             ('لو عندك أكتر من شبكة (فروع أو VLANs)، {cidr-overlap} بيدمج المتجاور ويكشف التداخل قبل ما تعمل تعارض.', ['cidr-overlap']),
             ('ولّد أمر فحص الشبكة بـ{nmap-generator} على الأجهزة اللي بتملكها، وافهم كل flag قبل التنفيذ.', ['nmap-generator']),
             ('أي منفذ يطلع مفتوح، راجع خطورته في {port-reference} قبل ما تقرر تقفله.', ['port-reference']),
             ('لو الأجهزة معروفة بالـMAC، {mac-oui} بيقولك المصنّع ونوع العنوان (عشوائي ولا ثابت).', ['mac-oui']),
             ('لو الواجهة بتطلع أخطاء، راجع معناها في {http-status} قبل ما تفتح تذكرة.', ['http-status']),
             ('وأي مهمة مجدولة على السيرفر، اشرحها الأول بـ{cron-explainer} وتأكد من أقرب 6 مواعيد تشغيل.', ['cron-explainer'])],
      expect='خطة شبكة مكتوبة: نطاق DHCP، أوامر فحص، معاني المنافذ، ومهام مجدولة مفهومة.',
      mistakes=['تحدد نطاق DHCP من أول عنوان في الشبكة فيتعارض مع الراوتر.', 'تفحص شبكة مش بتاعتك — الفحص بغير إذن مخالفة قانونية.']),
 dict(unit='هوية وأسرار', title='أرقام حسابات ومفاتيح وكلمات مرور من غير تخمين',
      tools=['iban-validator', 'uuid-generator', 'key-generator', 'password-policy-builder'],
      about='الدرس ده على الجزء الإداري اللي بيكسر مشاريع: رقم حساب مقلوب، معرّفات مكررة، ومفتاح ضعيف.',
      scenario='شركة بتجهّز نظام فواتير: محتاجة تحقق IBAN العميل، معرّفات فريدة للسجلات، مفاتيح API، وسياسة كلمات مرور.',
      steps=[('افحص رقم IBAN العميل في {iban-validator}: الطول المتوقع للدولة وحساب mod-97 — أي خطأ بيوقف تحويل بنكي.', ['iban-validator']),
             ('ولّد معرّفات السجلات بـ{uuid-generator} (v4 أو ULID مرتّب بالوقت لو محتاج ترتيب).', ['uuid-generator']),
             ('ولّد مفاتيح API وأسرار الجلسات بـ{key-generator} بطول وإنتروبيا محسوبة، مش كلمة سر من دماغك.', ['key-generator']),
             ('اكتب سياسة كلمات المرور بـ{password-policy-builder} وطلع الـregex اللي المطوّر هيطبّقها فعليًا.', ['password-policy-builder'])],
      expect='بيانات عميل متحققة، معرّفات فريدة، مفاتيح عشوائية قوية، وسياسة قابلة للتنفيذ.',
      mistakes=['تولّد مفاتيح من كلمات أو تواريخ.', 'تعتمد على طول كلمة المرور بس من غير إنتروبيا.']),
 dict(unit='فريق أزرق', title='ابني قواعد كشف واختبار لكلمات المرور',
      tools=['yara-generator', 'sigma-generator', 'hashcat-rules', 'wordlist-generator'],
      about='الفريق الأزرق بيكتب قواعد بتكشف الهجوم، وبيراجع قوة كلمات المرور على أنظمته. الدرس ده بيغطي الاتنين.',
      scenario='بعد حادثة على سيرفر، الفريق عايز قواعد كشف + مراجعة لكلمات مرور الحسابات الإدارية.',
      steps=[('اكتب قاعدة YARA بـ{yara-generator} على السلاسل اللي شوفتها في العينة، وجرّبها على عيّنات تانية.', ['yara-generator']),
             ('اكتب قاعدة Sigma بـ{sigma-generator} للكشف في اللوج (حقل وقيم ومستوى)، وحوّلها لـSIEM بعد التجربة.', ['sigma-generator']),
             ('جهّز قائمة كلمات مبنية على بيانات الشركة بـ{wordlist-generator}، وقواعد hashcat بـ{hashcat-rules}، واختبر حساباتك بيه.', ['wordlist-generator', 'hashcat-rules'])],
      expect='قواعد كشف مكتوبة ومجرّبة، وتقييم حقيقي لقوة كلمات مرور الحسابات الإدارية.',
      mistakes=['تشغّل hashcat على هاشات مش بتاعتك — ده اختراق.', 'تنشر قاعدة كشف من غير تجربة فتولّد مئات الإنذارات الكاذبة.']),
 dict(unit='بيانات', title='نضّف بيانات وملفات إعداد من غير ما تكسرها',
      tools=['csv-json', 'json-tool', 'text-diff', 'dns-zone-parser'],
      about='البيانات المكسورة بتضيّع وقت أكتر من اللي بتوفره. الدرس ده على التحويل والتحقق والمقارنة.',
      scenario='عميل بعت تصدير CSV قديم، وملف JSON من الـAPI، وملف منطقة DNS قبل نقل الاستضافة.',
      steps=[('حوّل CSV لـJSON بـ{csv-json} واختار الفاصل الصح (فاصلة/فاصلة منقوطة/Tab) قبل ما تدخله في الـAPI.', ['csv-json']),
             ('افحص ونسّق JSON الـAPI بـ{json-tool}: صلاحية، عمق، عدد المفاتيح، واستخراج قيمة بمسار زي data.users[0].name.', ['json-tool']),
             ('قارن نسخة الملف القديمة بالجديدة بـ{text-diff} قبل النشر: السطور اللي اتغيرت بس.', ['text-diff']),
             ('قبل نقل الاستضافة، فك ملف منطقة DNS بـ{dns-zone-parser} وتأكد إن مفيش سجل مكسور أو CNAME مع سجلات تانية.', ['dns-zone-parser'])],
      expect='بيانات محوّلة صح، JSON صالح، فرق واضح بين النسختين، وملف DNS سليم قبل النقل.',
      mistakes=['تخمين فاصل CSV — ملف بفاصلة منقوطة بيتقرأ عمود واحد.', 'تعدّل ملف DNS مباشرة على السيرفر من غير نسخة احتياطية.']),
 dict(unit='محتوى وتقارير', title='جهّز محتوى العميل: QR وأسعار ونِسَب وتواريخ',
      tools=['qr-generator', 'percentage-calculator', 'age-calculator', 'base-converter'],
      about='آخر درس في المسار على الحاجات اللي بتتكرر كل أسبوع في الشغل اليومي مع العملاء.',
      scenario='عرض سعر لعميل + كارت واي فاي للزوار + حساب عمر خدمة موظف + تحويل بيانات تقنية من تقرير.',
      steps=[('ولّد كود QR بـ{qr-generator} للينك العرض أو شبكة الواي فاي (WIFI:T:WPA;S:...)، ونزّله SVG للطباعة.', ['qr-generator']),
             ('احسب الضريبة والخصم والنصيب من الإجمالي بـ{percentage-calculator} قبل ما تبعت العرض.', ['percentage-calculator']),
             ('احسب مدة الخدمة أو العمر بـ{age-calculator} (سنين وشهور وأيام) بدل الحساب اليدوي.', ['age-calculator']),
             ('لو التقرير فيه قيم تقنية (hex أو عناوين IP كأرقام)، حوّلها بـ{base-converter}.', ['base-converter'])],
      expect='عرض جاهز بأرقام متحققة، كود QR مطبوع، وحسابات موثقة.',
      mistakes=['تحسب الضريبة بطرح النسبة من الإجمالي بدل استخراجها (النتيجة تطلع أعلى من الصح).', 'تطبع QR صغير جدًا على كارت فيبقى مش مقروء.']),
]

def render_lessons():
    out = []
    idx = 0
    for L in LESSONS:
        tools_html = ' · '.join(link(s) for s in L['tools'])
        steps = []
        for i, (txt, tools) in enumerate(L['steps'], 1):
            # {{slug|label}} أو {slug}
            def rep(m):
                inner = m.group(1)
                slug, _, label = inner.partition('|')
                return link(slug.strip(), label.strip() or None)
            txt = re.sub(r'\{([a-z0-9-]+(?:\|[^}]*)?)\}', rep, txt)
            steps.append('<li>%s</li>' % txt)
        out.append('''<article class="lesson" id="tool-lesson-%d" data-track="tools">
  <div class="ls-head">
    <div>
      <div class="ls-unit">%s</div>
      <h3>%s</h3>
      <div class="ls-tool">الأدوات: <b>%s</b></div>
    </div>
    <label class="ls-check"><input type="checkbox" data-lesson="t%d"><span>خلصته</span></label>
  </div>
  <div class="ls-body">
    <p class="ls-about">%s</p>
    <h4>الحالة العملية</h4>
    <p>%s</p>
    <h4>الخطوات (كل لينك بيفتح الأداة جاهزة)</h4>
    <ol class="flags">%s</ol>
    <h4>المخرج المتوقع</h4>
    <p>%s</p>
    <h4>أخطاء شائعة</h4>
    <ul class="flags errs">%s</ul>
    <p class="mn-note">الدرس ده كله في المتصفح — مفيش تثبيت ومفيش حساب. الأدوات بتشتغل على بياناتك أو على بيانات تجريبية بتكتبها بنفسك.</p>
  </div>
</article>''' % (idx, L['unit'], L['title'], tools_html, idx, L['about'], L['scenario'],
                 ''.join(steps), L['expect'], ''.join('<li>%s</li>' % m for m in L['mistakes'])))
        idx += 1
    return '\n'.join(out)

def coverage_table():
    used = {}
    for i, L in enumerate(LESSONS):
        for s in L['tools']:
            used.setdefault(s, []).append(i)
    all_tools = sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'tools', 'ahmed'))
                       if f.endswith('.html') and f != 'index.html')
    missing = [t for t in all_tools if t not in used]
    if missing:
        raise SystemExit('أدوات مش مغطّاة في الدروس: ' + ', '.join(missing))
    rows = []
    for t in all_tools:
        les = ' · '.join('<a href="#tool-lesson-%d">درس %s</a>' % (i, ar(i + 1)) for i in used[t])
        rows.append('<tr><td><a href="tools/ahmed/%s.html">%s</a></td><td>%s</td></tr>' % (t, tool_title(t), les))
    return len(all_tools), len(LESSONS), '<table class="lic"><thead><tr><th>الأداة</th><th>الدروس</th></tr></thead><tbody>%s</tbody></table>' % ''.join(rows)

def main():
    n_tools, n_lessons, table = coverage_table()
    lessons_html = render_lessons()
    section = '''
  <h2 id="tools-track" style="color:var(--white);margin:36px 0 8px;font-size:1.25rem">مسار أدوات المهندس</h2>
  <p style="color:rgba(200,223,240,.6);font-size:.86rem;margin-bottom:14px">
    %s درس عملي بيغطّي %s أداة من <a href="tools/ahmed/index.html">أدوات المهندس</a>. كل درس حالة حقيقية بخطوات ولينك مباشر لكل أداة — كله في المتصفح، مفيش تثبيت ومفيش حساب.
  </p>
  <div class="notebox" style="margin-bottom:18px">التركيز هنا على الاستخدام المهني: على أصولك أو أصول عميل طلب منك الفحص كتابةً. الأدوات نفسها مش بتخزّن أي بيانات، والأدوات اللي بتسأل خدمة عامة مكتوب في صفحتها اسم الخدمة.</div>
%s

  <h2 id="tools-map" style="color:var(--white);margin:34px 0 8px;font-size:1.25rem">خريطة التغطية — %s أداة و%s درس</h2>
  <p style="color:rgba(200,223,240,.6);font-size:.86rem;margin-bottom:12px">كل أداة في قسم أدوات المهندس ودرسها. الجدول ده بيتولّد آليًا من البيانات، فأي أداة جديدة بتظهر هنا تلقائيًا.</p>
  <div class="mn-scroll">%s</div>
''' % (ar(n_lessons), ar(n_tools), lessons_html, ar(n_tools), ar(n_lessons), table)

    p = os.path.join(ROOT, 'lab.html')
    h = open(p, encoding='utf-8').read()
    start = h.find('  <h2 id="tools-track"')
    end = h.find('</footer>')
    if start == -1:
        anchor = h.find('  <div class="lab-foot">')
        if anchor == -1:
            anchor = h.find('<footer>')
        h = h[:anchor] + section + '\n' + h[anchor:]
    else:
        # استبدال القسم القديم بالكامل (من العنوان لحد قبل الفوتر)
        h = h[:start] + section + '\n' + h[end:]
    # نافبار
    if 'href="#tools-track"' not in h:
        h = h.replace('<a class="nav-cta" href="#lessons">الدروس</a>',
                      '<a class="nav-cta" href="#tools-track">مسار الأدوات</a>')
    open(p, 'w', encoding='utf-8').write(h)
    print('مسار أدوات المهندس:', n_lessons, 'درس ·', n_tools, 'أداة · جدول التغطية اتولّد')

if __name__ == '__main__':
    main()
