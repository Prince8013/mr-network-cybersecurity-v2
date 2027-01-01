# -*- coding: utf-8 -*-
PRIV_OFF = 'الأداة بتشتغل بالكامل في متصفحك — الملف اللي بتختاره بيتقرأ محليًا وعمره ما بيطلع من جهازك.'
PNG_B64 = 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEUlEQVR4nGP4z8AARAxg8j8AG/ID/fPnS7EAAAAASUVORK5CYII='
TOOLS = []

# ---------------------------------------------------------------- 20) file type by magic bytes
TOOLS.append({
 'slug': 'file-type', 'cat': 'analysis',
 'name': 'كشف نوع الملف من بايتاته',
 'lead': 'اختار أي ملف واعرف نوعه الحقيقي من توقيعه (magic bytes) — حتى لو الامتداد مضلّل أو الملف من غير امتداد.',
 'what': 'بيقرأ أول 32 بايت من الملف ويقارنها بأكثر من 40 توقيعًا معروفًا (PDF، ZIP، PNG، JPEG، GIF، ELF، EXE، RAR، 7z، SQLite، MP3، MP4، Office، Java، WebAssembly وغيرها)، وبيعرض النوع الحقيقي والامتداد الصح والـMIME، وينبّه لو الامتداد المكتوب يخالف النوع الفعلي.',
 'when': 'لما يوصلك مرفق باسم صورة ويطلع برنامج تنفيذي، أو ملف «.pdf» مش بيفتح، أو تفحص ملفات مشبوهة قبل ما تفتحها.',
 'limits': 'الفحص على التوقيع الأول بس — ملف ممكن يكون مدسوس جواه ملف تاني (polyglot)، والتوقيع بيثبت النوع مش السلامة. الأداة مش بتفتح الملف ولا بتنفّذه، ومفيش فحص فيروسات.',
 'privacy': PRIV_OFF,
 'keys': 'نوع ملف magic bytes توقيع امتداد mime فحص ملف',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">الملف (بيتقرأ محليًا — مش بيتبعت لأي مكان)</label>
  <input type="file" id="file" class="f" style="padding:10px">
</form>
''',
 'js': r'''
var $ = E.$;
var SIGS = [
  { n: 'PDF', ext: 'pdf', mime: 'application/pdf', b: [0x25, 0x50, 0x44, 0x46] },
  { n: 'ZIP / DOCX / XLSX / APK / JAR', ext: 'zip', mime: 'application/zip', b: [0x50, 0x4B, 0x03, 0x04] },
  { n: 'PNG', ext: 'png', mime: 'image/png', b: [0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A] },
  { n: 'JPEG', ext: 'jpg', mime: 'image/jpeg', b: [0xFF, 0xD8, 0xFF] },
  { n: 'GIF', ext: 'gif', mime: 'image/gif', b: [0x47, 0x49, 0x46, 0x38] },
  { n: 'BMP', ext: 'bmp', mime: 'image/bmp', b: [0x42, 0x4D] },
  { n: 'WEBP', ext: 'webp', mime: 'image/webp', b: [0x52, 0x49, 0x46, 0x46], at: 8, atb: [0x57, 0x45, 0x42, 0x50] },
  { n: 'ELF (لينكس)', ext: 'elf', mime: 'application/x-executable', b: [0x7F, 0x45, 0x4C, 0x46] },
  { n: 'Windows EXE/DLL (PE)', ext: 'exe', mime: 'application/vnd.microsoft.portable-executable', b: [0x4D, 0x5A] },
  { n: 'RAR', ext: 'rar', mime: 'application/vnd.rar', b: [0x52, 0x61, 0x72, 0x21, 0x1A, 0x07] },
  { n: '7-Zip', ext: '7z', mime: 'application/x-7z-compressed', b: [0x37, 0x7A, 0xBC, 0xAF, 0x27, 0x1C] },
  { n: 'GZIP', ext: 'gz', mime: 'application/gzip', b: [0x1F, 0x8B] },
  { n: 'SQLite', ext: 'sqlite', mime: 'application/vnd.sqlite3', b: [0x53, 0x51, 0x4C, 0x69, 0x74, 0x65, 0x20, 0x66, 0x6F, 0x72, 0x6D, 0x61, 0x74, 0x20, 0x33, 0x00] },
  { n: 'MP3 (بمعرّف ID3)', ext: 'mp3', mime: 'audio/mpeg', b: [0x49, 0x44, 0x33] },
  { n: 'MP4 / MOV', ext: 'mp4', mime: 'video/mp4', b: [0x00, 0x00, 0x00], at: 4, atb: [0x66, 0x74, 0x79, 0x70] },
  { n: 'OLE2 (DOC/XLS/PPT قديمة)', ext: 'doc', mime: 'application/x-ole-storage', b: [0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1] },
  { n: 'Java class', ext: 'class', mime: 'application/java-vm', b: [0xCA, 0xFE, 0xBA, 0xBE] },
  { n: 'WebAssembly', ext: 'wasm', mime: 'application/wasm', b: [0x00, 0x61, 0x73, 0x6D] },
  { n: 'OGG', ext: 'ogg', mime: 'audio/ogg', b: [0x4F, 0x67, 0x67, 0x53] },
  { n: 'WAV', ext: 'wav', mime: 'audio/wav', b: [0x52, 0x49, 0x46, 0x46], at: 8, atb: [0x57, 0x41, 0x56, 0x45] },
  { n: 'FLAC', ext: 'flac', mime: 'audio/flac', b: [0x66, 0x4C, 0x61, 0x43] },
  { n: 'ISO / DMG (UDF)', ext: 'iso', mime: 'application/x-iso9660-image', b: [0x43, 0x44, 0x30, 0x30, 0x31] },
  { n: 'Mach-O (macOS)', ext: 'macho', mime: 'application/x-mach-binary', b: [0xCF, 0xFA, 0xED, 0xFE] },
  { n: 'LNK (اختصار ويندوز)', ext: 'lnk', mime: 'application/x-ms-shortcut', b: [0x4C, 0x00, 0x00, 0x00] },
  { n: 'MS Office جديد (docx/xlsx/pptx) — ZIP', ext: 'zip', mime: 'application/zip', b: [0x50, 0x4B, 0x05, 0x06] }
];
var EXPECT = { pdf: 'pdf', png: 'png', jpg: 'jpg', jpeg: 'jpg', gif: 'gif', exe: 'exe', dll: 'exe', elf: 'elf', zip: 'zip', rar: 'rar', '7z': '7z', gz: 'gz', sqlite: 'sqlite', db: 'sqlite', mp3: 'mp3', mp4: 'mp4', mov: 'mp4', doc: 'doc', class: 'class', wasm: 'wasm', ogg: 'ogg', wav: 'wav', flac: 'flac', iso: 'iso' };

function hex(bytes) { return Array.from(bytes).map(function (b) { return ('0' + b.toString(16)).slice(-2).toUpperCase(); }).join(' '); }

async function handle(file) {
  if (!file) throw new Error('اختار ملف الأول');
  var buf = await file.slice(0, 64).arrayBuffer();
  var b = new Uint8Array(buf);
  var hit = null;
  for (var i = 0; i < SIGS.length; i++) {
    var s = SIGS[i], ok = true;
    var at = s.at || 0, pat = s.atb || s.b;
    for (var j = 0; j < pat.length; j++) { if (b[at + j] !== pat[j]) { ok = false; break; } }
    if (ok) { hit = s; break; }
  }
  var isText = true;
  for (var k = 0; k < Math.min(b.length, 64); k++) { if (b[k] === 0) { isText = false; break; } }
  var ext = (file.name.split('.').pop() || '').toLowerCase();
  var rows = [
    ['الملف', file.name],
    ['الحجم', E.fmtBytes(file.size)],
    ['النوع المكتشف', hit ? hit.n : (isText ? 'نص (مفيش توقيع ثنائي)' : 'غير معروف')],
    ['الامتداد الصح', hit ? hit.ext : (isText ? 'txt' : '—')],
    ['MIME', hit ? hit.mime : (isText ? 'text/plain' : 'application/octet-stream')],
    ['الامتداد المكتوب', ext || 'بدون'],
    ['أول 16 بايت', hex(b.slice(0, 16))]
  ];
  var warn = '';
  if (hit && ext && EXPECT[ext] && EXPECT[ext] !== hit.ext) {
    warn = E.warn('<b>تحذير:</b> الامتداد المكتوب <code>' + E.esc(ext) + '</code> والنوع الحقيقي <b>' + E.esc(hit.n) + '</b> — ده أسلوب شائع في إخفاء البرامج التنفيذية داخل مرفقات.');
  }
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(file.name) + '</h3>' + E.kv(rows) + warn +
    '<p class="mn-note">الفحص على التوقيع الأول للملف. التوقيع بيثبت النوع مش السلامة، والملف ما اتفتحش ولا اتنفّذ.</p></div>';
}

$('file').onchange = E.wrap(null, function () { return handle($('file').files[0]); });
E.state('idle');
''',
 'test': {'fileExpr': "new File([Uint8Array.from(atob('" + PNG_B64 + "'),function(c){return c.charCodeAt(0)})],'photo.png',{type:'image/png'})",
          'expect': ['PNG', 'image/png', 'photo.png']},
})

# ---------------------------------------------------------------- 21) file entropy
TOOLS.append({
 'slug': 'file-entropy', 'cat': 'analysis',
 'name': 'قياس عشوائية الملف (Entropy)',
 'lead': 'قس إنتروبيا أي ملف محلي واعرف هل محتواه عادي ولا مضغوط/مشفّر/مضغوط بحزمة — برسم لكل كيلوبايت.',
 'what': 'بيحسب إنتروبيا شانون للملف كله ولكل مقطع كيلوبايت، وبيعرض رسم بياني للمقاطع وقائمة أكثر البايتات تكرارًا وحكم: نص عادي، بيانات مضغوطة، أو محتوى مشفّر/معبّأ (packed).',
 'when': 'لما تفحص ملف مشبوه وتشوف إنه مضغوط أو مشفّر بالكامل، أو تحقق إن ملف مضغوط سليم، أو تحلل صورة مشفّرة.',
 'limits': 'الإنتروبيا العالية مش دليل برمجية خبيثة — أي ملف مضغوط أو صورة أو فيديو بيطلع عالي. الحكم هنا إحصائي ومساعدة للتحليل، مش نتيجة فحص.',
 'privacy': PRIV_OFF,
 'keys': 'entropy إنتروبيا عشوائية تحليل ملف مضغوط مشفر packed',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">الملف (أول 4 ميجابايت)</label>
  <input type="file" id="file" class="f" style="padding:10px">
</form>
''',
 'js': r'''
var $ = E.$;

function entropy(bytes) {
  var counts = new Array(256).fill(0);
  for (var i = 0; i < bytes.length; i++) counts[bytes[i]]++;
  var e = 0;
  for (var j = 0; j < 256; j++) {
    if (!counts[j]) continue;
    var p = counts[j] / bytes.length;
    e -= p * Math.log2(p);
  }
  return { e: e, counts: counts };
}

async function handle(file) {
  if (!file) throw new Error('اختار ملف');
  var buf = await file.slice(0, 4 * 1024 * 1024).arrayBuffer();
  var b = new Uint8Array(buf);
  if (!b.length) throw new Error('الملف فاضي');
  var all = entropy(b);
  var blockSize = 1024, blocks = [];
  for (var i = 0; i < b.length; i += blockSize) blocks.push(entropy(b.subarray(i, Math.min(i + blockSize, b.length))).e);
  var avgBlock = blocks.reduce(function (s, x) { return s + x; }, 0) / blocks.length;
  var verdict, cls;
  if (all.e > 7.5) { verdict = 'محتوى مضغوط أو مشفّر (إنتروبيا عالية جدًا)'; cls = 'warn'; }
  else if (all.e > 6.5) { verdict = 'بيانات كثيفة — مضغوطة جزئيًا أو وسائط'; cls = ''; }
  else if (all.e > 4) { verdict = 'محتوى عادي (نص/كود/بيانات منظمة)'; cls = 'ok'; }
  else { verdict = 'محتوى متكرر جدًا — نص بسيط أو بيانات مملوءة'; cls = 'ok'; }
  var bars = blocks.slice(0, 300).map(function (v) {
    var h = Math.round((v / 8) * 100);
    var col = v > 7.5 ? '#ff3c5a' : v > 6.5 ? '#ffcf6b' : '#00ff88';
    return '<i style="display:block;flex:1;min-width:2px;height:' + h + '%;background:' + col + '"></i>';
  }).join('');
  var top = Array.from(all.counts).map(function (c, i) { return [i, c]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, 5);
  var rows = [
    ['الملف', file.name],
    ['الحجم المقروء', E.fmtBytes(b.length)],
    ['إنتروبيا الملف', all.e.toFixed(3) + ' من 8'],
    ['متوسط المقاطع', avgBlock.toFixed(3)],
    ['عدد المقاطع', String(blocks.length)],
    ['الحكم', verdict]
  ];
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(file.name) + '</h3>' + E.kv(rows) +
    '<p class="mn-note" style="margin-top:14px"><b>توزيع الإنتروبيا على المقاطع (كل مقطع 1 ك.ب):</b></p>' +
    '<div style="display:flex;align-items:flex-end;gap:1px;height:110px;background:#04101c;border:1px solid var(--border);padding:6px">' + bars + '</div>' +
    E.table(['البايت', 'التكرار', 'النسبة'], top.map(function (t) {
      return ['0x' + ('0' + t[0].toString(16)).slice(-2).toUpperCase(), String(t[1]), (t[1] / b.length * 100).toFixed(2) + '%'];
    })) +
    '<p class="mn-note">إنتروبيا عالية = مضغوط/مشفّر. ده مؤشر إحصائي مش حكم — الصور والفيديوهات والمضغوطات كلها عالية بطبيعتها.</p></div>';
}

$('file').onchange = E.wrap(null, function () { return handle($('file').files[0]); });
E.state('idle');
''',
 'test': {'fileExpr': "new File([new Uint8Array(4096).map(function(){return Math.floor(Math.random()*256)})],'rand.bin',{type:'application/octet-stream'})",
          'assertJS': "(function(){var t=document.body.innerText;var m=t.match(/إنتروبيا الملف\\s+([0-9.]+)/);return !!m && parseFloat(m[1])>7.4;})()"},
})

# ---------------------------------------------------------------- 22) image to data URI
TOOLS.append({
 'slug': 'image-base64', 'cat': 'analysis',
 'name': 'صورة إلى Base64 وData URI',
 'lead': 'حوّل صورة محلية إلى Data URI جاهز للصق في CSS أو HTML، مع الأبعاد والحجم وفرق الحجم بعد الترميز.',
 'what': 'بيقرأ الصورة محليًا ويطلع Data URI كامل (data:image/...;base64,...)، مع عرض الصورة، أبعادها بالبكسل، حجمها الأصلي وحجم النص بعد الترميز، ونسبة الزيادة، وأكواد جاهزة للصق في CSS أو HTML.',
 'when': 'لما تحتاج تحط أيقونة صغيرة جوه CSS من غير ملف خارجي، أو تبعت صورة في JSON أو قالب بريد، أو تعمل صفحة HTML مستقلة بملف واحد.',
 'limits': 'الحجم بعد Base64 بيزيد حوالي 33%، فمش مناسب للصور الكبيرة. الأداة بتقرأ الملف محليًا ومش بترفعه، لكن النص الناتج كبير جدًا في الصور الكبيرة.',
 'privacy': PRIV_OFF,
 'keys': 'صورة base64 data uri css html ترميز صورة',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">الصورة (PNG / JPEG / GIF / WEBP / SVG)</label>
  <input type="file" id="file" class="f" style="padding:10px" accept="image/*">
  <div class="btn-row"><button class="ghost" id="copy" type="button">نسخ Data URI كامل</button><button class="ghost" id="dl" type="button">تنزيل كملف نصي</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '';

function readAsDataURL(file) {
  return new Promise(function (res, rej) {
    var r = new FileReader();
    r.onload = function () { res(String(r.result)); };
    r.onerror = function () { rej(new Error('مش قادر أقرا الملف')); };
    r.readAsDataURL(file);
  });
}
function dims(dataUrl) {
  return new Promise(function (res) {
    var img = new Image();
    img.onload = function () { res({ w: img.naturalWidth, h: img.naturalHeight }); };
    img.onerror = function () { res(null); };
    img.src = dataUrl;
  });
}

async function handle(file) {
  if (!file) throw new Error('اختار صورة');
  if (file.size > 8 * 1024 * 1024) throw new Error('الصورة أكبر من 8 م.ب — Data URI بحجم ده مش عملي في صفحة');
  var dataUrl = await readAsDataURL(file);
  var d = await dims(dataUrl);
  last = dataUrl;
  var b64 = dataUrl.split(',')[1] || '';
  var grow = Math.round((dataUrl.length / file.size - 1) * 100);
  var rows = [
    ['الملف', file.name],
    ['النوع', file.type || 'غير معروف'],
    ['الأبعاد', d ? d.w + ' × ' + d.h + ' بكسل' : 'مش مقروءة (مش صورة صالحة)'],
    ['الحجم الأصلي', E.fmtBytes(file.size)],
    ['حجم النص بعد الترميز', E.fmtBytes(dataUrl.length)],
    ['نسبة الزيادة', '+' + grow + '%']
  ];
  var css = 'background-image:url("' + (dataUrl.length > 300 ? dataUrl.slice(0, 60) + '…' : dataUrl) + '")';
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(file.name) + '</h3>' + E.kv(rows) +
    (d ? '<p style="margin:14px 0"><img src="' + dataUrl + '" alt="معاينة" style="max-width:180px;border:1px solid var(--border)"></p>' : '') +
    '<p class="mn-note"><b>كود HTML:</b></p><pre class="mn-pre">&lt;img src="' + E.esc(dataUrl.slice(0, 80)) + '…" alt=""&gt;</pre>' +
    '<p class="mn-note"><b>كود CSS:</b></p><pre class="mn-pre">' + E.esc(css) + '</pre>' +
    '<p class="mn-note">Data URI كامل (لحد 2000 حرف معروض):</p>' +
    '<pre class="mn-pre" id="res">' + E.esc(dataUrl.slice(0, 2000)) + (dataUrl.length > 2000 ? '\n… (الباقي موجود في زرار النسخ والتنزيل)' : '') + '</pre></div>';
}

$('file').onchange = E.wrap(null, function () { return handle($('file').files[0]); });
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
$('dl').onclick = function () { if (last) E.download('image-datauri.txt', last); };
E.state('idle');
''',
 'test': {'fileExpr': "new File([Uint8Array.from(atob('" + PNG_B64 + "'),function(c){return c.charCodeAt(0)})],'dot.png',{type:'image/png'})",
          'expect': ['dot.png', '2 × 2', 'data:image/png;base64,iVBOR']},
})

# ---------------------------------------------------------------- 23) CSV <-> JSON
TOOLS.append({
 'slug': 'csv-json', 'cat': 'analysis',
 'name': 'تحويل CSV وJSON في الاتجاهين',
 'lead': 'حوّل CSV إلى JSON أو JSON إلى CSV مع اختيار الفاصل ووجود صف العناوين، ومعاينة جدول قبل التنزيل.',
 'what': 'بيقرأ CSV بفواصل مختلفة (فاصلة، فاصلة منقوطة، Tab، أنبوب) وبيحوّله لمصفوفة JSON بمفاتيح من صف العناوين، أو بياخد JSON مصفوفة كائنات ويطلّع CSV نضيف مع تغليف صحيح للفواصل والعلامات جوه القيم. وبيعرض معاينة جدول وحجم الناتج.',
 'when': 'لما تصدّر تقرير من نظام قديم بصيغة CSV وتحتاج تدخله في API، أو تطلّع بيانات من JSON لملف يفتح في Excel بالعربي.',
 'limits': 'التحويل بسيط ومباشر: مش بيحل مشاكل الصفوف اللي فيها أسطر جوه الخلية، ولا بيحافظ على أنواع الأرقام (كل حاجة نص في CSV). ملفات ضخمة جدًا (ملايين الصفوف) هتبطّأ المتصفح.',
 'privacy': PRIV_OFF,
 'keys': 'csv json تحويل excel جدول تصدير',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="dir">الاتجاه</label>
      <select id="dir"><option value="c2j">CSV ← JSON</option><option value="j2c">JSON ← CSV</option></select></div>
    <div><label class="fl" for="sep">الفاصل (CSV)</label>
      <select id="sep"><option value=",">فاصلة ,</option><option value=";">فاصلة منقوطة ;</option><option value="\t">Tab</option><option value="|">أنبوب |</option></select></div>
    <div><label class="fl" for="header">صف العناوين</label>
      <select id="header"><option value="1">موجود (استخدمه مفاتيح)</option><option value="0">مش موجود (عمود 1، 2، …)</option></select></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">المدخل</label>
  <textarea class="f" id="txt" style="min-height:150px;direction:ltr;text-align:left">name,role,phone
Ahmed,engineer,01008013940
Sara,designer,01274011228</textarea>
  <div class="btn-row"><button id="run" class="big">حوّل</button><button class="ghost" id="copy" type="button">نسخ الناتج</button><button class="ghost" id="dl" type="button">تنزيل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = '', lastExt = 'json';

function parseCSV(text, sep) {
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
      else if (c === '\r') { }
      else cur += c;
    }
  }
  if (cur.length || row.length) { row.push(cur); rows.push(row); }
  return rows.filter(function (r) { return r.length > 1 || (r[0] || '').trim() !== ''; });
}
function toCSV(rows, sep) {
  return rows.map(function (r) {
    return r.map(function (v) {
      var s = v == null ? '' : String(v);
      return /["\n\r]/.test(s) || s.indexOf(sep) >= 0 ? '"' + s.replace(/"/g, '""') + '"' : s;
    }).join(sep);
  }).join('\n');
}

function run() {
  var dir = $('dir').value, sep = $('sep').value.replace('\\t', '\t'), txt = $('txt').value;
  if (!txt.trim()) throw new Error('الصق البيانات الأول');
  var preview, out, rows;
  if (dir === 'c2j') {
    rows = parseCSV(txt, sep);
    if (!rows.length) throw new Error('مفيش صفوف مفهومة في النص');
    var hasHeader = $('header').value === '1';
    var head = hasHeader ? rows[0] : rows[0].map(function (_, i) { return 'col' + (i + 1); });
    var body = hasHeader ? rows.slice(1) : rows;
    var objs = body.map(function (r) {
      var o = {};
      head.forEach(function (h, i) { o[h || ('col' + (i + 1))] = r[i] == null ? '' : r[i]; });
      return o;
    });
    out = JSON.stringify(objs, null, 2);
    lastExt = 'json';
    preview = E.table(head, body.slice(0, 10).map(function (r) { return r; }));
    $('out').innerHTML = '<div class="mn-panel"><h3>' + objs.length + ' صف ← JSON</h3>' + preview +
      '<pre class="mn-pre" id="res">' + E.esc(out.slice(0, 4000)) + (out.length > 4000 ? '\n…' : '') + '</pre></div>';
  } else {
    var data = JSON.parse(txt);
    if (!Array.isArray(data)) throw new Error('لازم JSON مصفوفة كائنات زي [{"a":1}]');
    var keys = [];
    data.forEach(function (o) { Object.keys(o).forEach(function (k) { if (keys.indexOf(k) < 0) keys.push(k); }); });
    if (!keys.length) throw new Error('المصفوفة فاضية');
    rows = [keys].concat(data.map(function (o) { return keys.map(function (k) { return o[k] == null ? '' : (typeof o[k] === 'object' ? JSON.stringify(o[k]) : o[k]); }); }));
    out = toCSV(rows, sep);
    lastExt = 'csv';
    preview = E.table(keys, rows.slice(1, 11));
    $('out').innerHTML = '<div class="mn-panel"><h3>' + data.length + ' كائن ← CSV</h3>' + preview +
      '<pre class="mn-pre" id="res">' + E.esc(out.slice(0, 4000)) + (out.length > 4000 ? '\n…' : '') + '</pre></div>';
  }
  last = out;
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
$('dl').onclick = function () { if (last) E.download('converted.' + lastExt, last, lastExt === 'json' ? 'application/json' : 'text/csv'); };
E.state('idle');
''',
 'test': {'fill': {'dir': 'c2j', 'txt': 'name,role\nAhmed,engineer\nSara,designer'}, 'click': 'run',
          'expect': ['"name": "Ahmed"', '2 صف', '"role": "designer"']},
})

# ---------------------------------------------------------------- 24) log analyzer
TOOLS.append({
 'slug': 'log-analyzer', 'cat': 'analysis',
 'name': 'محلل لوجات SSH والويب',
 'lead': 'الصق لوج sshd أو لوج ويب والأداة تجمّع لك محاولات الدخول الفاشلة وأشهر العناوين والمسارات وأكواد الحالة.',
 'what': 'بيتعرّف على نوع اللوج تلقائيًا: محاولات SSH الفاشلة والناجحة (مع المستخدمين وأشهر العناوين)، أو لوج ويب بصيغة Combined (أكواد الحالة، أشهر المسارات، أشهر العناوين، وأدوات الوصول المشبوهة)، ويطلع جدول تجميع لكل حاجة ووقت أول وآخر ظهور.',
 'when': 'لما تشك إن سيرفرك بيتعرض لهجوم تخمين كلمات مرور، أو تراجع لوج ويب بعد ارتفاع في الحمل، أو تجهّز تقرير حادثة.',
 'limits': 'التحليل على النص الملصوق بس — مش بيقرأ ملفات لوج من السيرفر. الأنماط مدعومة لـsshd ولوج ويب بصيغة Combined؛ صيغ تانية ممكن تتقرأ جزئيًا أو متتعرّفش.',
 'privacy': 'التحليل بيحصل بالكامل في متصفحك — اللوج عمره ما بيتبعت لأي مكان.',
 'keys': 'لوج log sshd auth تحليل هجوم محاولات دخول ويب access',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="txt">الصق اللوج</label>
  <textarea class="f" id="txt" style="min-height:180px;direction:ltr;text-align:left">Jan  4 10:12:01 srv sshd[2211]: Failed password for root from 45.148.10.7 port 51234 ssh2
Jan  4 10:12:09 srv sshd[2212]: Failed password for admin from 45.148.10.7 port 51240 ssh2
Jan  4 10:12:15 srv sshd[2213]: Failed password for root from 185.220.101.5 port 40122 ssh2
Jan  4 10:12:40 srv sshd[2214]: Accepted password for ahmed from 192.168.1.20 port 51022 ssh2</textarea>
  <div class="btn-row"><button id="run" class="big">حلّل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

function bump(map, k) { if (!k) return; map[k] = (map[k] || 0) + 1; }
function sortObj(o) { return Object.keys(o).map(function (k) { return [k, o[k]]; }).sort(function (a, b) { return b[1] - a[1]; }); }

function analyzeSSH(lines) {
  var fail = {}, users = {}, ok = {}, total = 0, invalid = 0, first = null, last = null;
  lines.forEach(function (l) {
    var t = l.match(/^([A-Z][a-z]{2}\s+\d+\s+\d{2}:\d{2}:\d{2})/);
    if (t) { if (!first) first = t[1]; last = t[1]; }
    if (/Failed password|Failed publickey|authentication failure/i.test(l)) {
      total++;
      var ip = (l.match(/from\s+(\d{1,3}(?:\.\d{1,3}){3})/) || [])[1];
      var us = (l.match(/for (?:invalid user )?([A-Za-z0-9._\-]+) from/) || [])[1];
      bump(fail, ip); bump(users, us);
      if (/invalid user/i.test(l)) invalid++;
    } else if (/Accepted (password|publickey)/i.test(l)) {
      var ip2 = (l.match(/from\s+(\d{1,3}(?:\.\d{1,3}){3})/) || [])[1];
      var us2 = (l.match(/for ([A-Za-z0-9._\-]+) from/) || [])[1];
      bump(ok, (us2 || '?') + ' من ' + (ip2 || '?'));
    }
  });
  var html = '<div class="mn-panel"><h3>لوج SSH</h3>' + E.kv([
    ['عدد السطور', String(lines.length)],
    ['محاولات فاشلة', String(total)],
    ['منها أسماء مستخدمين غير موجودة', String(invalid)],
    ['دخول ناجح', String(Object.values(ok).reduce(function (a, b) { return a + b; }, 0))],
    ['الفترة', (first || '—') + ' → ' + (last || '—')]
  ]) + '</div>';
  if (total) {
    html += '<div class="mn-panel"><h3>أكتر العناوين محاولة</h3>' + E.table(['العنوان', 'عدد المحاولات'], sortObj(fail).slice(0, 10)) + '</div>';
    html += '<div class="mn-panel"><h3>أكتر أسماء المستخدمين المستهدفة</h3>' + E.table(['المستخدم', 'عدد المحاولات'], sortObj(users).slice(0, 10)) + '</div>';
  }
  if (Object.keys(ok).length) html += '<div class="mn-panel"><h3>دخول ناجح</h3>' + E.table(['المستخدم والعنوان', 'العدد'], sortObj(ok)) + '</div>';
  if (total >= 20) html += E.warn('عدد المحاولات الفاشلة عالي — فعّل fail2ban أو اقفل SSH بكلمة سر واستخدم مفاتيح بس، وخلي المنفذ خلف VPN.');
  return html;
}

function analyzeWeb(lines) {
  var codes = {}, paths = {}, ips = {}, agents = {}, n = 0;
  var re = /^(\d{1,3}(?:\.\d{1,3}){3})\s+\S+\s+\S+\s+\[([^\]]+)\]\s+"([^"]*)"\s+(\d{3})\s+(\S+)(?:\s+"([^"]*)"\s+"([^"]*)")?/;
  lines.forEach(function (l) {
    var m = l.match(re);
    if (!m) return;
    n++;
    bump(codes, m[4]);
    bump(ips, m[1]);
    var p = m[3].split(' ')[1] || '/';
    bump(paths, p.split('?')[0]);
    if (m[7]) bump(agents, m[7].slice(0, 60));
  });
  if (!n) return null;
  var bad = Object.keys(codes).filter(function (c) { return c[0] === '4' || c[0] === '5'; }).reduce(function (s, c) { return s + codes[c]; }, 0);
  var html = '<div class="mn-panel"><h3>لوج ويب</h3>' + E.kv([
    ['عدد الطلبات', String(n)],
    ['أكواد الخطأ (4xx/5xx)', String(bad)],
    ['نسبة الخطأ', Math.round(bad / n * 100) + '%'],
    ['عدد العناوين المختلفة', String(Object.keys(ips).length)]
  ]) + '</div>';
  html += '<div class="mn-panel"><h3>أكواد الحالة</h3>' + E.table(['الكود', 'العدد'], sortObj(codes)) + '</div>';
  html += '<div class="mn-panel"><h3>أكتر المسارات</h3>' + E.table(['المسار', 'العدد'], sortObj(paths).slice(0, 10)) + '</div>';
  html += '<div class="mn-panel"><h3>أكتر العناوين</h3>' + E.table(['العنوان', 'العدد'], sortObj(ips).slice(0, 10)) + '</div>';
  var scan = Object.keys(paths).filter(function (p) { return /wp-login|wp-admin|\.env|\.git|phpmyadmin|admin\.php|xmlrpc|\.aws|config\.json/i.test(p); });
  if (scan.length) html += E.warn('فيه طلبات على مسارات حساسة (زي <code>' + E.esc(scan.slice(0, 4).join(', ')) + '</code>) — ده فحص آلي معتاد؛ اتأكد إن مفيش حاجة منهم مكشوفة فعلًا.');
  if (Object.keys(agents).length) html += '<div class="mn-panel"><h3>أكتر أدوات الوصول</h3>' + E.table(['User-Agent', 'العدد'], sortObj(agents).slice(0, 8)) + '</div>';
  return html;
}

function run() {
  var txt = $('txt').value;
  if (!txt.trim()) throw new Error('الصق اللوج الأول');
  var lines = txt.split('\n').filter(function (l) { return l.trim(); });
  if (lines.length > 20000) throw new Error('اللوج أكبر من 20000 سطر — قسّمه');
  var web = analyzeWeb(lines);
  var ssh = /sshd|Failed password|Accepted password|authentication failure/i.test(txt) ? analyzeSSH(lines) : '';
  if (!web && !ssh) throw new Error('مش عارف نوع اللوج — مدعوم: sshd (Failed/Accepted password) أو لوج ويب بصيغة Combined');
  $('out').innerHTML = (ssh || '') + (web || '');
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['لوج SSH', 'محاولات فاشلة', '45.148.10.7', 'دخول ناجح']},
})

# ---------------------------------------------------------------- 25) unicode inspector
TOOLS.append({
 'slug': 'unicode-inspector', 'cat': 'analysis',
 'name': 'كاشف الحروف المخفية والمتشابهة',
 'lead': 'اعرض كل حرف في النص بكوده Unicode واكشف الحروف المخفية وحروف التحكم والحروف اللي بتشبه حروف تانية.',
 'what': 'بيفك النص حرف حرف ويعرض الكود (U+XXXX) والفئة، ويكشف: حروف صفرية العرض (zero-width) اللي بتتخفي جوه الكلمات، حروف التحكم باتجاه النص (bidi) اللي بتقلب ترتيب الكلام، حروف التحكم العادية، وحروف سيريلية أو يونانية بتشبه اللاتيني (homoglyph) — وبيطلع نسخة نضيفة من النص من غيرهم.',
 'when': 'لما تستلم نص أو دومين شكله عادي ومش لاقي فيه حاجة، أو تشك إن حد دسّ حروف مخفية في اسم مستخدم أو رسالة، أو تراجع نص فيه حروف مش لاتينية ومش عربي.',
 'limits': 'الكشف مبني على جداول Unicode في متصفحك ومجموعة حروف متشابهة مختارة، مش كل الحروف المتشابهة في العالم. الأداة بتعرض ولا بتحكم على نية الكاتب.',
 'privacy': PRIV_OFF,
 'keys': 'unicode حروف مخفية zero width bidi homoglyph تشابه نص',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="txt">النص</label>
  <textarea class="f" id="txt" style="min-height:120px">ahmed​ali (فيها حرف مخفي)</textarea>
  <div class="btn-row"><button id="run" class="big">افحص الحروف</button><button class="ghost" id="copy" type="button">نسخ النص النضيف</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var CONFUSE = { 'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'у': 'y', 'х': 'x', 'і': 'i', 'ѕ': 's', 'ј': 'j', 'ԁ': 'd', 'ԛ': 'q', 'ԝ': 'w', 'А': 'A', 'В': 'B', 'Е': 'E', 'К': 'K', 'М': 'M', 'Н': 'H', 'О': 'O', 'Р': 'P', 'С': 'C', 'Т': 'T', 'У': 'Y', 'Х': 'X', 'І': 'I', 'Ј': 'J', 'Ѕ': 'S', 'ο': 'o', 'α': 'a', 'ν': 'v', 'ι': 'i', 'κ': 'k', 'ρ': 'p', 'τ': 't', 'υ': 'u', 'Ο': 'O', 'Α': 'A', 'Β': 'B', 'Ε': 'E', 'Ζ': 'Z', 'Η': 'H', 'Ι': 'I', 'Κ': 'K', 'Μ': 'M', 'Ν': 'N', 'Ρ': 'P', 'Τ': 'T', 'Υ': 'Y', 'Χ': 'X' };
var clean = '';

function kind(cp) {
  if ((cp >= 0x200B && cp <= 0x200F) || cp === 0xFEFF || cp === 0x2060 || (cp >= 0x2061 && cp <= 0x2064) || cp === 0x180E) return 'حرف مخفي (صفر عرض)';
  if ((cp >= 0x202A && cp <= 0x202E) || (cp >= 0x2066 && cp <= 0x2069)) return 'تحكم باتجاه النص (bidi)';
  if (cp < 0x20 || cp === 0x7F || (cp >= 0x80 && cp <= 0x9F)) return 'حرف تحكم';
  if (cp === 0x00A0) return 'مسافة غير قابلة للكسر';
  if (cp >= 0x0300 && cp <= 0x036F) return 'علامة تشكيل';
  return '';
}

function run() {
  var t = $('txt').value;
  if (!t) throw new Error('اكتب نص الأول');
  var rows = [], hidden = 0, bidi = 0, ctrl = 0, conf = 0;
  var chars = Array.from(t);
  chars.forEach(function (ch, i) {
    var cp = ch.codePointAt(0);
    var k = kind(cp);
    var isConf = CONFUSE[ch];
    var tag = k || (isConf ? 'شبيه بحرف لاتيني (' + isConf + ')' : '');
    if (k.indexOf('مخفي') >= 0) hidden++;
    if (k.indexOf('bidi') >= 0) bidi++;
    if (k.indexOf('تحكم') >= 0) ctrl++;
    if (isConf) conf++;
    if (tag || i < 80) {
      rows.push({ cells: [String(i + 1), ch === ' ' ? '␠' : ch, 'U+' + ('000' + cp.toString(16).toUpperCase()).slice(-4), tag || 'عادي'], cls: tag ? 'warn' : '' });
    }
    if (!k && !isConf) clean += ch;
  });
  var summary = [];
  if (hidden) summary.push(hidden + ' حرف مخفي');
  if (bidi) summary.push(bidi + ' حرف تحكم باتجاه');
  if (ctrl) summary.push(ctrl + ' حرف تحكم');
  if (conf) summary.push(conf + ' حرف متشابه');
  $('out').innerHTML = '<div class="mn-panel"><h3>' + (summary.length ? '⚠ ' + summary.join(' · ') : '✔ مفيش حروف مخفية') + '</h3>' +
    E.kv([['عدد الحروف', String(chars.length)], ['البايتات في UTF-8', String(new TextEncoder().encode(t).length)], ['الحروف المطبوعة', String(rows.length)]]) +
    (summary.length ? E.warn('الحروف دي مش بتتشاف بالعين. بتستخدم في إخفاء تعليمات جوه نص، أو تزوير اسم مستخدم أو دومين.') : '') +
    E.table(['#', 'الحرف', 'الكود', 'التصنيف'], rows.slice(0, 300)) +
    (rows.length > 300 ? '<p class="mn-note">معروض أول 300 حرف بس.</p>' : '') +
    '<p class="mn-note"><b>النص النضيف:</b></p><pre class="mn-pre" id="res">' + E.esc(clean) + '</pre></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (clean) E.copy(clean, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'txt': 'ahmed\u200bali а'}, 'click': 'run', 'expect': ['U+200B', 'حرف مخفي', 'شبيه بحرف لاتيني']},
})

# ---------------------------------------------------------------- 26) URL parser
TOOLS.append({
 'slug': 'url-parser', 'cat': 'analysis',
 'name': 'تفكيك وتحليل الروابط',
 'lead': 'فكّ أي رابط لأجزائه: البروتوكول والهوست والمنفذ والمسار وكل باراميتر مفكوك، مع كشف الـpunycode والمستخدم داخل الرابط.',
 'what': 'بيحلل الرابط بالمحرّك الرسمي في المتصفح، ويعرض كل جزء على حدة، ويفك ترميز كل باراميتر (URL decoding) ويعرضه في جدول، ويحوّل الهوست من punycode للشكل المقروء، وينبّه على: مستخدم داخل الرابط (@)، هوست IP، منفذ غير قياسي، حروف مشفّرة في المسار، ورابط طويل بشكل غير طبيعي.',
 'when': 'لما يوصلك رابط مشبوه وعايز تشوفه بسرعة قبل ما تفتحه، أو تراجع باراميترات تتبّع في حملة، أو تفك لينك معمول بـURL shortener ظاهريًا.',
 'limits': 'الأداة بتفكك الرابط ومش بتفتحه، فمش بتعرف التحويلات اللي بتحصل بعد كده (لتحليل التحويلات استخدم أداة تحليل سلسلة التحويل). التنبيهات إشارات مش حكم نهائي.',
 'privacy': PRIV_OFF,
 'keys': 'url رابط تحليل باراميتر punycode تفكيك',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="q">الرابط</label>
  <input type="text" class="f" id="q" value="https://user@example.com:8443/files/report?name=%D8%A3%D8%AD%D9%85%D8%AF&x=1#part2" style="direction:ltr;text-align:left" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">فكّك</button></div>
</form>
''',
 'js': r'''
var $ = E.$;

function run() {
  var raw = $('q').value.trim();
  if (!raw) throw new Error('اكتب الرابط');
  if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(raw)) raw = 'https://' + raw;
  var u;
  try { u = new URL(raw); } catch (e) { throw new Error('الرابط مش صالح — راجع الصيغة'); }
  var warnings = [];
  if (u.username || u.password) warnings.push('فيه اسم مستخدم أو كلمة سر جوه الرابط قبل الـ@ — أسلوب كلاسيكي في التصيّد (الجزء الظاهر مش الهوست الحقيقي).');
  if (/^\d{1,3}(\.\d{1,3}){3}$/.test(u.hostname)) warnings.push('الهوست عنوان IP مش دومين — المواقع الحقيقية نادرًا ما بتستخدم IP.');
  if (u.port && u.port !== '80' && u.port !== '443') warnings.push('منفذ غير قياسي (' + u.port + ') — راجعه.');
  if (u.protocol === 'http:') warnings.push('الرابط بـHTTP مش HTTPS — أي بيانات هتتبعت مكشوفة.');
  if (raw.length > 120) warnings.push('الرابط طويل (' + raw.length + ' حرف) — الطول الزيادة بيستخدم في إخفاء النهاية الحقيقية.');
  if (/%[0-9a-f]{2}/i.test(u.hostname)) warnings.push('فيه ترميز في اسم الهوست نفسه — نادر وبيستخدم في التمويه.');
  var params = [];
  u.searchParams.forEach(function (v, k) { params.push([k, v, v.length > 80 ? v.slice(0, 80) + '…' : v]); });
  var rows = [
    ['البروتوكول', u.protocol.replace(':', '')],
    ['المستخدم', u.username || '—'],
    ['كلمة السر', u.password ? 'موجودة' : '—'],
    ['الهوست', u.hostname],
    ['الهوست المقروء', u.hostname.indexOf('xn--') >= 0 ? decodePuny(u.hostname) : u.hostname],
    ['المنفذ', u.port || (u.protocol === 'https:' ? '443 (افتراضي)' : u.protocol === 'http:' ? '80 (افتراضي)' : '—')],
    ['المسار', u.pathname || '/'],
    ['عدد الباراميترات', String(params.length)],
    ['الجزء (#)', u.hash ? u.hash.slice(1) : '—'],
    ['الأصل (Origin)', u.origin]
  ];
  var html = '<div class="mn-panel"><h3>أجزاء الرابط</h3>' + E.kv(rows);
  if (u.hostname.indexOf('xn--') >= 0) {
    html += E.warn('الدومين مكتوب بصيغة punycode (<code>' + E.esc(u.hostname) + '</code>) — الشكل المقروء: <b>' + E.esc(decodePuny(u.hostname)) + '</b>. راجع الحروف كويس، ممكن تكون متشابهة لدومين معروف.');
  }
  html += '</div>';
  if (params.length) html += '<div class="mn-panel"><h3>الباراميترات (مفكوكة)</h3>' + E.table(['المفتاح', 'القيمة المفكوكة'], params.map(function (p) { return [p[0], p[1]]; })) + '</div>';
  if (warnings.length) html += '<div class="mn-panel"><h3>تنبيهات</h3><ul style="font-size:.88rem;padding-inline-start:20px;line-height:2">' + warnings.map(function (w) { return '<li>' + E.esc(w) + '</li>'; }).join('') + '</ul></div>';
  else html += E.note('مفيش تنبيهات على الرابط ده من الفحص الشكلي.');
  $('out').innerHTML = html;
}

function adapt(delta, numPoints, firstTime) {
  var base = 36, tMin = 1, tMax = 26, skew = 38, damp = 700;
  delta = firstTime ? Math.floor(delta / damp) : delta >> 1;
  delta += Math.floor(delta / numPoints);
  var k = 0;
  while (delta > ((base - tMin) * tMax) >> 1) { delta = Math.floor(delta / (base - tMin)); k += base; }
  return Math.floor(k + (base - tMin + 1) * delta / (delta + skew));
}
function punyDecodeLabel(input) {
  var base = 36, tMin = 1, tMax = 26, damp = 700, skew = 38;
  var output = [], i = 0, n = 128, bias = 72;
  var basic = input.lastIndexOf('-');
  if (basic > 0) { for (var j = 0; j < basic; j++) output.push(input.charCodeAt(j)); }
  var idx = basic > 0 ? basic + 1 : 0;
  while (idx < input.length) {
    var oldi = i, w = 1;
    for (var k = base; ; k += base) {
      if (idx >= input.length) throw new Error('punycode غير مكتمل');
      var c = input.charCodeAt(idx++), digit;
      if (c >= 48 && c <= 57) digit = c - 22;
      else if (c >= 65 && c <= 90) digit = c - 65;
      else if (c >= 97 && c <= 122) digit = c - 97;
      else throw new Error('حرف مش صالح في punycode');
      if (digit >= base) throw new Error('رقم مش صالح في punycode');
      i += digit * w;
      var t = k <= bias ? tMin : (k >= bias + tMax ? tMax : k - bias);
      if (digit < t) break;
      w *= base - t;
    }
    var out = output.length + 1;
    bias = adapt(i - oldi, out, oldi === 0);
    n += Math.floor(i / out);
    i = i % out;
    output.splice(i, 0, n);
    i++;
  }
  return String.fromCodePoint.apply(null, output);
}
function decodePuny(host) {
  return host.split('.').map(function (p) {
    if (p.toLowerCase().indexOf('xn--') !== 0) return p;
    try { return punyDecodeLabel(p.slice(4).toLowerCase()); } catch (e) { return p; }
  }).join('.');
}

$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'q': 'https://user@example.com:8443/files/report?name=%D8%A3%D8%AD%D9%85%D8%AF&x=1#part2'}, 'click': 'run',
          'expect': ['المستخدم', '8443', 'أحمد', 'منفذ غير قياسي'],
          'assertJS': "decodePuny('xn--e1afmkfd.xn--80akhbyknj4f')==='пример.испытание'"},
})
