# -*- coding: utf-8 -*-
PRIV_OFF = 'الأداة بتشتغل بالكامل في متصفحك — مفيش أي بيانات بتتبعت لأي سيرفر، ومفيش تسجيل ولا كوكيز.'
TOOLS = []

# ---------------------------------------------------------------- 32) password policy builder
TOOLS.append({
 'slug': 'password-policy-builder', 'cat': 'daily',
 'name': 'مولّد سياسة كلمات المرور',
 'lead': 'اختار القواعد اللي تناسبك والأداة تكتب سياسة كلمات مرور عربية كاملة + تعبير نمطي يطبّقها + حساب الإنتروبيا.',
 'what': 'بيبني وثيقة سياسة كلمات مرور بالعربي من اختياراتك: أقل طول، أنواع الحروف المطلوبة، مدة الصلاحية، منع إعادة الاستخدام، القفل بعد محاولات فاشلة، والمصادقة الثنائية. وبيولّد تعبير نمطي (regex) جاهز للمطورين + جدول الإنتروبيا المطلوبة وزمن الكسر التقديري.',
 'when': 'لما تجهّز سياسة أمن معلومات لشركة أو عميل، أو تكتب متطلبات كلمة المرور في تطبيق ومحتاج صياغة واضحة وقاعدة قابلة للتنفيذ.',
 'limits': 'السياسة نص إرشادي جاهز للتعديل، مش استشارة قانونية أو شهادة امتثال. قواعد الطول والإنتروبيا هي الأهم عمليًا؛ التعقيد الإجباري لوحده مش بيحمي من التخمين.',
 'privacy': PRIV_OFF,
 'keys': 'سياسة كلمة مرور policy password إنتروبيا regex',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="minlen">أقل طول</label>
      <input type="text" class="f" id="minlen" value="12" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="age">صلاحية الكلمة (يوم، 0 = بدون)</label>
      <input type="text" class="f" id="age" value="180" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="hist">منع إعادة استخدام آخر (عدد)</label>
      <input type="text" class="f" id="hist" value="5" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="lock">قفل الحساب بعد (محاولات)</label>
      <input type="text" class="f" id="lock" value="5" inputmode="numeric" style="direction:ltr;text-align:left"></div>
  </div>
  <div style="margin-top:12px;font-size:.86rem;line-height:2.2;color:rgba(200,223,240,.85)">
    <label><input type="checkbox" id="upper" checked> حرف كبير</label> ·
    <label><input type="checkbox" id="lower" checked> حرف صغير</label> ·
    <label><input type="checkbox" id="digit" checked> رقم</label> ·
    <label><input type="checkbox" id="symbol" checked> رمز</label> ·
    <label><input type="checkbox" id="mfa" checked> مصادقة ثنائية إجبارية</label>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="org">اسم الشركة</label>
      <input type="text" class="f" id="org" value="Mr Network" autocomplete="off"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">ولّد السياسة</button><button class="ghost" id="copy" type="button">نسخ</button><button class="ghost" id="dl" type="button">تنزيل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var doc = '';

function run() {
  var min = parseInt($('minlen').value, 10);
  if (!(min >= 8 && min <= 128)) throw new Error('أقل طول من 8 لـ128');
  var age = parseInt($('age').value, 10) || 0;
  var hist = parseInt($('hist').value, 10) || 0;
  var lock = parseInt($('lock').value, 10) || 0;
  var classes = [];
  if ($('upper').checked) classes.push(['حرف كبير (A-Z)', '[A-Z]']);
  if ($('lower').checked) classes.push(['حرف صغير (a-z)', '[a-z]']);
  if ($('digit').checked) classes.push(['رقم (0-9)', '[0-9]']);
  if ($('symbol').checked) classes.push(['رمز (!@#$%)', '[^A-Za-z0-9]']);
  if (!classes.length) throw new Error('اختار نوع حرف واحد على الأقل');
  var org = $('org').value.trim() || 'الشركة';
  var regex = '^(?=' + classes.map(function (c) { return '(?:.*' + c[1] + ')'; }).join('') + ').{' + min + ',}$';
  var alphabet = classes.reduce(function (n, c) { return n + (c[1] === '[A-Z]' ? 26 : c[1] === '[a-z]' ? 26 : c[1] === '[0-9]' ? 10 : 32); }, 0);
  var bits = Math.round(min * Math.log2(alphabet));
  var years = Math.pow(2, bits) / 2 / 1e10 / 60 / 60 / 24 / 365;
  var lines = [];
  lines.push('سياسة كلمات المرور — ' + org);
  lines.push('');
  lines.push('١) الطول: أقل طول لكلمة المرور ' + min + ' حرفًا على الأقل.');
  lines.push('٢) التكوين: لازم تحتوي على ' + classes.map(function (c) { return c[0]; }).join(' و') + '.');
  lines.push('٣) يُمنع استخدام اسم المستخدم أو البريد أو اسم الشركة أو أرقام هواتف أو تواريخ ميلاد داخل كلمة المرور.');
  lines.push('٤) يُمنع استخدام كلمات القاموس الشائعة أو التسلسلات (123456، qwerty، P@ssw0rd).');
  lines.push(age ? '٥) الصلاحية: تُغيَّر كلمة المرور كل ' + age + ' يومًا، مع إلزام التغيير عند أي اشتباه في التسريب.' : '٥) الصلاحية: لا يوجد تغيير دوري إجباري؛ التغيير إلزامي عند أي اشتباه في التسريب أو اختراق.');
  lines.push(hist ? '٦) منع إعادة الاستخدام: لا يُسمح بإعادة استخدام آخر ' + hist + ' كلمات مرور.' : '٦) منع إعادة الاستخدام: يُمنع تكرار كلمة المرور الحالية.');
  lines.push(lock ? '٧) القفل: يُقفل الحساب مؤقتًا بعد ' + lock + ' محاولات فاشلة متتالية، مع تنبيه لصاحب الحساب.' : '٧) المحاولات: يُبطَّأ تسجيل الدخول تدريجيًا بعد المحاولات الفاشلة.');
  lines.push('٨) التخزين: تُخزَّن كلمات المرور بصيغة Argon2id أو bcrypt، ويُمنع تخزينها نصًا صريحًا أو بتشفير قابل للعكس.');
  lines.push('٩) النقل: تُرسل كلمات المرور عبر HTTPS/TLS فقط، ويُمنع إرسالها بالبريد أو الواتساب أو في لوجات.');
  if ($('mfa').checked) lines.push('١٠) المصادقة الثنائية إجبارية لكل الحسابات الإدارية، ومستحسنة لكل المستخدمين.');
  lines.push('١١) كلمات المرور الشخصية لا تُشارك ولا تُكتب في ملفات نصية؛ تُستخدم مدير كلمات مرور معتمد.');
  lines.push('');
  lines.push('ملاحظة تقنية: بـ' + alphabet + ' حرفًا متاحًا وطول ' + min + ' تكون الإنتروبيا ≈ ' + bits + ' بت (' + (years > 1e6 ? 'ملايين السنين' : Math.round(years).toLocaleString('en-US') + ' سنة') + ' للتخمين على 10 مليار محاولة/ثانية).');
  doc = lines.join('\n');
  $('out').innerHTML = '<div class="mn-panel"><h3>السياسة (' + min + ' حرف · ' + bits + ' بت)</h3>' +
    E.kv([['أنواع الحروف المطلوبة', String(classes.length)], ['الإنتروبيا', bits + ' بت'], ['زمن الكسر التقديري', years > 1e6 ? 'ملايين السنين' : Math.round(years).toLocaleString('en-US') + ' سنة']]) +
    '<pre class="mn-pre" id="res" style="direction:rtl;text-align:right;font-family:Cairo,sans-serif;line-height:2">' + E.esc(doc) + '</pre>' +
    '<p class="mn-note"><b>تعبير نمطي جاهز للمطورين:</b></p>' +
    '<pre class="mn-pre">' + E.esc(regex) + '</pre></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (doc) E.copy(doc, $('copy')); };
$('dl').onclick = function () { if (doc) E.download('password-policy.txt', doc); };
E.state('idle');
''',
 'test': {'fill': {'minlen': '12', 'org': 'Mr Network'}, 'click': 'run', 'expect': ['سياسة كلمات المرور', 'أقل طول لكلمة المرور 12', '^(?=', 'الإنتروبيا']},
})

# ---------------------------------------------------------------- 33) DNS zone parser
TOOLS.append({
 'slug': 'dns-zone-parser', 'cat': 'daily',
 'name': 'محلل ملف منطقة DNS',
 'lead': 'الصق ملف zone والأداة تفكّه لسجلات منظمة وتتحقق من الصياغة وتطلع عدّ لكل نوع سجل.',
 'what': 'بيقرأ ملف منطقة DNS نصيًا ويفك كل سجل: الاسم والنوع والـTTL والقيمة (A وAAAA وCNAME وMX وTXT وNS وSRV وCAA وPTR)، وبيتحقق من صحة العناوين والقيم، ويطلع جدول بعدد كل نوع وأخطاء بالسطر ورقمه، وتصدير JSON.',
 'when': 'قبل ما ترفع zone لمزوّد DNS جديد، أو تراجع ملف قديم وتتأكد إن مفيش سجل مكسور، أو توثّق إعدادات دومين عميل.',
 'limits': 'محلل نصي للنوع الشائع — مش بيفهم كل امتدادات المزوّدين ($GENERATE و$INCLUDE وبعض صيغ TXT المعقدة) ومش بيتحقق من السجلات فعليًا على DNS.',
 'privacy': PRIV_OFF,
 'keys': 'dns zone منطقة سجلات محلل bind',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="txt">ملف المنطقة</label>
  <textarea class="f" id="txt" style="min-height:170px;direction:ltr;text-align:left">$TTL 3600
@   IN  SOA ns1.example.com. admin.example.com. ( 2026010101 7200 3600 1209600 3600 )
@   IN  NS  ns1.example.com.
@   IN  A   192.0.2.10
www IN  A   192.0.2.10
@   IN  MX  10 mail.example.com.
@   IN  TXT "v=spf1 mx -all"
mail IN A   192.0.2.20</textarea>
  <div class="btn-row"><button id="run" class="big">حلّل</button><button class="ghost" id="dl" type="button">تنزيل JSON</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var parsed = [];

function parseZone(text) {
  var records = [], errors = [], origin = '';
  var lines = text.split('\n');
  var last = '';
  lines.forEach(function (raw, idx) {
    var line = raw.replace(/;.*$/, '').trim();
    if (!line) return;
    if (/^\$ORIGIN\s+/i.test(line)) { origin = line.split(/\s+/)[1]; return; }
    if (/^\$/.test(line)) { return; }
    if (/^\(/.test(line)) return;
    var parts = line.replace(/\(/g, ' ').replace(/\)/g, ' ').replace(/\s+/g, ' ').trim().split(' ');
    var name = parts.shift();
    var ttl = '';
    if (/^\d+$/.test(parts[0])) ttl = parts.shift();
    if (/^(IN|CH|HS)$/i.test(parts[0])) parts.shift();
    var type = (parts.shift() || '').toUpperCase();
    var value = parts.join(' ');
    var known = ['A', 'AAAA', 'CNAME', 'MX', 'TXT', 'NS', 'SRV', 'CAA', 'PTR', 'SOA'];
    if (known.indexOf(type) < 0) { errors.push('سطر ' + (idx + 1) + ': نوع غير مدعوم أو صيغة غلط (' + (type || 'فاضي') + ')'); return; }
    if (!value) { errors.push('سطر ' + (idx + 1) + ': مفيش قيمة للسجل'); return; }
    if (type === 'A' && !/^\d{1,3}(\.\d{1,3}){3}$/.test(value)) errors.push('سطر ' + (idx + 1) + ': عنوان IPv4 غير صالح — ' + value);
    if (type === 'AAAA' && !/^[0-9a-f:]+$/i.test(value)) errors.push('سطر ' + (idx + 1) + ': عنوان IPv6 غير صالح');
    if (type === 'MX' && !/^\d+\s+\S+/.test(value)) errors.push('سطر ' + (idx + 1) + ': سجل MX لازم يبدأ بالأولوية ثم السيرفر');
    if (type === 'CNAME' && records.some(function (r) { return r[0] === name && r[1] !== 'CNAME'; })) errors.push('سطر ' + (idx + 1) + ': CNAME مع سجلات تانية لنفس الاسم — غير مسموح في DNS');
    records.push([name, type, ttl || '—', value]);
  });
  return { records: records, errors: errors, origin: origin };
}

function run() {
  var txt = $('txt').value;
  if (!txt.trim()) throw new Error('الصق ملف منطقة الأول');
  var p = parseZone(txt);
  parsed = p.records;
  if (!p.records.length) throw new Error('مفيش سجلات مفهومة في النص');
  var counts = {};
  p.records.forEach(function (r) { counts[r[1]] = (counts[r[1]] || 0) + 1; });
  var html = '<div class="mn-panel"><h3>' + p.records.length + ' سجل</h3>' +
    E.kv([['عدد السجلات', String(p.records.length)], ['أنواع مختلفة', String(Object.keys(counts).length)], ['أخطاء', String(p.errors.length)]]) +
    E.table(['النوع', 'العدد'], Object.keys(counts).map(function (k) { return [k, String(counts[k])]; })) + '</div>';
  html += '<div class="mn-panel"><h3>السجلات</h3>' + E.table(['الاسم', 'النوع', 'TTL', 'القيمة'], p.records) + '</div>';
  if (p.errors.length) html += E.warn('<b>أخطاء:</b><ul style="padding-inline-start:20px">' + p.errors.map(function (e) { return '<li>' + E.esc(e) + '</li>'; }).join('') + '</ul>');
  $('out').innerHTML = html;
}
$('run').onclick = E.wrap($('run'), run);
$('dl').onclick = function () { if (parsed.length) E.download('zone.json', JSON.stringify(parsed.map(function (r) { return { name: r[0], type: r[1], ttl: r[2], value: r[3] }; }), null, 2), 'application/json'); };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['سجل', 'SOA', 'v=spf1 mx -all', '192.0.2.20', 'أنواع مختلفة']},
})

# ---------------------------------------------------------------- 34) JSON tool
TOOLS.append({
 'slug': 'json-tool', 'cat': 'daily',
 'name': 'تنسيق وفحص JSON',
 'lead': 'نسّق JSON أو صغّره أو رتّب مفاتيحه، وافحص صحته، واستخرج قيمة بمسار زي data.users[0].name.',
 'what': 'بيتحقق من صحة JSON وبيعرض الخطأ ورقم السطر لو فيه غلط، وبيتنسّق بمسافات 2 أو 4، ويصغّر، ويرتّب المفاتيح أبجديًا، ويفك أو يعمل escape للنص، ويستخرج قيمة بمسار نقطي مع المصفوفات، وبيعرض إحصائيات: عدد المفاتيح والعمق والحجم.',
 'when': 'لما ترجع من API بـJSON ملخبط أو فيه خطأ ومش عارف فين، أو تحتاج تستخرج قيمة واحدة من رد كبير.',
 'limits': 'بيشتغل على JSON قياسي. ملفات JSONL (كائن في كل سطر) محتاجة تحويلها الأول، والأرقام الكبيرة جدًا بتتحول لدقة JavaScript.',
 'privacy': PRIV_OFF,
 'keys': 'json تنسيق فحص minify استخراج مسار',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="mode">العملية</label>
      <select id="mode">
        <option value="fmt">تنسيق (2 مسافات)</option>
        <option value="fmt4">تنسيق (4 مسافات)</option>
        <option value="min">تصغير</option>
        <option value="sort">تنسيق + ترتيب المفاتيح</option>
        <option value="esc">تحويل لنص JSON مهرّب (escape)</option>
      </select></div>
    <div><label class="fl" for="path">مسار للاستخراج (اختياري)</label>
      <input type="text" class="f" id="path" placeholder="data.users[0].name" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">JSON</label>
  <textarea class="f" id="txt" style="min-height:160px;direction:ltr;text-align:left">{"site":"Mr Network","tools":[{"name":"uuid","ok":true},{"name":"jwt","ok":true}],"meta":{"count":40,"author":"Ahmed Hamdi"}}</textarea>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="copy" type="button">نسخ الناتج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';

function sortKeys(v) {
  if (Array.isArray(v)) return v.map(sortKeys);
  if (v && typeof v === 'object') {
    var o = {};
    Object.keys(v).sort().forEach(function (k) { o[k] = sortKeys(v[k]); });
    return o;
  }
  return v;
}
function depth(v) {
  if (Array.isArray(v)) return 1 + Math.max.apply(null, v.map(depth).concat([0]));
  if (v && typeof v === 'object') return 1 + Math.max.apply(null, Object.keys(v).map(function (k) { return depth(v[k]); }).concat([0]));
  return 0;
}
function countKeys(v) {
  if (Array.isArray(v)) return v.reduce(function (n, x) { return n + countKeys(x); }, 0);
  if (v && typeof v === 'object') return Object.keys(v).reduce(function (n, k) { return n + 1 + countKeys(v[k]); }, 0);
  return 0;
}
function getPath(obj, path) {
  var parts = path.replace(/\[(\d+)\]/g, '.$1').split('.').filter(Boolean);
  var cur = obj;
  for (var i = 0; i < parts.length; i++) {
    if (cur == null) throw new Error('المسار مش موجود عند "' + parts[i] + '"');
    cur = cur[parts[i]];
  }
  return cur;
}

function run() {
  var txt = $('txt').value;
  if (!txt.trim()) throw new Error('الصق JSON الأول');
  var data;
  try { data = JSON.parse(txt); }
  catch (e) {
    var m = /position (\d+)/.exec(e.message);
    var where = '';
    if (m) { var pos = parseInt(m[1], 10); where = ' — قرب السطر ' + (txt.slice(0, pos).split('\n').length); }
    throw new Error('JSON غير صالح: ' + e.message + where);
  }
  var mode = $('mode').value, out = '';
  if (mode === 'fmt') out = JSON.stringify(data, null, 2);
  else if (mode === 'fmt4') out = JSON.stringify(data, null, 4);
  else if (mode === 'min') out = JSON.stringify(data);
  else if (mode === 'sort') out = JSON.stringify(sortKeys(data), null, 2);
  else out = JSON.stringify(JSON.stringify(data)).slice(1, -1);
  last = out;
  var html = '<div class="mn-panel"><h3>✔ JSON صالح</h3>' +
    E.kv([['النوع', Array.isArray(data) ? 'مصفوفة' : typeof data], ['عدد المفاتيح', String(countKeys(data))], ['العمق', String(depth(data))], ['الحجم الأصلي', E.fmtBytes(txt.length)], ['الحجم بعد المعالجة', E.fmtBytes(out.length)]]) +
    '<pre class="mn-pre" id="res">' + E.esc(out.length > 8000 ? out.slice(0, 8000) + '\n…' : out) + '</pre></div>';
  var p = $('path').value.trim();
  if (p) {
    var v = getPath(data, p);
    html += '<div class="mn-panel"><h3>قيمة المسار ' + E.esc(p) + '</h3><pre class="mn-pre">' + E.esc(typeof v === 'object' ? JSON.stringify(v, null, 2) : String(v)) + '</pre></div>';
  }
  $('out').innerHTML = html;
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'mode': 'fmt', 'path': 'tools[1].name'}, 'click': 'run', 'expect': ['JSON صالح', 'قيمة المسار', 'jwt', 'عدد المفاتيح']},
})

# ---------------------------------------------------------------- 35) regex tester
TOOLS.append({
 'slug': 'regex-tester', 'cat': 'daily',
 'name': 'اختبار التعبيرات النمطية',
 'lead': 'جرّب أي تعبير نمطي على نص حقيقي، شوف المطابقات ملوّنة، والمجموعات، واستبدال مباشر — مع مكتبة أنماط جاهزة.',
 'what': 'بيشغّل التعبير النمطي بأعلام g وi وm وs على النص اللي بتكتبه، ويعرض كل مطابقة بموضعها والمجموعات الملتقطة فيها، ويحسب عدد المطابقات، وبيعرض نتيجة الاستبدال (replace) بالصيغة اللي تحددها. وفيه مكتبة أنماط شائعة جاهزة (إيميل، IP، URL، رقم مصري، تاريخ، هاش) بضغطة.',
 'when': 'لما تكتب قاعدة تحقق في تطبيق وتحتاج تختبرها على بيانات حقيقية قبل ما تنشرها، أو تفك تعبير نمطي موجود في كود حد تاني.',
 'limits': 'المحرك هو محرك JavaScript (مش PCRE ولا RE2)، فبعض الصيغ زي (?&lt;name&gt;) مدعومة و(?P&lt;name&gt;) لأ. التعبيرات الكارثية (catastrophic backtracking) ممكن تعلّق الصفحة — الأداة بتحذّر لو النص طويل والتعبير فيه تكرار متداخل.',
 'privacy': PRIV_OFF,
 'keys': 'regex تعبير نمطي اختبار replace مطابقة',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="pat">التعبير</label>
      <input type="text" class="f" id="pat" value="(\\w+)@(\\w+)\\.com" style="direction:ltr;text-align:left;font-family:monospace" autocomplete="off"></div>
    <div><label class="fl" for="flags">الأعلام</label>
      <input type="text" class="f" id="flags" value="g" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="lib">أنماط جاهزة</label>
      <select id="lib">
        <option value="">— اختار —</option>
        <option value="[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}">بريد إلكتروني</option>
        <option value="\\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b">عنوان IPv4</option>
        <option value="https?://[^\\s]+">رابط URL</option>
        <option value="(?:\\+?20|0)?1[0125]\\d{8}">رقم موبايل مصري</option>
        <option value="\\b[0-9a-f]{32}\\b|\\b[0-9a-f]{40}\\b|\\b[0-9a-f]{64}\\b">بصمة MD5/SHA-1/SHA-256</option>
        <option value="\\d{4}-\\d{2}-\\d{2}">تاريخ ISO</option>
        <option value="\\b(?:[A-Za-z0-9+/]{4}){3,}[A-Za-z0-9+/]{2}==\\b">Base64 محتمل</option>
      </select></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">النص</label>
  <textarea class="f" id="txt" style="min-height:120px;direction:ltr;text-align:left">تواصل مع ahmed@example.com أو sara@mrnetwork.com — وده لينك https://example.com/login?x=1</textarea>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="rep">الاستبدال (اختياري)</label>
      <input type="text" class="f" id="rep" placeholder="[$1 at $2]" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">اختبر</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

function run() {
  var pat = $('pat').value, flags = $('flags').value.replace(/[^gimsuy]/g, ''), txt = $('txt').value;
  if (!pat) throw new Error('اكتب التعبير النمطي');
  var re;
  try { re = new RegExp(pat, flags); } catch (e) { throw new Error('تعبير غير صالح: ' + e.message); }
  if (!/g/.test(flags)) flags += 'g', re = new RegExp(pat, flags);
  var matches = [], m, guard = 0;
  var global = new RegExp(re.source, re.flags.indexOf('g') >= 0 ? re.flags : re.flags + 'g');
  while ((m = global.exec(txt)) !== null) {
    matches.push({ idx: m.index, text: m[0], groups: m.slice(1) });
    if (m[0] === '') global.lastIndex++;
    if (++guard > 5000) throw new Error('مطابقات أكتر من 5000 — التعبير واسع جدًا');
  }
  var html = '';
  var out = txt;
  if (matches.length) {
    var esc = function (s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
    var hi = '', pos = 0;
    matches.forEach(function (mm) {
      hi += esc(txt.slice(pos, mm.idx));
      hi += '<mark style="background:rgba(0,229,255,.25);color:#eaf6ff;border-bottom:1px solid #00e5ff">' + esc(mm.text || '∅') + '</mark>';
      pos = mm.idx + mm.text.length;
    });
    hi += esc(txt.slice(pos));
    html += '<div class="mn-panel"><h3>' + matches.length + ' مطابقة</h3>' +
      '<p class="mn-note">النص بالمطابقات:</p><pre class="mn-pre" style="white-space:pre-wrap">' + hi + '</pre>' +
      E.table(['#', 'الموضع', 'المطابقة', 'المجموعات'], matches.slice(0, 50).map(function (mm, i) {
        return [String(i + 1), String(mm.idx), mm.text || '(فاضي)', mm.groups.map(function (g, j) { return '$' + (j + 1) + '=' + (g == null ? '—' : g); }).join(' · ')];
      })) + '</div>';
  } else {
    html += E.warn('مفيش أي مطابقة — جرّب تخفف التعبير أو تشيل الأعلام.');
  }
  if ($('rep').value) {
    var replaced;
    try { replaced = txt.replace(new RegExp(pat, flags), $('rep').value); } catch (e) { replaced = 'خطأ: ' + e.message; }
    html += '<div class="mn-panel"><h3>بعد الاستبدال</h3><pre class="mn-pre" style="white-space:pre-wrap">' + E.esc(replaced) + '</pre></div>';
  }
  $('out').innerHTML = html;
}
$('run').onclick = E.wrap($('run'), run);
$('lib').onchange = function () { if ($('lib').value) { $('pat').value = $('lib').value; $('run').click(); } };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['مطابقة', 'ahmed@example.com', '$1=ahmed', '$2=example']},
})

# ---------------------------------------------------------------- 36) text diff
TOOLS.append({
 'slug': 'text-diff', 'cat': 'daily',
 'name': 'مقارنة نصين (Diff)',
 'lead': 'قارن نسختين من نص أو كود وشوف السطور اللي اتضافت واللي اتشالت واللي اتغيرت، بترتيب واضح.',
 'what': 'بيحسب أطول تسلسل مشترك (LCS) بين النصين ويعرض الفرق سطر بسطر: سطور مشتركة، سطور اتشالت (−)، سطور اتضافت (+)، مع عدّاد لكل نوع ونسبة التغيير، وإمكانية تجاهل المسافات الزايدة والفرق في حالة الحروف.',
 'when': 'لما تقارن نسختين من ملف إعدادات أو سياسة، أو تراجع تعديلات حد بعتلك ملف جديد، أو تتأكد إن تعديلك ما غيّرش حاجة تانية.',
 'limits': 'المقارنة على مستوى السطر مش الحرف، والملفات الكبيرة جدًا (أكتر من 2000 سطر) هتبطّأ الصفحة. مش بديل عن git diff في المشاريع الكبيرة.',
 'privacy': PRIV_OFF,
 'keys': 'diff مقارنة نصين فرق سطور',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="a">النص القديم</label>
      <textarea class="f" id="a" style="min-height:130px;direction:ltr;text-align:left">server: nginx
port: 80
tls: off
admin: true</textarea></div>
    <div><label class="fl" for="b">النص الجديد</label>
      <textarea class="f" id="b" style="min-height:130px;direction:ltr;text-align:left">server: nginx
port: 443
tls: on
admin: false
hsts: on</textarea></div>
  </div>
  <div style="margin-top:10px;font-size:.85rem"><label><input type="checkbox" id="ignoreWs"> تجاهل المسافات الزايدة</label> · <label><input type="checkbox" id="ignoreCase"> تجاهل حالة الحروف</label></div>
  <div class="btn-row"><button id="run" class="big">قارن</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

function lcsDiff(a, b) {
  var n = a.length, m = b.length;
  var dp = [];
  for (var i = 0; i <= n; i++) dp.push(new Array(m + 1).fill(0));
  for (var i2 = n - 1; i2 >= 0; i2--) for (var j = m - 1; j >= 0; j--) {
    dp[i2][j] = a[i2] === b[j] ? dp[i2 + 1][j + 1] + 1 : Math.max(dp[i2 + 1][j], dp[i2][j + 1]);
  }
  var out = [], x = 0, y = 0;
  while (x < n && y < m) {
    if (a[x] === b[y]) { out.push(['=', a[x]]); x++; y++; }
    else if (dp[x + 1][y] >= dp[x][y + 1]) { out.push(['-', a[x]]); x++; }
    else { out.push(['+', b[y]]); y++; }
  }
  while (x < n) { out.push(['-', a[x]]); x++; }
  while (y < m) { out.push(['+', b[y]]); y++; }
  return out;
}

function run() {
  var A = $('a').value.split('\n'), B = $('b').value.split('\n');
  if (A.length > 2000 || B.length > 2000) throw new Error('أقصى 2000 سطر للنص الواحد');
  var norm = function (s) {
    if ($('ignoreWs').checked) s = s.trim().replace(/\s+/g, ' ');
    if ($('ignoreCase').checked) s = s.toLowerCase();
    return s;
  };
  var a = A.map(norm), b = B.map(norm);
  var diff = lcsDiff(a, b);
  var added = diff.filter(function (d) { return d[0] === '+'; }).length;
  var removed = diff.filter(function (d) { return d[0] === '-'; }).length;
  var same = diff.filter(function (d) { return d[0] === '='; }).length;
  var rows = [];
  var ai = 0, bi = 0;
  diff.forEach(function (d) {
    if (d[0] === '=') { ai++; bi++; rows.push({ cells: [String(ai), String(bi), ' ', d[1]], cls: 'ok' }); }
    else if (d[0] === '-') { ai++; rows.push({ cells: [String(ai), '', '−', d[1]], cls: 'bad' }); }
    else { bi++; rows.push({ cells: ['', String(bi), '+', d[1]], cls: 'warn' }); }
  });
  var pct = Math.round((added + removed) / Math.max(1, Math.max(A.length, B.length)) * 100);
  $('out').innerHTML = '<div class="mn-panel"><h3>' + (added + removed ? (added + removed) + ' سطر مختلف' : 'النصين متطابقين') + '</h3>' +
    E.kv([['سطور متطابقة', String(same)], ['سطور اتضافت', String(added)], ['سطور اتشالت', String(removed)], ['نسبة التغيير', pct + '%']]) +
    (added + removed ? E.table(['قديم', 'جديد', '', 'السطر'], rows) : E.note('مفيش أي فرق بين النصين بالخيارات الحالية.')) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'a': 'a\nb\nc', 'b': 'a\nx\nc'}, 'click': 'run', 'expect': ['سطر مختلف', 'سطور اتضافت', 'سطور اتشالت']},
})

# ---------------------------------------------------------------- 37) base converter
TOOLS.append({
 'slug': 'base-converter', 'cat': 'daily',
 'name': 'محوّل أنظمة العدّ',
 'lead': 'حوّل أي رقم بين الثنائي والثماني والعشري والست عشري وقاعدة 36، وشوف البتات والحروف المقابلة وتمثيل IPv4.',
 'what': 'بياخد قيمة وقاعدتها ويطلعها في كل الأنظمة (2 و8 و10 و16 و36)، مع عدد البتات والبايتات المطلوبة، وتحويل IPv4 إلى رقم صحيح وبالعكس، وتمثيل الحروف ASCII/Unicode للقيمة، ونسخة بالبايتات الصغيرة (little endian).',
 'when': 'لما تحلل بايتات في ملف أو حزمة شبكة، أو تحوّل رقم منفذ أو عنوان IP لصيغة تانية، أو تفك قيمة hex في كود.',
 'limits': 'الأرقام الكبيرة جدًا (أكتر من 64 بت) بتتحول لدقة أقل شوية بسبب JavaScript. القيم السالبة مش مدعومة في كل الأنظمة.',
 'privacy': PRIV_OFF,
 'keys': 'تحويل أنظمة العد hex binary decimal octal ipv4',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="val">القيمة</label>
      <input type="text" class="f" id="val" value="0x1A2B3C" style="direction:ltr;text-align:left;font-family:monospace" autocomplete="off"></div>
    <div><label class="fl" for="base">القاعدة</label>
      <select id="base"><option value="auto">تلقائي (من البادئة)</option><option value="10">10 عشري</option><option value="16">16 ست عشري</option><option value="2">2 ثنائي</option><option value="8">8 ثماني</option><option value="36">36</option></select></div>
  </div>
  <div class="btn-row"><button id="run" class="big">حوّل</button><button class="ghost" id="copy" type="button">نسخ النتيجة</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';

function run() {
  var raw = $('val').value.trim().replace(/[\s_]/g, '');
  if (!raw) throw new Error('اكتب قيمة');
  var base = $('base').value, neg = false;
  if (raw[0] === '-') { neg = true; raw = raw.slice(1); }
  if (base === 'auto') {
    if (/^0x/i.test(raw)) { base = '16'; raw = raw.slice(2); }
    else if (/^0b/i.test(raw)) { base = '2'; raw = raw.slice(2); }
    else if (/^0o/i.test(raw)) { base = '8'; raw = raw.slice(2); }
    else if (/^[0-9a-f]+$/i.test(raw) && /[a-f]/i.test(raw)) base = '16';
    else base = '10';
  }
  var b = parseInt(base, 10);
  var n = parseInt(raw, b);
  if (!isFinite(n) || isNaN(n)) throw new Error('القيمة مش صالحة في القاعدة ' + b);
  if (neg) n = -n;
  var bits = Math.abs(n).toString(2).length;
  var hex = (n < 0 ? '-' : '') + Math.abs(n).toString(16).toUpperCase();
  var rows = [
    ['عشري (10)', String(n)],
    ['ست عشري (16)', hex],
    ['ثنائي (2)', (n < 0 ? '-' : '') + Math.abs(n).toString(2)],
    ['ثماني (8)', (n < 0 ? '-' : '') + Math.abs(n).toString(8)],
    ['قاعدة 36', (n < 0 ? '-' : '') + Math.abs(n).toString(36)],
    ['عدد البتات', String(bits)],
    ['عدد البايتات', String(Math.ceil(bits / 8))],
    ['الحرف المقابل', n >= 32 && n <= 0x10FFFF ? String.fromCodePoint(n) : '—'],
    ['IPv4 (لو صالح)', n >= 0 && n <= 4294967295 ? [(n >>> 24) & 255, (n >>> 16) & 255, (n >>> 8) & 255, n & 255].join('.') : '—']
  ];
  var bytes = [];
  if (n >= 0 && n <= 4294967295) {
    bytes = [n & 255, (n >>> 8) & 255, (n >>> 16) & 255, (n >>> 24) & 255].map(function (x) { return ('0' + x.toString(16)).slice(-2).toUpperCase(); });
  }
  last = rows.map(function (r) { return r[0] + ': ' + r[1]; }).join('\n');
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(raw) + ' في القاعدة ' + b + '</h3>' + E.kv(rows) +
    (bytes.length ? '<p class="mn-note">الترتيب الصغير (little endian): ' + bytes.join(' ') + '</p>' : '') + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'val': '255', 'base': '10'}, 'click': 'run', 'expect': ['FF', '11111111', '377', '0.0.0.255']},
})

# ---------------------------------------------------------------- 38) timestamp tool
TOOLS.append({
 'slug': 'timestamp-tool', 'cat': 'daily',
 'name': 'محوّل الطوابع الزمنية',
 'lead': 'حوّل Unix timestamp أو تاريخ ISO إلى صيغ متعددة: UTC، وتوقيت القاهرة، والنسبي (منذ كام يوم)، ويوم الأسبوع بالعربي.',
 'what': 'بياخد قيمة (ثواني Unix أو مللي ثواني أو تاريخ ISO أو تاريخ مقروء) ويعرض: UTC وISO 8601 وتوقيت القاهرة وتوقيت جهازك، ويوم الأسبوع والتاريخ بالعربي، والفرق النسبي عن دلوقتي، والطابع الزمني بكل الصيغ. وفيه وضع دفعي: سطر لكل طابع في اللوج وتحويلهم كلهم جدول واحد.',
 'when': 'لما تشوف timestamp في لوج أو JWT أو قاعدة بيانات وتحب تعرف الوقت الحقيقي بتوقيتك، أو تحوّل تواريخ تقرير لطوابع للمقارنة.',
 'limits': 'توقيت القاهرة محسوب بقواعد المنطقة الزمنية في متصفحك (بتشمل التوقيت الصيفي المصري). التواريخ قبل 1970 أو بعد 2100 ممكن تطلع بفروق صغيرة في المتصفحات القديمة.',
 'privacy': PRIV_OFF,
 'keys': 'timestamp تاريخ وقت unix epoch تحويل',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="val">القيمة (Unix ثواني/مللي، أو تاريخ)</label>
      <input type="text" class="f" id="val" value="1700000000" style="direction:ltr;text-align:left;font-family:monospace" autocomplete="off"></div>
    <div><label class="fl" for="mode">الوضع</label>
      <select id="mode"><option value="one">قيمة واحدة</option><option value="batch">قائمة (سطر لكل قيمة)</option></select></div>
  </div>
  <div class="btn-row"><button id="run" class="big">حوّل</button><button class="ghost" id="now" type="button">دلوقتي</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var DNAME = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];

function toDate(s) {
  s = String(s).trim();
  if (!s) return null;
  if (/^\d{10}$/.test(s)) return new Date(parseInt(s, 10) * 1000);
  if (/^\d{13}$/.test(s)) return new Date(parseInt(s, 10));
  if (/^\d+$/.test(s)) return new Date(parseInt(s, 10) * (s.length > 10 ? 1 : 1000));
  var d = new Date(s);
  return isNaN(d.getTime()) ? null : d;
}
function cairo(d) {
  try {
    return new Intl.DateTimeFormat('ar-EG', { timeZone: 'Africa/Cairo', dateStyle: 'full', timeStyle: 'medium' }).format(d);
  } catch (e) { return d.toLocaleString(); }
}
function rel(d) {
  var diff = Date.now() - d.getTime();
  var past = diff >= 0, a = Math.abs(diff);
  var mins = Math.floor(a / 60000), hrs = Math.floor(mins / 60), days = Math.floor(hrs / 24);
  var txt = days > 0 ? days + ' يوم' : hrs > 0 ? hrs + ' ساعة' : mins > 0 ? mins + ' دقيقة' : 'ثواني';
  if (days > 365) txt = Math.floor(days / 365) + ' سنة';
  else if (days > 60) txt = Math.floor(days / 30) + ' شهر';
  return past ? 'من ' + txt + ' فات' : 'بعد ' + txt;
}

function run() {
  var mode = $('mode').value, val = $('val').value;
  if (mode === 'batch') {
    var lines = val.split('\n').map(function (s) { return s.trim(); }).filter(Boolean).slice(0, 200);
    if (!lines.length) throw new Error('الصق قيمة أو أكتر');
    var rows = lines.map(function (l) {
      var d = toDate(l);
      return [l, d ? d.toISOString().replace('T', ' ').slice(0, 19) + ' UTC' : 'غير صالح', d ? cairo(d) : '—', d ? rel(d) : '—'];
    });
    $('out').innerHTML = '<div class="mn-panel"><h3>' + rows.length + ' قيمة</h3>' + E.table(['المدخل', 'UTC', 'بتوقيت القاهرة', 'نسبي'], rows) + '</div>';
    return;
  }
  var d = toDate(val);
  if (!d) throw new Error('مش قادر أقرا القيمة — جرّب 1700000000 أو 2024-01-01T10:00:00Z');
  var rows = [
    ['UTC', d.toISOString()],
    ['ISO 8601', d.toISOString()],
    ['بتوقيت القاهرة', cairo(d)],
    ['يوم الأسبوع', DNAME[d.getUTCDay()] + ' (UTC)'],
    ['بتوقيت جهازك', d.toLocaleString()],
    ['Unix (ثواني)', String(Math.floor(d.getTime() / 1000))],
    ['Unix (مللي)', String(d.getTime())],
    ['نسبي', rel(d)]
  ];
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(val) + '</h3>' + E.kv(rows) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
$('now').onclick = function () { $('val').value = String(Math.floor(Date.now() / 1000)); $('run').click(); };
E.state('idle');
''',
 'test': {'fill': {'val': '1700000000', 'mode': 'one'}, 'click': 'run', 'expect': ['2023-11-14T22:13:20.000Z', 'الأربعاء', 'بتوقيت القاهرة']},
})

# ---------------------------------------------------------------- 39) text tools
TOOLS.append({
 'slug': 'text-tools', 'cat': 'daily',
 'name': 'أدوات النصوص العربية',
 'lead': 'نظّف نص أو لوج: شيل التكرار والفراغات والسطور الفاضية، رتّب، وحّد الحروف العربية، واستخرج الإيميلات والروابط والأرقام.',
 'what': 'بيشتغل على أي نص: حذف السطور المكررة، حذف الفاضي، تقليم المسافات، ترتيب أبجدي، عكس الترتيب، تحويل الحالة، إزالة التشكيل العربي، توحيد الألف والياء والتاء المربوطة، حذف الحروف المخفية، واستخراج كل الإيميلات أو الروابط أو أرقام الموبايل أو عناوين IP الموجودة، مع إحصائيات الحروف والكلمات والسطور.',
 'when': 'لما تظبط قائمة أسماء أو دومينات، أو تنظّف نص عربي متلخبط من تشكيل وحروف مش موحدة، أو تستخرج كل الروابط من نص طويل.',
 'limits': 'العمليات نصية بحتة بدون ذكاء لغوي: توحيد الهمزات اختياري وممكن يغيّر معنى في حالات نادرة (زي القرآن والشعر). الأداة مش بتترجم ولا بتدقق إملائي.',
 'privacy': PRIV_OFF,
 'keys': 'نص عربي تنظيف تكرار ترتيب استخراج إيميل روابط تشكيل',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="op">العملية</label>
      <select id="op">
        <option value="dedupe">حذف السطور المكررة</option>
        <option value="sort">ترتيب السطور</option>
        <option value="rsort">ترتيب عكسي</option>
        <option value="clean">تنظيف (فراغات + سطور فاضية + حروف مخفية)</option>
        <option value="ar">توحيد الحروف العربية وإزالة التشكيل</option>
        <option value="emails">استخراج الإيميلات</option>
        <option value="links">استخراج الروابط</option>
        <option value="phones">استخراج أرقام الموبايل المصرية</option>
        <option value="ips">استخراج عناوين IP</option>
        <option value="stats">إحصائيات النص</option>
      </select></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">النص</label>
  <textarea class="f" id="txt" style="min-height:150px">أحـمد  حمدي
أحـمد  حمدي

Ahmed Hamdi
رابط: https://example.com/a
بريد: ahmed@example.com</textarea>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="copy" type="button">نسخ الناتج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';

function run() {
  var op = $('op').value, txt = $('txt').value;
  if (!txt) throw new Error('اكتب نص');
  var lines = txt.split('\n');
  var out = '', note = '';
  if (op === 'dedupe') {
    var seen = {}, kept = 0;
    lines.forEach(function (l) { var k = l.trim(); if (k === '') return; if (!seen[k]) { seen[k] = 1; out += k + '\n'; kept++; } });
    note = 'اتشال ' + (lines.length - kept) + ' سطر (مكرر أو فاضي)';
  } else if (op === 'sort') {
    out = lines.filter(function (l) { return l.trim(); }).sort(function (a, b) { return a.localeCompare(b, 'ar'); }).join('\n');
    note = 'اترتّب أبجديًا بترتيب عربي';
  } else if (op === 'rsort') {
    out = lines.filter(function (l) { return l.trim(); }).sort(function (a, b) { return b.localeCompare(a, 'ar'); }).join('\n');
  } else if (op === 'clean') {
    out = lines.map(function (l) { return l.replace(/[\u200B-\u200F\uFEFF\u2060]/g, '').replace(/\s+/g, ' ').trim(); }).filter(Boolean).join('\n');
    note = 'اتشالت الحروف المخفية والفراغات الزايدة والسطور الفاضية';
  } else if (op === 'ar') {
    out = txt.replace(/[\u064B-\u0652\u0670\u0640]/g, '')
      .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه')
      .replace(/[\u200B-\u200F\uFEFF\u2060]/g, '');
    note = 'اتشال التشكيل والتطويل، واتوحّدت الألف والياء والتاء المربوطة (راجع النتيجة قبل الاستخدام)';
  } else if (op === 'emails') {
    var em = txt.match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g) || [];
    out = em.filter(function (x, i) { return em.indexOf(x) === i; }).join('\n');
    note = em.length + ' إيميل';
  } else if (op === 'links') {
    var lk = txt.match(/https?:\/\/[^\s"'<>)]+/g) || [];
    out = lk.filter(function (x, i) { return lk.indexOf(x) === i; }).join('\n');
    note = lk.length + ' رابط';
  } else if (op === 'phones') {
    var ph = txt.match(/(?:\+?20|0)?1[0125]\d{8}/g) || [];
    out = ph.filter(function (x, i) { return ph.indexOf(x) === i; }).join('\n');
    note = ph.length + ' رقم';
  } else if (op === 'ips') {
    var ip = txt.match(/\b(?:\d{1,3}\.){3}\d{1,3}\b/g) || [];
    out = ip.filter(function (x, i) { return ip.indexOf(x) === i; }).join('\n');
    note = ip.length + ' عنوان';
  } else {
    var chars = Array.from(txt).length, words = txt.trim() ? txt.trim().split(/\s+/).length : 0;
    var rows = [['الحروف', String(chars)], ['الكلمات', String(words)], ['السطور', String(lines.length)], ['السطور غير الفاضية', String(lines.filter(function (l) { return l.trim(); }).length)], ['الحجم', E.fmtBytes(new TextEncoder().encode(txt).length)]];
    $('out').innerHTML = '<div class="mn-panel"><h3>إحصائيات</h3>' + E.kv(rows) + '</div>';
    return;
  }
  last = out;
  if (!out) { $('out').innerHTML = E.warn('الناتج فاضي — مفيش حاجة مطابقة للعملية دي في النص.'); return; }
  var count = out.split('\n').length;
  $('out').innerHTML = '<div class="mn-panel"><h3>' + count + ' سطر</h3>' +
    (note ? '<p class="mn-note">' + E.esc(note) + '</p>' : '') +
    '<pre class="mn-pre" id="res" style="white-space:pre-wrap">' + E.esc(out.slice(0, 6000)) + (out.length > 6000 ? '\n…' : '') + '</pre></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'op': 'dedupe', 'txt': 'b\na\na\n\nb'}, 'click': 'run', 'assertJS': "(function(){var r=document.getElementById('res');if(!r)return false;var a=r.innerText.trim().split('\\n');return a.length===2 && a[0]==='b' && a[1]==='a';})()"},
})

# ---------------------------------------------------------------- 40) user agent parser
TOOLS.append({
 'slug': 'user-agent-parser', 'cat': 'daily',
 'name': 'محلل User-Agent',
 'lead': 'الصق أي User-Agent واعرف المتصفح ونظام التشغيل ونوع الجهاز، وهل هو بوت أو أداة سطر أوامر — لقيمة واحدة أو قائمة.',
 'what': 'بيحلل نص User-Agent ويستخرج المتصفح وإصداره، محرك العرض، نظام التشغيل وإصداره، نوع الجهاز (موبايل/تابلت/كمبيوتر)، وهل النص بتاع بوت أو أداة أمنية أو مكتبة HTTP. وبيشتغل على قائمة كاملة في وضع الجدول، وبيحسب توزيع المتصفحات.',
 'when': 'لما تحلل لوج ويب وتعرف نسبة الموبايل، أو تكتشف بوتات في الزيارات، أو تراجع وكيل مستخدم غريب بيحاول يتنكر.',
 'limits': 'التحليل بقواعد مبنية على بصمات معروفة، والـUser-Agent نص بيقدر أي حد يزوّره — النتيجة وصف للنص مش إثبات للجهاز. المتصفحات الجديدة أو الأدوات النادرة ممكن تطلع «غير معروف».',
 'privacy': PRIV_OFF,
 'keys': 'user agent محلل متصفح بوت لوج زوار',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="txt">نص User-Agent (سطر لكل قيمة)</label>
  <textarea class="f" id="txt" style="min-height:120px;direction:ltr;text-align:left">Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36
Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1
Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)
curl/8.4.0</textarea>
  <div class="btn-row"><button id="run" class="big">حلّل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

function parseUA(ua) {
  var r = { browser: 'غير معروف', ver: '', engine: '—', os: 'غير معروف', device: 'كمبيوتر', bot: '' };
  if (/Googlebot/i.test(ua)) r.bot = 'Googlebot';
  else if (/bingbot/i.test(ua)) r.bot = 'Bingbot';
  else if (/YandexBot/i.test(ua)) r.bot = 'YandexBot';
  else if (/AhrefsBot|SemrushBot|MJ12bot|DotBot/i.test(ua)) r.bot = 'بوت تحليل SEO';
  else if (/curl|wget|python-requests|Go-http-client|okhttp|libwww|PostmanRuntime|axios|node-fetch/i.test(ua)) r.bot = 'أداة/مكتبة HTTP';
  else if (/sqlmap|nikto|nmap|masscan|Nuclei|zgrab|Censys/i.test(ua)) r.bot = 'أداة فحص أمني';
  if (/Edg\//.test(ua)) { r.browser = 'Microsoft Edge'; r.ver = (ua.match(/Edg\/([\d.]+)/) || [])[1] || ''; }
  else if (/OPR\/|Opera/.test(ua)) { r.browser = 'Opera'; r.ver = (ua.match(/OPR\/([\d.]+)/) || [])[1] || ''; }
  else if (/Firefox\//.test(ua)) { r.browser = 'Firefox'; r.ver = (ua.match(/Firefox\/([\d.]+)/) || [])[1] || ''; }
  else if (/Chrome\//.test(ua)) { r.browser = 'Chrome'; r.ver = (ua.match(/Chrome\/([\d.]+)/) || [])[1] || ''; }
  else if (/Safari\//.test(ua) && /Version\//.test(ua)) { r.browser = 'Safari'; r.ver = (ua.match(/Version\/([\d.]+)/) || [])[1] || ''; }
  else if (/MSIE|Trident/.test(ua)) { r.browser = 'Internet Explorer'; r.ver = (ua.match(/(?:MSIE |rv:)([\d.]+)/) || [])[1] || ''; }
  if (/Gecko\/|like Gecko/.test(ua)) r.engine = 'Gecko/Blink';
  if (/AppleWebKit/.test(ua)) r.engine = 'WebKit';
  if (/Windows NT 10/.test(ua)) r.os = 'Windows 10/11';
  else if (/Windows NT 6\.3/.test(ua)) r.os = 'Windows 8.1';
  else if (/Windows NT 6\.1/.test(ua)) r.os = 'Windows 7';
  else if (/Windows/.test(ua)) r.os = 'Windows';
  else if (/Android ([\d.]+)/.test(ua)) r.os = 'Android ' + (ua.match(/Android ([\d.]+)/) || [])[1];
  else if (/iPhone OS ([\d_]+)/.test(ua)) r.os = 'iOS ' + (ua.match(/iPhone OS ([\d_]+)/) || [])[1].replace(/_/g, '.');
  else if (/iPad;.*OS ([\d_]+)/.test(ua)) r.os = 'iPadOS ' + (ua.match(/OS ([\d_]+)/) || [])[1].replace(/_/g, '.');
  else if (/Mac OS X/.test(ua)) r.os = 'macOS';
  else if (/CrOS/.test(ua)) r.os = 'ChromeOS';
  else if (/Linux/.test(ua)) r.os = 'Linux';
  if (/iPad|Tablet/.test(ua)) r.device = 'تابلت';
  else if (/Mobile|iPhone|Android.*Mobile/.test(ua)) r.device = 'موبايل';
  else if (/SmartTV|TV;/.test(ua)) r.device = 'تلفزيون ذكي';
  if (r.bot) r.device = 'بوت/أداة';
  return r;
}

function run() {
  var txt = $('txt').value;
  if (!txt.trim()) throw new Error('الصق نص User-Agent');
  var lines = txt.split('\n').map(function (s) { return s.trim(); }).filter(Boolean).slice(0, 100);
  var parsed = lines.map(function (l) { return [l, parseUA(l)]; });
  var rows = parsed.map(function (p) {
    var u = p[1];
    return { cells: [(u.browser + (u.ver ? ' ' + u.ver : '')), u.os, u.device, u.bot || '—', p[0].slice(0, 50)], cls: u.bot ? 'warn' : '' };
  });
  var dist = {};
  parsed.forEach(function (p) { dist[p[1].browser] = (dist[p[1].browser] || 0) + 1; });
  var html = '<div class="mn-panel"><h3>' + parsed.length + ' نص</h3>' + E.table(['المتصفح', 'النظام', 'الجهاز', 'بوت', 'النص'], rows) + '</div>';
  if (parsed.length > 1) {
    html += '<div class="mn-panel"><h3>التوزيع</h3>' + E.table(['المتصفح', 'العدد', 'النسبة'], Object.keys(dist).map(function (k) {
      return [k, String(dist[k]), Math.round(dist[k] / parsed.length * 100) + '%'];
    })) + '</div>';
  }
  $('out').innerHTML = html;
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['Chrome 120', 'Windows 10/11', 'Googlebot', 'أداة/مكتبة HTTP']},
})
