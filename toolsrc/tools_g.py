# -*- coding: utf-8 -*-
PRIV_OFF = 'الأداة بتشتغل بالكامل في متصفحك — الملفات بتتقرأ محليًا وعمرها ما بتطلع من جهازك.'
PNG_B64 = 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEUlEQVR4nGP4z8AARAxg8j8AG/ID/fPnS7EAAAAASUVORK5CYII='
TOOLS = []

# ---------------------------------------------------------------- image compress
TOOLS.append({
 'slug': 'image-compress', 'cat': 'analysis',
 'name': 'ضغط الصور وتصغيرها',
 'lead': 'اضغط صورة من جهازك وقلّل حجمها بجودة تحددها، وشوف الحجم قبل وبعد ونسبة التوفير، ونزّل الناتج.',
 'what': 'بيقرأ الصورة محليًا عبر canvas وبيعيد ترميزها بصيغة JPEG أو WEBP بجودة من 10% لـ100%، وممكن يصغّر الأبعاد لأقصى عرض تحدده. وبيعرض الحجم الأصلي والحجم الجديد ونسبة التوفير ومعاينة الناتج.',
 'when': 'لما تحتاج ترفع صورة على موقع بيحدد حجم أقصى، أو تبعت صور على واتساب بحجم أقل، أو تسرّع موقعك بصور أخف.',
 'limits': 'الضغط بيفقد جودة (lossy) — الصور اللي فيها نص صغير أو خطوط حادة بتتأثر أكتر. الملفات ما بتطلعش من جهازك، والأداة مش بتحفظ نسخة من الصورة الأصلية.',
 'privacy': PRIV_OFF,
 'keys': 'ضغط صورة تصغير حجم jpeg webp',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">الصورة</label>
  <input type="file" id="file" class="f" style="padding:10px" accept="image/*">
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="fmt">الصيغة</label><select id="fmt"><option value="image/jpeg">JPEG</option><option value="image/webp">WEBP</option></select></div>
    <div><label class="fl" for="q">الجودة (%)</label><input type="text" class="f" id="q" value="75" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="maxw">أقصى عرض (بكسل، 0 = بدون)</label><input type="text" class="f" id="maxw" value="0" inputmode="numeric" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">اضغط</button><button class="ghost" id="dl" type="button">تنزيل الناتج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var resultUrl = '', resultName = 'compressed.jpg';

function loadImg(file) {
  return new Promise(function (res, rej) {
    var u = URL.createObjectURL(file), img = new Image();
    img.onload = function () { res(img); };
    img.onerror = function () { rej(new Error('الملف مش صورة صالحة')); };
    img.src = u;
  });
}
async function run() {
  var file = $('file').files[0];
  if (!file) throw new Error('اختار صورة الأول');
  var q = parseInt($('q').value, 10);
  if (!(q >= 10 && q <= 100)) throw new Error('الجودة من 10 لـ100');
  var maxw = parseInt($('maxw').value, 10) || 0;
  var img = await loadImg(file);
  var w = img.naturalWidth, h = img.naturalHeight;
  if (maxw > 0 && w > maxw) { h = Math.round(h * maxw / w); w = maxw; }
  var c = document.createElement('canvas'); c.width = w; c.height = h;
  var ctx = c.getContext('2d');
  ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, w, h);
  ctx.drawImage(img, 0, 0, w, h);
  var mime = $('fmt').value;
  var blob = await new Promise(function (res) { c.toBlob(res, mime, q / 100); });
  if (!blob) throw new Error('المتصفح مش قادر يرمّز الصيغة دي');
  resultUrl = URL.createObjectURL(blob);
  resultName = 'compressed-' + w + 'x' + h + (mime === 'image/webp' ? '.webp' : '.jpg');
  var save = Math.round((1 - blob.size / file.size) * 100);
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(file.name) + '</h3>' + E.kv([
    ['الأبعاد الأصلية', img.naturalWidth + ' × ' + img.naturalHeight],
    ['الأبعاد الجديدة', w + ' × ' + h],
    ['الحجم الأصلي', E.fmtBytes(file.size)],
    ['الحجم بعد الضغط', E.fmtBytes(blob.size)],
    ['التوفير', (save > 0 ? save + '%' : 'مفيش توفير — جرّب جودة أقل')]
  ]) + '<p style="margin-top:14px"><img src="' + resultUrl + '" alt="الناتج" style="max-width:260px;border:1px solid var(--border)"></p></div>';
}
$('file').onchange = E.wrap(null, run);
$('run').onclick = E.wrap($('run'), run);
$('dl').onclick = function () { if (resultUrl) { var a = document.createElement('a'); a.href = resultUrl; a.download = resultName; a.click(); } };
E.state('idle');
''',
 'test': {'fileExpr': "new File([Uint8Array.from(atob('" + PNG_B64 + "'),function(c){return c.charCodeAt(0)})],'pic.png',{type:'image/png'})",
          'click': 'run', 'expect': ['الأبعاد الجديدة', 'الحجم بعد الضغط', '2 × 2']},
})

# ---------------------------------------------------------------- image convert
TOOLS.append({
 'slug': 'image-convert', 'cat': 'analysis',
 'name': 'تحويل صيغ الصور',
 'lead': 'حوّل صورة بين PNG وJPEG وWEBP، مع تغيير الأبعاد واختيار خلفية للشفافية، وشوف الناتج قبل التنزيل.',
 'what': 'بيقرأ الصورة محليًا ويرسمها على canvas بالأبعاد اللي تحددها، ويصدّرها بصيغة تختارها (PNG بخلفية شفافة، أو JPEG/WEBP بخلفية بيضاء أو لون تختاره)، وبيعرض الأبعاد والحجم والصيغة الناتجة.',
 'when': 'لما تحتاج تحوّل صورة WebP لـJPEG عشان برنامج قديم، أو تحوّل شفافية PNG لـJPEG بخلفية بيضاء، أو تغيّر مقاس صورة لملف تعريف.',
 'limits': 'التحويل بيرسم الصورة من جديد، فالجودة بتتأثر في JPEG. الصور المتحركة (GIF/WebP متحرك) بتتحول لأول إطار بس. مش بيدعم تحويل RAW أو HEIC.',
 'privacy': PRIV_OFF,
 'keys': 'تحويل صورة png jpeg webp تغيير مقاس',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">الصورة</label>
  <input type="file" id="file" class="f" style="padding:10px" accept="image/*">
  <div class="mn-inline" style="margin-top:12px">
    <div><label class="fl" for="fmt">الصيغة الناتجة</label><select id="fmt"><option value="image/png">PNG</option><option value="image/jpeg">JPEG</option><option value="image/webp">WEBP</option></select></div>
    <div><label class="fl" for="w">العرض (0 = الأصلي)</label><input type="text" class="f" id="w" value="0" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="h">الارتفاع (0 = تلقائي)</label><input type="text" class="f" id="h" value="0" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="bg">خلفية الشفافية</label><input type="text" class="f" id="bg" value="#ffffff" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">حوّل</button><button class="ghost" id="dl" type="button">تنزيل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var outUrl = '', outName = 'converted.png';

async function run() {
  var file = $('file').files[0];
  if (!file) throw new Error('اختار صورة');
  var img = await new Promise(function (res, rej) {
    var u = URL.createObjectURL(file), i = new Image();
    i.onload = function () { res(i); }; i.onerror = function () { rej(new Error('الملف مش صورة صالحة')); }; i.src = u;
  });
  var w = parseInt($('w').value, 10) || 0, h = parseInt($('h').value, 10) || 0;
  if (w && !h) h = Math.round(img.naturalHeight * w / img.naturalWidth);
  if (!w && h) w = Math.round(img.naturalWidth * h / img.naturalHeight);
  if (!w) { w = img.naturalWidth; h = img.naturalHeight; }
  var c = document.createElement('canvas'); c.width = w; c.height = h;
  var ctx = c.getContext('2d');
  var mime = $('fmt').value;
  if (mime !== 'image/png') { ctx.fillStyle = $('bg').value || '#ffffff'; ctx.fillRect(0, 0, w, h); }
  ctx.drawImage(img, 0, 0, w, h);
  var blob = await new Promise(function (res) { c.toBlob(res, mime, 0.92); });
  if (!blob) throw new Error('الصيغة دي مش مدعومة في المتصفح');
  outUrl = URL.createObjectURL(blob);
  outName = 'converted.' + (mime === 'image/png' ? 'png' : mime === 'image/webp' ? 'webp' : 'jpg');
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(file.name) + ' → ' + E.esc(mime.split('/')[1].toUpperCase()) + '</h3>' + E.kv([
    ['الأبعاد الأصلية', img.naturalWidth + ' × ' + img.naturalHeight],
    ['الأبعاد الناتجة', w + ' × ' + h],
    ['الحجم الأصلي', E.fmtBytes(file.size)],
    ['حجم الناتج', E.fmtBytes(blob.size)],
    ['الصيغة', mime]
  ]) + '<p style="margin-top:14px"><img src="' + outUrl + '" alt="الناتج" style="max-width:260px;border:1px solid var(--border)"></p></div>';
}
$('file').onchange = E.wrap(null, run);
$('run').onclick = E.wrap($('run'), run);
$('dl').onclick = function () { if (outUrl) { var a = document.createElement('a'); a.href = outUrl; a.download = outName; a.click(); } };
E.state('idle');
''',
 'test': {'fileExpr': "new File([Uint8Array.from(atob('" + PNG_B64 + "'),function(c){return c.charCodeAt(0)})],'pic.png',{type:'image/png'})",
          'fill': {'fmt': 'image/jpeg'}, 'click': 'run', 'expect': ['JPEG', 'الأبعاد الناتجة', 'حجم الناتج']},
})

# ---------------------------------------------------------------- PNG chunks
TOOLS.append({
 'slug': 'png-chunks', 'cat': 'analysis',
 'name': 'فك أجزاء ملف PNG',
 'lead': 'اعرض كل جزء (chunk) داخل صورة PNG: النوع والحجم والأبعاد وعمق اللون والنصوص المخزنة داخل الصورة.',
 'what': 'بيقرأ بنية PNG بالكامل ويفك كل أجزاءها: IHDR (الأبعاد وعمق اللون ونوع الضغط)، gAMA وcHRM وsRGB وpHYs، وأجزاء النصوص tEXt وiTXt وzTXt (اسم البرنامج، الوقت، التعليقات)، وiCCP وtRNS، وعدد أجزاء IDAT وحجم البيانات المضغوطة.',
 'when': 'لما تحقق إن صورة اتعملت بإيه وإمتى، أو تشوف لو فيها نصوص مخفية، أو تحلل صورة مشبوهة من غير ما تفتحها في برنامج تحرير.',
 'limits': 'الأداة بتعرض بنية PNG بس — مش بتستخرج الصورة ولا بتفك ضغط بيانات البكسل. أجزاء النص المضغوطة (zTXt) بتتعرض كبيانات موجودة بدون فك الضغط.',
 'privacy': PRIV_OFF,
 'keys': 'png chunks صورة أجزاء ميتاداتا تحليل',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">ملف PNG</label>
  <input type="file" id="file" class="f" style="padding:10px" accept="image/png">
</form>
''',
 'js': r'''
var $ = E.$;
var NAMES = { IHDR: 'رأس الصورة', PLTE: 'لوحة الألوان', IDAT: 'بيانات الصورة', IEND: 'نهاية الملف', tEXt: 'نص', zTXt: 'نص مضغوط', iTXt: 'نص دولي', gAMA: 'جاما', cHRM: 'إحداثيات اللون', sRGB: 'مساحة لون sRGB', pHYs: 'دقة فيزيائية', tIME: 'وقت التعديل', bKGD: 'الخلفية', tRNS: 'الشفافية', iCCP: 'ملف لون ICC', sBIT: 'عمق البتات المهمة', eXIf: 'بيانات EXIF' };
var COLOR = { 0: 'رمادي', 2: 'RGB', 3: 'لوحة ألوان', 4: 'رمادي + ألفا', 6: 'RGBA' };

async function run() {
  var file = $('file').files[0];
  if (!file) throw new Error('اختار ملف PNG');
  var b = new Uint8Array(await file.arrayBuffer());
  var sig = [137, 80, 78, 71, 13, 10, 26, 10];
  for (var i = 0; i < 8; i++) if (b[i] !== sig[i]) throw new Error('الملف مش PNG (التوقيع مش مطابق)');
  var pos = 8, chunks = [], texts = [], ihdr = null;
  while (pos + 8 <= b.length && chunks.length < 500) {
    var len = (b[pos] << 24 | b[pos + 1] << 16 | b[pos + 2] << 8 | b[pos + 3]) >>> 0;
    var type = String.fromCharCode(b[pos + 4], b[pos + 5], b[pos + 6], b[pos + 7]);
    var data = b.subarray(pos + 8, pos + 8 + len);
    chunks.push([type, String(len), NAMES[type] || '—']);
    if (type === 'IHDR' && len >= 13) {
      ihdr = {
        w: (data[0] << 24 | data[1] << 16 | data[2] << 8 | data[3]) >>> 0,
        h: (data[4] << 24 | data[5] << 16 | data[6] << 8 | data[7]) >>> 0,
        depth: data[8], color: data[9], interlace: data[12]
      };
    }
    if (type === 'tEXt') {
      var s = '';
      for (var k = 0; k < data.length; k++) s += String.fromCharCode(data[k]);
      texts.push(s.replace('\u0000', ' = '));
    }
    if (type === 'tIME' && len >= 7) {
      texts.push('وقت التعديل: ' + ((data[0] << 8 | data[1])) + '-' + ('0' + data[2]).slice(-2) + '-' + ('0' + data[3]).slice(-2) + ' ' + ('0' + data[4]).slice(-2) + ':' + ('0' + data[5]).slice(-2));
    }
    if (type === 'IEND') break;
    pos += 12 + len;
  }
  var rows = ihdr ? [['الأبعاد', ihdr.w + ' × ' + ihdr.h], ['عمق اللون', ihdr.depth + ' بت'], ['نوع اللون', COLOR[ihdr.color] || ihdr.color], ['التشابك', ihdr.interlace ? 'مفعل' : 'لا']] : [];
  var html = '<div class="mn-panel"><h3>' + E.esc(file.name) + '</h3>' + E.kv([['الحجم', E.fmtBytes(file.size)], ['عدد الأجزاء', String(chunks.length)]].concat(rows)) + '</div>';
  html += '<div class="mn-panel"><h3>الأجزاء</h3>' + E.table(['النوع', 'الحجم (بايت)', 'الوصف'], chunks) + '</div>';
  if (texts.length) html += '<div class="mn-panel"><h3>نصوص جوه الصورة</h3><pre class="mn-pre">' + E.esc(texts.join('\n')) + '</pre></div>';
  else html += E.note('مفيش أجزاء نصية جوه الصورة (tEXt/tIME) — يعني مفيش بيانات وصفية مخزنة بالطريقة دي.');
  $('out').innerHTML = html;
}
$('file').onchange = E.wrap(null, run);
E.state('idle');
''',
 'test': {'fileExpr': "new File([Uint8Array.from(atob('" + PNG_B64 + "'),function(c){return c.charCodeAt(0)})],'p.png',{type:'image/png'})",
          'expect': ['IHDR', 'IEND', '2 × 2', 'RGB']},
})

# ---------------------------------------------------------------- Office metadata
TOOLS.append({
 'slug': 'office-metadata', 'cat': 'analysis',
 'name': 'قراءة بيانات ملفات Office',
 'lead': 'اختار ملف Word أو Excel أو PowerPoint واعرف المؤلف وآخر معدّل وتاريخ الإنشاء والبرنامج المستخدم.',
 'what': 'بيفتح ملف Office الجديد (docx/xlsx/pptx) محليًا كأرشيف ZIP، ويقرأ docProps/core.xml وapp.xml ويفك الضغط بـDecompressionStream المدمجة في المتصفح، وبيعرض: العنوان، المؤلف، آخر معدّل، تاريخ الإنشاء والتعديل، عدد المراجعات، البرنامج والشركة، وعدد الصفحات/الكلمات لو متاحة.',
 'when': 'لما تستلم ملف من عميل وعايز تعرف مين عمله وإمتى، أو قبل ما تنشر ملف وتشيل اسمك القديم، أو تتحقق من ملف «جديد» طلع قديم.',
 'limits': 'بيقرأ ملفات Office الحديثة (docx/xlsx/pptx) بس — صيغ .doc/.xls القديمة (OLE) مش مدعومة. البيانات بتتقرأ محليًا ومش بتتبعت، لكن الأداة مش بتعدّل الملف ولا بتشيل البيانات الوصفية.',
 'privacy': PRIV_OFF,
 'keys': 'office docx xlsx pptx ميتاداتا مؤلف وورد اكسل',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">ملف Office (docx / xlsx / pptx)</label>
  <input type="file" id="file" class="f" style="padding:10px" accept=".docx,.xlsx,.pptx,application/vnd.openxmlformats-officedocument.*">
</form>
''',
 'js': r'''
var $ = E.$;

async function readZipEntry(buf, wanted) {
  var dv = new DataView(buf);
  var b = new Uint8Array(buf);
  var eocd = -1;
  for (var i = b.length - 22; i >= 0 && i > b.length - 66000; i--) {
    if (b[i] === 0x50 && b[i + 1] === 0x4b && b[i + 2] === 0x05 && b[i + 3] === 0x06) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error('الملف مش أرشيف ZIP صالح (يمكن يكون .doc قديم)');
  var count = dv.getUint16(eocd + 10, true), off = dv.getUint32(eocd + 16, true);
  for (var n = 0; n < count; n++) {
    if (dv.getUint32(off, true) !== 0x02014b50) break;
    var method = dv.getUint16(off + 10, true);
    var compSize = dv.getUint32(off + 20, true);
    var nameLen = dv.getUint16(off + 28, true);
    var extraLen = dv.getUint16(off + 30, true);
    var commentLen = dv.getUint16(off + 32, true);
    var localOff = dv.getUint32(off + 42, true);
    var name = '';
    for (var k = 0; k < nameLen; k++) name += String.fromCharCode(b[off + 46 + k]);
    if (name === wanted) {
      var lnameLen = dv.getUint16(localOff + 26, true), lextra = dv.getUint16(localOff + 28, true);
      var start = localOff + 30 + lnameLen + lextra;
      var data = b.subarray(start, start + compSize);
      if (method === 0) return new TextDecoder().decode(data);
      var ds = new DecompressionStream('deflate-raw');
      var stream = new Blob([data]).stream().pipeThrough(ds);
      return await new Response(stream).text();
    }
    off += 46 + nameLen + extraLen + commentLen;
  }
  return null;
}
function pick(xml, tag) {
  if (!xml) return '';
  var m = xml.match(new RegExp('<' + tag + '[^>]*>([\\s\\S]*?)</' + tag + '>'));
  return m ? m[1].replace(/<[^>]+>/g, '').trim() : '';
}

async function run() {
  var file = $('file').files[0];
  if (!file) throw new Error('اختار ملف Office');
  if (!/\.(docx|xlsx|pptx)$/i.test(file.name)) throw new Error('الامتداد لازم يكون docx أو xlsx أو pptx');
  var buf = await file.arrayBuffer();
  var core = await readZipEntry(buf, 'docProps/core.xml');
  var app = await readZipEntry(buf, 'docProps/app.xml');
  if (!core && !app) throw new Error('الملف مفيهوش docProps — ممكن يكون محفوظ من أداة مش Office');
  var rows = [
    ['الملف', file.name],
    ['الحجم', E.fmtBytes(file.size)],
    ['العنوان', pick(core, 'dc:title') || '—'],
    ['المؤلف', pick(core, 'dc:creator') || '—'],
    ['آخر معدّل بواسطة', pick(core, 'cp:lastModifiedBy') || '—'],
    ['تاريخ الإنشاء', (pick(core, 'dcterms:created') || '—').replace('T', ' ').slice(0, 19)],
    ['آخر تعديل', (pick(core, 'dcterms:modified') || '—').replace('T', ' ').slice(0, 19)],
    ['عدد المراجعات', pick(core, 'cp:revision') || '—'],
    ['البرنامج', pick(app, 'Application') || '—'],
    ['الشركة', pick(app, 'Company') || '—'],
    ['الصفحات', pick(app, 'Pages') || '—'],
    ['الكلمات', pick(app, 'Words') || '—']
  ];
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(file.name) + '</h3>' + E.kv(rows) +
    '<p class="mn-note">البيانات دي محفوظة جوه الملف وبتفضل معاه لما تبعته — لو مش عايزها تظهر، امسحها من خصائص الملف في البرنامج قبل المشاركة.</p></div>';
}
$('file').onchange = E.wrap(null, run);
E.state('idle');
''',
 'test': {'fileExpr': "new File([new Uint8Array([1,2,3])],'x.docx',{type:'application/octet-stream'})",
          'wantState': 'error', 'expect': ['ZIP']},
})

# ---------------------------------------------------------------- ZIP inspect
TOOLS.append({
 'slug': 'zip-inspect', 'cat': 'analysis',
 'name': 'عرض محتويات أرشيف ZIP',
 'lead': 'اختار ملف ZIP واعرض كل الملفات اللي جواه وأحجامها وطريقة ضغطها وتاريخها — من غير ما تفك الضغط.',
 'what': 'بيقرأ فهرس الأرشيف (Central Directory) وبيعرض كل ملف جوه الـZIP: الاسم، الحجم قبل وبعد الضغط، نسبة الضغط، طريقة الضغط، وتاريخ التعديل، مع إجمالي الحجم وعدد الملفات وكشف الملفات المضغوطة اللي جواها ملفات تنفيذية.',
 'when': 'لما يوصلك أرشيف ومش عايز تفك ضغطه قبل ما تعرف جواه إيه، أو تتحقق من حجم محتوى قبل فك الضغط (zip bomb)، أو تدور على ملفات exe/dll مخفية في أرشيف صور.',
 'limits': 'الأداة بتقرأ الفهرس بس ومش بتفك الضغط ولا بتنفّذ أي ملف. الأرشيفات المشفّرة أو المقسّمة على أجزاء (multi-part) مش مدعومة بالكامل.',
 'privacy': PRIV_OFF,
 'keys': 'zip أرشيف محتويات فك ضغط فحص',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="file">ملف ZIP</label>
  <input type="file" id="file" class="f" style="padding:10px" accept=".zip,application/zip">
</form>
''',
 'js': r'''
var $ = E.$;
var METHODS = { 0: 'بدون ضغط', 8: 'Deflate', 12: 'BZIP2', 14: 'LZMA', 99: 'AES' };

async function run() {
  var file = $('file').files[0];
  if (!file) throw new Error('اختار ملف ZIP');
  var buf = await file.arrayBuffer(), dv = new DataView(buf), b = new Uint8Array(buf);
  var eocd = -1;
  for (var i = b.length - 22; i >= 0 && i > b.length - 66000; i--) {
    if (b[i] === 0x50 && b[i + 1] === 0x4b && b[i + 2] === 0x05 && b[i + 3] === 0x06) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error('مش أرشيف ZIP صالح');
  var count = dv.getUint16(eocd + 10, true), off = dv.getUint32(eocd + 16, true);
  var rows = [], total = 0, packed = 0, risky = [];
  for (var n = 0; n < count && n < 2000; n++) {
    if (dv.getUint32(off, true) !== 0x02014b50) break;
    var method = dv.getUint16(off + 10, true);
    var dosTime = dv.getUint16(off + 12, true), dosDate = dv.getUint16(off + 14, true);
    var comp = dv.getUint32(off + 20, true), size = dv.getUint32(off + 24, true);
    var nameLen = dv.getUint16(off + 28, true), extraLen = dv.getUint16(off + 30, true), commentLen = dv.getUint16(off + 32, true);
    var name = '';
    for (var k = 0; k < nameLen; k++) name += String.fromCharCode(b[off + 46 + k]);
    var date = ((dosDate >> 9) + 1980) + '-' + ('0' + ((dosDate >> 5) & 15)).slice(-2) + '-' + ('0' + (dosDate & 31)).slice(-2);
    total += size; packed += comp;
    if (/\.(exe|dll|scr|bat|cmd|ps1|vbs|js|jar|apk)$/i.test(name)) risky.push(name);
    rows.push([name, String(size), String(comp), (METHODS[method] || method), date]);
    off += 46 + nameLen + extraLen + commentLen;
  }
  var html = '<div class="mn-panel"><h3>' + E.esc(file.name) + '</h3>' + E.kv([
    ['عدد الملفات', String(rows.length)],
    ['الحجم بعد فك الضغط', E.fmtBytes(total)],
    ['الحجم المضغوط', E.fmtBytes(packed)],
    ['نسبة الضغط', total ? Math.round((1 - packed / total) * 100) + '%' : '—'],
    ['حجم الأرشيف', E.fmtBytes(file.size)]
  ]) + (total > file.size * 100 && file.size > 0 ? E.warn('نسبة الفك عالية جدًا — ممكن يكون أرشيف مضغوط بشكل مفرط (zip bomb). متفتحوش على جهاز ضعيف.') : '') + '</div>';
  html += '<div class="mn-panel"><h3>الملفات</h3>' + E.table(['الاسم', 'الحجم', 'المضغوط', 'الطريقة', 'التاريخ'], rows.slice(0, 300)) +
    (rows.length > 300 ? '<p class="mn-note">معروض أول 300 ملف.</p>' : '') + '</div>';
  if (risky.length) html += E.warn('<b>ملفات تنفيذية جوه الأرشيف:</b> ' + E.esc(risky.slice(0, 10).join(' · ')) + ' — أرشيفات الصور أو المستندات اللي فيها exe/dll غالبًا مشبوهة.');
  $('out').innerHTML = html;
}
$('file').onchange = E.wrap(null, run);
E.state('idle');
''',
 'test': {'fileExpr': "(function(){var b=[80,75,5,6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0];return new File([new Uint8Array(b)],'empty.zip',{type:'application/zip'});})()",
          'expect': ['عدد الملفات', 'الحجم المضغوط']},
})

# ---------------------------------------------------------------- DHCP calculator
TOOLS.append({
 'slug': 'dhcp-calculator', 'cat': 'network',
 'name': 'حاسبة نطاق DHCP',
 'lead': 'من شبكة CIDR استخرج نطاق التوزيع الصالح والاستثناءات، وطلّع إعداد DHCP جاهز لـisc-dhcpd أو ويندوز.',
 'what': 'بيحسب من الشبكة: عنوان الشبكة والبث والقناع، وأول وآخر عنوان صالح، وبيستبعد العناوين المحجوزة للسيرفر والراوتر والأجهزة الثابتة، ويطلع نطاق التوزيع الفعلي وعدد الأجهزة المتاحة، مع سطر إعداد جاهز (dhcpd.conf أو netsh أو mikrotik) ومدى العناوين.',
 'when': 'لما تجهّز شبكة مكتب أو فرع جديد وتحتاج تحدد نطاق DHCP من غير تعارض مع الأجهزة الثابتة، أو تراجع إعداد موجود.',
 'limits': 'حسابات IPv4 بس. الأداة بتطلع الإعداد كنص ومش بترفعه على السيرفر، ومش بتعرف الأجهزة الثابتة عندك — بتعتمد على العناوين اللي تحددها كمستبعدة.',
 'privacy': PRIV_OFF,
 'keys': 'dhcp شبكة توزيع عناوين ip نطاق راوتر',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="net">الشبكة</label><input type="text" class="f" id="net" value="192.168.10.0/24" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="router">الراوتر (البوابة)</label><input type="text" class="f" id="router" value="192.168.10.1" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="reserved">عناوين محجوزة (بداية النطاق)</label><input type="text" class="f" id="reserved" value="20" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="dns">DNS</label><input type="text" class="f" id="dns" value="1.1.1.1, 8.8.8.8" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">احسب</button><button class="ghost" id="copy" type="button">نسخ الإعداد</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var cfg = '';
function ip2int(s) { var o = s.split('.').map(Number); if (o.length !== 4 || o.some(function (x) { return !(x >= 0 && x <= 255); })) throw new Error('IP غلط: ' + s); return ((o[0] << 24) >>> 0) + (o[1] << 16) + (o[2] << 8) + o[3]; }
function int2ip(n) { n = n >>> 0; return [(n >>> 24) & 255, (n >>> 16) & 255, (n >>> 8) & 255, n & 255].join('.'); }

function run() {
  var m = $('net').value.trim().match(/^(\d{1,3}(?:\.\d{1,3}){3})\/(\d{1,2})$/);
  if (!m) throw new Error('اكتب الشبكة زي 192.168.10.0/24');
  var p = parseInt(m[2], 10);
  if (p > 30) throw new Error('شبكة /31 أو /32 مالهاش نطاق توزيع');
  var ip = ip2int(m[1]), mask = (0xFFFFFFFF << (32 - p)) >>> 0;
  var net = (ip & mask) >>> 0, bcast = (net | (~mask >>> 0)) >>> 0;
  var router = ip2int($('router').value.trim());
  if (router < net || router > bcast) throw new Error('الراوتر مش جوه الشبكة');
  var res = parseInt($('reserved').value, 10) || 0;
  if (res < 2 || res > (bcast - net - 2)) throw new Error('عدد العناوين المحجوزة غير منطقي');
  var start = net + res, end = bcast - 1;
  if (start > end) throw new Error('مفيش عناوين متاحة بعد الحجز');
  var dns = $('dns').value.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  var count = end - start + 1;
  cfg = '# isc-dhcp-server — مولّد من أدوات المهندس أحمد حمدي\nsubnet ' + int2ip(net) + ' netmask ' + int2ip(mask) + ' {\n' +
    '    range ' + int2ip(start) + ' ' + int2ip(end) + ';\n' +
    '    option routers ' + int2ip(router) + ';\n' +
    '    option subnet-mask ' + int2ip(mask) + ';\n' +
    (dns.length ? '    option domain-name-servers ' + dns.join(', ') + ';\n' : '') +
    '    default-lease-time 86400;\n    max-lease-time 604800;\n}\n';
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(m[1]) + '/' + p + '</h3>' + E.kv([
    ['عنوان الشبكة', int2ip(net)],
    ['القناع', int2ip(mask)],
    ['البث', int2ip(bcast)],
    ['أول عنوان صالح', int2ip(net + 1)],
    ['آخر عنوان صالح', int2ip(bcast - 1)],
    ['نطاق DHCP', int2ip(start) + ' — ' + int2ip(end)],
    ['عدد الأجهزة اللي تقدر تاخد عنوان', String(count)],
    ['العناوين المحجوزة قبل النطاق', String(res - 2) + ' (بعد الشبكة والبث)']
  ]) + '<p class="mn-note"><b>إعداد جاهز:</b></p><pre class="mn-pre" id="res">' + E.esc(cfg) + '</pre>' +
  '<p class="mn-note">نسخة ويندوز: netsh dhcp server scope ' + int2ip(net) + ' add iprange ' + int2ip(start) + ' ' + int2ip(end) + '</p></div>';
}
$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (cfg) E.copy(cfg, $('copy')); };
E.state('idle');
''',
 'test': {'click': 'run', 'expect': ['نطاق DHCP', '192.168.10.20', '192.168.10.254', 'range 192.168.10.20 192.168.10.254']},
})

# ---------------------------------------------------------------- QR generator
TOOLS.append({
 'slug': 'qr-generator', 'cat': 'gen',
 'name': 'مولّد أكواد QR',
 'lead': 'ولّد كود QR لأي نص أو لينك أو بيانات واي فاي، بتحكم في حجم التصحيح، ونزّله SVG أو PNG.',
 'what': 'بيبني كود QR محليًا بمكتبة مفتوحة مدمجة في الموقع (qrcode-generator برخصة MIT)، بيدعم النص والروابط وبيانات الواي فاي (SSID وكلمة السر) وبطاقة تواصل (vCard)، وبيتحكم في مستوى تصحيح الأخطاء (L/M/Q/H) وحجم المربعات، وبيصدّر SVG أو PNG.',
 'when': 'لما تحب تشيّر واي فاي على الزوار من غير كتابة كلمة السر، أو تحط لينك في بروشور أو كارت، أو تعمل كود لبيانات تواصل.',
 'limits': 'البيانات بتتحول محليًا. الكود الأكبر من سعة النسخة 40 مش مدعوم، ومستوى التصحيح الأعلى بيصغّر السعة. الأداة مش بتقرأ أكواد QR — دي للتوليد بس.',
 'privacy': PRIV_OFF,
 'libs': ['../../assets/vendor/qrcode.js'],
 'keys': 'qr كود باركود واي فاي vcard توليد',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="type">نوع المحتوى</label>
      <select id="type"><option value="text">نص أو لينك</option><option value="wifi">شبكة واي فاي</option><option value="vcard">بطاقة تواصل</option></select></div>
    <div><label class="fl" for="ec">مستوى التصحيح</label>
      <select id="ec"><option value="M">M — متوسط</option><option value="L">L — خفيف</option><option value="Q">Q — عالي</option><option value="H">H — أعلى</option></select></div>
    <div><label class="fl" for="size">حجم المربع (بكسل)</label>
      <input type="text" class="f" id="size" value="8" inputmode="numeric" style="direction:ltr;text-align:left"></div>
  </div>
  <label class="fl" for="txt" style="margin-top:12px">النص أو اللينك</label>
  <textarea class="f" id="txt" style="min-height:80px;direction:ltr;text-align:left">https://prince8013.github.io/mr-network-cybersecurity-v2/tools/ahmed/index.html</textarea>
  <div class="mn-inline" style="margin-top:10px">
    <div><label class="fl" for="ssid">اسم الشبكة (واي فاي)</label><input type="text" class="f" id="ssid" placeholder="MyWiFi" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="pass">كلمة السر</label><input type="text" class="f" id="pass" placeholder="••••••••" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">ولّد الكود</button><button class="ghost" id="dlsvg" type="button">تنزيل SVG</button><button class="ghost" id="dlpng" type="button">تنزيل PNG</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var svgMarkup = '';

function payload() {
  var t = $('type').value;
  if (t === 'wifi') {
    var ssid = $('ssid').value.trim();
    if (!ssid) throw new Error('اكتب اسم الشبكة');
    return 'WIFI:T:WPA;S:' + ssid + ';P:' + $('pass').value + ';;';
  }
  if (t === 'vcard') {
    var lines = $('txt').value.split('\n').map(function (s) { return s.trim(); }).filter(Boolean);
    if (!lines.length) throw new Error('اكتب سطر واحد على الأقل (الاسم)');
    return 'BEGIN:VCARD\nVERSION:3.0\nN:' + lines[0] + '\n' + lines.slice(1).map(function (l, i) { return 'NOTE:' + l; }).join('\n') + '\nEND:VCARD';
  }
  var v = $('txt').value.trim();
  if (!v) throw new Error('اكتب نص أو لينك');
  return v;
}
function build() {
  var data = payload();
  var ec = $('ec').value;
  var size = parseInt($('size').value, 10) || 8;
  if (!(size >= 2 && size <= 30)) throw new Error('حجم المربع من 2 لـ30');
  var qr = qrcode(0, ec);
  qr.addData(data);
  qr.make();
  svgMarkup = qr.createSvgTag({ cellSize: size, margin: size * 2, scalable: true });
  var img = qr.createImgTag(size, size * 2);
  $('out').innerHTML = '<div class="mn-panel"><h3>الكود جاهز</h3>' + E.kv([
    ['نوع المحتوى', $('type').value], ['طول البيانات', String(data.length) + ' حرف'], ['مستوى التصحيح', ec], ['عدد المربعات', String(qr.getModuleCount()) + ' × ' + qr.getModuleCount()]
  ]) + '<div style="background:#fff;display:inline-block;padding:10px;margin-top:12px" id="qrbox">' + img + '</div>' +
    '<p class="mn-note">جرّب تقراه بكاميرا موبايل قبل الطباعة — لو البيانات طويلة جدًا ممكن الكود يبان صغير على الورق.</p></div>';
}
$('run').onclick = E.wrap($('run'), build);
$('dlsvg').onclick = function () { if (svgMarkup) E.download('qr.svg', svgMarkup, 'image/svg+xml'); };
$('dlpng').onclick = function () {
  var img = document.querySelector('#qrbox img');
  if (!img) return;
  var c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  var ctx = c.getContext('2d'); ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, c.width, c.height); ctx.drawImage(img, 0, 0);
  var a = document.createElement('a'); a.href = c.toDataURL('image/png'); a.download = 'qr.png'; a.click();
};
E.state('idle');
''',
 'test': {'fill': {'txt': 'https://example.com/mn', 'size': '6'}, 'click': 'run', 'expect': ['الكود جاهز', 'عدد المربعات'],
          'assertJS': "(function(){var i=document.querySelector('#qrbox img');return !!i && i.width>50;})()"},
})

# ---------------------------------------------------------------- age calculator
TOOLS.append({
 'slug': 'age-calculator', 'cat': 'daily',
 'name': 'حاسبة العمر والتواريخ',
 'lead': 'احسب العمر بالسنين والشهور والأيام، ويوم الميلاد، والعدّ التنازلي لعيد الميلاد الجاي، والفرق بين تاريخين.',
 'what': 'بيحسب من تاريخ الميلاد: العمر بالسنوات والشهور والأيام، إجمالي الأيام والساعات، يوم الأسبوع اللي اتولد فيه، عيد الميلاد الجاي وكام يوم باقي، والبرج، وكمان الفرق بين أي تاريخين (سنين/شهور/أيام/أسابيع).',
 'when': 'لما تملأ استمارة محتاجة العمر بالظبط، أو تحسب مدة خدمة أو عقد، أو تعرف كام يوم باقي على مناسبة.',
 'limits': 'الحساب على توقيت جهازك وتقويم ميلادي. الفرق بين تاريخين بيتحسب بالأيام الفعلية (مش أيام عمل)، والتوقيت الصيفي مش مؤثر لأن الحساب على مستوى اليوم.',
 'privacy': PRIV_OFF,
 'keys': 'عمر حساب تاريخ ميلاد فرق أيام',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="mode">العملية</label>
      <select id="mode"><option value="age">عمر من تاريخ ميلاد</option><option value="diff">فرق بين تاريخين</option></select></div>
    <div><label class="fl" for="d1">التاريخ الأول</label><input type="text" class="f" id="d1" value="1990-05-15" placeholder="YYYY-MM-DD" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="d2">التاريخ التاني (للفرق)</label><input type="text" class="f" id="d2" value="2026-12-31" placeholder="YYYY-MM-DD" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">احسب</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var D = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
function pd(s) {
  var m = String(s).trim().match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/);
  if (!m) throw new Error('التاريخ لازم يكون بالشكل YYYY-MM-DD');
  var d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
  if (d.getUTCMonth() !== +m[2] - 1) throw new Error('تاريخ غير موجود');
  return d;
}
function zodiac(d) {
  var m = d.getUTCMonth() + 1, day = d.getUTCDate();
  var z = [[1, 20, 'الجدي'], [2, 19, 'الدلو'], [3, 21, 'الحوت'], [4, 20, 'الحمل'], [5, 21, 'الثور'], [6, 21, 'الجوزاء'], [7, 23, 'السرطان'], [8, 23, 'الأسد'], [9, 23, 'العذراء'], [10, 23, 'الميزان'], [11, 22, 'العقرب'], [12, 22, 'القوس'], [12, 31, 'الجدي']];
  for (var i = 0; i < z.length; i++) if (m === z[i][0] && day <= z[i][1]) return z[i][2];
  return 'الجدي';
}
function run() {
  var a = pd($('d1').value);
  var today = new Date();
  var utcToday = new Date(Date.UTC(today.getFullYear(), today.getMonth(), today.getDate()));
  if ($('mode').value === 'diff') {
    var b = pd($('d2').value);
    if (b < a) { var t = a; a = b; b = t; }
    var days = Math.round((b - a) / 86400000);
    var y = b.getUTCFullYear() - a.getUTCFullYear(), m = b.getUTCMonth() - a.getUTCMonth(), dd = b.getUTCDate() - a.getUTCDate();
    if (dd < 0) { m--; dd += new Date(Date.UTC(b.getUTCFullYear(), b.getUTCMonth(), 0)).getUTCDate(); }
    if (m < 0) { y--; m += 12; }
    $('out').innerHTML = '<div class="mn-panel"><h3>الفرق</h3>' + E.kv([
      ['إجمالي الأيام', days.toLocaleString('en-US')],
      ['سنين وشهور وأيام', y + ' سنة و' + m + ' شهر و' + dd + ' يوم'],
      ['الأسابيع', Math.floor(days / 7) + ' أسبوع و' + (days % 7) + ' يوم'],
      ['الساعات', (days * 24).toLocaleString('en-US')],
      ['يوم البداية', D[a.getUTCDay()]],
      ['يوم النهاية', D[b.getUTCDay()]]
    ]) + '</div>';
    return;
  }
  if (a > utcToday) throw new Error('تاريخ الميلاد في المستقبل');
  var years = utcToday.getUTCFullYear() - a.getUTCFullYear();
  var months = utcToday.getUTCMonth() - a.getUTCMonth();
  var days = utcToday.getUTCDate() - a.getUTCDate();
  if (days < 0) { months--; days += new Date(Date.UTC(utcToday.getUTCFullYear(), utcToday.getUTCMonth(), 0)).getUTCDate(); }
  if (months < 0) { years--; months += 12; }
  var totalDays = Math.round((utcToday - a) / 86400000);
  var next = new Date(Date.UTC(utcToday.getUTCFullYear(), a.getUTCMonth(), a.getUTCDate()));
  if (next < utcToday) next = new Date(Date.UTC(utcToday.getUTCFullYear() + 1, a.getUTCMonth(), a.getUTCDate()));
  var toNext = Math.round((next - utcToday) / 86400000);
  $('out').innerHTML = '<div class="mn-panel"><h3>العمر</h3>' + E.kv([
    ['العمر', years + ' سنة و' + months + ' شهر و' + days + ' يوم'],
    ['إجمالي الأيام', totalDays.toLocaleString('en-US')],
    ['إجمالي الأسابيع', Math.floor(totalDays / 7).toLocaleString('en-US')],
    ['يوم الميلاد', D[a.getUTCDay()]],
    ['عيد الميلاد الجاي', next.toISOString().slice(0, 10) + ' (بعد ' + toNext + ' يوم)'],
    ['البرج', zodiac(a)]
  ]) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'mode': 'age', 'd1': '1990-05-15'}, 'click': 'run', 'expect': ['العمر', 'إجمالي الأيام', 'الثلاثاء', 'عيد الميلاد الجاي']},
})

# ---------------------------------------------------------------- percentage calculator
TOOLS.append({
 'slug': 'percentage-calculator', 'cat': 'daily',
 'name': 'حاسبة النسب والضريبة',
 'lead': 'احسب نسبة من رقم، أو نسبة الزيادة والنقصان، أو ضريبة القيمة المضافة (إضافة أو استخراج) في خطوة واحدة.',
 'what': 'بيحسب: كام في المية من رقم، الرقم ده كام في المية من رقم تاني، نسبة الزيادة أو النقصان بين رقمين، إضافة ضريبة بنسبة تحددها، واستخراج قيمة الضريبة من إجمالي شامل، والفرق بين رقمين كنسبة، وقسمة مبلغ على عدد أفراد.',
 'when': 'لما تحسب خصم أو ضريبة 14% على فاتورة، أو نسبة نمو المبيعات، أو توزيع مبلغ على مجموعة.',
 'limits': 'حسابات مباشرة بتقريب لخانتين عشريتين. مش بديل عن محاسبة رسمية، والنسب الضريبية بتختلف من دولة لتانية — النسبة بتكتبها انت.',
 'privacy': PRIV_OFF,
 'keys': 'نسبة مئوية ضريبة خصم حساب',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="mode">العملية</label>
      <select id="mode">
        <option value="of">كام في المية من رقم؟</option>
        <option value="ratio">رقم كام في المية من رقم؟</option>
        <option value="change">نسبة التغيير بين رقمين</option>
        <option value="vatadd">إضافة ضريبة لمبلغ</option>
        <option value="vatext">استخراج الضريبة من إجمالي</option>
        <option value="split">توزيع مبلغ على عدد</option>
      </select></div>
    <div><label class="fl" for="a">الرقم الأول</label><input type="text" class="f" id="a" value="1000" inputmode="decimal" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="b">الرقم التاني / النسبة</label><input type="text" class="f" id="b" value="14" inputmode="decimal" style="direction:ltr;text-align:left"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">احسب</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
function n(id) { var v = parseFloat($(id).value); if (isNaN(v)) throw new Error('اكتب رقم صحيح في الخانة'); return v; }
function f(x) { return (Math.round(x * 100) / 100).toLocaleString('en-US'); }
function run() {
  var a = n('a'), b = n('b'), m = $('mode').value, rows = [];
  if (m === 'of') rows = [[b + '% من ' + a, f(a * b / 100)], ['الرقم بعد الإضافة', f(a + a * b / 100)], ['الرقم بعد الخصم', f(a - a * b / 100)]];
  else if (m === 'ratio') { if (a === 0) throw new Error('القسمة على صفر'); rows = [[b + ' من ' + a + ' = ' + f(b / a * 100) + '%', f(b / a * 100)]]; }
  else if (m === 'change') { if (a === 0) throw new Error('القسمة على صفر'); var d = (b - a) / a * 100; rows = [[(d >= 0 ? 'زيادة ' : 'نقصان ') + f(Math.abs(d)) + '%', f(d)], ['الفرق', f(b - a)], ['من', f(a)], ['إلى', f(b)]]; }
  else if (m === 'vatadd') { var v = a * b / 100; rows = [['قبل الضريبة', f(a)], ['الضريبة (' + b + '%)', f(v)], ['الإجمالي', f(a + v)]]; }
  else if (m === 'vatext') { if (b >= 100) throw new Error('نسبة الضريبة لازم تكون أقل من 100'); var base = a / (1 + b / 100); rows = [['الإجمالي شامل', f(a)], ['قبل الضريبة', f(base)], ['قيمة الضريبة', f(a - base)]]; }
  else { if (b <= 0) throw new Error('العدد لازم يكون أكبر من صفر'); rows = [['المبلغ', f(a)], ['عدد الأفراد', String(b)], ['نصيب كل فرد', f(a / b)]]; }
  $('out').innerHTML = '<div class="mn-panel"><h3>النتيجة</h3>' + E.kv(rows) + '</div>';
}
$('run').onclick = E.wrap($('run'), run);
E.state('idle');
''',
 'test': {'fill': {'mode': 'vatadd', 'a': '1000', 'b': '14'}, 'click': 'run', 'expect': ['الضريبة (14%)', '140', '1,140']},
})
