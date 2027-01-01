# -*- coding: utf-8 -*-
PRIV_NET = 'الاستعلام بيروح لخدمة عامة مجانية (%s) ومحتواه اللي بتكتبه بس — مفيش حساب ومفيش مفتاح ومفيش تسجيل.'
TOOLS = []

# ---------------------------------------------------------------- 14) CVE lookup (NVD + KEV)
TOOLS.append({
 'slug': 'cve-lookup', 'cat': 'osint',
 'name': 'فحص ثغرة CVE من NVD مع KEV',
 'lead': 'اكتب رقم CVE واعرف درجته ووصفه وتاريخه، وهل هو من الثغرات المستغلة فعليًا في الهجمات (KEV) من غير أي مفتاح.',
 'what': 'بيسأل قاعدة NVD الرسمية عن الثغرة وبيعرض: الوصف، درجة CVSS 3.1 وشدتها ومتجهها، تاريخ النشر، نوع الضعف (CWE)، هل الثغرة مضافة في كتالوج CISA للثغرات المستغلة فعلًا (KEV) وتاريخ الإضافة، وروابط المراجع. وبيقول صريح لو NVD رجعت «مش موجودة» أو وصلت حد الاستخدام.',
 'when': 'لما يوصلك تنبيه ثغرة أو تقرأ خبر اختراق وعايز تعرف خطورتها الحقيقية بسرعة، أو تحدد أولوية الترقية في سيرفراتك.',
 'limits': 'البيانات من NVD وبتتأخر ساعات أو أيام عن إعلان الثغرة. غياب علامة KEV مش معناه إن الثغرة آمنة — معناه إنها لسه ما اتضافتش للكتالوج. الوصف بالإنجليزي زي ما NVD بتنشره، والشرح العربي للدرجة والخطورة.',
 'privacy': PRIV_NET % 'NVD (nvd.nist.gov)',
 'keys': 'cve ثغرة nvd kev cvss خطورة استغلال',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="cve">رقم الثغرة</label>
      <input type="text" class="f" id="cve" value="CVE-2021-44228" style="direction:ltr;text-align:left;font-family:monospace" autocomplete="off"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">افحص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

function sevAr(score) {
  if (score == null) return 'غير محدد';
  if (score >= 9) return 'حرجة (Critical)';
  if (score >= 7) return 'عالية (High)';
  if (score >= 4) return 'متوسطة (Medium)';
  if (score > 0) return 'منخفضة (Low)';
  return 'لا شيء (None)';
}

async function run() {
  var id = $('cve').value.trim().toUpperCase();
  if (!/^CVE-\d{4}-\d{4,}$/.test(id)) throw new Error('الصيغة الصح: CVE-2021-44228');
  var url = 'https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=' + encodeURIComponent(id);
  var r = await E.fetchJSON(url, { headers: { accept: 'application/json' } }, 25000);
  if (r.status === 403 || r.status === 429) throw new Error('NVD رفضت الطلب (حد الاستخدام: 5 طلبات كل 30 ثانية بدون مفتاح). استنى نص دقيقة وجرب تاني.');
  if (!r.data) throw new Error('NVD مش متاحة دلوقتي أو الرد مش JSON (HTTP ' + r.status + ')');
  var items = r.data.vulnerabilities || [];
  if (!items.length) {
    $('out').innerHTML = E.warn('NVD مالقاش الثغرة <b>' + E.esc(id) + '</b> — يا إما الرقم غلط، يا إما الثغرة لسه ما اتنشرتش في NVD.');
    return;
  }
  var c = items[0].cve;
  var m = c.metrics || {};
  var cvss = (m.cvssMetricV31 && m.cvssMetricV31[0]) || (m.cvssMetricV30 && m.cvssMetricV30[0]) || (m.cvssMetricV2 && m.cvssMetricV2[0]);
  var data = cvss ? (cvss.cvssData || {}) : {};
  var score = data.baseScore != null ? data.baseScore : (cvss ? cvss.baseScore : null);
  var desc = (c.descriptions || []).filter(function (d) { return d.lang === 'en'; })[0];
  var cwe = (c.weaknesses || []).map(function (w) { return (w.description || [])[0]; }).filter(Boolean).map(function (x) { return x.value; });
  var refs = (c.references || []).slice(0, 6);
  var rows = [
    ['رقم الثغرة', c.id],
    ['درجة CVSS', score != null ? String(score) : 'مش متاحة'],
    ['الخطورة', sevAr(score)],
    ['متجه القياس', data.vectorString || '—'],
    ['تاريخ النشر', (c.published || '').slice(0, 10)],
    ['آخر تحديث', (c.lastModified || '').slice(0, 10)],
    ['نوع الضعف (CWE)', cwe.length ? cwe.join(' · ') : '—'],
    ['حالة NVD', c.vulnStatus || '—']
  ];
  var kev = c.cisaExploitAdd;
  var html = '<div class="mn-panel"><h3>' + E.esc(c.id) + ' — ' + sevAr(score) + '</h3>' + E.kv(rows) +
    (kev ? E.warn('<b>موجودة في كتالوج KEV:</b> استغلالها اتأكد فعليًا في الهجمات (أضيفت ' + E.esc(kev) + ')' + (c.cisaVulnerabilityName ? ' — ' + E.esc(c.cisaVulnerabilityName) : '') + '. أولّيها ترقية فورًا.')
          : E.note('مش مضافة في كتالوج KEV لحد دلوقتي — ده مش معناه إنها آمنة، بس معناه إن CISA ما سجّلتش استغلال فعلي في البرية.')) +
    '<h3 style="margin-top:16px">الوصف (من NVD)</h3><p style="font-size:.88rem;line-height:1.9;direction:ltr;text-align:left">' + E.esc(desc ? desc.value : 'مفيش وصف') + '</p>';
  if (refs.length) {
    html += '<h3 style="margin-top:16px">مراجع</h3><ul style="font-size:.84rem;padding-inline-start:20px">' +
      refs.map(function (x) { return '<li style="direction:ltr;text-align:left"><a href="' + E.esc(x.url) + '" target="_blank" rel="noreferrer">' + E.esc(x.url) + '</a></li>'; }).join('') + '</ul>';
  }
  $('out').innerHTML = html + '</div>';
}

$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'cve': 'CVE-2021-44228'}, 'click': 'run', 'timeout': 35000, 'expect': ['KEV', '10', 'Critical']},
})

# ---------------------------------------------------------------- 15) OSV package vulns
TOOLS.append({
 'slug': 'osv-package', 'cat': 'osint',
 'name': 'فحص ثغرات حزمة برمجية (OSV)',
 'lead': 'اكتب اسم الحزمة وإصدارها والأيكوسيستم، واعرف كل الثغرات المعروفة فيها والإصدار اللي بيصلّحها.',
 'what': 'بيسأل قاعدة OSV المفتوحة من Google (تجمّع GitHub Advisories وPyPA وRustSec وغيرها) عن حزمة بإصدارها، وبيعرض كل ثغرة: المعرّف، الملخص، الخطورة، الإصدار اللي فيه الإصلاح، والمراجع. ولو الإصدار سليم بيقول كده صريح.',
 'when': 'قبل ما تنشر مشروع أو تسلّم سيرفر، أو لما تسمع عن ثغرة في مكتبة زي lodash أو log4j وعايز تعرف إصدارك متأثر ولا لأ.',
 'limits': 'OSV بتغطي الحزم مفتوحة المصدر المسجّلة في قواعدها. لو الحزمة مش موجودة أو الإصدار مش معروف النتيجة «مفيش بيانات» مش شهادة أمان. الخطورة مش دايمًا متاحة في كل قاعدة.',
 'privacy': PRIV_NET % 'api.osv.dev',
 'keys': 'osv ثغرات حزمة npm pypi مكتبة dependency',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="eco">الأيكوسيستم</label>
      <select id="eco">
        <option value="npm">npm (جافاسكريبت)</option>
        <option value="PyPI">PyPI (بايثون)</option>
        <option value="Go">Go</option>
        <option value="crates.io">crates.io (رست)</option>
        <option value="Maven">Maven (جافا)</option>
        <option value="NuGet">NuGet (.NET)</option>
        <option value="Packagist">Packagist (PHP)</option>
        <option value="RubyGems">RubyGems</option>
        <option value="Pub">Pub (Dart)</option>
      </select></div>
    <div><label class="fl" for="pkg">اسم الحزمة</label>
      <input type="text" class="f" id="pkg" value="lodash" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="ver">الإصدار</label>
      <input type="text" class="f" id="ver" value="4.17.15" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">افحص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

async function run() {
  var pkg = $('pkg').value.trim(), ver = $('ver').value.trim(), eco = $('eco').value;
  if (!pkg) throw new Error('اكتب اسم الحزمة');
  var body = { package: { name: pkg, ecosystem: eco } };
  if (ver) body.version = ver;
  var r = await E.fetchText('https://api.osv.dev/v1/query', {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body)
  }, 20000);
  if (!r.ok) throw new Error('OSV ردت بـHTTP ' + r.status + ' — جرّب تاني بعد شوية');
  var d = {};
  try { d = JSON.parse(r.text); } catch (e) { throw new Error('رد OSV مش JSON مفهوم'); }
  var vulns = d.vulns || [];
  if (!vulns.length) {
    $('out').innerHTML = E.note('مفيش ثغرات معروفة في OSV للحزمة <b>' + E.esc(pkg) + '</b>' + (ver ? ' بالإصدار <b>' + E.esc(ver) + '</b>' : '') + '. ده مش شهادة أمان — معناه إن القاعدة ما فيهاش سجل مطابق.');
    return;
  }
  var rows = vulns.map(function (v) {
    var sev = '—';
    if (v.database_specific && v.database_specific.severity) sev = v.database_specific.severity;
    else if (v.severity && v.severity.length) sev = (v.severity[0].score || '').slice(0, 40);
    var fixed = [];
    (v.affected || []).forEach(function (a) {
      (a.ranges || []).forEach(function (rg) {
        (rg.events || []).forEach(function (ev) { if (ev.fixed) fixed.push(ev.fixed); });
      });
    });
    return { cells: [v.id, (v.summary || (v.details || '').slice(0, 90)), sev, fixed.length ? fixed.join(', ') : '—'], cls: /CRITICAL|HIGH/i.test(sev) ? 'bad' : '' };
  });
  $('out').innerHTML = '<div class="mn-panel"><h3>' + vulns.length + ' ثغرة معروفة في ' + E.esc(pkg) + (ver ? ' ' + E.esc(ver) : '') + '</h3>' +
    E.table(['المعرّف', 'الملخص', 'الخطورة', 'الإصدار اللي بيصلّح'], rows) +
    '<p class="mn-note">المصدر: osv.dev — بيجمع GitHub Advisories وPyPA وRustSec وغيرها. رقّي لأحدث إصدار لو ممكن.</p></div>';
}

$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'eco': 'npm', 'pkg': 'lodash', 'ver': '4.17.15'}, 'click': 'run', 'timeout': 30000,
          'assertJS': "(function(){var t=document.body.innerText;return /GHSA-|CVE-/.test(t) && /ثغرة معروفة/.test(t);})()"},
})

# ---------------------------------------------------------------- 16) domain availability
TOOLS.append({
 'slug': 'domain-availability', 'cat': 'osint',
 'name': 'فحص تسجيل الدومين من RDAP',
 'lead': 'هل الدومين محجوز ولا متاح؟ الأداة تسأل السجل الرسمي RDAP وترجّع المسجّل وتاريخ التسجيل والانتهاء وحالة الدومين.',
 'what': 'بيسأل rdap.org اللي بيوجّه للسجل الرسمي لكل امتداد (.com و.org و.net وغيرها) وبيعرض: مسجّل ولا لأ، اسم المسجّل، تاريخ التسجيل والانتهاء، حالة الدومين، وخوادم الأسماء. ولو السجل رد 404 بيقول إن الدومين غالبًا متاح، مع تنبيه إن التأكيد النهائي عند المسجّل.',
 'when': 'قبل ما تشتري دومين لمشروع، أو لما تشك إن دومين انتهى وسقط، أو تتحقق من ملكية دومين لعميل.',
 'limits': 'الامتدادات اللي مالهاش خدمة RDAP (زي بعض الامتدادات المحلية) هترجع برسالة واضحة إن الفحص مش متاح. «متاح» هنا معناه إن السجل مالوش بيانات — التأكيد النهائي وقت الشراء من المسجّل.',
 'privacy': PRIV_NET % 'rdap.org',
 'keys': 'دومين متاح تسجيل rdap whois نطاق',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="q">الدومين</label>
  <input type="text" class="f" id="q" value="example.com" style="direction:ltr;text-align:left" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">افحص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

function vcardName(arr) {
  if (!Array.isArray(arr)) return '';
  for (var i = 0; i < arr.length; i++) {
    var e = arr[i];
    if (Array.isArray(e) && e[0] === 'fn') return e[3];
  }
  return '';
}

async function run() {
  var d = $('q').value.trim().toLowerCase().replace(/^https?:\/\//, '').replace(/\/.*$/, '').replace(/^www\./, '');
  if (!/^[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(d)) throw new Error('اكتب دومين صحيح زي example.com');
  var r = await E.fetchText('https://rdap.org/domain/' + encodeURIComponent(d), { headers: { accept: 'application/rdap+json' } }, 20000);
  if (r.status === 404) {
    $('out').innerHTML = E.note('<b>' + E.esc(d) + ':</b> السجل الرسمي رد «مفيش بيانات» (404) — يعني الدومين <b>غالبًا متاح للتسجيل</b>.') +
      E.warn('التأكيد النهائي عند المسجّل نفسه وقت الشراء؛ ممكن يكون محجوز في فترة حجز مؤقت أو السجل مش محدّث.');
    return;
  }
  if (!r.ok) throw new Error('RDAP رد بـHTTP ' + r.status + ' — الامتداد ده ممكن مش مدعوم في RDAP أو الخدمة مش متاحة');
  var j = {};
  try { j = JSON.parse(r.text); } catch (e) { throw new Error('رد RDAP مش JSON'); }
  var events = (j.events || []).reduce(function (o, e) { o[e.eventAction] = e.eventDate; return o; }, {});
  var registrar = '';
  (j.entities || []).forEach(function (ent) {
    if ((ent.roles || []).indexOf('registrar') >= 0) registrar = vcardName(ent.vcardArray && ent.vcardArray[1]) || registrar;
  });
  var ns = (j.nameservers || []).map(function (n) { return (n.ldhName || '').toLowerCase(); }).filter(Boolean);
  var rows = [
    ['الدومين', j.ldhName || d],
    ['الحالة', 'مسجّل'],
    ['المسجّل', registrar || 'مش مذكور'],
    ['تاريخ التسجيل', (events.registration || '').slice(0, 10) || '—'],
    ['تاريخ الانتهاء', (events.expiration || '').slice(0, 10) || '—'],
    ['آخر تحديث', (events['last changed'] || '').slice(0, 10) || '—'],
    ['حالة السجل', (j.status || []).join(' · ') || '—'],
    ['خوادم الأسماء', ns.join(' · ') || '—']
  ];
  var created = events.registration ? new Date(events.registration) : null;
  var age = created ? Math.floor((Date.now() - created.getTime()) / 31557600000) : null;
  var html = '<div class="mn-panel"><h3>' + E.esc(j.ldhName || d) + '</h3>' + E.kv(rows) +
    (age != null ? '<p class="mn-note">عمر الدومين: ' + age + ' سنة' + (age < 1 ? ' — دومين جديد، خد بالك قبل ما تدخل بياناتك فيه' : '') + '</p>' : '') + '</div>';
  $('out').innerHTML = html;
}

$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'q': 'example.com'}, 'click': 'run', 'timeout': 30000, 'expect': ['مسجّل', 'RESERVED-', 'خوادم الأسماء']},
})

# ---------------------------------------------------------------- 17) email validity
DISP = ('mailinator.com,guerrillamail.com,10minutemail.com,temp-mail.org,throwawaymail.com,yopmail.com,'
        'sharklasers.com,grr.la,guerrillamailblock.com,pokemail.net,spam4.me,trashmail.com,getnada.com,'
        'dispostable.com,fakeinbox.com,maildrop.cc,mailnesia.com,mintemail.com,mytrashmail.com,tempinbox.com,'
        'tempmail.net,tempmailo.com,throwaway.email,emailondeck.com,mohmal.com,harakirimail.com,'
        'mailcatch.com,spamgourmet.com,trashmail.de,wegwerfmail.de,mailforspam.com,mail-temp.com,'
        'tempr.email,discard.email,emailfake.com,fakemail.net,generator.email,inboxkitten.com,'
        'mailsac.com,moakt.com,mailpoof.com,tempail.com,1secmail.com,1secmail.net,1secmail.org,'
        'instantemailaddress.com,anonbox.net,brefmail.com,mailnull.com,spamfree24.org,spambox.us,'
        'temporary-mail.net,tempemail.net,throwawaymail.pp.ua,guerrillamail.info,guerrillamail.net,'
        'guerrillamail.org,guerrillamail.biz,guerrillamail.de,sharklasers.net,spam.la,linshiyouxiang.net,'
        'tmpmail.net,tmpmail.org,tmpeml.com,edu.auction,mailto.plus,mailinator.net,mailinator2.com,'
        'notmailinator.com,reallymymail.com,reconmail.com,safetymail.info,sogetthis.com,spamherelots.com,'
        'thisisnotmyrealemail.com,tradermail.info,veryrealemail.com,zippymail.info,mailismagic.com')
ROLE = 'admin,administrator,info,support,contact,sales,billing,office,hr,jobs,noreply,no-reply,postmaster,webmaster,abuse,security,help,marketing,team,hello'

TOOLS.append({
 'slug': 'email-validity', 'cat': 'osint',
 'name': 'فحص صلاحية إيميل قبل الإرسال',
 'lead': 'فحص الإيميل على 4 مستويات: الصيغة، الدومين، سجلات MX الحقيقية، وهل هو بريد مؤقت أو حساب وظيفي.',
 'what': 'بيتحقق من صيغة العنوان وقواعد الطول، وبيسأل DNS-over-HTTPS عن سجلات MX للدومين (وسجل A كبديل)، وبيقارن الدومين بقائمة بريد مؤقت مدمجة، وبيعرف لو العنوان وظيفي زي info@ أو noreply@، ويطلع درجة من 100 وسبب كل خصم.',
 'when': 'قبل حملة بريد أو تسجيل عملاء، عشان تقلل الارتداد وتحافظ على سمعة دومينك، أو لما تشك إن إيميل عميل وهمي.',
 'limits': 'الأداة مش بتسأل سيرفر البريد نفسه (ده محتاج SMTP مباشر ومش ممكن من المتصفح)، فالإيميل ممكن يكون صالح الشكل والدومين شغال والحساب نفسه مش موجود. القائمة المدمجة للبريد المؤقت مش شاملة كل الخدمات الجديدة.',
 'privacy': PRIV_NET % 'Cloudflare DNS (1.1.1.1)',
 'keys': 'ايميل بريد صالح تحقق mx مؤقت disposable',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="q">البريد الإلكتروني</label>
  <input type="text" class="f" id="q" value="ahmed@gmail.com" style="direction:ltr;text-align:left" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">افحص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var DISP = '__DISP__'.split(',');
var ROLE = '__ROLE__'.split(',');

async function doh(name, type) {
  var r = await E.fetchJSON('https://cloudflare-dns.com/dns-query?name=' + encodeURIComponent(name) + '&type=' + type, { headers: { accept: 'application/dns-json' } }, 12000);
  if (!r.data) throw new Error('خدمة DNS مش متاحة دلوقتي');
  return (r.data.Answer || []).map(function (a) { return a.data; });
}

async function run() {
  var email = $('q').value.trim();
  if (!email) throw new Error('اكتب البريد');
  var checks = [];
  var score = 100;
  function add(label, ok, note, hard) {
    checks.push({ cells: [label, ok ? 'سليم' : 'مشكلة', note], cls: ok ? 'ok' : (hard ? 'bad' : 'warn') });
    if (!ok) score -= hard ? 40 : 15;
  }
  var m = email.match(/^([^@\s]+)@([^@\s]+)$/);
  if (!m) {
    $('out').innerHTML = E.warn('الصيغة غلط: لازم يكون <b>اسم@دومين</b> من غير مسافات ولا أكتر من @.');
    return;
  }
  var local = m[1], domain = m[2].toLowerCase();
  var syntaxOk = /^[A-Za-z0-9!#$%&'*+/=?^_`{|}~.-]+$/.test(local) && !/^\.|\.$|\.\./.test(local) && local.length <= 64 && /^[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(domain) && domain.length <= 253;
  add('صيغة العنوان', syntaxOk, syntaxOk ? 'حروف وطول مطابق للمعيار' : 'فيه حروف غير مسموحة أو نقاط في مكان غلط', true);

  var disp = DISP.indexOf(domain) >= 0;
  add('دومين بريد مؤقت', !disp, disp ? 'دومين من خدمات البريد المؤقت — الرسالة مش هتوصل لحد حقيقي' : 'مش في قائمة البريد المؤقت المدمجة', false);

  var role = ROLE.indexOf(local.toLowerCase()) >= 0;
  add('حساب وظيفي', !role, role ? 'عنوان عام (info/support/noreply) — مش شخص بعينه' : 'عنوان شخصي', false);

  var mx = [], a = [], mxErr = null;
  try {
    mx = await doh(domain, 'MX');
    if (!mx.length) a = await doh(domain, 'A');
  } catch (e) { mxErr = e.message; }
  if (mxErr) {
    add('سجلات MX', false, 'مش قادر أتحقق: ' + mxErr, false);
  } else if (mx.length) {
    add('سجلات MX', true, mx.length + ' سجل — الدومين بيستقبل بريد فعلًا', false);
  } else if (a.length) {
    add('سجلات MX', false, 'مفيش MX بس فيه A — بعض السيرفرات بترجع له، مش مضمون', false);
  } else {
    add('سجلات MX', false, 'مفيش MX ولا A — الدومين غالبًا مش بيستقبل بريد', true);
  }

  var verdict = score >= 90 ? 'الإيميل سليم شكليًا وقابل للإرسال' : score >= 60 ? 'فيه ملاحظات — راجعه قبل الإرسال' : 'الإيميل فيه مشكلة كبيرة — الإرسال عليه مخاطرة';
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(email) + '</h3>' +
    '<div class="mn-score"><b>' + Math.max(0, score) + '</b><small>من 100 — ' + E.esc(verdict) + '</small></div>' +
    '<div class="mn-meter"><i style="width:' + Math.max(0, score) + '%;background:' + (score >= 90 ? '#00ff88' : score >= 60 ? '#ffcf6b' : '#ff3c5a') + '"></i></div>' +
    E.table(['الفحص', 'النتيجة', 'التفصيل'], checks) +
    (mx.length ? '<p class="mn-note">سيرفرات البريد: ' + E.esc(mx.slice(0, 3).join(' · ')) + '</p>' : '') +
    '<p class="mn-note">الفحص مش بيسأل صندوق البريد نفسه — الحساب ممكن يكون مش موجود رغم إن الدومين شغال.</p></div>';
}

$('run').onclick = E.wrap($('run'), run);
E.state('idle');
'''.replace('__DISP__', DISP).replace('__ROLE__', ROLE),
 'test': {'fill': {'q': 'ahmed@gmail.com'}, 'click': 'run', 'timeout': 25000, 'expect': ['سجلات MX', 'قابل للإرسال', 'gmail-smtp-in']},
})

# ---------------------------------------------------------------- 18) GitHub OSINT
TOOLS.append({
 'slug': 'github-osint', 'cat': 'osint',
 'name': 'ملف حساب GitHub العام',
 'lead': 'اكتب اسم مستخدم GitHub واعرف بياناته العامة ومستودعاته وآخر نشاط، من غير تسجيل دخول ولا مفتاح.',
 'what': 'بيسأل GitHub API العام وبيعرض: الاسم الظاهر، النبذة، الشركة والموقع، عدد المستودعات والمتابعين، تاريخ إنشاء الحساب وآخر تحديث، وأحدث 8 مستودعات باللغة وعدد النجوم وتاريخ آخر دفعة. وبيوضّح لو الحساب مش موجود أو وصلت حد الطلبات (60 في الساعة بدون تسجيل).',
 'when': 'لما تراجع حساب مطوّر أو مورّد، أو تتحقق من نشاط حساب قبل ما تشارك كود معاه، أو تدرس منافس.',
 'limits': 'بيانات عامة بس. حد الطلبات 60 طلب في الساعة لكل IP بدون تسجيل، ولو تعديته GitHub بترفض الطلب والأداة بتقول كده صريح. حسابات الشركات (Organizations) مش بتظهر هنا.',
 'privacy': PRIV_NET % 'GitHub API',
 'keys': 'github حساب مستخدم osint مستودعات مطور',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="q">اسم المستخدم</label>
  <input type="text" class="f" id="q" value="Prince8013" style="direction:ltr;text-align:left" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">افحص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

async function run() {
  var u = $('q').value.trim().replace(/^https?:\/\/github\.com\//i, '').replace(/\/.*$/, '');
  if (!u) throw new Error('اكتب اسم المستخدم');
  var r = await E.fetchJSON('https://api.github.com/users/' + encodeURIComponent(u), { headers: { accept: 'application/vnd.github+json' } }, 20000);
  if (r.status === 404) { $('out').innerHTML = E.warn('مفيش حساب GitHub بالاسم <b>' + E.esc(u) + '</b>.'); return; }
  if (r.status === 403 || r.status === 429) throw new Error('GitHub رفضت الطلب — تعدّينا حد 60 طلب في الساعة بدون تسجيل. استنى شوية وجرب تاني.');
  if (!r.ok || !r.data) throw new Error('GitHub ردت بـHTTP ' + r.status);
  var d = r.data;
  var repos = [];
  var rr = await E.fetchJSON('https://api.github.com/users/' + encodeURIComponent(u) + '/repos?sort=updated&per_page=8', { headers: { accept: 'application/vnd.github+json' } }, 20000);
  if (rr.ok && Array.isArray(rr.data)) repos = rr.data;
  var rows = [
    ['اسم المستخدم', d.login],
    ['الاسم الظاهر', d.name || '—'],
    ['النبذة', d.bio || '—'],
    ['الشركة', d.company || '—'],
    ['الموقع', d.blog || '—'],
    ['المكان', d.location || '—'],
    ['المستودعات العامة', String(d.public_repos)],
    ['المتابعون', String(d.followers)],
    ['يتابع', String(d.following)],
    ['تاريخ الإنشاء', (d.created_at || '').slice(0, 10)],
    ['آخر تحديث', (d.updated_at || '').slice(0, 10)],
    ['نوع الحساب', d.type]
  ];
  var html = '<div class="mn-panel"><h3>' + E.esc(d.login) + (d.name ? ' — ' + E.esc(d.name) : '') + '</h3>' + E.kv(rows);
  if (d.avatar_url) html += '<p class="mn-note"><a href="' + E.esc(d.html_url) + '" target="_blank" rel="noreferrer">افتح الحساب على GitHub ←</a></p>';
  html += '</div>';
  if (repos.length) {
    var rr2 = repos.map(function (x) {
      return { cells: [x.name, x.language || '—', String(x.stargazers_count), (x.pushed_at || '').slice(0, 10), x.fork ? 'نسخة' : 'أصلي'] };
    });
    html += '<div class="mn-panel"><h3>أحدث ' + repos.length + ' مستودع</h3>' + E.table(['المستودع', 'اللغة', 'نجوم', 'آخر دفعة', 'النوع'], rr2) + '</div>';
  }
  $('out').innerHTML = html;
}

$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'q': 'Prince8013'}, 'click': 'run', 'timeout': 30000, 'expect': ['Prince8013', 'المستودعات العامة']},
})

# ---------------------------------------------------------------- 19) npm package check
TOOLS.append({
 'slug': 'npm-check', 'cat': 'osint',
 'name': 'فحص حزمة npm قبل التثبيت',
 'lead': 'اعرف آخر إصدار وأخر تاريخ نشر وعدد الإصدارات والرخصة وعدد الاعتماديات قبل ما تثبّت حزمة من npm.',
 'what': 'بيسأل سجل npm الرسمي وبيعرض: أحدث إصدار، تاريخ آخر نشر، عدد الإصدارات، الرخصة، المستودع، عدد الاعتماديات المباشرة، وحالة الإهمال (deprecated) لو موجودة، وتحذير لو آخر نشر قديم.',
 'when': 'قبل npm install لحزمة مش متأكد منها، أو لما تراجع مشروع قديم وتعرف الحزم اللي بقت مهجورة.',
 'limits': 'البيانات من سجل npm العام. الإهمال بيظهر بس لو صاحب الحزمة كتبه في الحقل الرسمي. الأداة مش بتقرأ كود الحزمة ولا بتفحصها أمنيًا — للثغرات استخدم أداة OSV في نفس القسم.',
 'privacy': PRIV_NET % 'registry.npmjs.org',
 'keys': 'npm حزمة تثبيت اعتماديات node',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="q">اسم الحزمة (وممكن الإصدار زي lodash@4.17.20)</label>
  <input type="text" class="f" id="q" value="lodash" style="direction:ltr;text-align:left" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">افحص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

async function run() {
  var q = $('q').value.trim();
  if (!q) throw new Error('اكتب اسم الحزمة');
  var parts = q.split('@');
  var name = parts[0].indexOf('@') === 0 && parts.length > 2 ? '@' + parts[1] : parts[0];
  var wanted = parts.length > 1 && parts[0].indexOf('@') !== 0 ? parts[1] : null;
  if (!name) throw new Error('اسم الحزمة غلط');
  var r = await E.fetchJSON('https://registry.npmjs.org/' + encodeURIComponent(name).replace('%40', '@'), { headers: { accept: 'application/json' } }, 20000);
  if (r.status === 404) { $('out').innerHTML = E.warn('مفيش حزمة بالاسم ده على npm: <b>' + E.esc(name) + '</b>'); return; }
  if (!r.ok || !r.data) throw new Error('سجل npm رد بـHTTP ' + r.status);
  var d = r.data;
  var latest = (d['dist-tags'] || {}).latest || wanted;
  var v = (d.versions || {})[latest] || {};
  var t = (d.time || {})[latest] || '';
  var versions = Object.keys(d.versions || {}).length;
  var deps = Object.keys(v.dependencies || {}).length;
  var age = t ? Math.floor((Date.now() - new Date(t).getTime()) / 86400000) : null;
  var rows = [
    ['الحزمة', d.name],
    ['أحدث إصدار', latest],
    ['آخر نشر', (t || '').slice(0, 10) + (age != null ? ' (من ' + age + ' يوم)' : '')],
    ['عدد الإصدارات', String(versions)],
    ['الرخصة', (v.license || d.license || '—')],
    ['عدد الاعتماديات', String(deps)],
    ['حجم الحزمة', v.dist && v.dist.unpackedSize ? E.fmtBytes(v.dist.unpackedSize) : '—'],
    ['المستودع', (v.repository && (v.repository.url || v.repository)) || (d.repository && (d.repository.url || d.repository)) || '—'],
    ['الصيانة', d.maintainers ? d.maintainers.map(function (m) { return m.name; }).join(' · ') : '—']
  ];
  var html = '<div class="mn-panel"><h3>' + E.esc(d.name) + ' ' + E.esc(latest) + '</h3>' + E.kv(rows);
  if (v.deprecated) html += E.warn('<b>الحزمة مهملة (deprecated):</b> ' + E.esc(String(v.deprecated)));
  if (age != null && age > 730) html += E.warn('آخر نشر من ' + age + ' يوم — الحزمة ممكن تكون مهجورة. راجع بدائلها قبل الاعتماد عليها.');
  html += '<p class="mn-note">للفحص الأمني استخدم أداة «فحص ثغرات حزمة (OSV)» في نفس القسم.</p></div>';
  $('out').innerHTML = html;
}

$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'q': 'lodash'}, 'click': 'run', 'timeout': 25000, 'expect': ['lodash', 'MIT', 'عدد الإصدارات']},
})
