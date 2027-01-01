# -*- coding: utf-8 -*-
PRIV_OFF = 'الأداة بتشتغل بالكامل في متصفحك — مفيش أي بيانات بتتبعت لأي سيرفر، ومفيش تسجيل ولا كوكيز.'

TOOLS = []

# ---------------------------------------------------------------- 1) UUID / ULID
TOOLS.append({
 'slug': 'uuid-generator', 'cat': 'crypto',
 'name': 'مولّد ومدقّق UUID وULID',
 'lead': 'ولّد أكواد فريدة بمعيار UUID v4 أو ULID المرتّب بالوقت، وافحص أي كود موجود: نوعه وإصداره وتاريخ إنشائه.',
 'what': 'بيولّد من 1 لـ100 كود عشوائي مشفّر (crypto.getRandomValues) بصيغة UUID v4 أو ULID، وبيعرض الشرطات والنسخة والـ variant، وبيحوّل ULID لتاريخ إنشاء حقيقي من أول 10 حروف.',
 'when': 'لما تحتاج معرّفات لقاعدة بيانات أو مفاتيح جلسة، أو لما تشوف UUID في لوج وعايز تعرف إصداره، أو تشك في ULID وتحتاج تعرف اتولد إمتى.',
 'limits': 'التوليد عشوائي تشفيريًا محليًا. ULID بياخد وقت جهازك، فلو الساعة غلط التاريخ هيطلع غلط. الأداة مش بتسجّل ولا بتحفظ أي كود ولّدته.',
 'privacy': PRIV_OFF,
 'keys': 'uuid ulid معرف فريد توليد guid',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="count">عدد الأكواد (1–100)</label>
      <input type="text" class="f" id="count" value="5" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="kind">النوع</label>
      <select id="kind">
        <option value="v4">UUID v4 — عشوائي</option>
        <option value="v4n">UUID v4 — من غير شرطات</option>
        <option value="ulid">ULID — مرتّب بالوقت</option>
      </select></div>
    <div><label class="fl" for="upper">حالة الحروف في ULID</label>
      <select id="upper"><option value="1">UPPER</option><option value="0">lower</option></select></div>
  </div>
  <div class="btn-row">
    <button id="run" class="big">ولّد</button>
    <button class="ghost" id="copyall" type="button">نسخ الكل</button>
    <button class="ghost" id="dl" type="button">تنزيل TXT</button>
  </div>
</form>

<div class="mn-panel" style="margin-top:24px">
  <h3>فحص كود موجود</h3>
  <div class="mn-inline">
    <div><label class="fl" for="chk">UUID أو ULID</label>
      <input type="text" class="f" id="chk" placeholder="f47ac10b-58cc-4372-a567-0e02b2c3d479" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <button class="ghost" id="check" type="button" style="align-self:flex-end">افحصه</button>
  </div>
</div>
''',
 'js': r'''
var $ = E.$;
var lastList = [];

var B32 = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'; // Crockford

function rnd(n) {
  var b = new Uint8Array(n);
  crypto.getRandomValues(b);
  return b;
}
function uuid4(noDashes) {
  var b = rnd(16);
  b[6] = (b[6] & 0x0f) | 0x40;
  b[8] = (b[8] & 0x3f) | 0x80;
  var h = [];
  for (var i = 0; i < 16; i++) h.push((b[i] + 0x100).toString(16).slice(1));
  var s = h.slice(0, 4).join('') + '-' + h.slice(4, 6).join('') + '-' + h.slice(6, 8).join('') + '-' + h.slice(8, 10).join('') + '-' + h.slice(10, 16).join('');
  return noDashes ? s.replace(/-/g, '') : s;
}
function ulid(upper) {
  var t = Date.now(), out = '';
  for (var i = 9; i >= 0; i--) { out = B32[t % 32] + out; t = Math.floor(t / 32); }
  var r = rnd(10);
  for (var j = 0; j < 10; j++) out += B32[r[j] % 32];
  return upper ? out : out.toLowerCase();
}

function generate() {
  var n = parseInt($('count').value, 10);
  if (!(n >= 1 && n <= 100)) throw new Error('اكتب عدد من 1 لـ100');
  var kind = $('kind').value, up = $('upper').value === '1';
  var lines = [];
  for (var i = 0; i < n; i++) lines.push(kind === 'ulid' ? ulid(up) : uuid4(kind === 'v4n'));
  lastList = lines;
  var body = '<div class="mn-panel"><h3>' + n + ' كود ' + (kind === 'ulid' ? 'ULID' : 'UUID v4') + '</h3>' +
    '<pre class="mn-pre" id="list">' + E.esc(lines.join('\n')) + '</pre>' +
    '<p class="mn-note">الطول: ' + lines[0].length + ' حرف · عشوائية تشفيرية محلية · مفيش أي كود اتحفظ في أي مكان.</p></div>';
  $('out').innerHTML = body;
}

function checkOne() {
  var v = $('chk').value.trim();
  if (!v) throw new Error('الصق كود UUID أو ULID الأول');
  var h = '', verdict = '', rows = [];
  var u = v.match(/^([0-9a-f]{8})-?([0-9a-f]{4})-?([0-9a-f]{4})-?([0-9a-f]{4})-?([0-9a-f]{12})$/i);
  if (u) {
    var hex = u.slice(1).join('').toLowerCase();
    var ver = parseInt(hex[12], 16);
    var variantBits = parseInt(hex[16], 16);
    var variant = (variantBits & 0xc) === 0x8 ? 'RFC 4122 (10xx)' : (variantBits & 0xe) === 0xc ? 'Microsoft (110x)' : (variantBits & 0xe) === 0xe ? 'مستقبلي (111x)' : 'NCS (0xxx) — قديم';
    var nil = /^0{32}$/.test(hex);
    rows.push(['النوع', nil ? 'UUID صفري (Nil) — مش معرّف حقيقي' : 'UUID']);
    rows.push(['الإصدار', ver === 1 ? 'v1 — مبني على الوقت والماك' : ver === 3 ? 'v3 — MD5 لاسم' : ver === 4 ? 'v4 — عشوائي' : ver === 5 ? 'v5 — SHA-1 لاسم' : ver === 7 ? 'v7 — وقت حديث' : 'v' + ver]);
    rows.push(['الـ variant', variant]);
    rows.push(['الشكل', v.length === 36 ? 'قياسي بشرطات (36 حرف)' : 'من غير شرطات (32 حرف)']);
    if (ver === 1) {
      var t1 = parseInt(hex.slice(13, 16) + hex.slice(8, 12), 16);
      var epoch = 12219292800000; // 1582-10-15
      var ms = t1 / 10000 + epoch;
      rows.push(['وقت الإنشاء (v1)', new Date(ms).toISOString()]);
    }
    verdict = 'UUID سليم' + (ver === 4 ? ' · إصدار 4 (عشوائي)' : '');
  } else if (/^[0-9A-HJKMNP-TV-Z]{26}$/i.test(v)) {
    var s = v.toUpperCase(), t = 0;
    for (var i = 0; i < 10; i++) t = t * 32 + B32.indexOf(s[i]);
    var d = new Date(t);
    rows.push(['النوع', 'ULID']);
    rows.push(['الطول', '26 حرف']);
    rows.push(['وقت الإنشاء', isNaN(d.getTime()) ? 'مش مقروء' : d.toISOString()]);
    rows.push(['الجزء العشوائي', s.slice(10) + ' (80 بت)']);
    verdict = 'ULID سليم';
  } else {
    throw new Error('مش UUID ولا ULID صالح — راجع الطول والحروف');
  }
  $('out').innerHTML = '<div class="mn-panel"><h3>' + E.esc(verdict) + '</h3>' + E.kv(rows) + '</div>';
}

$('run').onclick = E.wrap($('run'), generate);
$('check').onclick = E.wrap($('check'), checkOne);
$('copyall').onclick = function () { if (lastList.length) E.copy(lastList.join('\n'), $('copyall')); };
$('dl').onclick = function () { if (lastList.length) E.download('uuid-' + Date.now() + '.txt', lastList.join('\n')); };
E.state('idle');
''',
 'test': {'fill': {'count': '3', 'kind': 'v4'}, 'click': 'run',
          'assertJS': "(function(){var l=document.getElementById('list');if(!l)return false;var a=l.innerText.trim().split('\\n').filter(Boolean);return a.length===3&&a.every(function(x){return /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/.test(x.trim())});})()"},
})

# ---------------------------------------------------------------- 2) Base32 / Base58
TOOLS.append({
 'slug': 'base32-base58', 'cat': 'crypto',
 'name': 'ترميز Base32 وBase58 وفك الإسكيب',
 'lead': 'ترميز وفك Base32 (RFC 4648) وBase58 (بيتكوين)، وفك أي نص مكتوب بصيغة \\uXXXX أو \\xNN أو HTML entities.',
 'what': 'بيحوّل النص لبايتات UTF-8 وبيرمّزها Base32 أو Base58 (أو العكس)، وبيعرض الناتج بالبايتات وطولها، وفيه وضع تاني بيفك الإسكيب في النصوص: \\uXXXX و\\xNN و\\u{1F600} و&#x...; و&name;.',
 'when': 'لما تلاقي قيمة Base32 في TOTP أو في DNS، أو عنوان محفظة Base58، أو سطر كود مليان \\u — الأداة بتفكها لقراءة مفهومة.',
 'limits': 'Base32 هنا RFC 4648 القياسي (A–Z و2–7) مش Crockford. Base58 المستخدم هو أبجدية بيتكوين (من غير 0 وO وI وl). الترميز على UTF-8، فالعربي بيتحوّل صح.',
 'privacy': PRIV_OFF,
 'keys': 'base32 base58 ترميز فك اسكيب unicode escape',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="mode">العملية</label>
      <select id="mode">
        <option value="enc">ترميز (نص ← كود)</option>
        <option value="dec">فك ترميز (كود ← نص)</option>
        <option value="esc">فك إسكيب (\\u و\\x وHTML)</option>
      </select></div>
    <div><label class="fl" for="fmt">الصيغة</label>
      <select id="fmt"><option value="b32">Base32 (RFC 4648)</option><option value="b58">Base58 (بيتكوين)</option></select></div>
  </div>
  <label class="fl" for="txt" style="margin-top:14px">المدخل</label>
  <textarea class="f" id="txt" style="min-height:120px" placeholder="اكتب النص أو الصق الكود">Hello</textarea>
  <div class="btn-row"><button id="run" class="big">حوّل</button><button class="ghost" id="copy" type="button">نسخ الناتج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var A32 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';
var A58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';
var last = '';

function enc32(bytes) {
  var bits = 0, val = 0, out = '';
  for (var i = 0; i < bytes.length; i++) {
    val = (val << 8) | bytes[i]; bits += 8;
    while (bits >= 5) { out += A32[(val >>> (bits - 5)) & 31]; bits -= 5; }
  }
  if (bits > 0) out += A32[(val << (5 - bits)) & 31];
  while (out.length % 8) out += '=';
  return out;
}
function dec32(s) {
  s = s.replace(/[\s=]+/g, '').toUpperCase();
  var bits = 0, val = 0, out = [];
  for (var i = 0; i < s.length; i++) {
    var idx = A32.indexOf(s[i]);
    if (idx < 0) throw new Error('حرف مش من Base32: ' + s[i]);
    val = (val << 5) | idx; bits += 5;
    if (bits >= 8) { out.push((val >>> (bits - 8)) & 255); bits -= 8; }
  }
  return new Uint8Array(out);
}
function enc58(bytes) {
  var zeros = 0;
  while (zeros < bytes.length && bytes[zeros] === 0) zeros++;
  var num = 0n;
  for (var i = 0; i < bytes.length; i++) num = (num << 8n) | BigInt(bytes[i]);
  var out = '';
  while (num > 0n) { out = A58[Number(num % 58n)] + out; num /= 58n; }
  for (var z = 0; z < zeros; z++) out = '1' + out;
  return out;
}
function dec58(s) {
  s = s.replace(/\s+/g, '');
  var zeros = 0;
  while (zeros < s.length && s[zeros] === '1') zeros++;
  var num = 0n;
  for (var i = 0; i < s.length; i++) {
    var idx = A58.indexOf(s[i]);
    if (idx < 0) throw new Error('حرف مش من Base58: ' + s[i]);
    num = num * 58n + BigInt(idx);
  }
  var bytes = [];
  while (num > 0n) { bytes.unshift(Number(num & 255n)); num >>= 8n; }
  for (var z = 0; z < zeros; z++) bytes.unshift(0);
  return new Uint8Array(bytes);
}
var enc = new TextEncoder(), dec = new TextDecoder('utf-8', { fatal: false });

function unescapeAll(s) {
  var names = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0' };
  return s
    .replace(/\\u\{([0-9a-fA-F]{1,6})\}/g, function (m, h) { return String.fromCodePoint(parseInt(h, 16)); })
    .replace(/\\u([0-9a-fA-F]{4})/g, function (m, h) { return String.fromCharCode(parseInt(h, 16)); })
    .replace(/\\x([0-9a-fA-F]{2})/g, function (m, h) { return String.fromCharCode(parseInt(h, 16)); })
    .replace(/&#x([0-9a-fA-F]+);/g, function (m, h) { return String.fromCodePoint(parseInt(h, 16)); })
    .replace(/&#(\d+);/g, function (m, d) { return String.fromCodePoint(parseInt(d, 10)); })
    .replace(/&([a-zA-Z]+);/g, function (m, n) { return names[n.toLowerCase()] || m; });
}

function run() {
  var mode = $('mode').value, fmt = $('fmt').value, txt = $('txt').value;
  if (!txt.trim()) throw new Error('اكتب مدخل الأول');
  var out = '', rows = [];
  if (mode === 'enc') {
    var bytes = enc.encode(txt);
    out = fmt === 'b32' ? enc32(bytes) : enc58(bytes);
    rows.push(['الصيغة', fmt === 'b32' ? 'Base32 (RFC 4648)' : 'Base58 (بيتكوين)']);
    rows.push(['عدد بايتات المدخل', String(bytes.length)]);
    rows.push(['طول الناتج', out.length + ' حرف']);
  } else if (mode === 'dec') {
    var b = fmt === 'b32' ? dec32(txt) : dec58(txt);
    out = dec.decode(b);
    rows.push(['الصيغة', fmt === 'b32' ? 'Base32 (RFC 4648)' : 'Base58 (بيتكوين)']);
    rows.push(['عدد البايتات', String(b.length)]);
    if (/[\uFFFD]/.test(out)) rows.push(['تنبيه', 'فيه بايتات مش UTF-8 صالح — الناتج ممكن يكون ناقص حرف']);
  } else {
    out = unescapeAll(txt);
    rows.push(['الصيغة', 'فك إسكيب']);
    var changed = (txt.match(/\\u|\\x|&#/g) || []).length;
    rows.push(['عدد أكواد الإسكيب', String(changed)]);
  }
  last = out;
  $('out').innerHTML = '<div class="mn-panel"><h3>الناتج</h3>' + E.kv(rows) +
    '<pre class="mn-pre" id="res" style="margin-top:12px">' + E.esc(out) + '</pre></div>';
}

$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'txt': 'Hello', 'mode': 'enc', 'fmt': 'b32'}, 'click': 'run', 'expect': ['JBSWY3DP']},
})

# ---------------------------------------------------------------- 3) classical ciphers
TOOLS.append({
 'slug': 'classical-ciphers', 'cat': 'crypto',
 'name': 'الشفرات الكلاسيكية (قيصر وفيجينير ومورس)',
 'lead': 'تشغيل وفك شفرات قيصر (مع كسر كل الإزاحات الـ25)، ROT13، Atbash، Vigenère، وتحويل مورس في الاتجاهين.',
 'what': 'بيشفّر ويفك بنفس الصفحة: قيصر بإزاحة تختارها أو بكسر كل الإزاحات دفعة واحدة، ROT13، Atbash (قلب الأبجدية)، Vigenère بمفتاح، ومورس. بيشتغل على الحروف اللاتينية والعربية (قيصر بيتعامل مع الأبجدية العربية كمان).',
 'when': 'في تحديات CTF وتمارين التشفير الكلاسيكي، أو لما تلاقي نص مش مفهوم في لغز وتحب تجرّب الإزاحات كلها في ثانية.',
 'limits': 'دي شفرات تعليمية قديمة ومكسورة رياضيًا — الأداة بتوضّح كده ومش بتنصح باستخدامها لحماية حقيقية. مورس بيغطي A–Z و0–9 وعلامات الترقيم الأساسية.',
 'privacy': PRIV_OFF,
 'keys': 'caesar rot13 vigenere atbash morse قيصر مورس شفرات',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="algo">الخوارزمية</label>
      <select id="algo">
        <option value="caesar">قيصر — إزاحة محددة</option>
        <option value="brute">قيصر — كسر كل الإزاحات (25)</option>
        <option value="rot13">ROT13</option>
        <option value="atbash">Atbash (قلب الأبجدية)</option>
        <option value="vig">Vigenère بمفتاح</option>
        <option value="morse">مورس</option>
      </select></div>
    <div><label class="fl" for="shift">الإزاحة (قيصر)</label>
      <input type="text" class="f" id="shift" value="3" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="key">المفتاح (Vigenère)</label>
      <input type="text" class="f" id="key" value="LEMON" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="dir">الاتجاه (مورس)</label>
      <select id="dir"><option value="enc">نص ← مورس</option><option value="dec">مورس ← نص</option></select></div>
  </div>
  <label class="fl" for="txt" style="margin-top:14px">النص</label>
  <textarea class="f" id="txt" style="min-height:110px">ATTACK AT DAWN</textarea>
  <div class="btn-row"><button id="run" class="big">نفّذ</button><button class="ghost" id="copy" type="button">نسخ الناتج</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var AR = 'ابتثجحخدذرزسشصضطظعغفقكلمنهوي';
var MORSE = { A: '.-', B: '-...', C: '-.-.', D: '-..', E: '.', F: '..-.', G: '--.', H: '....', I: '..', J: '.---', K: '-.-', L: '.-..', M: '--', N: '-.', O: '---', P: '.--.', Q: '--.-', R: '.-.', S: '...', T: '-', U: '..-', V: '...-', W: '.--', X: '-..-', Y: '-.--', Z: '--..', '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.', '.': '.-.-.-', ',': '--..--', '?': '..--..', '!': '-.-.--', '/': '-..-.', '(': '-.--.', ')': '-.--.-', '&': '.-...', ':': '---...', ';': '-.-.-.', '=': '-...-', '+': '.-.-.', '-': '-....-', '_': '..--.-', '"': '.-..-.', '$': '...-..-', '@': '.--.-.', "'": '.----.' };
var MORSE_REV = {};
Object.keys(MORSE).forEach(function (k) { MORSE_REV[MORSE[k]] = k; });
var last = '';

function shiftText(s, n) {
  return s.replace(/[A-Za-z\u0600-\u06FF]/g, function (ch) {
    if (/[A-Za-z]/.test(ch)) {
      var base = ch <= 'Z' ? 65 : 97;
      return String.fromCharCode(((ch.charCodeAt(0) - base + n + 26) % 26) + base);
    }
    var i = AR.indexOf(ch);
    if (i < 0) return ch;
    var m = AR.length;
    return AR[((i + n) % m + m) % m];
  });
}
function atbash(s) {
  return s.replace(/[A-Za-z]/g, function (ch) {
    var base = ch <= 'Z' ? 65 : 97;
    return String.fromCharCode(122 - (ch.charCodeAt(0) - base) - (ch <= 'Z' ? 32 : 0));
  });
}
function vigenere(s, key, dec) {
  key = key.toUpperCase().replace(/[^A-Z]/g, '');
  if (!key) throw new Error('مفتاح Vigenère لازم يكون حروف لاتينية');
  var k = 0;
  return s.replace(/[A-Za-z]/g, function (ch) {
    var base = ch <= 'Z' ? 65 : 97;
    var sh = key.charCodeAt(k % key.length) - 65;
    k++;
    if (dec) sh = -sh;
    return String.fromCharCode(((ch.charCodeAt(0) - base + sh + 26) % 26) + base);
  });
}
function toMorse(s) {
  return s.toUpperCase().split('').map(function (c) {
    if (c === ' ') return '/';
    return MORSE[c] || '';
  }).filter(Boolean).join(' ');
}
function fromMorse(s) {
  return s.trim().split(/\s+/).map(function (t) {
    if (t === '/' || t === '|') return ' ';
    return MORSE_REV[t] || '?';
  }).join('');
}

function run() {
  var algo = $('algo').value, txt = $('txt').value;
  if (!txt.trim()) throw new Error('اكتب النص الأول');
  var out = '', extra = '', rows = [];
  if (algo === 'caesar' || algo === 'rot13') {
    var n = algo === 'rot13' ? 13 : parseInt($('shift').value, 10);
    if (isNaN(n)) throw new Error('الإزاحة لازم تكون رقم');
    n = ((n % 26) + 26) % 26;
    out = shiftText(txt, n);
    rows.push(['الإزاحة المستخدمة', String(n)]);
    rows.push(['ملاحظة', 'نفس العملية بتفكّها لو استخدمت 26-' + n]);
  } else if (algo === 'brute') {
    var lines = [];
    for (var i = 1; i <= 25; i++) lines.push('إزاحة ' + (i < 10 ? ' ' : '') + i + ': ' + shiftText(txt, -i));
    out = lines.join('\n');
    rows.push(['عدد المحاولات', '25']);
  } else if (algo === 'atbash') {
    out = atbash(txt);
  } else if (algo === 'vig') {
    out = vigenere(txt, $('key').value, false);
    rows.push(['المفتاح', $('key').value.toUpperCase()]);
    rows.push(['للفك', 'استخدم نفس المفتاح على الناتج — Vigenère متماثل']);
  } else if (algo === 'morse') {
    if ($('dir').value === 'enc') { out = toMorse(txt); rows.push(['الاتجاه', 'نص ← مورس']); }
    else { out = fromMorse(txt); rows.push(['الاتجاه', 'مورس ← نص']); }
  }
  last = out;
  $('out').innerHTML = '<div class="mn-panel"><h3>الناتج</h3>' + E.kv(rows) +
    '<pre class="mn-pre" id="res" style="margin-top:12px">' + E.esc(out) + '</pre>' +
    '<p class="mn-note">شفرات تعليمية قديمة — مش صالحة لحماية بيانات حقيقية.</p></div>';
}

$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last) E.copy(last, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'algo': 'vig', 'txt': 'ATTACKATDAWN', 'key': 'LEMON'}, 'click': 'run', 'expect': ['LXFOPVEFRNHR']},
})

# ---------------------------------------------------------------- 4) IBAN validator
TOOLS.append({
 'slug': 'iban-validator', 'cat': 'crypto',
 'name': 'مدقّق IBAN الدولي',
 'lead': 'فحص رقم IBAN بالخوارزمية الرسمية (mod-97) مع طول الدولة وتفكيك الرقم: كود البنك والفرع والحساب.',
 'what': 'بيتحقق من صحة IBAN: الحروف والأرقام، طول الدولة المتوقع، وحساب mod-97 الرسمي. وبيعرض كود الدولة وبنكها وطول الرقم مقسّم، ويقول بالعربي سبب الرفض لو الرقم غلط.',
 'when': 'قبل تحويل بنكي أو تسجيل حساب، أو لما عميل يبعت رقم حساب وعايز تتأكد إنه مش مقلوب الحروف قبل ما تحوّل فلوس في مكان غلط.',
 'limits': 'الصحة الرياضية للرقم مش دليل إن الحساب مفتوح أو إنه بتاع الشخص اللي قال. الأداة بتفحص 40+ دولة ومعندهاش قاعدة بيانات بنوك كاملة، فكود البنك بيتعرض كأرقام من غير اسم البنك.',
 'privacy': PRIV_OFF,
 'keys': 'iban تحويل بنكي حساب بنك iban validator',
 'body': '''
<form id="f" onsubmit="return false">
  <label class="fl" for="iban">رقم IBAN</label>
  <input type="text" class="f" id="iban" value="GB82 WEST 1234 5698 7654 32" style="direction:ltr;text-align:left;letter-spacing:.06em" autocomplete="off">
  <div class="btn-row"><button id="run" class="big">افحص</button><button class="ghost" id="copy" type="button">نسخ الشكل النظيف</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var LEN = { AL: 28, AD: 24, AT: 20, AZ: 28, BH: 22, BE: 16, BA: 20, BR: 29, BG: 22, CR: 22, HR: 21, CY: 28, CZ: 24, DK: 18, DO: 28, EG: 29, SV: 28, EE: 20, FO: 18, FI: 18, FR: 27, GE: 22, DE: 22, GI: 23, GR: 27, GL: 18, GT: 28, HU: 28, IS: 26, IQ: 23, IE: 22, IL: 23, IT: 27, JO: 30, KZ: 20, XK: 20, KW: 30, LV: 21, LB: 28, LY: 25, LI: 21, LT: 20, LU: 20, MK: 19, MT: 31, MR: 27, MU: 30, MD: 24, MC: 27, ME: 22, NL: 18, NO: 15, PK: 24, PS: 29, PL: 28, PT: 25, QA: 29, RO: 24, LC: 32, SM: 27, SA: 24, RS: 22, SK: 24, SI: 19, ES: 24, SE: 24, CH: 21, TN: 24, TR: 26, UA: 29, AE: 23, GB: 22, VA: 22, VG: 24 };
var NAMES = { EG: 'مصر', SA: 'السعودية', AE: 'الإمارات', GB: 'بريطانيا', DE: 'ألمانيا', FR: 'فرنسا', US: 'أمريكا', QA: 'قطر', KW: 'الكويت', JO: 'الأردن', MA: 'المغرب', TN: 'تونس', DZ: 'الجزائر', LY: 'ليبيا', IQ: 'العراق', LB: 'لبنان', TR: 'تركيا', NL: 'هولندا', IT: 'إيطاليا', ES: 'إسبانيا', CH: 'سويسرا' };
var clean = '';

function mod97(str) {
  var m = 0n;
  for (var i = 0; i < str.length; i++) {
    var c = str[i];
    if (c >= '0' && c <= '9') m = (m * 10n + BigInt(c)) % 97n;
    else m = (m * 100n + BigInt(c.charCodeAt(0) - 55)) % 97n;
  }
  return Number(m);
}

function run() {
  var raw = $('iban').value.toUpperCase().replace(/[^A-Z0-9]/g, '');
  if (!raw) throw new Error('اكتب رقم IBAN الأول');
  var rows = [], problems = [];
  var cc = raw.slice(0, 2), cd = raw.slice(2, 4);
  if (!/^[A-Z]{2}$/.test(cc)) problems.push('أول حرفين لازم يكونوا كود دولة بحروف لاتينية');
  if (!/^\d{2}$/.test(cd)) problems.push('الخانتين 3 و4 لازم يكونوا أرقام تحقق');
  var expect = LEN[cc];
  if (expect && raw.length !== expect) problems.push('طول IBAN لدولة ' + (NAMES[cc] || cc) + ' لازم يكون ' + expect + ' حرف، واللي مكتوب ' + raw.length);
  if (!expect) problems.push('الدولة ' + cc + ' مش في قائمة الأطوال المدعومة — الفحص هنا جزئي');
  var rest = raw.slice(4);
  if (!/^[A-Z0-9]+$/.test(rest)) problems.push('بعد أول 4 خانات لازم حروف لاتينية وأرقام بس');
  var check = null;
  if (/^[A-Z]{2}\d{2}[A-Z0-9]{6,}$/.test(raw)) check = mod97(rest + raw.slice(0, 4));
  var ok = problems.length === 0 && check === 1;
  if (check !== null && check !== 1) problems.push('حساب التحقق mod-97 طلع ' + check + ' بدل 1 — يعني فيه رقم أو حرف مقلوب');
  clean = raw.replace(/(.{4})/g, '$1 ').trim();
  rows.push(['الحكم', ok ? 'IBAN سليم رياضيًا' : 'مش سليم']);
  rows.push(['الدولة', cc + (NAMES[cc] ? ' — ' + NAMES[cc] : '')]);
  rows.push(['رقم التحقق', cd]);
  rows.push(['الطول', raw.length + ' حرف' + (expect ? ' (المتوقع ' + expect + ')' : '')]);
  rows.push(['كود البنك', rest.slice(0, 4)]);
  rows.push(['الفرع', rest.length > 8 ? rest.slice(4, 8) : '—']);
  rows.push(['رقم الحساب', rest.slice(8) || '—']);
  var html = '<div class="mn-panel"><h3>' + (ok ? '✔ IBAN سليم' : '✘ IBAN مش سليم') + '</h3>' + E.kv(rows) +
    '<pre class="mn-pre" id="res">' + E.esc(clean) + '</pre>';
  if (problems.length) html += '<ul style="margin-top:12px;padding-inline-start:20px;font-size:.86rem;color:#ffd3da">' + problems.map(function (p) { return '<li>' + E.esc(p) + '</li>'; }).join('') + '</ul>';
  html += '<p class="mn-note">الصحة الرياضية للرقم مش دليل على وجود الحساب أو ملكيته.</p></div>';
  $('out').innerHTML = html;
}

$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (clean) E.copy(clean, $('copy')); };
E.state('idle');
''',
 'test': {'fill': {'iban': 'GB82WEST12345698765432'}, 'click': 'run', 'expect': ['IBAN سليم']},
})

# ---------------------------------------------------------------- 5) key generator
TOOLS.append({
 'slug': 'key-generator', 'cat': 'crypto',
 'name': 'مولّد مفاتيح وأسرار عشوائية',
 'lead': 'توليد مفاتيح API وأسرار جلسات عشوائية تشفيريًا بصيغ Hex أو Base64 أو حروف وأرقام، مع حساب الإنتروبيا.',
 'what': 'بيولّد من 1 لـ50 مفتاح عشوائي بـcrypto.getRandomValues، بصيغ Hex أو Base64 URL-safe أو حروف وأرقام، بأي طول، وبيحسب الإنتروبيا الحقيقية وعدد الاحتمالات وزمن الكسر التقديري.',
 'when': 'لما تحتاج مفتاح API أو SECRET_KEY لتطبيقك، أو توكن عشوائي لجلسة، أو كلمة مرور آلية طويلة — بدل ما تختار حاجة ضعيفة من دماغك.',
 'limits': 'الأداة بتولّد محليًا في المتصفح ومش بتحفظ أي مفتاح. الإنتروبيا المعروضة نظرية (طول × لوج2 الأبجدية)؛ زمن الكسر تقديري على 10 مليار محاولة/ثانية.',
 'privacy': PRIV_OFF,
 'keys': 'مفتاح api secret token توليد عشوائي entropy',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="fmt">الصيغة</label>
      <select id="fmt">
        <option value="hex">Hex (0-9a-f)</option>
        <option value="b64">Base64 URL-safe</option>
        <option value="alnum">حروف وأرقام</option>
        <option value="bytes">Bytes كاملة (ممكن تشمل رموز)</option>
      </select></div>
    <div><label class="fl" for="len">الطول (حرف)</label>
      <input type="text" class="f" id="len" value="48" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="count">العدد</label>
      <input type="text" class="f" id="count" value="3" inputmode="numeric" style="direction:ltr;text-align:left"></div>
    <div><label class="fl" for="prefix">بادئة (اختياري)</label>
      <input type="text" class="f" id="prefix" placeholder="mn_live_" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">ولّد</button><button class="ghost" id="copy" type="button">نسخ الكل</button><button class="ghost" id="dl" type="button">تنزيل</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var last = [];

function pick(n, alphabet) {
  var out = '', bytes = new Uint8Array(n * 2), i = 0;
  while (out.length < n) {
    crypto.getRandomValues(bytes);
    for (var j = 0; j < bytes.length && out.length < n; j++) {
      // رفض القيم اللي بتعمل تحيّز
      var lim = 256 - (256 % alphabet.length);
      if (bytes[j] >= lim) continue;
      out += alphabet[bytes[j] % alphabet.length];
    }
  }
  return out;
}

function run() {
  var fmt = $('fmt').value;
  var len = parseInt($('len').value, 10), n = parseInt($('count').value, 10);
  if (!(len >= 8 && len <= 256)) throw new Error('الطول لازم يكون من 8 لـ256');
  if (!(n >= 1 && n <= 50)) throw new Error('العدد لازم يكون من 1 لـ50');
  var prefix = $('prefix').value.trim();
  var alpha, bitsPer;
  if (fmt === 'hex') { alpha = '0123456789abcdef'; bitsPer = 4; }
  else if (fmt === 'b64') { alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'; bitsPer = Math.log2(64); }
  else if (fmt === 'alnum') { alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'; bitsPer = Math.log2(62); }
  else { alpha = null; }
  var list = [];
  for (var i = 0; i < n; i++) {
    if (alpha) list.push(prefix + pick(len, alpha));
    else {
      var b = new Uint8Array(len); crypto.getRandomValues(b);
      list.push(prefix + Array.from(b).map(function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''));
    }
  }
  var entropy = Math.round(len * (alpha ? bitsPer : 8));
  var combos = Math.pow(2, entropy);
  var years = combos / 2 / 1e10 / 60 / 60 / 24 / 365;
  last = list;
  $('out').innerHTML = '<div class="mn-panel"><h3>' + n + ' مفتاح · ' + entropy + ' بت إنتروبيا</h3>' +
    E.kv([
      ['الصيغة', fmt === 'bytes' ? 'بايتات كاملة (hex للعرض)' : fmt],
      ['الطول', len + ' حرف'],
      ['عدد الاحتمالات', combos.toExponential(2)],
      ['زمن الكسر التقديري', years > 1e6 ? 'ملايين السنين' : (years > 1 ? Math.round(years).toLocaleString('en-US') + ' سنة' : 'أقل من سنة — قصير')]
    ]) +
    '<pre class="mn-pre" id="list">' + E.esc(list.join('\n')) + '</pre>' +
    '<p class="mn-note">اتولّدت في متصفحك بـcrypto.getRandomValues — مش بتمر على أي سيرفر ومش بتتحفظ.</p></div>';
}

$('run').onclick = E.wrap($('run'), run);
$('copy').onclick = function () { if (last.length) E.copy(last.join('\n'), $('copy')); };
$('dl').onclick = function () { if (last.length) E.download('keys-' + Date.now() + '.txt', last.join('\n')); };
E.state('idle');
''',
 'test': {'fill': {'fmt': 'hex', 'len': '32', 'count': '3'}, 'click': 'run',
          'assertJS': "(function(){var l=document.getElementById('list');if(!l)return false;var a=l.innerText.trim().split('\\n').filter(Boolean);return a.length===3&&a.every(function(x){return /^[0-9a-f]{32}$/.test(x.trim());});})()"},
})

# ---------------------------------------------------------------- 6) DKIM key generator
TOOLS.append({
 'slug': 'dkim-key-generator', 'cat': 'crypto',
 'name': 'مولّد مفاتيح DKIM للبريد',
 'lead': 'توليد مفتاح RSA حقيقي (2048/4096) وإخراج سجل DNS TXT الجاهز للمفتاح العام + المفتاح الخاص بصيغة PEM.',
 'what': 'بيولّد زوج مفاتيح RSA بمكتبة التشفير في المتصفح، وبيطلع سجل DKIM بصيغة v=DKIM1; k=rsa; p=... جاهز للصق في DNS، والمفتاح الخاص PEM للتوقيع (opendkim أو Google Workspace)، مع طول المفتاح وتأكيد الحساب.',
 'when': 'لما تجهّز سيرفر بريد أو دومين جديد وتحتاج DKIM عشان رسايلك ماتروحش للسبام، أو تجدد مفتاح قديم بقى 1024 بت.',
 'limits': 'المفتاح بيتولّد جوه متصفحك ومش بيتبعت لأي مكان. الأداة مش بترفع السجل في DNS ولا بتضبط السيرفر — بتديك النص بس. خزّن المفتاح الخاص في مكان آمن؛ اللي ياخده يقدر يوقّع رسايل باسمك.',
 'privacy': PRIV_OFF,
 'keys': 'dkim spf بريد rsa مفتاح dns txt opendkim',
 'body': '''
<form id="f" onsubmit="return false">
  <div class="mn-inline">
    <div><label class="fl" for="bits">حجم المفتاح</label>
      <select id="bits"><option value="2048">RSA 2048 بت (المستحسن)</option><option value="4096">RSA 4096 بت (أقوى وأبطأ)</option></select></div>
    <div><label class="fl" for="sel">المُحدِّد (selector)</label>
      <input type="text" class="f" id="sel" value="mn2026" style="direction:ltr;text-align:left" autocomplete="off"></div>
    <div><label class="fl" for="domain">الدومين</label>
      <input type="text" class="f" id="domain" value="example.com" style="direction:ltr;text-align:left" autocomplete="off"></div>
  </div>
  <div class="btn-row"><button id="run" class="big">ولّد المفاتيح</button><button class="ghost" id="dlpub" type="button">تنزيل سجل DNS</button><button class="ghost" id="dlpriv" type="button">تنزيل المفتاح الخاص</button></div>
</form>
''',
 'js': r'''
var $ = E.$;
var dnsTxt = '', privPem = '';

function b64(buf) {
  var b = new Uint8Array(buf), s = '';
  for (var i = 0; i < b.length; i++) s += String.fromCharCode(b[i]);
  return btoa(s);
}
function pem(tag, b64body) {
  var lines = b64body.match(/.{1,64}/g) || [];
  return '-----BEGIN ' + tag + '-----\n' + lines.join('\n') + '\n-----END ' + tag + '-----\n';
}

async function run() {
  var bits = parseInt($('bits').value, 10);
  var sel = ($('sel').value || 'default').replace(/[^a-zA-Z0-9._-]/g, '') || 'default';
  var domain = ($('domain').value || '').trim().replace(/^https?:\/\//, '').replace(/\/.*$/, '');
  if (!/^[a-z0-9.-]+\.[a-z]{2,}$/i.test(domain)) throw new Error('اكتب دومين صحيح زي example.com');
  if (!window.crypto || !crypto.subtle) throw new Error('المتصفح ده مش بيدعم WebCrypto — استخدم Chrome أو Firefox حديث');
  var kp = await crypto.subtle.generateKey({ name: 'RSASSA-PKCS1-v1_5', modulusLength: bits, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, true, ['sign', 'verify']);
  var spki = b64(await crypto.subtle.exportKey('spki', kp.publicKey));
  var pkcs8 = b64(await crypto.subtle.exportKey('pkcs8', kp.privateKey));
  dnsTxt = 'v=DKIM1; k=rsa; p=' + spki;
  privPem = pem('PRIVATE KEY', pkcs8);
  var host = sel + '._domainkey.' + domain;
  $('out').innerHTML = '<div class="mn-panel"><h3>المفاتيح اتولّدت (' + bits + ' بت)</h3>' +
    E.kv([
      ['اسم السجل في DNS', host],
      ['النوع', 'TXT'],
      ['طول السجل', dnsTxt.length + ' حرف'],
      ['طول المفتاح العام (base64)', spki.length + ' حرف']
    ]) +
    '<p class="mn-note" style="margin-top:12px"><b>سجل DNS:</b></p>' +
    '<pre class="mn-pre" id="dns">' + E.esc(dnsTxt) + '</pre>' +
    '<p class="mn-note" style="margin-top:12px"><b>المفتاح الخاص (PEM) — خزّنه في مكان آمن:</b></p>' +
    '<pre class="mn-pre" id="priv">' + E.esc(privPem) + '</pre>' +
    (dnsTxt.length > 255 ? '<p class="mn-note">السجل أطول من 255 حرف، فمعظم لوحات DNS بتقسّمه تلقائيًا على أكتر من سطر — لو لوحتك مش بتعمل كده، قسّمه بنفسك على 255 حرف لكل جزء.</p>' : '') +
    '</div>';
}

$('run').onclick = E.wrap($('run'), run);
$('dlpub').onclick = function () { if (dnsTxt) E.download('dkim-' + $('sel').value + '.txt', 'Host: ' + $('sel').value + '._domainkey.' + $('domain').value + '\nType: TXT\nValue: ' + dnsTxt + '\n'); };
$('dlpriv').onclick = function () { if (privPem) E.download('dkim-' + $('sel').value + '.key', privPem); };
E.state('idle');
''',
 'test': {'fill': {'bits': '2048', 'sel': 'mn2026', 'domain': 'example.com'}, 'click': 'run', 'timeout': 300000,
          'expect': ['v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8A', 'BEGIN PRIVATE KEY', 'mn2026._domainkey.example.com']},
})
