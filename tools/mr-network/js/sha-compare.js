/* Mr Network License 1.0 — ابتكار وتنفيذ المهندس أحمد حمدي */
(function () {
  var $ = MN.$, out = $('out'), last = null;
  var ALG = { 32: 'MD5', 40: 'SHA-1', 56: 'SHA-224', 64: 'SHA-256', 96: 'SHA-384', 128: 'SHA-512' };
  async function compute(bytes) {
    var r = { 'MD5': md5(bytes) };
    var list = ['SHA-1', 'SHA-256', 'SHA-384', 'SHA-512'];
    for (var i = 0; i < list.length; i++) {
      try { r[list[i]] = await MNL2.digest(list[i], bytes); } catch (e) { r[list[i]] = ''; }
    }
    return r;
  }
  function md5(bytes) {
    var K = [], S = [7, 12, 17, 22, 5, 9, 14, 20, 4, 11, 16, 23, 6, 10, 15, 21];
    for (var i = 0; i < 64; i++) K[i] = Math.floor(Math.abs(Math.sin(i + 1)) * 4294967296) | 0;
    var len = bytes.length, blocks = Math.ceil((len + 9) / 64), total = blocks * 64;
    var buf = new Uint8Array(total); buf.set(bytes); buf[len] = 0x80;
    var dv = new DataView(buf.buffer); dv.setUint32(total - 8, (len * 8) >>> 0, true); dv.setUint32(total - 4, Math.floor(len * 8 / 4294967296), true);
    var a0 = 0x67452301, b0 = 0xefcdab89, c0 = 0x98badcfe, d0 = 0x10325476;
    for (var b = 0; b < blocks; b++) {
      var M = []; for (var j = 0; j < 16; j++) M[j] = dv.getUint32(b * 64 + j * 4, true);
      var A = a0, B = b0, C = c0, D = d0;
      for (var k = 0; k < 64; k++) {
        var F, g;
        if (k < 16) { F = (B & C) | (~B & D); g = k; }
        else if (k < 32) { F = (D & B) | (~D & C); g = (5 * k + 1) % 16; }
        else if (k < 48) { F = B ^ C ^ D; g = (3 * k + 5) % 16; }
        else { F = C ^ (B | ~D); g = (7 * k) % 16; }
        F = (F + A + K[k] + M[g]) | 0;
        var s = S[(k >> 4) * 4 + (k % 4)];
        A = D; D = C; C = B; B = (B + ((F << s) | (F >>> (32 - s)))) | 0;
      }
      a0 = (a0 + A) | 0; b0 = (b0 + B) | 0; c0 = (c0 + C) | 0; d0 = (d0 + D) | 0;
    }
    var o = new Uint8Array(16), ov = new DataView(o.buffer);
    ov.setUint32(0, a0 >>> 0, true); ov.setUint32(4, b0 >>> 0, true); ov.setUint32(8, c0 >>> 0, true); ov.setUint32(12, d0 >>> 0, true);
    return MN.hex(o);
  }
  async function check(bytes, label) {
    var hashes = await compute(bytes);
    var exp = $('expect').value.trim().toLowerCase().replace(/[^a-f0-9]/g, '');
    var kind = ALG[exp.length] || '';
    var hit = '';
    Object.keys(hashes).forEach(function (k) { if (hashes[k] && hashes[k] === exp) hit = k; });
    var verdict = !exp ? 'مفيش بصمة للتحقق' : hit ? 'مطابقة (' + hit + ')' : 'غير مطابقة';
    last = { at: new Date().toISOString(), source: label, bytes: bytes.length, expected: exp, matched: hit || null, hashes: hashes };
    var html = '<div class="mn-panel"><h3><span>نتيجة التحقق</span><span class="mn-chip ' + (hit ? 'ok' : exp ? 'bad' : 'warn') + '">' + MN.esc(verdict) + '</span></h3>';
    html += MN.kv([['المصدر', label], ['الحجم', MN.bytes(bytes.length)],
      ['البصمة المدخلة', exp ? (kind ? exp + ' (' + kind + ' حسب الطول)' : exp) : '—'],
      ['الخوارزمية المطابقة', hit || '—']]) + '</div>';
    html += '<div class="mn-panel"><h3>البصمات المحسوبة</h3>';
    Object.keys(hashes).forEach(function (k) {
      var isHit = hashes[k] === exp;
      html += '<div class="chk"><div class="chk-head"><span class="chk-name">' + k + '</span>' + (isHit ? MN.pill('مطابقة', 'ok') : '') + '</div><div class="chk-val">' + MN.esc(hashes[k] || '—') + '</div></div>';
    });
    html += '</div>';
    if (exp && !hit) html += '<div class="warnbox">البصمة مش مطابقة لأي خوارزمية. لو الملف محمّل من النت، متفتحوش: يا التحميل ناقص، يا الملف اتعدّل، يا البصمة اللي عندك مش من نفس المصدر.</div>';
    if (!exp) html += '<div class="notebox">مفيش بصمة مدخلة — دي البصمات المحسوبة بس، تقدر تنسخها وتستخدمها كمرجع.</div>';
    out.innerHTML = html;
  }
  async function run() {
    MN.busy($('run'), true, 'بيحسب…');
    try { await check(new TextEncoder().encode($('txt').value), 'نص ملصوق (' + new TextEncoder().encode($('txt').value).length + ' بايت)'); }
    catch (e) { out.innerHTML = MN.error(e.message); }
    MN.busy($('run'), false);
  }
  $('run').onclick = run;
  $('pick').onclick = function () { $('file').click(); };
  $('file').onchange = async function (e) {
    var f = e.target.files && e.target.files[0];
    if (!f) return;
    MN.busy($('run'), true, 'بيقرا الملف…');
    var buf = await MN.readFile(f);
    await check(new Uint8Array(buf), f.name);
    MN.busy($('run'), false);
  };
  $('dl').onclick = function () { if (last) MN.download('verify-' + MN.stamp() + '.json', MN.json(last), 'application/json'); };
  if (!window.__MN_NO_AUTORUN) run();
})();
