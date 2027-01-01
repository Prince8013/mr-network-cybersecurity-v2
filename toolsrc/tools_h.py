# -*- coding: utf-8 -*-
PRIV_OFF = 'الأداة بتشتغل بالكامل في متصفحك — الملفات بتتقرأ محليًا وعمرها ما بتطلع من جهازك.'
PDF_B64 = 'JVBERi0xLjQKMSAwIG9iago8PCAvVHlwZSAvQ2F0YWxvZyAvUGFnZXMgMiAwIFIgPj4KZW5kb2JqCjIgMCBvYmoKPDwgL1R5cGUgL1BhZ2VzIC9LaWRzIFszIDAgUiA1IDAgUl0gL0NvdW50IDIgPj4KZW5kb2JqCjMgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA2MTIgNzkyXSAvUmVzb3VyY2VzIDw8IC9Gb250IDw8IC9GMSA3IDAgUiA+PiA+PiAvQ29udGVudHMgNCAwIFIgPj4KZW5kb2JqCjQgMCBvYmoKPDwgL0xlbmd0aCA0MCA+PgpzdHJlYW0KQlQgL0YxIDI0IFRmIDcyIDcwMCBUZCAoTU4gcGFnZSAxKSBUaiBFVAplbmRzdHJlYW0KZW5kb2JqCjUgMCBvYmoKPDwgL1R5cGUgL1BhZ2UgL1BhcmVudCAyIDAgUiAvTWVkaWFCb3ggWzAgMCA2MTIgNzkyXSAvUmVzb3VyY2VzIDw8IC9Gb250IDw8IC9GMSA3IDAgUiA+PiA+PiAvQ29udGVudHMgNiAwIFIgPj4KZW5kb2JqCjYgMCBvYmoKPDwgL0xlbmd0aCA0MCA+PgpzdHJlYW0KQlQgL0YxIDI0IFRmIDcyIDcwMCBUZCAoTU4gcGFnZSAyKSBUaiBFVAplbmRzdHJlYW0KZW5kb2JqCjcgMCBvYmoKPDwgL1R5cGUgL0ZvbnQgL1N1YnR5cGUgL1R5cGUxIC9CYXNlRm9udCAvSGVsdmV0aWNhID4+CmVuZG9iagp4cmVmCjAgOAowMDAwMDAwMDAwIDY1NTM1IGYgCjAwMDAwMDAwMDkgMDAwMDAgbiAKMDAwMDAwMDA1OCAwMDAwMCBuIAowMDAwMDAwMTIxIDAwMDAwIG4gCjAwMDAwMDAyNDcgMDAwMDAgbiAKMDAwMDAwMDMzNyAwMDAwMCBuIAowMDAwMDAwNDYzIDAwMDAwIG4gCjAwMDAwMDA1NTMgMDAwMDAgbiAKdHJhaWxlcgo8PCAvU2l6ZSA4IC9Sb290IDEgMCBSID4+CnN0YXJ0eHJlZgo2MjMKJSVFT0YK'
PCAP_B64 = '1MOyoQIABAAAAAAAAAAAAP//AAABAAAAAPFTZQAAAAA3AAAANwAAAAARIjNEVWZ3iJmquwgARQAAKQAAAABABgAACgAABV242CIwOQBQAAAAAQAAAABQGCAAAAAAAHgB8VNl6AMAACsAAAArAAAAABEiM0RVZneImaq7CABFAAAdAAAAAEARAAAKAAAFCAgICBTpADUACQAAeA=='
TOOLS = []

# ---------------------------------------------------------------- PDF merge
TOOLS.append({
 'slug': 'pdf-merge', 'cat': 'analysis',
 'name': 'دمج ملفات PDF',
 'lead': 'اختار أكتر من ملف PDF ورتّبهم، والأداة تدمجهم في ملف واحد بترتيبك — كله على جهازك.',
 'what': 'بيقرأ كل ملف PDF محليًا بمكتبة pdf-lib المفتوحة، وبيجمع صفحاتهم بالترتيب اللي تحدده، ويطلع ملف واحد جاهز للتنزيل مع عدد الصفحات والحجم الناتج. وبيتحقق من كل ملف قبل الدمج ويقولك لو ملف تالف أو مشفّر.',
 'when': 'لما تجمع فواتير أو تقارير أو عقود في ملف واحد قبل ما تبعته لعميل، أو تضم مستندات مشروع في ملف واحد للأرشيف.',
 'limits': 'الدمج بيحافظ على الصفحات زي ما هي بدون ضغط أو تعديل. الملفات المشفّرة بكلمة سر مش هتتدمج، والملفات التالفة بترجع برسالة واضحة. الملفات ما بتطلعش من جهازك.',
 'privacy': PRIV_OFF,
 'libs': ['../../assets/vendor/pdf-lib.min.js'],
 'keys': 'دمج pdf ملفات ضم مستندات',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">ملفات PDF (اختار أكتر من ملف بـCtrl أو Shift)</label>
  <input type="file" id="file" class="f" style="padding:10px" accept="application/pdf,.pdf" multiple>
  <div class="btn-row"><button id="run" class="big">ادمج</button><button class="ghost" id="dl" type="button">تنزيل الملف المدمج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var outBytes = null, outName = 'merged.pdf';

async function run() {
  var files = Array.from($('file').files || []);
  if (files.length < 2) throw new Error('اختار ملفين PDF على الأقل');
  if (!window.PDFLib) throw new Error('مكتبة PDF مش محمّلة — حدّث الصفحة');
  var merged = await PDFLib.PDFDocument.create();
  var rows = [], total = 0;
  for (var i = 0; i < files.length; i++) {
    var buf = await files[i].arrayBuffer();
    var src;
    try { src = await PDFLib.PDFDocument.load(buf, { ignoreEncryption: false }); }
    catch (e) { throw new Error('الملف «' + files[i].name + '» مش مقروء (تالف أو مشفّر بكلمة سر)'); }
    var pages = await merged.copyPages(src, src.getPageIndices());
    pages.forEach(function (p) { merged.addPage(p); });
    total += pages.length;
    rows.push([files[i].name, String(pages.length), E.fmtBytes(files[i].size)]);
  }
  outBytes = await merged.save();
  outName = 'merged-' + total + 'pages.pdf';
  $('out').innerHTML = '<div class="mn-panel"><h3>ملف واحد · ' + total + ' صفحة</h3>' +
    E.table(['الملف', 'الصفحات', 'الحجم'], rows) +
    E.kv([['عدد الملفات', String(files.length)], ['إجمالي الصفحات', String(total)], ['حجم الناتج', E.fmtBytes(outBytes.length)]]) +
    '<p class="mn-note">دوس «تنزيل الملف المدمج» لحفظه على جهازك.</p></div>';
}
$('file').onchange = E.wrap(null, run);
$('run').onclick = E.wrap($('run'), run);
$('dl').onclick = function () {
  if (!outBytes) return;
  var a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([outBytes], { type: 'application/pdf' }));
  a.download = outName; a.click();
};
E.state('idle');
''',
 'test': {          'pre': "(function(){var b=Uint8Array.from(atob('" + PDF_B64 + "'),function(c){return c.charCodeAt(0)});var dt=new DataTransfer();dt.items.add(new File([b],'a.pdf',{type:'application/pdf'}));dt.items.add(new File([b],'b.pdf',{type:'application/pdf'}));var f=document.getElementById('file');f.files=dt.files;})()",
          'click': 'run', 'timeout': 30000, 'expect': ['4 صفحة', 'a.pdf', 'b.pdf', 'حجم الناتج']},
})

# ---------------------------------------------------------------- PDF split
TOOLS.append({
 'slug': 'pdf-split', 'cat': 'analysis',
 'name': 'تقطيع صفحات PDF',
 'lead': 'اختار صفحة أو نطاق صفحات من ملف PDF واستخرجهم في ملف جديد، أو قسّم الملف كله صفحات منفصلة.',
 'what': 'بيقرأ ملف PDF محليًا ويعرض عدد صفحاته ومقاساتها، وبيستخرج الصفحات اللي تحددها (زي 1-3,5,7-9) في ملف جديد، أو يفصل كل صفحة في ملف لوحدها. وبيتحقق من صحة النطاقات قبل التنفيذ.',
 'when': 'لما تحتاج تبعت صفحتين من تقرير 40 صفحة، أو تفصل مستند ممسوح ضوئيًا لصفحات، أو تستخرج ملحق من عقد.',
 'limits': 'الاستخراج بيحافظ على الصفحة كما هي (مش OCR ولا ضغط). الملفات المشفّرة بكلمة سر مش مدعومة. الفصل لصفحات كثيرة بيعمل تنزيلات متعددة — اسمح للمتصفح بيهم.',
 'privacy': PRIV_OFF,
 'libs': ['../../assets/vendor/pdf-lib.min.js'],
 'keys': 'تقطيع pdf صفحات فصل استخراج',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">ملف PDF</label>
  <input type="file" id="file" class="f" style="padding:10px" accept="application/pdf,.pdf">
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="range">الصفحات (مثال: 1-3,5,7-9)</label><input type="text" class="f" id="range" value="1" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="mode">الوضع</label><select id="mode"><option value="one">ملف واحد بالصفحات المختارة</option><option value="each">كل صفحة في ملف لوحدها</option></select></div>
  </div>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="dl" type="button">تنزيل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var results = [];

function parseRange(s, max) {
  var out = [];
  String(s).split(',').forEach(function (part) {
    part = part.trim();
    if (!part) return;
    var m = part.match(/^(\d+)\s*-\s*(\d+)$/);
    if (m) {
      var a = parseInt(m[1], 10), b = parseInt(m[2], 10);
      if (a > b) { var t = a; a = b; b = t; }
      for (var i = a; i <= b; i++) if (i >= 1 && i <= max) out.push(i - 1);
    } else if (/^\d+$/.test(part)) {
      var n = parseInt(part, 10);
      if (n >= 1 && n <= max) out.push(n - 1);
    } else throw new Error('نطاق غير مفهوم: ' + part);
  });
  var uniq = out.filter(function (v, i) { return out.indexOf(v) === i; });
  if (!uniq.length) throw new Error('مفيش صفحات صالحة في النطاق (الملف فيه ' + max + ' صفحة)');
  return uniq;
}

async function run() {
  var file = $('file').files[0];
  if (!file) throw new Error('اختار ملف PDF');
  if (!window.PDFLib) throw new Error('مكتبة PDF مش محمّلة');
  var src;
  try { src = await PDFLib.PDFDocument.load(await file.arrayBuffer()); }
  catch (e) { throw new Error('الملف مش مقروء (تالف أو مشفّر)'); }
  var n = src.getPageCount();
  results = [];
  var pages = parseRange($('range').value, n);
  if ($('mode').value === 'each') {
    for (var i = 0; i < pages.length && i < 50; i++) {
      var doc = await PDFLib.PDFDocument.create();
      var cp = await doc.copyPages(src, [pages[i]]);
      doc.addPage(cp[0]);
      results.push({ name: 'page-' + (pages[i] + 1) + '.pdf', bytes: await doc.save() });
    }
  } else {
    var doc2 = await PDFLib.PDFDocument.create();
    var cps = await doc2.copyPages(src, pages);
    cps.forEach(function (p) { doc2.addPage(p); });
    results.push({ name: 'extract-' + pages.length + 'pages.pdf', bytes: await doc2.save() });
  }
  var first = src.getPage(0).getSize();
  $('out').innerHTML = '<div class="mn-panel"><h3>' + results.length + ' ملف جاهز</h3>' +
    E.kv([['الملف الأصلي', file.name], ['عدد الصفحات', String(n)], ['مقاس الصفحة الأولى', Math.round(first.width) + ' × ' + Math.round(first.height) + ' بوينت'], ['الصفحات المختارة', pages.map(function (p) { return p + 1; }).join(', ')]]) +
    '<p class="mn-note">' + results.map(function (r) { return E.esc(r.name) + ' (' + E.fmtBytes(r.bytes.length) + ')'; }).join(' · ') + '</p></div>';
}
$('file').onchange = E.wrap(null, run);
$('run').onclick = E.wrap($('run'), run);
$('dl').onclick = function () {
  results.forEach(function (r, i) {
    setTimeout(function () {
      var a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([r.bytes], { type: 'application/pdf' }));
      a.download = r.name; a.click();
    }, i * 400);
  });
};
E.state('idle');
''',
 'test': {'pre': "(function(){var b=Uint8Array.from(atob('" + PDF_B64 + "'),function(c){return c.charCodeAt(0)});var dt=new DataTransfer();dt.items.add(new File([b],'doc.pdf',{type:'application/pdf'}));document.getElementById('file').files=dt.files;})()",
          'fill': {'range': '2'}, 'click': 'run', 'timeout': 30000,
          'expect': ['1 ملف جاهز', 'عدد الصفحات', '612 × 792', 'extract-1pages.pdf']},
})

# ---------------------------------------------------------------- PDF info
TOOLS.append({
 'slug': 'pdf-info', 'cat': 'analysis',
 'name': 'بيانات ملف PDF',
 'lead': 'اعرف عدد صفحات أي PDF ومقاساتها والبيانات الوصفية (المؤلف والبرنامج والتواريخ) قبل ما تبعته.',
 'what': 'بيقرأ بنية ملف PDF محليًا وبيعرض: عدد الصفحات، مقاس كل صفحة (بوينت ومم)، اتجاه الصفحة، البيانات الوصفية (العنوان، المؤلف، المنشئ، برنامج الإنتاج، تاريخ الإنشاء والتعديل)، وهل الملف مشفّر بكلمة سر.',
 'when': 'لما تستلم ملف من عميل وتتأكد من عدد صفحاته ومقاسه قبل الطباعة، أو تعرف بأي برنامج اتعمل، أو تتحقق إن الملف مش محمي.',
 'limits': 'البيانات الوصفية مش موجودة في كل الملفات — لو مفيش بيانات الأداة بتقول «غير موجود» بدل ما تخترع. الملفات المشفّرة بتظهر كـ«محمي بكلمة سر» من غير فك.',
 'privacy': PRIV_OFF,
 'libs': ['../../assets/vendor/pdf-lib.min.js'],
 'keys': 'pdf معلومات بيانات وصفية صفحات مقاس',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">ملف PDF</label>
  <input type="file" id="file" class="f" style="padding:10px" accept="application/pdf,.pdf">
</form>
''',
 'js': r'''
var $ = E.$;

async function run() {
  var file = $('file').files[0];
  if (!file) throw new Error('اختار ملف PDF');
  if (!window.PDFLib) throw new Error('مكتبة PDF مش محمّلة');
  var buf = await file.arrayBuffer();
  var doc = null, encrypted = false;
  try { doc = await PDFLib.PDFDocument.load(buf); }
  catch (e) { encrypted = /encrypt/i.test(e.message || ''); }
  if (!doc) {
    $('out').innerHTML = E.warn('الملف <b>' + E.esc(file.name) + '</b> ' + (encrypted ? 'محمي بكلمة سر — محتاج فكه الأول قبل أي قراءة.' : 'مش مقروء (تالف أو صيغة مش PDF).')) +
      '<div class="mn-panel">' + E.kv([['الحجم', E.fmtBytes(file.size)], ['أول بايتات', new TextDecoder().decode(new Uint8Array(buf).slice(0, 8))]]) + '</div>';
    return;
  }
  var sizes = [];
  var n = doc.getPageCount();
  for (var i = 0; i < Math.min(n, 200); i++) {
    var s = doc.getPage(i).getSize();
    sizes.push(Math.round(s.width) + '×' + Math.round(s.height));
  }
  var uniq = sizes.filter(function (v, i) { return sizes.indexOf(v) === i; });
  var rows = [
    ['الملف', file.name],
    ['الحجم', E.fmtBytes(file.size)],
    ['عدد الصفحات', String(n)],
    ['المقاسات (بوينت)', uniq.slice(0, 5).join(' · ') + (uniq.length > 5 ? ' …' : '')],
    ['المقاسات (مم)', uniq.slice(0, 3).map(function (s) { var p = s.split('×'); return Math.round(p[0] * 0.3528) + '×' + Math.round(p[1] * 0.3528); }).join(' · ')],
    ['العنوان', doc.getTitle() || 'غير موجود'],
    ['المؤلف', doc.getAuthor() || 'غير موجود'],
    ['المنشئ (Creator)', doc.getCreator() || 'غير موجود'],
    ['برنامج الإنتاج', doc.getProducer() || 'غير موجود'],
    ['تاريخ الإنشاء', doc.getCreationDate() ? doc.getCreationDate().toISOString().slice(0, 19).replace('T', ' ') : 'غير موجود'],
    ['تاريخ التعديل', doc.getModificationDate() ? doc.getModificationDate().toISOString().slice(0, 19).replace('T', ' ') : 'غير موجود'],
    ['مشفّر', 'لا']
  ];
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(file.name) + '</h3>' + E.kv(rows) +
    '<p class="mn-note">البيانات دي محفوظة جوه الملف — لو مش عايزها تظهر لعميل، امسحها من برنامج التحرير قبل الإرسال.</p></div>';
}
$('file').onchange = E.wrap(null, run);
E.state('idle');
''',
 'test': {'pre': "(function(){var b=Uint8Array.from(atob('" + PDF_B64 + "'),function(c){return c.charCodeAt(0)});var dt=new DataTransfer();dt.items.add(new File([b],'doc.pdf',{type:'application/pdf'}));var f=document.getElementById('file');f.files=dt.files;f.dispatchEvent(new Event('change',{bubbles:true}));})()",
          'expect': ['عدد الصفحات', '2', '612×792']},
})

# ---------------------------------------------------------------- PCAP analyzer
TOOLS.append({
 'slug': 'pcap-analyzer', 'cat': 'analysis',
 'name': 'محلل ملف pcap',
 'lead': 'افتح ملف التقاط حزم (pcap) واعرف الأجهزة والبروتوكولات والمنافذ وأول وأخر حزمة — من غير Wireshark.',
 'what': 'بيقرأ ملف pcap الكلاسيكي محليًا (magic number وترتيب البايتات)، ويفك حزم IPv4 وIPv6 وTCP/UDP/ICMP، وبيعرض: عدد الحزم، فترة الالتقاط، توزيع البروتوكولات، أكتر عناوين المصدر والوجهة، أكتر المنافذ، وجدول بأول 25 حزمة بالوقت والمصدر والوجهة والبروتوكول.',
 'when': 'لما تفتح ملف التقاط من سيرفر أو من تحليل حادثة وعايز صورة سريعة قبل التحليل التفصيلي، أو تتأكد إن الالتقاط فيه ترافيك فعلاً.',
 'limits': 'بيفك pcap الكلاسيكي (tcpdump) مش pcapng اللي بيطلع من Wireshark افتراضيًا — حوّله بـeditcap أو اختار صيغة pcap. مش بيعيد بناء الجلسات ولا بيفك TLS.',
 'privacy': PRIV_OFF,
 'keys': 'pcap تحليل حزم wireshark tcpdump شبكة',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">ملف pcap</label>
  <input type="file" id="file" class="f" style="padding:10px" accept=".pcap,.cap,application/vnd.tcpdump.pcap">
</form>
''',
 'js': r'''
var $ = E.$;
function ip4(b, o) { return b[o] + '.' + b[o + 1] + '.' + b[o + 2] + '.' + b[o + 3]; }

async function run() {
  var file = $('file').files[0];
  if (!file) throw new Error('اختار ملف pcap');
  var b = new Uint8Array(await file.arrayBuffer());
  if (b.length < 24) throw new Error('الملف أصغر من هيدر pcap');
  var magic = (b[0] | b[1] << 8 | b[2] << 16 | b[3] << 24) >>> 0;
  var le = magic === 0xa1b2c3d4, nano = magic === 0xa1b23c4d;
  if (!le && magic !== 0xd4c3b2a1 && magic !== 0x4d3cb2a1) throw new Error('الملف مش pcap كلاسيكي (ممكن يكون pcapng — حوّله بـeditcap -F pcap)');
  var dv = new DataView(b.buffer);
  var link = le ? dv.getUint32(20, true) : dv.getUint32(20, false);
  var off = 24, n = 0, first = null, last = null;
  var protos = {}, srcs = {}, dsts = {}, ports = {}, rows = [];
  while (off + 16 <= b.length && n < 200000) {
    var ts = le ? dv.getUint32(off, true) : dv.getUint32(off, false);
    var us = le ? dv.getUint32(off + 4, true) : dv.getUint32(off + 4, false);
    var incl = le ? dv.getUint32(off + 8, true) : dv.getUint32(off + 8, false);
    var start = off + 16;
    if (start + incl > b.length) break;
    n++;
    var t = ts + us / (nano ? 1e9 : 1e6);
    if (first === null) first = t;
    last = t;
    var p = start + (link === 1 ? 14 : link === 113 ? 16 : 0);
    var v = b[p] >> 4, proto = '', src = '', dst = '', sp = 0, dp = 0, info = '';
    if (v === 4) {
      var ihl = (b[p] & 15) * 4;
      proto = b[p + 9];
      src = ip4(b, p + 12); dst = ip4(b, p + 16);
      var l4 = p + ihl;
      if (proto === 6) { sp = dv.getUint16(l4, false); dp = dv.getUint16(l4 + 2, false); info = 'TCP'; }
      else if (proto === 17) { sp = dv.getUint16(l4, false); dp = dv.getUint16(l4 + 2, false); info = 'UDP'; }
      else if (proto === 1) info = 'ICMP';
      else info = 'IPv4 proto ' + proto;
    } else if (v === 6) {
      proto = b[p + 6];
      var hp = '';
      for (var i = 0; i < 16; i += 2) hp += ((b[p + 8 + i] << 8 | b[p + 9 + i]).toString(16)) + (i < 14 ? ':' : '');
      src = hp; dst = '…';
      info = proto === 6 ? 'TCPv6' : proto === 17 ? 'UDPv6' : 'IPv6 proto ' + proto;
    } else info = 'غير IP (linktype ' + link + ')';
    var key = info;
    protos[key] = (protos[key] || 0) + 1;
    if (src) srcs[src] = (srcs[src] || 0) + 1;
    if (dst) dsts[dst] = (dsts[dst] || 0) + 1;
    if (dp) ports[dp] = (ports[dp] || 0) + 1;
    if (rows.length < 25) rows.push([new Date(t * 1000).toISOString().slice(11, 23), src + (sp ? ':' + sp : ''), dst + (dp ? ':' + dp : ''), info, String(incl)]);
    off = start + incl;
  }
  if (!n) throw new Error('مفيش حزم في الملف');
  function top(o) { return Object.keys(o).map(function (k) { return [k, o[k]]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, 8); }
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(file.name) + ' — ' + n + ' حزمة</h3>' +
    E.kv([['الحجم', E.fmtBytes(file.size)], ['فترة الالتقاط', (last - first).toFixed(3) + ' ثانية'], ['نوع الرابط', String(link)], ['أول حزمة', new Date(first * 1000).toISOString().replace('T', ' ').slice(0, 19)]]) +
    '<h3 style="margin-top:14px">البروتوكولات</h3>' + E.table(['البروتوكول', 'عدد الحزم'], top(protos)) +
    '<h3 style="margin-top:14px">أكتر المصادر</h3>' + E.table(['العنوان', 'حزم'], top(srcs)) +
    '<h3 style="margin-top:14px">أكتر الوجهات</h3>' + E.table(['العنوان', 'حزم'], top(dsts)) +
    '<h3 style="margin-top:14px">أكتر منافذ الوجهة</h3>' + E.table(['المنفذ', 'حزم'], top(ports)) +
    '<h3 style="margin-top:14px">أول ' + rows.length + ' حزمة</h3>' + E.table(['الوقت (UTC)', 'المصدر', 'الوجهة', 'النوع', 'بايت'], rows) + '</div>';
}
$('file').onchange = E.wrap(null, run);
E.state('idle');
''',
 'test': {'pre': "(function(){var b=Uint8Array.from(atob('" + PCAP_B64 + "'),function(c){return c.charCodeAt(0)});var dt=new DataTransfer();dt.items.add(new File([b],'cap.pcap',{type:'application/vnd.tcpdump.pcap'}));var f=document.getElementById('file');f.files=dt.files;f.dispatchEvent(new Event('change',{bubbles:true}));})()",
          'expect': ['2 حزمة', 'TCP', 'UDP', '93.184.216.34']},
})

# ---------------------------------------------------------------- JSON diff
TOOLS.append({
 'slug': 'json-diff', 'cat': 'analysis',
 'name': 'مقارنة JSON هيكليًا',
 'lead': 'قارن نسختين من JSON وقولك بالظبط إيه اللي اتغير: مفتاح اتضاف، اتشال، أو قيمته اتغيرت — بمسار كامل لكل تغيير.',
 'what': 'بيفك الـJSON للاتنين ويقارنهم عميقًا (كائنات ومصفوفات وقيم)، وبيعرض كل تغيير بمساره الكامل زي data.users[0].role، مع القيمة القديمة والجديدة، وتصنيف: مضاف / محذوف / متغير / تغيّر نوع. وبيعرض ملخص بعدد كل نوع.',
 'when': 'لما تقارن رد API قبل وبعد تعديل، أو نسختين من ملف إعدادات، أو تتحقق إن تحديث نظام ما غيّرش حقول مهمة.',
 'limits': 'المقارنة على القيم مش على الترتيب؛ ترتيب المفاتيح مش مهم، لكن ترتيب عناصر المصفوفة مهم (مصفوفة اتغير ترتيبها بتظهر كتغييرات). الأرقام بتتقارن كقيم.',
 'privacy': PRIV_OFF,
 'keys': 'json مقارنة فرق diff تغييرات',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="a">JSON القديم</label><textarea class="f" id="a" style="min-height:140px;direction:ltr;text-align:left">{"user":{"name":"Ahmed","role":"dev","tags":["a","b"]},"active":true}</textarea></div>
    <div><label class="fl" for="b">JSON الجديد</label><textarea class="f" id="b" style="min-height:140px;direction:ltr;text-align:left">{"user":{"name":"Ahmed","role":"admin","tags":["a","c"],"city":"Cairo"},"active":true}</textarea></div>
  </div>
  <div class="btn-row"><button id="run" class="big">قارن</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
function walk(a, b, path, out) {
  var ta = a === null ? 'null' : Array.isArray(a) ? 'array' : typeof a;
  var tb = b === null ? 'null' : Array.isArray(b) ? 'array' : typeof b;
  if (ta !== tb) { out.push(['~', path, JSON.stringify(a), JSON.stringify(b), 'تغيّر النوع']); return; }
  if (ta === 'object' || ta === 'array') {
    if (ta === 'array') {
      var n = Math.max(a.length, b.length);
      for (var i = 0; i < n; i++) {
        if (i >= a.length) out.push(['+', path + '[' + i + ']', '', JSON.stringify(b[i]), 'عنصر جديد']);
        else if (i >= b.length) out.push(['-', path + '[' + i + ']', JSON.stringify(a[i]), '', 'عنصر محذوف']);
        else walk(a[i], b[i], path + '[' + i + ']', out);
      }
    } else {
      Object.keys(a).forEach(function (k) {
        if (!(k in b)) out.push(['-', path + '.' + k, JSON.stringify(a[k]), '', 'مفتاح محذوف']);
        else walk(a[k], b[k], path + '.' + k, out);
      });
      Object.keys(b).forEach(function (k) {
        if (!(k in a)) out.push(['+', path + '.' + k, '', JSON.stringify(b[k]), 'مفتاح جديد']);
      });
    }
    return;
  }
  if (a !== b) out.push(['~', path, JSON.stringify(a), JSON.stringify(b), 'قيمة متغيرة']);
}
function run() {
  var A, B;
  try { A = JSON.parse($('a').value); } catch (e) { throw new Error('JSON القديم غير صالح: ' + e.message); }
  try { B = JSON.parse($('b').value); } catch (e) { throw new Error('JSON الجديد غير صالح: ' + e.message); }
  var out = [];
  walk(A, B, '$', out);
  if (!out.length) { $('out').innerHTML = E.note('النسختين متطابقتين في كل القيم.'); return; }
  var counts = { '+': 0, '-': 0, '~': 0 };
  out.forEach(function (r) { counts[r[0]]++; });
  var rows = out.map(function (r) {
    return { cells: [r[0], r[1], r[2].slice(0, 60), r[3].slice(0, 60), r[4]], cls: r[0] === '+' ? 'ok' : r[0] === '-' ? 'bad' : 'warn' };
  });
  $('out').innerHTML = '<div class="mn-panel"><h3>' + out.length + ' تغيير</h3>' +
    E.kv([['مفاتيح/عناصر جديدة', String(counts['+'])], ['محذوفة', String(counts['-'])], ['قيم متغيرة', String(counts['~'])]]) +
    E.table(['النوع', 'المسار', 'قديم', 'جديد', 'الوصف'], rows) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['تغيير', '$.user.role', '$.user.city', '$.user.tags[1]']},
})

# ---------------------------------------------------------------- JSON schema
TOOLS.append({
 'slug': 'json-schema', 'cat': 'analysis',
 'name': 'توليد JSON Schema من عيّنة',
 'lead': 'حط عيّنة JSON والأداة تطلع مخطط Schema (draft-07) يوصف الشكل والأنواع والحقول المطلوبة.',
 'what': 'بيستنتج من عيّنة JSON مخططًا كاملًا: أنواع الحقول (string/number/boolean/null)، المصفوفات وعناصرها، الكائنات المتداخلة، وقائمة الحقول المطلوبة، مع صيغة التاريخ لو القيمة تاريخ ISO، وبيطلع المخطط JSON جاهز للنسخ والتنزيل.',
 'when': 'لما تبني API وتحتاج توثيق شكل الرد، أو تولّد تحقق (validation) من عيّنة حقيقية بدل ما تكتب المخطط بإيدك.',
 'limits': 'المخطط مبني على عيّنة واحدة: لو العيّنة فيها null في حقل، المخطط هيعتبره nullable. الحقول الاختيارية مش هتظهر لأنها مش في العيّنة — راجع المخطط وعدّل before الاستخدام في الإنتاج.',
 'privacy': PRIV_OFF,
 'keys': 'json schema مخطط تحقق توثيق api',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="txt">عيّنة JSON</label>
  <textarea class="f" id="txt" style="min-height:150px;direction:ltr;text-align:left">{"id":1,"name":"Ahmed","email":"a@example.com","active":true,"created_at":"2026-12-31T10:00:00Z","tags":["admin","dev"],"profile":{"city":"Cairo","score":9.5}}</textarea>
  <div class="btn-row"><button id="run" class="big">ولّد المخطط</button><button class="ghost" id="copy" type="button">نسخ</button><button class="ghost" id="dl" type="button">تنزيل .json</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var schema = '';
function infer(v) {
  if (v === null) return { type: 'null' };
  if (Array.isArray(v)) {
    var items = v.length ? infer(v[0]) : {};
    return { type: 'array', items: items };
  }
  if (typeof v === 'object') {
    var props = {}, req = [];
    Object.keys(v).forEach(function (k) { props[k] = infer(v[k]); req.push(k); });
    return { type: 'object', properties: props, required: req };
  }
  if (typeof v === 'string') {
    var s = { type: 'string' };
    if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/.test(v)) s.format = 'date-time';
    else if (/^\d{4}-\d{2}-\d{2}$/.test(v)) s.format = 'date';
    else if (/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(v)) s.format = 'email';
    else if (/^https?:\/\//.test(v)) s.format = 'uri';
    return s;
  }
  if (typeof v === 'number') return { type: Number.isInteger(v) ? 'integer' : 'number' };
  if (typeof v === 'boolean') return { type: 'boolean' };
  return {};
}
function run() {
  var data;
  try { data = JSON.parse($('txt').value); } catch (e) { throw new Error('JSON غير صالح: ' + e.message); }
  var root = infer(data);
  schema = JSON.stringify(Object.assign({ '$schema': 'http://json-schema.org/draft-07/schema#' }, root), null, 2);
  var fields = Object.keys(root.properties || {}).length;
  $('out').innerHTML = '<div class="mn-panel"><h3>المخطط جاهز</h3>' +
    E.kv([['نوع الجذر', root.type], ['عدد الحقول', String(fields)], ['الحقول المطلوبة', (root.required || []).join(', ') || '—']]) +
    '<pre class="mn-pre" id="res">' + E.esc(schema) + '</pre>' +
    '<p class="mn-note">راجع الحقول الاختيارية والـnull قبل الاستخدام في الإنتاج.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (schema) E.copy(schema, $('copy')); };
$('dl').onclick = function () { if (schema) E.download('schema.json', schema, 'application/json'); };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['المخطط جاهز', '"$schema"', '"format": "email"', '"type": "array"']},
})

CSV_HELP = r'''
function parseCSV(text, sep) {
  var rows = [], row = [], cur = '', q = false;
  for (var i = 0; i < text.length; i++) {
    var c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { cur += '"'; i++; } else if (c === '"') q = false; else cur += c; }
    else { if (c === '"') q = true; else if (c === sep) { row.push(cur); cur = ''; } else if (c === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; } else if (c !== '\r') cur += c; }
  }
  if (cur.length || row.length) { row.push(cur); rows.push(row); }
  return rows.filter(function (r) { return r.some(function (x) { return String(x).trim() !== ''; }); });
}
function toCSV(rows, sep) {
  return rows.map(function (r) { return r.map(function (v) { var s = v == null ? '' : String(v); return /["\n\r]/.test(s) || s.indexOf(sep) >= 0 ? '"' + s.replace(/"/g, '""') + '"' : s; }).join(sep); }).join('\n');
}
'''

# ---------------------------------------------------------------- CSV filter
TOOLS.append({
 'slug': 'csv-filter', 'cat': 'analysis',
 'name': 'فلترة وترتيب CSV',
 'lead': 'افلتر صفوف CSV بشرط على أي عمود، رتّب النتيجة، وصدّرها CSV أو JSON — من غير Excel.',
 'what': 'بيقرأ CSV بفاصل تختاره، ويعرض الأعمدة، وبيفلتر بشرط (يحتوي / يساوي / أكبر من / أصغر من / فاضي) على أي عمود، ويرتّب صعودي أو نزول، ويحدد عدد الصفوف، ويصدّر النتيجة CSV أو JSON.',
 'when': 'لما تصدّر تقرير من نظام فيه آلاف الصفوف وعايز تشوف جزء منه بسرعة (مثلًا كل الفواتير أكبر من مبلغ، أو كل العملاء في مدينة).',
 'limits': 'الفلترة نصية/رقمية بسيطة — مش صيغ معقدة زي Excel. الملفات الضخمة جدًا (أكتر من 50 ألف صف) ممكن تبطّأ المتصفح.',
 'privacy': PRIV_OFF,
 'keys': 'csv فلترة ترتيب تصدير excel',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="sep">الفاصل</label><select id="sep"><option value=",">فاصلة ,</option><option value=";">فاصلة منقوطة ;</option><option value="\t">Tab</option><option value="|">أنبوب |</option></select></div>
    <div><label class="fl" for="col">العمود</label><input type="text" class="f" id="col" value="amount" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="op">الشرط</label><select id="op"><option value="gt">أكبر من</option><option value="lt">أصغر من</option><option value="eq">يساوي</option><option value="contains">يحتوي</option><option value="empty">فاضي</option></select></div>
    <div><label class="fl" for="val">القيمة</label><input type="text" class="f" id="val" value="1000" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="sort">ترتيب حسب</label><input type="text" class="f" id="sort" placeholder="اسم عمود (اختياري)" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="dir">الاتجاه</label><select id="dir"><option value="asc">تصاعدي</option><option value="desc">تنازلي</option></select></div>
    <div><label class="fl" for="limit">أقصى صفوف</label><input type="text" class="f" id="limit" value="200" inputmode="numeric" style="direction:ltr;text-align:left"></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">CSV</label>
  <textarea class="f" id="txt" style="min-height:140px;direction:ltr;text-align:left">id,customer,amount,city
1,Ahmed,1500,Cairo
2,Sara,300,Giza
3,Mohamed,4200,Cairo
4,Nour,90,Alex</textarea>
  <div class="btn-row"><button id="run" class="big">فلتر</button><button class="ghost" id="dlcsv" type="button">تنزيل CSV</button><button class="ghost" id="dljson" type="button">تنزيل JSON</button></div>
</form>
''',
 'js': CSV_HELP + r'''
var $ = E.$;
var result = [], head = [];
function run() {
  var sep = $('sep').value.replace('\\t', '\t');
  var rows = parseCSV($('txt').value, sep);
  if (rows.length < 2) throw new Error('CSV محتاج صف عناوين وصف بيانات على الأقل');
  head = rows[0];
  var ci = head.indexOf($('col').value.trim());
  if (ci < 0) throw new Error('العمود «' + $('col').value + '» مش موجود. الأعمدة: ' + head.join(', '));
  var op = $('op').value, val = $('val').value.trim(), vnum = parseFloat(val);
  var body = rows.slice(1).filter(function (r) {
    var v = String(r[ci] == null ? '' : r[ci]).trim();
    if (op === 'empty') return v === '';
    if (op === 'contains') return v.toLowerCase().indexOf(val.toLowerCase()) >= 0;
    if (op === 'eq') return v === val || (isFinite(vnum) && parseFloat(v) === vnum);
    var n = parseFloat(v);
    if (!isFinite(n) || !isFinite(vnum)) return false;
    return op === 'gt' ? n > vnum : n < vnum;
  });
  var sc = $('sort').value.trim();
  if (sc) {
    var si = head.indexOf(sc);
    if (si < 0) throw new Error('عمود الترتيب مش موجود');
    var d = $('dir').value === 'desc' ? -1 : 1;
    body.sort(function (x, y) {
      var a = parseFloat(x[si]), b = parseFloat(y[si]);
      if (isFinite(a) && isFinite(b)) return (a - b) * d;
      return String(x[si]).localeCompare(String(y[si]), 'ar') * d;
    });
  }
  var lim = parseInt($('limit').value, 10) || 200;
  result = body.slice(0, lim);
  $('out').innerHTML = '<div class="mn-panel"><h3>' + result.length + ' صف مطابق من ' + (rows.length - 1) + '</h3>' +
    E.kv([['العمود', $('col').value], ['الشرط', op + ' ' + val], ['الترتيب', sc ? sc + ' ' + $('dir').value : 'بدون']]) +
    E.table(head, result) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
$('dlcsv').onclick = function () { if (result.length) E.download('filtered.csv', '\ufeff' + toCSV([head].concat(result), ','), 'text/csv'); };
$('dljson').onclick = function () {
  if (!result.length) return;
  var objs = result.map(function (r) { var o = {}; head.forEach(function (h, i) { o[h] = r[i] == null ? '' : r[i]; }); return o; });
  E.download('filtered.json', JSON.stringify(objs, null, 2), 'application/json');
};
E.state('idle');
''',
 'test': {'fill': {'col': 'amount', 'op': 'gt', 'val': '1000'}, 'click': 'run', 'expect': ['2 صف مطابق', 'Ahmed', 'Mohamed']},
})

# ---------------------------------------------------------------- table compare
TOOLS.append({
 'slug': 'table-compare', 'cat': 'analysis',
 'name': 'مقارنة جدولين بمفتاح',
 'lead': 'قارن نسختين من نفس الجدول (CSV) بمفتاح زي id، واعرف مين اتضاف ومين اتشال ومين اتغيرت قيمه.',
 'what': 'بيقرأ جدولين CSV ويعتمد عمود مفتاح، وبيطابق الصفوف بيه، ويطلع ثلاث قوائم: صفوف جديدة، صفوف محذوفة، صفوف اتغيرت فيها قيم (بالعمود والقيمة القديمة والجديدة)، مع ملخص بالأعداد.',
 'when': 'لما تقارن تصدير العملاء قبل وبعد تحديث نظام، أو قائمة أسعار قديمة وجديدة، أو صلاحيات مستخدمين بين نسختين.',
 'limits': 'لازم العمود المفتاح يكون موجود في الجدولين وقيمه فريدة؛ القيم المكررة بترجع خطأ. المقارنة نصية بعد تقليم المسافات.',
 'privacy': PRIV_OFF,
 'keys': 'مقارنة جدولين csv صفوف تغييرات',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="a">الجدول القديم</label><textarea class="f" id="a" style="min-height:130px;direction:ltr;text-align:left">id,name,plan,price
1,Ahmed,basic,100
2,Sara,pro,300
3,Nour,basic,100</textarea></div>
    <div><label class="fl" for="b">الجدول الجديد</label><textarea class="f" id="b" style="min-height:130px;direction:ltr;text-align:left">id,name,plan,price
1,Ahmed,pro,300
3,Nour,basic,120
4,Mohamed,basic,100</textarea></div>
  </div>
  <div class="mn-inline" style="margin-top:10px">
    <div><label class="fl" for="key">عمود المفتاح</label><input type="text" class="f" id="key" value="id" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">قارن</button></div>
</form>
''',
 'js': CSV_HELP + r'''
var $ = E.$;
function toMap(rows, keyIdx) {
  var m = {};
  rows.slice(1).forEach(function (r) {
    var k = String(r[keyIdx]).trim();
    if (m[k]) throw new Error('قيمة مفتاح مكررة: ' + k);
    m[k] = r;
  });
  return m;
}
function run() {
  var A = parseCSV($('a').value, ','), B = parseCSV($('b').value, ',');
  if (A.length < 2 || B.length < 2) throw new Error('كل جدول محتاج عناوين وصف بيانات');
  var ki = A[0].indexOf($('key').value.trim());
  if (ki < 0) throw new Error('عمود المفتاح مش موجود في الجدول القديم');
  if (B[0].indexOf($('key').value.trim()) < 0) throw new Error('عمود المفتاح مش موجود في الجدول الجديد');
  var ma = toMap(A, ki), mb = toMap(B, ki);
  var added = Object.keys(mb).filter(function (k) { return !ma[k]; });
  var removed = Object.keys(ma).filter(function (k) { return !mb[k]; });
  var changed = [];
  Object.keys(ma).forEach(function (k) {
    if (!mb[k]) return;
    A[0].forEach(function (h, i) {
      var va = String(ma[k][i] == null ? '' : ma[k][i]).trim(), vb = String(mb[k][i] == null ? '' : mb[k][i]).trim();
      if (va !== vb) changed.push([k, h, va, vb]);
    });
  });
  $('out').innerHTML = '<div class="mn-panel"><h3>النتيجة</h3>' +
    E.kv([['صفوف قديمة', String(Object.keys(ma).length)], ['صفوف جديدة', String(Object.keys(mb).length)], ['اتضاف', String(added.length)], ['اتشال', String(removed.length)], ['قيم اتغيرت', String(changed.length)]]) + '</div>' +
    (added.length ? '<div class="mn-panel"><h3>صفوف اتضافت</h3>' + E.table(B[0], added.map(function (k) { return mb[k]; })) + '</div>' : '') +
    (removed.length ? '<div class="mn-panel"><h3>صفوف اتشالت</h3>' + E.table(A[0], removed.map(function (k) { return ma[k]; })) + '</div>' : '') +
    (changed.length ? '<div class="mn-panel"><h3>قيم اتغيرت</h3>' + E.table(['المفتاح', 'العمود', 'قديم', 'جديد'], changed) + '</div>' : '') +
    (!added.length && !removed.length && !changed.length ? E.note('الجدولين متطابقين.') : '');
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['اتضاف', 'اتشال', 'قيم اتغيرت', 'plan', 'basic']},
})

# ---------------------------------------------------------------- SQL formatter
TOOLS.append({
 'slug': 'sql-formatter', 'cat': 'daily',
 'name': 'تنسيق استعلام SQL',
 'lead': 'نسّق استعلام SQL في سطر واحد أو سطر ملخبط لشكل مقروء، مع كشف بسيط للأخطاء زي الأقواس الناقصة.',
 'what': 'بيعيد تنسيق SQL: كل جملة رئيسية (SELECT, FROM, WHERE, JOIN, GROUP BY, ORDER BY…) في سطر، مع مسافات بادئة للأقواس، وتحويل الكلمات المفتاحية لحروف كبيرة، وتصغير المسافات الزايدة، وفحص توازن الأقواس والاقتباسات.',
 'when': 'لما تلاقي استعلام في لوج أو كود مضغوط في سطر واحد وعايز تفهمه، أو تجهّز استعلام لمراجعة أو توثيق.',
 'limits': 'منسّق نصي مش محلل SQL كامل — مش بيتحقق من صحة الأسماء أو الأنواع، والـprocedures المعقدة ممكن تتنسّق بشكل أقل جمالًا. الفحص للأقواس والاقتباسات فقط.',
 'privacy': PRIV_OFF,
 'keys': 'sql تنسيق استعلام قاعدة بيانات',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="txt">الاستعلام</label>
  <textarea class="f" id="txt" style="min-height:130px;direction:ltr;text-align:left">select u.id,u.name,count(o.id) as orders from users u left join orders o on o.user_id=u.id where u.active=1 and o.total>100 group by u.id,u.name order by orders desc limit 10;</textarea>
  <div class="btn-row"><button id="run" class="big">نسّق</button><button class="ghost" id="copy" type="button">نسخ</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var KEY = ['SELECT', 'FROM', 'WHERE', 'INNER JOIN', 'LEFT JOIN', 'RIGHT JOIN', 'FULL JOIN', 'JOIN', 'GROUP BY', 'ORDER BY', 'HAVING', 'LIMIT', 'OFFSET', 'UNION ALL', 'UNION', 'INSERT INTO', 'VALUES', 'UPDATE', 'SET', 'DELETE FROM', 'CREATE TABLE', 'ALTER TABLE', 'DROP TABLE', 'ON', 'AND', 'OR'];
var outText = '';
function run() {
  var sql = $('txt').value.trim();
  if (!sql) throw new Error('اكتب استعلام');
  var issues = [];
  var open = (sql.match(/\(/g) || []).length, close = (sql.match(/\)/g) || []).length;
  if (open !== close) issues.push('الأقواس مش متوازنة: ' + open + ' فاتحة و' + close + ' قافلة');
  var sq = (sql.match(/'/g) || []).length;
  if (sq % 2) issues.push('عدد علامات الاقتباس الفردية فردي — نص مش مقفول');
  var s = sql.replace(/\s+/g, ' ');
  KEY.forEach(function (k) {
    s = s.replace(new RegExp('\\b' + k.replace(/ /g, '\\s+') + '\\b', 'gi'), '\n' + k);
  });
  s = s.replace(/\b(select|from|where|and|or|on|as|count|sum|avg|min|max|group|order|by|limit|join|left|right|inner|outer|insert|into|values|update|set|delete)\b/gi, function (m) { return m.toUpperCase(); });
  s = s.replace(/\n\s*/g, '\n  ').replace(/^\s+/, '');
  s = s.replace(/,\s*/g, ',\n  ');
  outText = s.trim();
  $('out').innerHTML = '<div class="mn-panel"><h3>الاستعلام المنسّق</h3>' +
    (issues.length ? E.warn('<b>ملاحظات:</b> ' + issues.join(' · ')) : E.note('الأقواس والاقتباسات متوازنة.')) +
    '<pre class="mn-pre" id="res" style="direction:ltr;text-align:left">' + E.esc(outText) + '</pre>' +
    E.kv([['عدد الأسطر', String(outText.split('\n').length)], ['الطول', String(outText.length) + ' حرف']]) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (outText) E.copy(outText, $('copy')); };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['SELECT', 'FROM', 'GROUP BY', 'ORDER BY', 'عدد الأسطر']},
})

# ---------------------------------------------------------------- robots & sitemap
TOOLS.append({
 'slug': 'robots-sitemap', 'cat': 'analysis',
 'name': 'فحص robots.txt وsitemap',
 'lead': 'الصق محتوى robots.txt أو sitemap.xml والأداة تفحصه: القواعد، الأخطاء، عدد الروابط، والتحذيرات.',
 'what': 'بيحلل robots.txt: كل مجموعة User-agent وقواعد Allow/Disallow وSitemap وCrawl-delay، ويكشف أخطاء شائعة (Disallow: / بتقفل الموقع كله، صيغة سطر غلط). وبيحلل sitemap.xml: عدد الروابط، التكرار، الروابط اللي مش HTTPS، وحجم الملف مقابل حد 50 ألف رابط.',
 'when': 'قبل إطلاق موقع أو بعد تعديل robots.txt، أو لما محرك بحث ما بيفهرسش صفحات معينة، أو بعد نقل موقع وتحتاج تتأكد من الـsitemap.',
 'limits': 'التحليل على النص الملصوق (جلب الملفات من المتصفح بيتمنع بـCORS). الأداة مش بتختبر الزحف الفعلي ولا بتحل مشاكل الفهرسة عند محرك البحث.',
 'privacy': PRIV_OFF,
 'keys': 'robots.txt sitemap سييو فهرسة زحف',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="kind">النوع</label><select id="kind"><option value="robots">robots.txt</option><option value="sitemap">sitemap.xml</option></select></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">المحتوى</label>
  <textarea class="f" id="txt" style="min-height:150px;direction:ltr;text-align:left">User-agent: *
Disallow: /admin
Allow: /admin/public
Disallow: /cart
Sitemap: https://example.com/sitemap.xml
Crawl-delay: 2</textarea>
  <div class="btn-row"><button id="run" class="big">افحص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
function checkRobots(txt) {
  var lines = txt.split('\n'), rows = [], errs = [], groups = 0, disallowAll = false, sitemaps = [];
  lines.forEach(function (raw, i) {
    var l = raw.replace(/#.*$/, '').trim();
    if (!l) return;
    var m = l.match(/^([A-Za-z-]+)\s*:\s*(.*)$/);
    if (!m) { errs.push('سطر ' + (i + 1) + ': صيغة غير مفهومة — «' + raw.trim().slice(0, 40) + '»'); return; }
    var k = m[1].toLowerCase(), v = m[2].trim();
    if (k === 'user-agent') { groups++; rows.push(['User-agent', v]); }
    else if (k === 'disallow') { rows.push(['Disallow', v || '(فراغ = كل حاجة مسموحة)']); if (v === '/') disallowAll = true; }
    else if (k === 'allow') rows.push(['Allow', v]);
    else if (k === 'sitemap') { rows.push(['Sitemap', v]); sitemaps.push(v); }
    else if (k === 'crawl-delay') rows.push(['Crawl-delay', v]);
    else rows.push([m[1], v]);
  });
  if (disallowAll) errs.push('Disallow: / مع User-agent: * بيقفل الموقع كله على محركات البحث — تأكد إن ده مقصود.');
  if (!sitemaps.length) errs.push('مفيش سطر Sitemap — مستحسن تضيف لينك الـsitemap.');
  return { rows: rows, errs: errs, groups: groups, sitemaps: sitemaps.length };
}
function checkSitemap(txt) {
  var doc = new DOMParser().parseFromString(txt, 'application/xml');
  if (doc.querySelector('parsererror')) throw new Error('XML غير صالح — راجع الصيغة');
  var urls = Array.from(doc.querySelectorAll('url > loc')).map(function (n) { return n.textContent.trim(); });
  var urlsets = Array.from(doc.querySelectorAll('sitemap > loc')).map(function (n) { return n.textContent.trim(); });
  var all = urls.concat(urlsets);
  if (!all.length) throw new Error('مفيش <loc> في الملف — ده مش sitemap صالح');
  var seen = {}, dups = 0, http = 0;
  all.forEach(function (u) { if (seen[u]) dups++; seen[u] = 1; if (/^http:\/\//i.test(u)) http++; });
  var rows = all.slice(0, 20).map(function (u, i) { return [String(i + 1), u]; });
  return { count: all.length, dups: dups, http: http, rows: rows };
}
function run() {
  var kind = $('kind').value, txt = $('txt').value;
  if (!txt.trim()) throw new Error('الصق المحتوى');
  if (kind === 'robots') {
    var r = checkRobots(txt);
    $('out').innerHTML = '<div class="mn-panel"><h3>robots.txt</h3>' +
      E.kv([['عدد مجموعات User-agent', String(r.groups)], ['عدد القواعد', String(r.rows.length)], ['سطور Sitemap', String(r.sitemaps)]]) +
      E.table(['التوجيه', 'القيمة'], r.rows) +
      (r.errs.length ? E.warn('<b>ملاحظات:</b><ul style="padding-inline-start:18px">' + r.errs.map(function (e) { return '<li>' + E.esc(e) + '</li>'; }).join('') + '</ul>') : E.note('مفيش أخطاء شكلية في الملف.')) + '</div>';
  } else {
    var s = checkSitemap(txt);
    $('out').innerHTML = '<div class="mn-panel"><h3>sitemap.xml</h3>' +
      E.kv([['عدد الروابط', String(s.count)], ['روابط مكررة', String(s.dups)], ['روابط بـHTTP', String(s.http)], ['حد جوجل', s.count > 50000 ? 'تعديت حد 50 ألف رابط — قسّم لملفات' : 'داخل الحد']]) +
      E.table(['#', 'الرابط'], s.rows) + (s.count > 20 ? '<p class="mn-note">معروض أول 20 رابط.</p>' : '') +
      (s.http ? E.warn('فيه ' + s.http + ' رابط بـHTTP — يفضل HTTPS.') : '') + '</div>';
  }
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['robots.txt', 'Disallow', '/admin', 'Sitemap']},
})

# ---------------------------------------------------------------- HTML link extractor
TOOLS.append({
 'slug': 'html-link-extractor', 'cat': 'analysis',
 'name': 'استخراج روابط من HTML',
 'lead': 'الصق كود صفحة HTML والأداة تطلع كل الروابط (href وsrc) مصنّفة: داخلية، خارجية، سكربتات، صور.',
 'what': 'بيحلل HTML بـDOMParser ويستخرج كل الروابط من href وsrc وaction، ويصنّفها: داخلية/خارجية، سكربت/ستايل/صورة/إطار/نموذج، ويحول الروابط النسبية لعناوين كاملة لو كتبت رابط الصفحة، ويكشف اللينكات اللي بتفتح في تاب جديد بدون rel=noopener وروابط javascript:.',
 'when': 'لما تراجع صفحة عميل وتحتاج كل أصولها الخارجية (لتحليل الطلبات أو مراجعة الأمان)، أو تستخرج قائمة دومينات بتتواصل معاها الصفحة.',
 'limits': 'الأداة على HTML ملصوق أو ملف، مش بتجلب الصفحة من الإنترنت (CORS). مش بتشغّل JavaScript فمش هتشوف روابط بتتولد بالسكربت.',
 'privacy': PRIV_OFF,
 'keys': 'html روابط استخراج href src تحليل صفحة',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="base">رابط الصفحة (لتحويل النسبي لمطلق)</label><input type="text" class="f" id="base" value="https://example.com/blog/post" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="file">أو ملف HTML</label><input type="file" id="file" class="f" style="padding:8px" accept=".html,.htm,text/html"></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">كود HTML</label>
  <textarea class="f" id="txt" style="min-height:130px;direction:ltr;text-align:left">&lt;a href="/about"&gt;About&lt;/a&gt;
&lt;a href="https://cdn.example.net/lib.js" target="_blank"&gt;CDN&lt;/a&gt;
&lt;img src="images/logo.png"&gt;
&lt;script src="https://www.googletagmanager.com/gtag/js"&gt;&lt;/script&gt;</textarea>
  <div class="btn-row"><button id="run" class="big">استخرج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
function run() {
  var html = $('txt').value;
  if (!html.trim()) throw new Error('الصق كود HTML أو اختار ملف');
  var base = $('base').value.trim();
  var doc = new DOMParser().parseFromString(html, 'text/html');
  var items = [];
  doc.querySelectorAll('[href],[src],[action]').forEach(function (el) {
    ['href', 'src', 'action'].forEach(function (attr) {
      var v = el.getAttribute(attr);
      if (!v) return;
      var abs = v;
      try { abs = base ? new URL(v, base).href : v; } catch (e) { }
      var tag = el.tagName.toLowerCase();
      var kind = attr === 'src' ? (tag === 'script' ? 'سكربت' : tag === 'img' ? 'صورة' : tag === 'iframe' ? 'إطار' : 'أصل') : attr === 'action' ? 'نموذج' : 'رابط';
      var ext = /^https?:\/\//i.test(abs) ? (base && abs.indexOf(new URL(base).origin) === 0 ? 'داخلي' : 'خارجي') : 'نسبي/أخرى';
      items.push([kind, ext, abs, tag, el.getAttribute('target') === '_blank' && !/noopener/.test(el.getAttribute('rel') || '') ? '⚠ target=_blank بدون noopener' : '']);
    });
  });
  if (!items.length) throw new Error('مفيش روابط في الكود ده');
  var hosts = {};
  items.forEach(function (i) { try { var h = new URL(i[2]).hostname; hosts[h] = (hosts[h] || 0) + 1; } catch (e) { } });
  var warn = items.filter(function (i) { return i[4]; }).length;
  var js = items.filter(function (i) { return /^javascript:/i.test(i[2]); }).length;
  $('out').innerHTML = '<div class="mn-panel"><h3>' + items.length + ' رابط</h3>' +
    E.kv([['داخلية', String(items.filter(function (i) { return i[1] === 'داخلي'; }).length)], ['خارجية', String(items.filter(function (i) { return i[1] === 'خارجي'; }).length)], ['دومينات مختلفة', String(Object.keys(hosts).length)], ['روابط javascript:', String(js)]]) +
    (warn ? E.warn(warn + ' رابط بيفتح في تاب جديد بدون rel="noopener" — بيسيب الصفحة عرضة لـtabnabbing.') : '') +
    E.table(['النوع', 'النطاق', 'الرابط', 'الوسم', 'ملاحظة'], items.slice(0, 200).map(function (i) { return { cells: i, cls: i[4] ? 'warn' : '' }; })) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
$('file').onchange = E.wrap(null, async function () {
  var f = $('file').files[0];
  if (!f) return;
  $('txt').value = await f.text();
  $('run').click();
});
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['رابط', 'سكربت', 'googletagmanager', 'target=_blank بدون noopener']},
})

# ---------------------------------------------------------------- HTTP request builder
TOOLS.append({
 'slug': 'http-request-builder', 'cat': 'daily',
 'name': 'مولّد طلبات HTTP',
 'lead': 'ابنِ طلب HTTP (method وURL وهيدرات وجسم) وطلّع أمر curl وكود fetch وPython جاهز للتجربة.',
 'what': 'بيبني طلب HTTP من اختياراتك: الطريقة (GET/POST/PUT/PATCH/DELETE/HEAD)، الرابط، الهيدرات سطر لكل واحدة، والجسم (JSON أو نص)، وبيطلع ثلاث صيغ جاهزة: curl، JavaScript fetch، وPython requests — مع فحص صحة الرابط وصيغة JSON.',
 'when': 'لما تجرب API وتحتاج أمر جاهز تلصقه في التيرمنال، أو توثّق طلب لفريق، أو تحوّل طلب من Postman لكود.',
 'limits': 'الأداة بتولّد الكود بس ومش بتنفّذ الطلب. مش بتضيف مصادقة تلقائيًا — اكتب هيدر Authorization بنفسك (والأفضل تحطه في متغير بيئة مش في الكود).',
 'privacy': PRIV_OFF,
 'keys': 'http request curl fetch api طلب',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="method">الطريقة</label><select id="method"><option>GET</option><option>POST</option><option>PUT</option><option>PATCH</option><option>DELETE</option><option>HEAD</option></select></div>
    <div><label class="fl" for="url">الرابط</label><input type="text" class="f" id="url" value="https://api.example.com/v1/users" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="headers">الهيدرات (سطر لكل واحدة: Name: value)</label><textarea class="f" id="headers" style="min-height:80px;direction:ltr;text-align:left">Content-Type: application/json
Authorization: Bearer YOUR_TOKEN</textarea></div>
    <div><label class="fl" for="body">الجسم</label><textarea class="f" id="body" style="min-height:80px;direction:ltr;text-align:left">{"name": "Ahmed", "role": "admin"}</textarea></div>
  </div>
  <div class="btn-row"><button id="run" class="big">ولّد الكود</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
function shq(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'"; }
function run() {
  var url = $('url').value.trim();
  try { new URL(url); } catch (e) { throw new Error('الرابط غير صالح'); }
  var method = $('method').value;
  var hdrs = $('headers').value.split('\n').map(function (l) { return l.trim(); }).filter(Boolean).map(function (l) {
    var i = l.indexOf(':');
    if (i < 0) throw new Error('هيدر غير صالح: ' + l);
    return [l.slice(0, i).trim(), l.slice(i + 1).trim()];
  });
  var body = $('body').value.trim();
  if (body && /json/i.test((hdrs.find(function (h) { return /content-type/i.test(h[0]); }) || ['', ''])[1])) {
    try { JSON.parse(body); } catch (e) { throw new Error('الجسم مش JSON صالح: ' + e.message); }
  }
  var curl = 'curl -X ' + method + ' ' + shq(url);
  hdrs.forEach(function (h) { curl += ' \\\n  -H ' + shq(h[0] + ': ' + h[1]); });
  if (body) curl += ' \\\n  -d ' + shq(body);
  var js = 'const res = await fetch(' + JSON.stringify(url) + ', {\n  method: ' + JSON.stringify(method) + ',\n  headers: ' + JSON.stringify(Object.fromEntries(hdrs), null, 2).replace(/\n/g, '\n  ') + (body ? ',\n  body: JSON.stringify(' + body + ')' : '') + '\n});\nconst data = await res.json();';
  var py = 'import requests\n\nresp = requests.request(' + JSON.stringify(method) + ', ' + JSON.stringify(url) + ',\n    headers=' + JSON.stringify(Object.fromEntries(hdrs)) + (body ? ',\n    json=' + body : '') + ')\nprint(resp.status_code, resp.text)';
  $('out').innerHTML = '<div class="mn-panel"><h3>curl</h3><pre class="mn-pre">' + E.esc(curl) + '</pre>' +
    '<h3 style="margin-top:14px">JavaScript (fetch)</h3><pre class="mn-pre">' + E.esc(js) + '</pre>' +
    '<h3 style="margin-top:14px">Python</h3><pre class="mn-pre">' + E.esc(py) + '</pre>' +
    E.kv([['الطريقة', method], ['عدد الهيدرات', String(hdrs.length)], ['فيه جسم', body ? 'أيوه' : 'لا']]) +
    '<p class="mn-note">لو فيه توكن، خليه في متغير بيئة (export TOKEN=...) واستخدمه في الأمر بدل ما تكتبه صريح.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['curl -X GET', 'fetch(', 'requests.request', 'Bearer']},
})

# ---------------------------------------------------------------- Tafqeet
TOOLS.append({
 'slug': 'tafqeet', 'cat': 'daily',
 'name': 'تفقيط المبالغ بالعربي',
 'lead': 'حوّل أي مبلغ رقمًا إلى كلام عربي مكتوب (تفقيط) جاهز للصق في شيك أو عقد أو فاتورة.',
 'what': 'بيحوّل الرقم لكلام عربي كامل: الآلاف والملايين والمليارات، مع الكسور (قرش/هللة/سنت) وصيغة العملة (جنيه/ريال/دولار/درهم/دينار)، وبيعرض المبلغ رقمًا بالفواصل وبالكلمات.',
 'when': 'لما تكتب شيك أو عقد أو فاتورة رسمية ومحتاج المبلغ بالحروف، أو تصدّر مستند مالي بالعربي.',
 'limits': 'التفقيط مبني على قواعد العدد العربية المبسّطة (المذكر) وبيغطي لحد المليارات. صيغة المؤنث والمثنى في العملات مبسّطة، فلو المستند رسمي جدًا راجع الصياغة النهائية. مش بديل عن مراجعة محاسب.',
 'privacy': PRIV_OFF,
 'keys': 'تفقيط مبلغ بالحروف شيك فاتورة عربي',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="num">المبلغ</label><input type="text" class="f" id="num" value="1450.75" inputmode="decimal" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="cur">العملة</label><select id="cur">
      <option value="جنيه|قرش">جنيه مصري / قرش</option>
      <option value="ريال|هللة">ريال سعودي / هللة</option>
      <option value="درهم|فلس">درهم إماراتي / فلس</option>
      <option value="دينار|فلس">دينار كويتي / فلس</option>
      <option value="دولار|سنت">دولار / سنت</option>
      <option value="يورو|سنت">يورو / سنت</option>
    </select></div>
  </div>
  <div class="btn-row"><button id="run" class="big">فقّط</button><button class="ghost" id="copy" type="button">نسخ</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var ONES = ['', 'واحد', 'اثنان', 'ثلاثة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'ثمانية', 'تسعة'];
var TEENS = ['عشرة', 'أحد عشر', 'اثنا عشر', 'ثلاثة عشر', 'أربعة عشر', 'خمسة عشر', 'ستة عشر', 'سبعة عشر', 'ثمانية عشر', 'تسعة عشر'];
var TENS = ['', '', 'عشرون', 'ثلاثون', 'أربعون', 'خمسون', 'ستون', 'سبعون', 'ثمانون', 'تسعون'];
var HUND = ['', 'مئة', 'مئتان', 'ثلاثمئة', 'أربعمئة', 'خمسمئة', 'ستمئة', 'سبعمئة', 'ثمانمئة', 'تسعمئة'];
var SCALES = [[1000000000, 'مليار', 'ملياران', 'مليارات', 'مليار'], [1000000, 'مليون', 'مليونان', 'ملايين', 'مليون'], [1000, 'ألف', 'ألفان', 'آلاف', 'ألف']];
var last = '';

function three(n) {
  var parts = [];
  var h = Math.floor(n / 100), r = n % 100;
  if (h) parts.push(HUND[h]);
  if (r >= 10 && r < 20) parts.push(TEENS[r - 10]);
  else {
    var t = Math.floor(r / 10), o = r % 10;
    if (o) parts.push(ONES[o]);
    if (t) parts.push(TENS[t]);
  }
  return parts.filter(Boolean).join(' و');
}
function scaleWord(n, sing, dual, plur, acc) {
  if (n === 1) return sing;
  if (n === 2) return dual;
  if (n >= 3 && n <= 10) return three(n) + ' ' + plur;
  return three(n) + ' ' + acc;
}
function tafqeet(n) {
  if (n === 0) return 'صفر';
  var parts = [];
  SCALES.forEach(function (s) {
    var v = Math.floor(n / s[0]);
    if (v > 0) { parts.push(scaleWord(v, s[1], s[2], s[3], s[4])); n = n % s[0]; }
  });
  if (n > 0) parts.push(three(n));
  return parts.join(' و');
}
function run() {
  var raw = $('num').value.replace(/[,٬\s]/g, '').replace(/[٠-٩]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'.indexOf(d); });
  var v = parseFloat(raw);
  if (!isFinite(v) || v < 0) throw new Error('اكتب مبلغ صحيح موجب');
  if (v >= 1e12) throw new Error('المبلغ كبير جدًا — الحد مليار');
  var int = Math.floor(v), frac = Math.round((v - int) * 100);
  if (frac === 100) { int += 1; frac = 0; }
  var cur = $('cur').value.split('|');
  var words = tafqeet(int) + ' ' + cur[0];
  if (frac) words += ' و' + tafqeet(frac) + ' ' + cur[1];
  words += ' فقط لا غير';
  last = words;
  $('out').innerHTML = '<div class="mn-panel"><h3>التفقيط</h3>' +
    E.kv([['المبلغ رقمًا', v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })], ['صحيح', int.toLocaleString('en-US')], ['كسور', String(frac)], ['العملة', cur[0] + ' / ' + cur[1]]]) +
    '<pre class="mn-pre" id="res" style="direction:rtl;text-align:right;font-family:Cairo,sans-serif;font-size:1rem;line-height:2">' + E.esc(words) + '</pre></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'num': '1450.75'}, 'click': 'run', 'expect': ['ألف و', 'جنيه', 'قرش', 'فقط لا غير']},
})

# ---------------------------------------------------------------- Arabic text analyzer
TOOLS.append({
 'slug': 'arabic-text-analyzer', 'cat': 'daily',
 'name': 'محلل النص العربي',
 'lead': 'حلّل نص عربي: عدد الحروف والكلمات، نسبة العربية، أكثر الكلمات تكرارًا، والأخطاء الشائعة (همزات وتاء مربوطة).',
 'what': 'بيحسب إحصائيات النص: حروف وكلمات وجمل وأسطر، نسبة الحروف العربية مقارنة باللاتينية والأرقام، أكثر 15 كلمة تكرارًا (بدون كلمات الوقف)، متوسط طول الكلمة، وكشف ملاحظات شائعة: همزات مكتوبة غلط (إ/أ/ا)، تاء مربوطة/هاء، تشكيل غير متسق، ومسافات مزدوجة. وفيه تحويل الأرقام بين الهندية والعربية.',
 'when': 'لما تراجع نص تسويقي أو مقال أو ترجمة قبل النشر، أو تتحقق من اتساق مصطلحات في مستند كبير، أو تدرس نص عميل.',
 'limits': 'إحصاء وتنبيهات لغوية بسيطة، مش مدقق إملائي ولا نحوي كامل. كلمات الوقف العربية محدودة، والتنبيهات احتمالية (الهمزة ممكن تكون صح في سياقها).',
 'privacy': PRIV_OFF,
 'keys': 'تحليل نص عربي إحصاء كلمات همزة تاء مربوطة',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="txt">النص</label>
  <textarea class="f" id="txt" style="min-height:150px">شركة Mr Network بتقدم خدمات أمن المعلومات والبرمجيات. الشركة بتعمل في مصر ومنطقة الخليج، وعندها فريق متخصص في اختبار الاختراق والحماية.</textarea>
  <div class="btn-row"><button id="run" class="big">حلّل</button><button class="ghost" id="digits" type="button">تحويل الأرقام (هندية ↔ عربية)</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var STOP = 'من في على إلى عن أن إن ما لا هو هي هم كان كانت هذا هذه ذلك التي الذي مع أو ثم قد كل بعض غير بين عند لكن إذا حتى'.split(' ');
function run() {
  var t = $('txt').value;
  if (!t.trim()) throw new Error('اكتب نص');
  var chars = Array.from(t);
  var letters = chars.filter(function (c) { return /[\u0600-\u06FF]/.test(c); });
  var latin = chars.filter(function (c) { return /[A-Za-z]/.test(c); });
  var digits = chars.filter(function (c) { return /[0-9٠-٩]/.test(c); });
  var words = t.trim().split(/\s+/).filter(Boolean);
  var arWords = words.filter(function (w) { return /[\u0600-\u06FF]/.test(w); });
  var sentences = t.split(/[.!?؟\n]+/).filter(function (s) { return s.trim(); });
  var freq = {};
  words.forEach(function (w) {
    var k = w.replace(/[^\u0600-\u06FFA-Za-z0-9]/g, '');
    if (!k || STOP.indexOf(k) >= 0 || k.length < 3) return;
    freq[k] = (freq[k] || 0) + 1;
  });
  var top = Object.keys(freq).map(function (k) { return [k, freq[k]]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, 15);
  var notes = [];
  var hamzaA = (t.match(/[اأإآ]/g) || []).length;
  if (/[إأ]/.test(t)) notes.push('فيه همزات (إ/أ) — راجعها، أحيانًا الصح «ا» أو العكس.');
  if (/ة\b|ه\b/.test(t)) notes.push('فيه تاء مربوطة (ة) وهاء (ه) في آخر الكلمات — من أشهر أخطاء الكتابة العربية.');
  if (/\s{2,}/.test(t)) notes.push('فيه مسافات مزدوجة (' + (t.match(/\s{2,}/g) || []).length + ' موضع).');
  if (/[\u064B-\u0652]/.test(t)) notes.push('فيه تشكيل — تأكد إنه متسق مع باقي النص.');
  if (!notes.length) notes.push('مفيش ملاحظات شكلية واضحة.');
  var avg = words.length ? Math.round(words.join('').length / words.length * 10) / 10 : 0;
  $('out').innerHTML = '<div class="mn-panel"><h3>إحصائيات</h3>' + E.kv([
    ['الحروف', String(chars.length)],
    ['الحروف العربية', String(letters.length) + ' (' + Math.round(letters.length / Math.max(1, chars.length) * 100) + '%)'],
    ['الحروف اللاتينية', String(latin.length)],
    ['الأرقام', String(digits.length)],
    ['الكلمات', String(words.length) + ' (عربية: ' + arWords.length + ')'],
    ['الجمل', String(sentences.length)],
    ['متوسط طول الكلمة', avg + ' حرف']
  ]) + '</div>' +
  '<div class="mn-panel"><h3>أكثر الكلمات تكرارًا</h3>' + (top.length ? E.table(['الكلمة', 'التكرار'], top) : E.note('مفيش كلمات متكررة كفاية.')) + '</div>' +
  '<div class="mn-panel"><h3>ملاحظات</h3><ul class="flags">' + notes.map(function (n) { return '<li>' + E.esc(n) + '</li>'; }).join('') + '</ul></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('digits').onclick = function () {
  var t = $('txt').value;
  var hasHindi = /[٠-٩]/.test(t);
  var out = hasHindi ? t.replace(/[٠-٩]/g, function (d) { return String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)); })
                     : t.replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[+d]; });
  $('txt').value = out;
  $('run').click();
};
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['إحصائيات', 'الكلمات', 'أكثر الكلمات', 'ملاحظات']},
})

# ---------------------------------------------------------------- Hijri converter
TOOLS.append({
 'slug': 'hijri-converter', 'cat': 'daily',
 'name': 'تحويل التاريخ الهجري والميلادي',
 'lead': 'حوّل بين التاريخ الهجري والميلادي في الاتجاهين، وشوف يوم الأسبوع والتاريخ بالعربي.',
 'what': 'بيحوّل تاريخ ميلادي (YYYY-MM-DD) لتاريخ هجري والعكس باستخدام التقويم الهجري الحسابي (الجدولي)، وبيعرض يوم الأسبوع بالعربي وأسماء الشهور الهجرية، مع تحقق من صحة التاريخ المدخل.',
 'when': 'لما تحتاج تاريخ هجري في مستند أو عقد أو خطاب رسمي، أو تحوّل تاريخ من مستند قديم مكتوب هجري.',
 'limits': 'الحساب جدولي (تقويم أم القرى الحسابي) وممكن يفرق يوم عن رؤية الهلال المحلية. للتواريخ الشرعية الرسمية راجع تقويم الجهة الرسمية في بلدك.',
 'privacy': PRIV_OFF,
 'keys': 'هجري ميلادي تحويل تاريخ تقويم',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="mode">الاتجاه</label><select id="mode"><option value="g2h">ميلادي ← هجري</option><option value="h2g">هجري ← ميلادي</option></select></div>
    <div><label class="fl" for="d">التاريخ</label><input type="text" class="f" id="d" value="2026-12-31" placeholder="2026-12-31 أو 1448-07-21" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">حوّل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var HM = ['محرم', 'صفر', 'ربيع الأول', 'ربيع الآخر', 'جمادى الأولى', 'جمادى الآخرة', 'رجب', 'شعبان', 'رمضان', 'شوال', 'ذو القعدة', 'ذو الحجة'];
var D = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];

function g2h(y, m, d) {
  var jd = Math.floor((1461 * (y + 4800 + Math.floor((m - 14) / 12))) / 4) + Math.floor((367 * (m - 2 - 12 * Math.floor((m - 14) / 12))) / 12) - Math.floor((3 * Math.floor((y + 4900 + Math.floor((m - 14) / 12)) / 100)) / 4) + d - 32075;
  var l0 = jd - 1948440 + 10632;
  var n = Math.floor((l0 - 1) / 10631);
  l0 = l0 - 10631 * n + 354;
  var j = Math.floor((10985 - l0) / 5316) * Math.floor((50 * l0) / 17719) + Math.floor(l0 / 5670) * Math.floor((43 * l0) / 15238);
  l0 = l0 - Math.floor((30 - j) / 15) * Math.floor((17719 * j) / 50) - Math.floor(j / 16) * Math.floor((15238 * j) / 43) + 29;
  var hm = Math.floor((24 * l0) / 709);
  var hd = l0 - Math.floor((709 * hm) / 24);
  var hy = 30 * n + j - 30;
  return { y: hy, m: hm, d: hd };
}
function h2g(hy, hm, hd) {
  var jd = Math.floor((11 * hy + 3) / 30) + 354 * hy + 30 * hm - Math.floor((hm - 1) / 2) + hd + 1948440 - 385;
  var l = jd + 68569, n = Math.floor((4 * l) / 146097);
  l = l - Math.floor((146097 * n + 3) / 4);
  var i = Math.floor((4000 * (l + 1)) / 1461001);
  l = l - Math.floor((1461 * i) / 4) + 31;
  var j = Math.floor((80 * l) / 2447), day = l - Math.floor((2447 * j) / 80);
  l = Math.floor(j / 11);
  var month = j + 2 - 12 * l, year = 100 * (n - 49) + i + l;
  return { y: year, m: month, d: day };
}
function fmt(o) { return o.y + '-' + ('0' + o.m).slice(-2) + '-' + ('0' + o.d).slice(-2); }

function run() {
  var m = $('d').value.trim().match(/^(\d{3,4})-(\d{1,2})-(\d{1,2})$/);
  if (!m) throw new Error('اكتب التاريخ بالشكل YYYY-MM-DD');
  var y = +m[1], mo = +m[2], d = +m[3];
  var out, rows;
  if ($('mode').value === 'g2h') {
    var dt = new Date(Date.UTC(y, mo - 1, d));
    if (dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) throw new Error('تاريخ ميلادي غير موجود');
    var h = g2h(y, mo, d);
    out = fmt(h) + ' هـ';
    rows = [['التاريخ الميلادي', fmt({ y: y, m: mo, d: d })], ['الهجري', h.d + ' ' + HM[h.m - 1] + ' ' + h.y + ' هـ'], ['يوم الأسبوع', D[dt.getUTCDay()]]];
  } else {
    if (mo < 1 || mo > 12 || d < 1 || d > 30) throw new Error('شهر أو يوم هجري غير صالح (الشهر 1-12 واليوم 1-30)');
    var g = h2g(y, mo, d);
    var dt2 = new Date(Date.UTC(g.y, g.m - 1, g.d));
    out = fmt(g);
    rows = [['التاريخ الهجري', d + ' ' + HM[mo - 1] + ' ' + y + ' هـ'], ['الميلادي', fmt(g)], ['يوم الأسبوع', D[dt2.getUTCDay()]]];
  }
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(out) + '</h3>' + E.kv(rows) +
    '<p class="mn-note">الحساب جدولي (أم القرى) — ممكن يفرق يوم عن رؤية الهلال.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'mode': 'g2h', 'd': '2026-12-31'}, 'click': 'run', 'expect': ['هـ', 'يوم الأسبوع', 'التاريخ الميلادي']},
})

# ---------------------------------------------------------------- Arabic keyboard fix
TOOLS.append({
 'slug': 'arabic-keyboard-fix', 'cat': 'daily',
 'name': 'إصلاح لوحة المفاتيح (عربي ↔ إنجليزي)',
 'lead': 'كتبت كلام وطلعت حروف عربية بدل الإنجليزية (أو العكس)؟ حوّل النص بالخريطة الصح للوحة المفاتيح.',
 'what': 'بيحوّل نص مكتوب بلوحة مفاتيح غلط: من حروف عربية لمفاتيحها الإنجليزية المقابلة (ض=q، ش=a، ا=h…) والعكس، مع الحفاظ على المسافات والأرقام والرموز، وكشف الاتجاه تلقائيًا.',
 'when': 'لما تكتب رسالة أو كود واللغة مقلوبة، أو تستلم نص من حد عنده نفس المشكلة وتحتاج تفهمه بسرعة.',
 'limits': 'بيشتغل على تخطيط لوحة المفاتيح العربي القياسي (101). لو مستخدم تخطيط مختلف (مثل AZERTY أو لوحة مخصصة) التحويل ممكن يطلع مش مضبوط. مش بيصلح الأخطاء الإملائية.',
 'privacy': PRIV_OFF,
 'keys': 'لوحة مفاتيح عربي انجليزي تحويل كيبورد',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="dir">الاتجاه</label><select id="dir"><option value="auto">تلقائي</option><option value="ar2en">عربي ← إنجليزي</option><option value="en2ar">إنجليزي ← عربي</option></select></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">النص</label>
  <textarea class="f" id="txt" style="min-height:110px">اثممخ هشؤشى</textarea>
  <div class="btn-row"><button id="run" class="big">حوّل</button><button class="ghost" id="copy" type="button">نسخ</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var PAIRS = [['ض','q'],['ص','w'],['ث','e'],['ق','r'],['ف','t'],['غ','y'],['ع','u'],['ه','i'],['خ','o'],['ح','p'],['ج','['],['د',']'],
             ['ش','a'],['س','s'],['ي','d'],['ب','f'],['ل','g'],['ا','h'],['ت','j'],['ن','k'],['م','l'],['ك',';'],['ط',"'"],
             ['ئ','z'],['ء','x'],['ؤ','c'],['ر','v'],['لا','b'],['ى','n'],['ة','m'],['و',','],['ز','.'],['ظ','/'],['ى','n']];
var ar2en = {}, en2ar = {};
PAIRS.forEach(function (p) { ar2en[p[0]] = p[1]; en2ar[p[1]] = p[0]; });
var last = '';
function conv(t, dir) {
  if (dir === 'auto') {
    var ar = (t.match(/[\u0600-\u06FF]/g) || []).length, en = (t.match(/[a-z]/gi) || []).length;
    dir = ar >= en ? 'ar2en' : 'en2ar';
  }
  var map = dir === 'ar2en' ? ar2en : en2ar;
  var out = '';
  Array.from(t).forEach(function (c) {
    var k = c.toLowerCase();
    out += (map[k] !== undefined ? map[k] : c);
  });
  return { text: out, dir: dir };
}
function run() {
  var t = $('txt').value;
  if (!t) throw new Error('اكتب النص');
  var r = conv(t, $('dir').value);
  last = r.text;
  $('out').innerHTML = '<div class="mn-panel"><h3>الناتج</h3>' +
    E.kv([['الاتجاه', r.dir === 'ar2en' ? 'عربي ← إنجليزي' : 'إنجليزي ← عربي'], ['عدد الحروف', String(Array.from(t).length)]]) +
    '<pre class="mn-pre" id="res" style="direction:ltr;text-align:left;font-size:.95rem">' + E.esc(r.text) + '</pre>' +
    '<p class="mn-note">لو الناتج مش مضبوط، جرّب تغيّر الاتجاه يدويًا — النص المختلط ممكن يخدع الكشف التلقائي.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'txt': 'اثممخ', 'dir': 'ar2en'}, 'click': 'run', 'expect': ['الناتج', 'hello']},
})

# ---------------------------------------------------------------- Timer / stopwatch
TOOLS.append({
 'slug': 'timer-stopwatch', 'cat': 'daily',
 'name': 'مؤقّت وساعة إيقاف',
 'lead': 'مؤقّت تنازلي وساعة إيقاف بعدّاد واضح وتنبيه صوتي عند انتهاء الوقت — من غير أي تطبيق.',
 'what': 'فيه وضعين: مؤقّت تنازلي (تحدد دقايق وثواني، وبيصفر تنبيه صوتي عند الصفر مع تغيير عنوان التاب) وساعة إيقاف بعدّاد يعدّ لقدام مع لفات (laps) وأسرع/أبطأ لفة.',
 'when': 'لما تختبر وقت استجابة، أو تقيس مدة مهمة، أو تحتاج مؤقّت سريع لتمرين أو اجتماع.',
 'limits': 'الدقة تعتمد على المتصفح — لو التاب اتقفل أو الجهاز نام، العدّاد بيعتمد على الساعة الحقيقية مش على العد التراكمي، فممكن يتأخر لحظة. التنبيه صوتي جوه المتصفح بس (مش إشعار نظام).',
 'privacy': PRIV_OFF,
 'keys': 'مؤقت عداد ساعة ايقاف وقت',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="mode">الوضع</label><select id="mode"><option value="down">مؤقّت تنازلي</option><option value="up">ساعة إيقاف</option></select></div>
    <div><label class="fl" for="mins">دقايق</label><input type="text" class="f" id="mins" value="5" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="secs">ثواني</label><input type="text" class="f" id="secs" value="0" inputmode="numeric" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">ابدأ</button><button class="ghost" id="pause" type="button">إيقاف مؤقت</button><button class="ghost" id="lap" type="button">لفة</button><button class="ghost" id="reset" type="button">تصفير</button></div>
</form>
<div class="mn-panel" style="text-align:center;margin-top:16px">
  <div id="clock" style="font-family:Orbitron,monospace;font-size:2.6rem;color:var(--cyan);direction:ltr">00:00</div>
  <div id="state" class="mn-note">جاهز</div>
</div>
''',
 'js': r'''
var $ = E.$;
var running = false, paused = false, endAt = 0, startAt = 0, elapsed = 0, timer = null, laps = [];
function fmt(ms) {
  ms = Math.max(0, ms);
  var s = Math.floor(ms / 1000), m = Math.floor(s / 60), h = Math.floor(m / 60);
  var out = (h ? h + ':' : '') + ('0' + (m % 60)).slice(-2) + ':' + ('0' + (s % 60)).slice(-2);
  return out + '.' + String(Math.floor((ms % 1000) / 100));
}
function beep() {
  try {
    var ctx = new (window.AudioContext || window.webkitAudioContext)();
    [0, 0.35, 0.7].forEach(function (t) {
      var o = ctx.createOscillator(), g = ctx.createGain();
      o.frequency.value = 880; o.type = 'sine';
      g.gain.value = 0.15;
      o.connect(g); g.connect(ctx.destination);
      o.start(ctx.currentTime + t); o.stop(ctx.currentTime + t + 0.22);
    });
  } catch (e) { }
}
function tick() {
  var ms;
  if ($('mode').value === 'down') ms = endAt - Date.now();
  else ms = elapsed + (running && !paused ? Date.now() - startAt : 0);
  $('clock').textContent = fmt(ms);
  if ($('mode').value === 'down' && ms <= 0 && running) {
    running = false; clearInterval(timer);
    $('state').textContent = 'خلص الوقت!';
    document.title = '⏰ خلص الوقت — Mr Network';
    beep();
  }
}
function start() {
  if (running && !paused) return;
  if ($('mode').value === 'down' && !running) {
    var ms = (parseInt($('mins').value, 10) || 0) * 60000 + (parseInt($('secs').value, 10) || 0) * 1000;
    if (ms <= 0) throw new Error('حدد وقت أكبر من صفر');
    endAt = Date.now() + ms;
  } else if ($('mode').value === 'up' && !running) {
    elapsed = 0; startAt = Date.now();
  } else if (paused) { startAt = Date.now(); }
  running = true; paused = false;
  $('state').textContent = 'شغال';
  clearInterval(timer); timer = setInterval(tick, 100);
  tick();
}
function pause() {
  if (!running) return;
  if (!paused) { paused = true; if ($('mode').value === 'up') elapsed += Date.now() - startAt; $('state').textContent = 'متوقف مؤقتًا'; }
  else { startAt = Date.now(); paused = false; $('state').textContent = 'شغال'; }
}
function reset() {
  running = false; paused = false; laps = []; clearInterval(timer);
  elapsed = 0; document.title = 'Mr Network Cybersecurity';
  $('clock').textContent = fmt($('mode').value === 'down' ? (parseInt($('mins').value, 10) || 0) * 60000 : 0);
  $('state').textContent = 'جاهز';
  $('out').innerHTML = '';
}
function lap() {
  if ($('mode').value !== 'up' || !running) return;
  var now = elapsed + (paused ? 0 : Date.now() - startAt);
  laps.push(now);
  var rows = laps.map(function (t, i) {
    var prev = i ? laps[i - 1] : 0;
    return [String(i + 1), fmt(t), fmt(t - prev)];
  });
  $('out').innerHTML = '<div class="mn-panel"><h3>' + laps.length + ' لفة</h3>' + E.table(['#', 'الوقت الكلي', 'اللفة'], rows) + '</div>';
}
$('run').onclick = E.wrap($('run'), start);
$('pause').onclick = function () { pause(); };
$('lap').onclick = function () { lap(); };
$('reset').onclick = function () { reset(); };
$('mode').onchange = function () { reset(); };
reset();
E.state('idle');
''',
 'test': {'fill': {'mins': '0', 'secs': '2'}, 'click': 'run',
          'assertJS': "(function(){var c=document.getElementById('clock').innerText;return /^00:0[0-2]\\.\\d$/.test(c) && document.getElementById('state').innerText.indexOf('شغال')>=0;})()"},
})

# ---------------------------------------------------------------- Business days
TOOLS.append({
 'slug': 'business-days', 'cat': 'daily',
 'name': 'حاسبة أيام العمل',
 'lead': 'احسب عدد أيام العمل بين تاريخين (بدون الجمعة والسبت افتراضيًا)، مع إضافة أيام عمل لتاريخ.',
 'what': 'بيحسب عدد أيام العمل بين تاريخين مع استبعاد أيام الراحة اللي تحددها (جمعة/سبت أو سبت/أحد)، وبيستبعد الأعياد اللي تكتبها، وبيضيف عدد أيام عمل لتاريخ بداية ويطلع التاريخ الناتج.',
 'when': 'لما تحسب مدة تسليم مشروع أو مهلة عقد أو موعد صيانة بأيام عمل مش أيام تقويم.',
 'limits': 'الأعياد بتتكتب يدويًا (مفيش تقويم أعياد رسمي لكل بلد). حساب على مستوى اليوم، ومش بياخد في اعتبار أيام العمل الجزئية أو ساعات العمل.',
 'privacy': PRIV_OFF,
 'keys': 'أيام عمل حساب مهلة تسليم أعياد',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="from">من تاريخ</label><input type="text" class="f" id="from" value="2026-12-31" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="to">إلى تاريخ</label><input type="text" class="f" id="to" value="2027-01-15" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="weekend">أيام الراحة</label><select id="weekend"><option value="5,6">الجمعة والسبت</option><option value="0,6">الأحد والسبت</option><option value="5">الجمعة بس</option><option value="6">السبت بس</option></select></div>
    <div><label class="fl" for="add">أضف أيام عمل (اختياري)</label><input type="text" class="f" id="add" placeholder="10" inputmode="numeric" style="direction:ltr;text-align:left"></div>
  </div>
  <label class="fl" for="holidays" style="margin-top:10px">أعياد (سطر لكل تاريخ YYYY-MM-DD)</label>
  <textarea class="f" id="holidays" style="min-height:70px;direction:ltr;text-align:left"></textarea>
  <div class="btn-row"><button id="run" class="big">احسب</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var D = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
function pd(s) {
  var m = String(s).trim().match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/);
  if (!m) throw new Error('تاريخ غير صالح: ' + s);
  var d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
  if (d.getUTCMonth() !== +m[2] - 1) throw new Error('تاريخ غير موجود: ' + s);
  return d;
}
function key(d) { return d.toISOString().slice(0, 10); }
function run() {
  var a = pd($('from').value), b = pd($('to').value);
  if (b < a) { var t = a; a = b; b = t; }
  var we = $('weekend').value.split(',').map(Number);
  var hol = {};
  $('holidays').value.split('\n').map(function (s) { return s.trim(); }).filter(Boolean).forEach(function (s) { hol[key(pd(s))] = 1; });
  var total = 0, work = 0, skippedWeekend = 0, skippedHoliday = 0;
  var cur = new Date(a.getTime());
  while (cur <= b) {
    total++;
    if (we.indexOf(cur.getUTCDay()) >= 0) skippedWeekend++;
    else if (hol[key(cur)]) skippedHoliday++;
    else work++;
    cur = new Date(cur.getTime() + 86400000);
  }
  var rows = [
    ['من', key(a) + ' (' + D[a.getUTCDay()] + ')'],
    ['إلى', key(b) + ' (' + D[b.getUTCDay()] + ')'],
    ['إجمالي الأيام', String(total)],
    ['أيام عمل', String(work)],
    ['أيام راحة (استُبعدت)', String(skippedWeekend)],
    ['أعياد (استُبعدت)', String(skippedHoliday)]
  ];
  var addN = parseInt($('add').value, 10);
  if (addN > 0) {
    var c = new Date(b.getTime()), added = 0;
    while (added < addN) {
      c = new Date(c.getTime() + 86400000);
      if (we.indexOf(c.getUTCDay()) < 0 && !hol[key(c)]) added++;
    }
    rows.push(['بعد ' + addN + ' يوم عمل من النهاية', key(c) + ' (' + D[c.getUTCDay()] + ')']);
  }
  $('out').innerHTML = '<div class="mn-panel"><h3>' + work + ' يوم عمل</h3>' + E.kv(rows) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'from': '2026-12-31', 'to': '2027-01-15', 'weekend': '5,6', 'add': '10'}, 'click': 'run', 'expect': ['يوم عمل', 'إجمالي الأيام', 'بعد 10 يوم عمل']},
})

# ---------------------------------------------------------------- Currency converter
TOOLS.append({
 'slug': 'currency-converter', 'cat': 'daily',
 'name': 'محوّل عملات (أسعار ثابتة)',
 'lead': 'حوّل بين العملات بأسعار مرجعية مضمّنة في الصفحة — من غير إنترنت ومن غير أي طلب لخدمة خارجية.',
 'what': 'بيحوّل مبلغ من عملة لعملة تانية باستخدام جدول أسعار مرجعية مضمّن في الصفحة، وبيعرض سعر الوحدة والتاريخ المرجعي للجدول، وكمان بيحسب عكسيًا.',
 'when': 'لتقدير سريع لميزانية أو فاتورة بعملة تانية لما تكون محتاج رقم تقريبي، مش سعر تنفيذ.',
 'limits': 'الأسعار ثابتة ومكتوبة في الصفحة ومش بتتحدّث تلقائيًا — دي مش أسعار لحظية ولا أسعار بنك أو صرافة. للسعر الفعلي ارجع لبنكك أو مصدر السوق. الأداة بتقول كده صراحةً في النتيجة.',
 'privacy': PRIV_OFF,
 'keys': 'تحويل عملات دولار يورو جنيه سعر صرف',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="amt">المبلغ</label><input type="text" class="f" id="amt" value="100" inputmode="decimal" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="from">من</label><select id="from"></select></div>
    <div><label class="fl" for="to">إلى</label><select id="to"></select></div>
  </div>
  <div class="btn-row"><button id="run" class="big">حوّل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
// Reference rates against USD, fixed and embedded. NOT live.
var RATES = { USD: 1, EUR: 0.92, GBP: 0.79, EGP: 47.6, SAR: 3.75, AED: 3.6725, KWD: 0.307, QAR: 3.64, JOD: 0.709, TRY: 34.2, INR: 84.1, JPY: 152.5, CNY: 7.24, CAD: 1.36, AUD: 1.52, CHF: 0.885, SEK: 10.5, NOK: 10.7, DKK: 6.87, RUB: 92.5, ZAR: 18.2, BRL: 5.15, MXN: 17.1, NGN: 1580, KES: 129, PKR: 278, BDT: 119, IDR: 15850, MYR: 4.45, SGD: 1.34, KRW: 1350, HKD: 7.78, TWD: 32.3, THB: 34.6, ILS: 3.72, MAD: 9.85, TND: 3.11, DZD: 134, IQD: 1310, LYD: 4.85, SDG: 601, YER: 250, OMR: 0.3845, BHD: 0.376, LBP: 89500, SYP: 13000 };
var NAMES = { USD: 'دولار أمريكي', EUR: 'يورو', GBP: 'جنيه إسترليني', EGP: 'جنيه مصري', SAR: 'ريال سعودي', AED: 'درهم إماراتي', KWD: 'دينار كويتي', QAR: 'ريال قطري', JOD: 'دينار أردني', TRY: 'ليرة تركية', INR: 'روبية هندية', JPY: 'ين ياباني', CNY: 'يوان صيني', CAD: 'دولار كندي', AUD: 'دولار أسترالي', CHF: 'فرنك سويسري', SEK: 'كرونة سويدية', NOK: 'كرونة نرويجية', DKK: 'كرونة دنماركية', RUB: 'روبل روسي', ZAR: 'راند جنوب أفريقي', BRL: 'ريال برازيلي', MXN: 'بيزو مكسيكي', NGN: 'نايرا نيجيري', KES: 'شلن كيني', PKR: 'روبية باكستانية', BDT: 'تاكا بنغلاديشية', IDR: 'روبية إندونيسية', MYR: 'رينغيت ماليزي', SGD: 'دولار سنغافوري', KRW: 'وون كوري', HKD: 'دولار هونغ كونغ', TWD: 'دولار تايواني', THB: 'بات تايلاندي', ILS: 'شيكل', MAD: 'درهم مغربي', TND: 'دينار تونسي', DZD: 'دينار جزائري', IQD: 'دينار عراقي', LYD: 'دينار ليبي', SDG: 'جنيه سوداني', YER: 'ريال يمني', OMR: 'ريال عماني', BHD: 'دينار بحريني', LBP: 'ليرة لبنانية', SYP: 'ليرة سورية' };
var REF_DATE = '2026-12-31';
function opts() {
  var ks = Object.keys(RATES).sort();
  return ks.map(function (k) { return '<option value="' + k + '">' + k + ' — ' + (NAMES[k] || '') + '</option>'; }).join('');
}
$('from').innerHTML = opts(); $('to').innerHTML = opts();
$('from').value = 'USD'; $('to').value = 'EGP';
function fmtN(n) {
  if (Math.abs(n) >= 1000) return n.toLocaleString('en-US', { maximumFractionDigits: 2 });
  return String(Math.round(n * 1e6) / 1e6);
}
function run() {
  var a = parseFloat(String($('amt').value).replace(/[,\s]/g, ''));
  if (!isFinite(a)) throw new Error('اكتب مبلغ صحيح');
  var f = $('from').value, t = $('to').value;
  var usd = a / RATES[f], out = usd * RATES[t];
  var unit = (1 / RATES[f]) * RATES[t];
  $('out').innerHTML = '<div class="mn-panel"><h3>' + fmtN(a) + ' ' + f + ' = ' + fmtN(out) + ' ' + t + '</h3>' +
    E.kv([
      ['سعر الوحدة', '1 ' + f + ' = ' + fmtN(unit) + ' ' + t],
      ['عكسيًا', '1 ' + t + ' = ' + fmtN(1 / unit) + ' ' + f],
      ['المصدر', 'جدول أسعار مرجعية ثابت مضمّن في الصفحة'],
      ['تاريخ الجدول', REF_DATE]
    ]) +
    '<p class="mn-warn"><b>تنبيه مهم:</b> الأسعار دي ثابتة ومش لحظية ومش أسعار بنك أو صرافة — للاستخدام التقديري فقط. للسعر الفعلي ارجع لبنكك أو مصدر السوق الرسمي.</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'amt': '100', 'from': 'USD', 'to': 'EGP'}, 'click': 'run', 'expect': ['100 USD', '4,760', 'ثابتة', 'مش لحظية']},
})

# ---------------------------------------------------------------- Unit converter
TOOLS.append({
 'slug': 'unit-converter', 'cat': 'daily',
 'name': 'محوّل وحدات',
 'lead': 'حوّل بين وحدات الطول والوزن والحجم والمساحة والسرعة والحرارة والحوسبة — بدقة واضحة.',
 'what': 'محوّل وحدات متعدد التصنيفات: طول، وزن، حجم، مساحة، سرعة، حرارة، بيانات رقمية، وضغط. بيعرض النتيجة والمعامل المستخدم.',
 'when': 'لما تحتاج تحوّل مقاس أو وزن أو حجم، أو تحسب مساحة، أو تحوّل بين بايت وميجابايت، أو درجة حرارة.',
 'limits': 'معاملات قياسية معتمدة (SI والإمبراطورية). مش بيشمل وحدات قديمة إقليمية (زي القيراط المصري أو الأوقية المحلية) غير المذكورة في القايمة.',
 'privacy': PRIV_OFF,
 'keys': 'تحويل وحدات قياس طول وزن حجم حرارة',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="cat">التصنيف</label><select id="cat"></select></div>
    <div><label class="fl" for="amt">القيمة</label><input type="text" class="f" id="amt" value="1" inputmode="decimal" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="from">من</label><select id="from"></select></div>
    <div><label class="fl" for="to">إلى</label><select id="to"></select></div>
  </div>
  <div class="btn-row"><button id="run" class="big">حوّل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var CATS = {
  'طول': { m: 1, km: 1000, cm: 0.01, mm: 0.001, mi: 1609.344, yd: 0.9144, ft: 0.3048, in: 0.0254, nmi: 1852 },
  'وزن': { kg: 1, g: 0.001, mg: 0.000001, t: 1000, lb: 0.45359237, oz: 0.028349523125, st: 6.35029318 },
  'حجم': { L: 1, mL: 0.001, m3: 1000, gal_us: 3.785411784, qt_us: 0.946352946, pt_us: 0.473176473, cup: 0.2365882365, floz_us: 0.0295735295625, gal_uk: 4.54609 },
  'مساحة': { m2: 1, km2: 1000000, cm2: 0.0001, ha: 10000, ft2: 0.09290304, yd2: 0.83612736, acre: 4046.8564224, feddan: 4200.83 },
  'سرعة': { mps: 1, kph: 0.2777777778, mph: 0.44704, knot: 0.5144444444, fps: 0.3048 },
  'بيانات': { B: 1, KB: 1000, MB: 1e6, GB: 1e9, TB: 1e12, KiB: 1024, MiB: 1048576, GiB: 1073741824, TiB: 1099511627776, bit: 0.125 },
  'ضغط': { Pa: 1, kPa: 1000, MPa: 1e6, bar: 100000, atm: 101325, psi: 6894.757293168, mmHg: 133.322387415 },
  'حرارة': { C: 1, F: 1, K: 1 }
};
var NAMES = { m: 'متر', km: 'كيلومتر', cm: 'سنتيمتر', mm: 'مليمتر', mi: 'ميل', yd: 'يارد', ft: 'قدم', in: 'بوصة', nmi: 'ميل بحري', kg: 'كيلوجرام', g: 'جرام', mg: 'مليجرام', t: 'طن', lb: 'باوند', oz: 'أونصة', st: 'ستون', L: 'لتر', mL: 'مليلتر', m3: 'متر مكعب', gal_us: 'جالون أمريكي', qt_us: 'كوارت', pt_us: 'باينت', cup: 'كوب', floz_us: 'أونصة سائلة', gal_uk: 'جالون بريطاني', m2: 'متر مربع', km2: 'كيلومتر مربع', cm2: 'سنتيمتر مربع', ha: 'هكتار', ft2: 'قدم مربع', yd2: 'يارد مربع', acre: 'فدان إنجليزي', feddan: 'فدان مصري', mps: 'متر/ثانية', kph: 'كم/ساعة', mph: 'ميل/ساعة', knot: 'عقدة', fps: 'قدم/ثانية', B: 'بايت', KB: 'كيلوبايت', MB: 'ميجابايت', GB: 'جيجابايت', TB: 'تيرابايت', KiB: 'كيبي بايت', MiB: 'ميبي بايت', GiB: 'جيبي بايت', TiB: 'تيبي بايت', bit: 'بت', Pa: 'باسكال', kPa: 'كيلوباسكال', MPa: 'ميجاباسكال', bar: 'بار', atm: 'ضغط جوي', psi: 'PSI', mmHg: 'ملم زئبق', C: 'مئوية', F: 'فهرنهايت', K: 'كلفن' };
$('cat').innerHTML = Object.keys(CATS).map(function (c) { return '<option>' + c + '</option>'; }).join('');
function fillUnits() {
  var u = Object.keys(CATS[$('cat').value]);
  var o = u.map(function (k) { return '<option value="' + k + '">' + (NAMES[k] || k) + ' (' + k + ')</option>'; }).join('');
  $('from').innerHTML = o; $('to').innerHTML = o;
  $('from').selectedIndex = 0; $('to').selectedIndex = Math.min(1, u.length - 1);
}
function conv(cat, v, f, t) {
  if (cat === 'حرارة') {
    var c = f === 'C' ? v : f === 'F' ? (v - 32) * 5 / 9 : v - 273.15;
    return t === 'C' ? c : t === 'F' ? c * 9 / 5 + 32 : c + 273.15;
  }
  var tab = CATS[cat];
  return v * tab[f] / tab[t];
}
function fmtN(n) {
  if (!isFinite(n)) return '—';
  var a = Math.abs(n);
  if (a !== 0 && (a < 1e-6 || a >= 1e12)) return n.toExponential(6);
  return String(Math.round(n * 1e9) / 1e9);
}
function run() {
  var v = parseFloat(String($('amt').value).replace(/[,\s]/g, ''));
  if (!isFinite(v)) throw new Error('اكتب قيمة رقمية صحيحة');
  var cat = $('cat').value, f = $('from').value, t = $('to').value;
  var out = conv(cat, v, f, t);
  $('out').innerHTML = '<div class="mn-panel"><h3>' + fmtN(v) + ' ' + (NAMES[f] || f) + ' = ' + fmtN(out) + ' ' + (NAMES[t] || t) + '</h3>' +
    E.kv([['التصنيف', cat], ['القيمة بالوحدة الأساسية', fmtN(conv(cat, v, f, cat === 'حرارة' ? 'C' : Object.keys(CATS[cat])[0])) + ' ' + (cat === 'حرارة' ? 'C' : Object.keys(CATS[cat])[0])],
          ['الوحدة المصدر', (NAMES[f] || f) + ' (' + f + ')'], ['الوحدة الهدف', (NAMES[t] || t) + ' (' + t + ')']]) + '</div>';
}
$('cat').onchange = function () { fillUnits(); };
$('run').onclick = E.wrap($('run'), run);
fillUnits();
E.state('idle');
''',
 'test': {'fill': {'cat': 'طول', 'amt': '1', 'from': 'mi', 'to': 'km'}, 'click': 'run', 'expect': ['1.609344', 'كيلومتر']},
})

# ---------------------------------------------------------------- Markdown preview
TOOLS.append({
 'slug': 'markdown-preview', 'cat': 'text',
 'name': 'معاينة Markdown',
 'lead': 'اكتب Markdown وشوف النتيجة منسّقة فورًا، مع تصدير HTML نضيف وآمن.',
 'what': 'محرّر Markdown بسيط بيعرض معاينة مباشرة (عناوين، قوايم، أكواد، جداول، اقتباسات، روابط)، وبيولّد HTML نضيف من غير أي سكربتات، مع دعم اتجاه RTL للنص العربي.',
 'when': 'لتجهيز README أو ملاحظات أو مقال سريع، أو تحويل نص Markdown لـHTML تحطه في صفحة.',
 'limits': 'Markdown جزئي (CommonMark الأساسي + جداول + أكواد). مش بيشغّل HTML خام عمدًا (بيتم تعقيمه) ومش بيدعم إضافات زي footnotes أو math. المعاينة داخل الصفحة، مش ملف نهائي منسّق بالكامل.',
 'privacy': PRIV_OFF,
 'keys': 'ماركداون معاينة تحويل html محرر',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="md">نص Markdown</label>
  <textarea class="f" id="md" style="min-height:170px;direction:ltr;text-align:left"># عنوان تجريبي
نص عادي فيه **عريض** و*مائل* و`كود`.

- عنصر أول
- عنصر تاني

| عمود | قيمة |
| --- | --- |
| أ | 1 |

> اقتباس
</textarea>
  <div class="btn-row"><button id="run" class="big">اعرض</button><button class="ghost" id="copy" type="button">نسخ HTML</button></div>
</form>
<div id="prev" class="mn-panel" style="margin-top:14px"></div>
''',
 'js': r'''
var $ = E.$;
var lastHtml = '';
function esc(s) { return E.esc(s); }
function inline(s) {
  s = esc(s);
  s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
  s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/(^|[^*])\*([^*]+)\*/g, '$1<em>$2</em>');
  s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
  return s;
}
function mdToHtml(src) {
  var lines = String(src).replace(/\r/g, '').split('\n');
  var out = [], i = 0;
  while (i < lines.length) {
    var L = lines[i];
    if (/^\s*$/.test(L)) { i++; continue; }
    var m = L.match(/^(#{1,6})\s+(.*)$/);
    if (m) { out.push('<h' + m[1].length + '>' + inline(m[2]) + '</h' + m[1].length + '>'); i++; continue; }
    if (/^```/.test(L)) {
      var code = []; i++;
      while (i < lines.length && !/^```/.test(lines[i])) { code.push(lines[i]); i++; }
      i++;
      out.push('<pre><code>' + esc(code.join('\n')) + '</code></pre>'); continue;
    }
    if (/^\s*[-*+]\s+/.test(L)) {
      var items = [];
      while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) { items.push('<li>' + inline(lines[i].replace(/^\s*[-*+]\s+/, '')) + '</li>'); i++; }
      out.push('<ul>' + items.join('') + '</ul>'); continue;
    }
    if (/^\s*\d+\.\s+/.test(L)) {
      var oi = [];
      while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) { oi.push('<li>' + inline(lines[i].replace(/^\s*\d+\.\s+/, '')) + '</li>'); i++; }
      out.push('<ol>' + oi.join('') + '</ol>'); continue;
    }
    if (/^\s*\|/.test(L) && i + 1 < lines.length && /^\s*\|?[\s:|-]+\|/.test(lines[i + 1])) {
      var head = L.split('|').slice(1, -1).map(function (c) { return c.trim(); });
      i += 2;
      var rows = [];
      while (i < lines.length && /^\s*\|/.test(lines[i])) { rows.push(lines[i].split('|').slice(1, -1).map(function (c) { return c.trim(); })); i++; }
      out.push('<table><thead><tr>' + head.map(function (h) { return '<th>' + inline(h) + '</th>'; }).join('') + '</tr></thead><tbody>' +
        rows.map(function (r) { return '<tr>' + r.map(function (c) { return '<td>' + inline(c) + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table>');
      continue;
    }
    if (/^>\s?/.test(L)) {
      var q = [];
      while (i < lines.length && /^>\s?/.test(lines[i])) { q.push(inline(lines[i].replace(/^>\s?/, ''))); i++; }
      out.push('<blockquote>' + q.join('<br>') + '</blockquote>'); continue;
    }
    if (/^(-{3,}|\*{3,})$/.test(L.trim())) { out.push('<hr>'); i++; continue; }
    var para = [];
    while (i < lines.length && !/^\s*$/.test(lines[i]) && !/^(#{1,6}\s|```|\s*[-*+]\s|\s*\d+\.\s|>|\s*\|)/.test(lines[i])) { para.push(inline(lines[i])); i++; }
    if (para.length) out.push('<p>' + para.join('<br>') + '</p>');
    else i++;
  }
  return out.join('\n');
}
function run() {
  var src = $('md').value;
  if (!src.trim()) throw new Error('اكتب نص Markdown');
  var html = mdToHtml(src);
  lastHtml = html;
  $('prev').innerHTML = '<h3>المعاينة</h3><div class="mn-md">' + html + '</div>' +
    '<h3 style="margin-top:16px">HTML الناتج</h3><pre class="mn-pre" id="htmlout" style="max-height:200px">' + esc(html) + '</pre>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (lastHtml) E.copy(lastHtml, $('copy')); };
run();
E.state('idle');
''',
 'test': {'fill': {'md': '# عنوان\n\n**عريض** و`كود`\n\n- أ\n- ب'}, 'click': 'run', 'expect': ['<h1>عنوان</h1>', '<strong>عريض</strong>', '<ul><li>أ</li>']},
})

# ---------------------------------------------------------------- URL builder
TOOLS.append({
 'slug': 'url-builder', 'cat': 'network',
 'name': 'بانّي الروابط (URL Builder)',
 'lead': 'ركّب رابط طويل بمعاملات مرتبة ومشفّرة صح، أو فكّك رابط موجود لجدول واضح.',
 'what': 'بياخد الأساس (scheme/host/path) ومعاملات الاستعلام (مفتاح=قيمة) ويطلع رابط صحيح مشفّر، وكمان بيفكّك أي رابط لاحظ مع عرض كل معامل مشفّر/مفكوك، وكشف الروابط اللي فيها معاملات مكرّرة أو مفتوحة (open redirect).',
 'when': 'لما تبني رابط تتبّع أو رابط API أو رابط بحث بمعاملات، أو تدقّق في رابط مشبوه قبل ما تفتحه.',
 'limits': 'مش بيتحقق إن الدومين شغال أو الموقع آمن. التشييك الأمني بيقتصر على فحص شكلي (معاملات مكرّرة، redirect في معامل، credentials في الرابط).',
 'privacy': PRIV_OFF,
 'keys': 'بناء رابط url query params فك رابط redirect',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="mode">الوضع</label>
  <select id="mode"><option value="build">بناء رابط</option><option value="parse">تحليل رابط</option></select>
  <div id="buildBox">
    <label class="fl" for="base" style="margin-top:10px">الأساس</label>
    <input type="text" class="f" id="base" value="https://example.com/search" style="direction:ltr;text-align:left">
    <label class="fl" for="params" style="margin-top:10px">المعاملات (سطر لكل واحدة: key=value)</label>
    <textarea class="f" id="params" style="min-height:90px;direction:ltr;text-align:left">q=network security
page=2
lang=ar</textarea>
  </div>
  <div id="parseBox" style="display:none">
    <label class="fl" for="url" style="margin-top:10px">الرابط</label>
    <input type="text" class="f" id="url" style="direction:ltr;text-align:left" value="https://example.com/path?a=1&a=2&next=https://evil.test">
  </div>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="copy" type="button">نسخ الناتج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';
function build() {
  var base = $('base').value.trim();
  if (!/^https?:\/\//i.test(base)) throw new Error('الأساس لازم يبدأ بـhttp:// أو https://');
  var lines = $('params').value.split('\n').map(function (s) { return s.trim(); }).filter(Boolean);
  var sp = new URLSearchParams();
  var pairs = [];
  lines.forEach(function (L) {
    var i = L.indexOf('=');
    if (i < 0) throw new Error('السطر مش بصيغة key=value: ' + L);
    var k = L.slice(0, i).trim(), v = L.slice(i + 1).trim();
    if (!k) throw new Error('مفتاح فاضي في سطر');
    sp.append(k, v); pairs.push([k, v]);
  });
  var u = base.split('?')[0];
  var qs = sp.toString();
  var full = qs ? u + '?' + qs : u;
  last = full;
  var rows = pairs.map(function (p) { return [p[0], p[1], encodeURIComponent(p[0]) + '=' + encodeURIComponent(p[1])]; });
  $('out').innerHTML = '<div class="mn-panel"><h3>الرابط</h3><pre class="mn-pre" id="res" style="word-break:break-all">' + E.esc(full) + '</pre>' +
    '<p class="mn-note">الطول: ' + full.length + ' حرف · عدد المعاملات: ' + pairs.length + '</p>' +
    (rows.length ? '<h3 style="margin-top:12px">المعاملات</h3>' + E.table(['المفتاح', 'القيمة', 'المشفّر'], rows) : '') + '</div>';
}
function parse() {
  var raw = $('url').value.trim();
  if (!raw) throw new Error('الصق رابط');
  if (!/^https?:\/\//i.test(raw)) raw = 'https://' + raw;
  var u;
  try { u = new URL(raw); } catch (e) { throw new Error('رابط غير صالح'); }
  var rows = [], counts = {}, notes = [];
  u.searchParams.forEach(function (v, k) {
    rows.push([k, v, v.length > 80 ? v.slice(0, 80) + '…' : v]);
    counts[k] = (counts[k] || 0) + 1;
  });
  Object.keys(counts).forEach(function (k) { if (counts[k] > 1) notes.push('المعامل "' + k + '" مكرّر ' + counts[k] + ' مرات — بعض السيرفرات بتاخد آخر قيمة وبعضها أول قيمة.'); });
  ['next', 'url', 'redirect', 'return', 'returnUrl', 'continue', 'dest', 'target', 'goto', 'redir'].forEach(function (k) {
    if (u.searchParams.has(k)) notes.push('المعامل "' + k + '" بيوجّه لرابط تاني — ممكن يكون open redirect لو الموقع مش بيفلتر.');
  });
  if (u.username || u.password) notes.push('الرابط فيه بيانات دخول (user:pass) — علامة خطر واضحة.');
  if (u.protocol === 'http:') notes.push('الرابط http مش https — البيانات ماشية غير مشفّرة.');
  last = u.toString();
  $('out').innerHTML = '<div class="mn-panel"><h3>تحليل الرابط</h3>' + E.kv([
    ['Scheme', u.protocol.replace(':', '')], ['Host', u.hostname], ['Port', u.port || '(افتراضي)'],
    ['Path', u.pathname], ['عدد المعاملات', String(rows.length)], ['Fragment', u.hash || '(لا يوجد)'],
    ['النطاق الأعلى', u.hostname.split('.').slice(-2).join('.')]
  ]) + (rows.length ? '<h3 style="margin-top:12px">المعاملات</h3>' + E.table(['المفتاح', 'القيمة', 'مختصر'], rows) : '<p class="mn-note">مفيش معاملات استعلام في الرابط.</p>') +
    (notes.length ? '<div class="mn-warn"><b>ملاحظات أمنية:</b><ul>' + notes.map(function (n) { return '<li>' + E.esc(n) + '</li>'; }).join('') + '</ul></div>' : '<p class="mn-ok">مفيش علامات شكلية مريبة في الرابط.</p>') + '</div>';
}
function run() { return $('mode').value === 'build' ? build() : parse(); }
$('mode').onchange = function () {
  var b = $('mode').value === 'build';
  $('buildBox').style.display = b ? '' : 'none';
  $('parseBox').style.display = b ? 'none' : '';
  $('out').innerHTML = '';
};
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'mode': 'build', 'base': 'https://example.com/search', 'params': 'q=network security\npage=2'}, 'click': 'run', 'expect': ['https://example.com/search?q=network+security&page=2', 'عدد المعاملات: 2']},
})

# ---------------------------------------------------------------- JSON to YAML
TOOLS.append({
 'slug': 'json-to-yaml', 'cat': 'text',
 'name': 'تحويل JSON ↔ YAML',
 'lead': 'حوّل بين JSON وYAML في الاتجاهين، مع تحقق من الصيغة قبل التحويل.',
 'what': 'بيحوّل JSON صحيح لـYAML منسّق، أو YAML لـJSON، وبيتحقق من الصيغة ويقول مكان الخطأ بالسطر لو الملف مكسور.',
 'when': 'لما تحتاج تحوّل إعدادات من JSON لـYAML (Docker/K8s/CI) أو العكس، أو تفهم ملف YAML بسرعة.',
 'limits': 'YAML المدعوم هو الجزء الشائع: خرائط، قوايم، نصوص، أرقام، بوليان، null، وcommented lines بتتجاهل. مش بيدعم anchors/aliases (& و*)، ولا tags مخصصة، ولا مستندات متعددة (---). لو الملف فيه حاجة من دي الأداة بتقول كده صراحةً بدل ما تطلع نتيجة غلط.',
 'privacy': PRIV_OFF,
 'keys': 'json yaml تحويل yml',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="mode">الاتجاه</label>
  <select id="mode"><option value="j2y">JSON ← YAML</option><option value="y2j">YAML ← JSON</option></select>
  <label class="fl" for="src" style="margin-top:10px">المدخل</label>
  <textarea class="f" id="src" style="min-height:170px;direction:ltr;text-align:left">{"name":"mr-network","version":2,"tools":[{"slug":"uuid","ok":true}],"limits":{"free":true,"api":null}}</textarea>
  <div class="btn-row"><button id="run" class="big">حوّل</button><button class="ghost" id="copy" type="button">نسخ</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';
function q(s) {
  if (/^[A-Za-z0-9_][A-Za-z0-9_\-\.\/ ]*$/.test(s) && !/^(true|false|null|yes|no|on|off|~)$/i.test(s) && !/^[\d.+-]/.test(s)) return s;
  return JSON.stringify(s);
}
function toYaml(v, ind) {
  ind = ind || 0;
  var pad = '  '.repeat(ind);
  if (v === null) return 'null';
  if (typeof v === 'boolean' || typeof v === 'number') return String(v);
  if (typeof v === 'string') return q(v);
  if (Array.isArray(v)) {
    if (!v.length) return '[]';
    return '\n' + v.map(function (x) {
      var y = toYaml(x, ind + 1);
      return pad + '- ' + (y.charAt(0) === '\n' ? y.slice(1) : y);
    }).join('\n');
  }
  var ks = Object.keys(v);
  if (!ks.length) return '{}';
  return '\n' + ks.map(function (k) {
    var y = toYaml(v[k], ind + 1);
    return pad + '  ' + q(k) + ':' + (y.charAt(0) === '\n' ? y : ' ' + y);
  }).join('\n');
}
function parseYaml(src) {
  var lines = src.replace(/\r/g, '').split('\n').filter(function (L) { return L.trim() && !/^\s*#/.test(L); });
  var i = 0;
  function indentOf(L) { return L.match(/^ */)[0].length; }
  function scalar(s) {
    s = s.trim();
    if (s === '' ) return null;
    if (/^"(.*)"$/.test(s)) return JSON.parse(s);
    if (/^'(.*)'$/.test(s)) return s.slice(1, -1).replace(/''/g, "'");
    if (/^(true|yes|on)$/i.test(s)) return true;
    if (/^(false|no|off)$/i.test(s)) return false;
    if (/^(null|~)$/i.test(s)) return null;
    if (/^[+-]?\d+$/.test(s)) return parseInt(s, 10);
    if (/^[+-]?(\d+\.\d*|\.\d+)([eE][+-]?\d+)?$/.test(s)) return parseFloat(s);
    if (/^[\[\{]/.test(s)) { try { return JSON.parse(s); } catch (e) { } }
    return s;
  }
  function block(ind) {
    if (i >= lines.length) return null;
    if (/^\s*- /.test(lines[i]) || lines[i].trim() === '-') {
      var arr = [];
      while (i < lines.length && indentOf(lines[i]) === ind && /^\s*-/.test(lines[i])) {
        var rest = lines[i].replace(/^\s*-\s?/, '');
        if (rest.trim() === '') { i++; arr.push(block(ind + 2)); }
        else if (/^[^:]+:\s*/.test(rest) && !/^["'].*["']\s*:/.test(rest) || /^["'][^"']+["']\s*:/.test(rest)) {
          // inline map start inside list item
          lines[i] = ' '.repeat(ind + 2) + rest;
          arr.push(block(ind + 2));
        } else { arr.push(scalar(rest)); i++; }
      }
      return arr;
    }
    var obj = {};
    while (i < lines.length && indentOf(lines[i]) === ind) {
      var m = lines[i].match(/^\s*("(?:[^"\\]|\\.)*"|'(?:[^']|'')*'|[^:]+):\s*(.*)$/);
      if (!m) throw new Error('سطر ' + (i + 1) + ': مش قادر أقرأه كـkey: value');
      var k = m[1].trim().replace(/^["']|["']$/g, '');
      var v = m[2];
      i++;
      if (v.trim() === '') {
        if (i < lines.length && indentOf(lines[i]) > ind) obj[k] = block(indentOf(lines[i]));
        else obj[k] = null;
      } else obj[k] = scalar(v);
    }
    return obj;
  }
  var out = block(lines.length ? indentOf(lines[0]) : 0);
  if (i < lines.length) throw new Error('سطر ' + (i + 1) + ': مسافة بادئة غير متوقعة');
  return out;
}
function run() {
  var src = $('src').value;
  if (!src.trim()) throw new Error('اكتب المحتوى');
  var res;
  if ($('mode').value === 'j2y') {
    var obj;
    try { obj = JSON.parse(src); } catch (e) { throw new Error('JSON غير صالح: ' + e.message); }
    res = toYaml(obj).replace(/^\n/, '');
    last = res;
    $('out').innerHTML = '<div class="mn-panel"><h3>YAML</h3><pre class="mn-pre" id="res" style="max-height:320px">' + E.esc(res) + '</pre><p class="mn-note">' + res.split('\n').length + ' سطر</p></div>';
  } else {
    if (/^\s*[&*][A-Za-z]/.test(src) || /\s[&*][A-Za-z]\w*/.test(src)) throw new Error('الملف فيه anchors/aliases ( & و * ) — مش مدعومة في الأداة دي');
    var o = parseYaml(src);
    res = JSON.stringify(o, null, 2);
    last = res;
    $('out').innerHTML = '<div class="mn-panel"><h3>JSON</h3><pre class="mn-pre" id="res" style="max-height:320px">' + E.esc(res) + '</pre><p class="mn-note">JSON صحيح · ' + res.split('\n').length + ' سطر</p></div>';
  }
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'mode': 'j2y', 'src': '{"name":"mr-network","version":2,"tools":[{"slug":"uuid"}],"free":true}'}, 'click': 'run', 'expect': ['name: mr-network', 'version: 2', 'slug: uuid']},
})

# ---------------------------------------------------------------- XML formatter
TOOLS.append({
 'slug': 'xml-formatter', 'cat': 'text',
 'name': 'منسّق XML',
 'lead': 'رتّب XML متلخبط في شكل مقروء، أو اضغطه في سطر واحد، مع كشف الأخطاء.',
 'what': 'بينسّق XML بمسافات بادئة واضحة، أو بيحوّله لسطر واحد مضغوط، وبيتحقق من توازن الوسوم ويقول مكان الخطأ لو الملف مكسور.',
 'when': 'لما تفتح ملف XML أو SOAP response أو config وبيطلع في سطر واحد مش مفهوم.',
 'limits': 'مش بيفهم DTD أو entities مخصصة، وبيمرّرها كنص. التحقق شكلي (توازن الوسوم) وليس مطابقة schema.',
 'privacy': PRIV_OFF,
 'keys': 'xml تنسيق soap config',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="mode">الوضع</label><select id="mode"><option value="pretty">تنسيق</option><option value="min">ضغط لسطر واحد</option></select></div>
    <div><label class="fl" for="ind">المسافة البادئة</label><select id="ind"><option value="2">مسافتين</option><option value="4">٤ مسافات</option><option value="tab">تاب</option></select></div>
  </div>
  <label class="fl" for="src" style="margin-top:10px">XML</label>
  <textarea class="f" id="src" style="min-height:150px;direction:ltr;text-align:left">&lt;config&gt;&lt;server host="10.0.0.1" port="443"/&gt;&lt;rules&gt;&lt;rule id="1"&gt;allow&lt;/rule&gt;&lt;/rules&gt;&lt;/config&gt;</textarea>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="copy" type="button">نسخ</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';
function tokens(s) {
  var out = [], re = /<!--[\s\S]*?-->|<\?[\s\S]*?\?>|<!\[CDATA\[[\s\S]*?\]\]>|<!DOCTYPE[^>]*>|<\/[^>]+>|<[^>]+\/>|<[^>]+>|[^<]+/g, m;
  while ((m = re.exec(s))) out.push(m[0]);
  return out;
}
function check(toks) {
  var st = [], err = null;
  toks.forEach(function (t) {
    if (/^<\?|^<!--|^<!\[CDATA\[|^<!DOCTYPE/.test(t)) return;
    if (/^<\//.test(t)) {
      var name = t.replace(/^<\//, '').replace(/>$/, '').trim();
      if (!st.length) { if (!err) err = 'قفل زايد </' + name + '> بدون فتح مطابق'; return; }
      var top = st.pop();
      if (top !== name && !err) err = 'قفل </' + name + '> بيقفل <' + top + '> — مش متطابق';
    } else if (/^</.test(t) && !/\/>$/.test(t)) {
      st.push(t.replace(/^</, '').split(/[\s>]/)[0]);
    }
  });
  if (!err && st.length) err = 'وسم <' + st[st.length - 1] + '> مفتوح ومش مقفول';
  return err;
}
function pretty(toks, unit) {
  var ind = 0, out = [], pad = function () { return unit.repeat(ind); };
  toks.forEach(function (t) {
    if (/^<\?|^<!DOCTYPE|^<!--/.test(t)) { out.push(pad() + t.trim()); return; }
    if (/^<!\[CDATA\[/.test(t)) { out.push(pad() + t.trim()); return; }
    if (/^<\//.test(t)) { ind = Math.max(0, ind - 1); out.push(pad() + t.trim()); return; }
    if (/^</.test(t) && /\/>$/.test(t)) { out.push(pad() + t.trim()); return; }
    if (/^</.test(t)) { out.push(pad() + t.trim()); ind++; return; }
    var txt = t.trim();
    if (txt) out.push(pad() + txt);
  });
  return out.join('\n');
}
function run() {
  var src = $('src').value;
  if (!src.trim()) throw new Error('الصق XML');
  var toks = tokens(src);
  if (!toks.length) throw new Error('مفيش محتوى XML واضح');
  var err = check(toks);
  var unit = $('ind').value === 'tab' ? '\t' : ' '.repeat(parseInt($('ind').value, 10));
  var res = $('mode').value === 'pretty' ? pretty(toks, unit) : toks.map(function (t) { return t.trim(); }).filter(Boolean).join('');
  last = res;
  var size = new TextEncoder().encode(src).length;
  $('out').innerHTML = '<div class="mn-panel"><h3>الناتج</h3>' +
    (err ? '<div class="mn-warn"><b>تحذير في البنية:</b> ' + E.esc(err) + '</div>' : '<p class="mn-ok">الوسوم متوازنة — البنية سليمة شكلًا.</p>') +
    '<pre class="mn-pre" id="res" style="max-height:340px">' + E.esc(res) + '</pre>' +
    E.kv([['عدد الوسوم', String(toks.length)], ['حجم المدخل', size + ' بايت'], ['حجم الناتج', new TextEncoder().encode(res).length + ' بايت'], ['عدد الأسطر', String(res.split('\n').length)]]) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'mode': 'pretty', 'src': '<config><server host="10.0.0.1" port="443"/><rules><rule id="1">allow</rule></rules></config>'}, 'click': 'run', 'expect': ['<config>', 'allow', 'متوازنة']},
})

# ---------------------------------------------------------------- Cookie builder
TOOLS.append({
 'slug': 'cookie-builder', 'cat': 'network',
 'name': 'بانّي وتفكيك الكوكيز',
 'lead': 'اكتب Set-Cookie صح (Secure, HttpOnly, SameSite) أو حلّل كوكي موجود واعرف مستوى أمانه.',
 'what': 'بيولّد سطر Set-Cookie بالخصائص الصحيحة (Path, Domain, Max-Age, Expires, Secure, HttpOnly, SameSite) وبيقيّم كوكي موجود: بيوريك الخصائص الغايبة والخطرة مع سبب كل واحدة.',
 'when': 'لما تجهّز هيدر كوكي لموقعك، أو تدقّق كوكي جلسة وتعرف لو ناقص Secure أو HttpOnly.',
 'limits': 'الأداة بتولّد وتحلّل النص فقط — مش بتشوف الكوكيز الفعلية في متصفحك ولا بتتأكد إن السيرفر بيطبّقها. التقييم إرشادي حسب أفضل الممارسات الحالية.',
 'privacy': PRIV_OFF,
 'keys': 'cookie set-cookie samesite httponly secure كوكيز',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="mode">الوضع</label>
  <select id="mode"><option value="build">بناء Set-Cookie</option><option value="parse">تحليل Set-Cookie</option></select>
  <div id="buildBox">
    <div class="mn-inline" style="margin-top:10px">
      <div><label class="fl" for="name">الاسم</label><input type="text" class="f" id="name" value="session" style="direction:ltr;text-align:left"></div>
      <div><label class="fl" for="val">القيمة</label><input type="text" class="f" id="val" value="abc123" style="direction:ltr;text-align:left"></div>
      <div><label class="fl" for="path">Path</label><input type="text" class="f" id="path" value="/" style="direction:ltr;text-align:left"></div>
      <div><label class="fl" for="maxage">Max-Age (ثواني)</label><input type="text" class="f" id="maxage" value="3600" inputmode="numeric" style="direction:ltr;text-align:left"></div>
      <div><label class="fl" for="ss">SameSite</label><select id="ss"><option>Strict</option><option selected>Lax</option><option>None</option></select></div>
    </div>
    <div class="mn-inline" style="margin-top:8px">
      <div><label class="fl"><input type="checkbox" id="secure" checked> Secure</label></div>
      <div><label class="fl"><input type="checkbox" id="http" checked> HttpOnly</label></div>
      <div><label class="fl"><input type="checkbox" id="partition"> Partitioned</label></div>
    </div>
  </div>
  <div id="parseBox" style="display:none">
    <label class="fl" for="raw" style="margin-top:10px">سطر Set-Cookie</label>
    <input type="text" class="f" id="raw" value="session=abc123; Path=/; Max-Age=3600; SameSite=None" style="direction:ltr;text-align:left">
  </div>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="copy" type="button">نسخ</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';
function build() {
  var n = $('name').value.trim(), v = $('val').value;
  if (!n) throw new Error('اكتب اسم الكوكي');
  if (/[=;,\s]/.test(n)) throw new Error('اسم الكوكي مش مسموح فيه = ; , أو مسافات');
  var parts = [n + '=' + v];
  if ($('path').value.trim()) parts.push('Path=' + $('path').value.trim());
  var ma = parseInt($('maxage').value, 10);
  var warns = [];
  if (!isNaN(ma)) {
    parts.push('Max-Age=' + ma);
    parts.push('Expires=' + new Date(Date.now() + ma * 1000).toUTCString());
  }
  var ss = $('ss').value;
  if ($('secure').checked) parts.push('Secure');
  if ($('http').checked) parts.push('HttpOnly');
  parts.push('SameSite=' + ss);
  if ($('partition').checked) parts.push('Partitioned');
  if (ss === 'None' && !$('secure').checked) warns.push('SameSite=None لازم Secure، وإلا المتصفح بيرفض الكوكي.');
  if (!$('secure').checked) warns.push('من غير Secure الكوكي بيتبعت على http ويقدر حد يسرقه على شبكة مفتوحة.');
  if (!$('http').checked) warns.push('من غير HttpOnly، أي XSS يقدر يقرأ الكوكي بجافاسكربت.');
  last = parts.join('; ');
  $('out').innerHTML = '<div class="mn-panel"><h3>Set-Cookie</h3><pre class="mn-pre" id="res" style="word-break:break-all">' + E.esc(last) + '</pre>' +
    (warns.length ? '<div class="mn-warn"><b>تحذيرات:</b><ul>' + warns.map(function (w) { return '<li>' + E.esc(w) + '</li>'; }).join('') + '</ul></div>' : '<p class="mn-ok">الإعدادات مطابقة لأفضل الممارسات الأساسية.</p>') + '</div>';
}
function parse() {
  var raw = $('raw').value.trim().replace(/^set-cookie:\s*/i, '');
  if (!raw) throw new Error('الصق سطر Set-Cookie');
  var segs = raw.split(';').map(function (s) { return s.trim(); }).filter(Boolean);
  var first = segs.shift() || '';
  var i = first.indexOf('=');
  if (i < 0) throw new Error('السطر مش بصيغة name=value');
  var name = first.slice(0, i), val = first.slice(i + 1);
  var attrs = {}, flags = [];
  segs.forEach(function (s) {
    var j = s.indexOf('=');
    if (j < 0) flags.push(s);
    else attrs[s.slice(0, j).trim().toLowerCase()] = s.slice(j + 1).trim();
  });
  var low = flags.map(function (f) { return f.toLowerCase(); });
  var has = function (n) { return low.indexOf(n) >= 0; };
  var ss = attrs['samesite'] || '(غير محدد)';
  var notes = [];
  if (!has('secure')) notes.push('مفيش Secure — الكوكي بيتبعت على http.');
  if (!has('httponly')) notes.push('مفيش HttpOnly — جافاسكربت تقدر تقرأه (خطر XSS).');
  if (!attrs['samesite']) notes.push('مفيش SameSite — المتصفح بيعامله كـLax في كروم لكن مش كل المتصفحات.');
  if (String(ss).toLowerCase() === 'none' && !has('secure')) notes.push('SameSite=None بدون Secure = المتصفح بيرفضه.');
  if (attrs['max-age'] === undefined && attrs['expires'] === undefined) notes.push('مفيش Max-Age ولا Expires — كوكي جلسة بيتشال بقفل المتصفح.');
  if (attrs['domain'] && String(attrs['domain']).replace(/^\./, '').split('.').length <= 2) notes.push('Domain واسع ("' + attrs['domain'] + '") — ممكن يتبعت لسبردومينات مش محتاجاها.');
  if (!attrs['path']) notes.push('مفيش Path — المتصفح بيستخدم مسار الصفحة الحالية كافتراضي.');
  var score = 4 - Math.min(4, notes.length);
  last = raw;
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(name) + '</h3>' +
    E.kv([['القيمة', val.length > 40 ? val.slice(0, 40) + '…' : val], ['Secure', has('secure') ? 'نعم' : 'لا'], ['HttpOnly', has('httponly') ? 'نعم' : 'لا'],
          ['SameSite', ss], ['Path', attrs['path'] || '(افتراضي)'], ['Domain', attrs['domain'] || '(الحالي)'],
          ['Max-Age', attrs['max-age'] || '(لا يوجد)'], ['Expires', attrs['expires'] || '(لا يوجد)'], ['تقييم شكلي', score + '/4']]) +
    (notes.length ? '<div class="mn-warn"><b>نواقص:</b><ul>' + notes.map(function (n) { return '<li>' + E.esc(n) + '</li>'; }).join('') + '</ul></div>' : '<p class="mn-ok">كل الخصائص الأساسية موجودة.</p>') + '</div>';
}
$('mode').onchange = function () {
  var b = $('mode').value === 'build';
  $('buildBox').style.display = b ? '' : 'none';
  $('parseBox').style.display = b ? 'none' : '';
  $('out').innerHTML = '';
};
$('run').onclick = E.wrap($('run'), function () { return $('mode').value === 'build' ? build() : parse(); });
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'mode': 'parse', 'raw': 'session=abc123; Path=/; Max-Age=3600; SameSite=None'}, 'click': 'run', 'expect': ['SameSite', 'Secure', 'نواقص']},
})

# ---------------------------------------------------------------- File to base64
TOOLS.append({
 'slug': 'file-to-base64', 'cat': 'crypto',
 'name': 'ملف ← Base64 (والعكس)',
 'lead': 'حوّل أي ملف لـBase64 أو Data URI، أو رجّع نص Base64 لملف تنزّله — كله في المتصفح.',
 'what': 'بيقرأ أي ملف تختاره ويطلع Base64 خام أو Data URI جاهز للـCSS/HTML، وبيعرض الحجم والنوع وchecksum SHA-256، وكمان بيحوّل Base64 راجع لملف قابل للتنزيل.',
 'when': 'لما تحتاج تحط أيقونة صغيرة inline في CSS، أو تبعت ملف كنص، أو تسترجع ملف من Base64 وصلّك في رسالة.',
 'limits': 'الملفات الكبيرة (فوق ~10 ميجا) ممكن تبطّئ المتصفح لأن التحويل كله في الذاكرة. مفيش رفع لأي سيرفر — الملف بيفضل على جهازك.',
 'privacy': PRIV_OFF,
 'keys': 'base64 تحويل ملف data uri صورة',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="mode">الوضع</label>
  <select id="mode"><option value="enc">ملف ← Base64</option><option value="dec">Base64 ← ملف</option></select>
  <div id="encBox">
    <label class="fl" for="file" style="margin-top:10px">الملف</label>
    <input type="file" id="file" class="f">
  </div>
  <div id="decBox" style="display:none">
    <label class="fl" for="b64" style="margin-top:10px">نص Base64 (أو Data URI)</label>
    <textarea class="f" id="b64" style="min-height:110px;direction:ltr;text-align:left"></textarea>
    <label class="fl" for="fname" style="margin-top:8px">اسم الملف الناتج</label>
    <input type="text" class="f" id="fname" value="restored.bin" style="direction:ltr;text-align:left">
  </div>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="copy" type="button">نسخ Base64</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';
function b64enc(bytes) {
  var s = '', chunk = 0x8000;
  for (var i = 0; i < bytes.length; i += chunk) s += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
  return btoa(s);
}
function sha256hex(bytes) {
  if (!(window.crypto && crypto.subtle)) return Promise.resolve('(غير متاح في هذا السياق)');
  return crypto.subtle.digest('SHA-256', bytes).then(function (h) {
    return Array.from(new Uint8Array(h)).map(function (b) { return ('0' + b.toString(16)).slice(-2); }).join('');
  });
}
function doEnc() {
  var f = $('file').files[0];
  if (!f) throw new Error('اختار ملف الأول');
  return f.arrayBuffer().then(function (buf) {
    var bytes = new Uint8Array(buf);
    var b64 = b64enc(bytes);
    var dataUri = 'data:' + (f.type || 'application/octet-stream') + ';base64,' + b64;
    last = b64;
    return sha256hex(bytes).then(function (h) {
      $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(f.name) + '</h3>' +
        E.kv([['الحجم', f.size + ' بايت (' + (f.size / 1024).toFixed(1) + ' ك.ب)'], ['النوع', f.type || '(غير معروف)'],
              ['طول Base64', b64.length + ' حرف'], ['زيادة الحجم', '+' + Math.round((b64.length / Math.max(1, f.size) - 1) * 100) + '%'],
              ['SHA-256', h]]) +
        '<h3 style="margin-top:12px">Base64</h3><pre class="mn-pre" id="res" style="max-height:180px">' + E.esc(b64.slice(0, 4000)) + (b64.length > 4000 ? '\n… (مختصر للعرض — زر النسخ بياخد الكل)' : '') + '</pre>' +
        '<h3 style="margin-top:12px">Data URI</h3><pre class="mn-pre" style="max-height:120px">' + E.esc(dataUri.slice(0, 200)) + '…</pre></div>';
    });
  });
}
function doDec() {
  var raw = $('b64').value.trim();
  if (!raw) throw new Error('الصق نص Base64');
  var mime = 'application/octet-stream';
  var mm = raw.match(/^data:([^;,]+)[^,]*,/);
  if (mm) { mime = mm[1]; raw = raw.slice(mm[0].length); }
  raw = raw.replace(/\s+/g, '');
  if (!/^[A-Za-z0-9+/=_-]+$/.test(raw)) throw new Error('فيه حروف مش من Base64 في النص');
  var norm = raw.replace(/-/g, '+').replace(/_/g, '/');
  while (norm.length % 4) norm += '=';
  var bin;
  try { bin = atob(norm); } catch (e) { throw new Error('Base64 غير صالح — الطول أو الحشو غلط'); }
  var bytes = new Uint8Array(bin.length);
  for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  var blob = new Blob([bytes], { type: mime });
  var url = URL.createObjectURL(blob);
  last = '';
  $('out').innerHTML = '<div class="mn-panel"><h3>الملف جاهز</h3>' +
    E.kv([['الحجم', bytes.length + ' بايت'], ['النوع', mime], ['اسم الملف', $('fname').value || 'restored.bin']]) +
    '<p><a class="btn big" href="' + url + '" download="' + E.esc($('fname').value || 'restored.bin') + '">تنزيل الملف</a></p>' +
    '<p class="mn-note">التنزيل بيحصل من ذاكرة المتصفح — مفيش أي رفع لأي سيرفر.</p></div>';
}
function run() { return $('mode').value === 'enc' ? doEnc() : doDec(); }
$('mode').onchange = function () {
  var e = $('mode').value === 'enc';
  $('encBox').style.display = e ? '' : 'none';
  $('decBox').style.display = e ? 'none' : '';
  $('out').innerHTML = '';
};
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'mode': 'dec', 'b64': 'aGVsbG8gbXItbmV0d29yaw==', 'fname': 'hello.txt'}, 'click': 'run', 'expect': ['الملف جاهز', '16 بايت', 'تنزيل الملف']},
})

# ---------------------------------------------------------------- CSV merge
TOOLS.append({
 'slug': 'csv-merge', 'cat': 'text',
 'name': 'دمج ملفات CSV',
 'lead': 'دمج ملفين CSV أو أكثر في ملف واحد، مع مطابقة الأعمدة بالاسم مش بالترتيب.',
 'what': 'بياخد ملفات CSV متعددة ويدمج صفوفها في جدول واحد، مطابقًا الأعمدة بأسمائها (مش بترتيبها)، وبيبلّغك بالأعمدة اللي ظهرت في ملف ومش في التاني وعدد الصفوف من كل ملف.',
 'when': 'لما تجمّع تقارير شهرية أو نتائج فحص من مصادر مختلفة في ملف واحد للتحليل.',
 'limits': 'بيفهم CSV بفاصلة أو فاصلة منقوطة أو تاب (بيكتشفها تلقائيًا) وبيدعم الحقول المحاطة بعلامات تنصيص. مش بيدعم ملفات Excel (xlsx) — حوّلها CSV الأول. الصفوف بتتدمج كما هي بدون إزالة تكرار.',
 'privacy': PRIV_OFF,
 'keys': 'csv دمج ملفات جداول merge',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="files">ملفات CSV (اختار أكتر من ملف)</label>
  <input type="file" id="files" class="f" multiple accept=".csv,.txt,text/csv">
  <div class="mn-inline" style="margin-top:10px">
    <div><label class="fl" for="mode">التعامل مع الأعمدة المختلفة</label><select id="mode"><option value="union">اتحاد (كل الأعمدة)</option><option value="common">الأعمدة المشتركة فقط</option></select></div>
  </div>
  <div class="btn-row"><button id="run" class="big">ادمج</button><button class="ghost" id="copy" type="button">نسخ الناتج</button><button class="ghost" id="dl" type="button">تنزيل CSV</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';
function detect(text) {
  var first = text.split('\n')[0] || '';
  var cands = [',', ';', '\t', '|'];
  var best = ',', bestN = 0;
  cands.forEach(function (c) { var n = first.split(c).length; if (n > bestN) { bestN = n; best = c; } });
  return best;
}
function parse(text, sep) {
  text = text.replace(/\r/g, '');
  var rows = [], row = [], cur = '', q = false;
  for (var i = 0; i < text.length; i++) {
    var c = text[i];
    if (q) {
      if (c === '"' && text[i + 1] === '"') { cur += '"'; i++; }
      else if (c === '"') q = false;
      else cur += c;
    } else {
      if (c === '"') q = true;
      else if (c === sep) { row.push(cur); cur = ''; }
      else if (c === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; }
      else cur += c;
    }
  }
  if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
  return rows.filter(function (r) { return r.some(function (c) { return String(c).trim() !== ''; }); });
}
function quote(v, sep) {
  var s = String(v == null ? '' : v);
  return /["\n\r]|^$/.test(s) || s.indexOf(sep) >= 0 ? '"' + s.replace(/"/g, '""') + '"' : s;
}
function run() {
  var files = Array.from($('files').files || []);
  if (!files.length) throw new Error('اختار ملف CSV واحد على الأقل');
  var mode = $('mode').value;
  return Promise.all(files.map(function (f) { return f.text().then(function (t) { return { name: f.name, text: t }; }); })).then(function (arr) {
    var parsed = arr.map(function (a) {
      var sep = detect(a.text);
      var rows = parse(a.text, sep);
      return { name: a.name, sep: sep, head: rows[0] || [], body: rows.slice(1) };
    }).filter(function (p) { return p.head.length; });
    if (!parsed.length) throw new Error('مفيش ملف فيه صف عناوين صالح');
    var allCols = [], seen = {};
    parsed.forEach(function (p) { p.head.forEach(function (h) { h = h.trim(); if (!seen[h]) { seen[h] = 1; allCols.push(h); } }); });
    var cols = allCols;
    if (mode === 'common') {
      cols = allCols.filter(function (h) { return parsed.every(function (p) { return p.head.map(function (x) { return x.trim(); }).indexOf(h) >= 0; }); });
      if (!cols.length) throw new Error('مفيش أعمدة مشتركة بين كل الملفات');
    }
    var sepOut = ',';
    var lines = [cols.map(function (c) { return quote(c, sepOut); }).join(sepOut)];
    var perFile = [];
    parsed.forEach(function (p) {
      var idx = {}; p.head.forEach(function (h, i) { idx[h.trim()] = i; });
      var n = 0;
      p.body.forEach(function (r) {
        if (!r.some(function (c) { return String(c).trim() !== ''; })) return;
        lines.push(cols.map(function (c) { return quote(idx[c] === undefined ? '' : r[idx[c]], sepOut); }).join(sepOut));
        n++;
      });
      perFile.push([p.name, String(n), p.head.map(function (h) { return h.trim(); }).join(', ')]);
    });
    last = lines.join('\n');
    var missing = parsed.map(function (p) {
      var have = p.head.map(function (h) { return h.trim(); });
      return p.name + ': ' + (allCols.filter(function (c) { return have.indexOf(c) < 0; }).join(', ') || 'مفيش');
    });
    $('out').innerHTML = '<div class="mn-panel"><h3>' + (lines.length - 1) + ' صف مدموج في ' + cols.length + ' عمود</h3>' +
      E.table(['الملف', 'عدد الصفوف', 'أعمدته'], perFile) +
      '<h3 style="margin-top:14px">أعمدة ناقصة في كل ملف</h3><ul class="mn-list">' + missing.map(function (m) { return '<li>' + E.esc(m) + '</li>'; }).join('') + '</ul>' +
      '<h3 style="margin-top:14px">أول 15 سطر من الناتج</h3><pre class="mn-pre" style="max-height:220px">' + E.esc(lines.slice(0, 15).join('\n')) + '</pre></div>';
  });
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
$('dl').onclick = function () {
  if (!last) { $('out').innerHTML = '<p class="mn-warn">ادمج الأول.</p>'; return; }
  var a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([last], { type: 'text/csv;charset=utf-8' }));
  a.download = 'merged.csv'; a.click();
};
E.state('idle');
''',
 'test': {'fill': {'mode': 'union'}, 'fileInput': 'files', 'fileExpr': "[new File(['name,role\\nAhmed,engineer'],'a.csv',{type:'text/csv'}), new File(['role,name\\nanalyst,Sara'],'b.csv',{type:'text/csv'})]", 'click': 'run', 'expect': ['2 صف مدموج', '2 عمود']},
})

# ---------------------------------------------------------------- Cron builder
TOOLS.append({
 'slug': 'cron-builder', 'cat': 'analysis',
 'name': 'بانّي وشارح Cron',
 'lead': 'اكتب تعبير cron وشوف معناه بالعربي، أو اختار الوقت والأداة تكتب التعبير.',
 'what': 'بيشرح أي تعبير cron (5 أو 6 حقول) بالعربي: كل دقيقة، كل ساعة، أي يوم… إلخ، ويطلع جدول بأقرب 8 مواعيد تشغيل فعلية، وكمان بيبني التعبير من اختيارات بسيطة.',
 'when': 'لما تجهّز cron job على سيرفر أو GitHub Actions وتحتاج تتأكد إن الجدول بيعمل اللي تتوقعه بالظبط.',
 'limits': 'التوقيت محسوب بتوقيت جهازك الحالي (مش UTC للسيرفر) — لازم تراعي فرق التوقيت بتاع السيرفر. مش بيدعم صيغ cron الخاصة زي @reboot أو @daily (بيقولك صراحةً لو كتبتها).',
 'privacy': PRIV_OFF,
 'keys': 'cron جدولة مهام scheduler crontab',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="mode">الوضع</label>
  <select id="mode"><option value="explain">شرح تعبير</option><option value="build">بناء تعبير</option></select>
  <div id="expBox">
    <label class="fl" for="expr" style="margin-top:10px">تعبير cron</label>
    <input type="text" class="f" id="expr" value="*/15 9-17 * * 1-5" style="direction:ltr;text-align:left">
  </div>
  <div id="bldBox" style="display:none">
    <div class="mn-inline" style="margin-top:10px">
      <div><label class="fl" for="min">الدقيقة</label><input type="text" class="f" id="min" value="0" style="direction:ltr;text-align:left"></div>
      <div><label class="fl" for="hour">الساعة</label><input type="text" class="f" id="hour" value="3" style="direction:ltr;text-align:left"></div>
      <div><label class="fl" for="dom">يوم الشهر</label><input type="text" class="f" id="dom" value="*" style="direction:ltr;text-align:left"></div>
      <div><label class="fl" for="mon">الشهر</label><input type="text" class="f" id="mon" value="*" style="direction:ltr;text-align:left"></div>
      <div><label class="fl" for="dow">يوم الأسبوع</label><input type="text" class="f" id="dow" value="*" style="direction:ltr;text-align:left"></div>
    </div>
  </div>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="copy" type="button">نسخ التعبير</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var DOW = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
var MON = ['', 'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];
function parseField(f, lo, hi, name) {
  var set = {};
  String(f).split(',').forEach(function (part) {
    part = part.trim();
    if (!part) throw new Error('حقل ' + name + ' فيه فاصلة زيادة');
    var step = 1, range = part;
    var sl = part.split('/');
    if (sl.length === 2) { range = sl[0]; step = parseInt(sl[1], 10); if (!(step > 0)) throw new Error('خطوة غير صالحة في ' + name); }
    var a, b;
    if (range === '*' || range === '?') { a = lo; b = hi; }
    else if (range.indexOf('-') > 0) { var p = range.split('-'); a = +p[0]; b = +p[1]; }
    else { a = +range; b = sl.length === 2 ? hi : +range; }
    if (!isFinite(a) || !isFinite(b) || a < lo || b > hi || a > b) throw new Error('قيمة خارج المدى في ' + name + ' (' + lo + '-' + hi + ')');
    for (var v = a; v <= b; v += step) set[v] = 1;
  });
  return set;
}
function describe(f, kind) {
  var names = { min: 'دقيقة', hour: 'ساعة', dom: 'يوم الشهر', mon: 'شهر', dow: 'يوم الأسبوع' };
  if (f === '*' || f === '?') return 'كل ' + names[kind];
  var m = f.match(/^\*\/(\d+)$/);
  if (m) return 'كل ' + m[1] + ' ' + names[kind];
  if (/^\d+-\d+$/.test(f)) return 'من ' + f.split('-')[0] + ' لـ' + f.split('-')[1] + ' (' + names[kind] + ')';
  if (f.indexOf(',') >= 0) return 'القيم ' + f + ' (' + names[kind] + ')';
  if (kind === 'dow') return DOW[(+f) % 7] || f;
  if (kind === 'mon') return MON[+f] || f;
  return f + ' (' + names[kind] + ')';
}
function explain() {
  var raw = $('expr').value.trim();
  if (!raw) throw new Error('اكتب تعبير cron');
  if (/^@/.test(raw)) throw new Error('الصيغ المختصرة زي @daily مش مدعومة — استخدم 5 حقول');
  var parts = raw.split(/\s+/);
  if (parts.length !== 5 && parts.length !== 6) throw new Error('cron لازم 5 حقول (دقيقة ساعة يوم شهر يوم-أسبوع) أو 6 بحقل الثواني');
  var off = parts.length === 6 ? 1 : 0;
  var sec = off ? parseField(parts[0], 0, 59, 'ثانية') : { 0: 1 };
  var mi = parseField(parts[off], 0, 59, 'دقيقة');
  var hr = parseField(parts[off + 1], 0, 23, 'ساعة');
  var dm = parseField(parts[off + 2], 1, 31, 'يوم الشهر');
  var mo = parseField(parts[off + 3], 1, 12, 'شهر');
  var dw = parseField(parts[off + 4], 0, 6, 'يوم الأسبوع');
  var rows = [['الثواني', parts[0] && off ? parts[0] : '(غير مستخدم)', off ? describe(parts[0], 'min') : '—'],
              ['الدقيقة', parts[off], describe(parts[off], 'min')], ['الساعة', parts[off + 1], describe(parts[off + 1], 'hour')],
              ['يوم الشهر', parts[off + 2], describe(parts[off + 2], 'dom')], ['الشهر', parts[off + 3], describe(parts[off + 3], 'mon')],
              ['يوم الأسبوع', parts[off + 4], describe(parts[off + 4], 'dow')]];
  var next = [], t = new Date();
  t.setSeconds(0, 0); t.setMinutes(t.getMinutes() + 1);
  var guard = 0;
  while (next.length < 8 && guard < 600000) {
    guard++;
    if (mo[t.getMonth() + 1] && dm[t.getDate()] && dw[t.getDay()] && hr[t.getHours()] && mi[t.getMinutes()] && sec[t.getSeconds()]) next.push(new Date(t.getTime()));
    t = new Date(t.getTime() + (off ? 1000 : 60000));
  }
  var rows2 = next.map(function (d) {
    return [d.toLocaleDateString('en-CA'), d.toLocaleTimeString('en-GB'), DOW[d.getDay()]];
  });
  $('out').innerHTML = '<div class="mn-panel"><h3>المعنى</h3>' + E.table(['الحقل', 'القيمة', 'المعنى'], rows) +
    '<p class="mn-note" style="margin-top:10px">الملخص: ' + E.esc(summary(rows)) + '</p>' +
    '<h3 style="margin-top:14px">أقرب 8 مواعيد (بتوقيت جهازك)</h3>' + (rows2.length ? E.table(['التاريخ', 'الوقت', 'اليوم'], rows2) : '<p class="mn-warn">مفيش مواعيد مطابقة في المدى القادم — التعبير ممكن يكون مستحيل (زي 31 فبراير).</p>') + '</div>';
}
function summary(rows) {
  return 'الدقيقة: ' + rows[1][2] + ' · الساعة: ' + rows[2][2] + ' · اليوم: ' + rows[3][2] + ' · الشهر: ' + rows[4][2] + ' · الأسبوع: ' + rows[5][2];
}
function build() {
  var e = [$('min').value.trim(), $('hour').value.trim(), $('dom').value.trim(), $('mon').value.trim(), $('dow').value.trim()].join(' ');
  $('expr').value = e;
  explain();
}
$('mode').onchange = function () {
  var x = $('mode').value === 'explain';
  $('expBox').style.display = x ? '' : 'none';
  $('bldBox').style.display = x ? 'none' : '';
  $('out').innerHTML = '';
};
$('run').onclick = E.wrap($('run'), function () { return $('mode').value === 'explain' ? explain() : build(); });
$('copy').onclick = function () { E.copy($('expr').value, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'mode': 'explain', 'expr': '*/15 9-17 * * 1-5'}, 'click': 'run', 'expect': ['كل 15 دقيقة', 'يوم الأسبوع', 'أقرب 8 مواعيد']},
})

# ---------------------------------------------------------------- Color contrast
TOOLS.append({
 'slug': 'color-contrast', 'cat': 'daily',
 'name': 'فحص تباين الألوان (WCAG)',
 'lead': 'اختبر نسبة تباين أي لونين واعرف لو بيعدّي معايير WCAG AA أو AAA للنص.',
 'what': 'بيحسب نسبة التباين بين لون النص ولون الخلفية حسب معادلة WCAG، وبيعرض النتيجة لكل مستوى (AA للنص العادي، AA للنص الكبير، AAA)، وكمان بيقترح أقرب درجة للون النص تعدّي AA لو اللون الحالي راسب.',
 'when': 'لما تصمّم صفحة أو بانر أو ألوان علامة وتحتاج تتأكد إن النص مقروء فعلًا لضعاف البصر.',
 'limits': 'الحساب على ألوان sRGB الصلبة فقط — التدرّجات والشفافية والصور كخلفية مش مدعومة. النتيجة إرشادية ولا تغني عن اختبار بصري حقيقي.',
 'privacy': PRIV_OFF,
 'keys': 'تباين ألوان وصول wcag accessibility contrast',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="fg">لون النص</label><input type="text" class="f" id="fg" value="#8a93a6" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="bg">لون الخلفية</label><input type="text" class="f" id="bg" value="#0b1020" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">احسب</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
function hex2rgb(h) {
  h = String(h).trim().replace(/^#/, '');
  if (/^[0-9a-f]{3}$/i.test(h)) h = h.split('').map(function (c) { return c + c; }).join('');
  if (!/^[0-9a-f]{6}$/i.test(h)) throw new Error('لون غير صالح: #' + h);
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
}
function lum(rgb) {
  var a = rgb.map(function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
  return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2];
}
function ratio(a, b) {
  var l1 = lum(a), l2 = lum(b);
  var hi = Math.max(l1, l2), lo = Math.min(l1, l2);
  return (hi + 0.05) / (lo + 0.05);
}
function toHex(rgb) { return '#' + rgb.map(function (v) { return ('0' + Math.max(0, Math.min(255, Math.round(v))).toString(16)).slice(-2); }).join(''); }
function run() {
  var fg = hex2rgb($('fg').value), bg = hex2rgb($('bg').value);
  var r = ratio(fg, bg);
  var rows = [
    ['نسبة التباين', r.toFixed(2) + ':1'],
    ['AA نص عادي (4.5:1)', r >= 4.5 ? 'ناجح ✓' : 'راسب ✗'],
    ['AA نص كبير (3:1)', r >= 3 ? 'ناجح ✓' : 'راسب ✗'],
    ['AAA نص عادي (7:1)', r >= 7 ? 'ناجح ✓' : 'راسب ✗'],
    ['AAA نص كبير (4.5:1)', r >= 4.5 ? 'ناجح ✓' : 'راسب ✗'],
    ['AA مكوّنات واجهة (3:1)', r >= 3 ? 'ناجح ✓' : 'راسب ✗']
  ];
  var suggest = '';
  if (r < 4.5) {
    var best = null;
    for (var t = 0; t <= 100; t++) {
      var k = t / 100;
      var cand = [fg[0] + (bg[0] - fg[0]) * k, fg[1] + (bg[1] - fg[1]) * k, fg[2] + (bg[2] - fg[2]) * k];
      var rr = ratio(cand, bg);
      if (rr >= 4.5) { best = { c: cand.map(Math.round), r: rr }; break; }
    }
    if (best) suggest = '<h3 style="margin-top:12px">أقرب درجة تعدّي AA</h3>' +
      '<p><code style="background:' + toHex(best.c) + ';color:#000;padding:4px 8px">' + toHex(best.c) + '</code> بنسبة ' + best.r.toFixed(2) + ':1</p>' +
      '<p style="background:' + toHex(bg) + ';color:' + toHex(best.c) + ';padding:14px;border-radius:8px;font-size:1.1rem">نموذج نص بالدرجة المقترحة على خلفيتك</p>';
  }
  $('out').innerHTML = '<div class="mn-panel"><h3>' + r.toFixed(2) + ':1</h3>' +
    '<div style="background:' + toHex(bg) + ';color:' + toHex(fg) + ';padding:18px;border-radius:10px;margin:12px 0;font-size:1.15rem">نموذج للمعاينة — النص ده بلونك على خلفيتك</div>' +
    E.table(['المعيار', 'النتيجة'], rows) + suggest + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'fg': '#8a93a6', 'bg': '#0b1020'}, 'click': 'run', 'expect': ['نسبة التباين', 'AA نص عادي', '6.13:1']},
})

# ---------------------------------------------------------------- SSH key inspector
TOOLS.append({
 'slug': 'ssh-key-inspector', 'cat': 'crypto',
 'name': 'فاحص مفاتيح SSH',
 'lead': 'الصق مفتاح SSH عام واعرف نوعه وطوله وبصمته (fingerprint) — من غير ما تدخل أي سيرفر.',
 'what': 'بيقرأ مفتاح SSH العام (id_rsa.pub / id_ed25519.pub)، ويطلّع النوع وطول المفتاح بالبت، والبصمة بصيغة SHA-256 (نفس صيغة ssh-keygen -lf) وصيغة MD5، والـcomment، وتحذير لو المفتاح ضعيف أو مش معروف.',
 'when': 'لما تضيف مفتاح على GitHub أو سيرفر وتحتاج تتأكد إنه صح، أو تراجع مفاتيح قديمة وتعرف أيها RSA-1024 ضعيف.',
 'limits': 'بيفحص المفاتيح العامة بس — لو لصقت مفتاح خاص (يبدأ بـ-----BEGIN) الأداة بتحذّرك تبطّل. البصمة محسوبة على blob المفتاح زي ssh-keygen بالظبط. مش بيتحقق إن المفتاح موجود عند حد.',
 'privacy': PRIV_OFF,
 'keys': 'ssh مفتاح بصمة fingerprint ed25519 rsa',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="key">المفتاح العام</label>
  <textarea class="f" id="key" style="min-height:100px;direction:ltr;text-align:left" placeholder="ssh-ed25519 AAAAC3Nza... user@host">ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl ahmed@mr-network</textarea>
  <div class="btn-row"><button id="run" class="big">افحص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
function b64d(s) {
  var b = atob(s), u = new Uint8Array(b.length);
  for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return u;
}
function hex(u) { return Array.from(u).map(function (b) { return ('0' + b.toString(16)).slice(-2); }).join(''); }
function md5hex(u) {
  function rl(n, c) { return (n << c) | (n >>> (32 - c)); }
  function ad(a, b) { var l = (a & 0xFFFF) + (b & 0xFFFF); return (((a >> 16) + (b >> 16) + (l >> 16)) << 16) | (l & 0xFFFF); }
  var s = [7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21];
  var K = [], i;
  for (i = 0; i < 64; i++) K[i] = Math.floor(Math.abs(Math.sin(i + 1)) * 4294967296) | 0;
  var ml = u.length * 8;
  var withPad = new Uint8Array((((u.length + 8) >> 6) + 1) * 64);
  withPad.set(u); withPad[u.length] = 0x80;
  var dv = new DataView(withPad.buffer);
  dv.setUint32(withPad.length - 8, ml >>> 0, true);
  dv.setUint32(withPad.length - 4, Math.floor(ml / 4294967296), true);
  var a0 = 0x67452301, b0 = 0xefcdab89, c0 = 0x98badcfe, d0 = 0x10325476;
  for (var off = 0; off < withPad.length; off += 64) {
    var M = [];
    for (i = 0; i < 16; i++) M[i] = dv.getUint32(off + i * 4, true);
    var A = a0, B = b0, C = c0, D = d0;
    for (i = 0; i < 64; i++) {
      var F, g;
      if (i < 16) { F = (B & C) | (~B & D); g = i; }
      else if (i < 32) { F = (D & B) | (~D & C); g = (5 * i + 1) % 16; }
      else if (i < 48) { F = B ^ C ^ D; g = (3 * i + 5) % 16; }
      else { F = C ^ (B | ~D); g = (7 * i) % 16; }
      var tmp = D; D = C; C = B;
      B = ad(B, rl(ad(ad(A, F), ad(K[i], M[g])), s[(i >> 4) * 4 + (i % 4)]));
      A = tmp;
    }
    a0 = ad(a0, A); b0 = ad(b0, B); c0 = ad(c0, C); d0 = ad(d0, D);
  }
  var out = new Uint8Array(16), odv = new DataView(out.buffer);
  odv.setUint32(0, a0, true); odv.setUint32(4, b0, true); odv.setUint32(8, c0, true); odv.setUint32(12, d0, true);
  return hex(out);
}
var TYPES = { 'ssh-rsa': 'RSA', 'ssh-ed25519': 'Ed25519', 'ecdsa-sha2-nistp256': 'ECDSA P-256', 'ecdsa-sha2-nistp384': 'ECDSA P-384', 'ecdsa-sha2-nistp521': 'ECDSA P-521', 'ssh-dss': 'DSA (قديم ومرفوض)' };
function run() {
  var raw = $('key').value.trim();
  if (!raw) throw new Error('الصق مفتاح عام');
  if (/BEGIN [A-Z ]*PRIVATE KEY/.test(raw)) throw new Error('ده مفتاح خاص! ممنوع لصق المفتاح الخاص في أي أداة — اقفل الرسالة وامسحه، واستخدم الملف .pub بس.');
  var line = raw.split('\n').map(function (l) { return l.trim(); }).filter(function (l) { return l && l.charAt(0) !== '#'; })[0] || '';
  var parts = line.split(/\s+/);
  if (parts.length < 2) throw new Error('السطر مش بصيغة "النوع المفتاح التعليق"');
  var type = parts[0], b64 = parts[1], comment = parts.slice(2).join(' ');
  if (!/^AAAA/.test(b64)) throw new Error('الجزء التاني مش Base64 لمفتاح OpenSSH (لازم يبدأ بـAAAA)');
  var blob;
  try { blob = b64d(b64); } catch (e) { throw new Error('Base64 غير صالح في المفتاح'); }
  var dv = new DataView(blob.buffer), p = 0;
  function str() { var n = dv.getUint32(p); p += 4; var s = new TextDecoder().decode(blob.subarray(p, p + n)); p += n; return s; }
  var innerType;
  try { innerType = str(); } catch (e) { throw new Error('بنية المفتاح مقطوعة'); }
  var bits = null;
  if (innerType === 'ssh-rsa') {
    p += 4; var eLen = dv.getUint32(p - 4); p += eLen;
    var mLen = dv.getUint32(p); p += 4; bits = (mLen - (blob[p] === 0 ? 1 : 0)) * 8;
  } else if (innerType === 'ssh-ed25519') { bits = 256; }
  else if (innerType.indexOf('ecdsa') === 0) { bits = parseInt(innerType.split('nistp')[1], 10); }
  var sha = crypto.subtle ? null : null;
  var notes = [];
  if (bits !== null && innerType === 'ssh-rsa' && bits < 2048) notes.push('طول RSA ' + bits + ' بت ضعيف — أقل من 2048 مرفوض في معظم الأنظمة الحديثة.');
  if (innerType === 'ssh-dss') notes.push('DSA مهجور ومرفوض في OpenSSH الحديث.');
  if (innerType === 'ssh-rsa') notes.push('النوع ssh-rsa معناه RSA بتوقيع SHA-1 — كتير من السيرفرات بترفضه؛ استخدم rsa-sha2-256/512 أو Ed25519.');
  if (!comment) notes.push('مفيش تعليق في المفتاح — التعليق بيسهّل تعرف المفتاح ده لمين.');
  if (type !== innerType) notes.push('النوع المكتوب (' + type + ') مش مطابق للنوع داخل المفتاح (' + innerType + ').');
  var md5 = md5hex(blob);
  var md5fmt = 'MD5:' + (md5.match(/.{2}/g).join(':'));
  var finalize = function (shaFmt) {
    $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(TYPES[innerType] || innerType) + (bits ? ' · ' + bits + ' بت' : '') + '</h3>' +
      E.kv([['النوع', innerType], ['الطول', bits ? bits + ' بت' : '(غير محدد)'], ['التعليق', comment || '(لا يوجد)'],
            ['بصمة SHA-256', shaFmt], ['بصمة MD5', md5fmt], ['حجم المفتاح', blob.length + ' بايت'],
            ['صيغة authorized_keys', innerType + ' ' + b64]]) +
      (notes.length ? '<div class="mn-warn"><b>ملاحظات:</b><ul>' + notes.map(function (n) { return '<li>' + E.esc(n) + '</li>'; }).join('') + '</ul></div>' : '<p class="mn-ok">المفتاح سليم وبالنوع الحديث.</p>') +
      '<p class="mn-note">البصمة SHA-256 دي نفس اللي بتطلعها <code>ssh-keygen -lf id.pub</code>.</p></div>';
  };
  if (window.crypto && crypto.subtle) {
    crypto.subtle.digest('SHA-256', blob).then(function (h) {
      var b = Array.from(new Uint8Array(h)).map(function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
      finalize('SHA256:' + btoa(String.fromCharCode.apply(null, new Uint8Array(h))).replace(/=+$/, ''));
    });
  } else finalize('(SHA-256 غير متاح في هذا السياق)');
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'key': 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl ahmed@mr-network'}, 'click': 'run', 'expect': ['Ed25519', '256 بت', 'SHA256:', 'MD5:']},
})

# ---------------------------------------------------------------- Image watermark
TOOLS.append({
 'slug': 'image-watermark', 'cat': 'daily',
 'name': 'علامة مائية على الصور',
 'lead': 'حط نص أو علامة على صورتك قبل ما تنشرها، وحدّد المكان والحجم والشفافية.',
 'what': 'بيضيف نص (مثلك اسمك أو حقوق النشر) على صورة تختارها مع تحديد الموضع (٩ مواضع)، حجم الخط، اللون، والشفافية، وبينزّل الصورة الناتجة PNG أو JPEG.',
 'when': 'لما تنشر صورة أو تصميم على السوشيال وتحب تحط اسمك أو حقوقك عليها قبل النشر.',
 'limits': 'علامة نصية فقط (مش صورة شعار) وبمقاس الصورة الأصلي. المعالجة كلها في المتصفح. الأداة مش بتحمي الصورة من إزالة العلامة — أي علامة على صورة ممكن تتشال بمعالجة.',
 'privacy': PRIV_OFF,
 'keys': 'علامة مائية watermark صورة حقوق',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">الصورة</label>
  <input type="file" id="file" class="f" accept="image/*">
  <div class="mn-inline" style="margin-top:10px">
    <div><label class="fl" for="txt">النص</label><input type="text" class="f" id="txt" value="© المهندس أحمد حمدي — Mr Network"></div>
    <div><label class="fl" for="pos">الموضع</label><select id="pos"><option value="br">أسفل يمين</option><option value="bl">أسفل شمال</option><option value="bc">أسفل وسط</option><option value="c">الوسط</option><option value="tl">أعلى شمال</option><option value="tr">أعلى يمين</option></select></div>
    <div><label class="fl" for="size">حجم الخط %</label><input type="text" class="f" id="size" value="5" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="alpha">الشفافية</label><input type="text" class="f" id="alpha" value="0.55" inputmode="decimal" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="color">اللون</label><input type="text" class="f" id="color" value="#ffffff" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">اعمل العلامة</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
function run() {
  var f = $('file').files[0];
  if (!f) throw new Error('اختار صورة الأول');
  if (!/^image\//.test(f.type)) throw new Error('الملف مش صورة');
  return new Promise(function (res, rej) {
    var img = new Image();
    img.onload = function () {
      try {
        var c = document.createElement('canvas');
        c.width = img.naturalWidth; c.height = img.naturalHeight;
        var g = c.getContext('2d');
        g.drawImage(img, 0, 0);
        var txt = $('txt').value.trim();
        if (!txt) throw new Error('اكتب نص العلامة');
        var fs = Math.max(10, Math.round(Math.min(c.width, c.height) * (parseFloat($('size').value) / 100)));
        g.font = '600 ' + fs + 'px "Tajawal", "Segoe UI", sans-serif';
        g.textBaseline = 'alphabetic';
        var tw = g.measureText(txt).width, pad = Math.round(fs * 0.7);
        var x, y;
        var pos = $('pos').value;
        x = pos === 'bl' || pos === 'tl' ? pad : pos === 'br' || pos === 'tr' ? c.width - tw - pad : (c.width - tw) / 2;
        y = pos === 'tl' ? pad + fs : pos === 'tr' ? pad + fs : pos === 'c' ? (c.height + fs) / 2 : c.height - pad;
        var a = Math.max(0, Math.min(1, parseFloat($('alpha').value) || 0.55));
        g.save();
        g.globalAlpha = Math.min(0.85, a * 0.6);
        g.fillStyle = 'rgba(0,0,0,1)';
        g.fillText(txt, x + Math.max(2, fs * 0.04), y + Math.max(2, fs * 0.04));
        g.restore();
        g.save();
        g.globalAlpha = a;
        g.fillStyle = $('color').value;
        g.fillText(txt, x, y);
        g.restore();
        var url = c.toDataURL('image/png');
        $('out').innerHTML = '<div class="mn-panel"><h3>النتيجة</h3>' +
          E.kv([['المقاس', c.width + ' × ' + c.height + ' بكسل'], ['حجم الخط', fs + 'px'], ['الموضع', pos], ['الشفافية', String(a)]]) +
          '<p><img alt="معاينة الصورة بعد العلامة المائية" style="max-width:100%;border-radius:10px" src="' + url + '"></p>' +
          '<p><a class="btn big" download="watermarked.png" href="' + url + '">تنزيل PNG</a></p>' +
          '<p class="mn-note">المعالجة تمت على جهازك — الصورة ماترفعتش لأي مكان.</p></div>';
        res();
      } catch (e) { rej(e); }
    };
    img.onerror = function () { rej(new Error('مش قادر أقرأ الصورة — جرّب صيغة تانية')); };
    img.src = URL.createObjectURL(f);
  });
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'txt': 'MR NETWORK', 'size': '8', 'alpha': '0.6'}, 'fileExpr': "new File([Uint8Array.from(atob('iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEUlEQVR4nGP4z8AARAxg8j8AG/ID/fPnS7EAAAAAElFTkSuQmCC'),function(c){return c.charCodeAt(0)})],'t.png',{type:'image/png'})", 'click': 'run', 'expect': ['النتيجة', 'تنزيل PNG', 'حجم الخط']},
})
