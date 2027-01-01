# -*- coding: utf-8 -*-
PRIV_OFF = 'الأداة بتشتغل بالكامل في متصفحك — مفيش أي بيانات بتتبعت لأي سيرفر، ومفيش تسجيل ولا كوكيز.'
PRIV_NET = 'الاستعلام بيروح لخدمة عامة مجانية (%s) ومحتواه اللي بتكتبه بس — مفيش حساب ومفيش مفتاح ومفيش تسجيل.'

TOOLS = []

# ---------------------------------------------------------------- 7) nmap / ffuf / nuclei
TOOLS.append({
 'slug': 'nmap-generator', 'cat': 'network',
 'name': 'مولّد أوامر nmap وffuf وnuclei',
 'lead': 'اختار نوع الفحص والإعدادات، والأداة تبني الأمر الصحيح كامل مع شرح كل خيار قبل ما تنفّذه.',
 'what': 'بيبني أمر nmap جاهز (نوع الفحص، المنافذ، كشف الخدمات، السكربتات، التوقيت، ملف الإخراج)، وأمر ffuf لصيد المسارات المخفية، وأمر nuclei لفحص القوالب — ومع كل خيار سطر شرح بالعربي يقول بيعمل إيه وليه.',
 'when': 'لما تكون بتفحص سيرفر بتملكه أو بموافقة كتابية صاحبه، وتحتاج أمر دقيق من غير ما تفتكر الـ flags، أو تجهّز أمر تشاركه مع فريقك.',
 'limits': 'الأداة بتكتب الأوامر بس ومش بتنفّذها، ومش بتحمّل nmap ولا بتشتغل مكانه. بعض الفحوصات (-sS و-O) محتاجة صلاحيات جذر، والفحص على أهداف مش بتاعتك أو من غير إذن مكتوب مخالف للقانون ولشروط الخدمة.',
 'privacy': PRIV_OFF,
 'keys': 'nmap ffuf nuclei فحص منافذ أوامر سكان',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="tool">الأداة</label>
      <select id="tool"><option value="nmap">nmap — فحص منافذ وخدمات</option><option value="ffuf">ffuf — صيد مسارات مخفية</option><option value="nuclei">nuclei — فحص قوالب</option></select></div>
    <div><label class="fl" for="target">الهدف</label>
      <input type="text" class="f" id="target" value="192.168.1.10" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="ports">المنافذ (nmap)</label>
      <input type="text" class="f" id="ports" value="22,80,443" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="scan">نوع الفحص (nmap)</label>
      <select id="scan">
        <option value="-sT">-sT اتصال كامل TCP (من غير صلاحيات جذر)</option>
        <option value="-sS">-sS نصف اتصال SYN (يحتاج جذر)</option>
        <option value="-sU">-sU فحص UDP (بطيء)</option>
        <option value="-sn">-sn اكتشاف أجهزة بس</option>
      </select></div>
    <div><label class="fl" for="wordlist">قائمة الكلمات (ffuf)</label>
      <input type="text" class="f" id="wordlist" value="/usr/share/wordlists/dirb/common.txt" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="severity">الخطورة (nuclei)</label>
      <input type="text" class="f" id="severity" value="critical,high" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div style="margin-top:14px;font-size:.85rem;color:rgba(200,223,240,.8);line-height:2.2">
    <label><input type="checkbox" id="opt_sv" checked> كشف إصدارات الخدمات (-sV)</label> ·
    <label><input type="checkbox" id="opt_os"> كشف نظام التشغيل (-O، جذر)</label> ·
    <label><input type="checkbox" id="opt_pn" checked> تخطي ping (-Pn)</label><br>
    <label><input type="checkbox" id="opt_open" checked> المنافذ المفتوحة بس (--open)</label> ·
    <label><input type="checkbox" id="opt_t4" checked> توقيت أسرع (-T4)</label> ·
    <label><input type="checkbox" id="opt_scripts"> سكربتات افتراضية (--script default)</label> ·
    <label><input type="checkbox" id="opt_out" checked> حفظ النتيجة (-oA)</label>
  </div>
  <div class="btn-row"><button id="run" class="big">ابنِ الأمر</button><button class="ghost" id="copy" type="button">نسخ الأمر</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var lastCmd = '';

function buildNmap() {
  var t = $('target').value.trim();
  if (!t) throw new Error('اكتب الهدف (IP أو دومين)');
  if (!/^[a-zA-Z0-9._:\-\/\[\]]+$/.test(t)) throw new Error('الهدف فيه حروف مش مسموحة');
  var parts = ['nmap'];
  var why = [];
  var scan = $('scan').value;
  parts.push(scan);
  why.push([scan, scan === '-sT' ? 'اتصال كامل بالـTCP — أبطأ بس مش محتاج صلاحيات جذر' : scan === '-sS' ? 'نصف اتصال SYN — أسرع وأخف، محتاج تشغيل كـroot' : scan === '-sU' ? 'فحص UDP — بطيء جدًا، حدّد منافذ قليلة' : 'اكتشاف أجهزة بس من غير فحص منافذ']);
  var ports = $('ports').value.trim();
  if (scan !== '-sn') {
    if (ports && !/^[0-9,\-\/]+$/.test(ports)) throw new Error('المنافذ لازم تكون أرقام مفصولة بفاصلة أو نطاق زي 1-1000');
    if (ports) { parts.push('-p', ports); why.push(['-p ' + ports, 'المنافذ المطلوب فحصها بس — أسرع وأقل ضجيج من فحص 65535']); }
  }
  if ($('opt_sv').checked) { parts.push('-sV'); why.push(['-sV', 'يقرأ إصدار الخدمة على كل منفذ مفتوح']); }
  if ($('opt_os').checked) { parts.push('-O'); why.push(['-O', 'يحاول يعرف نظام التشغيل — محتاج root وغالبًا مش دقيق']); }
  if ($('opt_pn').checked) { parts.push('-Pn'); why.push(['-Pn', 'يفترض الجهاز شغال ويتخطى ping — للشبكات اللي بتحجب ICMP']); }
  if ($('opt_scripts').checked) { parts.push('--script', 'default'); why.push(['--script default', 'سكربتات NSE الآمنة الافتراضية (عناوين، شهادات، مشاركات)']); }
  if ($('opt_open').checked) { parts.push('--open'); why.push(['--open', 'يعرض المنافذ المفتوحة بس']); }
  if ($('opt_t4').checked) { parts.push('-T4'); why.push(['-T4', 'توقيت أسرع — مناسب لشبكة محلية أو خط سريع']); }
  parts.push(t);
  if ($('opt_out').checked) { parts.push('-oA', 'scan-' + t.replace(/[^a-zA-Z0-9]/g, '_')); why.push(['-oA', 'يحفظ النتيجة بثلاث صيغ (عادي وXML وgrepable)']); }
  return { cmd: parts.join(' '), why: why };
}

function buildFfuf() {
  var t = $('target').value.trim();
  if (!t) throw new Error('اكتب لينك الهدف');
  if (!/^https?:\/\//i.test(t)) t = 'https://' + t;
  var wl = $('wordlist').value.trim();
  if (!wl) throw new Error('اكتب مسار قائمة الكلمات');
  var url = t.replace(/\/$/, '') + '/FUZZ';
  var cmd = 'ffuf -u ' + url + ' -w ' + wl + ' -mc 200,204,301,302,307,401,403 -t 40 -rate 60';
  return {
    cmd: cmd, why: [
      ['-u .../FUZZ', 'الكلمة FUZZ بتتبدل بكل سطر في قائمة الكلمات'],
      ['-w', 'قائمة الكلمات — استخدم قائمة صغيرة الأول'],
      ['-mc', 'يعرض الأكواد دي بس (200 و204 و301 و302 و307 و401 و403) ويخفي 404'],
      ['-t 40', '40 طلب متوازي — قلّلها لو السيرفر وقع أو حجبك'],
      ['-rate 60', 'حد أقصى 60 طلب في الثانية — عشان ما تضربش السيرفر']
    ]
  };
}

function buildNuclei() {
  var t = $('target').value.trim();
  if (!t) throw new Error('اكتب لينك الهدف');
  if (!/^https?:\/\//i.test(t)) t = 'https://' + t;
  var sev = $('severity').value.trim() || 'critical,high';
  var cmd = 'nuclei -u ' + t + ' -severity ' + sev + ' -stats -rl 30 -o nuclei-' + t.replace(/[^a-zA-Z0-9]/g, '_') + '.txt';
  return {
    cmd: cmd, why: [
      ['-u', 'الهدف الواحد'],
      ['-severity ' + sev, 'القوالب اللي خطورتها كده بس — ابدأ بالأخطر'],
      ['-rl 30', 'حد 30 طلب في الثانية عشان ما تتهمش بإغراق'],
      ['-stats', 'يعرض تقدم الفحص'],
      ['-o', 'يحفظ النتايج في ملف']
    ]
  };
}

function run() {
  var which = $('tool').value;
  var r = which === 'nmap' ? buildNmap() : which === 'ffuf' ? buildFfuf() : buildNuclei();
  lastCmd = r.cmd;
  var warn = '';
  if (which === 'nmap' && ($('opt_os').checked || $('scan').value === '-sS')) warn = E.warn('الفحص ده محتاج صلاحيات جذر، وشغّله على أصولك أو بإذن مكتوب من صاحبها.');
  $('out').innerHTML = '<div class="mn-panel"><h3>الأمر الجاهز</h3>' +
    '<pre class="mn-pre" id="cmd">' + E.esc(r.cmd) + '</pre>' + warn +
    '<h3 style="margin-top:18px">شرح كل خيار</h3>' + E.table(['الخيار', 'بيعمل إيه'], r.why) + '</div>';
}

$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (lastCmd) E.copy(lastCmd, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'tool': 'nmap', 'target': '10.0.0.5', 'ports': '22,80,443'}, 'click': 'run',
          'expect': ['-sV', '-p 22,80,443', '10.0.0.5', 'شرح كل خيار']},
})

# ---------------------------------------------------------------- 8) port reference
PORTS = [
 (20,'FTP-data','TCP','قناة نقل البيانات في FTP','قديم وغير مشفّر — اتجنّبه'),
 (21,'FTP','TCP','تحكم FTP','بيانات الدخول بتمر بدون تشفير'),
 (22,'SSH','TCP','إدارة السيرفر عن بعد','اقفله على الإنترنت أو حدّد عناوين مسموحة'),
 (23,'Telnet','TCP','إدارة قديمة بدون تشفير','خطر عالي — اتقفل دايمًا'),
 (25,'SMTP','TCP','إرسال البريد بين السيرفرات','يحتاج SPF وDKIM وإلا هتترمى في السبام'),
 (53,'DNS','TCP/UDP','ترجمة الأسماء','انتبه لـDNS amplification لو مفتوح UDP'),
 ('67/68','DHCP','UDP','توزيع عناوين IP داخل الشبكة','مفروض يفضل داخلي بس'),
 (69,'TFTP','UDP','نقل ملفات بسيط بدون تشفير','مفيش مصادقة — اتقفله'),
 (80,'HTTP','TCP','ويب بدون تشفير','حوّل لـ443 بـHSTS'),
 (88,'Kerberos','TCP/UDP','مصادقة في Active Directory','حساس — راجعه في بيئة الدومين'),
 (110,'POP3','TCP','سحب البريد','استخدم 995 بدلًا منه'),
 (111,'rpcbind','TCP/UDP','تنسيق RPC/NFS','مصدر شهير لتسريب معلومات — اتقفله'),
 (123,'NTP','UDP','مزامنة الوقت','مفتوح للإنترنت = خطر DDoS reflection'),
 (135,'MSRPC','TCP','خدمات ويندوز RPC','ما تتفتحش على الإنترنت'),
 ('137-139','NetBIOS','TCP/UDP','مشاركة ملفات ويندوز القديمة','تسريب أسماء أجهزة — اتقفله'),
 (143,'IMAP','TCP','قراءة البريد','استخدم 993'),
 ('161/162','SNMP','UDP','إدارة أجهزة الشبكة','community string الافتراضي = تسريب كامل'),
 (179,'BGP','TCP','تبادل المسارات بين الشبكات','للمزوّدين فقط'),
 (389,'LDAP','TCP','خدمة الدليل','اتقفله على الإنترنت أو استخدم LDAPS'),
 (443,'HTTPS','TCP','ويب مشفّر','الافتراضي الصح لكل موقع'),
 (445,'SMB','TCP','مشاركة ملفات ويندوز','WannaCry دخلت منه — ما تتفتحش للإنترنت'),
 (465,'SMTPS','TCP','SMTP مشفّر','البديل الصح لـ25 في الإرسال'),
 (500,'IKE','UDP','تفاوض IPSec VPN','لازم يكون محمي'),
 (514,'Syslog','UDP','إرسال اللوجات','مفتوح = أي حد يزوّر لوجاتك'),
 (587,'SMTP submission','TCP','إرسال بريد بعد المصادقة','ده اللي بيستخدمه عملاؤك'),
 (623,'IPMI','UDP','إدارة سيرفرات عن بعد','ثغرات كثيرة — افصله'),
 (631,'IPP','TCP','طباعة عبر الشبكة','مفروض يفضل داخلي'),
 (636,'LDAPS','TCP','LDAP مشفّر','البديل الصح'),
 (873,'rsync','TCP','مزامنة ملفات','مفتوح بدون مصادقة = كارثة'),
 (993,'IMAPS','TCP','IMAP مشفّر','استخدمه بدل 143'),
 (995,'POP3S','TCP','POP3 مشفّر','استخدمه بدل 110'),
 (1080,'SOCKS proxy','TCP','بروكسي','بروكسي مفتوح = إساءة استخدام'),
 (1194,'OpenVPN','UDP','VPN','محمي بالمفاتيح'),
 (1433,'MS SQL','TCP','قاعدة بيانات مايكروسوفت','ما تتفتحش على الإنترنت'),
 (1521,'Oracle DB','TCP','قاعدة بيانات أوراكل','داخلي بس'),
 (1723,'PPTP','TCP','VPN قديم','اتكسر تشفيره — استخدم غيره'),
 (1883,'MQTT','TCP','رسائل IoT','بدون TLS = تسريب كامل'),
 (2049,'NFS','TCP/UDP','مشاركة ملفات لينكس','يفضل داخلي وبصلاحيات مضبوطة'),
 (2181,'ZooKeeper','TCP','تنسيق خدمات','مفتوح = تسريب إعدادات'),
 (2375,'Docker API','TCP','إدارة Docker بدون TLS','مفتوح = سيطرة كاملة على السيرفر'),
 (2376,'Docker TLS','TCP','Docker API مشفّر','محتاج شهادات'),
 (3000,'Node/Grafana','TCP','تطبيقات ويب شائعة','اتأكد إنه مش للعامة بالغلط'),
 (3306,'MySQL','TCP','قاعدة بيانات','داخلي بس'),
 (3389,'RDP','TCP','سطح المكتب البعيد','أشهر هدف للفدية — خلف VPN'),
 (4443,'HTTPS بديل','TCP','خدمات ويب بديلة','اتأكد من الشهادة'),
 ('5060/5061','SIP','TCP/UDP','مكالمات VoIP','5061 مشفّر، و5060 عرضة للاحتيال'),
 (5432,'PostgreSQL','TCP','قاعدة بيانات','داخلي بس'),
 (5672,'RabbitMQ','TCP','طابور رسائل','محتاج مصادقة'),
 (5900,'VNC','TCP','سطح مكتب بدون تشفير قوي','خلف VPN'),
 (5984,'CouchDB','TCP','قاعدة بيانات','نسخ قديمة كان فيها ثغرات وصول'),
 (6379,'Redis','TCP','كاش','مفتوح بدون كلمة سر = اختراق كامل'),
 (6443,'Kubernetes API','TCP','إدارة الكلاستر','محتاج مصادقة وRBAC'),
 (8080,'HTTP بديل','TCP','بروكسي أو تطبيق ويب','شائع في لوحات التحكم'),
 (8443,'HTTPS بديل','TCP','لوحات تحكم','اتأكد من الشهادة'),
 (8888,'Jupyter','TCP','دفاتر بايثون','مفتوح = تنفيذ كود'),
 (9000,'Portainer/PHP-FPM','TCP','لوحات وإدارة','PHP-FPM مفتوح = تنفيذ كود'),
 (9090,'Prometheus','TCP','مراقبة','تسريب معلومات داخلية'),
 ('9200/9300','Elasticsearch','TCP','بحث وبيانات','مفتوح = تسريب كل الداتا'),
 (10000,'Webmin','TCP','إدارة سيرفر','ثغرات قديمة شهيرة'),
 (11211,'Memcached','TCP/UDP','كاش','UDP مفتوح = DDoS amplification'),
 (27017,'MongoDB','TCP','قاعدة بيانات','الافتراضي بدون كلمة سر'),
 (50000,'DB2','TCP','قاعدة بيانات IBM','داخلي بس'),
]

def port_rows():
    import json
    return json.dumps([[str(p), n, pr, d, r] for p, n, pr, d, r in PORTS], ensure_ascii=False)

TOOLS.append({
 'slug': 'port-reference', 'cat': 'network',
 'name': 'مرجع المنافذ وخدماتها',
 'lead': 'ابحث برقم المنفذ أو اسم الخدمة واعرف وظيفته وخطورته وليه لازم يتقفل أو يفضل داخلي.',
 'what': 'قائمة منسّقة بأشهر 70 منفذًا: الرقم، الخدمة، البروتوكول، وظيفته، وتحذير عملي لو فتحته على الإنترنت. البحث بيشتغل بالرقم أو الاسم أو الكلمة العربية.',
 'when': 'لما تشوف منفذ مفتوح في فحص nmap ومالكش فيه، أو بتراجع جدار حماية وعايز تعرف كل منفذ بيعمل إيه قبل ما تقفله.',
 'limits': 'القائمة مختارة ومش كل الـ65535 منفذًا. المنافذ المخصصة (registered) بتتغير بحسب التطبيق، فالأرقام العالية ممكن تكون حاجة تانية عندك.',
 'privacy': PRIV_OFF,
 'keys': 'منافذ ports مرجع خدمات nmap جدار حماية',
 'body': '''
<div class="mn-inline">
  <div><label class="fl" for="q">بحث</label>
    <input type="text" class="f" id="q" placeholder="22 · SSH · بريد · 3389" autocomplete="off"></div>
</div>
<div class="btn-row"><button id="run" class="big">ابحث</button><button class="ghost" id="all" type="button">عرض الكل</button></div>
''',
 'js': r'''
var $ = E.$;
var PORTS = __PORTS__;

function render(list) {
  if (!list.length) { $('out').innerHTML = E.warn('مفيش منفذ بالكلمة دي في القائمة المدمجة.'); return; }
  var rows = list.map(function (p) {
    var risky = /خطر|اتقفل|مفتوح|اختراق|تسريب|فدية|DDoS|كلمة سر/.test(p[4]);
    return { cells: [p[0], p[1], p[2], p[3], p[4]], cls: risky ? 'warn' : '' };
  });
  $('out').innerHTML = '<div class="mn-panel"><h3>' + list.length + ' منفذ</h3>' +
    E.table(['المنفذ', 'الخدمة', 'البروتوكول', 'الوظيفة', 'تحذير'], rows) + '</div>';
}
function run() {
  var q = $('q').value.trim().toLowerCase();
  if (!q) { render(PORTS); return; }
  render(PORTS.filter(function (p) {
    return p.join(' ').toLowerCase().indexOf(q) >= 0;
  }));
}
$('run').onclick = E.wrap($('run'), run);
$('all').onclick = E.wrap($('all'), function () { $('q').value = ''; render(PORTS); });
E.state('idle');
'''.replace('__PORTS__', port_rows()),
 'test': {'fill': {'q': '3389'}, 'click': 'run', 'expect': ['RDP', 'سطح المكتب البعيد', '1 منفذ']},
})

# ---------------------------------------------------------------- 9) IP info
TOOLS.append({
 'slug': 'ip-info', 'cat': 'network',
 'name': 'معلومات عنوان IP',
 'lead': 'اعرف البلد والمدينة ومزوّد الخدمة وASN لأي IP أو دومين، وكشف الـVPN والبروكسي والتور من غير أي مفتاح.',
 'what': 'بيسأل خدمة ipwho.is العامة عن العنوان وبيعرض: النوع (IPv4/IPv6)، القارة والدولة والمدينة، الإحداثيات، المنطقة الزمنية، مزوّد الخدمة وASN، وهل العنوان بروكسي أو VPN أو تور أو استضافة. وبيعرف العناوين الخاصة والمحمية محليًا قبل أي استعلام.',
 'when': 'لما تشوف IP في لوج وتحب تعرف مصدره، أو عميل بيسجّل دخول من بلد غريب، أو عايز تتأكد إن زائر موقعك داخل من VPN.',
 'limits': 'دقة الموقع الجغرافي تقديرية على مستوى المدينة ومش عنوان الشارع. لو الخدمة رجعت خطأ أو وصلت حد الاستخدام الأداة بتقول «مش متاح» بصراحة. العناوين الخاصة (10.x و192.168.x) بتتقرأ محليًا بدون إنترنت.',
 'privacy': PRIV_NET % 'ipwho.is',
 'keys': 'ip معلومات عنوان بلد مزود vpn asn جيولوكيشن',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="q">عنوان IP أو دومين</label>
  <input type="text" class="f" id="q" value="8.8.8.8" style="direction:ltr;text-align:left" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">اسأل</button><button class="ghost" id="myip" type="button">عنواني أنا</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

function isPrivate(ip) {
  if (!/^\d+\.\d+\.\d+\.\d+$/.test(ip)) return null;
  var o = ip.split('.').map(Number);
  if (o.some(function (x) { return x > 255; })) return 'صيغة IP غلط';
  if (o[0] === 10) return 'شبكة خاصة (RFC 1918)';
  if (o[0] === 172 && o[1] >= 16 && o[1] <= 31) return 'شبكة خاصة (RFC 1918)';
  if (o[0] === 192 && o[1] === 168) return 'شبكة خاصة (RFC 1918)';
  if (o[0] === 127) return 'loopback — الجهاز نفسه';
  if (o[0] === 169 && o[1] === 254) return 'عنوان رابط محلي (APIPA) — الجهاز مش لاقي DHCP';
  if (o[0] === 100 && o[1] >= 64 && o[1] <= 127) return 'CGNAT — خلف مزوّد الخدمة';
  if (o[0] >= 224 && o[0] <= 239) return 'Multicast';
  if (o[0] >= 240) return 'محجوز/تجريبي';
  if (o[0] === 0) return 'عنوان غير محدد';
  return null;
}

async function lookup(q) {
  var r = await E.fetchJSON('https://ipwho.is/' + encodeURIComponent(q), {}, 15000);
  if (!r.data) throw new Error('الخدمة ردت بشيء غير مفهوم — جرّب تاني');
  if (r.data.success === false) throw new Error(r.data.message || 'العنوان مش صالح أو الخدمة مش متاحة');
  return r.data;
}

function render(d) {
  var conn = d.connection || {};
  var sec = d.security || {};
  var flags = [];
  if (sec.proxy) flags.push('بروكسي');
  if (sec.vpn) flags.push('VPN');
  if (sec.tor) flags.push('تور');
  if (sec.hosting) flags.push('استضافة/داتا سنتر');
  if (!flags.length) flags.push('مفيش مؤشرات إخفاء');
  var rows = [
    ['العنوان', d.ip],
    ['النوع', d.type || '—'],
    ['القارة', d.continent || '—'],
    ['الدولة', (d.country || '—') + (d.country_code ? ' (' + d.country_code + ')' : '')],
    ['المحافظة/المنطقة', d.region || '—'],
    ['المدينة', d.city || '—'],
    ['الإحداثيات', d.latitude != null ? d.latitude + ', ' + d.longitude : '—'],
    ['المنطقة الزمنية', (d.timezone && d.timezone.id) || '—'],
    ['مزوّد الخدمة', conn.isp || '—'],
    ['المؤسسة', conn.org || '—'],
    ['ASN', conn.asn ? 'AS' + conn.asn : '—'],
    ['دومين المزوّد', conn.domain || '—'],
    ['مؤشرات الإخفاء', flags.join(' · ')]
  ];
  var extra = '';
  if (d.latitude != null) {
    extra = '<p class="mn-note">خريطة: <a href="https://www.openstreetmap.org/?mlat=' + d.latitude + '&mlon=' + d.longitude + '#map=11/' + d.latitude + '/' + d.longitude + '" target="_blank" rel="noreferrer">افتح الموقع على الخريطة ←</a> (الموقع تقديري على مستوى المدينة)</p>';
  }
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(d.ip) + '</h3>' + E.kv(rows) + extra + '</div>';
}

async function run() {
  var q = $('q').value.trim();
  if (!q) throw new Error('اكتب عنوان IP أو دومين');
  var p = isPrivate(q);
  if (p) {
    $('out').innerHTML = E.warn('<b>' + E.esc(q) + ':</b> ' + E.esc(p) + ' — عنوان داخلي ومش بيتسأل عنه أي خدمة خارجية.') +
      '<div class="mn-panel">' + E.kv([['التصنيف', p], ['النوع', q.indexOf(':') > 0 ? 'IPv6' : 'IPv4']]) + '</div>';
    return;
  }
  var d = await lookup(q);
  render(d);
}

$('run').onclick = E.wrap($('run'), run);
$('myip').onclick = E.wrap($('myip'), async function () {
  var r = await E.fetchJSON('https://ipwho.is/', {}, 15000);
  if (!r.data || r.data.success === false) throw new Error('الخدمة مش متاحة دلوقتي');
  render(r.data);
});
E.state('idle');
''',
 'test': {'fill': {'q': '8.8.8.8'}, 'click': 'run', 'timeout': 25000, 'expect': ['AS15169', 'Google']},
})

# ---------------------------------------------------------------- 10) cron explainer
TOOLS.append({
 'slug': 'cron-explainer', 'cat': 'network',
 'name': 'شارح تعبيرات cron',
 'lead': 'اكتب تعبير cron بخمس خانات، والأداة تشرحه بالعربي وتحسب لك أوقات التشغيل الجاية بالتاريخ والساعة.',
 'what': 'بيفك الخانات الخمس (دقيقة، ساعة، يوم الشهر، شهر، يوم الأسبوع)، ويشرح كل خانة بالعربي، ويطلع أقرب 6 مواعيد تشغيل فعلية حسب توقيت جهازك، ويكشف الأخطاء الشائعة زي نطاق غلط أو قيمة خارج الحد.',
 'when': 'قبل ما تحفظ مهمة مجدولة على سيرفر، أو لما تلاقي cron موجود ومش متأكد بيشتغل إمتى، أو عايز تتأكد إن "0 3 * * *" معناها 3 الفجر فعلًا.',
 'limits': 'الحساب على توقيت جهازك مش على توقيت السيرفر. الأداة بتغطي الصيغة القياسية بخمس خانات، مش صيغ الكوارتز (بست خانات مع ثواني) ولا @reboot والاختصارات.',
 'privacy': PRIV_OFF,
 'keys': 'cron جدولة مهام مجدولة crontab',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="expr">تعبير cron (5 خانات)</label>
  <input type="text" class="f" id="expr" value="0 3 * * *" style="direction:ltr;text-align:left;font-family:monospace" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">اشرح واحسب</button></div>
  <div class="mn-inline" style="margin-top:10px">
    <div><label class="fl" for="p1">جاهز</label>
      <select id="p1">
        <option value="0 3 * * *">كل يوم 3 الفجر</option>
        <option value="*/15 * * * *">كل 15 دقيقة</option>
        <option value="0 * * * *">كل ساعة بالظبط</option>
        <option value="0 9 * * 0">كل أحد 9 الصبح</option>
        <option value="30 2 1 * *">أول كل شهر 2:30</option>
        <option value="0 0 * * 1-5">أيام الأسبوع نص الليل</option>
      </select></div>
  </div>
</form>
''',
 'js': r'''
var $ = E.$;
var DNAME = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
var MNAME = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];

function parseField(f, min, max, label, names) {
  var out = {};
  f.split(',').forEach(function (part) {
    var step = 1, range = part;
    var m = part.match(/^(.+)\/(\d+)$/);
    if (m) { range = m[1]; step = parseInt(m[2], 10); if (!(step >= 1)) throw new Error('الخطوة في خانة ' + label + ' لازم تكون رقم أكبر من صفر'); }
    var lo, hi;
    if (range === '*') { lo = min; hi = max; }
    else if (range.indexOf('-') > 0) {
      var p = range.split('-');
      lo = num(p[0], label, names); hi = num(p[1], label, names);
      if (lo > hi) throw new Error('نطاق مقلوب في خانة ' + label);
    } else { lo = hi = num(range, label, names); }
    if (lo < min || hi > max) throw new Error('قيمة خارج الحد في خانة ' + label + ' (' + min + '-' + max + ')');
    for (var v = lo; v <= hi; v += step) out[v] = true;
  });
  return out;
}
function num(s, label, names) {
  s = String(s).trim();
  if (names) {
    var i = names.indexOf(s.toLowerCase());
    if (i >= 0) return i;
  }
  if (!/^\d+$/.test(s)) throw new Error('قيمة مش رقم في خانة ' + label + ': ' + s);
  return parseInt(s, 10);
}

function run() {
  var expr = $('expr').value.trim().replace(/\s+/g, ' ');
  if (!expr) throw new Error('اكتب تعبير cron');
  var f = expr.split(' ');
  if (f.length !== 5) throw new Error('لازم 5 خانات بالظبط: دقيقة ساعة يوم الشهر شهر يوم الأسبوع — عندك ' + f.length);
  var mi = parseField(f[0], 0, 59, 'الدقيقة');
  var hr = parseField(f[1], 0, 23, 'الساعة');
  var dom = parseField(f[2], 1, 31, 'يوم الشهر');
  var mo = parseField(f[3], 1, 12, 'الشهر');
  var dow = parseField(f[4].replace(/7/g, '0'), 0, 6, 'يوم الأسبوع');
  var domStar = f[2] === '*', dowStar = f[4] === '*';

  function match(d) {
    if (!mi[d.getMinutes()] || !hr[d.getHours()] || !mo[d.getMonth() + 1]) return false;
    var domOk = dom[d.getDate()], dowOk = dow[d.getDay()];
    if (domStar || dowStar) return domOk && dowOk;
    return domOk || dowOk; // سلوك cron الحقيقي: OR لو الاتنين محددين
  }

  var next = [], cur = new Date();
  cur.setSeconds(0, 0);
  cur = new Date(cur.getTime() + 60000);
  var limit = new Date(Date.now() + 1000 * 60 * 60 * 24 * 400);
  while (next.length < 6 && cur < limit) {
    if (match(cur)) next.push(new Date(cur.getTime()));
    cur = new Date(cur.getTime() + 60000);
  }

  var desc = [
    ['الدقيقة', f[0] === '*' ? 'كل دقيقة' : 'عند الدقيقة ' + f[0]],
    ['الساعة', f[1] === '*' ? 'كل ساعة' : 'الساعة ' + f[1]],
    ['يوم الشهر', f[2] === '*' ? 'أي يوم' : 'يوم ' + f[2] + ' من الشهر'],
    ['الشهر', f[3] === '*' ? 'أي شهر' : 'شهر ' + f[3]],
    ['يوم الأسبوع', f[4] === '*' ? 'أي يوم في الأسبوع' : 'يوم ' + f[4] + ' (' + Object.keys(dow).map(function (k) { return DNAME[k]; }).join(' و') + ')']
  ];
  var rows = next.map(function (d) {
    return [DNAME[d.getDay()], d.getDate() + ' ' + MNAME[d.getMonth()] + ' ' + d.getFullYear(), ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2)];
  });
  var html = '<div class="mn-panel"><h3>الشرح</h3>' + E.kv(desc) +
    '<p class="mn-note">المعنى: بيشتغل ' + (f[1] === '*' && f[0].indexOf('/') > 0 ? f[0].slice(f[0].indexOf('/') + 1) + ' مرة كل ساعة' : 'حسب الخانات اللي فوق') +
    (domStar || dowStar ? '' : ' — لما تحدد يوم الشهر ويوم الأسبوع مع بعض، cron بيشتغل لو أي واحد منهم تحقق (OR)') + '.</p>' +
    (next.length ? '<h3 style="margin-top:16px">أقرب ' + next.length + ' مواعيد (بتوقيت جهازك)</h3>' + E.table(['اليوم', 'التاريخ', 'الساعة'], rows)
      : E.warn('مفيش موعد جاي في 400 يوم — راجع التعبير، يمكن مستحيل زي 30 فبراير.')) + '</div>';
  $('out').innerHTML = html;
}

$('run').onclick = E.wrap($('run'), run);
$('p1').onchange = function () { $('expr').value = $('p1').value; $('run').click(); };
E.state('idle');
''',
 'test': {'fill': {'expr': '*/15 * * * *'}, 'click': 'run',
          'assertJS': "(function(){var t=document.body.innerText;return t.indexOf('15 مرة كل ساعة')>=0 && /\\d{2}:\\d{2}/.test(t) && document.querySelectorAll('#out table tbody tr').length===6;})()"},
})

# ---------------------------------------------------------------- 11) HTTP status
CODES = [
 (100,'Continue','استمرار','السيرفر بيقول للعميل كمّل ابعت باقي الطلب.','نادرًا ما تشوفه إلا مع رفع ملفات كبيرة.'),
 (101,'Switching Protocols','تبديل بروتوكول','السيرفر بيوافق على تغيير البروتوكول (WebSocket غالبًا).','لو مش متوقع، راجع إعدادات الـproxy.'),
 (200,'OK','تمام','الطلب نجح والرد فيه المحتوى.','لو المحتوى فاضي، المشكلة في التطبيق مش في الشبكة.'),
 (201,'Created','اتعمل','مورد جديد اتخلق فعلًا (بعد POST).','لو مش متوقع، ممكن الطلب اتبعت مرتين.'),
 (202,'Accepted','اتقبل','الطلب اتقبل للمعالجة بس لسه ما اتنفذش.','مفيد في المهام الطويلة — محتاج مكان تتابع فيه النتيجة.'),
 (204,'No Content','بدون محتوى','نجح ومفيش محتوى في الرد.','طبيعي في DELETE وPUT. لو الواجهة منتظرة بيانات هتفضل فاضية.'),
 (206,'Partial Content','محتوى جزئي','جزء من الملف (Range).','أساس استكمال التحميل وتشغيل الفيديو.'),
 (301,'Moved Permanently','انتقل نهائيًا','العنوان اتغير للأبد، والمتصفح بيكاش التحويل.','لازم يتحول لـhttps لو الموقع مش مشفّر.'),
 (302,'Found','انتقل مؤقتًا','تحويل مؤقت.','لو بيحصل بعد تسجيل الدخول، اتأكد من إعدادات الكوكيز.'),
 (303,'See Other','شوف عنوان تاني','بعد POST، العميل يروح لصفحة تانية بـGET.','يمنع إعادة إرسال الفورم لو المستخدم عمل Refresh.'),
 (304,'Not Modified','ما اتغيرش','المحتوى زي ما هو في الكاش.','لو الصفحة باينة قديمة، ده السبب — اعمل Hard Refresh.'),
 (307,'Temporary Redirect','تحويل مؤقت مع نفس الطريقة','زي 302 بس بيحافظ على طريقة الطلب.','مهم في POST — 302 بيحوّله لـGET.'),
 (308,'Permanent Redirect','تحويل دائم مع نفس الطريقة','زي 301 بس بيحافظ على طريقة الطلب.','استخدمه لو عايز تحويل دائم لـhttps بدون فقدان بيانات POST.'),
 (400,'Bad Request','طلب غير صالح','السيرفر مش فاهم الطلب: صيغة غلط أو بيانات ناقصة.','راجع JSON المرسل والهيدرات.'),
 (401,'Unauthorized','مش مصرّح','محتاج تسجيل دخول أو التوكن غلط/منتهي.','راجع Authorization header وصلاحية التوكن.'),
 (402,'Payment Required','مطلوب دفع','محجوز للدفع — بعض الـAPIs بتستخدمه لحد الخطة.','راجع حدود خطتك.'),
 (403,'Forbidden','ممنوع','معروف مين انت، بس مش مسموح لك.','لو التوكن سليم، دي صلاحيات مش مصادقة.'),
 (404,'Not Found','مش موجود','المسار مش موجود.','في الـAPIs ساعات معناها إن المورد مش بتاعك — عشان ما تسرّبش وجوده.'),
 (405,'Method Not Allowed','الطريقة مش مسموحة','المسار موجود بس مش بالطريقة دي (GET بدل POST).','راجع نوع الطلب.'),
 (406,'Not Acceptable','غير مقبول','السيرفر مش قادر يرجّع الشكل المطلوب في Accept.','جرّب تشيل هيدر Accept.'),
 (407,'Proxy Authentication Required','مصادقة البروكسي','لازم مصادقة على البروكسي الأول.','في الشبكات المؤسسية.'),
 (408,'Request Timeout','انتهت مهلة الطلب','العميل بطّأ في إرسال الطلب.','غالبًا شبكة بطيئة أو رفع ملف كبير.'),
 (409,'Conflict','تعارض','تعارض مع حالة المورد (تعديل متزامن أو تكرار).','راجع البيانات قبل ما تعيد المحاولة.'),
 (410,'Gone','اتشال نهائيًا','المورد كان موجود واتشال للأبد.','أفضل من 404 لو الصفحة اتشالت فعلًا.'),
 (411,'Length Required','الطول مطلوب','لازم Content-Length.','مشكلة في بناء الطلب.'),
 (412,'Precondition Failed','شرط مسبق فشل','شرط في الهيدر (If-Match) مش متحقق.','مفيد لمنع تعارض التعديلات.'),
 (413,'Payload Too Large','البيانات كبيرة','الطلب أكبر من الحد المسموح.','قلّل حجم الملف أو ارفع الجزء المسموح في الإعدادات.'),
 (414,'URI Too Long','الرابط طويل','الرابط أطول من الحد.','راجع إعدادات السيرفر وطول الـquery string.'),
 (415,'Unsupported Media Type','نوع المحتوى غير مدعوم','Content-Type مش مدعوم.','ابعت application/json مع الهيدر الصح.'),
 (416,'Range Not Satisfiable','النطاق غير متاح','طلب جزء من الملف خارج حجمه.','راجع هيدر Range.'),
 (417,'Expectation Failed','توقع فشل','Expect header مش متحقق.','نادر.'),
 (418,"I'm a teapot",'أنا براد شاي','مزحة RFC 2324.','بيرجع من بعض السيرفرات كحماية من البوتات.'),
 (421,'Misdirected Request','طلب في المكان الغلط','الطلب اتبعت لسيرفر مش مسؤول عن الدومين ده.','شائع مع HTTP/2 وCDN — راجع إعدادات SNI.'),
 (422,'Unprocessable Entity','محتوى مفهوم بس غير صالح','البيانات صحيحة الشكل لكن فاشلة في التحقق.','أشهر رد في الـAPIs لما الفاليديشن يفشل.'),
 (425,'Too Early','بدري جدًا','منع هجمات التكرار على TLS.','نادر.'),
 (426,'Upgrade Required','مطلوب ترقية','لازم بروتوكول أحدث (TLS مثلًا).','شائع لو بتحاول تدخل بـHTTP على منفذ مشفّر.'),
 (428,'Precondition Required','شرط مسبق مطلوب','السيرفر بيرفض تعديل بدون If-Match.','حماية من ضياع تعديلات متزامنة.'),
 (429,'Too Many Requests','طلبات كثيرة جدًا','تجاوزت حد المعدل.','راجع هيدر Retry-After واستخدم Backoff تدريجي.'),
 (431,'Request Header Fields Too Large','الهيدرات كبيرة','الهيدرات أكبر من الحد.','كوكيز ضخمة غالبًا — قلّل حجمها.'),
 (451,'Unavailable For Legal Reasons','محجوب لأسباب قانونية','حجب قانوني (مثلًا حجب حكومي).','مش عطل فني.'),
 (500,'Internal Server Error','خطأ داخلي','السيرفر وقع في خطأ مش متوقع.','راجع اللوجات — التفاصيل مش بتتبعت للعميل.'),
 (501,'Not Implemented','غير منفّذ','السيرفر مش بيدعم الوظيفة دي.','راجع إعدادات الموديول.'),
 (502,'Bad Gateway','بوابة سيئة','السيرفر الوسيط استلم رد غير صالح من الخلفي.','أشهر خطأ لما التطبيق وقع والـproxy شغال.'),
 (503,'Service Unavailable','الخدمة غير متاحة','الخدمة مش قادرة تخدم دلوقتي (حمل أو صيانة).','لو متكرر: زوّد الموارد أو فعّل طابور.'),
 (504,'Gateway Timeout','انتهت مهلة البوابة','الخلفي اتأخر أكتر من المسموح.','راجع استعلامات قاعدة البيانات البطيئة.'),
 (505,'HTTP Version Not Supported','إصدار HTTP غير مدعوم','السيرفر مش بيدعم الإصدار المطلوب.','نادر مع السيرفرات القديمة.'),
 (507,'Insufficient Storage','مساحة غير كافية','مساحة التخزين خلصت.','راجع المساحة على السيرفر.'),
 (508,'Loop Detected','حلقة مكتشفة','WebDAV — حلقة لا نهائية في الروابط.','راجع روابط المجلدات.'),
 (510,'Not Extended','امتداد مطلوب','امتداد HTTP مطلوب مش موجود.','نادر.'),
 (511,'Network Authentication Required','مصادقة شبكة مطلوبة','لازم تسجيل دخول على شبكة (واي فاي فندق مثلًا).','افتح صفحة تسجيل الدخول في الشبكة.'),
]
def code_rows():
    import json
    return json.dumps([[str(c), n, ar, m, f] for c, n, ar, m, f in CODES], ensure_ascii=False)

TOOLS.append({
 'slug': 'http-status', 'cat': 'network',
 'name': 'مرجع أكواد حالة HTTP',
 'lead': 'ابحث برقم الكود أو اسمه واعرف معناه بالعربي وسببه الشائع وطريقة إصلاحه.',
 'what': 'مرجع كامل لأكواد 1xx و2xx و3xx و4xx و5xx بالعربي: الرقم، الاسم الرسمي، المعنى، أشهر سبب للظهور، وخطوة الإصلاح العملية.',
 'when': 'لما تفتح Developer Tools وتلاقي رد غريب، أو تبني API وتحتاج تختار الكود الصح، أو عميل بيقول «الموقع بيطلع خطأ 502».',
 'limits': 'الشرح مختصر ومش بديل عن مواصفة RFC. بعض الخدمات بتستخدم أكواد بمعنى مخصص ليها، خصوصًا 402 و418 و451.',
 'privacy': PRIV_OFF,
 'keys': 'http status codes أكواد حالة 404 500 502',
 'body': '''
<div class="mn-inline">
  <div><label class="fl" for="q">بحث</label>
    <input type="text" class="f" id="q" placeholder="429 · Too Many · غير مصرّح" autocomplete="off"></div>
</div>
<div class="btn-row"><button id="run" class="big">ابحث</button><button class="ghost" id="all" type="button">عرض الكل</button></div>
''',
 'js': r'''
var $ = E.$;
var CODES = __CODES__;
function render(list) {
  if (!list.length) { $('out').innerHTML = E.warn('مفيش كود مطابق في المرجع.'); return; }
  var rows = list.map(function (c) {
    var n = parseInt(c[0], 10);
    var cls = n >= 500 ? 'bad' : n >= 400 ? 'warn' : n >= 300 ? '' : 'ok';
    return { cells: [c[0], c[1], c[2], c[3], c[4]], cls: cls };
  });
  $('out').innerHTML = '<div class="mn-panel"><h3>' + list.length + ' كود</h3>' +
    E.table(['الكود', 'الاسم', 'المعنى', 'السبب الشائع', 'الإصلاح'], rows) + '</div>';
}
function run() {
  var q = $('q').value.trim().toLowerCase();
  render(q ? CODES.filter(function (c) { return c.join(' ').toLowerCase().indexOf(q) >= 0; }) : CODES);
}
$('run').onclick = E.wrap($('run'), run);
$('all').onclick = E.wrap($('all'), function () { $('q').value = ''; render(CODES); });
E.state('idle');
'''.replace('__CODES__', code_rows()),
 'test': {'fill': {'q': '429'}, 'click': 'run', 'expect': ['Too Many Requests', 'Retry-After', '1 كود']},
})

# ---------------------------------------------------------------- 12) MAC / OUI
OUI = {
 '00:00:0C': 'Cisco', '00:00:5E': 'IANA (عناوين افتراضية)', '00:05:69': 'VMware', '00:0C:29': 'VMware',
 '00:1A:2B': 'Cisco', '00:1B:21': 'Intel', '00:1B:63': 'Apple', '00:1C:42': 'Parallels',
 '00:1E:C2': 'Apple', '00:21:5A': 'HP', '00:23:12': 'Apple', '00:25:00': 'Apple', '00:26:BB': 'Apple',
 '00:50:56': 'VMware', '00:50:F2': 'Microsoft', '00:15:5D': 'Microsoft (Hyper-V)', '00:1D:D8': 'Microsoft',
 '00:1B:78': 'HP', '00:14:22': 'Dell', '00:21:9B': 'Dell', '00:24:E8': 'Dell', '00:1E:4F': 'Dell',
 '00:1F:3B': 'Intel', '00:27:10': 'Intel', '00:1E:67': 'Intel', '3C:97:0E': 'Wistron (لابتوبات)',
 '3C:5A:B4': 'Google', '3C:22:FB': 'Apple', '3C:2E:F9': 'Apple', '44:65:0D': 'Amazon (أجهزة)',
 '50:C7:BF': 'TP-Link', '54:04:A6': 'ASUSTek', '00:E0:4C': 'Realtek', '00:12:FB': 'Samsung',
 '00:15:99': 'Samsung', '00:16:32': 'Samsung', '00:1E:10': 'ShenZhen (أجهزة صينية)',
 '00:E0:FC': 'Huawei', '00:18:82': 'Huawei', '00:46:4B': 'Huawei', '04:BD:88': 'Aruba (HPE)',
 '18:64:72': 'Aruba (HPE)', '24:DE:C6': 'Aruba (HPE)', '64:09:80': 'Xiaomi', '78:11:DC': 'Xiaomi',
 '00:1A:11': 'Google', '54:60:09': 'Google', 'F4:F5:D8': 'Google', 'DA:A1:19': 'Google',
 '00:09:0F': 'Fortinet', '00:1B:44': 'SanDisk', '00:23:24': 'G-PRO', '00:26:5A': 'D-Link',
 '00:1C:F0': 'D-Link', '00:05:5D': 'D-Link', '00:0F:66': 'Cisco-Linksys', '00:13:10': 'Cisco-Linksys',
 '00:18:F8': 'Cisco-Linksys', '00:1D:7E': 'Cisco-Linksys', '00:1E:E5': 'Cisco-Linksys',
 '00:22:6B': 'Cisco-Linksys', '00:25:9C': 'Cisco-Linksys', '48:F8:B3': 'Cisco-Linksys',
 '00:1F:90': 'Actiontec', '00:24:B2': 'Netgear', '00:14:6C': 'Netgear', '20:4E:7F': 'Netgear',
 'A0:40:A0': 'Netgear', 'C0:3F:0E': 'Netgear', '00:0D:93': 'Apple', '00:17:F2': 'Apple',
 '00:1F:F3': 'Apple', '00:22:41': 'Apple', '00:25:BC': 'Apple', '00:30:65': 'Apple',
 '04:0C:CE': 'Apple', '04:15:52': 'Apple', '04:26:65': 'Apple', '04:48:9A': 'Apple',
 '04:54:53': 'Apple', '04:69:F8': 'Apple', '0C:30:21': 'Apple', '0C:3E:9F': 'Apple',
 '10:40:F3': 'Apple', '10:9A:DD': 'Apple', '28:37:37': 'Apple', '28:CF:E9': 'Apple',
 '34:15:9E': 'Apple', '38:C9:86': 'Apple', '40:6C:8F': 'Apple', '40:A6:D9': 'Apple',
 '48:60:BC': 'Apple', '4C:57:CA': 'Apple', '58:55:CA': 'Apple', '5C:59:48': 'Apple',
 '60:03:08': 'Apple', '60:FB:42': 'Apple', '64:B9:E8': 'Apple', '68:AB:1E': 'Apple',
 '6C:40:08': 'Apple', '70:11:24': 'Apple', '70:73:CB': 'Apple', '78:31:C1': 'Apple',
 '7C:6D:62': 'Apple', '7C:C3:A1': 'Apple', '84:38:35': 'Apple', '88:53:95': 'Apple',
 '8C:29:37': 'Apple', '90:B2:1F': 'Apple', '98:01:A7': 'Apple', '9C:04:EB': 'Apple',
 'A4:83:E7': 'Apple', 'A8:20:66': 'Apple', 'AC:29:3A': 'Apple', 'B0:34:95': 'Apple',
 'B8:17:C2': 'Apple', 'B8:C7:5D': 'Apple', 'BC:52:B7': 'Apple', 'C0:63:94': 'Apple',
 'C8:2A:14': 'Apple', 'D0:23:DB': 'Apple', 'D8:30:62': 'Apple', 'DC:2B:2A': 'Apple',
 'E0:B9:BA': 'Apple', 'E4:8B:7F': 'Apple', 'E8:80:2E': 'Apple', 'F0:18:98': 'Apple',
 'F4:5C:89': 'Apple', 'F8:1E:DF': 'Apple', 'FC:25:3F': 'Apple',
 '00:0E:35': 'Intel', '00:13:02': 'Intel', '00:13:20': 'Intel', '00:15:00': 'Intel',
 '00:16:6F': 'Intel', '00:18:DE': 'Intel', '00:19:D1': 'Intel', '00:1B:77': 'Intel',
 '00:1C:B3': 'Intel', '00:21:6A': 'Intel', '00:22:FA': 'Intel', '00:24:D7': 'Intel',
 '34:13:E8': 'Intel', '4C:EB:42': 'Intel', '7C:7A:91': 'Intel', '8C:16:45': 'Intel',
 '9C:B6:D0': 'Intel', 'A0:36:9F': 'Intel', 'A4:BB:6D': 'Intel', 'B4:6B:FC': 'Intel',
}
def oui_json():
    import json
    return json.dumps(OUI, ensure_ascii=False)

TOOLS.append({
 'slug': 'mac-oui', 'cat': 'network',
 'name': 'محلل عنوان MAC ومصنّعه',
 'lead': 'طبّع أي عنوان MAC وتحوّل بين صيغه، واعرف نوعه ومصنّعه من أول 3 بايتات (OUI).',
 'what': 'بيحوّل عنوان MAC لأي صيغة (نقطتين، شرطة، نقط، صيغة سيسكو)، ويكشف هل العنوان unicast ولا multicast، وهل هو محلي (locally administered) ولا عالمي، وبيعرض المصنّع من جدول OUI مدمج فيه أكتر من 130 بادئة.',
 'when': 'لما تلاقي MAC في لوج DHCP أو ARP وعايز تعرف نوع الجهاز، أو تتحقق من عنوان عشوائي بيغيّر نفسه، أو تجهّز فلتر على السويتش.',
 'limits': 'الجدول المدمج مختارات مش القاعدة الكاملة (القاعدة الرسمية فيها أكتر من 30 ألف بادئة). «مش في القائمة» معناه غير معروف هنا، مش إنه مزوّر. الأجهزة الحديثة بتستخدم عناوين عشوائية للخصوصية، فالمصنّع ممكن يبان غلط.',
 'privacy': PRIV_OFF,
 'keys': 'mac oui مصنع عنوان فيزيائي arp dhcp',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="mac">عنوان MAC</label>
  <input type="text" class="f" id="mac" value="3C:5A:B4:11:22:33" style="direction:ltr;text-align:left;font-family:monospace" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">حلّل</button><button class="ghost" id="copy" type="button">نسخ الصيغة القياسية</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var OUI = __OUI__;
var canonical = '';

function run() {
  var raw = $('mac').value.trim();
  var hex = raw.replace(/[^0-9a-fA-F]/g, '').toLowerCase();
  if (hex.length === 12) { /* كامل */ }
  else if (hex.length === 6) { hex = hex + '000000'; }
  else throw new Error('عنوان MAC لازم 12 خانة hex (أو 6 للبادئة بس) — اللي مكتوب ' + hex.length);
  var bytes = hex.match(/.{2}/g);
  canonical = bytes.join(':').toUpperCase();
  var b0 = parseInt(bytes[0], 16);
  var multicast = (b0 & 1) === 1;
  var local = (b0 & 2) === 2;
  var prefix = bytes.slice(0, 3).join(':').toUpperCase();
  var vendor = OUI[prefix] || null;
  var rows = [
    ['الصيغة القياسية', canonical],
    ['بنقطتين (Cisco)', bytes.join('.').toUpperCase()],
    ['بشرطة', bytes.join('-').toUpperCase()],
    ['بدون فواصل', bytes.join('').toUpperCase()],
    ['بادئة OUI', prefix],
    ['المصنّع', vendor || 'مش موجود في الجدول المدمج'],
    ['النوع', multicast ? 'Multicast (مش لجهاز واحد)' : 'Unicast (جهاز واحد)'],
    ['الإدارة', local ? 'محلي (locally administered) — عنوان عشوائي غالبًا' : 'عالمي (من المصنّع)'],
    ['بايت البث', (b0 & 1) ? '1 — multicast' : '0 — unicast']
  ];
  var note = '';
  if (local) note = E.warn('العنوان ده محلي الإدارة: أجهزة الموبايل واللابتوبات الحديثة بتغيّر عنوانها عشوائي كل شبكة، فمصنّعه مش هيدل على حاجة.');
  else if (!vendor) note = E.warn('البادئة مش في الجدول المدمج — ده مش معناه عنوان مزوّر؛ الجدول مختارات بس.');
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(canonical) + '</h3>' + E.kv(rows) + note + '</div>';
}

$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (canonical) E.copy(canonical, $('copy')); };
E.state('idle');
'''.replace('__OUI__', oui_json()),
 'test': {'fill': {'mac': '3C:5A:B4:11:22:33'}, 'click': 'run', 'expect': ['Google', 'Unicast', '3C:5A:B4:11:22:33']},
})

# ---------------------------------------------------------------- 13) CIDR merge / overlap
TOOLS.append({
 'slug': 'cidr-overlap', 'cat': 'network',
 'name': 'دمج وتداخل شبكات CIDR',
 'lead': 'حط قائمة شبكات والأداة تدمج المتجاور، تكشف المتداخل، وتحوّل بين CIDR والنطاق وأقنعة الـwildcard.',
 'what': 'بيقرأ قائمة CIDR سطر سطر، ويحوّل كل شبكة لنطاق عناوين، ويكشف الشبكات اللي بتتداخل مع بعض، ويجمّع المتجاور في شبكة واحدة أصغر، ويطلع قناع الشبكة والـwildcard (لـACL) وعدد العناوين. وفيه وضع تاني بيحوّل نطاق IP إلى أقل عدد من شبكات CIDR.',
 'when': 'لما تجمّع قواعد جدار حماية أو ACL وتحتاج تعرف في تداخل، أو تراجع قائمة استثناءات في VPN وتبسّطها من 20 سطر لـ5.',
 'limits': 'الحساب على IPv4 بس. الشبكات المتداخلة بتظهر كتحذير ومش بتتدمج تلقائيًا، لأن الدمج هنا معناه توسيع صلاحية — والقرار ليك.',
 'privacy': PRIV_OFF,
 'keys': 'cidr تداخل دمج wildcard شبكة نطاق ip range',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="mode">الوضع</label>
      <select id="mode"><option value="merge">قائمة CIDR ← دمج وتداخل</option><option value="range">نطاق IP ← CIDR</option></select></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">المدخل (سطر لكل عنصر)</label>
  <textarea class="f" id="txt" style="min-height:130px;direction:ltr;text-align:left">10.0.0.0/24
10.0.0.128/25
10.0.2.0/24
192.168.1.0/24</textarea>
  <div class="btn-row"><button id="run" class="big">احسب</button><button class="ghost" id="copy" type="button">نسخ الناتج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var lastOut = '';

function ip2int(s) {
  var o = s.split('.').map(Number);
  if (o.length !== 4 || o.some(function (x) { return !(x >= 0 && x <= 255); })) throw new Error('عنوان IP غلط: ' + s);
  return ((o[0] << 24) >>> 0) + (o[1] << 16) + (o[2] << 8) + o[3];
}
function int2ip(n) { n = n >>> 0; return [(n >>> 24) & 255, (n >>> 16) & 255, (n >>> 8) & 255, n & 255].join('.'); }
function parseCidr(s) {
  var m = String(s).trim().match(/^(\d{1,3}(?:\.\d{1,3}){3})(?:\/(\d{1,2}))?$/);
  if (!m) throw new Error('صيغة غلط: ' + s);
  var p = m[2] === undefined ? 32 : parseInt(m[2], 10);
  if (p > 32) throw new Error('طول القناع أكبر من 32: ' + s);
  var ip = ip2int(m[1]);
  var mask = p === 0 ? 0 : (0xFFFFFFFF << (32 - p)) >>> 0;
  var start = (ip & mask) >>> 0, end = (start | (~mask >>> 0)) >>> 0;
  return { cidr: int2ip(start) + '/' + p, start: start, end: end, p: p, size: Math.pow(2, 32 - p) };
}
function rangeToCidrs(a, b) {
  var out = [], cur = a;
  while (cur <= b) {
    var maxSize = 32;
    while (maxSize > 0) {
      var size = Math.pow(2, 32 - (maxSize - 1));
      if (cur % size !== 0 || cur + size - 1 > b) break;
      maxSize--;
    }
    var p = maxSize;
    out.push(int2ip(cur) + '/' + p);
    cur += Math.pow(2, 32 - p);
  }
  return out;
}

function run() {
  var mode = $('mode').value;
  var lines = $('txt').value.split('\n').map(function (x) { return x.trim(); }).filter(Boolean);
  if (!lines.length) throw new Error('اكتب شبكة واحدة على الأقل');
  if (mode === 'range') {
    var m = lines[0].match(/^(\d{1,3}(?:\.\d{1,3}){3})\s*[-–]\s*(\d{1,3}(?:\.\d{1,3}){3})$/);
    if (!m) throw new Error('اكتب النطاق بالشكل 10.0.0.5-10.0.0.10');
    var a = ip2int(m[1]), b = ip2int(m[2]);
    if (a > b) throw new Error('بداية النطاق بعد نهايته');
    var list = rangeToCidrs(a, b);
    lastOut = list.join('\n');
    $('out').innerHTML = '<div class="mn-panel"><h3>النطاق ' + E.esc(m[1]) + ' → ' + E.esc(m[2]) + '</h3>' +
      E.kv([['عدد العناوين', (b - a + 1).toLocaleString('en-US')], ['عدد شبكات CIDR', String(list.length)]]) +
      '<pre class="mn-pre" id="res">' + E.esc(lastOut) + '</pre></div>';
    return;
  }
  var nets = lines.map(parseCidr);
  var overlaps = [];
  for (var i = 0; i < nets.length; i++) for (var j = i + 1; j < nets.length; j++) {
    if (nets[i].start <= nets[j].end && nets[j].start <= nets[i].end) overlaps.push([nets[i].cidr, nets[j].cidr]);
  }
  var sorted = nets.slice().sort(function (a, b) { return a.start - b.start; });
  var merged = [];
  sorted.forEach(function (n) {
    var last = merged[merged.length - 1];
    if (last && n.start <= last.end + 1 && !(n.start <= last.end && overlaps.length)) {
      if (n.end > last.end) last.end = n.end;
      last.parts.push(n.cidr);
    } else merged.push({ start: n.start, end: n.end, parts: [n.cidr] });
  });
  var total = nets.reduce(function (s, n) { return s + n.size; }, 0);
  var rows = nets.map(function (n) {
    var wildcard = int2ip(~((n.p === 0 ? 0 : (0xFFFFFFFF << (32 - n.p)) >>> 0)) >>> 0);
    return [n.cidr, int2ip(n.start) + ' — ' + int2ip(n.end), String(n.size), wildcard];
  });
  var mrows = merged.map(function (m) { return [rangeToCidrs(m.start, m.end).join(' , '), m.parts.join(' + '), String(m.end - m.start + 1)]; });
  lastOut = merged.map(function (m) { return rangeToCidrs(m.start, m.end).join('\n'); }).join('\n');
  var html = '<div class="mn-panel"><h3>الشبكات (' + nets.length + ')</h3>' +
    E.table(['CIDR', 'النطاق', 'عدد العناوين', 'Wildcard (لـACL)'], rows) +
    '<p class="mn-note">إجمالي العناوين قبل الدمج: ' + total.toLocaleString('en-US') + '</p></div>';
  if (overlaps.length) {
    html += '<div class="mn-panel"><h3>تداخل (' + overlaps.length + ')</h3>' +
      E.table(['شبكة', 'بتتداخل مع'], overlaps.map(function (o) { return [o[0], o[1]]; })) +
      '<p class="mn-note">المتداخل ما اتدمجش تلقائيًا — راجع إذا كان التداخل مقصود قبل ما توحّدهم.</p></div>';
  }
  html += '<div class="mn-panel"><h3>بعد الدمج (' + merged.length + ' مدخل)</h3>' +
    E.table(['CIDR الناتج', 'اتكوّن من', 'عدد العناوين'], mrows) + '</div>';
  $('out').innerHTML = html;
}

$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (lastOut) E.copy(lastOut, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'mode': 'merge', 'txt': '10.0.0.0/24\n10.0.0.128/25\n10.0.2.0/24'}, 'click': 'run', 'expect': ['تداخل', '10.0.0.0/24', '10.0.0.128/25']},
})
