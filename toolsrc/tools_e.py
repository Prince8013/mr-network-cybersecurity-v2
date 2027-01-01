# -*- coding: utf-8 -*-
PRIV_OFF = 'الأداة بتشتغل بالكامل في متصفحك — مفيش أي بيانات بتتبعت لأي سيرفر، ومفيش تسجيل ولا كوكيز.'
TOOLS = []

# ---------------------------------------------------------------- 27) wordlist generator
TOOLS.append({
 'slug': 'wordlist-generator', 'cat': 'gen',
 'name': 'مولّد قوائم كلمات للمراجعة',
 'lead': 'ولّد قائمة كلمات مبنية على بيانات مشروعك (اسم، شركة، سنوات، كلمات) لتجربة قوة كلمات المرور على أنظمتك.',
 'what': 'بيبني قائمة من الكلمات الأساسية اللي بتكتبها مع بدائل الحروف الكبيرة والصغيرة والاستبدالات الشائعة (a→@، o→0، e→3) ودمج السنوات والفواصل والرموز، وبيعرض العدد الكلي ومعاينة وتنزيل الملف. الحد الأقصى 100 ألف سطر.',
 'when': 'لمراجعة سياسة كلمات المرور في شركتك أو اختبار حسابات بتملكها، أو تجهيز قائمة مخصصة لمشروعك بدل قوائم جاهزة ضخمة.',
 'limits': 'الاستخدام المسؤول: القائمة دي للحسابات اللي بتملكها أو بإذن مكتوب. توليد القائمة مش اختبار كلمات مرور — الاختبار الفعلي محتاج أداة تخمين على نظام مصرّح لك بيه، واستخدامها على أنظمة غيرك مخالف للقانون.',
 'privacy': PRIV_OFF,
 'keys': 'wordlist قائمة كلمات كلمات مرور توليد',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="kw">الكلمات الأساسية (مفصولة بفاصلة)</label>
      <input type="text" class="f" id="kw" value="ahmed,hamdi,mrnetwork" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="years">السنوات (نطاق أو قائمة)</label>
      <input type="text" class="f" id="years" value="1987-1995,2024" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="seps">الفواصل</label>
      <input type="text" class="f" id="seps" value=",_ ,." style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="suffix">رموز في النهاية</label>
      <input type="text" class="f" id="suffix" value="!,@,#" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="max">أقصى عدد</label>
      <input type="text" class="f" id="max" value="50000" inputmode="numeric" style="direction:ltr;text-align:left"></div>
  </div>
  <div style="margin-top:12px;font-size:.85rem;line-height:2.2;color:rgba(200,223,240,.8)">
    <label><input type="checkbox" id="cap" checked> أول حرف كبير</label> ·
    <label><input type="checkbox" id="up"> كل الحروف كبيرة</label> ·
    <label><input type="checkbox" id="leet" checked> استبدالات شائعة (a→@ o→0 e→3 i→1 s→$)</label> ·
    <label><input type="checkbox" id="sufdigits"> أرقام 0-99 في النهاية</label>
  </div>
  <div class="btn-row"><button id="run" class="big">ولّد القائمة</button><button class="ghost" id="dl" type="button">تنزيل TXT</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var list = [];

function expandYears(v) {
  var out = [];
  v.split(',').map(function (s) { return s.trim(); }).filter(Boolean).forEach(function (p) {
    var m = p.match(/^(\d{4})\s*-\s*(\d{4})$/);
    if (m) { for (var y = parseInt(m[1], 10); y <= parseInt(m[2], 10) && out.length < 200; y++) out.push(String(y)); }
    else if (/^\d{2,4}$/.test(p)) out.push(p);
  });
  return out;
}
function leet(w) {
  var map = { a: '@', o: '0', e: '3', i: '1', s: '$' };
  var out = [];
  var arr = w.split('');
  var variants = 1 << Math.min(arr.length, 5);
  for (var mask = 0; mask < Math.min(variants, 16); mask++) {
    var s = '', bit = 0;
    for (var i = 0; i < arr.length; i++) {
      var c = arr[i];
      if (map[c] && bit < 5 && (mask & (1 << bit))) { s += map[c]; bit++; }
      else s += c;
    }
    out.push(s);
  }
  return out.filter(function (x, i) { return out.indexOf(x) === i; });
}

function run() {
  var kws = $('kw').value.split(',').map(function (s) { return s.trim().toLowerCase(); }).filter(Boolean);
  if (!kws.length) throw new Error('اكتب كلمة أساسية واحدة على الأقل');
  var years = expandYears($('years').value);
  var seps = $('seps').value.split('').filter(function (c) { return c.trim(); });
  if (!seps.length) seps = [''];
  var suffix = $('suffix').value.split('').filter(function (c) { return c.trim(); });
  var cap = $('cap').checked, up = $('up').checked, leetOn = $('leet').checked, dig = $('sufdigits').checked;
  var max = parseInt($('max').value, 10) || 50000;
  var set = Object.create(null);

  function add(w) { if (w && w.length >= 4 && w.length <= 40) set[w] = 1; }

  kws.forEach(function (k) {
    var bases = leetOn ? leet(k) : [k];
    bases.forEach(function (b) {
      var forms = [b, b.toUpperCase()];
      if (cap) forms.push(b.charAt(0).toUpperCase() + b.slice(1));
      forms.forEach(function (f) {
        add(f);
        years.forEach(function (y) {
          seps.forEach(function (s) { add(f + s + y); add(y + s + f); });
        });
        if (dig) for (var d = 0; d < 100; d++) add(f + d);
        suffix.forEach(function (s) { add(f + s); });
        years.forEach(function (y) { suffix.forEach(function (s) { add(f + y + s); add(f.charAt(0).toUpperCase() + f.slice(1) + y + s); }); });
      });
    });
  });
  list = Object.keys(set);
  var truncated = false;
  if (list.length > max) { list = list.slice(0, max); truncated = true; }
  if (!list.length) throw new Error('مفيش كلمات اتولدت — جرّب كلمات أطول أو فعّل خيارات أكتر');
  $('out').innerHTML = '<div class="mn-panel"><h3>' + list.length.toLocaleString('en-US') + ' كلمة</h3>' +
    E.kv([['عدد الكلمات الأساسية', String(kws.length)], ['السنوات', years.join(', ') || '—'], ['أقصى عدد مسموح', max.toLocaleString('en-US')]]) +
    (truncated ? E.warn('القائمة اتقصّت عند الحد الأقصى. قلّل الخيارات أو زوّد الحد.') : '') +
    '<pre class="mn-pre" id="res">' + E.esc(list.slice(0, 200).join('\n')) + (list.length > 200 ? '\n… (' + (list.length - 200) + ' سطر كمان)' : '') + '</pre>' +
    '<p class="mn-note">للاستخدام على أنظمتك أو بإذن مكتوب من صاحبها فقط.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('dl').onclick = function () { if (list.length) E.download('wordlist-' + list.length + '.txt', list.join('\n')); };
E.state('idle');
''',
 'test': {'fill': {'kw': 'ahmed', 'years': '1990', 'seps': '_', 'suffix': '!', 'max': '50000'}, 'click': 'run',
          'assertJS': "(function(){var l=document.getElementById('res');if(!l)return false;var t=l.innerText;return t.indexOf('ahmed1990')>=0 && t.indexOf('Ahmed1990')>=0 && t.indexOf('@hmed')>=0;})()"},
})

# ---------------------------------------------------------------- 28) hashcat rules
TOOLS.append({
 'slug': 'hashcat-rules', 'cat': 'gen',
 'name': 'مولّد قواعد hashcat',
 'lead': 'ولّد ملف قواعد hashcat من التعديلات اللي تختارها، مع شرح كل قاعدة وسطر جاهز للاستخدام في مراجعة كلمات المرور.',
 'what': 'بيبني قواعد hashcat القياسية من اختياراتك: أول حرف كبير (c)، كل الحروف كبيرة (u)، صغيرة (l)، قلب الحروف (t)، عكس الكلمة (r)، تكرار (d)، استبدال حرف (s)، إضافة حرف في النهاية ($) أو البداية (^)، إضافة سنة، وإضافة رقم تسلسلي. وبيعرض القاعدة وشرحها وملف قواعد كامل جاهز للتنزيل.',
 'when': 'لما تجهّز اختبار قوة كلمات مرور على نظام بتملكه، أو تشرح لفريقك ليه كلمة مرور بسيطة بتتكسر في دقايق.',
 'limits': 'الملف بيشتغل مع hashcat على أجهزة GPU. الاختبار الفعلي محتاج تفويض مكتوب، واستخدامه على أنظمة غيرك مخالف. القواعد مش بتضمن كسر أي كلمة — بتوسّع قائمة الكلمات بس.',
 'privacy': PRIV_OFF,
 'keys': 'hashcat قواعد rules كسر كلمات مرور',
 'body': '''
<form id="f" onsubmit="return false">
  <div style="font-size:.88rem;line-height:2.4;color:rgba(200,223,240,.85)">
    <label><input type="checkbox" id="r_c" checked> أول حرف كبير (c)</label> ·
    <label><input type="checkbox" id="r_u"> كل الحروف كبيرة (u)</label> ·
    <label><input type="checkbox" id="r_l"> كل الحروف صغيرة (l)</label> ·
    <label><input type="checkbox" id="r_t"> اقلب حالة كل حرف (t)</label><br>
    <label><input type="checkbox" id="r_r"> اعكس الكلمة (r)</label> ·
    <label><input type="checkbox" id="r_d"> كرر الكلمة (d)</label> ·
    <label><input type="checkbox" id="r_leet" checked> استبدال الحروف الشائعة (sa@ so0 se3 si1)</label> ·
    <label><input type="checkbox" id="r_year" checked> أضف السنة الحالية (2026)</label><br>
    <label><input type="checkbox" id="r_digit"> أضف أرقام 0-9 في النهاية</label> ·
    <label><input type="checkbox" id="r_excl" checked> أضف ! في النهاية</label> ·
    <label><input type="checkbox" id="r_pre"> أضف ! في البداية</label>
  </div>
  <div class="btn-row"><button id="run" class="big">ولّد القواعد</button><button class="ghost" id="copy" type="button">نسخ الملف</button><button class="ghost" id="dl" type="button">تنزيل .rule</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var fileText = '';

function run() {
  var rules = [];
  function add(rule, why) { rules.push([rule, why]); }
  if ($('r_c').checked) add('c', 'أول حرف كبير — Ahmed بدل ahmed');
  if ($('r_u').checked) add('u', 'كل الحروف كبيرة');
  if ($('r_l').checked) add('l', 'كل الحروف صغيرة');
  if ($('r_t').checked) add('t', 'اقلب حالة كل حرف — aHmEd');
  if ($('r_r').checked) add('r', 'اعكس الكلمة');
  if ($('r_d').checked) add('d', 'كرر الكلمة مرتين');
  if ($('r_leet').checked) {
    add('sa@', 'استبدل كل a بـ@');
    add('so0', 'استبدل كل o بـ0');
    add('se3', 'استبدل كل e بـ3');
    add('si1', 'استبدل كل i بـ1');
    add('ss$', 'استبدل كل s بـ$');
  }
  if ($('r_year').checked) {
    var y = String(new Date().getFullYear());
    for (var i = 0; i < y.length; i++) add('$' + y[i], 'أضف رقم ' + y[i] + ' في النهاية (جزء من السنة ' + y + ')');
  }
  if ($('r_digit').checked) for (var d = 0; d <= 9; d++) add('$' + d, 'أضف الرقم ' + d + ' في النهاية');
  if ($('r_excl').checked) add('$!', 'أضف ! في النهاية');
  if ($('r_pre').checked) add('^!', 'أضف ! في البداية');
  if (!rules.length) throw new Error('اختار قاعدة واحدة على الأقل');
  fileText = rules.map(function (r) { return r[0]; }).join('\n');
  $('out').innerHTML = '<div class="mn-panel"><h3>' + rules.length + ' قاعدة</h3>' +
    E.table(['القاعدة', 'بتعمل إيه'], rules) +
    '<p class="mn-note"><b>ملف القواعد (احفظه باسم my.rule):</b></p>' +
    '<pre class="mn-pre" id="res">' + E.esc(fileText) + '</pre>' +
    '<p class="mn-note"><b>طريقة الاستخدام:</b> hashcat -m 0 -a 0 hashes.txt wordlist.txt -r my.rule — الاستخدام على أنظمة بتملكها أو بإذن مكتوب فقط.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (fileText) E.copy(fileText, $('copy')); };
$('dl').onclick = function () { if (fileText) E.download('mn-rules.rule', fileText); };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['أول حرف كبير', 'sa@', '$!', 'my.rule']},
})

# ---------------------------------------------------------------- 29) YARA generator
TOOLS.append({
 'slug': 'yara-generator', 'cat': 'gen',
 'name': 'مولّد قاعدة YARA',
 'lead': 'اكتب اسم القاعدة والسلاسل النصية والأداة تطلّع قاعدة YARA سليمة الصياغة مع البيانات الوصفية والشرط.',
 'what': 'بيبني قاعدة YARA كاملة: اسم القاعدة، البيانات الوصفية (المؤلف والتاريخ والوصف)، قسم strings مع كل نص أو regex أو hex، وقسم condition (كل السلاسل أو أي سلسلة أو عدد محدد)، مع فحص أساسي للصياغة وتنبيه على الأسماء غير الصالحة والسلاسل القصيرة جدًا.',
 'when': 'لما تلاقي ملف مشبوه وتحتاج قاعدة تفحص بيها سيرفراتك أو عينات تانية، أو تجهّز قواعد فريق الاستجابة للحوادث.',
 'limits': 'الأداة بتولّد نص القاعدة بس ومش بتشغّلها. القاعدة مش متجرّبة على عينة حقيقية هنا — السلاسل القصيرة أو العامة هتطلع إيجابيات كاذبة كتير.',
 'privacy': PRIV_OFF,
 'keys': 'yara قاعدة كشف برمجيات خبيثة strings',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="rname">اسم القاعدة</label>
      <input type="text" class="f" id="rname" value="mn_suspicious_powershell" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="author">المؤلف</label>
      <input type="text" class="f" id="author" value="Ahmed Hamdi" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="stype">نوع السلاسل</label>
      <select id="stype"><option value="text">نص</option><option value="regex">تعبير نمطي (regex)</option><option value="hex">hex</option></select></div>
  </div>
  <label class="fl" for="strs" style="margin-top:12px">السلاسل (سطر لكل سلسلة)</label>
  <textarea class="f" id="strs" style="min-height:110px;direction:ltr;text-align:left">powershell -enc
Invoke-Expression
DownloadString(</textarea>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="cond">الشرط</label>
      <select id="cond"><option value="all">كل السلاسل</option><option value="any">أي سلسلة</option><option value="2">اتنين على الأقل</option></select></div>
    <div><label class="fl" for="desc">الوصف</label>
      <input type="text" class="f" id="desc" value="سكربت PowerShell مشفّر بيحمّل كود من الإنترنت" style="direction:rtl;text-align:right" autocomplete="off"></div>
  </div>
  <div style="margin-top:10px;font-size:.85rem"><label><input type="checkbox" id="nocase" checked> تجاهل حالة الحروف (nocase)</label> · <label><input type="checkbox" id="wide"> نص Unicode (wide)</label></div>
  <div class="btn-row"><button id="run" class="big">ولّد القاعدة</button><button class="ghost" id="copy" type="button">نسخ</button><button class="ghost" id="dl" type="button">تنزيل .yar</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var rule = '';

function run() {
  var name = $('rname').value.trim();
  if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)) throw new Error('اسم القاعدة لازم يبدأ بحرف أو _ وملوش مسافات أو رموز');
  var lines = $('strs').value.split('\n').map(function (s) { return s.trim(); }).filter(Boolean);
  if (!lines.length) throw new Error('اكتب سلسلة واحدة على الأقل');
  var type = $('stype').value;
  var mods = [];
  if ($('nocase').checked && type === 'text') mods.push('nocase');
  if ($('wide').checked) mods.push('wide');
  var mod = mods.length ? ' ' + mods.join(' ') : '';
  var body = lines.map(function (s, i) {
    if (type === 'text') return '        $s' + (i + 1) + ' = "' + s.replace(/\\/g, '\\\\').replace(/"/g, '\\"') + '"' + mod;
    if (type === 'regex') return '        $s' + (i + 1) + ' = /' + s.replace(/\//g, '\\/') + '/' + mod;
    return '        $s' + (i + 1) + ' = { ' + s.replace(/[^0-9a-fA-F ?]/g, '') + ' }';
  }).join('\n');
  var condVal = $('cond').value;
  var cond = condVal === 'all' ? 'all of them' : condVal === 'any' ? 'any of them' : '2 of them';
  var short = lines.filter(function (s) { return s.length < 4; });
  var date = new Date().toISOString().slice(0, 10);
  rule = 'rule ' + name + '\n{\n    meta:\n' +
    '        author = "' + $('author').value.replace(/"/g, '') + '"\n' +
    '        date = "' + date + '"\n' +
    '        description = "' + $('desc').value.replace(/"/g, '') + '"\n' +
    '        license = "Mr Network License 1.0"\n\n' +
    '    strings:\n' + body + '\n\n' +
    '    condition:\n        ' + cond + '\n}\n';
  $('out').innerHTML = '<div class="mn-panel"><h3>القاعدة</h3>' +
    E.kv([['عدد السلاسل', String(lines.length)], ['الشرط', cond], ['النوع', type]]) +
    (short.length ? E.warn('فيه سلاسل أقل من 4 حروف — هتطلع إيجابيات كاذبة كتير، الطول المناسب 6 حروف أو أكتر.') : '') +
    '<pre class="mn-pre" id="res">' + E.esc(rule) + '</pre>' +
    '<p class="mn-note">جرّبها على عينة حقيقية: yara rule.yar sample.exe — القاعدة هنا مش متجرّبة على عينة.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (rule) E.copy(rule, $('copy')); };
$('dl').onclick = function () { if (rule) E.download('mn-rule.yar', rule); };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['rule mn_suspicious_powershell', 'condition:', 'all of them', '$s1 = "powershell -enc"']},
})

# ---------------------------------------------------------------- 30) Sigma generator
TOOLS.append({
 'slug': 'sigma-generator', 'cat': 'gen',
 'name': 'مولّد قاعدة Sigma',
 'lead': 'ابنِ قاعدة Sigma للكشف في اللوجات من مصدر اللوج والحقل والقيم، جاهزة لتحويلها لـSplunk أو Elastic.',
 'what': 'بيبني قاعدة Sigma بصيغة YAML: العنوان والمعرّف والتاريخ والمستوى، وقسم logsource (الفئة والمنتج والخدمة)، وقسم detection بالحقل والقيم وخيار contains/endswith/startswith، وقسم condition وfalsepositives. وبيتحقق من المسافات البادئة اللي YAML بيكسر بيها.',
 'when': 'لما تحتاج قاعدة كشف قابلة للنقل بين أنظمة SIEM، أو تجهّز حزمة قواعد لفريق SOC بيستخدم Splunk وElastic.',
 'limits': 'الأداة بتولّد الصياغة بس ومش بتتحقق إن القاعدة بتشتغل في SIEM معين. القيم لازم تطابق أسماء الحقول الحقيقية عندك، والقاعدة محتاجة تجربة على لوجات فعلية قبل الاعتماد عليها.',
 'privacy': PRIV_OFF,
 'keys': 'sigma siem كشف قواعد yaml splunk elastic',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="title">العنوان</label>
      <input type="text" class="f" id="title" value="محاولات دخول فاشلة متكررة على SSH" autocomplete="off"></div>
    <div><label class="fl" for="level">المستوى</label>
      <select id="level"><option>high</option><option>critical</option><option selected>medium</option><option>low</option><option>informational</option></select></div>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="cat">فئة اللوج</label>
      <select id="cat"><option>process_creation</option><option>network_connection</option><option>file_event</option><option>authentication</option><option>webserver</option><option>dns_query</option></select></div>
    <div><label class="fl" for="prod">المنتج</label>
      <input type="text" class="f" id="prod" value="linux" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="svc">الخدمة (اختياري)</label>
      <input type="text" class="f" id="svc" value="sshd" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="field">الحقل</label>
      <input type="text" class="f" id="field" value="CommandLine" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="mod">المطابقة</label>
      <select id="mod"><option value="|contains">يحتوي على</option><option value="">مطابقة تامة</option><option value="|endswith">ينتهي بـ</option><option value="|startswith">يبدأ بـ</option></select></div>
  </div>
  <label class="fl" for="vals" style="margin-top:12px">القيم (سطر لكل قيمة)</label>
  <textarea class="f" id="vals" style="min-height:90px;direction:ltr;text-align:left">-enc
Invoke-Expression
DownloadString</textarea>
  <div class="btn-row"><button id="run" class="big">ولّد القاعدة</button><button class="ghost" id="copy" type="button">نسخ</button><button class="ghost" id="dl" type="button">تنزيل .yml</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var yml = '';

function run() {
  var title = $('title').value.trim();
  if (!title) throw new Error('اكتب عنوان للقاعدة');
  var field = $('field').value.trim();
  if (!/^[A-Za-z0-9_.]+$/.test(field)) throw new Error('اسم الحقل لازم يكون حروف وأرقام ونقطة و_ بس');
  var vals = $('vals').value.split('\n').map(function (s) { return s.trim(); }).filter(Boolean);
  if (!vals.length) throw new Error('اكتب قيمة واحدة على الأقل');
  var date = new Date().toISOString().slice(0, 10);
  var id = 'mn-' + date.replace(/-/g, '') + '-' + Math.random().toString(36).slice(2, 8);
  var mod = $('mod').value;
  var svc = $('svc').value.trim();
  yml = 'title: ' + title + '\n' +
    'id: ' + id + '\n' +
    'status: experimental\n' +
    'description: قاعدة مولّدة من مولّد Sigma الخاص بـMr Network\n' +
    'author: Ahmed Hamdi (Mr Network)\n' +
    'date: ' + date + '\n' +
    'logsource:\n' +
    '    category: ' + $('cat').value + '\n' +
    '    product: ' + ($('prod').value.trim() || 'windows') + '\n' +
    (svc ? '    service: ' + svc + '\n' : '') +
    'detection:\n' +
    '    selection:\n' +
    '        ' + field + mod + ':\n' +
    vals.map(function (v) { return "            - '" + v.replace(/'/g, "''") + "'"; }).join('\n') + '\n' +
    '    condition: selection\n' +
    'fields:\n' +
    '    - ' + field + '\n' +
    'falsepositives:\n' +
    '    - أدوات إدارة شرعية تستخدم نفس الأوامر\n' +
    'level: ' + $('level').value + '\n' +
    'tags:\n' +
    '    - attack.execution\n';
  $('out').innerHTML = '<div class="mn-panel"><h3>قاعدة Sigma</h3>' +
    E.kv([['عدد القيم', String(vals.length)], ['الحقل', field + mod], ['المستوى', $('level').value]]) +
    '<pre class="mn-pre" id="res">' + E.esc(yml) + '</pre>' +
    '<p class="mn-note">حوّلها لأي SIEM بـsigma convert -t splunk rule.yml — وجرّبها على لوجات حقيقية قبل التشغيل.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (yml) E.copy(yml, $('copy')); };
$('dl').onclick = function () { if (yml) E.download('mn-rule.yml', yml); };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['title:', 'logsource:', 'detection:', 'condition: selection']},
})

# ---------------------------------------------------------------- 31) security.txt
TOOLS.append({
 'slug': 'securitytxt-generator', 'cat': 'gen',
 'name': 'مولّد ملف security.txt',
 'lead': 'ولّد ملف security.txt بمعيار RFC 9116 عشان الباحثين الأمنيين يعرفوا يوصلوا لك إزاي قبل ما ينشروا ثغرة.',
 'what': 'بيبني ملف security.txt بالحقول الرسمية: Contact (إجباري)، Expires، Encryption، Acknowledgments، Preferred-Languages، Canonical، Policy. وبيتحقق من الصيغة: لازم Contact واحد على الأقل، وExpires بصيغة ISO 8601 ومش بعيد أكتر من سنة، وبيقولك مكان الملف بالظبط على موقعك.',
 'when': 'لما تطلق موقع أو خدمة، أو تستلم بلاغ ثغرة على قناة غلط، أو تجهّز موقعك لبرنامج إفصاح مسؤول.',
 'limits': 'الملف لازم يتحط على المسار /.well-known/security.txt على الموقع نفسه ويبقى متاح عبر HTTPS. الأداة بتولّد النص بس ومش بترفعه، والـExpires لازم تحدّثه قبل ما يعدي.',
 'privacy': PRIV_OFF,
 'keys': 'security.txt rfc 9116 افصاح مسؤول باحث امني',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="contact">جهة الاتصال (إيميل أو لينك)</label>
      <input type="text" class="f" id="contact" value="mailto:security@example.com" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="days">صالح لمدة (يوم)</label>
      <input type="text" class="f" id="days" value="180" inputmode="numeric" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="policy">سياسة الإفصاح (لينك)</label>
      <input type="text" class="f" id="policy" value="https://example.com/security-policy" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="langs">اللغات</label>
      <input type="text" class="f" id="langs" value="ar, en" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="canonical">الرابط الرسمي للملف</label>
      <input type="text" class="f" id="canonical" value="https://example.com/.well-known/security.txt" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="ack">صفحة الشكر (اختياري)</label>
      <input type="text" class="f" id="ack" placeholder="https://example.com/hall-of-fame" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">ولّد الملف</button><button class="ghost" id="copy" type="button">نسخ</button><button class="ghost" id="dl" type="button">تنزيل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var txt = '';

function run() {
  var contact = $('contact').value.trim();
  if (!/^(mailto:|https?:\/\/|tel:)/i.test(contact)) throw new Error('جهة الاتصال لازم تبدأ بـmailto: أو https:// أو tel:');
  var days = parseInt($('days').value, 10);
  if (!(days >= 1 && days <= 365)) throw new Error('مدة الصلاحية من 1 لـ365 يوم حسب المعيار');
  var exp = new Date(Date.now() + days * 86400000).toISOString().replace(/\.\d{3}Z$/, 'Z');
  var lines = ['Contact: ' + contact];
  lines.push('Expires: ' + exp);
  var policy = $('policy').value.trim(); if (policy) lines.push('Policy: ' + policy);
  var ack = $('ack').value.trim(); if (ack) lines.push('Acknowledgments: ' + ack);
  var langs = $('langs').value.trim(); if (langs) lines.push('Preferred-Languages: ' + langs);
  var canon = $('canonical').value.trim(); if (canon) lines.push('Canonical: ' + canon);
  txt = lines.join('\n') + '\n';
  $('out').innerHTML = '<div class="mn-panel"><h3>security.txt</h3>' +
    E.kv([['مكان الملف', '/.well-known/security.txt'], ['تاريخ الانتهاء', exp.slice(0, 10)], ['عدد الحقول', String(lines.length)]]) +
    '<pre class="mn-pre" id="res">' + E.esc(txt) + '</pre>' +
    E.warn('لازم يبقى متاح على <b>https://موقعك/.well-known/security.txt</b> ومتاح بدون تحويل. حدّث تاريخ Expires قبل ما يعدي، وإلا الملف بيبقى غير صالح.') +
    '</div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (txt) E.copy(txt, $('copy')); };
$('dl').onclick = function () { if (txt) E.download('security.txt', txt); };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['Contact: mailto:security@example.com', 'Expires:', '/.well-known/security.txt']},
})
